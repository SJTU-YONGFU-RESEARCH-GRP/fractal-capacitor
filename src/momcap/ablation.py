"""Controlled ablation benchmark for topological search strategies (ICAS experiment).

Compares three search regimes under equal evaluation budgets:
1. ``unguided_sa``: Unguided Simulated Annealing 3D voxel search.
2. ``density_locked``: Single-objective (density/L) comb-biased search.
3. ``pareto_novelty_db``: Multi-objective + novelty-aware search using the
   declarative topology IR (symmetric unit-cell tiling & L-system rules) and
   cumulative ``TopologyDatabase``.
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from momcap.database import (
    TopologyDatabase,
    compute_hypervolume_3d,
    compute_topology_signature,
    mean_pairwise_diversity,
    objective_vector,
)
from momcap.drc import check_drc
from momcap.geometry.compact_comb import generate_compact_comb_mom
from momcap.geometry.declarative import compile_topology_spec
from momcap.geometry.dense_tab_comb import generate_dense_tab_comb_mom
from momcap.geometry.fingers import generate_finger_mom
from momcap.geometry.multi_tab_comb import generate_multi_tab_comb_mom
from momcap.geometry.native_pitch_comb import generate_native_pitch_comb_mom
from momcap.geometry.via_tab_comb import generate_via_tab_comb_mom
from momcap.optimize import SAObjective, optimize_voxel_sa
from momcap.stackup import StackupConfig
from momcap.surrogate import evaluate_surrogate


@dataclass
class RegimeTrace:
    """Recorded trajectory and final summary for one search regime."""

    regime: str
    evaluations: int
    drc_passed: int
    accepted: int
    final_hypervolume: float
    final_diversity: float
    best_density_per_layer: float
    best_q_5ghz: float
    best_c_csub: float
    hv_curve: list[float]
    diversity_curve: list[float]


def _random_tiling_spec(rng: random.Random, idx: int, num_layers: int) -> dict[str, Any]:
    """Sample a diverse symmetric unit-cell tiling spec in the declarative IR."""
    cell_n = rng.choice([4, 5, 6])
    symmetry = rng.choice(["d4", "c4", "c2", "mirror_x", "mirror_y"])
    z_invert = rng.choice([True, False])
    nx = rng.choice([2, 3])
    n_seed = rng.randint(3, cell_n * cell_n // 2)
    cells = []
    used: set[tuple[int, int]] = set()
    for _ in range(n_seed):
        gx = rng.randrange(cell_n)
        gy = rng.randrange(cell_n)
        if (gx, gy) in used:
            continue
        used.add((gx, gy))
        term = "+" if (gx + gy + rng.randint(0, 1)) % 2 == 0 else "-"
        cells.append({"layer": 0, "x": gx, "y": gy, "terminal": term})
    return {
        "name": f"decl_tiling_{idx}_{symmetry}",
        "mode": "unit_cell_tiling",
        "num_layers": num_layers,
        "cell_size": cell_n,
        "nx": nx,
        "ny": nx,
        "symmetry": symmetry,
        "z_invert_odd": z_invert,
        "replicate_layers": True,
        "add_vias": True,
        "cells": cells,
    }


def _lsystem_spec(rng: random.Random, idx: int, num_layers: int) -> dict[str, Any]:
    """Sample a Manhattan L-system fractal spec in the declarative IR."""
    templates = [
        ("A", {"A": "+BF-AFA-FB+", "B": "-AF+BFB+FA-"}, 2),
        ("F", {"F": "F+F-F-F+F"}, 2),
        ("A", {"A": "AF+BF-FA-FB+", "B": "BF-AF+FB+FA-"}, 2),
        ("F", {"F": "FF+F+F+F+FF"}, 2),
    ]
    axiom, rules, order = rng.choice(templates)
    z_mode = rng.choice(["alternating", "aligned"])
    return {
        "name": f"decl_lsys_{idx}_{z_mode}",
        "mode": "lsystem",
        "num_layers": num_layers,
        "axiom": axiom,
        "rules": rules,
        "order": order,
        "z_mode": z_mode,
        "add_vias": True,
    }


def run_ablation_experiment(
    stackup: StackupConfig,
    budget: int = 12,
    seed: int = 42,
    out_dir: str | Path = "outputs/search",
) -> list[RegimeTrace]:
    """Run controlled 3-regime ablation under an equal evaluation budget."""
    rng = random.Random(seed)
    stk3 = stackup.slice_layers(min(3, stackup.num_layers))
    out_root = Path(out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    traces: list[RegimeTrace] = []

    # 1. Unguided SA voxel search
    sa_objs: tuple[SAObjective, ...] = ("density", "q_factor", "c_sub_ratio", "fom_rf", "c_area")
    pts_1: list[tuple[float, float, float]] = []
    sigs_1: list[list[float]] = []
    hv_c1: list[float] = []
    div_c1: list[float] = []
    drc_p1 = 0
    best_d1 = best_q1 = best_c1 = 0.0
    for i in range(budget):
        obj = sa_objs[i % len(sa_objs)]
        res = optimize_voxel_sa(stk3, size=9, steps=20, objective=obj, seed=seed + i)
        if res.drc.passed:
            drc_p1 += 1
            s = res.surrogate
            pts_1.append(objective_vector(s))
            sigs_1.append(compute_topology_signature(res.layout, s))
            best_d1 = max(best_d1, s.density_per_layer_ff_per_um2)
            best_q1 = max(best_q1, s.q_factor(5e9))
            best_c1 = max(best_c1, s.c_total_ff / max(s.c_sub_ff, 1e-12))
        hv_c1.append(round(compute_hypervolume_3d(pts_1), 6))
        div_c1.append(round(mean_pairwise_diversity(sigs_1), 4))
    traces.append(
        RegimeTrace(
            regime="unguided_sa",
            evaluations=budget,
            drc_passed=drc_p1,
            accepted=drc_p1,
            final_hypervolume=hv_c1[-1] if hv_c1 else 0.0,
            final_diversity=div_c1[-1] if div_c1 else 0.0,
            best_density_per_layer=round(best_d1, 4),
            best_q_5ghz=round(best_q1, 1),
            best_c_csub=round(best_c1, 2),
            hv_curve=hv_c1,
            diversity_curve=div_c1,
        )
    )

    # 2. Density-locked comb-biased search (represents old skill behavior)
    comb_fns = [
        lambda k: generate_finger_mom(stk3, num_fingers=10 + 2 * (k % 4), finger_length_um=4.0, z_mode="alternating"),
        lambda k: generate_compact_comb_mom(stk3, num_fingers=10 + 2 * (k % 4), finger_length_um=4.0),
        lambda k: generate_via_tab_comb_mom(stk3, num_fingers=10 + 2 * (k % 4), finger_length_um=4.0),
        lambda k: generate_multi_tab_comb_mom(stk3, num_fingers=10 + 2 * (k % 4), finger_length_um=4.0),
        lambda k: generate_dense_tab_comb_mom(stk3, num_fingers=10 + 2 * (k % 4), finger_length_um=4.0),
        lambda k: generate_native_pitch_comb_mom(stk3, core_width_um=2.0 + 0.5 * (k % 4), finger_length_um=4.0),
    ]
    pts_2: list[tuple[float, float, float]] = []
    sigs_2: list[list[float]] = []
    hv_c2: list[float] = []
    div_c2: list[float] = []
    drc_p2 = acc_2 = 0
    best_d2 = best_q2 = best_c2 = 0.0
    best_dens_so_far = 0.0
    for i in range(budget):
        layout = comb_fns[i % len(comb_fns)](i)
        drc = check_drc(layout, stk3)
        if drc.passed:
            drc_p2 += 1
            s = evaluate_surrogate(layout, stk3)
            if s.density_per_layer_ff_per_um2 >= best_dens_so_far * 0.98:
                best_dens_so_far = max(best_dens_so_far, s.density_per_layer_ff_per_um2)
                acc_2 += 1
                pts_2.append(objective_vector(s))
                sigs_2.append(compute_topology_signature(layout, s))
            best_d2 = max(best_d2, s.density_per_layer_ff_per_um2)
            best_q2 = max(best_q2, s.q_factor(5e9))
            best_c2 = max(best_c2, s.c_total_ff / max(s.c_sub_ff, 1e-12))
        hv_c2.append(round(compute_hypervolume_3d(pts_2), 6))
        div_c2.append(round(mean_pairwise_diversity(sigs_2), 4))
    traces.append(
        RegimeTrace(
            regime="density_locked",
            evaluations=budget,
            drc_passed=drc_p2,
            accepted=acc_2,
            final_hypervolume=hv_c2[-1] if hv_c2 else 0.0,
            final_diversity=div_c2[-1] if div_c2 else 0.0,
            best_density_per_layer=round(best_d2, 4),
            best_q_5ghz=round(best_q2, 1),
            best_c_csub=round(best_c2, 2),
            hv_curve=hv_c2,
            diversity_curve=div_c2,
        )
    )

    # 3. Multi-objective + Novelty-aware Declarative IR + Cumulative DB
    db_path = out_root / "ablation_db.jsonl"
    if db_path.exists():
        db_path.unlink()
    db = TopologyDatabase(db_path)
    hv_c3: list[float] = []
    div_c3: list[float] = []
    drc_p3 = acc_3 = 0
    best_d3 = best_q3 = best_c3 = 0.0
    for i in range(budget):
        if i == 0:
            layout = generate_native_pitch_comb_mom(stk3, core_width_um=2.0, finger_length_um=4.0)
            t_name = "native_pitch_comb"
        elif i % 3 == 1:
            spec = _lsystem_spec(rng, i, stk3.num_layers)
            layout = compile_topology_spec(spec, stk3)
            t_name = str(spec["name"])
        else:
            spec = _random_tiling_spec(rng, i, stk3.num_layers)
            layout = compile_topology_spec(spec, stk3)
            t_name = str(spec["name"])

        drc = check_drc(layout, stk3)
        if drc.passed:
            drc_p3 += 1
            s = evaluate_surrogate(layout, stk3)
            rec = db.evaluate_and_record(layout, drc, s, t_name, novelty_threshold=0.10, record=True)
            if rec.accepted:
                acc_3 += 1
            best_d3 = max(best_d3, s.density_per_layer_ff_per_um2)
            best_q3 = max(best_q3, s.q_factor(5e9))
            best_c3 = max(best_c3, s.c_total_ff / max(s.c_sub_ff, 1e-12))
        else:
            from momcap.surrogate import SurrogateResult

            empty_s = SurrogateResult(0.0, 0.0, 0.0, 0.0, 0.0, 1e6, max(layout.footprint_area_um2, 1e-6), 0.0, stk3.num_layers)
            db.evaluate_and_record(layout, drc, empty_s, t_name, novelty_threshold=0.10, record=True)

        summary = db.summary()
        hv_c3.append(summary["hypervolume_3d"])
        div_c3.append(summary["mean_diversity"])

    traces.append(
        RegimeTrace(
            regime="pareto_novelty_db",
            evaluations=budget,
            drc_passed=drc_p3,
            accepted=acc_3,
            final_hypervolume=hv_c3[-1] if hv_c3 else 0.0,
            final_diversity=div_c3[-1] if div_c3 else 0.0,
            best_density_per_layer=round(best_d3, 4),
            best_q_5ghz=round(best_q3, 1),
            best_c_csub=round(best_c3, 2),
            hv_curve=hv_c3,
            diversity_curve=div_c3,
        )
    )

    json_path = out_root / "ablation_comparison.json"
    json_path.write_text(json.dumps([asdict(t) for t in traces], indent=2), encoding="utf-8")
    _plot_ablation(traces, out_root / "plots" / "ablation_hv_diversity.svg")
    return traces


def _plot_ablation(traces: list[RegimeTrace], out_path: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from momcap.plot_style import (
        ACCENT_PURPLE,
        LABEL_SIZE,
        LINEWIDTH_MAIN,
        PRIMARY_BLUE,
        SECONDARY_RED,
        TITLE_SIZE,
        apply_rcparams,
        apply_style,
    )

    apply_rcparams()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    styles = {
        "unguided_sa": (ACCENT_PURPLE, "--", "Unguided SA Voxel"),
        "density_locked": (SECONDARY_RED, "-.", "Density-Locked Comb"),
        "pareto_novelty_db": (PRIMARY_BLUE, "-", "Pareto + Novelty + DB (Ours)"),
    }
    for t in traces:
        col, ls, lbl = styles.get(t.regime, (PRIMARY_BLUE, "-", t.regime))
        xs = list(range(1, len(t.hv_curve) + 1))
        apply_style(ax1)
        ax1.plot(xs, t.hv_curve, color=col, linestyle=ls, linewidth=LINEWIDTH_MAIN, marker="o", markersize=4, label=lbl)
        apply_style(ax2)
        ax2.plot(xs, t.diversity_curve, color=col, linestyle=ls, linewidth=LINEWIDTH_MAIN, marker="s", markersize=4, label=lbl)

    ax1.set_xlabel("Evaluation Step", fontsize=LABEL_SIZE)
    ax1.set_ylabel("3D Pareto Hypervolume", fontsize=LABEL_SIZE)
    ax1.set_title("Pareto Hypervolume Growth", fontsize=TITLE_SIZE)

    ax2.set_xlabel("Evaluation Step", fontsize=LABEL_SIZE)
    ax2.set_ylabel("Mean Pairwise Diversity", fontsize=LABEL_SIZE)
    ax2.set_title("Topological Diversity Across Search", fontsize=TITLE_SIZE)

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=11, frameon=True)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path

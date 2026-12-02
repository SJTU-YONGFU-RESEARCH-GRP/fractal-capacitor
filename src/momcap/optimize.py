"""Multi-objective sweep, Simulated Annealing voxel search, and Pareto analysis."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from momcap.drc import DRCReport, check_drc
from momcap.geometry.base import CapacitorLayout
from momcap.geometry.compact_comb import generate_compact_comb_mom
from momcap.geometry.dense_tab_comb import generate_dense_tab_comb_mom
from momcap.geometry.dual_spiral import generate_dual_spiral_mom
from momcap.geometry.fingers import generate_finger_mom
from momcap.geometry.fractals import (
    generate_cross_fractal_mom,
    generate_hilbert_dense_mom,
    generate_hilbert_mom,
    generate_hilbert_woven_mom,
    generate_peano_mom,
)
from momcap.geometry.kaust_fractal_tree import generate_kaust_fractal_tree_mom
from momcap.geometry.kaust_woven import generate_kaust_woven_mom
from momcap.geometry.multi_tab_comb import generate_multi_tab_comb_mom
from momcap.geometry.native_pitch_comb import generate_native_pitch_comb_mom
from momcap.geometry.via_tab_comb import generate_via_tab_comb_mom
from momcap.geometry.via_wall_comb import generate_via_wall_comb_mom
from momcap.geometry.voxel_search import (
    generate_3d_woven_grid,
    generate_voxel_mom,
    mutate_voxel_grid,
    voxel_grid_to_layout,
)
from momcap.stackup import StackupConfig
from momcap.surrogate import SurrogateResult, evaluate_surrogate

SAObjective = Literal["density", "c_lat", "c_area", "c_fringe", "q_factor", "c_sub_ratio", "fom_rf"]


@dataclass
class CandidateResult:
    """Evaluated candidate layout with DRC and surrogate metrics."""

    layout: CapacitorLayout
    drc: DRCReport
    surrogate: SurrogateResult
    num_layers: int
    topology: str
    is_pareto: bool = False


def compute_pareto_front(candidates: list[CandidateResult]) -> list[CandidateResult]:
    """Mark and return non-dominated DRC-passing candidates.

    Objectives:
    - Maximize capacitance density (density_ff_per_um2)
    - Minimize series resistance (r_series_ohm)
    - Minimize relative substrate parasitic (c_sub_ff / c_total_ff)
    """
    valid = [c for c in candidates if c.drc.passed]
    for c in candidates:
        c.is_pareto = False

    pareto: list[CandidateResult] = []
    for i, a in enumerate(valid):
        a_sub = a.surrogate.c_sub_ff / max(a.surrogate.c_total_ff, 1e-12)
        dominated = False
        for j, b in enumerate(valid):
            if i == j:
                continue
            b_sub = b.surrogate.c_sub_ff / max(b.surrogate.c_total_ff, 1e-12)
            better_or_eq = (
                b.surrogate.density_ff_per_um2 >= a.surrogate.density_ff_per_um2
                and b.surrogate.r_series_ohm <= a.surrogate.r_series_ohm
                and b_sub <= a_sub
            )
            strictly_better = (
                b.surrogate.density_ff_per_um2 > a.surrogate.density_ff_per_um2
                or b.surrogate.r_series_ohm < a.surrogate.r_series_ohm
                or b_sub < a_sub
            )
            if better_or_eq and strictly_better:
                dominated = True
                break
        if not dominated:
            a.is_pareto = True
            pareto.append(a)
    return pareto


def sweep_topologies(
    base_stackup: StackupConfig,
    layers_list: tuple[int, ...] = (1, 2, 3),
    hilbert_order: int = 2,
    peano_order: int = 1,
    cross_depth: int = 2,
    num_fingers: int = 10,
    finger_length_um: float = 4.0,
    include_extended: bool = True,
) -> list[CandidateResult]:
    """Sweep classical finger, comb, spiral, fractal, and 3D voxel topologies across 1-3 layers."""
    results: list[CandidateResult] = []

    for n_layers in layers_list:
        if n_layers > base_stackup.num_layers:
            continue
        stk = base_stackup.slice_layers(n_layers)

        layouts: list[tuple[str, CapacitorLayout]] = []
        finger_modes = ["aligned"] if n_layers == 1 else ["aligned", "alternating", "staggered"]
        for zm in finger_modes:
            layouts.append(
                (
                    f"fingers_{zm}",
                    generate_finger_mom(
                        stk,
                        num_fingers=num_fingers,
                        finger_length_um=finger_length_um,
                        z_mode=zm,  # type: ignore[arg-type]
                    ),
                )
            )

        frac_modes = ["aligned"] if n_layers == 1 else ["aligned", "alternating", "rotated"]
        for zm in frac_modes:
            layouts.append(
                (
                    f"hilbert_{zm}",
                    generate_hilbert_mom(stk, order=hilbert_order, z_mode=zm),  # type: ignore[arg-type]
                )
            )
            layouts.append(
                (
                    f"cross_{zm}",
                    generate_cross_fractal_mom(stk, depth=cross_depth, z_mode=zm),  # type: ignore[arg-type]
                )
            )

        for zm in (["aligned"] if n_layers == 1 else ["aligned", "alternating"]):
            layouts.append(
                (
                    f"peano_{zm}",
                    generate_peano_mom(stk, order=peano_order, z_mode=zm),  # type: ignore[arg-type]
                )
            )

        layouts.append(("voxel_woven", generate_voxel_mom(stk, size=11, pattern="woven")))
        layouts.append(("voxel_checkerboard", generate_voxel_mom(stk, size=11, pattern="checkerboard")))

        if include_extended:
            layouts.extend(
                [
                    ("compact_comb", generate_compact_comb_mom(stk, num_fingers=num_fingers, finger_length_um=finger_length_um)),
                    ("via_tab_comb", generate_via_tab_comb_mom(stk, num_fingers=num_fingers, finger_length_um=finger_length_um)),
                    ("multi_tab_comb", generate_multi_tab_comb_mom(stk, num_fingers=num_fingers, finger_length_um=finger_length_um)),
                    ("dense_tab_comb", generate_dense_tab_comb_mom(stk, num_fingers=num_fingers, finger_length_um=finger_length_um)),
                    ("native_pitch_comb", generate_native_pitch_comb_mom(stk, core_width_um=max(2.0, finger_length_um), finger_length_um=finger_length_um)),
                    ("via_wall_comb", generate_via_wall_comb_mom(stk, num_fingers=num_fingers, finger_length_um=finger_length_um)),
                    ("dual_spiral", generate_dual_spiral_mom(stk, size_um=max(3.0, finger_length_um))),
                    ("kaust_woven", generate_kaust_woven_mom(stk, size_um=max(3.0, finger_length_um))),
                    ("kaust_fractal_tree", generate_kaust_fractal_tree_mom(stk, size_um=max(4.0, finger_length_um))),
                    ("hilbert_dense", generate_hilbert_dense_mom(stk, order=hilbert_order, z_mode="alternating" if n_layers > 1 else "aligned")),
                    ("hilbert_woven", generate_hilbert_woven_mom(stk, size_cells=25)),
                ]
            )

        for topo_name, layout in layouts:
            drc = check_drc(layout, stk)
            surr = evaluate_surrogate(layout, stk)
            results.append(
                CandidateResult(
                    layout=layout,
                    drc=drc,
                    surrogate=surr,
                    num_layers=n_layers,
                    topology=topo_name,
                )
            )

    compute_pareto_front(results)
    return results


def _score_surrogate(surr: SurrogateResult, objective: SAObjective) -> float:
    if objective == "density":
        return surr.density_ff_per_um2
    if objective == "c_lat":
        return surr.c_lat_ff / max(surr.footprint_area_um2, 1e-9)
    if objective == "c_area":
        return surr.c_area_ff / max(surr.footprint_area_um2, 1e-9)
    if objective == "c_fringe":
        return surr.c_fringe_ff / max(surr.footprint_area_um2, 1e-9)
    if objective == "q_factor":
        return surr.q_factor(5e9)
    if objective == "c_sub_ratio":
        return surr.c_total_ff / max(surr.c_sub_ff, 1e-12)
    if objective == "fom_rf":
        return surr.density_ff_per_um2 * math.log10(1.0 + max(surr.q_factor(5e9), 0.0))
    raise ValueError(f"Unknown objective: {objective}")


def optimize_voxel_sa(
    stackup: StackupConfig,
    size: int = 11,
    steps: int = 80,
    objective: SAObjective = "density",
    seed: int = 42,
    t_start: float = 0.05,
    t_end: float = 0.002,
) -> CandidateResult:
    """Run Simulated Annealing over 3D voxel grids while strictly preserving DRC & connectivity."""
    rng = np.random.default_rng(seed)
    cur_grid = generate_3d_woven_grid(stackup.num_layers, size=size)
    cur_layout = voxel_grid_to_layout(cur_grid, stackup, name=f"sa_voxel_{stackup.num_layers}L")
    cur_surr = evaluate_surrogate(cur_layout, stackup)
    cur_score = _score_surrogate(cur_surr, objective)

    best_grid = cur_grid.copy()
    best_layout = cur_layout
    best_surr = cur_surr
    best_score = cur_score

    for step in range(steps):
        frac = step / max(1, steps - 1)
        temp = t_start * ((t_end / t_start) ** frac)
        cand_grid = mutate_voxel_grid(cur_grid, rng)
        if cand_grid is None:
            continue
        cand_layout = voxel_grid_to_layout(cand_grid, stackup, name=f"sa_voxel_{stackup.num_layers}L")
        cand_surr = evaluate_surrogate(cand_layout, stackup)
        cand_score = _score_surrogate(cand_surr, objective)

        delta = cand_score - cur_score
        if delta >= 0 or rng.random() < math.exp(delta / max(temp, 1e-9)):
            cur_grid = cand_grid
            cur_layout = cand_layout
            cur_surr = cand_surr
            cur_score = cand_score
            if cand_score > best_score:
                best_grid = cand_grid.copy()
                best_layout = cand_layout
                best_surr = cand_surr
                best_score = cand_score

    best_layout.metadata["sa_objective"] = objective
    best_layout.metadata["sa_steps"] = steps
    drc = check_drc(best_layout, stackup)
    return CandidateResult(
        layout=best_layout,
        drc=drc,
        surrogate=best_surr,
        num_layers=stackup.num_layers,
        topology=f"sa_voxel_{objective}",
    )


def plot_pareto_summary(candidates: list[CandidateResult], out_path: str | Path) -> Path:
    """Generate a 2-panel summary plot: (1) Density vs R_s Pareto, (2) C_lat/C_area/C_fringe breakdown."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    valid = [c for c in candidates if c.drc.passed]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2), dpi=150)

    markers = {1: "o", 2: "s", 3: "^"}
    colors = {1: "#1f77b4", 2: "#2ca02c", 3: "#d62728"}
    for n_l in (1, 2, 3):
        sub = [c for c in valid if c.num_layers == n_l]
        if not sub:
            continue
        ax1.scatter(
            [c.surrogate.r_series_ohm for c in sub],
            [c.surrogate.density_ff_per_um2 for c in sub],
            marker=markers[n_l],
            color=colors[n_l],
            alpha=0.8,
            label=f"{n_l}L",
        )
    pareto = [c for c in valid if c.is_pareto]
    if pareto:
        pareto_sorted = sorted(pareto, key=lambda c: c.surrogate.r_series_ohm)
        ax1.plot(
            [c.surrogate.r_series_ohm for c in pareto_sorted],
            [c.surrogate.density_ff_per_um2 for c in pareto_sorted],
            "k--",
            linewidth=1.2,
            label="Pareto front",
        )
    ax1.set_xlabel("Estimated Series Resistance $R_s$ ($\\Omega$)")
    ax1.set_ylabel("Capacitance Density $C_{\\mathrm{total}} / A$ (fF/$\\mu\\mathrm{m}^2$)")
    ax1.set_title("1-3L MOM Capacitance Density vs. $R_s$")
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend()

    # Right panel: top-10 by density stacked bar breakdown
    top = sorted(valid, key=lambda c: c.surrogate.density_ff_per_um2, reverse=True)[:10]
    labels = [f"{c.num_layers}L {c.topology}" for c in top]
    c_lat_d = [c.surrogate.c_lat_ff / c.surrogate.footprint_area_um2 for c in top]
    c_area_d = [c.surrogate.c_area_ff / c.surrogate.footprint_area_um2 for c in top]
    c_fr_d = [c.surrogate.c_fringe_ff / c.surrogate.footprint_area_um2 for c in top]
    x = np.arange(len(top))
    ax2.bar(x, c_lat_d, label="$C_{\\mathrm{lat}}$", color="#1f77b4")
    ax2.bar(x, c_area_d, bottom=c_lat_d, label="$C_{\\mathrm{area}}$", color="#ff7f0e")
    bottom_fr = [a + b for a, b in zip(c_lat_d, c_area_d)]
    ax2.bar(x, c_fr_d, bottom=bottom_fr, label="$C_{\\mathrm{fringe}}$", color="#2ca02c")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=35, ha="right", fontsize=8)
    ax2.set_ylabel("Density Breakdown (fF/$\\mu\\mathrm{m}^2$)")
    ax2.set_title("Top Candidates: $C_{\\mathrm{lat}}$ / $C_{\\mathrm{area}}$ / $C_{\\mathrm{fringe}}$")
    ax2.legend()
    ax2.grid(True, axis="y", linestyle=":", alpha=0.5)

    fig.tight_layout()
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    return out


def plot_multi_objective_pareto(candidates: list[CandidateResult], out_dir: str | Path) -> list[Path]:
    """Generate dev-plot SVGs exploring Density/L vs. Q@5GHz and vs. C_total/C_sub."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from momcap.plot_style import (
        ACCENT_PURPLE,
        FIGSIZE,
        LABEL_SIZE,
        LINEWIDTH_SECONDARY,
        ORANGE,
        PRIMARY_BLUE,
        SECONDARY_RED,
        TITLE_SIZE,
        apply_rcparams,
        apply_style,
    )

    apply_rcparams()
    valid = [c for c in candidates if c.drc.passed]
    out_root = Path(out_dir)
    out_root.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    layer_styles = {
        1: (PRIMARY_BLUE, "o", "1L Candidates"),
        2: (ACCENT_PURPLE, "s", "2L Candidates"),
        3: (SECONDARY_RED, "^", "3L Candidates"),
    }

    # 1. Density/L vs. Q @ 5 GHz (log-X)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    apply_style(ax)
    for n_l, (col, mk, lbl) in layer_styles.items():
        sub = [c for c in valid if c.num_layers == n_l]
        if not sub:
            continue
        ax.scatter(
            [max(c.surrogate.q_factor(5e9), 1.0) for c in sub],
            [c.surrogate.density_per_layer_ff_per_um2 for c in sub],
            marker=mk,
            color=col,
            s=65,
            alpha=0.82,
            label=lbl,
        )
    pareto = [c for c in valid if c.is_pareto]
    if pareto:
        ax.scatter(
            [max(c.surrogate.q_factor(5e9), 1.0) for c in pareto],
            [c.surrogate.density_per_layer_ff_per_um2 for c in pareto],
            marker="*",
            color=ORANGE,
            edgecolors="black",
            s=180,
            zorder=5,
            label="Pareto-Optimal Front",
        )
        for c in pareto:
            ax.annotate(
                f"{c.num_layers}L {c.topology}",
                (max(c.surrogate.q_factor(5e9), 1.0), c.surrogate.density_per_layer_ff_per_um2),
                textcoords="offset points",
                xytext=(6, 4),
                fontsize=8,
                fontweight="bold",
            )
    ax.set_xscale("log")
    ax.set_xlabel("Quality Factor $Q$ @ 5 GHz (log scale)", fontsize=LABEL_SIZE)
    ax.set_ylabel("Density / Layer (fF/$\\mu\\mathrm{m}^2$/L)", fontsize=LABEL_SIZE)
    ax.set_title("Topological Search: Density/Layer vs. Quality Factor $Q$", fontsize=TITLE_SIZE)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, fontsize=11, frameon=True)
    fig.tight_layout()
    p1 = out_root / "pareto_density_vs_q.svg"
    fig.savefig(p1, bbox_inches="tight")
    plt.close(fig)
    saved.append(p1)

    # 2. Density/L vs. Substrate Isolation (C_total / C_sub)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    apply_style(ax)
    for n_l, (col, mk, lbl) in layer_styles.items():
        sub = [c for c in valid if c.num_layers == n_l]
        if not sub:
            continue
        ax.scatter(
            [c.surrogate.c_total_ff / max(c.surrogate.c_sub_ff, 1e-12) for c in sub],
            [c.surrogate.density_per_layer_ff_per_um2 for c in sub],
            marker=mk,
            color=col,
            s=65,
            alpha=0.82,
            label=lbl,
        )
    if pareto:
        p_sorted = sorted(pareto, key=lambda c: c.surrogate.c_total_ff / max(c.surrogate.c_sub_ff, 1e-12))
        ax.plot(
            [c.surrogate.c_total_ff / max(c.surrogate.c_sub_ff, 1e-12) for c in p_sorted],
            [c.surrogate.density_per_layer_ff_per_um2 for c in p_sorted],
            linestyle="--",
            linewidth=LINEWIDTH_SECONDARY,
            color=ORANGE,
            label="Pareto-Optimal Envelope",
        )
    ax.set_xlabel("Substrate Isolation Ratio $C_{\\mathrm{total}} / C_{\\mathrm{sub}}$", fontsize=LABEL_SIZE)
    ax.set_ylabel("Density / Layer (fF/$\\mu\\mathrm{m}^2$/L)", fontsize=LABEL_SIZE)
    ax.set_title("Topological Search: Density/Layer vs. Substrate Isolation", fontsize=TITLE_SIZE)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, fontsize=11, frameon=True)
    fig.tight_layout()
    p2 = out_root / "pareto_density_vs_csub.svg"
    fig.savefig(p2, bbox_inches="tight")
    plt.close(fig)
    saved.append(p2)

    return saved

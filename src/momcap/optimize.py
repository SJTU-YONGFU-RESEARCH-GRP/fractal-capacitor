"""Multi-objective sweep, Simulated Annealing voxel search, and Pareto analysis."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from momcap.drc import DRCReport, check_drc
from momcap.geometry.base import CapacitorLayout
from momcap.geometry.fingers import generate_finger_mom
from momcap.geometry.fractals import (
    generate_cross_fractal_mom,
    generate_hilbert_mom,
    generate_peano_mom,
)
from momcap.geometry.voxel_search import (
    generate_3d_woven_grid,
    generate_voxel_mom,
    mutate_voxel_grid,
    voxel_grid_to_layout,
)
from momcap.stackup import StackupConfig
from momcap.surrogate import SurrogateResult, evaluate_surrogate

SAObjective = Literal["density", "c_lat", "c_area", "c_fringe", "q_factor"]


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
) -> list[CandidateResult]:
    """Sweep classical finger, fractal, and 3D voxel topologies across 1, 2, and 3 layers."""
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

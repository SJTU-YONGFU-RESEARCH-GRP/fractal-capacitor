"""Multi-objective MOM capacitor topological search beyond raw density."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from momcap.ablation import run_ablation_experiment
from momcap.export_gds import export_gds
from momcap.optimize import (
    SAObjective,
    compute_pareto_front,
    optimize_voxel_sa,
    plot_multi_objective_pareto,
    sweep_topologies,
)
from momcap.render_gds import is_klayout_available, render_gds_to_image
from momcap.stackup import get_stackup_preset


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run multi-objective MOM capacitor topological search (Density/L, Q@5GHz, C/Csub)."
    )
    parser.add_argument("--stackup", default="freepdk45_m1_m3", help="Stackup preset")
    parser.add_argument("--sa-size", type=int, default=11, help="Voxel grid size for SA search")
    parser.add_argument("--sa-steps", type=int, default=120, help="SA steps per objective")
    parser.add_argument("--seed", type=int, default=42, help="RNG seed for SA search")
    parser.add_argument(
        "--out-dir",
        default="outputs/search",
        help="Output directory for JSON, Pareto SVGs, and SA GDS/PNGs",
    )
    parser.add_argument(
        "--ablation",
        action="store_true",
        help="Run 3-regime ICAS ablation (unguided_sa vs density_locked vs pareto_novelty_db)",
    )
    parser.add_argument("--budget", type=int, default=12, help="Evaluation budget per regime for --ablation")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stk = get_stackup_preset(args.stackup, num_layers=3)

    if args.ablation:
        traces = run_ablation_experiment(stk, budget=args.budget, seed=args.seed, out_dir=out_dir)
        print(f"Ablation Summary (budget={args.budget} per regime on {args.stackup}):")
        print(f"{'Regime':20s} | {'DRC':>5s} | {'Acc':>5s} | {'HV_3D':>8s} | {'Div':>6s} | {'Max D/L':>7s} | {'Max Q':>8s}")
        print("-" * 74)
        for t in traces:
            print(
                f"{t.regime:20s} | {t.drc_passed:5d} | {t.accepted:5d} | {t.final_hypervolume:8.5f} | "
                f"{t.final_diversity:6.4f} | {t.best_density_per_layer:7.4f} | {t.best_q_5ghz:8.1f}"
            )
        return 0

    candidates = sweep_topologies(stk, layers_list=(1, 2, 3), include_extended=True)
    sa_objectives: tuple[SAObjective, ...] = ("density", "q_factor", "c_sub_ratio", "fom_rf", "c_area")
    for obj in sa_objectives:
        res = optimize_voxel_sa(
            stk,
            size=args.sa_size,
            steps=args.sa_steps,
            objective=obj,
            seed=args.seed,
        )
        candidates.append(res)
        gds_path = export_gds(res.layout, stk, out_dir / "gds" / f"sa_{obj}.gds")
        if is_klayout_available():
            render_gds_to_image(
                gds_path,
                out_dir / "images" / f"sa_{obj}.png",
                stackup=stk,
                width=1200,
                height=1200,
            )

    pareto = compute_pareto_front(candidates)
    svgs = plot_multi_objective_pareto(candidates, out_dir / "plots")

    records = []
    for c in candidates:
        s = c.surrogate
        records.append(
            {
                "num_layers": c.num_layers,
                "topology": c.topology,
                "drc_passed": c.drc.passed,
                "is_pareto": c.is_pareto,
                "density_per_layer": s.density_per_layer_ff_per_um2,
                "q_5ghz": s.q_factor(5e9),
                "c_csub_ratio": s.c_total_ff / max(s.c_sub_ff, 1e-12),
                "surr": asdict(s),
            }
        )
    json_path = out_dir / "pareto_search_results.json"
    json_path.write_text(json.dumps(records, indent=2), encoding="utf-8")

    print(f"Evaluated {len(candidates)} candidates ({len(pareto)} Pareto-optimal) on {args.stackup}:")
    print(f"{'L':>2s} | {'Topology':22s} | {'C/A/L':>6s} | {'Rs(Ohm)':>7s} | {'Q@5GHz':>8s} | {'C/Csub':>6s} | {'Lat/Area/Frg':>15s}")
    print("-" * 82)
    for c in sorted(pareto, key=lambda x: x.surrogate.density_per_layer_ff_per_um2, reverse=True):
        s = c.surrogate
        c_csub = s.c_total_ff / max(s.c_sub_ff, 1e-12)
        mix = f"{s.lat_frac*100:4.1f}/{s.area_frac*100:4.1f}/{s.fringe_frac*100:4.1f}"
        print(
            f"{c.num_layers:2d} | {c.topology:22s} | {s.density_per_layer_ff_per_um2:6.3f} | "
            f"{s.r_series_ohm:7.4f} | {s.q_factor(5e9):8.1f} | {c_csub:6.2f} | {mix:>15s}"
        )
    print(f"Saved JSON: {json_path}")
    print(f"Saved SVGs: {', '.join(str(p) for p in svgs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

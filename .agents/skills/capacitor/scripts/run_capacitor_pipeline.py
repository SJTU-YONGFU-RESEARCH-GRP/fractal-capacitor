"""End-to-end single-structure generate -> DRC -> simulate -> render -> regress pipeline."""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

from gds_chunks import split_large_gds
from momcap.database import TopologyDatabase
from momcap.drc import check_drc
from momcap.export_gds import export_gds
from momcap.geometry.compact_comb import generate_compact_comb_mom
from momcap.geometry.declarative import compile_topology_spec
from momcap.geometry.dense_tab_comb import generate_dense_tab_comb_mom
from momcap.geometry.dual_spiral import generate_dual_spiral_mom
from momcap.geometry.fingers import generate_finger_mom
from momcap.geometry.kaust_fractal_tree import generate_kaust_fractal_tree_mom
from momcap.geometry.kaust_woven import generate_kaust_woven_mom
from momcap.geometry.multi_tab_comb import generate_multi_tab_comb_mom
from momcap.geometry.native_pitch_comb import generate_native_pitch_comb_mom
from momcap.geometry.via_tab_comb import generate_via_tab_comb_mom
from momcap.geometry.via_wall_comb import generate_via_wall_comb_mom
from momcap.geometry.fractals import (
    generate_cross_fractal_mom,
    generate_hilbert_dense_mom,
    generate_hilbert_mom,
    generate_hilbert_woven_mom,
    generate_peano_mom,
)
from momcap.geometry.voxel_search import generate_voxel_mom
from momcap.optimize import optimize_voxel_sa
from momcap.render_gds import is_klayout_available, render_gds_4panel, render_gds_to_image
from momcap.solvers.devicecad_backend import DeviceCADConfig, run_devicecad
from momcap.solvers.openems_backend import OpenEMSConfig, run_openems
from momcap.stackup import get_stackup_preset
from momcap.surrogate import evaluate_surrogate


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate, simulate, render, and regress a MOM capacitor.")
    parser.add_argument(
        "--topology",
        default="hilbert_alternating",
        choices=[
            "fingers_aligned",
            "fingers_alternating",
            "fingers_staggered",
            "compact_comb",
            "via_tab_comb",
            "multi_tab_comb",
            "dense_tab_comb",
            "native_pitch_comb",
            "via_wall_comb",
            "dual_spiral",
            "kaust_woven",
            "kaust_fractal_tree",
            "hilbert_aligned",
            "hilbert_alternating",
            "hilbert_dense",
            "hilbert_woven",
            "peano_aligned",
            "peano_alternating",
            "cross_aligned",
            "cross_alternating",
            "voxel_woven",
            "voxel_checkerboard",
            "sa_voxel",
        ],
    )
    parser.add_argument("--layers", type=int, default=3, choices=[1, 2, 3])
    parser.add_argument("--stackup", default="freepdk45_m1_m3")
    parser.add_argument("--order", type=int, default=None, help="Fractal order (Hilbert 1..6, Peano 1..4)")
    parser.add_argument("--depth", type=int, default=None, help="Cross-fractal recursion depth (1..5)")
    parser.add_argument("--out-dir", default="outputs/capacitor_skill")
    parser.add_argument(
        "--spec",
        default=None,
        help="Path to a declarative JSON topology spec (bypasses hardcoded .py generators)",
    )
    parser.add_argument(
        "--db",
        default="outputs/db/catalog.jsonl",
        help="Cumulative topology database JSONL path",
    )
    parser.add_argument(
        "--novelty-threshold",
        type=float,
        default=0.12,
        help="Minimum structural signature distance for novelty metric",
    )
    parser.add_argument(
        "--min-density",
        type=float,
        default=0.5,
        help="Minimum density/L (fF/um2/L) floor required for DB acceptance",
    )
    parser.add_argument(
        "--require-pareto-or-novel",
        action="store_true",
        help="Fail unless candidate expands 3D Pareto hypervolume or meets novelty threshold",
    )
    parser.add_argument(
        "--require-beat-baseline",
        action="store_true",
        help="Fail if density/L does not exceed matched-footprint finger baseline",
    )
    parser.add_argument("--dry-run", action="store_true", help="Skip external EM solver execution")
    parser.add_argument("--skip-pytest", action="store_true", help="Skip pytest regression run")
    args = parser.parse_args()

    stk = get_stackup_preset(args.stackup, num_layers=args.layers)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    topo = args.topology
    if args.spec:
        layout = compile_topology_spec(args.spec, stk)
        topo = str(layout.metadata.get("topology", Path(args.spec).stem))
    elif topo.startswith("fingers_"):
        layout = generate_finger_mom(stk, num_fingers=12, finger_length_um=4.0, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo == "compact_comb":
        layout = generate_compact_comb_mom(stk, num_fingers=12, finger_length_um=4.0)
    elif topo == "via_tab_comb":
        layout = generate_via_tab_comb_mom(stk, num_fingers=12, finger_length_um=4.0)
    elif topo == "multi_tab_comb":
        layout = generate_multi_tab_comb_mom(stk, num_fingers=12, finger_length_um=4.0)
    elif topo == "dense_tab_comb":
        layout = generate_dense_tab_comb_mom(stk, num_fingers=12, finger_length_um=4.0)
    elif topo == "native_pitch_comb":
        layout = generate_native_pitch_comb_mom(stk, core_width_um=2.0, finger_length_um=4.0)
    elif topo == "via_wall_comb":
        layout = generate_via_wall_comb_mom(stk, num_fingers=12, finger_length_um=4.0)
    elif topo == "dual_spiral":
        layout = generate_dual_spiral_mom(stk, size_um=4.0)
    elif topo == "kaust_woven":
        layout = generate_kaust_woven_mom(stk, size_um=4.0)
    elif topo == "kaust_fractal_tree":
        layout = generate_kaust_fractal_tree_mom(stk, size_um=4.0)
    elif topo == "hilbert_woven":
        layout = generate_hilbert_woven_mom(stk, size_cells=33)
    elif topo == "hilbert_dense":
        layout = generate_hilbert_dense_mom(stk, order=3, z_mode="alternating" if args.layers > 1 else "aligned")
    elif topo.startswith("hilbert_"):
        layout = generate_hilbert_mom(stk, order=args.order or 3, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo.startswith("peano_"):
        layout = generate_peano_mom(stk, order=args.order or 2, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo.startswith("cross_"):
        layout = generate_cross_fractal_mom(stk, depth=args.depth or 3, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo == "voxel_woven":
        layout = generate_voxel_mom(stk, size=13, pattern="woven")
    elif topo == "voxel_checkerboard":
        layout = generate_voxel_mom(stk, size=13, pattern="checkerboard")
    else:
        layout = optimize_voxel_sa(stk, size=11, steps=40, objective="density").layout

    drc = check_drc(layout, stk)
    print(f"Structure: {layout.name} | {drc.summary()}")
    db = TopologyDatabase(args.db)
    if not drc.passed:
        from momcap.surrogate import SurrogateResult

        empty_surr = SurrogateResult(0.0, 0.0, 0.0, 0.0, 0.0, 1e6, max(layout.footprint_area_um2, 1e-6), 0.0, args.layers)
        db.evaluate_and_record(
            layout,
            drc,
            empty_surr,
            topo,
            novelty_threshold=args.novelty_threshold,
            min_density_per_layer=args.min_density,
            record=True,
        )
        sys.exit(1)

    surr = evaluate_surrogate(layout, stk)
    rec = db.evaluate_and_record(
        layout,
        drc,
        surr,
        topo,
        novelty_threshold=args.novelty_threshold,
        min_density_per_layer=args.min_density,
        record=True,
    )
    print(
        f"DB Gate: accepted={rec.accepted} ({rec.reason}), novelty={rec.novelty:.3f}, "
        f"hv_gain={rec.hv_gain:.6f} | DB summary={db.summary()}"
    )
    if args.require_pareto_or_novel and not rec.accepted:
        print(
            f"FAIL: {topo} rejected by Pareto/Novelty gate ({rec.reason}, "
            f"novelty={rec.novelty:.3f} < {args.novelty_threshold:.3f}, hv_gain={rec.hv_gain:.6f}).",
            file=sys.stderr,
        )
        sys.exit(1)
    print(
        f"Surrogate: C_tot={surr.c_total_ff:.3f} fF, C/A={surr.density_ff_per_um2:.3f} fF/um2, "
        f"density/L={surr.density_per_layer_ff_per_um2:.3f} fF/um2/L "
        f"(Lat={100*surr.lat_frac:.1f}%, Area={100*surr.area_frac:.1f}%, Frg={100*surr.fringe_frac:.1f}%), "
        f"Rs={surr.r_series_ohm:.2f} Ohm, Q@5GHz={surr.q_factor(5e9):.1f}"
    )

    # Compare density/L against matched-footprint finger baseline
    side_um = math.sqrt(max(surr.footprint_area_um2, 1.0))
    pitch_um = max(l.min_width_um for l in stk.layers) + max(l.min_spacing_um for l in stk.layers)
    base_z = "alternating" if args.layers > 1 else "aligned"
    base_n = max(4, int(round(side_um / pitch_um)))
    base_len = max(1.0, side_um - 0.4)
    base_layout = generate_finger_mom(stk, num_fingers=base_n, finger_length_um=base_len, z_mode=base_z)  # type: ignore[arg-type]
    base_surr = evaluate_surrogate(base_layout, stk)
    delta_pct = 100.0 * (surr.density_per_layer_ff_per_um2 - base_surr.density_per_layer_ff_per_um2) / max(
        base_surr.density_per_layer_ff_per_um2, 1e-9
    )
    print(
        f"Baseline (fingers_{base_z}, N={base_n}): density/L={base_surr.density_per_layer_ff_per_um2:.3f} fF/um2/L "
        f"| Delta={delta_pct:+.1f}%"
    )
    if args.require_beat_baseline and surr.density_per_layer_ff_per_um2 <= base_surr.density_per_layer_ff_per_um2:
        print(
            f"FAIL: density/L ({surr.density_per_layer_ff_per_um2:.3f}) did not exceed "
            f"baseline ({base_surr.density_per_layer_ff_per_um2:.3f}).",
            file=sys.stderr,
        )
        sys.exit(1)

    gds_path = export_gds(layout, stk, out_dir / f"{layout.name}.gds")
    print(f"GDSII: {gds_path}")
    if is_klayout_available():
        png_path = render_gds_to_image(gds_path, out_dir / f"{layout.name}.png", stackup=stk)
        png_4p = render_gds_4panel(gds_path, out_dir / f"{layout.name}_4panel.png", stackup=stk)
        print(f"Rendered PNG: {png_path} | 4-Panel: {png_4p}")

    oems = run_openems(layout, stk, out_dir / "openems", cfg=OpenEMSConfig(), dry_run=args.dry_run)
    dcad = run_devicecad(
        layout,
        stk,
        out_dir / "devicecad",
        cfg=DeviceCADConfig(ablate_layers=(args.layers > 1)),
        dry_run=args.dry_run,
    )
    print(f"Solver jobs: openEMS={oems.script_path} | DeviceCAD={dcad.config_path}")

    manifests = split_large_gds(out_dir)
    for manifest in manifests:
        print(f"Split large GDS for git check-in: {manifest}")

    if not args.skip_pytest:
        subprocess.run([sys.executable, "-m", "pytest", "-v"], check=True)


if __name__ == "__main__":
    main()

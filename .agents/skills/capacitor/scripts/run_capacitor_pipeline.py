"""End-to-end single-structure generate -> DRC -> simulate -> render -> regress pipeline."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from momcap.drc import check_drc
from momcap.export_gds import export_gds
from momcap.geometry.fingers import generate_finger_mom
from momcap.geometry.fractals import (
    generate_cross_fractal_mom,
    generate_hilbert_mom,
    generate_peano_mom,
)
from momcap.geometry.voxel_search import generate_voxel_mom
from momcap.optimize import optimize_voxel_sa
from momcap.render_gds import is_klayout_available, render_gds_to_image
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
            "hilbert_aligned",
            "hilbert_alternating",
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
    parser.add_argument("--out-dir", default="outputs/capacitor_skill")
    parser.add_argument("--dry-run", action="store_true", help="Skip external EM solver execution")
    parser.add_argument("--skip-pytest", action="store_true", help="Skip pytest regression run")
    args = parser.parse_args()

    stk = get_stackup_preset(args.stackup, num_layers=args.layers)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    topo = args.topology
    if topo.startswith("fingers_"):
        layout = generate_finger_mom(stk, num_fingers=12, finger_length_um=4.0, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo.startswith("hilbert_"):
        layout = generate_hilbert_mom(stk, order=3, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo.startswith("peano_"):
        layout = generate_peano_mom(stk, order=2, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo.startswith("cross_"):
        layout = generate_cross_fractal_mom(stk, depth=3, z_mode=topo.split("_", 1)[1])  # type: ignore[arg-type]
    elif topo == "voxel_woven":
        layout = generate_voxel_mom(stk, size=13, pattern="woven")
    elif topo == "voxel_checkerboard":
        layout = generate_voxel_mom(stk, size=13, pattern="checkerboard")
    else:
        layout = optimize_voxel_sa(stk, size=11, steps=40, objective="density").layout

    drc = check_drc(layout, stk)
    print(f"Structure: {layout.name} | {drc.summary()}")
    if not drc.passed:
        sys.exit(1)

    surr = evaluate_surrogate(layout, stk)
    print(
        f"Surrogate: C_tot={surr.c_total_ff:.3f} fF, C/A={surr.density_ff_per_um2:.3f} fF/um2 "
        f"(Lat={100*surr.lat_frac:.1f}%, Area={100*surr.area_frac:.1f}%, Frg={100*surr.fringe_frac:.1f}%), "
        f"Rs={surr.r_series_ohm:.2f} Ohm, Q@5GHz={surr.q_factor(5e9):.1f}"
    )

    gds_path = export_gds(layout, stk, out_dir / f"{layout.name}.gds")
    print(f"GDSII: {gds_path}")
    if is_klayout_available():
        png_path = render_gds_to_image(gds_path, out_dir / f"{layout.name}.png", stackup=stk)
        print(f"Rendered PNG: {png_path}")

    oems = run_openems(layout, stk, out_dir / "openems", cfg=OpenEMSConfig(), dry_run=args.dry_run)
    dcad = run_devicecad(
        layout,
        stk,
        out_dir / "devicecad",
        cfg=DeviceCADConfig(ablate_layers=(args.layers > 1)),
        dry_run=args.dry_run,
    )
    print(f"Solver jobs: openEMS={oems.script_path} | DeviceCAD={dcad.config_path}")

    if not args.skip_pytest:
        subprocess.run([sys.executable, "-m", "pytest", "-v"], check=True)


if __name__ == "__main__":
    main()

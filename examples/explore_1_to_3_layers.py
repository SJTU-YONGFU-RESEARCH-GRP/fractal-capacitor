"""End-to-end 1-to-3-layer MOM capacitor exploration script."""

from __future__ import annotations

import argparse
from pathlib import Path

from momcap.export_gds import export_gds
from momcap.optimize import optimize_voxel_sa, plot_pareto_summary, sweep_topologies
from momcap.render_gds import is_klayout_available, render_gds_to_image
from momcap.solvers.devicecad_backend import DeviceCADConfig, run_devicecad
from momcap.solvers.openems_backend import OpenEMSConfig, run_openems
from momcap.stackup import get_stackup_preset


def main() -> None:
    parser = argparse.ArgumentParser(description="Explore 1-3 layer fractal & algorithmic MOM capacitors.")
    parser.add_argument(
        "--stackup",
        default="freepdk45_m1_m3",
        choices=["freepdk45_m1_m3", "freepdk45_m2_m4", "generic_3layer"],
        help="Target BEOL stackup preset",
    )
    parser.add_argument("--out-dir", default="outputs", help="Directory for GDS, plots, and solver jobs")
    parser.add_argument("--sa-steps", type=int, default=40, help="Simulated annealing steps for 3L voxel search")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate GDSII, Pareto plot, and solver scripts without invoking external EM binaries",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stackup = get_stackup_preset(args.stackup, num_layers=3)

    print(f"Stackup: {stackup.name} ({stackup.description})")
    candidates = sweep_topologies(stackup, layers_list=(1, 2, 3))

    # Add a 3-layer SA-optimized voxel candidate
    sa_cand = optimize_voxel_sa(stackup, size=11, steps=args.sa_steps, objective="density")
    candidates.append(sa_cand)

    # Print comparison table
    header = (
        f"{'Layers':<6} {'Topology':<22} {'DRC':<5} {'C_tot(fF)':>9} "
        f"{'C/A(fF/um2)':>11} {'Lat%':>6} {'Area%':>6} {'Frg%':>6} {'Rs(Ohm)':>8} {'Q@5GHz':>7} {'Pareto':>6}"
    )
    print("\n" + header)
    print("-" * len(header))
    for c in sorted(candidates, key=lambda x: (x.num_layers, -x.surrogate.density_ff_per_um2)):
        s = c.surrogate
        print(
            f"{c.num_layers:<6} {c.topology:<22} {'PASS' if c.drc.passed else 'FAIL':<5} "
            f"{s.c_total_ff:9.3f} {s.density_ff_per_um2:11.3f} "
            f"{100 * s.lat_frac:6.1f} {100 * s.area_frac:6.1f} {100 * s.fringe_frac:6.1f} "
            f"{s.r_series_ohm:8.2f} {s.q_factor(5e9):7.1f} {'*' if c.is_pareto else '':>6}"
        )

    plot_path = plot_pareto_summary(candidates, out_dir / "pareto_1_to_3_layers.png")
    print(f"\nSaved Pareto & breakdown plot to: {plot_path}")

    # Export top candidate per layer count to GDSII and prepare solver jobs
    for n_l in (1, 2, 3):
        layer_cands = [c for c in candidates if c.num_layers == n_l and c.drc.passed]
        if not layer_cands:
            continue
        best = max(layer_cands, key=lambda c: c.surrogate.density_ff_per_um2)
        sub_stk = stackup.slice_layers(n_l)
        gds_path = export_gds(best.layout, sub_stk, out_dir / f"best_{n_l}L_{best.topology}.gds")
        oems = run_openems(
            best.layout,
            sub_stk,
            out_dir / f"solver_openems_{n_l}L",
            cfg=OpenEMSConfig(),
            dry_run=args.dry_run,
        )
        dcad = run_devicecad(
            best.layout,
            sub_stk,
            out_dir / f"solver_devicecad_{n_l}L",
            cfg=DeviceCADConfig(ablate_layers=(n_l > 1)),
            dry_run=args.dry_run,
        )
        print(
            f"[{n_l}L Best: {best.topology}] GDS={gds_path} | "
            f"openEMS={oems.script_path} | DeviceCAD={dcad.config_path}"
        )

    # Render representative 1-3L GDSII layouts to PNGs if KLayout is available
    if is_klayout_available():
        img_dir = out_dir / "images"
        img_dir.mkdir(parents=True, exist_ok=True)
        showcase_topos = {
            "fingers_aligned",
            "fingers_alternating",
            "hilbert_alternating",
            "peano_alternating",
            "cross_alternating",
            "voxel_woven",
        }
        rendered_count = 0
        for c in candidates:
            if not c.drc.passed:
                continue
            if c.num_layers == 3 and c.topology in showcase_topos or (c.num_layers in (1, 2) and c.topology == "fingers_aligned"):
                sub_stk = stackup.slice_layers(c.num_layers)
                gds_p = export_gds(c.layout, sub_stk, out_dir / "gds" / f"{c.num_layers}L_{c.topology}.gds")
                png_p = render_gds_to_image(gds_p, img_dir / f"{c.num_layers}L_{c.topology}.png", stackup=sub_stk)
                rendered_count += 1
        print(f"Rendered {rendered_count} GDS layout images to: {img_dir}")


if __name__ == "__main__":
    main()

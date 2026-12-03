"""Unit tests for analytical surrogate scaling, optimization, GDS export, and solver backends."""

from __future__ import annotations

from pathlib import Path

from momcap.export_gds import export_gds
from momcap.geometry.fingers import generate_finger_mom
from momcap.optimize import optimize_voxel_sa, plot_multi_objective_pareto, sweep_topologies
from momcap.render_gds import is_klayout_available, render_gds_to_image
from momcap.solvers.devicecad_backend import DeviceCADConfig, parse_devicecad_cap_matrix, run_devicecad
from momcap.solvers.openems_backend import OpenEMSConfig, run_openems
from momcap.stackup import get_stackup_preset
from momcap.surrogate import evaluate_surrogate


def test_surrogate_layer_scaling() -> None:
    stk1 = get_stackup_preset("generic_3layer", num_layers=1)
    stk2 = get_stackup_preset("generic_3layer", num_layers=2)
    stk3 = get_stackup_preset("generic_3layer", num_layers=3)

    f1 = generate_finger_mom(stk1, num_fingers=10, finger_length_um=5.0, z_mode="aligned")
    f2_aligned = generate_finger_mom(stk2, num_fingers=10, finger_length_um=5.0, z_mode="aligned")
    f3_aligned = generate_finger_mom(stk3, num_fingers=10, finger_length_um=5.0, z_mode="aligned")
    f2_alt = generate_finger_mom(stk2, num_fingers=10, finger_length_um=5.0, z_mode="alternating")

    s1 = evaluate_surrogate(f1, stk1)
    s2_al = evaluate_surrogate(f2_aligned, stk2)
    s3_al = evaluate_surrogate(f3_aligned, stk3)
    s2_alt = evaluate_surrogate(f2_alt, stk2)

    # 1L has zero inter-layer overlap area capacitance
    assert s1.c_area_ff == 0.0
    # Aligned 2L and 3L scale C_lat linearly with layer count (symmetric stackup)
    assert abs(s2_al.c_lat_ff / s1.c_lat_ff - 2.0) < 1e-6
    assert abs(s3_al.c_lat_ff / s1.c_lat_ff - 3.0) < 1e-6
    assert s2_al.c_area_ff == 0.0
    # Alternating 2L introduces substantial vertical C_area
    assert s2_alt.c_area_ff > 0.0
    assert s2_alt.c_total_ff > s2_al.c_total_ff


def test_sweep_and_sa_optimization() -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    results = sweep_topologies(stk, layers_list=(1, 2, 3), hilbert_order=2, peano_order=1, cross_depth=2)
    assert len(results) > 10
    assert all(r.drc.passed for r in results)
    assert any(r.is_pareto for r in results)

    sa_res = optimize_voxel_sa(stk.slice_layers(2), size=9, steps=20, objective="density", seed=7)
    assert sa_res.drc.passed
    assert sa_res.surrogate.c_total_ff > 0.0


def test_multi_objective_search_and_plots(tmp_path: Path) -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    results = sweep_topologies(stk, layers_list=(1, 3), include_extended=True)
    assert any(r.topology == "dual_spiral" for r in results)
    assert any(r.topology == "kaust_woven" for r in results)
    assert all(r.drc.passed for r in results)

    for obj in ("c_sub_ratio", "fom_rf"):
        sa_res = optimize_voxel_sa(stk, size=9, steps=15, objective=obj, seed=11)  # type: ignore[arg-type]
        assert sa_res.drc.passed
        assert sa_res.surrogate.c_total_ff > 0.0

    svgs = plot_multi_objective_pareto(results, tmp_path / "search_plots")
    assert len(svgs) == 2
    assert all(p.exists() and p.stat().st_size > 500 for p in svgs)


def test_gds_and_solver_dry_run_export(tmp_path: Path) -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=2)
    layout = generate_finger_mom(stk, num_fingers=6, finger_length_um=2.0, z_mode="aligned")

    gds_file = export_gds(layout, stk, tmp_path / "test_cap.gds")
    assert gds_file.exists()
    assert gds_file.stat().st_size > 100

    oems_res = run_openems(layout, stk, tmp_path / "openems_sim", cfg=OpenEMSConfig(), dry_run=True)
    assert not oems_res.executed
    assert oems_res.script_path.exists()
    assert (tmp_path / "openems_sim" / "geometry.json").exists()

    dcad_res = run_devicecad(
        layout,
        stk,
        tmp_path / "devicecad_sim",
        cfg=DeviceCADConfig(ablate_layers=True),
        dry_run=True,
    )
    assert not dcad_res.executed
    assert dcad_res.config_path.exists()
    assert dcad_res.gds_path.exists()

    c11, c12, c22 = parse_devicecad_cap_matrix({"matrix_ff": [[12.5, -10.0], [-10.0, 12.8]]})
    assert c11 == 12.5 and c12 == -10.0 and c22 == 12.8

    if is_klayout_available():
        png_path = render_gds_to_image(gds_file, tmp_path / "test_cap.png", stackup=stk, width=640, height=480)
        assert png_path.exists()
        assert png_path.stat().st_size > 1000


def test_surrogate_physical_invariants() -> None:
    import math

    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    layout = generate_finger_mom(stk, num_fingers=10, finger_length_um=5.0, z_mode="aligned")
    res = evaluate_surrogate(layout, stk)
    assert math.isclose(res.c_total_ff, res.c_lat_ff + res.c_area_ff + res.c_fringe_ff, rel_tol=1e-9)
    assert res.c_area_ff == 0.0
    assert res.r_series_ohm > 0.0 and res.c_sub_ff > 0.0
    expected_q = 1.0 / (2.0 * math.pi * 5e9 * res.c_total_ff * 1e-15 * res.r_series_ohm)
    assert math.isclose(res.q_factor(5e9), expected_q, rel_tol=1e-9)

"""Tests for declarative topology IR, cumulative database, novelty, and ablation."""

from __future__ import annotations

from pathlib import Path

from momcap.ablation import run_ablation_experiment
from momcap.database import TopologyDatabase, compute_hypervolume_3d
from momcap.drc import check_drc
from momcap.geometry.declarative import compile_topology_spec
from momcap.stackup import get_stackup_preset
from momcap.surrogate import evaluate_surrogate


def test_declarative_tiling_and_lsystem_drc(tmp_path: Path) -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)

    tiling_spec = {
        "name": "test_mirror_mesh",
        "mode": "unit_cell_tiling",
        "num_layers": 3,
        "cell_size": 4,
        "nx": 1,
        "ny": 2,
        "symmetry": "mirror_y",
        "z_invert_odd": True,
        "cells": [
            {"layer": 0, "x": 0, "y": 0, "terminal": "+"},
            {"layer": 0, "x": 1, "y": 0, "terminal": "+"},
            {"layer": 0, "x": 2, "y": 0, "terminal": "-"},
            {"layer": 0, "x": 3, "y": 0, "terminal": "-"},
        ],
    }
    layout_t = compile_topology_spec(tiling_spec, stk)
    drc_t = check_drc(layout_t, stk)
    assert drc_t.passed, drc_t.summary()
    surr_t = evaluate_surrogate(layout_t, stk)
    assert surr_t.c_total_ff > 0.0

    lsys_spec = {
        "name": "test_lsys_peano",
        "mode": "lsystem",
        "num_layers": 2,
        "axiom": "F",
        "rules": {"F": "F+F-F-F+F"},
        "order": 1,
        "z_mode": "alternating",
    }
    layout_l = compile_topology_spec(lsys_spec, stk.slice_layers(2))
    drc_l = check_drc(layout_l, stk.slice_layers(2))
    assert drc_l.passed, drc_l.summary()


def test_hypervolume_and_database_gating(tmp_path: Path) -> None:
    hv1 = compute_hypervolume_3d([(0.5, 0.5, 0.5)])
    assert abs(hv1 - 0.125) < 1e-9
    hv2 = compute_hypervolume_3d([(0.5, 0.5, 0.5), (0.8, 0.4, 0.6)])
    assert hv2 > hv1

    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    db = TopologyDatabase(tmp_path / "catalog.jsonl")

    spec_a = {
        "name": "cell_a",
        "mode": "unit_cell_tiling",
        "num_layers": 3,
        "cell_size": 4,
        "nx": 1,
        "ny": 2,
        "symmetry": "mirror_y",
        "cells": [
            {"layer": 0, "x": 0, "y": 0, "terminal": "+"},
            {"layer": 0, "x": 1, "y": 0, "terminal": "+"},
            {"layer": 0, "x": 2, "y": 0, "terminal": "-"},
            {"layer": 0, "x": 3, "y": 0, "terminal": "-"},
        ],
    }
    la = compile_topology_spec(spec_a, stk)
    # Default density floor (> 0.5 fF/um2/L) rejects sparse unit-cell tilings
    rec_low = db.evaluate_and_record(la, check_drc(la, stk), evaluate_surrogate(la, stk), "cell_a_low")
    assert not rec_low.accepted
    assert rec_low.reason == "BELOW_DENSITY_FLOOR"

    # Native-pitch mortise-tenon clears the 0.5 fF/um2/L floor and expands Pareto HV
    spec_mt = {
        "name": "mortise_tenon_test",
        "mode": "mortise_tenon",
        "num_layers": 3,
        "nx": 2,
        "ny": 1,
        "cell_width_um": 5.6,
        "cell_height_um": 11.4,
        "wall_width_um": 0.11,
        "spine_width_um": 0.11,
        "recess_um": 0.01,
    }
    lmt = compile_topology_spec(spec_mt, stk)
    drc_mt = check_drc(lmt, stk)
    assert drc_mt.passed
    rec_mt = db.evaluate_and_record(lmt, drc_mt, evaluate_surrogate(lmt, stk), "mortise_tenon_test")
    assert rec_mt.accepted
    assert rec_mt.reason == "PARETO_HV_GAIN"
    assert rec_mt.density_per_layer > 0.5

    # With floor=0.0, cell_a is accepted and re-evaluating it is rejected as redundant
    rec_a = db.evaluate_and_record(
        la, check_drc(la, stk), evaluate_surrogate(la, stk), "cell_a", min_density_per_layer=0.0
    )
    assert rec_a.accepted
    assert rec_a.reason == "PARETO_HV_GAIN"

    rec_dup = db.evaluate_and_record(
        la, check_drc(la, stk), evaluate_surrogate(la, stk), "cell_a_dup", min_density_per_layer=0.0
    )
    assert not rec_dup.accepted
    assert rec_dup.reason == "REDUNDANT_DOMINATED"


def test_ablation_smoke(tmp_path: Path) -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    traces = run_ablation_experiment(stk, budget=4, seed=7, out_dir=tmp_path / "ablation")
    assert len(traces) == 3
    assert (tmp_path / "ablation" / "ablation_comparison.json").exists()
    assert (tmp_path / "ablation" / "plots" / "ablation_hv_diversity.svg").exists()


def test_algorithmic_ir_modes_drc() -> None:
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    specs = [
        {"name": "t_rp", "mode": "recursive_partition", "num_layers": 3, "size_um": 6.0, "max_depth": 2},
        {"name": "t_cl", "mode": "coupled_lsystem", "num_layers": 3, "size_um": 6.0, "auto_order": True},
        {"name": "t_fm", "mode": "field_mst", "num_layers": 3, "size_um": 6.0, "field_modes": ["vortex", "dipole", "harmonic"]},
    ]
    for sp in specs:
        layout = compile_topology_spec(sp, stk)
        drc = check_drc(layout, stk)
        assert drc.passed, f"{sp['name']}: {drc.summary()}"
        assert drc.plus_components == 1 and drc.minus_components == 1
        res = evaluate_surrogate(layout, stk)
        assert res.density_per_layer_ff_per_um2 > 0.35

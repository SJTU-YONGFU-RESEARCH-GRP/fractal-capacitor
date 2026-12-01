"""Unit tests for 1-to-3-layer geometry generators and DRC/connectivity checks."""

from __future__ import annotations

import numpy as np
import pytest

from momcap.drc import check_drc
from momcap.geometry.compact_comb import generate_compact_comb_mom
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
from momcap.geometry.voxel_search import generate_voxel_mom, mutate_voxel_grid
from momcap.stackup import get_stackup_preset


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
@pytest.mark.parametrize("z_mode", ["aligned", "alternating", "staggered"])
def test_fingers_drc_clean(preset: str, n_layers: int, z_mode: str) -> None:
    if n_layers == 1 and z_mode != "aligned":
        return
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_finger_mom(stk, num_fingers=8, finger_length_um=3.0, z_mode=z_mode)  # type: ignore[arg-type]
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_compact_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_compact_comb_mom(stk, num_fingers=10, finger_length_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_via_tab_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_via_tab_comb_mom(stk, num_fingers=10, finger_length_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_multi_tab_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_multi_tab_comb_mom(stk, num_fingers=10, finger_length_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_dense_tab_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_dense_tab_comb_mom(stk, num_fingers=10, finger_length_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_via_wall_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_via_wall_comb_mom(stk, num_fingers=8, finger_length_um=2.5)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_native_pitch_comb_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_native_pitch_comb_mom(stk, core_width_um=3.0, finger_length_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_dual_spiral_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_dual_spiral_mom(stk, size_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_hilbert_woven_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_hilbert_woven_mom(stk, size_cells=33)
    report = check_drc(layout, stk)
    assert report.passed, report.summary()
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("n_layers", [1, 2, 3])
@pytest.mark.parametrize("z_mode", ["aligned", "alternating", "rotated"])
def test_hilbert_peano_cross_drc_clean(n_layers: int, z_mode: str) -> None:
    if n_layers == 1 and z_mode != "aligned":
        return
    stk = get_stackup_preset("freepdk45_m1_m3", num_layers=n_layers)

    for layout in (
        generate_hilbert_mom(stk, order=2, z_mode=z_mode),  # type: ignore[arg-type]
        generate_hilbert_dense_mom(stk, order=2, z_mode=z_mode),  # type: ignore[arg-type]
        generate_peano_mom(stk, order=1, z_mode=z_mode),  # type: ignore[arg-type]
        generate_cross_fractal_mom(stk, depth=2, z_mode=z_mode),  # type: ignore[arg-type]
    ):
        report = check_drc(layout, stk)
        assert report.passed, f"{layout.name}: {report.summary()}"
        assert report.plus_components == 1
        assert report.minus_components == 1


@pytest.mark.parametrize("n_layers", [1, 2, 3])
@pytest.mark.parametrize("pattern", ["woven", "checkerboard"])
def test_voxel_generators_drc_clean(n_layers: int, pattern: str) -> None:
    stk = get_stackup_preset("generic_3layer", num_layers=n_layers)
    layout = generate_voxel_mom(stk, size=11, pattern=pattern)  # type: ignore[arg-type]
    report = check_drc(layout, stk)
    assert report.passed, f"{layout.name}: {report.summary()}"
    assert report.plus_components == 1
    assert report.minus_components == 1


def test_voxel_roundtrip_and_mutation() -> None:
    stk = get_stackup_preset("generic_3layer", num_layers=2)
    layout = generate_voxel_mom(stk, size=11, pattern="woven")
    cell_um = max(
        max(l.min_width_um for l in stk.layers),
        max(l.min_spacing_um for l in stk.layers),
        *(v.size_um + 2.0 * v.min_enclosure_um for v in stk.vias),
    )
    grid, _ = layout.to_voxels(pitch_um=cell_um)
    assert grid.shape == (2, 11, 11)
    rng = np.random.default_rng(123)
    mutated = mutate_voxel_grid(grid, rng)
    assert mutated is not None


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_kaust_woven_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_kaust_woven_mom(stk, size_um=3.0)
    report = check_drc(layout, stk)
    assert report.passed, f"{layout.name}: {report.summary()}"
    assert report.plus_components == 1
    assert report.minus_components == 1


@pytest.mark.parametrize("preset", ["freepdk45_m1_m3", "generic_3layer"])
@pytest.mark.parametrize("n_layers", [1, 2, 3])
def test_kaust_fractal_tree_drc_clean(preset: str, n_layers: int) -> None:
    stk = get_stackup_preset(preset, num_layers=n_layers)
    layout = generate_kaust_fractal_tree_mom(stk, size_um=4.0)
    report = check_drc(layout, stk)
    assert report.passed, f"{layout.name}: {report.summary()}"
    assert report.plus_components == 1
    assert report.minus_components == 1

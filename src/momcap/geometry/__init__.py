"""1-to-3-layer MOM capacitor geometry representations and generators."""

from momcap.geometry.base import CapacitorLayout, Port, Rect, Via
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
from momcap.geometry.voxel_search import (
    generate_3d_checkerboard_grid,
    generate_3d_woven_grid,
    generate_voxel_mom,
    is_voxel_grid_valid,
    mutate_voxel_grid,
    voxel_grid_to_layout,
)

__all__ = [
    "CapacitorLayout",
    "Port",
    "Rect",
    "Via",
    "compile_topology_spec",
    "generate_compact_comb_mom",
    "generate_dense_tab_comb_mom",
    "generate_dual_spiral_mom",
    "generate_finger_mom",
    "generate_kaust_fractal_tree_mom",
    "generate_kaust_woven_mom",
    "generate_multi_tab_comb_mom",
    "generate_native_pitch_comb_mom",
    "generate_via_tab_comb_mom",
    "generate_via_wall_comb_mom",
    "generate_hilbert_dense_mom",
    "generate_hilbert_mom",
    "generate_hilbert_woven_mom",
    "generate_peano_mom",
    "generate_cross_fractal_mom",
    "generate_voxel_mom",
    "generate_3d_woven_grid",
    "generate_3d_checkerboard_grid",
    "is_voxel_grid_valid",
    "mutate_voxel_grid",
    "voxel_grid_to_layout",
]

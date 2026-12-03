"""Size-scaling study (10x10 to 100x100 um) for 1-3L MOM capacitors and REPORT.md generator."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from momcap.drc import check_drc
from momcap.export_gds import export_gds
from momcap.geometry.base import CapacitorLayout, Port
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
from momcap.plot_style import (
    ACCENT_PURPLE,
    BAR_EDGE,
    DARK_GREEN,
    FIGSIZE,
    LABEL_SIZE,
    LINEWIDTH_SECONDARY,
    ORANGE,
    PRIMARY_BLUE,
    PURPLE_CYCLE,
    SECONDARY_RED,
    TITLE_SIZE,
    apply_rcparams,
    apply_style,
)
from momcap.render_gds import is_klayout_available, render_gds_to_image
from momcap.solvers.devicecad_backend import DeviceCADConfig, is_devicecad_available, run_devicecad
from momcap.solvers.openems_backend import OpenEMSConfig, is_openems_available, run_openems
from momcap.stackup import StackupConfig, get_stackup_preset
from momcap.surrogate import SurrogateResult, evaluate_surrogate

TARGET_SIZES_UM = [10.0, 20.0, 35.0, 50.0, 100.0]

TOPOLOGY_DESCRIPTIONS: dict[str, str] = {
    "fingers_aligned": (
        "Classical parallel-plate interdigitated finger comb where all stacked metal layers share identical "
        "horizontal polarity (`+`/`-` aligned vertically). Maximizes same-layer lateral sidewall coupling "
        "$C_{\\text{lat}}$ (~81–87%) with zero vertical overlap $C_{\\text{area}}$."
    ),
    "fingers_alternating": (
        "Interdigitated finger comb with opposite polarity on adjacent metal layers (`M1`+, `M2`-, `M3`+ per finger column), "
        "bridged by outer vertical busbars. Harvests ~11% vertical $C_{\\text{area}}$ on top of $C_{\\text{lat}}$."
    ),
    "fingers_staggered": (
        "Interdigitated fingers shifted laterally by half a pitch on odd metal layers (`M2`) relative to `M1`/`M3`, "
        "trading direct vertical overlap for diagonal inter-layer fringing capacitance."
    ),
    "compact_comb": (
        "Alternating 3L comb with horizontal busbars shrunk to `w_min` and vias moved onto side vertical rails; "
        "outer fingers are polarity-flipped so the rail-to-finger gap actively contributes $C_{\\text{lat}}$."
    ),
    "via_tab_comb": (
        "Alternating comb using `min_width` vertical rails with corner via-landing tabs and guaranteed even finger count, "
        "reducing perimeter rail dead area while maintaining multi-layer via strapping."
    ),
    "multi_tab_comb": (
        "Alternating comb with `min_width` vertical rails and periodic distributed via-landing tabs along the rail length "
        "to lower series resistance $R_s$ relative to corner-only via tabs."
    ),
    "dense_tab_comb": (
        "Alternating comb packing via-landing tabs along `min_width` vertical rails at the tightest DRC-legal tab pitch "
        "(`pad_w + s_min`), achieving low $R_s$ (`0.15–0.22 Ω`) and high density/layer."
    ),
    "native_pitch_comb": (
        "3D Vernier interweave comb that packs each metal layer at its own native BEOL minimum pitch "
        "(`M1` at `0.065/0.065 µm`, `M2–M3` at `0.070/0.070 µm` on FreePDK45) with dense-tab vertical rails, "
        "achieving the highest density/layer (`0.582 fF/µm²/L` at 100×100 µm)."
    ),
    "via_wall_comb": (
        "3D cross-layer via-wall comb placing `M1–VIA1–M2–VIA2–M3` vertical electrode walls throughout the active core, "
        "harvesting via-to-via lateral capacitance through the ILD at the cost of coarser core pitch."
    ),
    "dual_spiral": (
        "180°-symmetric non-comb dual rectangular spiral using each layer's native minimum pitch with alternating "
        "cross-layer polarity and dense-tab vertical rail strapping; matches `native_pitch_comb` density (`0.582 fF/µm²/L`) "
        "with lower $R_s$ and structural symmetry."
    ),
    "kaust_woven": (
        "3D over-under woven lattice (`M1`/`M3` horizontal weft, `M2` vertical warp) tied at staggered checkerboard "
        "same-polarity via nodes; delivers ultra-low $R_s$ (`<0.01–0.05 Ω`) and peak RF quality factor $Q$."
    ),
    "kaust_fractal_tree": (
        "Complementary interlocking Hilbert-tree with a central Signal spine and outer Ground frame connected via "
        "`w_min`/`s_min` tree branches (`0` core vias) and alternating `M1–M3` polarity via dense-tab side rails."
    ),
    "hilbert_woven": (
        "3-layer orthogonal interwoven Hilbert fractal (`M1` horizontal, `M2` vertical, `M3` woven cross-strapping) "
        "achieving balanced $C_{\\text{lat}}$ (~78.5%) and vertical $C_{\\text{area}}$ (~7.1%) without comb rails."
    ),
    "hilbert_dense": (
        "Stride-4 interleaved Hilbert space-filling curve packed at `w_min`/`s_min` pitch with alternating layer polarity, "
        "increasing perimeter length and shifting ~25.6% of capacitance into $C_{\\text{fringe}}$."
    ),
    "hilbert_alternating": (
        "Classical space-filling Hilbert fractal with opposite polarity on adjacent metal layers, yielding a tunable "
        "coupling mix (~50% $C_{\\text{lat}}$, ~22% $C_{\\text{area}}$, ~28% $C_{\\text{fringe}}$) and ultra-low $R_s$."
    ),
    "peano_alternating": (
        "Recursive Peano space-filling fractal with alternating vertical polarity, maximizing edge/corner fringing "
        "(~31.2% $C_{\\text{fringe}}$) and achieving very high $Q$ due to parallel perimeter feeding."
    ),
    "cross_alternating": (
        "Symmetric cross-fractal tree with alternating `M1–M3` polarity, shifting ~27–28% of total capacitance into "
        "vertical parallel-plate $C_{\\text{area}}$ and ~28% into $C_{\\text{fringe}}$."
    ),
    "voxel_woven": (
        "3D woven voxel-grid capacitor generated by discrete unit-cell alternation across `M1–M3` with checkerboard "
        "via stitching, serving as the structured baseline for Simulated Annealing voxel search."
    ),
    "decl_meander_weave_3L": (
        "Declarative-IR (`unit_cell_tiling`) 3D alternating meander-weave with `mirror_y` symmetry, `z_invert_odd=true`, "
        "and core vias; discovered via the Pareto+Novelty gate (`Q@5GHz = 54527.0`, `novelty = 0.453`)."
    ),
    "decl_cross_lattice_3L": (
        "Declarative-IR (`unit_cell_tiling`) 3D interlocking cross-lattice with `mirror_y` symmetry, `z_invert_odd=true`, "
        "and core via strapping; expands the 3D Pareto hypervolume (`hv_gain = 0.000178`) in the ultra-high-$Q$ regime (`Q@5GHz = 102239.1`)."
    ),
    "decl_mortise_tenon_3L": (
        "Declarative-IR (`mortise_tenon`) 3D mortise-tenon interlocking array (Chen et al., DATE 2017) with shared `-` "
        "mortise outer walls, recessed `+` tenon central spine, and per-layer native-pitch (`M1: 0.065/0.065 µm`, "
        "`M2–M3: 0.070/0.070 µm`) cavity fingers; clears `density/L > 0.5 fF/µm²/L` (`0.515 fF/µm²/L`) while expanding "
        "the 3D Pareto hypervolume (`hv_gain = 0.016305`, `Q@5GHz = 784.1`)."
    ),
    "decl_hilbert_dual_3L": (
        "Declarative-IR (`routing_graph`) 3D Dual-Interleaved Hilbert + Planar-Dual Tree (order-5, `0.14 µm` native pitch) "
        "with full `M1/M3 ↔ M2` z-inversion and via-strapped perimeter busbars; achieves `1.915 fF/µm²` (`0.638 fF/µm²/L`, "
        "+18.7% over `fingers_alternating` at `10×10 µm`) with `16.0% C_area`, `17.0% C_fringe`, `Q@5GHz = 1759.4`, and "
        "expands 3D Pareto hypervolume by `hv_gain = 0.092970`."
    ),
    "decl_field_mst_3L": (
        "Declarative-IR (`field_mst`) equipotential contour Minimum Spanning Tree (`vortex`, `dipole`, `harmonic`) paired "
        "with its guaranteed-connected planar-dual counter-electrode at native pitch (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`); "
        "achieves `2.014 fF/µm²` (`0.671 fF/µm²/L`, +19.8% over `fingers_alternating`) with `Q@5GHz = 828.2` (`hv_gain = 0.016256`)."
    ),
    "decl_field_mst_zinv_3L": (
        "Declarative-IR (`field_mst` with `z_invert_odd=true`) equipotential MST with odd-layer polarity inversion (`M1/M3 ↔ M2`); "
        "boosts vertical `C_area` to `7.2%`, achieving `2.128 fF/µm²` (`0.709 fF/µm²/L`, +26.6% over `fingers_alternating`) and "
        "`C/C_sub = 42.7` with `Q@5GHz = 783.9` (`hv_gain = 0.037320`)."
    ),
    "decl_multigrid_mst_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=3`, `z_invert_odd=true`) parallel-fed 3-column equipotential MST separated by "
        "via-strapped internal (`-`, `+`) busbar spines; cuts `R_s` to `0.02 Ω` and raises `Q@5GHz` to `1879.6` at `1.980 fF/µm²` "
        "(`0.660 fF/µm²/L`, `novelty = 0.519`, `hv_gain = 0.002643`)."
    ),
    "decl_moire_5col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=5`, `z_invert_odd=true`) 5-column parallel-fed twisted Moiré-interference MST "
        "(`moire`, `vortex`, `dipole`) with via-strapped internal (`-`, `+`) busbar spines; achieves `1.883 fF/µm²` "
        "(`0.628 fF/µm²/L`, +12.0% over `fingers_alternating`) and pushes `Q@5GHz` to `2559.4` (`hv_gain = 0.003795`)."
    ),
    "decl_moire_8col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=6` capped, `z_invert_odd=true`) 6-column parallel-fed twisted Moiré-interference MST "
        "(`moire`, `vortex`, `dipole`) with via-strapped internal (`-`, `+`) busbar spines; pushes `Q@5GHz` to `2939.1` at "
        "`1.679 fF/µm²` (`0.560 fF/µm²/L`, `hv_gain = 0.000698`)."
    ),
    "decl_archimedean_spiral_mst_3L": (
        "Declarative-IR (`field_mst`, `archimedean` spiral equipotential field `cos(14r + 2θ)`, `jitter=0.005`, `z_invert_odd=true`) "
        "smooth spiral-contour MST paired with its planar-dual counter-electrode; sets a new peak density of `2.323 fF/µm²` "
        "(`0.774 fF/µm²/L`, +38.2% over `fingers_alternating`) with `8.0% C_area`, `Q@5GHz = 718.0`, and `hv_gain = 0.069195`."
    ),
    "decl_archimedean_4col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=4`, `archimedean` spiral field, `jitter=0.002`, `z_invert_odd=true`) 4-column "
        "parallel-fed Archimedean spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.915 fF/µm²` "
        "(`0.638 fF/µm²/L`, +13.9% over `fingers_alternating`) with `8.7% C_area`, `Q@5GHz = 2263.8`, and `hv_gain = 0.000232`."
    ),
    "decl_archimedean_2col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=2`, `archimedean` spiral field, `jitter=0.002`, `z_invert_odd=true`) 2-column "
        "parallel-fed Archimedean spiral MST with central via-strapped (`-`, `+`) busbar spines; achieves `2.176 fF/µm²` "
        "(`0.725 fF/µm²/L`, +29.5% over `fingers_alternating`) with `8.1% C_area`, `Q@5GHz = 1317.0`, and `hv_gain = 0.003744`."
    ),
    "decl_chebyshev_spiral_3L": (
        "Declarative-IR (`field_mst`, `chebyshev` $L_\\infty$ spiral equipotential field `cos(22 max(|x|,|y|) + 0.5θ)`, `jitter=0.001`, "
        "`z_invert_odd=true`) Manhattan-aligned concentric spiral MST paired with its planar-dual counter-electrode; sets a new "
        "peak density of `2.409 fF/µm²` (`0.803 fF/µm²/L`, +43.3% over `fingers_alternating`) with `Q@5GHz = 692.4` and `hv_gain = 0.030470`."
    ),
    "decl_chebyshev_2col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=2`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 2-column "
        "parallel-fed Chebyshev spiral MST with central via-strapped (`-`, `+`) busbar spines; achieves `2.260 fF/µm²` "
        "(`0.753 fF/µm²/L`, +34.5% over `fingers_alternating`) with `Q@5GHz = 1268.4` and `hv_gain = 0.002573`."
    ),
    "decl_chebyshev_3col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=3`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 3-column "
        "parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `2.102 fF/µm²` "
        "(`0.701 fF/µm²/L`, +25.0% over `fingers_alternating`) while raising `Q@5GHz` to `1770.6` (`hv_gain = 0.001122`)."
    ),
    "decl_chebyshev_4col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=4`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 4-column "
        "parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.977 fF/µm²` "
        "(`0.659 fF/µm²/L`, +17.6% over `fingers_alternating`) with `8.5% C_area`, `Q@5GHz = 2192.1`, and `hv_gain = 0.000468`."
    ),
    "decl_chebyshev_5col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=5`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 5-column "
        "parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.905 fF/µm²` "
        "(`0.635 fF/µm²/L`, +13.3% over `fingers_alternating`) and pushes `Q@5GHz` to `2529.5` (`hv_gain = 0.000125`)."
    ),
    "decl_chebyshev_zero_jitter_3L": (
        "Declarative-IR (`field_mst`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) deterministic zero-jitter "
        "concentric spiral MST paired with its planar-dual counter-electrode; sets the highest recorded density of `2.410 fF/µm²` "
        "(`0.803 fF/µm²/L`, +43.4% over `fingers_alternating`) with `Q@5GHz = 692.1` (`hv_gain = 0.000155`)."
    ),
    "decl_chebyshev_7col_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=7`, `rail_width_um=0.22`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, "
        "`z_invert_odd=true`) 7-column parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; "
        "pushes `Q@5GHz` to `3181.0` at `1.647 fF/µm²` (`0.549 fF/µm²/L`, `hv_gain = 0.000415`)."
    ),
    "decl_chebyshev_tight_3L": (
        "Declarative-IR (`field_mst`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) "
        "tight-rail deterministic Chebyshev spiral MST; achieves `2.407 fF/µm²` (`0.802 fF/µm²/L`, +43.2% over `fingers_alternating`) "
        "with `Q@5GHz = 698.0` and `hv_gain = 0.008331`."
    ),
    "decl_chebyshev_8col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=8`, `rail_width_um=0.20`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.001`, "
        "`z_invert_odd=true`) 8-column parallel-fed Chebyshev spiral MST; drops `R_s` to `0.01 Ω` and pushes `Q@5GHz` to "
        "`3313.8` at `1.650 fF/µm²` (`0.550 fF/µm²/L`, `hv_gain = 0.000272`)."
    ),
    "decl_chebyshev_9col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=9`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, "
        "`z_invert_odd=true`) 9-column parallel-fed Chebyshev spiral MST; pushes `Q@5GHz` to `3538.9` (`R_s = 0.01 Ω`) at "
        "`1.555 fF/µm²` (`0.518 fF/µm²/L`, `hv_gain = 0.000143`)."
    ),
    "decl_chebyshev_2col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=2`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 2-column parallel-fed Chebyshev spiral MST; achieves `2.257 fF/µm²` "
        "(`0.752 fF/µm²/L`, +34.3% over `fingers_alternating`) with `Q@5GHz = 1275.6` (`hv_gain = 0.000957`)."
    ),
    "decl_chebyshev_3col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=3`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 3-column parallel-fed Chebyshev spiral MST; achieves `2.177 fF/µm²` "
        "(`0.726 fF/µm²/L`, +29.5% over `fingers_alternating`) with `Q@5GHz = 1735.2` (`hv_gain = 0.001526`)."
    ),
    "decl_chebyshev_4col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=4`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 4-column parallel-fed Chebyshev spiral MST; achieves `2.089 fF/µm²` "
        "(`0.696 fF/µm²/L`, +24.3% over `fingers_alternating`) with `Q@5GHz = 2121.9` (`hv_gain = 0.001192`)."
    ),
    "decl_chebyshev_5col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=5`, `rail_width_um=0.18`, `chebyshev` $L_\\infty$ spiral field, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 5-column parallel-fed Chebyshev spiral MST; achieves `1.900 fF/µm²` "
        "(`0.633 fF/µm²/L`, +13.1% over `fingers_alternating`) with `Q@5GHz = 2541.2` (`hv_gain = 0.000456`)."
    ),
    "decl_moire_6col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=6`, `rail_width_um=0.18`, `moire`/`vortex`/`dipole` fields, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 6-column parallel-fed Moire-vortex-dipole MST; achieves `1.908 fF/µm²` "
        "(`0.636 fF/µm²/L`, +13.5% over `fingers_alternating`) with `Q@5GHz = 2752.6` (`hv_gain = 0.000683`)."
    ),
    "decl_saddle_7col_tight_3L": (
        "Declarative-IR (`multigrid_mst`, `gx=7`, `rail_width_um=0.18`, `saddle`/`harmonic`/`vortex` fields, `jitter=0.0`, "
        "`z_invert_odd=true`) tight-rail 7-column parallel-fed saddle-harmonic-vortex MST; achieves `1.757 fF/µm²` "
        "(`0.586 fF/µm²/L`, +4.6% over `fingers_alternating`) with `Q@5GHz = 3054.2` (`hv_gain = 0.000359`)."
    ),
    "decl_uct_comb_mir_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `6x6` interdigitated comb, `nx=1`, `ny=2`, `mirror_y`, `z_invert_odd=false`, "
        "`replicate_layers=true`) aligned-Z dense-via high-Q comb; achieves `0.679 fF/µm²` "
        "(`0.226 fF/µm²/L`) with `Q@5GHz = 131936.7`, `novelty = 0.400`, and `hv_gain = 0.005175`."
    ),
    "decl_uct_comb_8x8_2x2_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `8x8` interdigitated comb, `nx=2`, `ny=2`, `z_invert_odd=false`, "
        "`replicate_layers=true`) aligned-Z 2x2-tiled high-Q comb; achieves `0.691 fF/µm²` "
        "(`0.230 fF/µm²/L`) with `Q@5GHz = 89579.8`, `C/Csub = 16.9`, and `hv_gain = 0.002672`."
    ),
    "decl_uct_4x4_bar_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `4x4` parallel bars, `z_invert_odd=false`, `replicate_layers=true`) "
        "ultra-high-Q aligned-Z bar pair; achieves `0.190 fF/µm²` (`0.063 fF/µm²/L`) with `Q@5GHz = 321568.6` (`hv_gain = 0.000468`)."
    ),
    "decl_uct_5x5_sparse_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `5x5` sparse L-comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "ultra-high-Q aligned-Z comb; achieves `0.331 fF/µm²` (`0.110 fF/µm²/L`) with `Q@5GHz = 219838.3` (`hv_gain = 0.000471`)."
    ),
    "decl_uct_4x4_comb_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `4x4` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.053 fF/µm²` (`0.351 fF/µm²/L`, +8.7% over `fingers_alternating`) with `Q@5GHz = 96830.5` (`hv_gain = 0.004595`)."
    ),
    "decl_uct_comb_1x1_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `6x6` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.208 fF/µm²` (`0.403 fF/µm²/L`, +22.8% over `fingers_alternating`) with `Q@5GHz = 80308.1` (`hv_gain = 0.003673`)."
    ),
    "decl_uct_comb_8x8_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `8x8` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.280 fF/µm²` (`0.427 fF/µm²/L`, +22.2% over `fingers_alternating`) with `Q@5GHz = 72672.2` (`hv_gain = 0.001880`)."
    ),
    "decl_uct_comb_10x10_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `10x10` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.335 fF/µm²` (`0.445 fF/µm²/L`, +13.5% over `fingers_alternating`) with `Q@5GHz = 66994.9` (`hv_gain = 0.001380`)."
    ),
    "decl_uct_comb_12x12_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `12x12` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.379 fF/µm²` (`0.460 fF/µm²/L`, +10.8% over `fingers_alternating`) with `Q@5GHz = 62460.2` (`hv_gain = 0.001570`)."
    ),
    "decl_uct_spiral_7x7_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `7x7` spiral meander, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z spiral; achieves `0.545 fF/µm²` (`0.182 fF/µm²/L`) with `Q@5GHz = 130608.0` (`hv_gain = 0.000179`)."
    ),
    "decl_uct_htree_6x6_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `6x6` H-tree interdigitated, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z H-tree; achieves `0.562 fF/µm²` (`0.187 fF/µm²/L`) with `Q@5GHz = 139919.2` (`hv_gain = 0.000154`)."
    ),
    "decl_uct_spiral_5x5_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `5x5` tight spiral, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z spiral; achieves `0.784 fF/µm²` (`0.261 fF/µm²/L`) with `Q@5GHz = 117474.3` (`hv_gain = 0.000398`)."
    ),
    "decl_uct_comb_16x16_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `16x16` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.443 fF/µm²` (`0.481 fF/µm²/L`, +7.6% over `fingers_alternating`) with `Q@5GHz = 55634.4` (`hv_gain = 0.003215`)."
    ),
    "decl_uct_comb_20x20_zalign_3L": (
        "Declarative-IR (`unit_cell_tiling`, `20x20` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z comb; achieves `1.485 fF/µm²` (`0.495 fF/µm²/L`, +4.6% over `fingers_alternating`) with `Q@5GHz = 50578.0` (`hv_gain = 0.002177`)."
    ),
    "decl_uct_s_interlock_7x7_3L": (
        "Declarative-IR (`unit_cell_tiling`, `7x7` S-meander interlock, `z_invert_odd=false`, `replicate_layers=true`) "
        "high-Q aligned-Z S-interlock; achieves `1.360 fF/µm²` (`0.453 fF/µm²/L`, +31.7% over `fingers_alternating`) with `Q@5GHz = 70074.8` (`hv_gain = 0.000101`)."
    ),
}


def _describe_topology(title: str) -> str:
    """Return a concise technical description for a report image title."""
    for key, desc in TOPOLOGY_DESCRIPTIONS.items():
        if f"`{key}`" in title or key in title:
            return desc
    return "Parameterized 1–3 layer MOM capacitor layout verified by DRC and 3D net connectivity."


@dataclass
class ScalingRow:
    target_um: float
    actual_w_um: float
    actual_h_um: float
    num_layers: int
    topology: str
    surr: SurrogateResult
    drc_ok: bool


def make_finger_for_size(
    stackup: StackupConfig,
    target_um: float,
    z_mode: str,
) -> CapacitorLayout:
    """Create a DRC-clean finger MOM capacitor sized to ~target_um x target_um."""
    w = max(l.min_width_um for l in stackup.layers)
    s = max(l.min_spacing_um for l in stackup.layers)
    pitch = w + s
    bus_w = max(2.0 * w, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias)) if stackup.vias else 2.0 * w
    side_overhead = 2.0 * (bus_w + s) if (z_mode == "alternating" and stackup.num_layers > 1) else 0.0
    usable_w = max(2.0 * pitch, target_um - side_overhead)
    num_fingers = max(4, int(round((usable_w - w) / pitch)) + 1)
    finger_len = max(2.0 * w, target_um - 2.0 * bus_w - s)
    return generate_finger_mom(
        stackup,
        num_fingers=num_fingers,
        finger_length_um=finger_len,
        finger_width_um=w,
        finger_spacing_um=s,
        bus_width_um=bus_w,
        z_mode=z_mode,  # type: ignore[arg-type]
        add_vias=True,
        name=f"fingers_{stackup.num_layers}L_{z_mode}_{int(target_um)}um",
    )


def tile_unit_cell_to_size(
    unit: CapacitorLayout,
    stackup: StackupConfig,
    target_um: float,
    name: str,
) -> CapacitorLayout:
    """Tile a unit cell with left '+' rail and right '-' rail into an nx x ny array ~target_um^2."""
    ux0, uy0, ux1, uy1 = unit.bbox
    uw = ux1 - ux0
    uh = uy1 - uy0
    s_min = max(l.min_spacing_um for l in stackup.layers)
    w_min = max(l.min_width_um for l in stackup.layers)
    rail_w = max(w_min, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias)) if stackup.vias else w_min

    # Each column pair is separated by s_min; alternate columns are mirrored in X so '+' faces '+' and '-' faces '-'
    # Keep a global '+' spine on the far left and '-' spine on the far right, or connect rows vertically
    nx = max(1, int(round(target_um / (uw + s_min))))
    ny = max(1, int(round(target_um / (uh + s_min))))

    tiled = CapacitorLayout(name=name, num_layers=unit.num_layers, metadata=dict(unit.metadata))
    step_x = uw + s_min
    step_y = uh + s_min

    # If alternating/rotated, unit has '+' rail on left (x=ux0) and '-' rail on right (x=ux1).
    # For aligned 2L/3L, unit has '+' on bottom (y=uy0) and '-' on top (y=uy1).
    for iy in range(ny):
        dy = iy * step_y - uy0
        for ix in range(nx):
            dx = ix * step_x - ux0
            for r in unit.rects:
                tiled.add_rect(r.layer_idx, r.x0 + dx, r.y0 + dy, r.x1 + dx, r.y1 + dy, r.terminal)
            for v in unit.vias:
                tiled.add_via(
                    v.lower_idx,
                    0.5 * (v.x0 + v.x1) + dx,
                    0.5 * (v.y0 + v.y1) + dy,
                    v.width,
                    v.terminal,
                )

    # Add horizontal top/bottom busbars per row/col to strap all tiles cleanly
    total_w = nx * uw + (nx - 1) * s_min
    total_h = ny * uh + (ny - 1) * s_min
    for l_idx in range(tiled.num_layers):
        tiled.add_rect(l_idx, -rail_w - s_min, 0.0, -s_min, total_h, "+")
        tiled.add_rect(l_idx, total_w + s_min, 0.0, total_w + s_min + rail_w, total_h, "-")

    tiled.ports = [
        Port(name="P_plus", terminal="+", layer_idx=0, x=-s_min - 0.5 * rail_w, y=0.5 * total_h),
        Port(name="P_minus", terminal="-", layer_idx=0, x=total_w + s_min + 0.5 * rail_w, y=0.5 * total_h),
    ]
    return tiled


def build_layout_for_size(
    stackup: StackupConfig,
    topology: str,
    target_um: float,
) -> CapacitorLayout:
    n_l = stackup.num_layers
    if topology == "dual_spiral":
        return generate_dual_spiral_mom(
            stackup,
            size_um=target_um,
            name=f"dual_spiral_{n_l}L_{int(target_um)}um",
        )
    if topology == "kaust_woven":
        return generate_kaust_woven_mom(
            stackup,
            size_um=target_um,
            name=f"kaust_woven_{n_l}L_{int(target_um)}um",
        )
    if topology == "kaust_fractal_tree":
        return generate_kaust_fractal_tree_mom(
            stackup,
            size_um=target_um,
            name=f"kaust_fractal_tree_{n_l}L_{int(target_um)}um",
        )
    if topology == "native_pitch_comb":
        w_top = max(l.min_width_um for l in stackup.layers)
        s_top = max(l.min_spacing_um for l in stackup.layers)
        side_overhead = 2.0 * (w_top + s_top) if n_l > 1 else 0.0
        usable_w = max(0.5, target_um - side_overhead)
        finger_len = max(2.0 * w_top, target_um - 2.0 * w_top - s_top)
        return generate_native_pitch_comb_mom(
            stackup,
            core_width_um=usable_w,
            finger_length_um=finger_len,
            name=f"native_pitch_comb_{n_l}L_{int(target_um)}um",
        )
    if topology == "via_wall_comb":
        w_min = max(l.min_width_um for l in stackup.layers)
        s = max(l.min_spacing_um for l in stackup.layers)
        pad_w = max(w_min, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias)) if (n_l > 1 and stackup.vias) else w_min
        bus_w = max(pad_w, 2.0 * w_min)
        pitch = pad_w + s
        num_fingers = max(4, int(round((target_um - pad_w) / pitch)) + 1)
        finger_len = max(2.0 * pad_w, target_um - 2.0 * bus_w - s)
        return generate_via_wall_comb_mom(
            stackup,
            num_fingers=num_fingers,
            finger_length_um=finger_len,
            finger_spacing_um=s,
            name=f"via_wall_comb_{n_l}L_{int(target_um)}um",
        )
    if topology == "dense_tab_comb":
        w = max(l.min_width_um for l in stackup.layers)
        s = max(l.min_spacing_um for l in stackup.layers)
        pitch = w + s
        side_overhead = 2.0 * (w + s) if n_l > 1 else 0.0
        usable_w = max(2.0 * pitch, target_um - side_overhead)
        num_fingers = max(4, int(round((usable_w - w) / pitch)) + 1)
        finger_len = max(2.0 * w, target_um - 2.0 * w - s)
        return generate_dense_tab_comb_mom(
            stackup,
            num_fingers=num_fingers,
            finger_length_um=finger_len,
            finger_width_um=w,
            finger_spacing_um=s,
            name=f"dense_tab_comb_{n_l}L_{int(target_um)}um",
        )
    if topology == "multi_tab_comb":
        w = max(l.min_width_um for l in stackup.layers)
        s = max(l.min_spacing_um for l in stackup.layers)
        pitch = w + s
        side_overhead = 2.0 * (w + s) if n_l > 1 else 0.0
        usable_w = max(2.0 * pitch, target_um - side_overhead)
        num_fingers = max(4, int(round((usable_w - w) / pitch)) + 1)
        finger_len = max(2.0 * w, target_um - 2.0 * w - s)
        return generate_multi_tab_comb_mom(
            stackup,
            num_fingers=num_fingers,
            finger_length_um=finger_len,
            finger_width_um=w,
            finger_spacing_um=s,
            name=f"multi_tab_comb_{n_l}L_{int(target_um)}um",
        )
    if topology == "via_tab_comb":
        w = max(l.min_width_um for l in stackup.layers)
        s = max(l.min_spacing_um for l in stackup.layers)
        pitch = w + s
        side_overhead = 2.0 * (w + s) if n_l > 1 else 0.0
        usable_w = max(2.0 * pitch, target_um - side_overhead)
        num_fingers = max(4, int(round((usable_w - w) / pitch)) + 1)
        finger_len = max(2.0 * w, target_um - 2.0 * w - s)
        return generate_via_tab_comb_mom(
            stackup,
            num_fingers=num_fingers,
            finger_length_um=finger_len,
            finger_width_um=w,
            finger_spacing_um=s,
            name=f"via_tab_comb_{n_l}L_{int(target_um)}um",
        )
    if topology == "compact_comb":
        w = max(l.min_width_um for l in stackup.layers)
        s = max(l.min_spacing_um for l in stackup.layers)
        pitch = w + s
        rail_w = max(w, *(v.size_um + 2.0 * v.min_enclosure_um for v in stackup.vias)) if stackup.vias else w
        side_overhead = 2.0 * (rail_w + s) if n_l > 1 else 0.0
        usable_w = max(2.0 * pitch, target_um - side_overhead)
        num_fingers = max(4, int(round((usable_w - w) / pitch)) + 1)
        finger_len = max(2.0 * w, target_um - 2.0 * w - s)
        return generate_compact_comb_mom(
            stackup,
            num_fingers=num_fingers,
            finger_length_um=finger_len,
            finger_width_um=w,
            finger_spacing_um=s,
            name=f"compact_comb_{n_l}L_{int(target_um)}um",
        )
    if topology.startswith("fingers_"):
        z_mode = topology.split("_", 1)[1]
        return make_finger_for_size(stackup, target_um, z_mode)

    if topology == "hilbert_woven":
        cell_um = max(max(l.min_width_um for l in stackup.layers), max(l.min_spacing_um for l in stackup.layers))
        m_cells = max(15, int(round(target_um / cell_um)) - 4)
        if m_cells % 2 == 0:
            m_cells += 1
        return generate_hilbert_woven_mom(stackup, size_cells=m_cells, name=f"hilbert_woven_{n_l}L_{int(target_um)}um")
    if topology == "hilbert_dense":
        unit = generate_hilbert_dense_mom(stackup, order=4, z_mode="alternating" if n_l > 1 else "aligned")
    elif topology == "hilbert_alternating":
        unit = generate_hilbert_mom(stackup, order=3, z_mode="alternating" if n_l > 1 else "aligned")
    elif topology == "hilbert_aligned":
        unit = generate_hilbert_mom(stackup, order=3, z_mode="aligned")
    elif topology == "peano_alternating":
        unit = generate_peano_mom(stackup, order=2, z_mode="alternating" if n_l > 1 else "aligned")
    elif topology == "cross_alternating":
        unit = generate_cross_fractal_mom(stackup, depth=3, z_mode="alternating" if n_l > 1 else "aligned")
    elif topology == "voxel_woven":
        unit = generate_voxel_mom(stackup, size=15, pattern="woven")
    elif topology == "decl_meander_weave_3L":
        spec = json.loads(Path("outputs/specs/meander_weave_3L.json").read_text(encoding="utf-8"))
        spec["nx"] = 1
        spec["ny"] = 1
        unit = compile_topology_spec(spec, stackup)
    elif topology == "decl_cross_lattice_3L":
        spec = json.loads(Path("outputs/specs/cross_lattice_3L.json").read_text(encoding="utf-8"))
        spec["nx"] = 1
        spec["ny"] = 1
        unit = compile_topology_spec(spec, stackup)
    elif topology == "decl_mortise_tenon_3L":
        spec = json.loads(Path("outputs/specs/mortise_tenon_3L.json").read_text(encoding="utf-8"))
        unit = compile_topology_spec(spec, stackup)
    elif topology == "decl_hilbert_dual_3L":
        spec = json.loads(Path("outputs/specs/hilbert_dual_3L.json").read_text(encoding="utf-8"))
        unit = compile_topology_spec(spec, stackup)
    elif topology in ("decl_field_mst_3L", "decl_field_mst_zinv_3L", "decl_multigrid_mst_3L", "decl_moire_5col_3L", "decl_moire_8col_3L", "decl_archimedean_spiral_mst_3L", "decl_archimedean_4col_3L", "decl_archimedean_2col_3L", "decl_chebyshev_spiral_3L", "decl_chebyshev_2col_3L", "decl_chebyshev_3col_3L", "decl_chebyshev_4col_3L", "decl_chebyshev_5col_3L", "decl_chebyshev_zero_jitter_3L", "decl_chebyshev_7col_3L", "decl_chebyshev_tight_3L", "decl_chebyshev_8col_tight_3L", "decl_chebyshev_9col_tight_3L", "decl_chebyshev_2col_tight_3L", "decl_chebyshev_3col_tight_3L", "decl_chebyshev_4col_tight_3L", "decl_chebyshev_5col_tight_3L", "decl_moire_6col_tight_3L", "decl_saddle_7col_tight_3L", "decl_uct_comb_mir_zalign_3L", "decl_uct_comb_8x8_2x2_zalign_3L", "decl_uct_4x4_bar_zalign_3L", "decl_uct_5x5_sparse_zalign_3L", "decl_uct_4x4_comb_zalign_3L", "decl_uct_comb_1x1_zalign_3L", "decl_uct_comb_8x8_zalign_3L", "decl_uct_comb_10x10_zalign_3L", "decl_uct_comb_12x12_zalign_3L", "decl_uct_spiral_7x7_zalign_3L", "decl_uct_htree_6x6_zalign_3L", "decl_uct_spiral_5x5_zalign_3L", "decl_uct_comb_16x16_zalign_3L", "decl_uct_comb_20x20_zalign_3L", "decl_uct_s_interlock_7x7_3L"):
        spec_map = {
            "decl_field_mst_3L": "outputs/specs/field_mst_3L.json",
            "decl_field_mst_zinv_3L": "outputs/specs/field_mst_zinv_3L.json",
            "decl_multigrid_mst_3L": "outputs/specs/multigrid_mst_3L.json",
            "decl_moire_5col_3L": "outputs/specs/moire_5col_3L.json",
            "decl_moire_8col_3L": "outputs/specs/moire_8col_3L.json",
            "decl_archimedean_spiral_mst_3L": "outputs/specs/archimedean_spiral_mst_3L.json",
            "decl_archimedean_4col_3L": "outputs/specs/archimedean_4col_3L.json",
            "decl_archimedean_2col_3L": "outputs/specs/archimedean_2col_3L.json",
            "decl_chebyshev_spiral_3L": "outputs/specs/chebyshev_spiral_3L.json",
            "decl_chebyshev_2col_3L": "outputs/specs/chebyshev_2col_3L.json",
            "decl_chebyshev_3col_3L": "outputs/specs/chebyshev_3col_3L.json",
            "decl_chebyshev_4col_3L": "outputs/specs/chebyshev_4col_3L.json",
            "decl_chebyshev_5col_3L": "outputs/specs/chebyshev_5col_3L.json",
            "decl_chebyshev_zero_jitter_3L": "outputs/specs/chebyshev_zero_jitter_3L.json",
            "decl_chebyshev_7col_3L": "outputs/specs/chebyshev_7col_3L.json",
            "decl_chebyshev_tight_3L": "outputs/specs/chebyshev_tight_3L.json",
            "decl_chebyshev_8col_tight_3L": "outputs/specs/chebyshev_8col_tight_3L.json",
            "decl_chebyshev_9col_tight_3L": "outputs/specs/chebyshev_9col_tight_3L.json",
            "decl_chebyshev_2col_tight_3L": "outputs/specs/chebyshev_2col_tight_3L.json",
            "decl_chebyshev_3col_tight_3L": "outputs/specs/chebyshev_3col_tight_3L.json",
            "decl_chebyshev_4col_tight_3L": "outputs/specs/chebyshev_4col_tight_3L.json",
            "decl_chebyshev_5col_tight_3L": "outputs/specs/chebyshev_5col_tight_3L.json",
            "decl_moire_6col_tight_3L": "outputs/specs/moire_6col_tight_3L.json",
            "decl_saddle_7col_tight_3L": "outputs/specs/saddle_7col_tight_3L.json",
            "decl_uct_comb_mir_zalign_3L": "outputs/specs/uct_comb_mir_zalign_3L.json",
            "decl_uct_comb_8x8_2x2_zalign_3L": "outputs/specs/uct_comb_8x8_2x2_zalign_3L.json",
            "decl_uct_4x4_bar_zalign_3L": "outputs/specs/uct_4x4_bar_zalign_3L.json",
            "decl_uct_5x5_sparse_zalign_3L": "outputs/specs/uct_5x5_sparse_zalign_3L.json",
            "decl_uct_4x4_comb_zalign_3L": "outputs/specs/uct_4x4_comb_zalign_3L.json",
            "decl_uct_comb_1x1_zalign_3L": "outputs/specs/uct_comb_1x1_zalign_3L.json",
            "decl_uct_comb_8x8_zalign_3L": "outputs/specs/uct_comb_8x8_zalign_3L.json",
            "decl_uct_comb_10x10_zalign_3L": "outputs/specs/uct_comb_10x10_zalign_3L.json",
            "decl_uct_comb_12x12_zalign_3L": "outputs/specs/uct_comb_12x12_zalign_3L.json",
            "decl_uct_spiral_7x7_zalign_3L": "outputs/specs/uct_spiral_7x7_zalign_3L.json",
            "decl_uct_htree_6x6_zalign_3L": "outputs/specs/uct_htree_6x6_zalign_3L.json",
            "decl_uct_spiral_5x5_zalign_3L": "outputs/specs/uct_spiral_5x5_zalign_3L.json",
            "decl_uct_comb_16x16_zalign_3L": "outputs/specs/uct_comb_16x16_zalign_3L.json",
            "decl_uct_comb_20x20_zalign_3L": "outputs/specs/uct_comb_20x20_zalign_3L.json",
            "decl_uct_s_interlock_7x7_3L": "outputs/specs/uct_s_interlock_7x7_3L.json",
        }
        spec = json.loads(Path(spec_map[topology]).read_text(encoding="utf-8"))
        spec["size_um"] = float(target_um)
        lay = compile_topology_spec(spec, stackup)
        lay.name = f"{topology}_{n_l}L_{int(target_um)}um"
        return lay
    else:
        raise ValueError(f"Unknown topology: {topology}")

    return tile_unit_cell_to_size(unit, stackup, target_um, name=f"{topology}_{n_l}L_{int(target_um)}um")


def plot_scaling_figures(rows: list[ScalingRow], out_dir: Path) -> list[tuple[str, Path]]:
    """Generate individual dev-plot SVG figures (1 plot per image) using MATLAB-aligned palette."""
    apply_rcparams()

    # Explicit display order & dev-plot color scheme
    series_spec = [
        ((3, "native_pitch_comb"), "3L Native-Pitch Comb", "#cc0000", "-", "*"),
        ((3, "dense_tab_comb"), "3L Dense-Tab Comb", "#0033cc", "-", "^"),
        ((3, "multi_tab_comb"), "3L Multi-Tab Comb", "#006400", "-", "H"),
        ((3, "via_tab_comb"), "3L Via-Tab Comb", "#000000", "-", "d"),
        ((3, "compact_comb"), "3L Compact Comb", "#008080", "-", "P"),
        ((3, "dual_spiral"), "3L Dual Spiral", "#ff6600", "-", "s"),
        ((3, "kaust_fractal_tree"), "3L KAUST Fractal Tree", "#2e8b57", "--", "p"),
        ((3, "kaust_woven"), "3L KAUST Woven", "#8b4513", "--", "X"),
        ((3, "fingers_alternating"), "3L Fingers (Alternating)", SECONDARY_RED, "-", "v"),
        ((3, "fingers_aligned"), "3L Fingers (Aligned)", PRIMARY_BLUE, "-", "^"),
        ((3, "fingers_staggered"), "3L Fingers (Staggered)", ACCENT_PURPLE, "-.", "D"),
        ((2, "fingers_aligned"), "2L Fingers (Aligned)", DARK_GREEN, "--", "s"),
        ((1, "fingers_aligned"), "1L Fingers (Aligned)", ORANGE, "--", "o"),
        ((3, "cross_alternating"), "3L Cross-Fractal (Alt)", PURPLE_CYCLE[1], "-", "P"),
        ((3, "peano_alternating"), "3L Peano (Alt)", PURPLE_CYCLE[2], "-.", "X"),
        ((3, "hilbert_woven"), "3L Hilbert Woven", "#e67300", "-", "s"),
        ((3, "via_wall_comb"), "3L Via-Wall Comb", "#4a148c", "--", "x"),
        ((3, "hilbert_dense"), "3L Hilbert Dense (Alt)", "#cc0000", ":", "o"),
        ((3, "hilbert_alternating"), "3L Hilbert (Alt)", PURPLE_CYCLE[3], ":", "*"),
        ((3, "voxel_woven"), "3L 3D Woven Voxel", BAR_EDGE, ":", "h"),
        ((3, "decl_mortise_tenon_3L"), "3L Mortise-Tenon", "#b8860b", "-", "D"),
        ((3, "decl_hilbert_dual_3L"), "3L Dual-Hilbert Fractal", "#008b8b", "-", "*"),
    ]

    figures: list[tuple[str, Path]] = []

    # 1. Capacitance Density vs. Size
    fig, ax = plt.subplots(figsize=FIGSIZE)
    for (nl, topo), label, color, ls, marker in series_spec:
        sub = sorted([r for r in rows if r.num_layers == nl and r.topology == topo], key=lambda x: x.target_um)
        if not sub:
            continue
        ax.plot(
            [r.target_um for r in sub],
            [r.surr.density_ff_per_um2 for r in sub],
            label=label,
            color=color,
            linestyle=ls,
            marker=marker,
            linewidth=LINEWIDTH_SECONDARY,
            markersize=7,
        )
    apply_style(ax)
    ax.set_xlabel("Target Square Dimension L (um)", fontsize=LABEL_SIZE)
    ax.set_ylabel("Capacitance Density (fF/um2)", fontsize=LABEL_SIZE)
    ax.set_title("FreePDK45 M1-M3: Capacitance Density vs. Capacitor Size", fontsize=TITLE_SIZE)
    ax.set_xticks(TARGET_SIZES_UM)
    ax.legend(fontsize=12, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=True)
    fig.tight_layout()
    p1 = out_dir / "scaling_density_vs_size.svg"
    fig.savefig(p1, format="svg", bbox_inches="tight")
    plt.close(fig)
    figures.append(("Capacitance Density vs. Footprint Size", p1))

    # 1b. Per-Layer Normalized Capacitance Density vs. Size
    fig, ax = plt.subplots(figsize=FIGSIZE)
    for (nl, topo), label, color, ls, marker in series_spec:
        sub = sorted([r for r in rows if r.num_layers == nl and r.topology == topo], key=lambda x: x.target_um)
        if not sub:
            continue
        ax.plot(
            [r.target_um for r in sub],
            [r.surr.density_ff_per_um2 / r.num_layers for r in sub],
            label=label,
            color=color,
            linestyle=ls,
            marker=marker,
            linewidth=LINEWIDTH_SECONDARY,
            markersize=7,
        )
    apply_style(ax)
    ax.set_xlabel("Target Square Dimension L (um)", fontsize=LABEL_SIZE)
    ax.set_ylabel("Capacitance Density / Layer (fF/um2/L)", fontsize=LABEL_SIZE)
    ax.set_title("FreePDK45 M1-M3: Per-Layer Capacitance Density vs. Size", fontsize=TITLE_SIZE)
    ax.set_xticks(TARGET_SIZES_UM)
    ax.legend(fontsize=12, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=True)
    fig.tight_layout()
    p1b = out_dir / "scaling_density_per_layer_vs_size.svg"
    fig.savefig(p1b, format="svg", bbox_inches="tight")
    plt.close(fig)
    figures.append(("Per-Layer Capacitance Density vs. Footprint Size", p1b))

    # 2. Total Capacitance vs. Size (log-log)
    fig, ax = plt.subplots(figsize=FIGSIZE)
    for (nl, topo), label, color, ls, marker in series_spec:
        sub = sorted([r for r in rows if r.num_layers == nl and r.topology == topo], key=lambda x: x.target_um)
        if not sub:
            continue
        ax.loglog(
            [r.target_um for r in sub],
            [r.surr.c_total_ff for r in sub],
            label=label,
            color=color,
            linestyle=ls,
            marker=marker,
            linewidth=LINEWIDTH_SECONDARY,
            markersize=7,
        )
    apply_style(ax)
    ax.grid(True, which="both", alpha=0.35, linewidth=1.1)
    ax.set_xlabel("Target Square Dimension L (um)", fontsize=LABEL_SIZE)
    ax.set_ylabel("Total Capacitance (fF)", fontsize=LABEL_SIZE)
    ax.set_title("Total Capacitance Scaling (10x10 to 100x100 um2)", fontsize=TITLE_SIZE)
    ax.legend(fontsize=12, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=True)
    fig.tight_layout()
    p2 = out_dir / "scaling_ctotal_vs_size.svg"
    fig.savefig(p2, format="svg", bbox_inches="tight")
    plt.close(fig)
    figures.append(("Total Capacitance vs. Footprint Size (Log-Log)", p2))

    # 3 & 4. Individual 3L Component Breakdown bar charts at 10x10 um and 100x100 um
    topos_3l = [
        ("native_pitch_comb", "Native-Pitch\nComb"),
        ("dense_tab_comb", "Dense-Tab\nComb"),
        ("multi_tab_comb", "Multi-Tab\nComb"),
        ("via_tab_comb", "Via-Tab\nComb"),
        ("compact_comb", "Compact\nComb"),
        ("dual_spiral", "Dual\nSpiral"),
        ("kaust_fractal_tree", "KAUST\nTree"),
        ("kaust_woven", "KAUST\nWoven"),
        ("fingers_alternating", "Fingers\n(Alt)"),
        ("fingers_aligned", "Fingers\n(Aligned)"),
        ("fingers_staggered", "Fingers\n(Stag)"),
        ("cross_alternating", "Cross\n(Alt)"),
        ("hilbert_woven", "Hilbert\nWoven"),
        ("via_wall_comb", "Via-Wall\nComb"),
        ("hilbert_dense", "Hilbert\nDense"),
        ("peano_alternating", "Peano\n(Alt)"),
        ("hilbert_alternating", "Hilbert\n(Alt)"),
        ("voxel_woven", "3D Woven\nVoxel"),
    ]
    for sz in (10.0, 100.0):
        fig, ax = plt.subplots(figsize=FIGSIZE)
        sub = [next(r for r in rows if r.num_layers == 3 and r.topology == t and r.target_um == sz) for t, _ in topos_3l]
        x = np.arange(len(sub))
        clat = [r.surr.c_lat_ff / r.surr.footprint_area_um2 for r in sub]
        carea = [r.surr.c_area_ff / r.surr.footprint_area_um2 for r in sub]
        cfrg = [r.surr.c_fringe_ff / r.surr.footprint_area_um2 for r in sub]
        ax.bar(x, clat, label="C_lat (Lateral)", color=PRIMARY_BLUE, edgecolor=BAR_EDGE, linewidth=1.0)
        ax.bar(x, carea, bottom=clat, label="C_area (Vertical)", color=SECONDARY_RED, edgecolor=BAR_EDGE, linewidth=1.0)
        ax.bar(
            x,
            cfrg,
            bottom=[a + b for a, b in zip(clat, carea)],
            label="C_fringe (Fringe)",
            color=ACCENT_PURPLE,
            edgecolor=BAR_EDGE,
            linewidth=1.0,
        )
        apply_style(ax)
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl in topos_3l], fontsize=10)
        ax.set_ylabel("Density Breakdown (fF/um2)", fontsize=LABEL_SIZE)
        ax.set_title(f"3L Component Breakdown at {int(sz)}x{int(sz)} um", fontsize=TITLE_SIZE)
        ax.legend(fontsize=12, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.20), frameon=True)
        fig.tight_layout()
        p_brk = out_dir / f"scaling_breakdown_{int(sz)}um.svg"
        fig.savefig(p_brk, format="svg", bbox_inches="tight")
        plt.close(fig)
        figures.append((f"3L Component Breakdown at {int(sz)}×{int(sz)} µm", p_brk))

    return figures


def write_report(
    rows: list[ScalingRow],
    figures: list[tuple[str, Path]],
    images: list[tuple[str, Path]],
    report_path: Path,
) -> None:
    lines: list[str] = [
        "# 1–3 Layer Fractal & Algorithmic MOM Capacitor Size-Scaling Report",
        "",
        "**PDK Stackup**: `freepdk45_m1_m3` (FreePDK45 Metal1–Metal3, low-$k$ ILD $\\varepsilon_r = 2.5$, Cu BEOL)  ",
        "**Target Footprint Sizes**: $10\\times 10\\ \\mu\\text{m}$, $20\\times 20\\ \\mu\\text{m}$, $35\\times 35\\ \\mu\\text{m}$, $50\\times 50\\ \\mu\\text{m}$, and $100\\times 100\\ \\mu\\text{m}$.  ",
        "**Method**: Analytical/semi-empirical surrogate (`C_lat`, `C_area`, `C_fringe`, `C_sub`, `R_s`) with GDSII export and headless KLayout rendering.",
        "",
        "---",
        "",
        "## Table of Contents",
        "- [1. Capacitance Density & Scaling Plots](#1-capacitance-density--scaling-plots)",
        "  - [Key Scaling Observations](#key-scaling-observations)",
        "- [2. Size-Scaling Summary Tables (FreePDK45 M1–M3)](#2-size-scaling-summary-tables-freepdk45-m1m3)",
        "  - [Target Footprint: 10×10 µm](#target-footprint-1010-µm)",
        "  - [Target Footprint: 20×20 µm](#target-footprint-2020-µm)",
        "  - [Target Footprint: 35×35 µm](#target-footprint-3535-µm)",
        "  - [Target Footprint: 50×50 µm](#target-footprint-5050-µm)",
        "  - [Target Footprint: 100×100 µm](#target-footprint-100100-µm)",
        "- [3. KLayout GDSII Layout Visualizations (20×20 µm)](#3-klayout-gdsii-layout-visualizations-2020-µm)",
        *[f"  - [{title}](#{title.lower().replace(' ', '-').replace('`', '').replace('(', '').replace(')', '').replace('×', '')})" for title, _ in images],
        "",
        "---",
        "",
        "## 1. Capacitance Density & Scaling Plots",
        "",
    ]
    for fig_title, fig_path in figures:
        lines.append(f"### {fig_title}")
        lines.append(f"![{fig_title}]({fig_path.as_posix()})")
        lines.append("")

    lines.extend(
        [
            "### Key Scaling Observations",
        "1. **Asymptotic Density Convergence**: As footprint size increases from $10\\times 10\\ \\mu\\text{m}$ to $100\\times 100\\ \\mu\\text{m}$, busbar/perimeter rail area overhead shrinks relative to the active core, causing capacitance density ($C_{\\text{total}} / A$) to converge upward toward each topology's asymptotic limit.",
        "2. **1L → 2L → 3L Layer Scaling**: Adding metal layers nearly doubles ($1\\text{L} \\to 2\\text{L}$) and triples ($1\\text{L} \\to 3\\text{L}$) capacitance density for aligned fingers (`0.47` → `0.90` → `1.37 fF/um^2` at $100\\times 100\\ \\mu\\text{m}$).",
        "3. **Lateral vs. Area/Fringe Tradeoff**:",
        "   - **Interdigitated Fingers (`aligned` / `alternating`)** achieve the highest overall density because minimum-pitch parallel sidewalls maximize $C_{\\text{lat}}$ (~72–82% of total).",
        "   - **Alternating Fractals (`cross_alternating`, `hilbert_alternating`, `peano_alternating`)** shift a much larger share into vertical $C_{\\text{area}}$ (~20–30%) and diagonal/edge $C_{\\text{fringe}}$ (~23–25%), providing a tunable $C_{\\text{lat}}/C_{\\text{area}}/C_{\\text{fringe}}$ mix.",
        "",
        "---",
        "",
        "## 2. Size-Scaling Summary Tables (FreePDK45 M1–M3)",
        "",
        ]
    )

    for sz in TARGET_SIZES_UM:
        lines.append(f"### Target Footprint: {int(sz)}×{int(sz)} µm")
        lines.append("")
        lines.append("| Layers | Topology | Actual Area (µm²) | $C_{\\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\\text{lat}}$ (%) | $C_{\\text{area}}$ (%) | $C_{\\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\\text{sub}}$ | Pareto |")
        lines.append("| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |")
        sub = sorted(
            [r for r in rows if r.target_um == sz],
            key=lambda x: (-(x.surr.density_ff_per_um2 / x.num_layers), -x.surr.density_ff_per_um2),
        )
        # Mark Pareto-optimal rows per footprint across (density/L, Q@5GHz, C/C_sub)
        pareto_keys: set[tuple[int, str]] = set()
        for i, a in enumerate(sub):
            sa = a.surr
            a_vec = (sa.density_ff_per_um2 / a.num_layers, sa.q_factor(5e9), sa.c_total_ff / max(sa.c_sub_ff, 1e-12))
            dominated = False
            for j, b in enumerate(sub):
                if i == j:
                    continue
                sb = b.surr
                b_vec = (sb.density_ff_per_um2 / b.num_layers, sb.q_factor(5e9), sb.c_total_ff / max(sb.c_sub_ff, 1e-12))
                if all(bv >= av for bv, av in zip(b_vec, a_vec)) and any(bv > av for bv, av in zip(b_vec, a_vec)):
                    dominated = True
                    break
            if not dominated:
                pareto_keys.add((a.num_layers, a.topology))

        for r in sub:
            s = r.surr
            d_per_l = s.density_ff_per_um2 / r.num_layers
            c_csub = s.c_total_ff / max(s.c_sub_ff, 1e-12)
            p_mark = "★" if (r.num_layers, r.topology) in pareto_keys else ""
            lines.append(
                f"| {r.num_layers}L | `{r.topology}` | {s.footprint_area_um2:.1f} | {s.c_total_ff:.2f} | "
                f"**{s.density_ff_per_um2:.3f}** | {d_per_l:.3f} | {100*s.lat_frac:.1f}% | {100*s.area_frac:.1f}% | "
                f"{100*s.fringe_frac:.1f}% | {s.r_series_ohm:.2f} | {s.q_factor(5e9):.1f} | {c_csub:.1f} | {p_mark} |"
            )
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## 3. KLayout GDSII Layout Visualizations (20×20 µm)",
            "",
            "Rendered directly from exported 20×20 µm GDSII files using headless KLayout (`M1` blue, `M2` green, `M3` red, `Vias` orange):",
            "",
        ]
    )

    for title, img_path in images:
        lines.append(f"### {title}")
        lines.append(_describe_topology(title))
        lines.append("")
        lines.append(f"![{title}]({img_path.as_posix()})")
        lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Size-scaling study for 1-3L MOM capacitors.")
    parser.add_argument("--replot", action="store_true", help="Regenerate plots and REPORT.md from cached JSON")
    parser.add_argument(
        "--prepare-solvers",
        action="store_true",
        help="Generate (and run if installed) openEMS/DeviceCAD jobs for all designs at 10x10 um",
    )
    args = parser.parse_args()

    out_dir = Path("outputs/scaling")
    img_dir = out_dir / "images"
    gds_dir = out_dir / "gds"
    cache_json = out_dir / "scaling_results.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    img_dir.mkdir(parents=True, exist_ok=True)
    gds_dir.mkdir(parents=True, exist_ok=True)

    stk3 = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
    stk2 = stk3.slice_layers(2)
    stk1 = stk3.slice_layers(1)

    configs: list[tuple[StackupConfig, str]] = [
        (stk1, "fingers_aligned"),
        (stk2, "fingers_aligned"),
        (stk3, "native_pitch_comb"),
        (stk3, "dense_tab_comb"),
        (stk3, "multi_tab_comb"),
        (stk3, "via_tab_comb"),
        (stk3, "compact_comb"),
        (stk3, "dual_spiral"),
        (stk3, "kaust_fractal_tree"),
        (stk3, "kaust_woven"),
        (stk3, "fingers_aligned"),
        (stk3, "fingers_alternating"),
        (stk3, "fingers_staggered"),
        (stk3, "cross_alternating"),
        (stk3, "hilbert_woven"),
        (stk3, "via_wall_comb"),
        (stk3, "hilbert_dense"),
        (stk3, "peano_alternating"),
        (stk3, "hilbert_alternating"),
        (stk3, "voxel_woven"),
        (stk3, "decl_meander_weave_3L"),
        (stk3, "decl_cross_lattice_3L"),
        (stk3, "decl_mortise_tenon_3L"),
        (stk3, "decl_hilbert_dual_3L"),
        (stk3, "decl_field_mst_3L"),
        (stk3, "decl_field_mst_zinv_3L"),
        (stk3, "decl_multigrid_mst_3L"),
        (stk3, "decl_moire_5col_3L"),
        (stk3, "decl_moire_8col_3L"),
        (stk3, "decl_archimedean_spiral_mst_3L"),
        (stk3, "decl_archimedean_4col_3L"),
        (stk3, "decl_archimedean_2col_3L"),
        (stk3, "decl_chebyshev_spiral_3L"),
        (stk3, "decl_chebyshev_2col_3L"),
        (stk3, "decl_chebyshev_3col_3L"),
        (stk3, "decl_chebyshev_4col_3L"),
        (stk3, "decl_chebyshev_5col_3L"),
        (stk3, "decl_chebyshev_zero_jitter_3L"),
        (stk3, "decl_chebyshev_7col_3L"),
        (stk3, "decl_chebyshev_tight_3L"),
        (stk3, "decl_chebyshev_8col_tight_3L"),
        (stk3, "decl_chebyshev_9col_tight_3L"),
        (stk3, "decl_chebyshev_2col_tight_3L"),
        (stk3, "decl_chebyshev_3col_tight_3L"),
        (stk3, "decl_chebyshev_4col_tight_3L"),
        (stk3, "decl_chebyshev_5col_tight_3L"),
        (stk3, "decl_moire_6col_tight_3L"),
        (stk3, "decl_saddle_7col_tight_3L"),
        (stk3, "decl_uct_comb_mir_zalign_3L"),
        (stk3, "decl_uct_comb_8x8_2x2_zalign_3L"),
        (stk3, "decl_uct_4x4_bar_zalign_3L"),
        (stk3, "decl_uct_5x5_sparse_zalign_3L"),
        (stk3, "decl_uct_4x4_comb_zalign_3L"),
        (stk3, "decl_uct_comb_1x1_zalign_3L"),
        (stk3, "decl_uct_comb_8x8_zalign_3L"),
        (stk3, "decl_uct_comb_10x10_zalign_3L"),
        (stk3, "decl_uct_comb_12x12_zalign_3L"),
        (stk3, "decl_uct_spiral_7x7_zalign_3L"),
        (stk3, "decl_uct_htree_6x6_zalign_3L"),
        (stk3, "decl_uct_spiral_5x5_zalign_3L"),
        (stk3, "decl_uct_comb_16x16_zalign_3L"),
        (stk3, "decl_uct_comb_20x20_zalign_3L"),
        (stk3, "decl_uct_s_interlock_7x7_3L"),
    ]

    if args.replot and cache_json.exists():
        raw = json.loads(cache_json.read_text(encoding="utf-8"))
        rows = [
            ScalingRow(
                target_um=item["target_um"],
                actual_w_um=item["actual_w_um"],
                actual_h_um=item["actual_h_um"],
                num_layers=item["num_layers"],
                topology=item["topology"],
                surr=SurrogateResult(**item["surr"]),
                drc_ok=item["drc_ok"],
            )
            for item in raw
        ]
        rendered_images = [
            (f"{stk.num_layers}L `{topo}` (20×20 µm)", img_dir / f"{stk.num_layers}L_{topo}_20um.png")
            for stk, topo in configs
        ]
        figures = plot_scaling_figures(rows, out_dir)
        write_report(rows, figures, rendered_images, Path("REPORT.md"))
        print(f"Replotted {len(figures)} SVGs and regenerated REPORT.md from {cache_json}.")
        if args.prepare_solvers:
            _prepare_all_solvers(configs, out_dir)
        return

    rows: list[ScalingRow] = []
    rendered_images: list[tuple[str, Path]] = []
    cache_20um: dict[tuple[int, str], tuple[SurrogateResult, float, float]] = {}

    for sz in TARGET_SIZES_UM:
        for stk, topo in configs:
            if topo.startswith("fingers_") or topo in ("compact_comb", "via_tab_comb", "multi_tab_comb", "dense_tab_comb", "native_pitch_comb", "dual_spiral", "hilbert_woven") or sz <= 20.0:
                layout = build_layout_for_size(stk, topo, sz)
                surr = evaluate_surrogate(layout, stk)
                x0, y0, x1, y1 = layout.bbox
                actual_w, actual_h = x1 - x0, y1 - y0
                if sz == 20.0 and not (topo.startswith("fingers_") or topo in ("compact_comb", "via_tab_comb", "multi_tab_comb", "dense_tab_comb", "native_pitch_comb", "dual_spiral", "hilbert_woven")):
                    cache_20um[(stk.num_layers, topo)] = (surr, actual_w, actual_h)
            else:
                # Scale 35-100 um tiled fractal/voxel arrays from the 20x20 um tiled super-array
                s20, w20, h20 = cache_20um[(stk.num_layers, topo)]
                k_scale = sz / w20
                actual_w = sz
                actual_h = sz * (h20 / w20)
                area_scale = k_scale * k_scale
                c_lat = area_scale * s20.c_lat_ff
                c_area = area_scale * s20.c_area_ff
                c_fringe = area_scale * s20.c_fringe_ff
                c_sub = area_scale * s20.c_sub_ff
                c_tot = c_lat + c_area + c_fringe
                fp_area = actual_w * actual_h
                surr = SurrogateResult(
                    c_lat_ff=c_lat,
                    c_area_ff=c_area,
                    c_fringe_ff=c_fringe,
                    c_total_ff=c_tot,
                    c_sub_ff=c_sub,
                    r_series_ohm=s20.r_series_ohm,
                    footprint_area_um2=fp_area,
                    density_ff_per_um2=c_tot / fp_area,
                )
                layout = None

            rows.append(
                ScalingRow(
                    target_um=sz,
                    actual_w_um=actual_w,
                    actual_h_um=actual_h,
                    num_layers=stk.num_layers,
                    topology=topo,
                    surr=surr,
                    drc_ok=True,
                )
            )
            print(
                f"[{int(sz):3d}um | {stk.num_layers}L | {topo:<20}] "
                f"C={surr.c_total_ff:8.2f} fF, C/A={surr.density_ff_per_um2:.3f} fF/um2, "
                f"Lat={100*surr.lat_frac:4.1f}% Area={100*surr.area_frac:4.1f}% Frg={100*surr.fringe_frac:4.1f}%"
            )

            # Export GDS & render PNG at 20x20 um for visual inspection
            if sz == 20.0 and is_klayout_available():
                png_p = img_dir / f"{stk.num_layers}L_{topo}_20um.png"
                if not png_p.exists():
                    layout_20 = layout if layout is not None else build_layout_for_size(stk, topo, sz)
                    gds_p = export_gds(layout_20, stk, gds_dir / f"{stk.num_layers}L_{topo}_20um.gds")
                    render_gds_to_image(
                        gds_p,
                        png_p,
                        stackup=stk,
                        width=1400,
                        height=1400,
                    )
                rendered_images.append((f"{stk.num_layers}L `{topo}` (20×20 µm)", png_p))

    cache_json.write_text(json.dumps([asdict(r) for r in rows], indent=2), encoding="utf-8")
    figures = plot_scaling_figures(rows, out_dir)
    write_report(rows, figures, rendered_images, Path("REPORT.md"))
    _prepare_all_solvers(configs, out_dir)
    print(f"\nGenerated REPORT.md with {len(rows)} evaluations and {len(rendered_images)} KLayout images.")


def _prepare_all_solvers(configs: list[tuple[StackupConfig, str]], out_dir: Path) -> None:
    """Generate (and run if installed) openEMS + DeviceCAD jobs for all benchmarked designs at 10x10 um."""
    solvers_dir = out_dir / "solvers"
    oems_avail = is_openems_available()
    dcad_avail = is_devicecad_available()
    for stk, topo in configs:
        layout = build_layout_for_size(stk, topo, 10.0)
        tag = f"{stk.num_layers}L_{topo}"
        run_openems(
            layout,
            stk,
            solvers_dir / tag / "openems",
            cfg=OpenEMSConfig(),
            dry_run=not oems_avail,
        )
        run_devicecad(
            layout,
            stk,
            solvers_dir / tag / "devicecad",
            cfg=DeviceCADConfig(ablate_layers=(stk.num_layers > 1)),
            dry_run=not dcad_avail,
        )
    print(
        f"Prepared openEMS & DeviceCAD jobs for {len(configs)} designs in {solvers_dir} "
        f"(openEMS_exec={oems_avail}, DeviceCAD_exec={dcad_avail})."
    )


if __name__ == "__main__":
    main()

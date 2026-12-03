# 1–3 Layer Fractal & Algorithmic MOM Capacitor Size-Scaling Report

**PDK Stackup**: `freepdk45_m1_m3` (FreePDK45 Metal1–Metal3, low-$k$ ILD $\varepsilon_r = 2.5$, Cu BEOL)  
**Target Footprint Sizes**: $10\times 10\ \mu\text{m}$, $20\times 20\ \mu\text{m}$, $35\times 35\ \mu\text{m}$, $50\times 50\ \mu\text{m}$, and $100\times 100\ \mu\text{m}$.  
**Method**: Analytical/semi-empirical surrogate (`C_lat`, `C_area`, `C_fringe`, `C_sub`, `R_s`) with GDSII export and headless KLayout rendering.

---

## Table of Contents
- [1. Capacitance Density & Scaling Plots](#1-capacitance-density--scaling-plots)
  - [Key Scaling Observations](#key-scaling-observations)
- [2. Size-Scaling Summary Tables (FreePDK45 M1–M3)](#2-size-scaling-summary-tables-freepdk45-m1m3)
  - [Target Footprint: 10×10 µm](#target-footprint-1010-µm)
  - [Target Footprint: 20×20 µm](#target-footprint-2020-µm)
  - [Target Footprint: 35×35 µm](#target-footprint-3535-µm)
  - [Target Footprint: 50×50 µm](#target-footprint-5050-µm)
  - [Target Footprint: 100×100 µm](#target-footprint-100100-µm)
- [3. KLayout GDSII Layout Visualizations (20×20 µm)](#3-klayout-gdsii-layout-visualizations-2020-µm)
  - [1L `fingers_aligned` (20×20 µm)](#1l-fingers_aligned-2020-µm)
  - [2L `fingers_aligned` (20×20 µm)](#2l-fingers_aligned-2020-µm)
  - [3L `native_pitch_comb` (20×20 µm)](#3l-native_pitch_comb-2020-µm)
  - [3L `dense_tab_comb` (20×20 µm)](#3l-dense_tab_comb-2020-µm)
  - [3L `multi_tab_comb` (20×20 µm)](#3l-multi_tab_comb-2020-µm)
  - [3L `via_tab_comb` (20×20 µm)](#3l-via_tab_comb-2020-µm)
  - [3L `compact_comb` (20×20 µm)](#3l-compact_comb-2020-µm)
  - [3L `dual_spiral` (20×20 µm)](#3l-dual_spiral-2020-µm)
  - [3L `kaust_fractal_tree` (20×20 µm)](#3l-kaust_fractal_tree-2020-µm)
  - [3L `kaust_woven` (20×20 µm)](#3l-kaust_woven-2020-µm)
  - [3L `fingers_aligned` (20×20 µm)](#3l-fingers_aligned-2020-µm)
  - [3L `fingers_alternating` (20×20 µm)](#3l-fingers_alternating-2020-µm)
  - [3L `fingers_staggered` (20×20 µm)](#3l-fingers_staggered-2020-µm)
  - [3L `cross_alternating` (20×20 µm)](#3l-cross_alternating-2020-µm)
  - [3L `hilbert_woven` (20×20 µm)](#3l-hilbert_woven-2020-µm)
  - [3L `via_wall_comb` (20×20 µm)](#3l-via_wall_comb-2020-µm)
  - [3L `hilbert_dense` (20×20 µm)](#3l-hilbert_dense-2020-µm)
  - [3L `peano_alternating` (20×20 µm)](#3l-peano_alternating-2020-µm)
  - [3L `hilbert_alternating` (20×20 µm)](#3l-hilbert_alternating-2020-µm)
  - [3L `voxel_woven` (20×20 µm)](#3l-voxel_woven-2020-µm)
  - [3L `decl_meander_weave_3L` (20×20 µm)](#3l-decl_meander_weave_3l-2020-µm)
  - [3L `decl_cross_lattice_3L` (20×20 µm)](#3l-decl_cross_lattice_3l-2020-µm)
  - [3L `decl_mortise_tenon_3L` (20×20 µm)](#3l-decl_mortise_tenon_3l-2020-µm)
  - [3L `decl_hilbert_dual_3L` (20×20 µm)](#3l-decl_hilbert_dual_3l-2020-µm)
  - [3L `decl_field_mst_3L` (20×20 µm)](#3l-decl_field_mst_3l-2020-µm)
  - [3L `decl_field_mst_zinv_3L` (20×20 µm)](#3l-decl_field_mst_zinv_3l-2020-µm)
  - [3L `decl_multigrid_mst_3L` (20×20 µm)](#3l-decl_multigrid_mst_3l-2020-µm)
  - [3L `decl_moire_5col_3L` (20×20 µm)](#3l-decl_moire_5col_3l-2020-µm)
  - [3L `decl_moire_8col_3L` (20×20 µm)](#3l-decl_moire_8col_3l-2020-µm)
  - [3L `decl_archimedean_spiral_mst_3L` (20×20 µm)](#3l-decl_archimedean_spiral_mst_3l-2020-µm)
  - [3L `decl_archimedean_4col_3L` (20×20 µm)](#3l-decl_archimedean_4col_3l-2020-µm)
  - [3L `decl_archimedean_2col_3L` (20×20 µm)](#3l-decl_archimedean_2col_3l-2020-µm)
  - [3L `decl_chebyshev_spiral_3L` (20×20 µm)](#3l-decl_chebyshev_spiral_3l-2020-µm)
  - [3L `decl_chebyshev_2col_3L` (20×20 µm)](#3l-decl_chebyshev_2col_3l-2020-µm)
  - [3L `decl_chebyshev_3col_3L` (20×20 µm)](#3l-decl_chebyshev_3col_3l-2020-µm)
  - [3L `decl_chebyshev_4col_3L` (20×20 µm)](#3l-decl_chebyshev_4col_3l-2020-µm)
  - [3L `decl_chebyshev_5col_3L` (20×20 µm)](#3l-decl_chebyshev_5col_3l-2020-µm)
  - [3L `decl_chebyshev_zero_jitter_3L` (20×20 µm)](#3l-decl_chebyshev_zero_jitter_3l-2020-µm)
  - [3L `decl_chebyshev_7col_3L` (20×20 µm)](#3l-decl_chebyshev_7col_3l-2020-µm)
  - [3L `decl_chebyshev_tight_3L` (20×20 µm)](#3l-decl_chebyshev_tight_3l-2020-µm)
  - [3L `decl_chebyshev_8col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_8col_tight_3l-2020-µm)
  - [3L `decl_chebyshev_9col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_9col_tight_3l-2020-µm)
  - [3L `decl_chebyshev_2col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_2col_tight_3l-2020-µm)
  - [3L `decl_chebyshev_3col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_3col_tight_3l-2020-µm)
  - [3L `decl_chebyshev_4col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_4col_tight_3l-2020-µm)
  - [3L `decl_chebyshev_5col_tight_3L` (20×20 µm)](#3l-decl_chebyshev_5col_tight_3l-2020-µm)
  - [3L `decl_moire_6col_tight_3L` (20×20 µm)](#3l-decl_moire_6col_tight_3l-2020-µm)
  - [3L `decl_saddle_7col_tight_3L` (20×20 µm)](#3l-decl_saddle_7col_tight_3l-2020-µm)
  - [3L `decl_uct_comb_mir_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_mir_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_8x8_2x2_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_8x8_2x2_zalign_3l-2020-µm)
  - [3L `decl_uct_4x4_bar_zalign_3L` (20×20 µm)](#3l-decl_uct_4x4_bar_zalign_3l-2020-µm)
  - [3L `decl_uct_5x5_sparse_zalign_3L` (20×20 µm)](#3l-decl_uct_5x5_sparse_zalign_3l-2020-µm)
  - [3L `decl_uct_4x4_comb_zalign_3L` (20×20 µm)](#3l-decl_uct_4x4_comb_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_1x1_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_1x1_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_8x8_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_8x8_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_10x10_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_10x10_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_12x12_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_12x12_zalign_3l-2020-µm)
  - [3L `decl_uct_spiral_7x7_zalign_3L` (20×20 µm)](#3l-decl_uct_spiral_7x7_zalign_3l-2020-µm)
  - [3L `decl_uct_htree_6x6_zalign_3L` (20×20 µm)](#3l-decl_uct_htree_6x6_zalign_3l-2020-µm)
  - [3L `decl_uct_spiral_5x5_zalign_3L` (20×20 µm)](#3l-decl_uct_spiral_5x5_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_16x16_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_16x16_zalign_3l-2020-µm)
  - [3L `decl_uct_comb_20x20_zalign_3L` (20×20 µm)](#3l-decl_uct_comb_20x20_zalign_3l-2020-µm)
  - [3L `decl_uct_s_interlock_7x7_3L` (20×20 µm)](#3l-decl_uct_s_interlock_7x7_3l-2020-µm)

---

## 1. Capacitance Density & Scaling Plots

### Capacitance Density vs. Footprint Size
![Capacitance Density vs. Footprint Size](outputs/scaling/scaling_density_vs_size.svg)

### Per-Layer Capacitance Density vs. Footprint Size
![Per-Layer Capacitance Density vs. Footprint Size](outputs/scaling/scaling_density_per_layer_vs_size.svg)

### Total Capacitance vs. Footprint Size (Log-Log)
![Total Capacitance vs. Footprint Size (Log-Log)](outputs/scaling/scaling_ctotal_vs_size.svg)

### 3L Component Breakdown at 10×10 µm
![3L Component Breakdown at 10×10 µm](outputs/scaling/scaling_breakdown_10um.svg)

### 3L Component Breakdown at 100×100 µm
![3L Component Breakdown at 100×100 µm](outputs/scaling/scaling_breakdown_100um.svg)

### Key Scaling Observations
1. **Asymptotic Density Convergence**: As footprint size increases from $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$, busbar/perimeter rail area overhead shrinks relative to the active core, causing capacitance density ($C_{\text{total}} / A$) to converge upward toward each topology's asymptotic limit.
2. **1L → 2L → 3L Layer Scaling**: Adding metal layers nearly doubles ($1\text{L} \to 2\text{L}$) and triples ($1\text{L} \to 3\text{L}$) capacitance density for aligned fingers (`0.47` → `0.90` → `1.37 fF/um^2` at $100\times 100\ \mu\text{m}$).
3. **Lateral vs. Area/Fringe Tradeoff**:
   - **Interdigitated Fingers (`aligned` / `alternating`)** achieve the highest overall density because minimum-pitch parallel sidewalls maximize $C_{\text{lat}}$ (~72–82% of total).
   - **Alternating Fractals (`cross_alternating`, `hilbert_alternating`, `peano_alternating`)** shift a much larger share into vertical $C_{\text{area}}$ (~20–30%) and diagonal/edge $C_{\text{fringe}}$ (~23–25%), providing a tunable $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$ mix.

---

## 2. Size-Scaling Summary Tables (FreePDK45 M1–M3)

### Target Footprint: 10×10 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\text{sub}}$ | Pareto |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 3L | `decl_hilbert_dual_3L` | 91.2 | 170.22 | **1.867** | 0.622 | 67.1% | 15.8% | 17.1% | 0.11 | 1732.6 | 39.5 | ★ |
| 3L | `dense_tab_comb` | 100.7 | 168.75 | **1.676** | 0.559 | 73.6% | 10.8% | 15.6% | 0.22 | 844.5 | 40.4 | ★ |
| 3L | `dual_spiral` | 97.8 | 163.25 | **1.669** | 0.556 | 76.8% | 7.2% | 16.0% | 0.20 | 998.5 | 39.9 | ★ |
| 3L | `native_pitch_comb` | 100.7 | 167.46 | **1.663** | 0.554 | 76.6% | 6.9% | 16.5% | 0.22 | 849.9 | 40.6 | ★ |
| 3L | `multi_tab_comb` | 100.7 | 167.35 | **1.662** | 0.554 | 73.6% | 10.9% | 15.5% | 0.50 | 384.2 | 40.7 | ★ |
| 3L | `via_tab_comb` | 100.7 | 166.68 | **1.655** | 0.552 | 73.6% | 10.9% | 15.5% | 2.78 | 68.7 | 40.8 | ★ |
| 3L | `compact_comb` | 99.3 | 163.89 | **1.650** | 0.550 | 73.5% | 10.9% | 15.5% | 0.53 | 368.4 | 40.2 |  |
| 3L | `fingers_alternating` | 100.1 | 162.07 | **1.619** | 0.540 | 73.3% | 11.2% | 15.5% | 0.51 | 386.3 | 38.6 |  |
| 1L | `fingers_aligned` | 99.5 | 51.10 | **0.514** | 0.514 | 87.2% | 0.0% | 12.8% | 1.46 | 426.3 | 18.1 |  |
| 3L | `decl_mortise_tenon_3L` | 102.6 | 155.04 | **1.511** | 0.504 | 77.0% | 6.5% | 16.5% | 0.26 | 787.8 | 36.2 |  |
| 3L | `hilbert_woven` | 98.0 | 147.13 | **1.502** | 0.501 | 78.3% | 7.4% | 14.3% | 0.70 | 307.6 | 37.2 |  |
| 3L | `kaust_fractal_tree` | 95.1 | 142.66 | **1.500** | 0.500 | 69.7% | 11.9% | 18.4% | 0.10 | 2125.3 | 35.7 | ★ |
| 3L | `fingers_aligned` | 100.1 | 149.88 | **1.497** | 0.499 | 81.0% | 0.0% | 19.0% | 0.51 | 413.0 | 36.2 |  |
| 3L | `fingers_staggered` | 100.8 | 147.63 | **1.465** | 0.488 | 82.3% | 0.0% | 17.7% | 0.52 | 417.1 | 35.7 |  |
| 2L | `fingers_aligned` | 100.1 | 97.30 | **0.972** | 0.486 | 82.2% | 0.0% | 17.8% | 0.72 | 456.1 | 26.1 |  |
| 3L | `kaust_woven` | 98.6 | 140.01 | **1.420** | 0.473 | 72.0% | 2.5% | 25.5% | 0.01 | 19918.1 | 35.4 | ★ |
| 3L | `via_wall_comb` | 99.6 | 133.83 | **1.344** | 0.448 | 76.3% | 0.0% | 23.7% | 0.39 | 615.8 | 27.8 |  |
| 3L | `hilbert_dense` | 93.4 | 91.29 | **0.977** | 0.326 | 60.9% | 13.4% | 25.7% | 0.14 | 2481.0 | 29.6 |  |
| 3L | `cross_alternating` | 116.3 | 84.72 | **0.729** | 0.243 | 44.1% | 28.1% | 27.8% | 0.05 | 8331.6 | 14.5 |  |
| 3L | `peano_alternating` | 113.7 | 81.53 | **0.717** | 0.239 | 47.0% | 21.7% | 31.3% | 0.03 | 14068.9 | 17.2 |  |
| 3L | `voxel_woven` | 90.6 | 64.31 | **0.710** | 0.237 | 70.9% | 3.7% | 25.4% | 0.02 | 26812.2 | 17.5 | ★ |
| 3L | `hilbert_alternating` | 95.4 | 64.74 | **0.679** | 0.226 | 49.1% | 22.6% | 28.4% | 0.03 | 15354.6 | 16.2 |  |
| 3L | `decl_meander_weave_3L` | 99.2 | 52.25 | **0.527** | 0.176 | 76.8% | 0.0% | 23.2% | 0.03 | 19618.0 | 13.8 |  |
| 3L | `decl_cross_lattice_3L` | 103.8 | 27.60 | **0.266** | 0.089 | 76.0% | 0.0% | 24.0% | 0.03 | 34059.6 | 9.2 | ★ |

### Target Footprint: 20×20 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\text{sub}}$ | Pareto |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 3L | `decl_hilbert_dual_3L` | 361.0 | 685.45 | **1.899** | 0.633 | 67.1% | 15.7% | 17.2% | 0.03 | 1506.6 | 40.5 | ★ |
| 3L | `native_pitch_comb` | 403.0 | 690.37 | **1.713** | 0.571 | 76.8% | 6.7% | 16.5% | 0.18 | 252.8 | 42.1 | ★ |
| 3L | `dual_spiral` | 395.6 | 677.13 | **1.712** | 0.571 | 76.9% | 6.9% | 16.2% | 0.15 | 309.0 | 41.7 | ★ |
| 3L | `dense_tab_comb` | 403.0 | 688.76 | **1.709** | 0.570 | 73.7% | 10.7% | 15.6% | 0.18 | 253.5 | 41.8 | ★ |
| 3L | `multi_tab_comb` | 403.0 | 685.92 | **1.702** | 0.567 | 73.7% | 10.7% | 15.6% | 0.38 | 122.2 | 42.0 |  |
| 3L | `via_tab_comb` | 403.0 | 684.52 | **1.699** | 0.566 | 73.7% | 10.8% | 15.6% | 2.80 | 16.6 | 42.0 |  |
| 3L | `compact_comb` | 400.2 | 678.92 | **1.696** | 0.565 | 73.6% | 10.8% | 15.6% | 0.50 | 94.0 | 41.7 |  |
| 3L | `fingers_alternating` | 399.0 | 669.61 | **1.678** | 0.559 | 73.5% | 10.9% | 15.6% | 0.49 | 96.6 | 40.8 |  |
| 1L | `fingers_aligned` | 399.1 | 210.85 | **0.528** | 0.528 | 87.1% | 0.0% | 12.9% | 1.50 | 100.8 | 18.8 |  |
| 3L | `hilbert_woven` | 399.2 | 626.06 | **1.568** | 0.523 | 78.5% | 7.2% | 14.3% | 0.59 | 86.4 | 38.9 |  |
| 3L | `fingers_aligned` | 399.0 | 615.41 | **1.542** | 0.514 | 81.0% | 0.0% | 19.0% | 0.50 | 104.5 | 37.8 |  |
| 3L | `kaust_fractal_tree` | 416.1 | 641.49 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 942.2 | 37.5 |  |
| 3L | `decl_mortise_tenon_3L` | 406.4 | 624.04 | **1.536** | 0.512 | 77.0% | 6.4% | 16.6% | 0.12 | 410.8 | 37.1 |  |
| 3L | `fingers_staggered` | 400.4 | 605.30 | **1.512** | 0.504 | 82.3% | 0.0% | 17.7% | 0.50 | 106.1 | 37.2 |  |
| 2L | `fingers_aligned` | 399.0 | 399.52 | **1.001** | 0.501 | 82.1% | 0.0% | 17.9% | 0.72 | 110.3 | 27.3 |  |
| 3L | `kaust_woven` | 396.5 | 570.27 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 12215.6 | 36.0 | ★ |
| 3L | `via_wall_comb` | 399.8 | 552.90 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 146.4 | 28.9 |  |
| 3L | `hilbert_dense` | 370.2 | 375.83 | **1.015** | 0.338 | 61.4% | 13.1% | 25.6% | 0.04 | 2254.4 | 31.2 |  |
| 3L | `cross_alternating` | 385.3 | 292.40 | **0.759** | 0.253 | 45.1% | 27.1% | 27.8% | 0.02 | 6508.2 | 15.2 |  |
| 3L | `peano_alternating` | 405.4 | 302.37 | **0.746** | 0.249 | 47.7% | 21.1% | 31.2% | 0.01 | 11241.5 | 18.0 |  |
| 3L | `voxel_woven` | 420.6 | 312.59 | **0.743** | 0.248 | 71.0% | 3.6% | 25.4% | 0.01 | 14622.5 | 18.5 | ★ |
| 3L | `hilbert_alternating` | 377.5 | 268.11 | **0.710** | 0.237 | 49.9% | 21.8% | 28.3% | 0.01 | 11693.6 | 17.1 |  |
| 3L | `decl_meander_weave_3L` | 420.2 | 234.25 | **0.557** | 0.186 | 76.8% | 0.0% | 23.2% | 0.01 | 14529.1 | 14.8 |  |
| 3L | `decl_cross_lattice_3L` | 406.4 | 114.07 | **0.281** | 0.094 | 76.0% | 0.0% | 24.0% | 0.01 | 24672.4 | 9.8 | ★ |

### Target Footprint: 35×35 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\text{sub}}$ | Pareto |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 3L | `decl_hilbert_dual_3L` | 1203.3 | 2284.91 | **1.899** | 0.633 | 67.1% | 15.7% | 17.2% | 0.03 | 452.0 | 40.5 | ★ |
| 3L | `native_pitch_comb` | 1224.7 | 2119.27 | **1.731** | 0.577 | 76.8% | 6.7% | 16.5% | 0.16 | 91.3 | 42.8 | ★ |
| 3L | `dual_spiral` | 1217.3 | 2105.38 | **1.730** | 0.577 | 76.9% | 6.7% | 16.3% | 0.13 | 112.9 | 42.5 | ★ |
| 3L | `dense_tab_comb` | 1224.7 | 2110.56 | **1.723** | 0.574 | 73.7% | 10.6% | 15.6% | 0.16 | 91.7 | 42.4 |  |
| 3L | `multi_tab_comb` | 1224.7 | 2105.59 | **1.719** | 0.573 | 73.7% | 10.7% | 15.6% | 0.33 | 45.9 | 42.5 |  |
| 3L | `via_tab_comb` | 1224.7 | 2103.08 | **1.717** | 0.572 | 73.7% | 10.7% | 15.6% | 2.81 | 5.4 | 42.6 |  |
| 3L | `compact_comb` | 1224.7 | 2103.05 | **1.717** | 0.572 | 73.7% | 10.7% | 15.6% | 0.49 | 31.0 | 42.4 |  |
| 3L | `fingers_alternating` | 1222.6 | 2086.64 | **1.707** | 0.569 | 73.6% | 10.8% | 15.6% | 0.48 | 31.5 | 41.9 |  |
| 1L | `fingers_aligned` | 1226.2 | 655.51 | **0.535** | 0.535 | 87.1% | 0.0% | 12.9% | 1.51 | 32.1 | 19.2 |  |
| 3L | `hilbert_woven` | 1222.2 | 1951.93 | **1.597** | 0.532 | 78.5% | 7.1% | 14.3% | 0.54 | 30.2 | 39.6 |  |
| 3L | `fingers_aligned` | 1222.6 | 1909.59 | **1.562** | 0.521 | 81.0% | 0.0% | 19.0% | 0.49 | 34.3 | 38.5 |  |
| 3L | `kaust_fractal_tree` | 1204.8 | 1857.20 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 325.4 | 37.5 |  |
| 3L | `decl_mortise_tenon_3L` | 1248.3 | 1916.87 | **1.536** | 0.512 | 77.0% | 6.4% | 16.6% | 0.12 | 133.7 | 37.1 |  |
| 3L | `fingers_staggered` | 1225.0 | 1877.06 | **1.532** | 0.511 | 82.4% | 0.0% | 17.6% | 0.49 | 34.9 | 37.9 |  |
| 2L | `fingers_aligned` | 1222.6 | 1239.71 | **1.014** | 0.507 | 82.1% | 0.0% | 17.9% | 0.72 | 35.5 | 27.8 |  |
| 3L | `kaust_woven` | 1225.0 | 1761.93 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 3953.8 | 36.0 | ★ |
| 3L | `via_wall_comb` | 1225.6 | 1694.95 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 47.8 | 28.9 |  |
| 3L | `hilbert_dense` | 1121.4 | 1138.43 | **1.015** | 0.338 | 61.4% | 13.1% | 25.6% | 0.04 | 744.3 | 31.2 |  |
| 3L | `cross_alternating` | 1291.0 | 979.79 | **0.759** | 0.253 | 45.1% | 27.1% | 27.8% | 0.02 | 1942.2 | 15.2 |  |
| 3L | `peano_alternating` | 1144.4 | 853.70 | **0.746** | 0.249 | 47.7% | 21.1% | 31.2% | 0.01 | 3981.7 | 18.0 | ★ |
| 3L | `voxel_woven` | 1204.9 | 895.37 | **0.743** | 0.248 | 71.0% | 3.6% | 25.4% | 0.01 | 5104.9 | 18.5 | ★ |
| 3L | `hilbert_alternating` | 1250.5 | 888.15 | **0.710** | 0.237 | 49.9% | 21.8% | 28.3% | 0.01 | 3530.0 | 17.1 |  |
| 3L | `decl_meander_weave_3L` | 1204.9 | 671.63 | **0.557** | 0.186 | 76.8% | 0.0% | 23.2% | 0.01 | 5067.4 | 14.8 |  |
| 3L | `decl_cross_lattice_3L` | 1225.0 | 343.81 | **0.281** | 0.094 | 76.0% | 0.0% | 24.0% | 0.01 | 8185.7 | 9.8 | ★ |

### Target Footprint: 50×50 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\text{sub}}$ | Pareto |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 3L | `decl_hilbert_dual_3L` | 2455.7 | 4663.08 | **1.899** | 0.633 | 67.1% | 15.7% | 17.2% | 0.03 | 221.5 | 40.5 | ★ |
| 3L | `dual_spiral` | 2489.0 | 4324.65 | **1.738** | 0.579 | 76.9% | 6.7% | 16.4% | 0.13 | 58.3 | 42.8 | ★ |
| 3L | `native_pitch_comb` | 2505.5 | 4351.40 | **1.737** | 0.579 | 76.9% | 6.6% | 16.5% | 0.16 | 46.2 | 43.0 | ★ |
| 3L | `dense_tab_comb` | 2505.5 | 4332.53 | **1.729** | 0.576 | 73.7% | 10.6% | 15.6% | 0.16 | 46.4 | 42.7 |  |
| 3L | `multi_tab_comb` | 2505.5 | 4325.46 | **1.726** | 0.575 | 73.7% | 10.6% | 15.6% | 0.31 | 23.7 | 42.8 |  |
| 3L | `via_tab_comb` | 2505.5 | 4321.85 | **1.725** | 0.575 | 73.7% | 10.7% | 15.6% | 2.81 | 2.6 | 42.8 |  |
| 3L | `compact_comb` | 2498.5 | 4307.80 | **1.724** | 0.575 | 73.7% | 10.7% | 15.6% | 0.48 | 15.3 | 42.7 |  |
| 3L | `fingers_alternating` | 2502.5 | 4298.28 | **1.718** | 0.573 | 73.7% | 10.7% | 15.6% | 0.48 | 15.4 | 42.3 |  |
| 1L | `fingers_aligned` | 2499.3 | 1342.30 | **0.537** | 0.537 | 87.1% | 0.0% | 12.9% | 1.52 | 15.6 | 19.3 |  |
| 3L | `hilbert_woven` | 2494.0 | 4011.66 | **1.609** | 0.536 | 78.5% | 7.1% | 14.3% | 0.52 | 15.3 | 39.9 |  |
| 3L | `fingers_aligned` | 2502.5 | 3928.58 | **1.570** | 0.523 | 80.9% | 0.0% | 19.1% | 0.48 | 16.8 | 38.8 |  |
| 3L | `kaust_fractal_tree` | 2458.7 | 3790.20 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 159.5 | 37.5 |  |
| 3L | `fingers_staggered` | 2506.0 | 3860.71 | **1.541** | 0.514 | 82.4% | 0.0% | 17.6% | 0.48 | 17.1 | 38.1 |  |
| 3L | `decl_mortise_tenon_3L` | 2547.6 | 3911.98 | **1.536** | 0.512 | 77.0% | 6.4% | 16.6% | 0.12 | 65.5 | 37.1 |  |
| 2L | `fingers_aligned` | 2502.5 | 2550.46 | **1.019** | 0.510 | 82.1% | 0.0% | 17.9% | 0.72 | 17.3 | 28.0 |  |
| 3L | `kaust_woven` | 2500.0 | 3595.77 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 1937.3 | 36.0 | ★ |
| 3L | `via_wall_comb` | 2501.3 | 3459.09 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 23.4 | 28.9 |  |
| 3L | `hilbert_dense` | 2288.7 | 2323.34 | **1.015** | 0.338 | 61.4% | 13.1% | 25.6% | 0.04 | 364.7 | 31.2 |  |
| 3L | `cross_alternating` | 2634.7 | 1999.57 | **0.759** | 0.253 | 45.1% | 27.1% | 27.8% | 0.02 | 951.7 | 15.2 |  |
| 3L | `peano_alternating` | 2335.6 | 1742.24 | **0.746** | 0.249 | 47.7% | 21.1% | 31.2% | 0.01 | 1951.0 | 18.0 | ★ |
| 3L | `voxel_woven` | 2458.9 | 1827.29 | **0.743** | 0.248 | 71.0% | 3.6% | 25.4% | 0.01 | 2501.4 | 18.5 | ★ |
| 3L | `hilbert_alternating` | 2552.0 | 1812.54 | **0.710** | 0.237 | 49.9% | 21.8% | 28.3% | 0.01 | 1729.7 | 17.1 |  |
| 3L | `decl_meander_weave_3L` | 2458.9 | 1370.67 | **0.557** | 0.186 | 76.8% | 0.0% | 23.2% | 0.01 | 2483.0 | 14.8 |  |
| 3L | `decl_cross_lattice_3L` | 2500.0 | 701.65 | **0.281** | 0.094 | 76.0% | 0.0% | 24.0% | 0.01 | 4011.0 | 9.8 | ★ |

### Target Footprint: 100×100 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz | $C/C_{\text{sub}}$ | Pareto |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 3L | `decl_hilbert_dual_3L` | 9822.6 | 18652.31 | **1.899** | 0.633 | 67.1% | 15.7% | 17.2% | 0.03 | 55.4 | 40.5 | ★ |
| 3L | `native_pitch_comb` | 10023.0 | 17509.09 | **1.747** | 0.582 | 76.9% | 6.6% | 16.5% | 0.15 | 12.1 | 43.3 | ★ |
| 3L | `dual_spiral` | 9978.0 | 17424.32 | **1.746** | 0.582 | 76.9% | 6.6% | 16.4% | 0.12 | 15.5 | 43.2 | ★ |
| 3L | `dense_tab_comb` | 10023.0 | 17399.98 | **1.736** | 0.579 | 73.7% | 10.6% | 15.7% | 0.15 | 12.2 | 43.0 |  |
| 3L | `multi_tab_comb` | 10023.0 | 17385.81 | **1.735** | 0.578 | 73.7% | 10.6% | 15.6% | 0.29 | 6.4 | 43.0 |  |
| 3L | `via_tab_comb` | 10023.0 | 17378.52 | **1.734** | 0.578 | 73.7% | 10.6% | 15.6% | 2.82 | 0.6 | 43.1 |  |
| 3L | `compact_comb` | 9995.0 | 17329.78 | **1.734** | 0.578 | 73.7% | 10.6% | 15.6% | 0.48 | 3.8 | 43.0 |  |
| 3L | `fingers_alternating` | 10003.0 | 17303.17 | **1.730** | 0.577 | 73.7% | 10.6% | 15.6% | 0.48 | 3.9 | 42.8 |  |
| 3L | `hilbert_woven` | 9984.0 | 16195.00 | **1.622** | 0.541 | 78.6% | 7.1% | 14.4% | 0.50 | 4.0 | 40.3 |  |
| 1L | `fingers_aligned` | 10003.5 | 5402.11 | **0.540** | 0.540 | 87.1% | 0.0% | 12.9% | 1.53 | 3.9 | 19.5 |  |
| 3L | `fingers_aligned` | 10003.0 | 15795.37 | **1.579** | 0.526 | 80.9% | 0.0% | 19.1% | 0.48 | 4.2 | 39.1 |  |
| 3L | `fingers_staggered` | 10010.0 | 15651.31 | **1.564** | 0.521 | 81.7% | 0.0% | 18.3% | 0.48 | 4.3 | 38.8 |  |
| 3L | `kaust_fractal_tree` | 9834.7 | 15160.82 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 39.9 | 37.5 |  |
| 2L | `fingers_aligned` | 10003.0 | 10254.53 | **1.025** | 0.513 | 82.1% | 0.0% | 17.9% | 0.72 | 4.3 | 28.3 |  |
| 3L | `decl_mortise_tenon_3L` | 10190.3 | 15647.91 | **1.536** | 0.512 | 77.0% | 6.4% | 16.6% | 0.12 | 16.4 | 37.1 |  |
| 3L | `kaust_woven` | 10000.0 | 14383.08 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 484.3 | 36.0 | ★ |
| 3L | `via_wall_comb` | 10005.0 | 13836.35 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 5.8 | 28.9 |  |
| 3L | `hilbert_dense` | 9154.6 | 9293.34 | **1.015** | 0.338 | 61.4% | 13.1% | 25.6% | 0.04 | 91.2 | 31.2 |  |
| 3L | `cross_alternating` | 10538.7 | 7998.30 | **0.759** | 0.253 | 45.1% | 27.1% | 27.8% | 0.02 | 237.9 | 15.2 |  |
| 3L | `peano_alternating` | 9342.3 | 6968.95 | **0.746** | 0.249 | 47.7% | 21.1% | 31.2% | 0.01 | 487.8 | 18.0 | ★ |
| 3L | `voxel_woven` | 9835.6 | 7309.17 | **0.743** | 0.248 | 71.0% | 3.6% | 25.4% | 0.01 | 625.3 | 18.5 | ★ |
| 3L | `hilbert_alternating` | 10208.0 | 7250.17 | **0.710** | 0.237 | 49.9% | 21.8% | 28.3% | 0.01 | 432.4 | 17.1 |  |
| 3L | `decl_meander_weave_3L` | 9835.5 | 5482.67 | **0.557** | 0.186 | 76.8% | 0.0% | 23.2% | 0.01 | 620.8 | 14.8 |  |
| 3L | `decl_cross_lattice_3L` | 10000.0 | 2806.58 | **0.281** | 0.094 | 76.0% | 0.0% | 24.0% | 0.01 | 1002.7 | 9.8 | ★ |

---

## 3. KLayout GDSII Layout Visualizations (20×20 µm)

Rendered directly from exported 20×20 µm GDSII files using headless KLayout (`M1` blue, `M2` green, `M3` red, `Vias` orange):

### 1L `fingers_aligned` (20×20 µm)
Classical parallel-plate interdigitated finger comb where all stacked metal layers share identical horizontal polarity (`+`/`-` aligned vertically). Maximizes same-layer lateral sidewall coupling $C_{\text{lat}}$ (~81–87%) with zero vertical overlap $C_{\text{area}}$.

![1L `fingers_aligned` (20×20 µm)](outputs/scaling/images/1L_fingers_aligned_20um.png)

### 2L `fingers_aligned` (20×20 µm)
Classical parallel-plate interdigitated finger comb where all stacked metal layers share identical horizontal polarity (`+`/`-` aligned vertically). Maximizes same-layer lateral sidewall coupling $C_{\text{lat}}$ (~81–87%) with zero vertical overlap $C_{\text{area}}$.

![2L `fingers_aligned` (20×20 µm)](outputs/scaling/images/2L_fingers_aligned_20um.png)

### 3L `native_pitch_comb` (20×20 µm)
3D Vernier interweave comb that packs each metal layer at its own native BEOL minimum pitch (`M1` at `0.065/0.065 µm`, `M2–M3` at `0.070/0.070 µm` on FreePDK45) with dense-tab vertical rails, achieving the highest density/layer (`0.582 fF/µm²/L` at 100×100 µm).

![3L `native_pitch_comb` (20×20 µm)](outputs/scaling/images/3L_native_pitch_comb_20um.png)

### 3L `dense_tab_comb` (20×20 µm)
Alternating comb packing via-landing tabs along `min_width` vertical rails at the tightest DRC-legal tab pitch (`pad_w + s_min`), achieving low $R_s$ (`0.15–0.22 Ω`) and high density/layer.

![3L `dense_tab_comb` (20×20 µm)](outputs/scaling/images/3L_dense_tab_comb_20um.png)

### 3L `multi_tab_comb` (20×20 µm)
Alternating comb with `min_width` vertical rails and periodic distributed via-landing tabs along the rail length to lower series resistance $R_s$ relative to corner-only via tabs.

![3L `multi_tab_comb` (20×20 µm)](outputs/scaling/images/3L_multi_tab_comb_20um.png)

### 3L `via_tab_comb` (20×20 µm)
Alternating comb using `min_width` vertical rails with corner via-landing tabs and guaranteed even finger count, reducing perimeter rail dead area while maintaining multi-layer via strapping.

![3L `via_tab_comb` (20×20 µm)](outputs/scaling/images/3L_via_tab_comb_20um.png)

### 3L `compact_comb` (20×20 µm)
Alternating 3L comb with horizontal busbars shrunk to `w_min` and vias moved onto side vertical rails; outer fingers are polarity-flipped so the rail-to-finger gap actively contributes $C_{\text{lat}}$.

![3L `compact_comb` (20×20 µm)](outputs/scaling/images/3L_compact_comb_20um.png)

### 3L `dual_spiral` (20×20 µm)
180°-symmetric non-comb dual rectangular spiral using each layer's native minimum pitch with alternating cross-layer polarity and dense-tab vertical rail strapping; matches `native_pitch_comb` density (`0.582 fF/µm²/L`) with lower $R_s$ and structural symmetry.

![3L `dual_spiral` (20×20 µm)](outputs/scaling/images/3L_dual_spiral_20um.png)

### 3L `kaust_fractal_tree` (20×20 µm)
Complementary interlocking Hilbert-tree with a central Signal spine and outer Ground frame connected via `w_min`/`s_min` tree branches (`0` core vias) and alternating `M1–M3` polarity via dense-tab side rails.

![3L `kaust_fractal_tree` (20×20 µm)](outputs/scaling/images/3L_kaust_fractal_tree_20um.png)

### 3L `kaust_woven` (20×20 µm)
3D over-under woven lattice (`M1`/`M3` horizontal weft, `M2` vertical warp) tied at staggered checkerboard same-polarity via nodes; delivers ultra-low $R_s$ (`<0.01–0.05 Ω`) and peak RF quality factor $Q$.

![3L `kaust_woven` (20×20 µm)](outputs/scaling/images/3L_kaust_woven_20um.png)

### 3L `fingers_aligned` (20×20 µm)
Classical parallel-plate interdigitated finger comb where all stacked metal layers share identical horizontal polarity (`+`/`-` aligned vertically). Maximizes same-layer lateral sidewall coupling $C_{\text{lat}}$ (~81–87%) with zero vertical overlap $C_{\text{area}}$.

![3L `fingers_aligned` (20×20 µm)](outputs/scaling/images/3L_fingers_aligned_20um.png)

### 3L `fingers_alternating` (20×20 µm)
Interdigitated finger comb with opposite polarity on adjacent metal layers (`M1`+, `M2`-, `M3`+ per finger column), bridged by outer vertical busbars. Harvests ~11% vertical $C_{\text{area}}$ on top of $C_{\text{lat}}$.

![3L `fingers_alternating` (20×20 µm)](outputs/scaling/images/3L_fingers_alternating_20um.png)

### 3L `fingers_staggered` (20×20 µm)
Interdigitated fingers shifted laterally by half a pitch on odd metal layers (`M2`) relative to `M1`/`M3`, trading direct vertical overlap for diagonal inter-layer fringing capacitance.

![3L `fingers_staggered` (20×20 µm)](outputs/scaling/images/3L_fingers_staggered_20um.png)

### 3L `cross_alternating` (20×20 µm)
Symmetric cross-fractal tree with alternating `M1–M3` polarity, shifting ~27–28% of total capacitance into vertical parallel-plate $C_{\text{area}}$ and ~28% into $C_{\text{fringe}}$.

![3L `cross_alternating` (20×20 µm)](outputs/scaling/images/3L_cross_alternating_20um.png)

### 3L `hilbert_woven` (20×20 µm)
3-layer orthogonal interwoven Hilbert fractal (`M1` horizontal, `M2` vertical, `M3` woven cross-strapping) achieving balanced $C_{\text{lat}}$ (~78.5%) and vertical $C_{\text{area}}$ (~7.1%) without comb rails.

![3L `hilbert_woven` (20×20 µm)](outputs/scaling/images/3L_hilbert_woven_20um.png)

### 3L `via_wall_comb` (20×20 µm)
3D cross-layer via-wall comb placing `M1–VIA1–M2–VIA2–M3` vertical electrode walls throughout the active core, harvesting via-to-via lateral capacitance through the ILD at the cost of coarser core pitch.

![3L `via_wall_comb` (20×20 µm)](outputs/scaling/images/3L_via_wall_comb_20um.png)

### 3L `hilbert_dense` (20×20 µm)
Stride-4 interleaved Hilbert space-filling curve packed at `w_min`/`s_min` pitch with alternating layer polarity, increasing perimeter length and shifting ~25.6% of capacitance into $C_{\text{fringe}}$.

![3L `hilbert_dense` (20×20 µm)](outputs/scaling/images/3L_hilbert_dense_20um.png)

### 3L `peano_alternating` (20×20 µm)
Recursive Peano space-filling fractal with alternating vertical polarity, maximizing edge/corner fringing (~31.2% $C_{\text{fringe}}$) and achieving very high $Q$ due to parallel perimeter feeding.

![3L `peano_alternating` (20×20 µm)](outputs/scaling/images/3L_peano_alternating_20um.png)

### 3L `hilbert_alternating` (20×20 µm)
Classical space-filling Hilbert fractal with opposite polarity on adjacent metal layers, yielding a tunable coupling mix (~50% $C_{\text{lat}}$, ~22% $C_{\text{area}}$, ~28% $C_{\text{fringe}}$) and ultra-low $R_s$.

![3L `hilbert_alternating` (20×20 µm)](outputs/scaling/images/3L_hilbert_alternating_20um.png)

### 3L `voxel_woven` (20×20 µm)
3D woven voxel-grid capacitor generated by discrete unit-cell alternation across `M1–M3` with checkerboard via stitching, serving as the structured baseline for Simulated Annealing voxel search.

![3L `voxel_woven` (20×20 µm)](outputs/scaling/images/3L_voxel_woven_20um.png)

### 3L `decl_meander_weave_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`) 3D alternating meander-weave with `mirror_y` symmetry, `z_invert_odd=true`, and core vias; discovered via the Pareto+Novelty gate (`Q@5GHz = 54527.0`, `novelty = 0.453`).

![3L `decl_meander_weave_3L` (20×20 µm)](outputs/scaling/images/3L_decl_meander_weave_3L_20um.png)

### 3L `decl_cross_lattice_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`) 3D interlocking cross-lattice with `mirror_y` symmetry, `z_invert_odd=true`, and core via strapping; expands the 3D Pareto hypervolume (`hv_gain = 0.000178`) in the ultra-high-$Q$ regime (`Q@5GHz = 102239.1`).

![3L `decl_cross_lattice_3L` (20×20 µm)](outputs/scaling/images/3L_decl_cross_lattice_3L_20um.png)

### 3L `decl_mortise_tenon_3L` (20×20 µm)
Declarative-IR (`mortise_tenon`) 3D mortise-tenon interlocking array (Chen et al., DATE 2017) with shared `-` mortise outer walls, recessed `+` tenon central spine, and per-layer native-pitch (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`) cavity fingers; clears `density/L > 0.5 fF/µm²/L` (`0.515 fF/µm²/L`) while expanding the 3D Pareto hypervolume (`hv_gain = 0.016305`, `Q@5GHz = 784.1`).

![3L `decl_mortise_tenon_3L` (20×20 µm)](outputs/scaling/images/3L_decl_mortise_tenon_3L_20um.png)

### 3L `decl_hilbert_dual_3L` (20×20 µm)
Declarative-IR (`routing_graph`) 3D Dual-Interleaved Hilbert + Planar-Dual Tree (order-5, `0.14 µm` native pitch) with full `M1/M3 ↔ M2` z-inversion and via-strapped perimeter busbars; achieves `1.915 fF/µm²` (`0.638 fF/µm²/L`, +18.7% over `fingers_alternating` at `10×10 µm`) with `16.0% C_area`, `17.0% C_fringe`, `Q@5GHz = 1759.4`, and expands 3D Pareto hypervolume by `hv_gain = 0.092970`.

![3L `decl_hilbert_dual_3L` (20×20 µm)](outputs/scaling/images/3L_decl_hilbert_dual_3L_20um.png)

### 3L `decl_field_mst_3L` (20×20 µm)
Declarative-IR (`field_mst`) equipotential contour Minimum Spanning Tree (`vortex`, `dipole`, `harmonic`) paired with its guaranteed-connected planar-dual counter-electrode at native pitch (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`); achieves `2.014 fF/µm²` (`0.671 fF/µm²/L`, +19.8% over `fingers_alternating`) with `Q@5GHz = 828.2` (`hv_gain = 0.016256`).

![3L `decl_field_mst_3L` (20×20 µm)](outputs/scaling/images/3L_decl_field_mst_3L_20um.png)

### 3L `decl_field_mst_zinv_3L` (20×20 µm)
Declarative-IR (`field_mst` with `z_invert_odd=true`) equipotential MST with odd-layer polarity inversion (`M1/M3 ↔ M2`); boosts vertical `C_area` to `7.2%`, achieving `2.128 fF/µm²` (`0.709 fF/µm²/L`, +26.6% over `fingers_alternating`) and `C/C_sub = 42.7` with `Q@5GHz = 783.9` (`hv_gain = 0.037320`).

![3L `decl_field_mst_zinv_3L` (20×20 µm)](outputs/scaling/images/3L_decl_field_mst_zinv_3L_20um.png)

### 3L `decl_multigrid_mst_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=3`, `z_invert_odd=true`) parallel-fed 3-column equipotential MST separated by via-strapped internal (`-`, `+`) busbar spines; cuts `R_s` to `0.02 Ω` and raises `Q@5GHz` to `1879.6` at `1.980 fF/µm²` (`0.660 fF/µm²/L`, `novelty = 0.519`, `hv_gain = 0.002643`).

![3L `decl_multigrid_mst_3L` (20×20 µm)](outputs/scaling/images/3L_decl_multigrid_mst_3L_20um.png)

### 3L `decl_moire_5col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=5`, `z_invert_odd=true`) 5-column parallel-fed twisted Moiré-interference MST (`moire`, `vortex`, `dipole`) with via-strapped internal (`-`, `+`) busbar spines; achieves `1.883 fF/µm²` (`0.628 fF/µm²/L`, +12.0% over `fingers_alternating`) and pushes `Q@5GHz` to `2559.4` (`hv_gain = 0.003795`).

![3L `decl_moire_5col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_moire_5col_3L_20um.png)

### 3L `decl_moire_8col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=6` capped, `z_invert_odd=true`) 6-column parallel-fed twisted Moiré-interference MST (`moire`, `vortex`, `dipole`) with via-strapped internal (`-`, `+`) busbar spines; pushes `Q@5GHz` to `2939.1` at `1.679 fF/µm²` (`0.560 fF/µm²/L`, `hv_gain = 0.000698`).

![3L `decl_moire_8col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_moire_8col_3L_20um.png)

### 3L `decl_archimedean_spiral_mst_3L` (20×20 µm)
Declarative-IR (`field_mst`, `archimedean` spiral equipotential field `cos(14r + 2θ)`, `jitter=0.005`, `z_invert_odd=true`) smooth spiral-contour MST paired with its planar-dual counter-electrode; sets a new peak density of `2.323 fF/µm²` (`0.774 fF/µm²/L`, +38.2% over `fingers_alternating`) with `8.0% C_area`, `Q@5GHz = 718.0`, and `hv_gain = 0.069195`.

![3L `decl_archimedean_spiral_mst_3L` (20×20 µm)](outputs/scaling/images/3L_decl_archimedean_spiral_mst_3L_20um.png)

### 3L `decl_archimedean_4col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=4`, `archimedean` spiral field, `jitter=0.002`, `z_invert_odd=true`) 4-column parallel-fed Archimedean spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.915 fF/µm²` (`0.638 fF/µm²/L`, +13.9% over `fingers_alternating`) with `8.7% C_area`, `Q@5GHz = 2263.8`, and `hv_gain = 0.000232`.

![3L `decl_archimedean_4col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_archimedean_4col_3L_20um.png)

### 3L `decl_archimedean_2col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=2`, `archimedean` spiral field, `jitter=0.002`, `z_invert_odd=true`) 2-column parallel-fed Archimedean spiral MST with central via-strapped (`-`, `+`) busbar spines; achieves `2.176 fF/µm²` (`0.725 fF/µm²/L`, +29.5% over `fingers_alternating`) with `8.1% C_area`, `Q@5GHz = 1317.0`, and `hv_gain = 0.003744`.

![3L `decl_archimedean_2col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_archimedean_2col_3L_20um.png)

### 3L `decl_chebyshev_spiral_3L` (20×20 µm)
Declarative-IR (`field_mst`, `chebyshev` $L_\infty$ spiral equipotential field `cos(22 max(|x|,|y|) + 0.5θ)`, `jitter=0.001`, `z_invert_odd=true`) Manhattan-aligned concentric spiral MST paired with its planar-dual counter-electrode; sets a new peak density of `2.409 fF/µm²` (`0.803 fF/µm²/L`, +43.3% over `fingers_alternating`) with `Q@5GHz = 692.4` and `hv_gain = 0.030470`.

![3L `decl_chebyshev_spiral_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_spiral_3L_20um.png)

### 3L `decl_chebyshev_2col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=2`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 2-column parallel-fed Chebyshev spiral MST with central via-strapped (`-`, `+`) busbar spines; achieves `2.260 fF/µm²` (`0.753 fF/µm²/L`, +34.5% over `fingers_alternating`) with `Q@5GHz = 1268.4` and `hv_gain = 0.002573`.

![3L `decl_chebyshev_2col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_2col_3L_20um.png)

### 3L `decl_chebyshev_3col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=3`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 3-column parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `2.102 fF/µm²` (`0.701 fF/µm²/L`, +25.0% over `fingers_alternating`) while raising `Q@5GHz` to `1770.6` (`hv_gain = 0.001122`).

![3L `decl_chebyshev_3col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_3col_3L_20um.png)

### 3L `decl_chebyshev_4col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=4`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 4-column parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.977 fF/µm²` (`0.659 fF/µm²/L`, +17.6% over `fingers_alternating`) with `8.5% C_area`, `Q@5GHz = 2192.1`, and `hv_gain = 0.000468`.

![3L `decl_chebyshev_4col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_4col_3L_20um.png)

### 3L `decl_chebyshev_5col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=5`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 5-column parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; achieves `1.905 fF/µm²` (`0.635 fF/µm²/L`, +13.3% over `fingers_alternating`) and pushes `Q@5GHz` to `2529.5` (`hv_gain = 0.000125`).

![3L `decl_chebyshev_5col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_5col_3L_20um.png)

### 3L `decl_chebyshev_zero_jitter_3L` (20×20 µm)
Declarative-IR (`field_mst`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) deterministic zero-jitter concentric spiral MST paired with its planar-dual counter-electrode; sets the highest recorded density of `2.410 fF/µm²` (`0.803 fF/µm²/L`, +43.4% over `fingers_alternating`) with `Q@5GHz = 692.1` (`hv_gain = 0.000155`).

![3L `decl_chebyshev_zero_jitter_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_zero_jitter_3L_20um.png)

### 3L `decl_chebyshev_7col_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=7`, `rail_width_um=0.22`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 7-column parallel-fed Chebyshev spiral MST with via-strapped internal (`-`, `+`) busbar spines; pushes `Q@5GHz` to `3181.0` at `1.647 fF/µm²` (`0.549 fF/µm²/L`, `hv_gain = 0.000415`).

![3L `decl_chebyshev_7col_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_7col_3L_20um.png)

### 3L `decl_chebyshev_tight_3L` (20×20 µm)
Declarative-IR (`field_mst`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) tight-rail deterministic Chebyshev spiral MST; achieves `2.407 fF/µm²` (`0.802 fF/µm²/L`, +43.2% over `fingers_alternating`) with `Q@5GHz = 698.0` and `hv_gain = 0.008331`.

![3L `decl_chebyshev_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_tight_3L_20um.png)

### 3L `decl_chebyshev_8col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=8`, `rail_width_um=0.20`, `chebyshev` $L_\infty$ spiral field, `jitter=0.001`, `z_invert_odd=true`) 8-column parallel-fed Chebyshev spiral MST; drops `R_s` to `0.01 Ω` and pushes `Q@5GHz` to `3313.8` at `1.650 fF/µm²` (`0.550 fF/µm²/L`, `hv_gain = 0.000272`).

![3L `decl_chebyshev_8col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_8col_tight_3L_20um.png)

### 3L `decl_chebyshev_9col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=9`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) 9-column parallel-fed Chebyshev spiral MST; pushes `Q@5GHz` to `3538.9` (`R_s = 0.01 Ω`) at `1.555 fF/µm²` (`0.518 fF/µm²/L`, `hv_gain = 0.000143`).

![3L `decl_chebyshev_9col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_9col_tight_3L_20um.png)

### 3L `decl_chebyshev_2col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=2`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) tight-rail 2-column parallel-fed Chebyshev spiral MST; achieves `2.257 fF/µm²` (`0.752 fF/µm²/L`, +34.3% over `fingers_alternating`) with `Q@5GHz = 1275.6` (`hv_gain = 0.000957`).

![3L `decl_chebyshev_2col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_2col_tight_3L_20um.png)

### 3L `decl_chebyshev_3col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=3`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) tight-rail 3-column parallel-fed Chebyshev spiral MST; achieves `2.177 fF/µm²` (`0.726 fF/µm²/L`, +29.5% over `fingers_alternating`) with `Q@5GHz = 1735.2` (`hv_gain = 0.001526`).

![3L `decl_chebyshev_3col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_3col_tight_3L_20um.png)

### 3L `decl_chebyshev_4col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=4`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) tight-rail 4-column parallel-fed Chebyshev spiral MST; achieves `2.089 fF/µm²` (`0.696 fF/µm²/L`, +24.3% over `fingers_alternating`) with `Q@5GHz = 2121.9` (`hv_gain = 0.001192`).

![3L `decl_chebyshev_4col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_4col_tight_3L_20um.png)

### 3L `decl_chebyshev_5col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=5`, `rail_width_um=0.18`, `chebyshev` $L_\infty$ spiral field, `jitter=0.0`, `z_invert_odd=true`) tight-rail 5-column parallel-fed Chebyshev spiral MST; achieves `1.900 fF/µm²` (`0.633 fF/µm²/L`, +13.1% over `fingers_alternating`) with `Q@5GHz = 2541.2` (`hv_gain = 0.000456`).

![3L `decl_chebyshev_5col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_chebyshev_5col_tight_3L_20um.png)

### 3L `decl_moire_6col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=6`, `rail_width_um=0.18`, `moire`/`vortex`/`dipole` fields, `jitter=0.0`, `z_invert_odd=true`) tight-rail 6-column parallel-fed Moire-vortex-dipole MST; achieves `1.908 fF/µm²` (`0.636 fF/µm²/L`, +13.5% over `fingers_alternating`) with `Q@5GHz = 2752.6` (`hv_gain = 0.000683`).

![3L `decl_moire_6col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_moire_6col_tight_3L_20um.png)

### 3L `decl_saddle_7col_tight_3L` (20×20 µm)
Declarative-IR (`multigrid_mst`, `gx=7`, `rail_width_um=0.18`, `saddle`/`harmonic`/`vortex` fields, `jitter=0.0`, `z_invert_odd=true`) tight-rail 7-column parallel-fed saddle-harmonic-vortex MST; achieves `1.757 fF/µm²` (`0.586 fF/µm²/L`, +4.6% over `fingers_alternating`) with `Q@5GHz = 3054.2` (`hv_gain = 0.000359`).

![3L `decl_saddle_7col_tight_3L` (20×20 µm)](outputs/scaling/images/3L_decl_saddle_7col_tight_3L_20um.png)

### 3L `decl_uct_comb_mir_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `6x6` interdigitated comb, `nx=1`, `ny=2`, `mirror_y`, `z_invert_odd=false`, `replicate_layers=true`) aligned-Z dense-via high-Q comb; achieves `0.679 fF/µm²` (`0.226 fF/µm²/L`) with `Q@5GHz = 131936.7`, `novelty = 0.400`, and `hv_gain = 0.005175`.

![3L `decl_uct_comb_mir_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_mir_zalign_3L_20um.png)

### 3L `decl_uct_comb_8x8_2x2_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `8x8` interdigitated comb, `nx=2`, `ny=2`, `z_invert_odd=false`, `replicate_layers=true`) aligned-Z 2x2-tiled high-Q comb; achieves `0.691 fF/µm²` (`0.230 fF/µm²/L`) with `Q@5GHz = 89579.8`, `C/Csub = 16.9`, and `hv_gain = 0.002672`.

![3L `decl_uct_comb_8x8_2x2_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_8x8_2x2_zalign_3L_20um.png)

### 3L `decl_uct_4x4_bar_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `4x4` parallel bars, `z_invert_odd=false`, `replicate_layers=true`) ultra-high-Q aligned-Z bar pair; achieves `0.190 fF/µm²` (`0.063 fF/µm²/L`) with `Q@5GHz = 321568.6` (`hv_gain = 0.000468`).

![3L `decl_uct_4x4_bar_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_4x4_bar_zalign_3L_20um.png)

### 3L `decl_uct_5x5_sparse_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `5x5` sparse L-comb, `z_invert_odd=false`, `replicate_layers=true`) ultra-high-Q aligned-Z comb; achieves `0.331 fF/µm²` (`0.110 fF/µm²/L`) with `Q@5GHz = 219838.3` (`hv_gain = 0.000471`).

![3L `decl_uct_5x5_sparse_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_5x5_sparse_zalign_3L_20um.png)

### 3L `decl_uct_4x4_comb_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `4x4` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.053 fF/µm²` (`0.351 fF/µm²/L`, +8.7% over `fingers_alternating`) with `Q@5GHz = 96830.5` (`hv_gain = 0.004595`).

![3L `decl_uct_4x4_comb_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_4x4_comb_zalign_3L_20um.png)

### 3L `decl_uct_comb_1x1_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `6x6` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.208 fF/µm²` (`0.403 fF/µm²/L`, +22.8% over `fingers_alternating`) with `Q@5GHz = 80308.1` (`hv_gain = 0.003673`).

![3L `decl_uct_comb_1x1_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_1x1_zalign_3L_20um.png)

### 3L `decl_uct_comb_8x8_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `8x8` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.280 fF/µm²` (`0.427 fF/µm²/L`, +22.2% over `fingers_alternating`) with `Q@5GHz = 72672.2` (`hv_gain = 0.001880`).

![3L `decl_uct_comb_8x8_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_8x8_zalign_3L_20um.png)

### 3L `decl_uct_comb_10x10_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `10x10` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.335 fF/µm²` (`0.445 fF/µm²/L`, +13.5% over `fingers_alternating`) with `Q@5GHz = 66994.9` (`hv_gain = 0.001380`).

![3L `decl_uct_comb_10x10_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_10x10_zalign_3L_20um.png)

### 3L `decl_uct_comb_12x12_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `12x12` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.379 fF/µm²` (`0.460 fF/µm²/L`, +10.8% over `fingers_alternating`) with `Q@5GHz = 62460.2` (`hv_gain = 0.001570`).

![3L `decl_uct_comb_12x12_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_12x12_zalign_3L_20um.png)

### 3L `decl_uct_spiral_7x7_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `7x7` spiral meander, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z spiral; achieves `0.545 fF/µm²` (`0.182 fF/µm²/L`) with `Q@5GHz = 130608.0` (`hv_gain = 0.000179`).

![3L `decl_uct_spiral_7x7_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_spiral_7x7_zalign_3L_20um.png)

### 3L `decl_uct_htree_6x6_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `6x6` H-tree interdigitated, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z H-tree; achieves `0.562 fF/µm²` (`0.187 fF/µm²/L`) with `Q@5GHz = 139919.2` (`hv_gain = 0.000154`).

![3L `decl_uct_htree_6x6_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_htree_6x6_zalign_3L_20um.png)

### 3L `decl_uct_spiral_5x5_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `5x5` tight spiral, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z spiral; achieves `0.784 fF/µm²` (`0.261 fF/µm²/L`) with `Q@5GHz = 117474.3` (`hv_gain = 0.000398`).

![3L `decl_uct_spiral_5x5_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_spiral_5x5_zalign_3L_20um.png)

### 3L `decl_uct_comb_16x16_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `16x16` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.443 fF/µm²` (`0.481 fF/µm²/L`, +7.6% over `fingers_alternating`) with `Q@5GHz = 55634.4` (`hv_gain = 0.003215`).

![3L `decl_uct_comb_16x16_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_16x16_zalign_3L_20um.png)

### 3L `decl_uct_comb_20x20_zalign_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `20x20` interdigitated comb, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z comb; achieves `1.485 fF/µm²` (`0.495 fF/µm²/L`, +4.6% over `fingers_alternating`) with `Q@5GHz = 50578.0` (`hv_gain = 0.002177`).

![3L `decl_uct_comb_20x20_zalign_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_comb_20x20_zalign_3L_20um.png)

### 3L `decl_uct_s_interlock_7x7_3L` (20×20 µm)
Declarative-IR (`unit_cell_tiling`, `7x7` S-meander interlock, `z_invert_odd=false`, `replicate_layers=true`) high-Q aligned-Z S-interlock; achieves `1.360 fF/µm²` (`0.453 fF/µm²/L`, +31.7% over `fingers_alternating`) with `Q@5GHz = 70074.8` (`hv_gain = 0.000101`).

![3L `decl_uct_s_interlock_7x7_3L` (20×20 µm)](outputs/scaling/images/3L_decl_uct_s_interlock_7x7_3L_20um.png)

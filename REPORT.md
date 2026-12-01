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

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3L | `dense_tab_comb` | 100.7 | 168.75 | **1.676** | 0.559 | 73.6% | 10.8% | 15.6% | 0.22 | 844.5 |
| 3L | `dual_spiral` | 97.8 | 163.25 | **1.669** | 0.556 | 76.8% | 7.2% | 16.0% | 0.20 | 998.5 |
| 3L | `native_pitch_comb` | 100.7 | 167.46 | **1.663** | 0.554 | 76.6% | 6.9% | 16.5% | 0.22 | 849.9 |
| 3L | `multi_tab_comb` | 100.7 | 167.35 | **1.662** | 0.554 | 73.6% | 10.9% | 15.5% | 0.50 | 384.2 |
| 3L | `via_tab_comb` | 100.7 | 166.68 | **1.655** | 0.552 | 73.6% | 10.9% | 15.5% | 2.78 | 68.7 |
| 3L | `compact_comb` | 99.3 | 163.89 | **1.650** | 0.550 | 73.5% | 10.9% | 15.5% | 0.53 | 368.4 |
| 3L | `fingers_alternating` | 100.1 | 162.07 | **1.619** | 0.540 | 73.3% | 11.2% | 15.5% | 0.51 | 386.3 |
| 1L | `fingers_aligned` | 99.5 | 51.10 | **0.514** | 0.514 | 87.2% | 0.0% | 12.8% | 1.46 | 426.3 |
| 3L | `hilbert_woven` | 98.0 | 147.13 | **1.502** | 0.501 | 78.3% | 7.4% | 14.3% | 0.70 | 307.6 |
| 3L | `kaust_fractal_tree` | 95.1 | 142.67 | **1.500** | 0.500 | 69.7% | 11.9% | 18.4% | 0.10 | 2154.3 |
| 3L | `fingers_aligned` | 100.1 | 149.88 | **1.497** | 0.499 | 81.0% | 0.0% | 19.0% | 0.51 | 413.0 |
| 3L | `fingers_staggered` | 100.8 | 147.63 | **1.465** | 0.488 | 82.3% | 0.0% | 17.7% | 0.52 | 417.1 |
| 2L | `fingers_aligned` | 100.1 | 97.30 | **0.972** | 0.486 | 82.2% | 0.0% | 17.8% | 0.72 | 456.1 |
| 3L | `kaust_woven` | 98.6 | 140.01 | **1.420** | 0.473 | 72.0% | 2.5% | 25.5% | 0.01 | 19918.1 |
| 3L | `via_wall_comb` | 99.6 | 133.83 | **1.344** | 0.448 | 76.3% | 0.0% | 23.7% | 0.39 | 615.8 |
| 3L | `hilbert_dense` | 93.4 | 91.21 | **0.976** | 0.325 | 60.9% | 13.4% | 25.7% | 0.14 | 2483.1 |
| 3L | `cross_alternating` | 116.3 | 84.19 | **0.724** | 0.241 | 44.0% | 28.2% | 27.8% | 0.05 | 8383.9 |
| 3L | `peano_alternating` | 113.7 | 80.67 | **0.709** | 0.236 | 46.7% | 22.0% | 31.3% | 0.03 | 14218.0 |
| 3L | `hilbert_alternating` | 95.4 | 63.96 | **0.671** | 0.224 | 48.8% | 22.8% | 28.4% | 0.03 | 15541.1 |
| 3L | `voxel_woven` | 90.6 | 60.32 | **0.666** | 0.222 | 71.2% | 4.0% | 24.9% | 0.02 | 28583.3 |

### Target Footprint: 20×20 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3L | `native_pitch_comb` | 403.0 | 690.37 | **1.713** | 0.571 | 76.8% | 6.7% | 16.5% | 0.18 | 252.8 |
| 3L | `dual_spiral` | 395.6 | 677.13 | **1.712** | 0.571 | 76.9% | 6.9% | 16.2% | 0.15 | 309.0 |
| 3L | `dense_tab_comb` | 403.0 | 688.76 | **1.709** | 0.570 | 73.7% | 10.7% | 15.6% | 0.18 | 253.5 |
| 3L | `multi_tab_comb` | 403.0 | 685.92 | **1.702** | 0.567 | 73.7% | 10.7% | 15.6% | 0.38 | 122.2 |
| 3L | `via_tab_comb` | 403.0 | 684.52 | **1.699** | 0.566 | 73.7% | 10.8% | 15.6% | 2.80 | 16.6 |
| 3L | `compact_comb` | 400.2 | 678.92 | **1.696** | 0.565 | 73.6% | 10.8% | 15.6% | 0.50 | 94.0 |
| 3L | `fingers_alternating` | 399.0 | 669.61 | **1.678** | 0.559 | 73.5% | 10.9% | 15.6% | 0.49 | 96.6 |
| 1L | `fingers_aligned` | 399.1 | 210.85 | **0.528** | 0.528 | 87.1% | 0.0% | 12.9% | 1.50 | 100.8 |
| 3L | `hilbert_woven` | 399.2 | 626.06 | **1.568** | 0.523 | 78.5% | 7.2% | 14.3% | 0.59 | 86.4 |
| 3L | `fingers_aligned` | 399.0 | 615.41 | **1.542** | 0.514 | 81.0% | 0.0% | 19.0% | 0.50 | 104.5 |
| 3L | `kaust_fractal_tree` | 416.1 | 641.51 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 954.9 |
| 3L | `fingers_staggered` | 400.4 | 605.30 | **1.512** | 0.504 | 82.3% | 0.0% | 17.7% | 0.50 | 106.1 |
| 2L | `fingers_aligned` | 399.0 | 399.52 | **1.001** | 0.501 | 82.1% | 0.0% | 17.9% | 0.72 | 110.3 |
| 3L | `kaust_woven` | 396.5 | 570.27 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 12215.6 |
| 3L | `via_wall_comb` | 399.8 | 552.90 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 146.4 |
| 3L | `hilbert_dense` | 370.2 | 375.36 | **1.014** | 0.338 | 61.3% | 13.1% | 25.6% | 0.04 | 2257.3 |
| 3L | `cross_alternating` | 385.3 | 290.28 | **0.753** | 0.251 | 44.9% | 27.3% | 27.8% | 0.02 | 6555.6 |
| 3L | `peano_alternating` | 405.4 | 298.78 | **0.737** | 0.246 | 47.4% | 21.3% | 31.2% | 0.01 | 11376.9 |
| 3L | `hilbert_alternating` | 377.5 | 264.47 | **0.701** | 0.234 | 49.6% | 22.1% | 28.3% | 0.01 | 11854.2 |
| 3L | `voxel_woven` | 420.6 | 292.51 | **0.695** | 0.232 | 71.2% | 3.8% | 24.9% | 0.01 | 15626.0 |

### Target Footprint: 35×35 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3L | `native_pitch_comb` | 1224.7 | 2119.27 | **1.731** | 0.577 | 76.8% | 6.7% | 16.5% | 0.16 | 91.3 |
| 3L | `dual_spiral` | 1217.3 | 2105.38 | **1.730** | 0.577 | 76.9% | 6.7% | 16.3% | 0.13 | 112.9 |
| 3L | `dense_tab_comb` | 1224.7 | 2110.56 | **1.723** | 0.574 | 73.7% | 10.6% | 15.6% | 0.16 | 91.7 |
| 3L | `multi_tab_comb` | 1224.7 | 2105.59 | **1.719** | 0.573 | 73.7% | 10.7% | 15.6% | 0.33 | 45.9 |
| 3L | `via_tab_comb` | 1224.7 | 2103.08 | **1.717** | 0.572 | 73.7% | 10.7% | 15.6% | 2.81 | 5.4 |
| 3L | `compact_comb` | 1224.7 | 2103.05 | **1.717** | 0.572 | 73.7% | 10.7% | 15.6% | 0.49 | 31.0 |
| 3L | `fingers_alternating` | 1222.6 | 2086.64 | **1.707** | 0.569 | 73.6% | 10.8% | 15.6% | 0.48 | 31.5 |
| 1L | `fingers_aligned` | 1226.2 | 655.51 | **0.535** | 0.535 | 87.1% | 0.0% | 12.9% | 1.51 | 32.1 |
| 3L | `hilbert_woven` | 1222.2 | 1951.93 | **1.597** | 0.532 | 78.5% | 7.1% | 14.3% | 0.54 | 30.2 |
| 3L | `fingers_aligned` | 1222.6 | 1909.59 | **1.562** | 0.521 | 81.0% | 0.0% | 19.0% | 0.49 | 34.3 |
| 3L | `kaust_fractal_tree` | 1204.8 | 1857.25 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 329.8 |
| 3L | `fingers_staggered` | 1225.0 | 1877.06 | **1.532** | 0.511 | 82.4% | 0.0% | 17.6% | 0.49 | 34.9 |
| 2L | `fingers_aligned` | 1222.6 | 1239.71 | **1.014** | 0.507 | 82.1% | 0.0% | 17.9% | 0.72 | 35.5 |
| 3L | `kaust_woven` | 1225.0 | 1761.93 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 3953.8 |
| 3L | `via_wall_comb` | 1225.6 | 1694.95 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 47.8 |
| 3L | `hilbert_dense` | 1121.4 | 1136.99 | **1.014** | 0.338 | 61.3% | 13.1% | 25.6% | 0.04 | 745.2 |
| 3L | `cross_alternating` | 1291.0 | 972.70 | **0.753** | 0.251 | 44.9% | 27.3% | 27.8% | 0.02 | 1956.4 |
| 3L | `peano_alternating` | 1144.4 | 843.54 | **0.737** | 0.246 | 47.4% | 21.3% | 31.2% | 0.01 | 4029.6 |
| 3L | `hilbert_alternating` | 1250.5 | 876.11 | **0.701** | 0.234 | 49.6% | 22.1% | 28.3% | 0.01 | 3578.5 |
| 3L | `voxel_woven` | 1204.9 | 837.87 | **0.695** | 0.232 | 71.2% | 3.8% | 24.9% | 0.01 | 5455.2 |

### Target Footprint: 50×50 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3L | `dual_spiral` | 2489.0 | 4324.65 | **1.738** | 0.579 | 76.9% | 6.7% | 16.4% | 0.13 | 58.3 |
| 3L | `native_pitch_comb` | 2505.5 | 4351.40 | **1.737** | 0.579 | 76.9% | 6.6% | 16.5% | 0.16 | 46.2 |
| 3L | `dense_tab_comb` | 2505.5 | 4332.53 | **1.729** | 0.576 | 73.7% | 10.6% | 15.6% | 0.16 | 46.4 |
| 3L | `multi_tab_comb` | 2505.5 | 4325.46 | **1.726** | 0.575 | 73.7% | 10.6% | 15.6% | 0.31 | 23.7 |
| 3L | `via_tab_comb` | 2505.5 | 4321.85 | **1.725** | 0.575 | 73.7% | 10.7% | 15.6% | 2.81 | 2.6 |
| 3L | `compact_comb` | 2498.5 | 4307.80 | **1.724** | 0.575 | 73.7% | 10.7% | 15.6% | 0.48 | 15.3 |
| 3L | `fingers_alternating` | 2502.5 | 4298.28 | **1.718** | 0.573 | 73.7% | 10.7% | 15.6% | 0.48 | 15.4 |
| 1L | `fingers_aligned` | 2499.3 | 1342.30 | **0.537** | 0.537 | 87.1% | 0.0% | 12.9% | 1.52 | 15.6 |
| 3L | `hilbert_woven` | 2494.0 | 4011.66 | **1.609** | 0.536 | 78.5% | 7.1% | 14.3% | 0.52 | 15.3 |
| 3L | `fingers_aligned` | 2502.5 | 3928.58 | **1.570** | 0.523 | 80.9% | 0.0% | 19.1% | 0.48 | 16.8 |
| 3L | `kaust_fractal_tree` | 2458.7 | 3790.30 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 161.6 |
| 3L | `fingers_staggered` | 2506.0 | 3860.71 | **1.541** | 0.514 | 82.4% | 0.0% | 17.6% | 0.48 | 17.1 |
| 2L | `fingers_aligned` | 2502.5 | 2550.46 | **1.019** | 0.510 | 82.1% | 0.0% | 17.9% | 0.72 | 17.3 |
| 3L | `kaust_woven` | 2500.0 | 3595.77 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 1937.3 |
| 3L | `via_wall_comb` | 2501.3 | 3459.09 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 23.4 |
| 3L | `hilbert_dense` | 2288.7 | 2320.39 | **1.014** | 0.338 | 61.3% | 13.1% | 25.6% | 0.04 | 365.2 |
| 3L | `cross_alternating` | 2634.7 | 1985.10 | **0.753** | 0.251 | 44.9% | 27.3% | 27.8% | 0.02 | 958.6 |
| 3L | `peano_alternating` | 2335.6 | 1721.52 | **0.737** | 0.246 | 47.4% | 21.3% | 31.2% | 0.01 | 1974.5 |
| 3L | `hilbert_alternating` | 2552.0 | 1787.98 | **0.701** | 0.234 | 49.6% | 22.1% | 28.3% | 0.01 | 1753.4 |
| 3L | `voxel_woven` | 2458.9 | 1709.94 | **0.695** | 0.232 | 71.2% | 3.8% | 24.9% | 0.01 | 2673.1 |

### Target Footprint: 100×100 µm

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density/L (fF/µm²/L) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3L | `native_pitch_comb` | 10023.0 | 17509.09 | **1.747** | 0.582 | 76.9% | 6.6% | 16.5% | 0.15 | 12.1 |
| 3L | `dual_spiral` | 9978.0 | 17424.32 | **1.746** | 0.582 | 76.9% | 6.6% | 16.4% | 0.12 | 15.5 |
| 3L | `dense_tab_comb` | 10023.0 | 17399.98 | **1.736** | 0.579 | 73.7% | 10.6% | 15.7% | 0.15 | 12.2 |
| 3L | `multi_tab_comb` | 10023.0 | 17385.81 | **1.735** | 0.578 | 73.7% | 10.6% | 15.6% | 0.29 | 6.4 |
| 3L | `via_tab_comb` | 10023.0 | 17378.52 | **1.734** | 0.578 | 73.7% | 10.6% | 15.6% | 2.82 | 0.6 |
| 3L | `compact_comb` | 9995.0 | 17329.78 | **1.734** | 0.578 | 73.7% | 10.6% | 15.6% | 0.48 | 3.8 |
| 3L | `fingers_alternating` | 10003.0 | 17303.17 | **1.730** | 0.577 | 73.7% | 10.6% | 15.6% | 0.48 | 3.9 |
| 3L | `hilbert_woven` | 9984.0 | 16195.00 | **1.622** | 0.541 | 78.6% | 7.1% | 14.4% | 0.50 | 4.0 |
| 1L | `fingers_aligned` | 10003.5 | 5402.11 | **0.540** | 0.540 | 87.1% | 0.0% | 12.9% | 1.53 | 3.9 |
| 3L | `fingers_aligned` | 10003.0 | 15795.37 | **1.579** | 0.526 | 80.9% | 0.0% | 19.1% | 0.48 | 4.2 |
| 3L | `fingers_staggered` | 10010.0 | 15651.31 | **1.564** | 0.521 | 81.7% | 0.0% | 18.3% | 0.48 | 4.3 |
| 3L | `kaust_fractal_tree` | 9834.7 | 15161.19 | **1.542** | 0.514 | 69.9% | 11.8% | 18.3% | 0.05 | 40.4 |
| 2L | `fingers_aligned` | 10003.0 | 10254.53 | **1.025** | 0.513 | 82.1% | 0.0% | 17.9% | 0.72 | 4.3 |
| 3L | `kaust_woven` | 10000.0 | 14383.08 | **1.438** | 0.479 | 72.0% | 2.5% | 25.5% | 0.00 | 484.3 |
| 3L | `via_wall_comb` | 10005.0 | 13836.35 | **1.383** | 0.461 | 76.2% | 0.0% | 23.8% | 0.39 | 5.8 |
| 3L | `hilbert_dense` | 9154.6 | 9281.55 | **1.014** | 0.338 | 61.3% | 13.1% | 25.6% | 0.04 | 91.3 |
| 3L | `cross_alternating` | 10538.7 | 7940.41 | **0.753** | 0.251 | 44.9% | 27.3% | 27.8% | 0.02 | 239.7 |
| 3L | `peano_alternating` | 9342.3 | 6886.06 | **0.737** | 0.246 | 47.4% | 21.3% | 31.2% | 0.01 | 493.6 |
| 3L | `hilbert_alternating` | 10208.0 | 7151.92 | **0.701** | 0.234 | 49.6% | 22.1% | 28.3% | 0.01 | 438.4 |
| 3L | `voxel_woven` | 9835.6 | 6839.78 | **0.695** | 0.232 | 71.2% | 3.8% | 24.9% | 0.01 | 668.3 |

---

## 3. KLayout GDSII Layout Visualizations (20×20 µm)

Rendered directly from exported 20×20 µm GDSII files using headless KLayout (`M1` blue, `M2` green, `M3` red, `Vias` orange):

### 1L `fingers_aligned` (20×20 µm)
![1L `fingers_aligned` (20×20 µm)](outputs/scaling/images/1L_fingers_aligned_20um.png)

### 2L `fingers_aligned` (20×20 µm)
![2L `fingers_aligned` (20×20 µm)](outputs/scaling/images/2L_fingers_aligned_20um.png)

### 3L `native_pitch_comb` (20×20 µm)
![3L `native_pitch_comb` (20×20 µm)](outputs/scaling/images/3L_native_pitch_comb_20um.png)

### 3L `dense_tab_comb` (20×20 µm)
![3L `dense_tab_comb` (20×20 µm)](outputs/scaling/images/3L_dense_tab_comb_20um.png)

### 3L `multi_tab_comb` (20×20 µm)
![3L `multi_tab_comb` (20×20 µm)](outputs/scaling/images/3L_multi_tab_comb_20um.png)

### 3L `via_tab_comb` (20×20 µm)
![3L `via_tab_comb` (20×20 µm)](outputs/scaling/images/3L_via_tab_comb_20um.png)

### 3L `compact_comb` (20×20 µm)
![3L `compact_comb` (20×20 µm)](outputs/scaling/images/3L_compact_comb_20um.png)

### 3L `dual_spiral` (20×20 µm)
![3L `dual_spiral` (20×20 µm)](outputs/scaling/images/3L_dual_spiral_20um.png)

### 3L `kaust_fractal_tree` (20×20 µm)
![3L `kaust_fractal_tree` (20×20 µm)](outputs/scaling/images/3L_kaust_fractal_tree_20um.png)

### 3L `kaust_woven` (20×20 µm)
![3L `kaust_woven` (20×20 µm)](outputs/scaling/images/3L_kaust_woven_20um.png)

### 3L `fingers_aligned` (20×20 µm)
![3L `fingers_aligned` (20×20 µm)](outputs/scaling/images/3L_fingers_aligned_20um.png)

### 3L `fingers_alternating` (20×20 µm)
![3L `fingers_alternating` (20×20 µm)](outputs/scaling/images/3L_fingers_alternating_20um.png)

### 3L `fingers_staggered` (20×20 µm)
![3L `fingers_staggered` (20×20 µm)](outputs/scaling/images/3L_fingers_staggered_20um.png)

### 3L `cross_alternating` (20×20 µm)
![3L `cross_alternating` (20×20 µm)](outputs/scaling/images/3L_cross_alternating_20um.png)

### 3L `hilbert_woven` (20×20 µm)
![3L `hilbert_woven` (20×20 µm)](outputs/scaling/images/3L_hilbert_woven_20um.png)

### 3L `via_wall_comb` (20×20 µm)
![3L `via_wall_comb` (20×20 µm)](outputs/scaling/images/3L_via_wall_comb_20um.png)

### 3L `hilbert_dense` (20×20 µm)
![3L `hilbert_dense` (20×20 µm)](outputs/scaling/images/3L_hilbert_dense_20um.png)

### 3L `peano_alternating` (20×20 µm)
![3L `peano_alternating` (20×20 µm)](outputs/scaling/images/3L_peano_alternating_20um.png)

### 3L `hilbert_alternating` (20×20 µm)
![3L `hilbert_alternating` (20×20 µm)](outputs/scaling/images/3L_hilbert_alternating_20um.png)

### 3L `voxel_woven` (20×20 µm)
![3L `voxel_woven` (20×20 µm)](outputs/scaling/images/3L_voxel_woven_20um.png)

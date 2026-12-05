# fractal-capacitor (MOMCAP)

[![GitHub](https://img.shields.io/badge/GitHub-fractal--capacitor-181717?logo=github)](https://github.com/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor)
[![Website](https://img.shields.io/badge/Website-MOMCAP%20Benchmark-22bfd7?logo=googlechrome&logoColor=white)](https://sjtu-yongfu-research-grp.github.io/fractal-capacitor/)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-green?logo=creativecommons&logoColor=white)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-3776ab.svg)](https://www.python.org/downloads/)

**MOMCAP** is an open-source Python toolkit, declarative geometry IR, and agentic Pareto exploration benchmark for designing, verifying, and benchmarking 1-to-3-layer Metal-Oxide-Metal (MOM) capacitors across **Mixed-Signal** (capacitance density, substrate isolation) and **RF** ($Q$ @ 5 GHz, series resistance $R_s$) objectives.

- **Interactive Benchmark**: https://sjtu-yongfu-research-grp.github.io/fractal-capacitor/
- **Repository**: https://github.com/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor
- **License**: CC BY 4.0 (see [LICENSE](LICENSE))

## TL;DR

- **Technology & Stackup**: 45 nm FreePDK45 BEOL (`M1–M3`, $\varepsilon_r = 2.5$), with presets `freepdk45_m1_m3`, `freepdk45_m2_m4`, and `generic_3layer`
- **Benchmark Scope**: 135 topologies in the 3D Pareto & literature benchmark, 94 DRC-clean layouts in the Capacitor Gallery, 230 multi-footprint scaling runs (`10×10 µm` to `100×100 µm`), and 13 literature baselines (1998–2026)
- **Topology Families**: AI Declarative IR (`declarative.py`), Parallel & Vernier Combs, Woven & 3D Lattices, Space-Filling Curves & Trees, and Symmetric Spirals
- **Multi-Objective Trade-offs**: Density per layer ($\text{fF}/\mu\text{m}^2/\text{L}$), RF quality factor ($Q$ @ 5 GHz), substrate isolation ($C_{\text{total}} / C_{\text{sub}}$), and **iso-Pareto geometric diversity** for IP protection and layout watermarking
- **Verification & Backends**: Built-in DRC & 3D net connectivity (`check_drc`), analytical/semi-empirical surrogate (`evaluate_surrogate`), GDSII export (`gdstk`), headless KLayout rendering, and `openEMS` / `DeviceCAD` EM solver backends

## Table of contents

- [Website & Benchmark Overview](#website--benchmark-overview)
- [Sample Layouts](#sample-layouts)
- [Evaluation and Baselines](#evaluation-and-baselines)
  - [3-Layer 20×20 µm Benchmark Highlights](#3-layer-2020-m-benchmark-highlights)
  - [Asymptotic Footprint Scaling (10×10 → 100×100 µm)](#asymptotic-footprint-scaling-1010--100100-m)
  - [Literature Context (1998–2026)](#literature-context-19982026)
- [Requirements](#requirements)
- [Quick start](#quick-start)
  - [1. Clone and install](#1-clone-and-install)
  - [2. Run the 1–3 layer exploration](#2-run-the-13-layer-exploration)
  - [3. Run the size-scaling study](#3-run-the-size-scaling-study)
  - [4. Python API](#4-python-api)
- [Agent skill (`capacitor`)](#agent-skill-capacitor)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Website & Benchmark Overview

The [MOMCAP interactive benchmark](https://sjtu-yongfu-research-grp.github.io/fractal-capacitor/) (`websites/`) organizes all DRC-verified topologies into three interactive views:

1. **Benchmark Table**: Sortable, searchable comparison across `10 µm`, `20 µm`, `50 µm`, and `100 µm` footprints covering $C_{\text{total}}$ (fF), Density ($\text{fF}/\mu\text{m}^2$), Density / Layer ($\text{fF}/\mu\text{m}^2/\text{L}$), $R_s$ ($\Omega$), $Q$ @ 5 GHz, and $C_{\text{total}} / C_{\text{sub}}$, with side-by-side comparison of up to 3 topologies and 4-panel layout previews.
2. **Capacitor Gallery**: 94 unique DRC-clean topologies discovered through agentic exploration and declarative IR synthesis. Interactive preference sliders (Density / Layer, RF $Q$, Substrate Isolation, IP Novelty Score) highlight **iso-Pareto geometric diversity**—achieving near-identical SOTA density or $Q$ through distinct geometric motifs for IP protection, PDK differentiation, and layout watermarking.
3. **Pareto & Scaling**:
   - **3D Pareto Frontier**: Interactive 2D/3D Pareto envelope across Density / Layer, $Q$ @ 5 GHz, and $C_{\text{total}} / C_{\text{sub}}$ with linear/log axes and dataset filters (`Baseline / Literature` vs. `Agentic Design`).
   - **Footprint Scaling (`10×10 → 100×100 µm`)**: Tracks asymptotic density convergence as busbar overhead decays across footprint sizes.
   - **Coupling Component Breakdown ($C_{\text{lat}}$ / $C_{\text{area}}$ / $C_{\text{fringe}}$)**: Shows how aligned combs derive 80.9–81.0% of capacitance from lateral flux ($C_{\text{lat}}$), whereas alternating fractals shift 21–28% into vertical $C_{\text{area}}$ and 28–31% into $C_{\text{fringe}}$.

## Sample Layouts

Representative 3-layer (`20×20 µm`, `freepdk45_m1_m3`) 4-panel KLayout renders from the website gallery (`websites/assets/images/`):

<table>
  <tr>
    <th>Chebyshev Zero-Jitter<br>(Peak Density / Layer)</th>
    <th>Dual Hilbert L-System<br>(Fractal Agentic IR)</th>
    <th>Lateral-Flux Comb<br>(Vernier Baseline)</th>
  </tr>
  <tr>
    <td align="center">
      <img src="websites/assets/images/3L_decl_chebyshev_zero_jitter_3L_20um.png" alt="Chebyshev Zero-Jitter" width="260"/>
      <div align="center"><code>decl_chebyshev_zero_jitter_3L</code></div>
    </td>
    <td align="center">
      <img src="websites/assets/images/3L_decl_hilbert_dual_3L_20um.png" alt="Dual Hilbert L-System" width="260"/>
      <div align="center"><code>decl_hilbert_dual_3L</code></div>
    </td>
    <td align="center">
      <img src="websites/assets/images/3L_native_pitch_comb_20um.png" alt="Lateral-Flux Comb" width="260"/>
      <div align="center"><code>native_pitch_comb</code></div>
    </td>
  </tr>
  <tr>
    <th>Dual Spiral<br>(Symmetric Spiral)</th>
    <th>Woven Mesh<br>(Low-Rs 3D Lattice)</th>
    <th>Hilbert Fractal (Aligned-Z)<br>(Ultra-High-Q Fractal)</th>
  </tr>
  <tr>
    <td align="center">
      <img src="websites/assets/images/3L_dual_spiral_20um.png" alt="Dual Spiral" width="260"/>
      <div align="center"><code>dual_spiral</code></div>
    </td>
    <td align="center">
      <img src="websites/assets/images/3L_kaust_woven_20um.png" alt="Woven Mesh" width="260"/>
      <div align="center"><code>kaust_woven</code></div>
    </td>
    <td align="center">
      <img src="websites/assets/images/3L_hilbert_aligned_20um.png" alt="Hilbert Fractal (Aligned-Z)" width="260"/>
      <div align="center"><code>hilbert_aligned</code></div>
    </td>
  </tr>
</table>

## Evaluation and Baselines

All metrics below are from the unified 45 nm FreePDK45 (`freepdk45_m1_m3`, $\varepsilon_r = 2.5$) benchmark in [websites/data/momcap_data.json](websites/data/momcap_data.json). Full size-scaling tables and additional plots are available in [REPORT.md](REPORT.md).

### 3-Layer 20×20 µm Benchmark Highlights

| Topology | Display Name | Family | $C_{\text{total}}$ (fF) | Density (fF/µm²) | Density / Layer | $R_s$ (Ω) | $Q$ @ 5 GHz | $C_{\text{total}} / C_{\text{sub}}$ |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `decl_chebyshev_zero_jitter_3L` | Chebyshev Zero-Jitter | AI Declarative IR | 963.92 | 2.410 | **0.803** | 0.048 | 692.1 | 48.4 |
| `decl_chebyshev_tight_3L` | Chebyshev Tight-Rail | AI Declarative IR | 962.84 | 2.407 | **0.802** | 0.047 | 698.0 | **49.2** |
| `decl_archimedean_spiral_mst_3L` | Archimedean Spiral MST | AI Declarative IR | 929.24 | 2.323 | **0.774** | 0.048 | 718.0 | 46.6 |
| `decl_chebyshev_3col_tight_3L` | Chebyshev 3-Col. Tight-Rail | AI Declarative IR | 870.76 | 2.177 | **0.726** | 0.021 | 1,735.2 | 45.9 |
| `dual_spiral` | Dual Spiral | Symmetric Spirals | — | — | **0.516** | — | 4,096.5 | 35.0 |
| `native_pitch_comb` | Lateral-Flux Comb | Parallel & Vernier Combs | — | — | **0.504** | 0.345 | 5,773.1 | 35.2 |
| `decl_uct_comb_44x44_zalign_3L` | Aligned-Z 44×44 Comb Cell | AI Declarative IR | — | — | **0.530** | — | 34,073.4 | 32.4 |
| `kaust_woven` | Woven Mesh | Woven & 3D Lattices | — | — | **0.453** | 0.051 | 33,957.7 | 33.5 |
| `hilbert_aligned` | Hilbert Fractal (Aligned-Z) | Space-Filling Curves & Trees | — | — | **0.156** | — | **168,609.4** | 10.1 |
| `sa_voxel_q_factor` | SA Voxel (Q-Opt.) | Parallel & Vernier Combs | — | — | **0.045** | — | **423,811.7** | 3.8 |

### Asymptotic Footprint Scaling (10×10 → 100×100 µm)

| Topology | Display Name | 10×10 µm Density / L | 20×20 µm Density / L | 50×50 µm Density / L | 100×100 µm Density / L | 100×100 µm $C_{\text{total}}$ (fF) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `decl_chebyshev_zero_jitter_3L` | Chebyshev Zero-Jitter | 0.701 | 0.803 | 0.803 | **0.803** | 24,098.00 |
| `decl_chebyshev_4col_tight_3L` | Chebyshev 4-Col. Tight-Rail | — | 0.696 | 0.696 | **0.696** | 20,888.00 |
| `decl_moire_6col_tight_3L` | Moiré 6-Col. Tight-Rail | — | 0.636 | 0.636 | **0.636** | 19,078.00 |
| `decl_hilbert_dual_3L` | Dual Hilbert L-System | 0.622 | — | 0.633 | **0.633** | 18,652.31 |
| `native_pitch_comb` | Lateral-Flux Comb | 0.554 | — | 0.579 | **0.582** | 17,509.09 |
| `dual_spiral` | Dual Spiral | 0.556 | — | 0.579 | **0.582** | 17,424.32 |
| `dense_tab_comb` | Dense-Tab Comb | 0.559 | — | 0.576 | **0.579** | 17,399.98 |

![Capacitance Density vs Size](outputs/scaling/scaling_density_vs_size.svg)

### Literature Context (1998–2026)

| Authors | Year | Venue | Focus |
| :--- | :---: | :--- | :--- |
| Samavati et al. | 1998 | IEEE JSSC | Foundational lateral-flux & fractal perimeter scaling |
| Aparicio & Hajimiri | 2002 | IEEE JSSC | Theoretical density/matching bounds for BEOL MOM |
| Gimeno et al. | 2009 | Spanish Conf. Electron Devices | Hilbert curve lateral flux density & parasitics |
| Charania et al. | 2013 | IEEE TVLSI | $R_s$, $Q$, and decoupling impedance trade-offs |
| Chien & Hsu | 2016 | IEEE TED | Chord-fractal perimeter enhancement |
| Akhendra Kumar & Bheema Rao | 2016 | Electronics Letters | RF $Q$ and SRF optimization with fractal spirals |
| Omran et al. | 2016 | IEEE TCAS-I | Sub-fF matching for mixed-signal SAR ADCs |
| Chen et al. | 2017 | DATE | Mortise-tenon unit cell for SAR-ADC arrays |
| Chou et al. | 2017 | IEEE TVLSI | Common-centroid 3D routing for data converters |
| Wang et al. | 2020 | ACM/IEEE DAC | Automated adaptive MOM layout generation |
| Huang, Li et al. | 2021 | IEEE ISCAS | Parameterized spiral MOM for density vs. precision |
| Ray et al. | 2022 | IEEE TED | Moore fractal MOM in RF active filter |
| **This Work** | **2026** | **ICAS Journal (Target)** | Unified 1–3L 45 nm benchmark, 3D Pareto (density/L, $Q$, $C/C_{\text{sub}}$), iso-Pareto IP diversity |

## Requirements

- Python 3.9+
- Core dependencies (see [pyproject.toml](pyproject.toml)): `numpy>=1.24`, `scipy>=1.10`, `pyyaml>=6.0`, `matplotlib>=3.7`
- Optional extras:
  - `gdstk>=0.9` (`[gds]` extra) for GDSII export
  - `pytest>=7.0` (`[dev]` extra) for running the test suite
  - External tools (optional): `klayout` CLI for headless GDSII-to-PNG rendering, `openEMS`, or `DeviceCAD`

## Quick start

### 1. Clone and install

```bash
git clone https://github.com/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor.git
cd fractal-capacitor

python3 -m venv venv
source venv/bin/activate
pip install -e ".[gds,dev]"

# Reconstruct large (>= 25 MB) GDSII files from checked-in chunks
python3 .agents/skills/capacitor/scripts/gds_chunks.py restore outputs
```

### 2. Run the 1–3 layer exploration

Sweep 1L–3L topologies, run 3L simulated annealing voxel search, and generate GDSII files, Pareto plots, and solver jobs in dry-run mode (without invoking external EM binaries):

```bash
python examples/explore_1_to_3_layers.py --stackup freepdk45_m1_m3 --out-dir outputs --dry-run
```

### 3. Run the size-scaling study

Run the `10×10 µm` to `100×100 µm` size-scaling benchmark and regenerate [REPORT.md](REPORT.md) and plots under `outputs/scaling/`:

```bash
python examples/study_size_scaling.py
```

### 4. Python API

```python
from momcap.stackup import get_stackup_preset
from momcap.geometry import generate_hilbert_mom
from momcap.drc import check_drc
from momcap.surrogate import evaluate_surrogate

stackup = get_stackup_preset("freepdk45_m1_m3", num_layers=3)
layout = generate_hilbert_mom(stackup, order=3, z_mode="alternating")
drc_result = check_drc(layout, stackup)
surr = evaluate_surrogate(layout, stackup)

print(f"DRC passed: {drc_result.passed}, C_total: {surr.c_total_ff:.2f} fF, Density: {surr.density_ff_per_um2:.3f} fF/um^2")
```

## Agent skill (`capacitor`)

This repository includes an agent skill at [.agents/skills/capacitor/SKILL.md](.agents/skills/capacitor/SKILL.md) for developing new 1-to-3-layer fractal or algorithmic MOM capacitor designs targeting higher capacitance density per layer ($\text{density}/L$), verifying DRC and 3D connectivity, evaluating analytical surrogate and EM solver backends (`openEMS`, `DeviceCAD`), rendering KLayout GDS-to-PNG images, and running the regression suite.

Run the bundled pipeline script for a single topology:

```bash
PYTHONPATH=src python3 .agents/skills/capacitor/scripts/run_capacitor_pipeline.py \
  --topology hilbert_alternating --layers 3 --stackup freepdk45_m1_m3 --dry-run
```

Large GDSII files ($\ge 25\ \text{MB}$) are kept intact locally and listed in [.gitignore](.gitignore), while compressed $\le 10\ \text{MB}$ chunks (`*.gds.gz.partNNN` + `*.gds.chunks.json`) are checked into git. Use [gds_chunks.py](.agents/skills/capacitor/scripts/gds_chunks.py) to split or restore them:

```bash
# Split large .gds files into git-friendly chunks and add originals to .gitignore
python3 .agents/skills/capacitor/scripts/gds_chunks.py split outputs --untrack

# Restore original .gds files with SHA-256 verification in a new workspace
python3 .agents/skills/capacitor/scripts/gds_chunks.py restore outputs
```

## Project layout

```text
fractal-capacitor/
├── .agents/skills/capacitor/
│   ├── SKILL.md
│   └── scripts/
│       ├── gds_chunks.py
│       └── run_capacitor_pipeline.py
├── examples/
│   ├── explore_1_to_3_layers.py
│   └── study_size_scaling.py
├── publications/
├── src/momcap/
│   ├── __init__.py
│   ├── ablation.py
│   ├── database.py
│   ├── drc.py
│   ├── export_gds.py
│   ├── optimize.py
│   ├── plot_style.py
│   ├── render_gds.py
│   ├── stackup.py
│   ├── surrogate.py
│   ├── geometry/
│   │   ├── base.py
│   │   ├── compact_comb.py
│   │   ├── declarative.py
│   │   ├── dense_tab_comb.py
│   │   ├── dual_spiral.py
│   │   ├── fingers.py
│   │   ├── fractals.py
│   │   ├── kaust_fractal_tree.py
│   │   ├── kaust_woven.py
│   │   ├── multi_tab_comb.py
│   │   ├── native_pitch_comb.py
│   │   ├── via_tab_comb.py
│   │   ├── via_wall_comb.py
│   │   └── voxel_search.py
│   └── solvers/
│       ├── devicecad_backend.py
│       └── openems_backend.py
├── tests/
│   ├── test_declarative_and_db.py
│   ├── test_geometry_drc.py
│   └── test_surrogate_and_solvers.py
├── websites/
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── data/momcap_data.json
│   └── assets/images/
├── LICENSE
├── pyproject.toml
├── README.md
└── REPORT.md
```

## Development

Run the test suite with:

```bash
pytest -q
```

## License

This project is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).

# fractal-capacitor

[![GitHub](https://img.shields.io/badge/GitHub-fractal--capacitor-181717?logo=github)](https://github.com/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-green?logo=creativecommons&logoColor=white)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-3776ab.svg)](https://www.python.org/downloads/)

**Repository:** [SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor](https://github.com/SJTU-YONGFU-RESEARCH-GRP/fractal-capacitor)

`momcap` is a Python library and exploration toolkit for designing, verifying, and benchmarking 1-to-3-layer fractal, interdigitated finger, and 3D-voxel Metal-Oxide-Metal (MOM) capacitors with DRC/connectivity checks, analytical/semi-empirical capacitance surrogate modeling, GDSII export, KLayout rendering, and EM solver backends (`openEMS`, `DeviceCAD`).

## Table of contents

- [Features](#features)
- [Requirements](#requirements)
- [Quick start](#quick-start)
  - [1. Clone and install](#1-clone-and-install)
  - [2. Run the 1–3 layer exploration](#2-run-the-13-layer-exploration)
  - [3. Run the size-scaling study](#3-run-the-size-scaling-study)
  - [4. Python API](#4-python-api)
- [Agent skill (`capacitor`)](#agent-skill-capacitor)
- [Evaluation and baselines](#evaluation-and-baselines)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Features

- **1–3 layer MOM topologies**:
  - **Interdigitated fingers** (`generate_finger_mom`): `aligned`, `alternating`, and `staggered` multi-layer stacking modes.
  - **Compact alternating comb** (`generate_compact_comb_mom`): `min_width` horizontal busbars + opposite-polarity outer fingers next to vertical via rails (beats `fingers_alternating` on $\text{density}/L$).
  - **Via-tab alternating comb** (`generate_via_tab_comb_mom`): `min_width` vertical rails with corner via-landing tabs and guaranteed even finger count.
  - **Multi-tab alternating comb** (`generate_multi_tab_comb_mom`): `min_width` vertical rails with distributed periodic via-landing tabs.
  - **Dense-tab alternating comb** (`generate_dense_tab_comb_mom`): `min_width` vertical rails with tightest DRC-legal via-tab pitch (`pad_w + s_min`).
  - **Native-pitch Vernier comb** (`generate_native_pitch_comb_mom`): packs each layer at its own native BEOL pitch (`M1` at `0.065/0.065 µm`, `M2–M3` at `0.070/0.070 µm`) for a 3D Vernier interweave, achieving #1 $\text{density}/L$ (`0.581 fF/µm²/L` at `100×100 µm`).
  - **3D cross-layer via-wall comb** (`generate_via_wall_comb_mom`): `M1–VIA1–M2–VIA2–M3` vertical electrode walls throughout the active core harvesting via-to-via lateral capacitance through the ILD.
  - **Dual interleaved spiral** (`generate_dual_spiral_mom`): 180°-symmetric non-comb dual rectangular spiral using each layer's native minimum pitch (`M1` at `0.065/0.065 µm`, `M2–M3` at `0.070/0.070 µm`) with alternating cross-layer polarity and dense-tab vertical rail strapping.
  - **KAUST 3D over-under woven lattice** (`generate_kaust_woven_mom`): differential 3D interwoven weft/warp mesh (`M1`/`M3` horizontal, `M2` vertical) tied at staggered same-polarity checkerboard via nodes for ultra-low $R_s$ (`0.01 Ω`) and high $Q$.
  - **KAUST complementary Hilbert-tree** (`generate_kaust_fractal_tree_mom`): central Signal spine interlocking with an outer Ground frame via `w_min`/`s_min` tree branches (`0` core vias) and alternating `M1–M3` polarity via `dense_tab` side rails.
  - **Space-filling & interwoven fractals**: Hilbert (`generate_hilbert_mom`, `generate_hilbert_dense_mom` with `w_min`/`s_min` stride-4 interleaving, and 3-layer orthogonal `generate_hilbert_woven_mom`), Peano (`generate_peano_mom`), and Cross (`generate_cross_fractal_mom`).
  - **3D voxel search**: Woven/checkerboard 3D voxel grids (`generate_voxel_mom`, `generate_3d_woven_grid`, `generate_3d_checkerboard_grid`) with simulated annealing optimization (`optimize_voxel_sa`).
- **BEOL stackup presets**: `freepdk45_m1_m3`, `freepdk45_m2_m4`, and `generic_3layer` via `get_stackup_preset`.
- **Verification & modeling**: Built-in DRC and net connectivity checks (`check_drc`) plus an analytical/semi-empirical surrogate (`evaluate_surrogate`) breaking down $C_{\text{lat}}$, $C_{\text{area}}$, $C_{\text{fringe}}$, $C_{\text{sub}}$, $R_s$, and $Q(f)$.
- **GDSII & EM backends**: GDSII export (`export_gds` via `gdstk`), headless KLayout PNG rendering (`render_gds_to_image`), and job/script generation for `openEMS` and `DeviceCAD`.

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

Run the 10×10 µm to 100×100 µm size-scaling benchmark and regenerate [REPORT.md](REPORT.md) and plots under `outputs/scaling/`:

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

## Evaluation and baselines

Full size-scaling tables (10×10 µm through 100×100 µm on `freepdk45_m1_m3`) and KLayout layout renders are documented in [REPORT.md](REPORT.md). Key 50×50 µm 3L surrogate baselines:

| Layers | Topology | Actual Area (µm²) | $C_{\text{total}}$ (fF) | Density (fF/µm²) | $C_{\text{lat}}$ (%) | $C_{\text{area}}$ (%) | $C_{\text{fringe}}$ (%) | $R_s$ (Ω) | $Q$ @ 5 GHz |
| :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1L | `fingers_aligned` | 2499.3 | 1342.30 | **0.537** | 87.1% | 0.0% | 12.9% | 1.52 | 15.6 |
| 2L | `fingers_aligned` | 2502.5 | 2550.46 | **1.019** | 82.1% | 0.0% | 17.9% | 0.72 | 17.3 |
| 3L | `fingers_alternating` | 2502.5 | 4298.28 | **1.718** | 73.7% | 10.7% | 15.6% | 0.48 | 15.4 |
| 3L | `fingers_aligned` | 2502.5 | 3928.58 | **1.570** | 80.9% | 0.0% | 19.1% | 0.48 | 16.8 |
| 3L | `cross_alternating` | 2634.7 | 1985.10 | **0.753** | 44.9% | 27.3% | 27.8% | 0.02 | 958.6 |
| 3L | `peano_alternating` | 2335.6 | 1721.52 | **0.737** | 47.4% | 21.3% | 31.2% | 0.01 | 1974.5 |
| 3L | `hilbert_alternating` | 2552.0 | 1787.98 | **0.701** | 49.6% | 22.1% | 28.3% | 0.01 | 1753.4 |
| 3L | `voxel_woven` | 2458.9 | 1709.94 | **0.695** | 71.2% | 3.8% | 24.9% | 0.01 | 2673.1 |

![Capacitance Density vs Size](outputs/scaling/scaling_density_vs_size.svg)

## Project layout

```text
fractal-capacitor/
├── .agents/skills/capacitor/
│   ├── SKILL.md
│   └── scripts/
│       ├── gds_chunks.py
│       └── run_capacitor_pipeline.py
├── .gitignore
├── pyproject.toml
├── LICENSE
├── README.md
├── REPORT.md
├── examples/
│   ├── explore_1_to_3_layers.py
│   └── study_size_scaling.py
├── src/momcap/
│   ├── __init__.py
│   ├── stackup.py
│   ├── drc.py
│   ├── surrogate.py
│   ├── optimize.py
│   ├── export_gds.py
│   ├── render_gds.py
│   ├── geometry/
│   │   ├── base.py
│   │   ├── compact_comb.py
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
│   ├── test_geometry_drc.py
│   └── test_surrogate_and_solvers.py
└── outputs/
```

## Development

Run the test suite with:

```bash
pytest -q
```

## License

This project is licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).

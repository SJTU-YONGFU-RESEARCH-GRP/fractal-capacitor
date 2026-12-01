# Implementation Plan: 1–3 Layer Fractal & Algorithmic MOM Capacitor Explorer

## Goal Description
Build a parameterized Python framework to generate, DRC-check, optimize, and extract parasitics for **1-to-3-layer Metal-Oxide-Metal (MOM) capacitors**. The framework will support classical space-filling fractals, interdigitated/staggered fingers, and algorithmic 3D voxel/checkerboard topologies, enabling systematic exploration of the **lateral ($C_{\text{lat}}$)**, **area/vertical ($C_{\text{area}}$)**, and **fringe ($C_{\text{fringe}}$)** capacitance design space using **openEMS** and **DeviceCAD** (plus a fast analytical surrogate for search).

---

## User Review Required

> [!IMPORTANT]
> **Workspace Folder Renamed**: The current session's active workspace is still `/home/yongfu/proj/factual-capacitor`, which no longer exists on disk, causing shell commands to fail. Please reopen the renamed folder in Antigravity (or share the exact new path) before execution begins so we can write files there and probe your installed Python/EM environment.

> [!NOTE]
> **Solver Availability**: Because we could not inspect the environment yet, this plan designs a clean **pluggable solver backend** (`openEMS` + `DeviceCAD` + fast analytical surrogate). During execution, we will first verify which Python packages (`CSXCAD`, `openEMS`, `gdstk`, `numpy`, `scipy`, `matplotlib`) and CLI tools (`devicecad`, `klayout`) are available and wire up the exact bindings.

---

## Open Questions

> [!IMPORTANT]
> **Target PDK Confirmed: FreePDK45.** We will include a `freepdk45` stackup preset (configurable for 1–3 layers such as `M1–M3` or `M2–M4`, with FreePDK45 min width/spacing, via rules, Cu resistivity, and BEOL dielectric stack).
>
> Remaining items to confirm before execution:
> 1. **Reopen Renamed Workspace**: Please reopen the renamed folder in Antigravity (or share the new path) so shell commands can execute in the workspace.
> 2. **DeviceCAD Interface**: How do you invoke DeviceCAD in your workflow (Python API, CLI with GDS/STEP/config input, or netlist/geometry script)?
> 3. **Optimization Targets**: Which objectives should the multi-objective search prioritize?
>    - Capacitance density ($C_{\text{total}} / A$)
>    - Tunable ratio / breakdown of $C_{\text{lat}}$, $C_{\text{area}}$, and $C_{\text{fringe}}$
>    - Series resistance / $Q$-factor at a target frequency (e.g., $1\text{–}10\text{ GHz}$)
>    - Bottom-plate parasitic capacitance ($C_{\text{sub}}$)

---

## Proposed Changes

```mermaid
flowchart LR
    S["Stackup & DRC Config"] --> G["1-3L Geometry Generators"]
    G --> D["DRC & Connectivity Check"]
    D --> SUR["Fast Analytical Surrogate\n(C_lat, C_area, C_fringe)"]
    SUR --> OPT["Search / Optimization\n(Sweep, SA, NSGA-II)"]
    OPT -->|"Pareto Candidates"| SOL["Solver Backends\n(openEMS / DeviceCAD)"]
    D --> GDS["GDSII Export\n(gdstk)"]
```

### Core Configuration & Geometry Representation

#### [NEW] `src/momcap/stackup.py`
- Define `MetalLayer`, `ViaLayer`, and `StackupConfig` dataclasses (1–3 metal layers, thickness $t_k$, ILD height $h_k$, dielectric $\varepsilon_r$, sheet/bulk resistivity, $w_{\min}$, $s_{\min}$, via size/enclosure).
- Include preset stackups (e.g., `freepdk45_m1_m3`, `generic_3layer`) loadable from YAML/JSON.

#### [NEW] `src/momcap/geometry/base.py`
- Define a unified `CapacitorLayout` representation: per-layer 2D polygons/rectangles tagged with terminal (`+`, `-`, or `shield`), via arrays, bounding box, and port locations.
- Provide `to_voxels()` / `from_voxels()` helpers so grid-based algorithms and analytical evaluators share one representation.

---

### 1–3 Layer Geometry & Fractal Generators

#### [NEW] `src/momcap/geometry/fingers.py`
- Parameterized interdigitated finger MOM for 1–3 layers with $z$-mode options:
  - `aligned`: same polarity stacked + via-strapped (maximizes $C_{\text{lat}}$, minimizes $R_s$).
  - `alternating`: opposite polarity on adjacent layers (adds $C_{\text{area}}$).
  - `staggered`: half-pitch $x/y$ offset across layers (maximizes diagonal $C_{\text{fringe}}$).

#### [NEW] `src/momcap/geometry/fractals.py`
- **Hilbert & Peano/Moore** space-filling dual-interleaved or complementary $+$/$-$ generators (recursion order $1 \dots 4$), with optional upper-layer bus strapping to control $R_s$.
- **Recursive Cross-Fractal (Samavati-style)** generator with configurable depth and 2–3 layer $z$-inversion / $90^\circ$ rotation options.

#### [NEW] `src/momcap/geometry/voxel_search.py`
- 3D grid $G[z, y, x] \in \{+, -, \emptyset\}$ generator supporting **3D checkerboard / woven** patterns and **Simulated Annealing / Evolutionary** mutations that preserve terminal connectivity (via BFS/union-find) and minimum spacing rules.

#### [NEW] `src/momcap/drc.py`
- Fast DRC & connectivity verifier: checks min width, min spacing, via enclosure, no $+$/$-$ shorts, and no floating metal islands.

---

### Capacitance Decomposition, Surrogate & Optimization

#### [NEW] `src/momcap/surrogate.py`
- Fast analytical/semi-empirical model decomposing estimated capacitance into:
  - $C_{\text{lat}}$: opposing same-layer edge length $\times$ parallel-plate + sidewall fringing factor.
  - $C_{\text{area}}$: inter-layer $+$/$-$ overlap area $\times \varepsilon_0 \varepsilon_r / h_{\text{ILD}}$.
  - $C_{\text{fringe}}$: non-overlapping inter-layer diagonal edge pairs + top/bottom open-edge terms.
- Used as the fast inner objective for sweeping and algorithmic search.

#### [NEW] `src/momcap/optimize.py`
- Parameter sweep and multi-objective search (Simulated Annealing / Pareto ranking) across 1, 2, and 3 layers, outputting candidate layouts and Pareto plots ($C/A$ vs. $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$ vs. estimated $R_s$).

---

### Solver Backends & Layout Export

#### [NEW] `src/momcap/solvers/openems_backend.py`
- `CSXCAD` / `openEMS` FDTD simulation builder from `CapacitorLayout` + `StackupConfig`.
- Configures graded mesh aligned to metal edges, lumped port excitation, broadband Gaussian pulse, and extracts $Y_{11}(f) \to C_{\text{eff}}(f), R_s(f), Q(f)$ (plus 2-port $C_{\text{sub}}$ if substrate is enabled).

#### [NEW] `src/momcap/solvers/devicecad_backend.py`
- Adapter for DeviceCAD quasi-static 3D capacitance matrix extraction ($C_{11}, C_{12}, C_{22}$) and layer-ablation runs to isolate simulated $C_{\text{lat}}$, $C_{\text{area}}$, and $C_{\text{fringe}}$.

#### [NEW] `src/momcap/export_gds.py`
- Exports `CapacitorLayout` to GDSII using `gdstk` (with fallback/warning if not installed) for inspection in KLayout.

---

### Tests & Examples

#### [NEW] `tests/test_geometry_drc.py`
- Unit tests verifying all 1–3 layer generators (fingers, Hilbert, Peano, cross-fractal, 3D checkerboard) produce DRC-clean, short-free, fully connected layouts.

#### [NEW] `tests/test_surrogate_and_solvers.py`
- Unit tests verifying analytical $C_{\text{lat}} / C_{\text{area}} / C_{\text{fringe}}$ scaling (e.g., 1L has $C_{\text{area}} = 0$; aligned 2L doubles $C_{\text{lat}}$; inverted 2L adds $C_{\text{area}}$) and smoke tests for openEMS/DeviceCAD input generation.

#### [NEW] `examples/explore_1_to_3_layers.py`
- End-to-end script comparing 1L, 2L, and 3L geometries, printing the $C_{\text{lat}} / C_{\text{area}} / C_{\text{fringe}}$ breakdown, and optionally launching openEMS/DeviceCAD on top candidates.

---

## Verification Plan

### Automated Tests
1. Run unit tests for geometry, DRC, surrogate scaling, and GDS/solver export:
   ```bash
   pytest -v
   ```
2. Run the 1–3 layer exploration example in surrogate + export mode:
   ```bash
   python3 examples/explore_1_to_3_layers.py --dry-run
   ```

### Manual Verification
1. Inspect generated GDSII files in KLayout to confirm layer mapping, via placement, and terminal connectivity.
2. Run a baseline 1-layer and 2-layer finger MOM through `openEMS` and `DeviceCAD` and compare extracted $C_{\text{total}}$ against the analytical surrogate and closed-form parallel-plate/fringing expectations.

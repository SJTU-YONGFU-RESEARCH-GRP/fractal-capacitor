---
name: capacitor
description: >-
  Generate a new 1-to-3-layer MOM capacitor structure, run DRC and connectivity
  checks, evaluate analytical/EM simulation (surrogate, openEMS, DeviceCAD),
  render KLayout GDS-to-PNG images, and run the full regression suite.
---

# Capacitor Design, Simulation & Regression Skill

Use this skill when exploring or creating 1–3 layer Metal-Oxide-Metal (MOM) capacitor topologies, running parasitic extraction / simulation, or executing the multi-objective search and scaling workflows in `momcap`.

> **Design Philosophy — Pareto-Winner Discovery Above `0.5 fF/µm²/L` (No Comb Lock-In, No Useless Specs)**:
> Before proposing a new topology, **always study**:
> 1. `REPORT.md` (especially the Pareto `★` rows across `10×10 µm` to `100×100 µm` for `density/L`, `Q @ 5 GHz`, `R_s`, and `C/C_sub`),
> 2. `outputs/db/catalog.jsonl` and `outputs/search/pareto_search_results.json` (to see where the 3D Pareto frontier is weakest), and
> 3. `publications/docs/PAPERS.md` (literature digests for non-comb mechanisms such as mortise-tenon interlocking, chord-fractal unit cells, and configurable spiral arrays).
>
> **Do NOT copy existing `*_comb.py` templates** unless specifically targeting a perimeter-rail comb refinement. Explore genuinely distinct, native-pitch (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`) regimes with via-tab isolation using the **declarative topology IR** (`--spec <file.json>` via `momcap.geometry.declarative.compile_topology_spec`):
> 1. **Mortise-Tenon Interlocking** (`mode: "mortise_tenon"`): shared `-` mortise walls + recessed `+` tenon spines + native-pitch cavity fingers.
> 2. **Tiled Multi-Arm Spirals** (`mode: "tiled_spiral"`): `(gx × gy)` parallel-fed C4 quad-spirals with shared guard rings.
> 3. **Fixed-Box Chord Fractals** (`mode: "chord_fractal"`): inner chord subdivisions with via-strapped perimeter spines.
> 4. **Unit-Cell Tiling + Symmetry Groups** (`mode: "unit_cell_tiling"` with `d4`, `c4`, `c2`, `mirror_x`/`y`): checkerboards, woven lattices, crosses, and isotropic meshes.
> 5. **L-System Grammars** (`mode: "lsystem"` with custom `axiom` + `rules`): space-filling and branching fractals.
> 6. **Manhattan Routing Graphs** (`mode: "routing_graph"`): custom native-pitch spirals, coils, and 3D via-stitched trees.
> 7. **Hierarchical BSP / Quadtree Partitioning** (`mode: "recursive_partition"`): golden-ratio/adaptive splits with tapered spines and heterogeneous leaf fills (`comb_h`, `comb_v`, `chord`, `cross_weave`).
> 8. **Coupled Dual-Net L-Systems** (`mode: "coupled_lsystem"`): full-chip `auto_order` L-system `+` fractal paired with its guaranteed-connected planar-dual `-` counter-electrode at native pitch.
> 9. **Potential-Field Equipotential MST** (`mode: "field_mst"`): `vortex`, `dipole`, `harmonic`, and `radial` equipotential Prim's MST `+` trees paired with planar-dual `-` trees.
>
> **Acceptance Gate (`--require-pareto-or-novel`)**: A new candidate is accepted into the cumulative database **only** if it:
> - passes DRC/3D connectivity (`plus_components == 1`, `minus_components == 1`), **AND**
> - clears the minimum density floor **`density/L > 0.5 fF/µm²/L`** (`--min-density 0.5`), **AND**
> - strictly expands the 3D Pareto hypervolume (`hv_gain >= 1e-4`, `PARETO_HV_GAIN`) across `(density/L, log10(Q@5GHz), C_total/C_sub)`.
>
> Dominated or sub-`0.5` designs are rejected (`BELOW_DENSITY_FLOOR` / `REDUNDANT_DOMINATED`). Only promote Pareto-winning specs into permanent `src/momcap/geometry/*.py` modules.

## Workflow

### 1. Generate or Specify the Capacitor Structure
- **Target stackup**: **Always stick to `freepdk45_m1_m3` (M1–M3)** from `momcap.stackup.get_stackup_preset("freepdk45_m1_m3", num_layers=...)` for `/capacitor` design, benchmarking, and `REPORT.md` updates. (`freepdk45_m2_m4` and `generic_3layer` remain available for unit tests only.)
- **Preferred for new exploration**: Write a compact declarative JSON spec (`unit_cell_tiling`, `lsystem`, or `routing_graph`) and pass `--spec path/to/spec.json` to `run_capacitor_pipeline.py` — no `.py` file edits needed during search.
- Existing parameterized generators in `src/momcap/geometry/` include fingers, combs, `dual_spiral`, `kaust_woven`, `kaust_fractal_tree`, `hilbert_*`, `peano_*`, `cross_*`, and 3D voxels (`optimize_voxel_sa`).

### 2. Verify DRC & 3D Connectivity
- Run `check_drc(layout, stackup)` from `momcap.drc`:
  - Confirms minimum metal width, minimum spacing, zero `+`/`-` shorts, via size/spacing/enclosure, and single connected component per terminal (`plus_components == 1`, `minus_components == 1`).
- When adding a new generator, add a parametrized 1L–3L DRC test in `tests/test_geometry_drc.py`.

### 3. Evaluate Surrogate & Prepare/Run EM Simulations
- **Analytical Surrogate** (`momcap.surrogate.evaluate_surrogate`):
  - Computes $C_{\text{lat}}$, $C_{\text{area}}$, $C_{\text{fringe}}$, $C_{\text{total}}$, $C_{\text{sub}}$, $R_s$, density ($\text{fF}/\mu\text{m}^2$), **density per layer** (`density_per_layer_ff_per_um2`, $\text{density}/L$ in $\text{fF}/(\mu\text{m}^2 \cdot \text{layer})$), and $Q(f)$.
  - Always compare the new design's $\text{density}/L$ against the `fingers_alternating` and `fingers_aligned` baselines at the same stackup and footprint.
- **openEMS FDTD** (`momcap.solvers.openems_backend.run_openems`):
  - Generates `run_openems.py` + `geometry.json` and executes FDTD for **all** benchmarked designs if `CSXCAD`/`openEMS` are installed (or exports `dry_run=True` solver decks when unavailable).
- **DeviceCAD** (`momcap.solvers.devicecad_backend.run_devicecad`):
  - Exports GDSII + `devicecad_job.json` (with `ablate_layers=True` on multi-layer designs for isolating $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$) and runs `devicecad` for **all** designs when available.
  - To prepare (and run when installed) `openEMS` + `DeviceCAD` jobs for every design in `REPORT.md`, run:
    ```bash
    PYTHONPATH=src python3 examples/study_size_scaling.py --replot --prepare-solvers
    ```

### 4. Export GDSII & Render Visual Layout Image
- Export GDSII using `momcap.export_gds.export_gds(layout, stackup, out_gds)`.
- Render to PNG using headless KLayout (`momcap.render_gds.render_gds_to_image(out_gds, out_png, stackup=stackup)`).
- Inspect the rendered PNG to verify busbars, vias, and layer alternation visually.
- **Keep original GDS locally while checking in git-friendly chunks**:
  - Any `.gds` file $\ge 25\ \text{MB}$ (e.g., $100\times 100\ \mu\text{m}$ fractal/voxel layouts) is kept intact in the workspace, added to `.gitignore`, and compressed/split into $\le 10\ \text{MB}$ chunks (`*.gds.gz.partNNN` + `*.gds.chunks.json`):
    ```bash
    python3 .agents/skills/capacitor/scripts/gds_chunks.py split outputs --untrack
    ```
  - In a fresh workspace after `git clone`, reconstruct the original `.gds` files (with SHA-256 verification) from the checked-in chunks:
    ```bash
    python3 .agents/skills/capacitor/scripts/gds_chunks.py restore outputs
    ```

### 5. Run Regression & Size-Scaling Benchmarks
- Run the unit regression suite:
  ```bash
  pytest -v
  ```
- Run the bundled pipeline helper for a single structure (pass `--require-beat-baseline` to enforce the $\text{density}/L$ acceptance gate for new designs):
  ```bash
  PYTHONPATH=src python3 .agents/skills/capacitor/scripts/run_capacitor_pipeline.py \
    --topology hilbert_alternating --layers 3 --order 4 --stackup freepdk45_m1_m3 --dry-run
  ```
- For full $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$ density scaling, `REPORT.md` regeneration (tables sorted by descending $\text{density}/L$), and `openEMS`/`DeviceCAD` job generation across **all** designs:
  ```bash
  PYTHONPATH=src python3 examples/study_size_scaling.py
  ```
- For **multi-objective topological search beyond density** ($\text{density}/L$ vs. $Q@5\text{GHz}$ vs. $C_{\text{total}}/C_{\text{sub}}$ Pareto front + multi-objective SA voxel search):
  ```bash
  PYTHONPATH=src python3 .agents/skills/capacitor/scripts/run_topological_search.py --stackup freepdk45_m1_m3
  ```

### 6. Always Run Full End-to-End Pipeline & Update `REPORT.md`
Whenever `/capacitor` is invoked, **perform all steps end-to-end**:
1. Run `run_capacitor_pipeline.py` (with `--spec` or `--topology`, `--require-pareto-or-novel`, DRC, surrogate, GDSII export, KLayout PNG rendering, and `openEMS`/`DeviceCAD` job generation).
2. Add a concise architectural & coupling-physics description for the new design in `TOPOLOGY_DESCRIPTIONS` inside `examples/study_size_scaling.py`.
3. Regenerate `REPORT.md` (`PYTHONPATH=src python3 examples/study_size_scaling.py --replot`) so `REPORT.md` includes the layout image, design description, cumulative DB table, and ablation summary.
4. Run `gds_chunks.py split outputs --untrack` for any `.gds` $\ge 25\ \text{MB}$ and verify `pytest -q` passes.

---
name: capacitor
description: >-
  Generate a new 1-to-3-layer MOM capacitor structure, run DRC and connectivity
  checks, evaluate analytical/EM simulation (surrogate, openEMS, DeviceCAD),
  render KLayout GDS-to-PNG images, and run the full regression suite.
---

# Capacitor Design, Simulation & Regression Skill

Use this skill when creating a new 1–3 layer Metal-Oxide-Metal (MOM) capacitor topology, running parasitic extraction / simulation, or executing the regression and size-scaling workflow in `momcap`.

> **Primary Design Goal — Maximize $\text{density}/L$**: When developing new capacitor designs, the primary figure of merit is **capacitance density per layer** ($\text{density}/L = C_{\text{total}} / (\text{Area} \cdot N_{\text{layers}})$ in $\text{fF}/(\mu\text{m}^2 \cdot \text{layer})$, reported as `surr.density_per_layer_ff_per_um2`). A new multi-layer topology should aim to beat existing $\text{density}/L$ baselines (e.g., on `freepdk45_m1_m3` at $50\times 50\ \mu\text{m}$: `1L fingers_aligned` $= 0.537$, `3L fingers_alternating` $= 0.573\ \text{fF}/(\mu\text{m}^2 \cdot \text{layer})$) by:
> - Maximizing minimum-spacing lateral coupling perimeter per unit area ($C_{\text{lat}}$).
> - Exploiting opposite-polarity vertical layer alternation (`alternating` / `woven`) to harvest inter-layer $C_{\text{area}}$ and $C_{\text{fringe}}$ so multi-layer $\text{density}/L$ exceeds single-layer $\text{density}/L$.
> - Minimizing dead busbar/routing area while keeping $R_s$ low and DRC/connectivity clean.

## Workflow

### 1. Generate or Implement the Capacitor Structure
- Choose a target stackup from `momcap.stackup.get_stackup_preset`:
  - `freepdk45_m1_m3` (default 45nm low-$k$ BEOL, $\varepsilon_r = 2.5$)
  - `freepdk45_m2_m4` (elevated M2–M4 stackup)
  - `generic_3layer` (symmetric 100nm-class $\text{SiO}_2$ BEOL)
- Either invoke an existing generator or add a new generator in `src/momcap/geometry/` returning a `CapacitorLayout` with `Rect`, `Via`, and `Port` (`+`, `-`) primitives:
  - Fingers: `generate_finger_mom(..., z_mode="aligned"|"alternating"|"staggered")`
  - Fractals: `generate_hilbert_mom` (order 1–6), `generate_peano_mom` (order 1–4), `generate_cross_fractal_mom` (depth 1–5)
  - 3D Voxels / Search: `generate_voxel_mom(..., pattern="woven"|"checkerboard")` or `optimize_voxel_sa(...)`

### 2. Verify DRC & 3D Connectivity
- Run `check_drc(layout, stackup)` from `momcap.drc`:
  - Confirms minimum metal width, minimum spacing, zero `+`/`-` shorts, via size/spacing/enclosure, and single connected component per terminal (`plus_components == 1`, `minus_components == 1`).
- When adding a new generator, add a parametrized 1L–3L DRC test in `tests/test_geometry_drc.py`.

### 3. Evaluate Surrogate & Prepare/Run EM Simulations
- **Analytical Surrogate** (`momcap.surrogate.evaluate_surrogate`):
  - Computes $C_{\text{lat}}$, $C_{\text{area}}$, $C_{\text{fringe}}$, $C_{\text{total}}$, $C_{\text{sub}}$, $R_s$, density ($\text{fF}/\mu\text{m}^2$), **density per layer** (`density_per_layer_ff_per_um2`, $\text{density}/L$ in $\text{fF}/(\mu\text{m}^2 \cdot \text{layer})$), and $Q(f)$.
  - Always compare the new design's $\text{density}/L$ against the `fingers_alternating` and `fingers_aligned` baselines at the same stackup and footprint.
- **openEMS FDTD** (`momcap.solvers.openems_backend.run_openems`):
  - Generates `run_openems.py` + `geometry.json` and executes FDTD if `CSXCAD`/`openEMS` are installed (pass `dry_run=True` otherwise).
- **DeviceCAD** (`momcap.solvers.devicecad_backend.run_devicecad`):
  - Exports GDSII + `devicecad_job.json` (with optional `ablate_layers=True` for isolating $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$) and runs `devicecad` if available.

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
- For full $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$ density scaling and `REPORT.md` regeneration:
  ```bash
  PYTHONPATH=src python3 examples/study_size_scaling.py
  ```

### 6. Update `README.md`
- Whenever using `/capacitor` to add topologies, stackups, solver backends, scripts, or updated scaling/benchmark results, update `README.md` to reflect the new capabilities, evaluation tables, project layout, and usage commands.

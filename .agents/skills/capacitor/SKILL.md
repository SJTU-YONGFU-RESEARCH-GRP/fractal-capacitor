---
name: capacitor
description: >-
  Generate a new 1-to-3-layer MOM capacitor structure, run DRC and connectivity
  checks, evaluate analytical/EM simulation (surrogate, openEMS, DeviceCAD),
  render KLayout GDS-to-PNG images, and run the full regression suite.
---

# Capacitor Design, Simulation & Regression Skill

Use this skill when creating a new 1–3 layer Metal-Oxide-Metal (MOM) capacitor topology, running parasitic extraction / simulation, or executing the regression and size-scaling workflow in `momcap`.

## Workflow

### 1. Generate or Implement the Capacitor Structure
- Choose a target stackup from `momcap.stackup.get_stackup_preset`:
  - `freepdk45_m1_m3` (default 45nm low-$k$ BEOL, $\varepsilon_r = 2.5$)
  - `freepdk45_m2_m4` (elevated M2–M4 stackup)
  - `generic_3layer` (symmetric 100nm-class $\text{SiO}_2$ BEOL)
- Either invoke an existing generator or add a new generator in `src/momcap/geometry/` returning a `CapacitorLayout` with `Rect`, `Via`, and `Port` (`+`, `-`) primitives:
  - Fingers: `generate_finger_mom(..., z_mode="aligned"|"alternating"|"staggered")`
  - Fractals: `generate_hilbert_mom`, `generate_peano_mom`, `generate_cross_fractal_mom`
  - 3D Voxels / Search: `generate_voxel_mom(..., pattern="woven"|"checkerboard")` or `optimize_voxel_sa(...)`

### 2. Verify DRC & 3D Connectivity
- Run `check_drc(layout, stackup)` from `momcap.drc`:
  - Confirms minimum metal width, minimum spacing, zero `+`/`-` shorts, via size/spacing/enclosure, and single connected component per terminal (`plus_components == 1`, `minus_components == 1`).
- When adding a new generator, add a parametrized 1L–3L DRC test in `tests/test_geometry_drc.py`.

### 3. Evaluate Surrogate & Prepare/Run EM Simulations
- **Analytical Surrogate** (`momcap.surrogate.evaluate_surrogate`):
  - Computes $C_{\text{lat}}$, $C_{\text{area}}$, $C_{\text{fringe}}$, $C_{\text{total}}$, $C_{\text{sub}}$, $R_s$, density ($\text{fF}/\mu\text{m}^2$), and $Q(f)$.
- **openEMS FDTD** (`momcap.solvers.openems_backend.run_openems`):
  - Generates `run_openems.py` + `geometry.json` and executes FDTD if `CSXCAD`/`openEMS` are installed (pass `dry_run=True` otherwise).
- **DeviceCAD** (`momcap.solvers.devicecad_backend.run_devicecad`):
  - Exports GDSII + `devicecad_job.json` (with optional `ablate_layers=True` for isolating $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$) and runs `devicecad` if available.

### 4. Export GDSII & Render Visual Layout Image
- Export GDSII using `momcap.export_gds.export_gds(layout, stackup, out_gds)`.
- Render to PNG using headless KLayout (`momcap.render_gds.render_gds_to_image(out_gds, out_png, stackup=stackup)`).
- Inspect the rendered PNG to verify busbars, vias, and layer alternation visually.

### 5. Run Regression & Size-Scaling Benchmarks
- Run the unit regression suite:
  ```bash
  pytest -v
  ```
- Run the bundled pipeline helper for a single structure:
  ```bash
  PYTHONPATH=src python3 .agents/skills/capacitor/scripts/run_capacitor_pipeline.py \
    --topology hilbert_alternating --layers 3 --stackup freepdk45_m1_m3 --dry-run
  ```
- For full $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$ density scaling and `REPORT.md` regeneration:
  ```bash
  PYTHONPATH=src python3 examples/study_size_scaling.py
  ```

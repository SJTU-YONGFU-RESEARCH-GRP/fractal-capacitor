---
name: capacitor
description: >-
  Generate a new 1-to-3-layer MOM capacitor structure, run DRC and connectivity
  checks, evaluate analytical/EM simulation (surrogate, openEMS, DeviceCAD),
  render KLayout GDS-to-PNG images, and run the full regression suite.
---

# Capacitor Design, Simulation & Regression Skill

Use this skill when creating a new 1–3 layer Metal-Oxide-Metal (MOM) capacitor topology, running parasitic extraction / simulation, or executing the regression and size-scaling workflow in `momcap`.

> **Primary Design Goal — Maximize $\text{density}/L$**: When developing new capacitor designs, the primary figure of merit is **capacitance density per layer** ($\text{density}/L = C_{\text{total}} / (\text{Area} \cdot N_{\text{layers}})$ in $\text{fF}/(\mu\text{m}^2 \cdot \text{layer})$, reported as `surr.density_per_layer_ff_per_um2`). Before designing a new structure, **always read `REPORT.md` and `outputs/scaling/scaling_results.json`** to inspect the current champion $\text{density}/L$ and apply the learnings from prior benchmarks:
>
> ### Design Learnings from Prior Benchmarks (`freepdk45_m1_m3`)
> 1. **Keep core pitch at `w_min + s_min` (`0.070 + 0.070 µm`)**: At 45nm BEOL (`t ≈ 0.14 µm`, `s_min = 0.070 µm`), lateral sidewall $C_{\text{lat}}$ accounts for ~73–87% of total capacitance. Coarsening the core pitch to fit via enclosures (`0.100 µm` in fractals/voxels) cuts $\text{density}/L$ by ~50%. Keep via enclosures strictly on busbars/rails, never in the active core.
> 2. **Use opposite-polarity vertical alternation (`alternating`)**: `3L fingers_alternating` beats `3L fingers_aligned` (`0.573` vs. `0.523 fF/µm²/L` at $50\times 50\ \mu\text{m}$) by harvesting ~10.7% vertical $C_{\text{area}}$ between adjacent layers without losing $C_{\text{lat}}$.
> 3. **Eliminate dead busbar/rail area and activate outer gaps**: `3L compact_comb` beats `3L fingers_alternating` (`0.578` vs. `0.577 fF/µm²/L` at $100\times 100\ \mu\text{m}$; `0.550` vs. `0.540` at $10\times 10\ \mu\text{m}$) by shrinking horizontal busbars to `w_min` (placing vias on vertical rails) and flipping outer-finger polarity so rail-to-finger gaps contribute $C_{\text{lat}}$.
> 4. **Verify $R_s$ and $Q$ alongside $\text{density}/L$**: Ensure multi-layer via strapping keeps $R_s$ low and $Q@5\text{GHz}$ competitive.

## Workflow

### 1. Generate or Implement the Capacitor Structure
- **Target stackup**: **Always stick to `freepdk45_m1_m3` (M1–M3)** from `momcap.stackup.get_stackup_preset("freepdk45_m1_m3", num_layers=...)` for `/capacitor` design, benchmarking, and `REPORT.md` updates. (`freepdk45_m2_m4` and `generic_3layer` remain available for unit tests only.)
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

### 6. Update `README.md` & Check In Results
- Whenever using `/capacitor` to add topologies, stackups, solver backends, scripts, or updated scaling/benchmark results, update `README.md` and `REPORT.md`, run `gds_chunks.py split outputs --untrack` for any `.gds` $\ge 25\ \text{MB}$, verify `pytest -q`, and commit & push the results.

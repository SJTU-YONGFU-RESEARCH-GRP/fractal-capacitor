# Paper Writing Plan — ICAS 2026 Journal

**Target Venue & Template:** ICAS 2026 Journal ([publications/icas/20260210152435.zip](publications/icas/20260210152435.zip) -> `ICAS_Template/ICAS journal template-Latex-2026.zip`)  
**Working Title:** *Agentic Pareto Exploration for Multi-Objective Discovery of Fractal and Algorithmic MOM Capacitors*  
**Primary Technology Stackup:** `freepdk45_m1_m3` (45 nm Cu/low-$k$ BEOL, M1–M3, $\varepsilon_r = 2.5$)  
**Core Data Sources:** [REPORT.md](REPORT.md), [PAPERS.md](publications/docs/PAPERS.md), `outputs/db/catalog.jsonl`, `outputs/search/pareto_search_results.json`

---

## 1. Core Thesis & Key Claims

Conventional on-chip MOM capacitor studies optimize a single geometry family (e.g., interdigitated combs, Hilbert/Moore/Chord fractals, or spirals) for a single metric (capacitance density or matching) at a fixed footprint. In practice, circuit requirements diverge sharply by domain: **mixed-signal circuits** (e.g., SAR-ADC capacitive DACs, calibration arrays, and decoupling) prioritize area density, symmetry/matching, and substrate noise isolation ($C_{\text{total}}/C_{\text{sub}}$), whereas **RF circuits** (e.g., resonators, matching networks, and VCO tanks) are dominated by multi-GHz quality factor ($Q$). Moreover, because multiple distinct 3D geometries can achieve nearly identical ("iso-Pareto") electrical performance (e.g., 3L `native_pitch_comb` at `1.747 fF/µm²` vs. 3L `dual_spiral` at `1.746 fF/µm²`), **unique capacitor patterns also serve as a practical form of IP protection**—enabling foundries and design houses to differentiate proprietary PDK cells, embed layout watermarks, and raise the bar against physical cloning/reverse engineering without sacrificing electrical performance.

This work establishes an **agentic, DRC-clean declarative topology framework** (`unit_cell_tiling`, `lsystem`, `routing_graph`, and parameterized generators) coupled with an analytical/semi-empirical surrogate, 3D EM verification (`openEMS` / `DeviceCAD`), and a strict Pareto/novelty gate (`--require-pareto-or-novel`) to systematically map the **3D Pareto frontier** and discover **novel, iso-Pareto topologies** across:
1. **Per-layer capacitance density** ($\text{density}/L$ in $\text{fF}/\mu\text{m}^2/\text{layer}$),
2. **RF quality factor** ($\log_{10} Q @ 5\ \text{GHz}$, governed by $R_s$ and bus/via strapping), and
3. **Substrate isolation ratio** ($C_{\text{total}} / C_{\text{sub}}$),

across footprints from $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$.

### Key Quantitative Takeaways (from [REPORT.md](REPORT.md))
- **Peak Density Regime ($\sim 0.58\ \text{fF}/\mu\text{m}^2/\text{L}$):** 3L `native_pitch_comb` (`1.747 fF/µm²` at $100\times 100\ \mu\text{m}$) and 3L `dual_spiral` (`1.746 fF/µm²`, lower $R_s = 0.12\ \Omega$ vs. $0.15\ \Omega$) exploit native per-layer minimum pitches (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`) and dense-tab vertical rail strapping.
- **Balanced Density–$Q$ Regime:** `kaust_fractal_tree` (`1.542 fF/µm²`, $R_s = 0.05\ \Omega$, $Q = 942.2$ at $20\times 20\ \mu\text{m}$) and `kaust_woven` (`1.438 fF/µm²`, $R_s < 0.01\ \Omega$, $Q = 12{,}215.6$ at $20\times 20\ \mu\text{m}$) bridge high density and multi-GHz $Q$.
- **Ultra-High-$Q$ Regime:** `voxel_woven` and declarative-IR topologies (`decl_cross_lattice_3L`, `decl_meander_weave_3L`) shift the Pareto hypervolume into $Q @ 5\ \text{GHz} > 10^4$ via parallel current distribution and low-resistance 3D via stitching.
- **Coupling-Component Tunability:** Aligned combs derive $81\text{--}87\%$ of $C_{\text{total}}$ from $C_{\text{lat}}$ with $0\%$ $C_{\text{area}}$, whereas alternating fractals (`cross_alternating`, `peano_alternating`, `hilbert_alternating`) shift $21\text{--}28\%$ into vertical $C_{\text{area}}$ and $28\text{--}31\%$ into $C_{\text{fringe}}$.

---

## 2. Positioning Against Literature ([PAPERS.md](publications/docs/PAPERS.md))

| Lineage | Key Prior Works (Analyzed) | Gap Addressed by This Paper |
| :--- | :--- | :--- |
| **Foundational Lateral-Flux & Limits** | Samavati et al. (JSSC 1998); Aparicio & Hajimiri (JSSC 2002) | Extends analytical flux decomposition ($C_{\text{lat}}, C_{\text{area}}, C_{\text{fringe}}, C_{\text{sub}}$) to 20+ DRC-legal 1–3L nanometer topologies and quantifies $10\text{--}100\ \mu\text{m}$ rail-overhead scaling. |
| **Space-Filling & Fractal MOM** | Gimeno et al. (SCED 2009); Chien & Hsu (TED 2016); Akhendra Kumar & Bheema Rao (EL 2016); Ray et al. (TED 2022) | Benchmarks Hilbert, Peano, Moore/Tree, Woven, and Dual-Spiral topologies on a **single** 45 nm BEOL stackup with uniform DRC, connectivity, and Pareto hypervolume metrics. |
| **3D / Common-Centroid / SAR ADC MOM** | Omran et al. (TCAS-I 2016); Chen et al. (DATE 2017); Chou et al. (TVLSI 2017) | Quantifies how 3D via-tab, via-wall, and alternating-layer strapping affect $R_s$, $Q$, and $C/C_{\text{sub}}$ across footprint sizes. |
| **Automated Layout & Configurability** | Wang et al. (DAC 2020); Huang, Li et al. (ISCAS 2021) | Introduces a compact declarative JSON IR (`unit_cell_tiling`, `lsystem`, `routing_graph`) with a strict `--require-pareto-or-novel` hypervolume gate. |
| **Decoupling & PDN Context** | Charania et al. (TVLSI 2013) | Grounds $R_s$ and $Q$ trade-offs for both RF/analog passives and high-frequency decoupling. |

---

## 3. Section-by-Section Manuscript Outline

1. **Title & Abstract** (~200 words)
   - Problem: lack of unified, DRC-verified, multi-objective comparison across fractal, woven, spiral, and comb MOM topologies in nanometer BEOL, despite diverging needs in mixed-signal (density, matching, $C_{\text{total}}/C_{\text{sub}}$) vs. RF ($Q$) circuits and growing interest in proprietary layout diversity for IP protection.
   - Approach: agentic exploration over a declarative topology IR + analytical/EM surrogate + 3D Pareto hypervolume search across 1–3 layers and $10\times 10\ \mu\text{m}$ to $100\times 100\ \mu\text{m}$.
   - Headline numbers: peak $1.747\ \text{fF}/\mu\text{m}^2$ (`0.582 fF/µm²/L`), $1\text{L}\to 2\text{L}\to 3\text{L}$ scaling, iso-Pareto diversity across density/$Q$/$C_{\text{sub}}$ families, and EM validation error.

2. **Section I — Introduction**
   - Motivation: BEOL lateral-flux MOM capacitors in FinFET/nanometer CMOS (no extra MIM masks, improved density with pitch scaling).
   - Application-driven trade-offs: **mixed-signal** (SAR-ADC capacitive DACs, calibration, decoupling — favoring density, symmetry, and substrate isolation) vs. **RF** (resonators, matching, VCOs — favoring low $R_s$ and high $Q$).
   - **Iso-Pareto IP Protection Motivation:** Multiple distinct geometries occupy the same SOTA Pareto frontier; foundries and design houses can leverage agentic exploration to synthesize unique, DRC-clean capacitor patterns (PDK differentiation, layout watermarking, anti-cloning) without performance degradation.
   - Summary of 4 concrete contributions (Declarative IR, Surrogate + EM Ablation, 1–3L Size-Scaling Benchmark, Agentic Pareto-Gated Topology Discovery for Performance & IP Diversity).

3. **Section II — Prior Art & Taxonomy of Fractal/Algorithmic MOM Topologies**
   - Concise synthesis of the 12 analyzed papers in [PAPERS.md](publications/docs/PAPERS.md) grouped by coupling mechanism:
     1. *Parallel & Vernier Combs* (`fingers_*`, `native_pitch_comb`, `dense_tab_comb`, `via_wall_comb`)
     2. *Space-Filling Curves & Trees* (`hilbert_*`, `peano_alternating`, `cross_alternating`, `kaust_fractal_tree`)
     3. *Woven & 3D Lattice Structures* (`kaust_woven`, `voxel_woven`, `decl_meander_weave_3L`, `decl_cross_lattice_3L`)
     4. *Symmetric Spirals* (`dual_spiral`)
   - Summary comparison table against prior art (process node, layers, density, $Q$, automation method).

4. **Section III — Declarative Topology Framework & Verification Flow**
   - **Stackup & Design Rules:** `freepdk45_m1_m3` native pitches (`M1: 0.065/0.065 µm`, `M2–M3: 0.070/0.070 µm`, $\varepsilon_r = 2.5$).
   - **Declarative Topology IR:** `unit_cell_tiling` (with $D_4$/$C_4$/$C_2$/mirror symmetry and `z_invert_odd`), `lsystem`, `routing_graph`.
   - **Automated Gates:** DRC (`check_drc`) + 3D net connectivity (`plus_components == 1`, `minus_components == 1`) + Pareto hypervolume acceptance gate (`density/L > 0.5 fF/µm²/L`, `hv_gain >= 1e-4`).
   - **Analytical Surrogate & EM Solvers:** Formulation of $C_{\text{lat}}, C_{\text{area}}, C_{\text{fringe}}, C_{\text{sub}}, R_s, Q(f)$, plus `openEMS` FDTD and `DeviceCAD` layer-ablation methodology.

5. **Section IV — Size-Scaling & Multi-Objective Pareto Analysis**
   - **Footprint Scaling ($10\times 10 \to 100\times 100\ \mu\text{m}$):** Busbar overhead decay and asymptotic density convergence.
   - **Layer Scaling ($1\text{L} \to 2\text{L} \to 3\text{L}$):** Near-linear $1\times \to 2\times \to 3\times$ scaling (`0.540` $\to$ `1.025` $\to$ `1.579 fF/µm²` at $100\times 100\ \mu\text{m}$ for `fingers_aligned`, up to `1.747 fF/µm²` for `native_pitch_comb`).
   - **Coupling Breakdown ($C_{\text{lat}}$ vs. $C_{\text{area}}$ vs. $C_{\text{fringe}}$):** Why `native_pitch_comb` / `dual_spiral` win on density while `kaust_woven` / `peano_alternating` / `decl_cross_lattice_3L` win on $Q$.
   - **3D Pareto Frontier & Iso-Pareto Diversity Analysis:** Trade-off surface across $(\text{density}/L, \log_{10} Q @ 5\ \text{GHz}, C_{\text{total}}/C_{\text{sub}})$, highlighting how distinct topological families (`native_pitch_comb` vs. `dual_spiral`; `voxel_woven` vs. `decl_cross_lattice_3L` / `decl_meander_weave_3L`) achieve iso-Pareto performance—enabling layout differentiation for IP protection without sacrificing SOTA metrics.

6. **Section V — Full-Wave EM Validation & Layer Ablation**
   - Surrogate vs. `openEMS` FDTD / `DeviceCAD` correlation across representative Pareto-optimal topologies (`native_pitch_comb`, `dual_spiral`, `kaust_fractal_tree`, `kaust_woven`, `hilbert_woven`, `peano_alternating`, `voxel_woven`).
   - `DeviceCAD` layer-ablation (`ablate_layers=True`) isolating same-layer lateral vs. inter-layer vertical/fringe contributions.
   - Discussion of limitations (surrogate assumptions at mm-wave, skin/proximity effects, process variation / mismatch).

7. **Section VI — Conclusion**
   - Design guidelines for **mixed-signal** (data converters, calibration, decoupling) and **RF** engineers choosing a 1–3L MOM topology by target $(\text{density}/L, Q, C/C_{\text{sub}})$.
   - Implications for foundries and design houses: how agentic Pareto exploration enables systematic synthesis of unique, proprietary capacitor patterns for IP protection while staying on the SOTA Pareto frontier.

---

## 4. Planned Figures & Tables

| Asset | Source / Generation | Purpose in Paper |
| :--- | :--- | :--- |
| **Fig. 1:** Framework & IR flow diagram | Custom TikZ / SVG | Illustrate Declarative IR $\to$ DRC/Connectivity $\to$ Surrogate + EM $\to$ Pareto Gate |
| **Fig. 2:** AI-Generated KLayout GDSII Gallery ($20\times 20\ \mu\text{m}$) | `outputs/scaling/images/3L_decl_*_20um.png` | Visual showcase of the AI-discovered declarative-IR topologies (`decl_cross_lattice_3L`, `decl_meander_weave_3L`, `decl_archimedean_*`, `decl_chebyshev_spiral_3L`, `decl_field_mst_*`, `decl_hilbert_dual_3L`, `decl_moire_*`, `decl_mortise_tenon_3L`, `decl_multigrid_mst_3L`) demonstrating geometric diversity for IP protection |
| **Fig. 3:** Density vs. Footprint Size | `outputs/scaling/scaling_density_vs_size.svg` | Asymptotic convergence from $10\times 10$ to $100\times 100\ \mu\text{m}$ |
| **Fig. 4:** Per-Layer Density & Total $C$ Scaling | `outputs/scaling/scaling_density_per_layer_vs_size.svg`, `scaling_ctotal_vs_size.svg` | $1\text{L}\to 2\text{L}\to 3\text{L}$ scaling efficiency |
| **Fig. 5:** Coupling Component Breakdown ($10\ \mu\text{m}$ & $100\ \mu\text{m}$) | `outputs/scaling/scaling_breakdown_10um.svg`, `scaling_breakdown_100um.svg` | $C_{\text{lat}} / C_{\text{area}} / C_{\text{fringe}}$ split across topologies |
| **Fig. 6:** 3D / 2D Pareto Frontier ($\text{density}/L$ vs. $Q$ vs. $C/C_{\text{sub}}$) | Plot from `outputs/search/pareto_search_results.json` | Highlight Pareto `★` winners across regimes |
| **Table I:** Literature Comparison | Synthesized from `publications/docs/PAPERS.md` | Position work vs. 12 prior-art papers |
| **Table II:** $20\times 20\ \mu\text{m}$ & $100\times 100\ \mu\text{m}$ Benchmark Summary | Extracted from `REPORT.md` | Quantitative comparison of Pareto `★` & baseline topologies |
| **Table III:** Surrogate vs. EM Ablation Table | From `openEMS` / `DeviceCAD` runs | $C_{\text{total}}$, $C_{\text{lat}}/C_{\text{area}}/C_{\text{fringe}}$, and $Q @ 5\ \text{GHz}$ error (%) |

---

## 5. Pre-Drafting Execution Checklist

- [ ] **Unpack ICAS LaTeX template:** Extract `publications/icas/20260210152435.zip` into `publications/icas/manuscript/` and verify `pdflatex`/`bibtex` build.
- [ ] **Run EM Verification (`openEMS` / `DeviceCAD`):** Execute `PYTHONPATH=src python3 examples/study_size_scaling.py --replot --prepare-solvers` and run full-wave EM checks on the Pareto-optimal subset (`native_pitch_comb`, `dual_spiral`, `kaust_fractal_tree`, `kaust_woven`, `peano_alternating`, `voxel_woven`, `decl_cross_lattice_3L`).
- [ ] **Generate Publication-Quality Plots:** Export clean IEEE/ICAS-styled figures (e.g., Pareto frontier and scaling plots) matching `ICAS_Template` column widths.
- [ ] **Build BibTeX (`references.bib`):** Export DOIs and bibliographic metadata from the 12 `publications/papers/*/references_enriched.json` & `analysis.md` files.
- [ ] **Draft Sections I–VI & Compile PDF:** Write manuscript iteratively, verify all numbers against `REPORT.md` and EM logs, and check page limits against `ICAS template-Word-2026.pdf`.

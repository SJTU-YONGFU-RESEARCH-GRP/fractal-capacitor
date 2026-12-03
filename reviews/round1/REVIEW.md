# Round 1 Technical Review Report (`reviews/round1/REVIEW.md`)

**Manuscript:** *Agentic Pareto Discovery of Diverse 3-D Fractal and Algorithmic MOM Capacitors* (`publications/icas/ICAS.tex`)  
**Target Venue:** IEEE OJ-CAS / ICAS  
**Baseline State:** `pytest` (`102 passed`), `publications/icas/ICAS.pdf` (8 pages)  
**Overall Round 1 Verdict:** **Major Revision Required** (5/5 reviewers recommend Major Revision; critical physics, footprint-normalization, data-grounding, and claim-calibration issues must be resolved).

---

## Executive Summary & Cross-Reviewer Consensus

All five independent technical reviewers converged on four systemic issues that affect 100% accuracy, grounding, and scientific credibility:

1. **Mixed-Footprint Apples-to-Oranges Comparison (`Q @ 5 GHz` & Density):**
   - `table2_benchmark.tex`, `ICAS.tex`, and `fig4_pareto_frontier.pdf` compare topologies evaluated at **widely different footprints** (`0.58 µm²` for `Aligned-Z 4x4 Bar` at `0.11 fF`, `1.64 µm²` for `Design #5 S-Interlock`, `18.8 µm²` for `Native-Pitch Comb`, and `400 µm²` for `Design #1 Chebyshev Zero-Jitter` at `963.9 fF`).
   - Because $Q = (2\pi f C_{\text{total}} R_s)^{-1}$ scales inversely with $C_{\text{total}}$ (and thus area), `Aligned-Z 4x4 Bar` ($R_s = 0.897\,\Omega$) only reaches $Q = 321{,}569$ because $C_{\text{total}} = 0.11\,\text{fF}$, not because of low $R_s$. Similarly, `S-Interlock` ($R_s = 0.204\,\Omega$, $1.64\,\mu\text{m}^2$) actually has **4× higher** $R_s$ than `Woven Mesh` ($R_s = 0.051\,\Omega$, $13.60\,\mu\text{m}^2$).
   - At a uniform $20\times 20\,\mu\text{m}$ footprint (`scaling` in `momcap_data.json`), `Native-Pitch Comb` is `1.713 fF/µm²` and `Alternating Fingers` is `1.678 fF/µm²`, meaning `Design #1` (`2.410 fF/µm²`) is **+40.7%** and **+43.6%** higher (not +51% / +97%).

2. **Analytical Surrogate Physics & EM Verification Overclaiming:**
   - `src/momcap/surrogate.py` (L193–204) divides layer metal resistance by `len(rects_k) * 0.25`, artificially lowering $R_s$ to $0.015\,\Omega$ in multi-segment MSTs (4× below a solid 3-layer copper sheet).
   - `Q @ 5 GHz` omits dielectric loss ($\tan\delta$), silicon substrate loss ($R_{\text{sub}}$), skin/proximity effects, and series inductance ($L_s$ / SRF), yielding unphysical $Q > 10^5$ at 5 GHz.
   - Zero `openEMS` or `DeviceCAD` full-wave EM results are reported—only dry-run script generation exists—yet `table1_literature.tex` lists `DRC + EM` and `ICAS.tex` / `fig1_framework` imply full-wave EM signoff.

3. **Data Grounding & Cross-Artifact Drift:**
   - **Counts:** `ICAS.tex` states `82` DRC-clean 3L designs and `31` Pareto-optimal designs, whereas `momcap_data.json["pareto"]` (plotted in Fig. 4) has `94` DRC-clean 3L designs (`41` Pareto-optimal: `34` AI + `7` baseline), and `outputs/db/catalog.jsonl` has `88` rows (`85` DRC-clean, `82` unique).
   - **`Design #6 (Aligned-Z Spiral)`:** `table2_benchmark.tex` and `ICAS.tex` report `0.261 / 0.784 / 0.396 / 117,474 / 14.7`, whereas `catalog.jsonl`, `momcap_data.json`, and `fig6_coupling_breakdown.pdf` have `0.182 / 0.545 / 0.273 / 130,608 / 12.3`.
   - **`Fig. 5` Caption:** Captioned as `1L to 3L` scaling, whereas `fig5_per_layer_and_ctotal.pdf` plots **Footprint Width (10–100 µm)**.
   - **Baseline `Table II` vs. `Fig. 6`:** Multiple baselines (`Mortise-Tenon`, `Woven Mesh`, `Dual Spiral`, `Fractal Tree`, `Cross Fractal`, `Peano`) differ between `Table II` (small unit-cell footprint) and `Fig. 6` (`20×20 µm` scaling).
   - **Website (`websites/`):** `index.html` states `"Aligned combs derive 81–87% from lateral flux"` (actual `80.9–82.4%`), `"All (32 / 82 @ 20µm)"` omits `26` at `35/50/100 µm`, `app.js` omits `35 µm` in `sizes`, and `hilbert_aligned` at `20 µm` in `momcap_data.json["scaling"]` has a stale `R_s` / `Q` (`168,609` vs. `510`).

4. **Manuscript Structure, LaTeX Template & Claim Calibration:**
   - `table1_literature.tex` (`\label{tab:literature}`) is **never `\input`ted or cited** in `ICAS.tex`.
   - `ieeeoj.cls` identifies itself as `IEEEphot` (2009/06/23), `\authorrefmark` is deprecated (`\IEEEauthorrefmark`), and `ICAS.log` has 11 `Overfull \vbox` and 16 `Underfull \hbox` warnings.
   - Several claims (`technology-agnostic`, `matching`, `closed-loop feedback` in `ablation.py`, `allow_novel_only=False` dead gate, `zero performance loss`, and citations `dalbem2011impact` / `esa2010miniaturized`) need strict calibration to match the actual implementation.

---

## Unified Action Checklist (Round 1)

*Items marked `[DEFERRED-FIG2/3]` are noted for your upcoming Pareto-fill & Fig. 2/3 regeneration; all other items are actionable now.*

### Blockers & Major Fixes
- [ ] **[BLOCKER][R1,R2,R3,R4]** **Standardize Evaluation at Uniform Footprint ($20\times 20\,\mu\text{m}$):** Recompute/extract all `Table II` and `Fig. 4` metrics at a uniform $20\times 20\,\mu\text{m}$ footprint (or add explicit `Footprint (µm²)` and `C_total (fF)` columns and clearly separate unit-cell vs. $20\times 20\,\mu\text{m}$ scaling), fixing the `S-Interlock` vs. `Woven Mesh` and `+51%/+97%` claims.
- [ ] **[BLOCKER][R1,R2]** **Fix `R_s` & Surrogate Physics Caveats:** Fix or replace the `len(rects_k) * 0.25` resistance artifact in `src/momcap/surrogate.py` (or, if keeping the analytical surrogate for Round 1, document its exact lumped formulation, add substrate/dielectric loss caveats, and verify `hilbert_aligned` scaling in `momcap_data.json`).
- [ ] **[BLOCKER][R1,R3,R5]** **Calibrate EM Verification & Agentic Claims:** Change `table1_literature.tex` `Verification` from `DRC + EM` to `DRC + Analytical Surrogate (EM-ready export)` (unless actual `openEMS` results are run and reported), soften `technology-agnostic`, `matching`, `zero performance loss`, and `closed-loop` claims to match `src/momcap/` (`stackup.py`, `database.py`, `ablation.py`).
- [ ] **[MAJOR][R4,R5]** **Integrate `Table I` & Stackup Parameters:** `\input{tables/table1_literature.tex}` in Section II of `ICAS.tex` and add a complete stackup parameter list/table (`z_bottom`, `thickness`, `rho`, `ild_thickness`, `VIA1`/`VIA2` rules, `eps_r`).
- [ ] **[MAJOR][R4,R5]** **Reconcile All Numbers (`Design #6`, Counts, Breakdowns, Fig. 5 Caption):** Fix `Design #6` (`0.182 / 0.545 / 0.273 / 130,608 / 12.3`), reconcile `82/31` vs. `94/41` counts, fix `Fig. 5` caption (`Footprint Width 10–100 µm`, not `1L to 3L`), and align `Table II` with `Fig. 6`.
- [ ] **[MAJOR][R2]** **Harden `src/momcap/drc.py`:** Enforce fixed-via upper size bounds, validate `"shield"` connectivity and `Port` placement, and document BEOL rule scope.
- [ ] **[MAJOR][R3]** **Fix Literature Citations:** Replace/remove misattributed `dalbem2011impact` and `esa2010miniaturized`, add `elshurafa2012rf` to Table I, and align Fig. 2(g) (`samavati1998fractal` vs. `omran2016matching`) and Table II `Peano` (`gimeno2009hilbert`) citations.
- [ ] **[MAJOR][R4]** **Sync Website (`websites/`):** Fix `81–87%` $\rightarrow$ `80.9–82.4%`, add `35 µm` in `app.js`, fix `hilbert_aligned` scaling `Q`/`R_s` in `momcap_data.json`, and sync counts with the paper.
- [ ] **[MINOR][R5]** **Fix LaTeX Warnings & Notation:** Replace `\authorrefmark` with `\IEEEauthorrefmark`, resolve `Overfull \vbox` / `Underfull \hbox` warnings, unify `Density/L` (`fF/µm²/L`), `C_total/C_sub`, `Q @ 5 GHz`, `Aligned-Z`, and complete all figure/table captions.
- [ ] **[DEFERRED-FIG2/3]** Regenerate `fig2_prior_art.png` and `fig3_ai_gallery.png` after generating additional Pareto-optimal capacitor structures, ensuring all `Design #1–#12` labels and ranges match `Table II` and `Fig. 4`.

---

## Reviewer 1 — RF/Analog IC & Passive Device Physicist
**Verdict:** Major Revision

### Major Concerns
1. **Unphysical Series Resistance Model ($R_s$) (`src/momcap/surrogate.py:189–212`):** `n_branches = max(1.0, len(rects_k) * 0.25)` treats every `Rect` primitive on layer $k$ as an independent parallel branch, artificially dividing $R_{\text{metal}}$ by `len(rects_k) * 0.25`. For `freepdk45_m1_m3` ($R_{\square,\text{M1}} = 0.192\,\Omega/\square$, $R_{\square,\text{M2/M3}} = 0.171\,\Omega/\square$, 3-layer parallel $R_{\square,\text{eff}} \approx 0.059\,\Omega/\square$), `Table II` reports $R_s = 0.015\,\Omega$ for `Saddle 7-Column Tight-Rail` and `Moiré 6-Column Tight`—~4× lower than a solid 100%-filled 3-layer copper sheet. Via resistance (`surrogate.py:206–211`) also assumes equal current sharing without current-crowding penalties.
2. **Unphysical $Q@5\text{GHz} > 100{,}000$ & Apples-to-Oranges Comparison (`table2_benchmark.tex`, `ICAS.tex` L37, 74, 110, 132, 158):** `Aligned-Z 4x4 Bar` has $R_s = 0.897\,\Omega$ (higher than `Native-Pitch Comb` at $0.332\,\Omega$ and `Design #1` at $0.048\,\Omega$). Its $Q = 321{,}569$ comes purely from $C_{\text{total}} = 0.11\,\text{fF}$ ($0.58\,\mu\text{m}^2$) vs. $963.92\,\text{fF}$ ($400\,\mu\text{m}^2$) for `Design #1`—an $8{,}763\times$ capacitance disparity hidden by omitting Footprint and $C_{\text{total}}$ from `Table II`. Moreover, `surrogate.py:45–49` omits $\tan\delta$, substrate loss ($R_{\text{sub}}$), skin/proximity effects, and $L_s$/SRF.
3. **Unscreened $C_{\text{lat}}$ & Heuristic $C_{\text{sub}}$ (`surrogate.py:74–187`):** `C_lat` sums all `(+, -)` pairs within `cutoff = 8.0 * max(s_min, t)` ($\approx 1.12\,\mu\text{m}$) without checking for intervening metal shielding, and includes undisclosed via-to-via capacitance (`L151–178`). `C_sub` sums both `+` and `-` areas weighted by `1/(k+1)` regardless of actual lower-layer overlap.
4. **Overclaimed EM Verification (`ICAS.tex` L52, 74, 94, 110; `table1_literature.tex` L25):** Zero `openEMS` or `DeviceCAD` simulations were executed (`openems_backend.py` also defaults to `include_substrate=False` and `mesh_res_um=0.05`).

### Minor Concerns
- Missing `Footprint (µm²)` and `C_total (fF)` columns in `Table II`.
- Empirical fringing prefactors (`0.5*(2/pi)`, `0.25`, `0.35/pi`) in `surrogate.py` lack field-solver calibration.
- `openems_backend.py:182` assumes vertically aligned `+`/`-` ports along `z`.

---

## Reviewer 2 — Nanometer CMOS BEOL & DRC/Layout Engineer
**Verdict:** Major Revision

### Major Concerns
1. **Missing Stackup Parameters in `ICAS.tex` (`stackup.py:178–244`):** `ICAS.tex:91` omits metal heights (`z_bottom_um`: 0.40, 0.65, 0.91), thicknesses (`0.13`, `0.14`, `0.14 µm`), resistivities (`2.5e-8`, `2.4e-8 Ω·m`), `ild_thickness_um = 0.12 µm`, and `VIA1`/`VIA2` geometry/resistance (`0.065`/`0.070 µm`, spacing `0.075`/`0.080 µm`, enclosure `0.015 µm`, $R_{\text{via}} = 2.5/2.2\,\Omega$). Also, `surrogate.py:187` uses `eps_r_ild=2.5` for M1-to-substrate `c_sub` instead of PMD $\text{SiO}_2$ ($\varepsilon_r \approx 3.9\text{--}4.2$).
2. **Misleading $Q@5\text{GHz}$ Across Unmatched Footprints (`table2_benchmark.tex`):** Comparing `0.11 fF` (`0.58 µm²`) against `958+ fF` (`400 µm²`) without footprint/capacitance normalization invalidates $Q$ comparisons.
3. **Geometric DRC Loopholes (`src/momcap/drc.py`):**
   - `VIA_SIZE` (`L127–135`) checks `min(w, h)` lower bound only—oversized via walls pass.
   - `VIA_ENCLOSURE` (`L136–162`) and `MIN_WIDTH` (`L60–108`) check unmerged `Rect`s instead of Boolean unions, and omit asymmetric line-end enclosure, `MIN_AREA`, `EOL`/`PRL` spacing, CMP `METAL_DENSITY`, and `ANTENNA` rules.
   - `_count_connected_components` (`L176–257`) checks `"+"` and `"-"` only, ignoring `"shield"` islands and `layout.ports` placement.
4. **"Technology-Agnostic" Overstated (`stackup.py:73–74`, `declarative.py`):** `StackupConfig` restricts `1 <= len(layers) <= 3`, and `declarative.py` hardcodes `0.065` (`L314`), `0.005` (`L691, 1373`), `0.02` (`L718, 1415`), `0.24` (`L1366`), and `0.25` (`L1417`).
5. **Unsubstantiated Matching Claim (`ICAS.tex` L37, 63):** Zero mismatch, Pelgrom, or CD-variation modeling exists in `src/momcap/`, and 74% lateral sidewall coupling at $w_{\min}/s_{\min}$ maximizes LER/CD sensitivity.

---

## Reviewer 3 — Agentic EDA & Multi-Objective Optimization Specialist
**Verdict:** Major Revision

### Major Concerns
1. **Discrepancy Between Described Closed-Loop Pipeline & Code (`optimize.py`, `database.py`, `ablation.py`):**
   - `ablation.py` (`run_ablation_experiment`) generates candidates via `random.Random(seed)` with zero feedback from `TopologyDatabase` rejection diagnostics.
   - `TopologyDatabase.evaluate_and_record` (`database.py:189`) sets `allow_novel_only=False` by default, making `NOVEL_REGIME` (`L220–222`) unreachable (and `ablation.py` passes `novelty_threshold=0.10` vs. `0.12` in `ICAS.tex:112`).
   - `min_density_per_layer` (default `0.5`) is enforced unconditionally (`L207, 214–216`), which would block all ultra-high-$Q$ cells unless overridden.
   - `objective_vector` (`L100–106`) clips `density/L` at `0.8` (clipping Design #1 at `0.8033` to `1.0`).
2. **Unfair Footprint-Mismatched Baselines (`table2_benchmark.tex`, `momcap_data.json`):**
   - Baselines are evaluated at `1.01–18.82 µm²`, while peak-density MSTs are at `400 µm²`. At equal $20\times 20\,\mu\text{m}$ (`scaling`), `native_pitch_comb` is `1.713 fF/µm²` and `fingers_alternating` is `1.678 fF/µm²`—so Design #1 (`2.410`) is **+40.7%** and **+43.6%** higher (not +51% / +97%).
   - `ICAS.tex:158` claims `Design #5 (S-Interlock)` achieves *"2.1x higher Q than Woven Mesh at identical 0.453 fF/µm²/L density"*, yet `S-Interlock` (`1.64 µm²`, $R_s = 0.204\,\Omega$) has **4.0× higher $R_s$** than `Woven Mesh` (`13.60 µm²`, $R_s = 0.051\,\Omega$).
   - `sa_voxel_q_factor` (`is_ai=False, is_pareto=True`, $Q = 423{,}812$) is omitted from `Table II` and unlabeled in `Fig. 4`.
3. **Literature Positioning (`ICAS.tex` Sec. II, `table1_literature.tex`):**
   - "First" claims lack comparison against AI/RL/LLM/Bayesian analog-passive EDA works.
   - `table1_literature.tex:25` claims `DRC + EM` without executed EM results.
   - `dalbem2011impact` (digital standard-cell lithography) and `esa2010miniaturized` (microwave Koch hairpin filter) are misattributed; `elshurafa2012rf` (Table II L19) is missing from Table I.
4. **"Iso-Pareto IP Diversity / Watermarking" Anecdotal (`ICAS.tex` L160):** `S-Interlock` vs. `Aligned-Z 12x12 Comb` differs by 2.8× in area (`1.64` vs. `4.55 µm²`) and 11% in $Q$; `Moiré 6-Col` vs. `Chebyshev 5-Col` differs by 8.3% in $Q$. Neither `ablation.py` diversity curves nor `compute_topology_signature` distances are reported.

---

## Reviewer 4 — Data Grounding & Cross-Artifact Consistency Auditor
**Verdict:** Major Revision

### Exact Discrepancies Found
1. **Counts (`ICAS.tex` vs. `momcap_data.json` vs. `catalog.jsonl`):**
   - `ICAS.tex` (L37, 87, 163): `82` DRC-clean 3L designs, `31` Pareto-optimal.
   - `momcap_data.json["pareto"]` (plotted in Fig. 4): `94` DRC-clean 3L designs (`56` AI + `38` Baseline), `41` Pareto-optimal (`34` AI + `7` Baseline).
   - `outputs/db/catalog.jsonl`: `88` rows (`85` DRC-clean, `82` unique topologies).
   - `pytest`: `102` tests (**exact match**).
2. **`Design #6 (Aligned-Z Spiral)` (`table2_benchmark.tex:28`, `ICAS.tex:158`):**
   - Manuscript/Table II: `0.261 | 0.784 | 0.396 | 117,474 | 14.7 | 71/0/29`
   - Ground truth (`catalog.jsonl`, `momcap_data.json`, `fig6_coupling_breakdown.pdf`): `0.182 | 0.545 | 0.273 | 130,608 | 12.3 | 71/0/29`.
3. **Coupling Breakdown `%` (`table2_benchmark.tex` vs. `momcap_data.json["scaling"]@20µm` / Fig. 6):**
   - `Native-Pitch Comb`: `74/11/15` (Table II) vs. `76.8/6.7/16.5` (`77/7/16` or `77/7/17`).
   - `Woven Mesh`: `72/3/25` vs. `72.0/2.5/25.5` (`72/2/26`).
   - `Design #1`: `74/8/19` (sums to 101%) vs. `73.8/7.7/18.5` (`74/8/18`).
4. **Corrupted `hilbert_aligned` @ 20 µm in `momcap_data.json["scaling"]`:** `c_total_ff = 187.08 fF`, `r_series_ohm = 0.3336`, `q_5ghz = 168,609.4` (copied from `0.566 fF` unit cell; true $Q$ at `187.08 fF` and `0.3336 Ω` is `510.0`—a 330× discrepancy).
5. **Website (`websites/`):**
   - `index.html:257`: `"81–87%"` vs. actual `80.9–82.4%`.
   - `index.html:271`: `"All (32 / 82 @ 20µm)"` omits `26` at `35/50/100 µm`.
   - `app.js:604`: `sizes = [10, 20, 50, 100]` omits `35 µm`.
   - `app.js:671–679`: `keyTopos` has `22` entries vs. `26` in `generate_fig6_breakdown.py`.
6. **Bibliography (`reference.bib`):** All 33 `\cite{}` keys resolve cleanly (0 missing, 0 unused). Minor mismatches: Fig. 2(g) cites `samavati1998fractal` for woven mesh vs. `omran2016matching` in Table II; Table II `Peano` cites `gimeno2009hilbert`.

---

## Reviewer 5 — IEEE OJ-CAS / ICAS Editor & Presentation Reviewer
**Verdict:** Major Revision

### Key Findings
1. **LaTeX Template & Build Warnings (`ICAS.log`):** `ieeeoj.cls` provides `IEEEphot` (8.25in × 10.75in); `\authorrefmark` is deprecated (`\IEEEauthorrefmark`); 11 `Overfull \vbox` and 16 `Underfull \hbox` warnings.
2. **Omitted `Table I`:** `tables/table1_literature.tex` is never `\input`ted or cited in `ICAS.tex`.
3. **Fig. 5 Caption Mismatch (`ICAS.tex:143`):** Captioned as `1L to 3L` scaling, whereas `fig5_per_layer_and_ctotal.pdf` plots **Footprint Width (10–100 µm)**.
4. **Fig. 1 Labels:** Lists `100 Audited AI Topologies`, `29+ Standardized Baselines`, `FreePDK45 M1-M3`, and raw code IDs (`decl_cross_lattice_3L`, `decl_chebyshev_2col_3L / kaust_woven`, `decl_chebyshev_spiral_3L`).
5. **Notation & Captions:** Unify `Density/L` (`fF/µm²/L`), `C_total/C_sub`, `Q @ 5 GHz`, `Aligned-Z`; add footprint, stackup, frequency, and analytical surrogate attribution to all captions.

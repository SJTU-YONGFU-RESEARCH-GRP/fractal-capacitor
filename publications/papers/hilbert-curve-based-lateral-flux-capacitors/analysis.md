# Hilbert Curve Based Lateral Flux Capacitors

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | C. Gimeno, S. Celma, B. Calvo, and J. Revuelto |
| Affiliations | Group of Electronic Design (GDE-I3A), University of Zaragoza, Spain |
| Venue | Proceedings of the 2009 Spanish Conference on Electron Devices (CDE) |
| Venue type | conference |
| Year | 2009 |
| Volume / issue / pages | pp. 219–222 (ISBN 978-1-4244-2839-7/09) |
| Paper DOI | Not reported in PDF |
| arXiv | Not applicable |
| URL | Not reported in PDF |
| Keywords | Not reported in PDF |
| Open access | No (IEEE Xplore) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Standard digital CMOS metal-to-metal parallel-plate capacitors suffer from low capacitance density due to thick interlevel dielectrics that do not scale as fast as lateral metal spacing.
- The authors propose a quasifractal lateral-flux metal-to-metal capacitor based on the space-filling Hilbert curve, implemented in a single metal layer (Metal 5) with a 2-D common-centroid layout and dummy surround.
- Analyzing the Hilbert curve perimeter-to-area ratio versus fractal order shows that orders 3–4 offer the optimal trade-off between capacitance density and layout complexity.
- In 3-D field-solver simulations of a 180-nm 6-metal 1-poly CMOS process (280 nm width/spacing, 580 nm Metal 5 thickness), the Hilbert capacitor achieves `0.4043 fF/um^2`, outperforming a Metal 5–Metal 6 parallel-plate MIM capacitor (`0.0521 fF/um^2`, ~7.76x) and a Metal 5 interdigitated capacitor (`0.2038 fF/um^2`, ~1.98x), while achieving `5.2 ohm` series resistance and `3.1 GHz` self-resonant frequency.
- Test structures with 150-um pitch GSG RF pads and an open de-embedding dummy were laid out for on-wafer probing, though silicon measurement results are deferred to future work.

## Problem statement

Integrated capacitors are essential passive components in mixed-signal and RF ICs (decoupling, biasing, data converters, sample-and-hold circuits, switched-capacitor filters, RF oscillators, and mixers), often occupying a large fraction of die area while simultaneously requiring good voltage linearity, tight tolerances, good matching, high reliability, and high quality factor. In pure digital CMOS processes, metal-to-metal parallel-plate capacitors provide good linearity, high Q, and low temperature sensitivity, but they exhibit low capacitance density because interlevel oxide thickness remains relatively large and scales slowly (to limit vertical crosstalk between digital routing layers). Consequently, conventional vertical-flux parallel-plate capacitors consume excessive chip area and suffer from significant bottom-plate parasitic capacitance to the substrate.

## Motivation

As CMOS technology scales into deep submicron nodes, minimum lateral metal spacing shrinks aggressively while metal thickness and interlevel vertical spacing remain relatively constant. Exploiting lateral electric flux between adjacent metal lines on the same layer therefore yields capacitance density that improves with process scaling. Lateral-flux structures also reduce bottom-plate parasitic capacitance (both via smaller footprint and because bottom-plate field lines terminate on adjacent plates rather than the substrate) and benefit from tighter, more repeatable lithographic control of lateral dimensions compared to vertical oxide thickness, promising an order-of-magnitude better matching than vertical parallel-plate structures [2].

## Prior art

- **Metal-to-metal / MIM capacitors [1]:** Good linearity, high Q, and low temperature drift in digital CMOS, but limited by thick interlevel dielectrics when relying solely on vertical flux.
- **Vertical Parallel Plate (VPP) / interdigitated lateral-flux capacitors [2], [6]:** Use lateral fields (optionally combined with multiple stacked metal layers via vias or cross-coupled vertical+lateral fields) to improve density and achieve ~10x better wafer-level matching than standard parallel-plate capacitors.
- **Fractal capacitors [3], [4], [5]:** Samavati et al. [3] introduced iteratively constructed quasifractal geometries with high perimeter-to-area ratio (limited by lithography) to boost lateral-flux capacitance density and exploit cross-coupled multi-metal vertical+horizontal fields.
- **Analog design in digital CMOS [7]:** Schmid's ISCAS 2007 tutorial highlighted Hilbert-curve-based concepts for analog passives in digital CMOS.

This work adopts the Hilbert space-filling curve [7] as an iteratively generated quasifractal geometry and benchmarks it directly against conventional parallel-plate and interdigitated capacitors in a 180-nm CMOS process.

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: Quasifractal Hilbert-curve lateral-flux metal-to-metal capacitor layout and 3-D EM comparison in 180-nm CMOS.

## Method / approach

The proposed capacitor uses a **Hilbert space-filling curve** constructed iteratively:

1. A unit square is divided into four identical sub-squares and their centers are connected (order 1, Fig. 4).
2. Each sub-square is recursively subdivided into four identical squares and connected via the Hilbert pattern (order 2, order 3, etc.).
3. Because lithography sets a minimum feature size, the layout is a **quasifractal** of finite order. Plotting the normalized perimeter-to-area ratio versus Hilbert order (Fig. 5) shows rapid growth from order 1 (~1.25) to order 2 (~1.56) and order 3 (~1.64), saturating near ~1.67 above order 4. Thus, **order 3–4** is selected as the optimal capacitance-density vs. complexity trade-off.

For fair comparison in 180-nm 6M1P CMOS, three test structures are designed:

- **MIM (Metal 5–Metal 6 parallel-plate):** 100 um x 100 um two-port vertical-field structure (Metal 6 top plate, Metal 5 bottom plate).
- **Interdigitated Capacitor (IC):** Single-layer Metal 5 (580 nm thick), 2-D common-centroid arrangement surrounded by dummy structures for matching, minimum metal width = 280 nm, minimum lateral spacing = 280 nm.
- **Hilbert Capacitor (HC):** Single-layer Metal 5 (580 nm thick), 2-D common-centroid arrangement surrounded by dummies, minimum metal width = 280 nm, minimum lateral spacing = 280 nm.

All structures are wired to 150-um pitch Ground-Signal-Ground (GSG) RF pads [8] alongside an open de-embedding structure for on-wafer S-parameter/capacitance extraction.

## Experimental setup

- **Process node:** 180-nm 6-metal 1-poly standard digital CMOS process.
- **Geometry parameters:** Metal 5 thickness = 580 nm; minimum metal width = 280 nm; minimum lateral spacing = 280 nm (for IC and HC); MIM cell size = 100 um x 100 um (Metal 5–Metal 6).
- **Simulation environment:** Special-purpose 3-D field solver (specific tool name not reported).
- **Measurement preparation (fabricated/laid out, not yet measured):** 150-um pitch GSG RF probe pads [8] + open calibration de-embedding structure.

## Results summary

From 3-D field-solver simulations in 180-nm CMOS:

- **Capacitance density:**
  - MIM (M5–M6 parallel-plate): `0.0521 fF/um^2`
  - Interdigitated (M5 single-layer): `0.2038 fF/um^2` (3.91x MIM)
  - Hilbert (M5 single-layer): `0.4043 fF/um^2` (7.76x MIM, 1.98x IC)
- **Parasitics and RF performance (Hilbert cell, Fig. 8):** Series resistance `Rs = 5.2 ohm`, self-resonant frequency `SRF = 3.1 GHz` (reported as lower Rs and higher SRF than the baselines, though exact Rs/SRF values for MIM and IC are not tabulated).
- **Multi-layer potential:** The authors note density can be increased further by stacking multiple metal layers to combine lateral and vertical electric fields.

## Contributions

- Proposed a quasifractal lateral-flux metal-to-metal capacitor topology based on the Hilbert space-filling curve, compatible with standard digital CMOS processes.
- Analyzed the perimeter-to-area ratio of the Hilbert curve across fractal orders, identifying order 3–4 as the optimal density-complexity trade-off.
- Designed and 3-D field-solver benchmarked three 180-nm CMOS test structures (M5–M6 MIM, M5 interdigitated, M5 Hilbert) using common-centroid + dummy layouts.
- Laid out GSG RF probe structures and an open de-embedding pattern for future on-wafer experimental characterization.

## Innovations

- Applying the Hilbert space-filling curve geometry to a single-metal-layer, 2-D common-centroid lateral-flux capacitor with dummy surround, achieving nearly 2x the capacitance density of a minimum-pitch interdigitated capacitor (`0.4043` vs. `0.2038 fF/um^2`) at the same 280 nm width/spacing.
- *Analysis:* Quantifying the diminishing returns of Hilbert fractal order via perimeter-to-area saturation (~1.64 at order 3, ~1.67 asymptote), providing a practical design rule (order 3–4) before routing/resistance overhead dominates.

## Limitations and future work

- **No silicon measurements yet:** Only 3-D field-solver simulation results and chip layouts (with GSG pads and open de-embedding) are presented; on-wafer experimental characterization is left for future work.
- **Single-metal implementation:** The simulated Hilbert test cell uses only Metal 5 (purely lateral flux), leaving multi-metal vertical+lateral stacking unquantified in the benchmark.
- **Matching unverified:** Capacitor mismatch across dies/wafers is not yet evaluated; the authors state matching analysis will follow experimental characterization to validate suitability for precision analog circuits.

## Research opportunity

1. **Gap from prior art:** Earlier fractal capacitors [3] demonstrated multi-metal lateral+vertical concepts, while VPP/interdigitated designs [2] established matching advantages, but systematic comparisons of space-filling curve families (e.g., Hilbert vs. Peano vs. Moore) under identical DRC rules and common-centroid layouts remained sparse.
2. **Gap from this paper:** The paper reports 3-D EM simulation of a single-metal (M5) Hilbert cell (`0.4043 fF/um^2`, `5.2 ohm`, `3.1 GHz` SRF) without silicon measurements, without exact baseline Rs/SRF/Q numbers for MIM and IC, and without multi-metal stacked Hilbert results or mismatch statistics.
3. **Concrete opportunities:**
   - *Analysis:* Extend the single-layer Metal 5 Hilbert cell to a multi-metal (e.g., M2–M6) alternating-polarity or via-stitched Hilbert stack in modern FinFET/28-nm/180-nm PDKs to quantify the combined lateral+vertical density gain.
   - *Analysis:* Measure fabricated GSG Hilbert test structures with open/short de-embedding to extract Q-factor, SRF, voltage linearity (VCC), and Pelgrom mismatch coefficients (`A_C`) across wafers.
   - *Analysis:* Compare Hilbert-curve order 3–4 against other space-filling curves (Peano, Sierpinski, Koch-like fractal) for series resistance vs. perimeter density trade-offs at GHz frequencies.

## Pros and cons

### Pros

- Clear, fair apples-to-apples 3-D EM comparison in 180-nm CMOS using identical 280 nm width/spacing, Metal 5 thickness (580 nm), common-centroid arrangement, and dummy surround for both IC and HC.
- Nearly 2x capacitance density improvement over an interdigitated capacitor (`0.4043` vs. `0.2038 fF/um^2`) and ~7.8x over M5–M6 MIM (`0.0521 fF/um^2`), with concrete `Rs = 5.2 ohm` and `SRF = 3.1 GHz` metrics.
- Practical fractal-order trade-off analysis (Fig. 5) showing order 3–4 captures almost all perimeter-to-area benefit.

### Cons

- *Analysis:* No measured silicon data yet—all reported performance numbers come from an unnamed 3-D field solver, despite GSG pads being laid out.
- *Analysis:* Incomplete baseline reporting: `Rs` and `SRF` are given only for the Hilbert capacitor (`5.2 ohm`, `3.1 GHz`), not for the MIM or IC baselines, and `Q(f)` and bottom-plate parasitic capacitance (`C_par / C_total`) are not quantified.
- *Analysis:* The vertical axis of Fig. 5 (`perimeter/area` from 1.2 to 1.7) lacks units/normalization definition in the text, making exact analytical reproduction ambiguous.

## Benchmarks and tables

*No formal `TABLE` captions appear in the paper. Below is the structured comparison extracted from Section III text (p. 221).*

| Structure | Metal Layers | Width / Spacing | Thickness | Capacitance Density (`fF/um^2`) | Series Resistance (`ohm`) | Self-Resonant Freq (`GHz`) |
|-----------|--------------|-----------------|-----------|-------------------------------|-------------------------|--------------------------|
| MIM (parallel-plate, 100 um x 100 um) | M5–M6 | N/A | N/A | 0.0521 | Not reported | Not reported |
| Interdigitated (IC) | M5 (1 layer) | 280 nm / 280 nm | 580 nm | 0.2038 | Not reported | Not reported |
| Hilbert (HC) | M5 (1 layer) | 280 nm / 280 nm | 580 nm | 0.4043 | 5.2 | 3.1 |

## Figures

### Figure 1: (a) Lateral flux capacitance density improvement with technology scaling and (b) Bottom-plate parasitic capacitance reduction

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Conceptual illustration showing (a) denser lateral field lines as metal spacing shrinks with scaling and (b) reduced substrate parasitic flux because bottom-plate field lines terminate on adjacent plates.*

### Figure 2: Interdigitated capacitor: (a) simple one-metal structure using lateral flux and (b) two metal structure exploiting both lateral and vertical flux to increase capacitance per unit area

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Baseline interdigitated topologies using (a) single-layer lateral flux and (b) dual-layer cross-coupled lateral + vertical flux.*

### Figure 3: Example of fractal capacitor [3]

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Prior-art fractal capacitor geometry reproduced from Samavati et al. [3] to motivate high perimeter-to-area quasifractal layouts.*

### Figure 4: Quasifractal geometry based on Hilbert curves

![Figure 4](./figures/figure_04.png)

*Page 2. Interpretation: Recursive generation of the Hilbert space-filling curve for order 1, order 2, and order 3 within a unit square.*

### Figure 5: Perimeter-Area ratio of Hilbert structure

![Figure 5](./figures/figure_05.png)

*Page 2. Interpretation: Normalized perimeter-to-area ratio versus Hilbert order (1 to 7), showing rapid gain through order 3–4 and saturation near ~1.67.*

### Figure 6: Metal 5-Metal 6 MIM capacitor

![Figure 6](./figures/figure_06.png)

*Page 3. Interpretation: Reference 100 um x 100 um Metal 5–Metal 6 parallel-plate MIM capacitor layout.*

### Figure 7: Metal 5 interdigitated capacitor: (a) full structure and (b) detailed layout

![Figure 7](./figures/figure_07.png)

*Page 3. Interpretation: Reference Metal 5 interdigitated capacitor in a 2-D common-centroid array with dummy surround, showing (a) full cell and (b) zoomed Plate 1 / Plate 2 fingers.*

### Figure 8: Metal 5 Hilbert capacitor: (a) full structure and (b) detailed layout

![Figure 8](./figures/figure_08.png)

*Page 3. Interpretation: Proposed Metal 5 Hilbert capacitor in a 2-D common-centroid array with dummy surround, showing (a) full cell and (b) zoomed Plate 1 / Plate 2 quasifractal routing.*

### Figure 9: Part of chip layout: (a) GSG Hilbert capacitor and (b) Open de-embedding structure

![Figure 9](./figures/figure_09.png)

*Page 4. Interpretation: Test-chip RF probing layout showing (a) the Hilbert capacitor connected to 150-um pitch GSG pads and (b) the matching open calibration structure for parasitic de-embedding.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. C. Hwei Ng, C.-S. Ho, S.-F. Sanford Chu, and S.-C. Sun, "MIM Capacitor Integration for Mixed-Signal/RF Applications," *IEEE Trans. on Electron Devices*, vol. 52, no. 7, pp. 1399–1409, July 2005. DOI: [10.1109/ted.2005.850642](https://doi.org/10.1109/ted.2005.850642) — `[resolved]`
2. R. Aparicio and A. Hajimiri, "Capacity Limits and Matching Properties of Integrated Capacitors," *IEEE J. Solid-State Circuits*, vol. 37, no. 3, pp. 384–393, March 2002. DOI: not found — `[unresolved]`
3. H. Samavati, A. Hajimiri, A. R. Shahani, G. N. Nasserbakht, and T. H. Lee, "Fractal Capacitors," *IEEE J. Solid-State Circuits*, vol. 33, no. 12, pp. 2035–2041, Dec. 1998. DOI: [10.1109/4.735545](https://doi.org/10.1109/4.735545) — `[resolved]`
4. T. H. Lee and S. S. Wong, "CMOS RF Integrated Circuits at 5 GHz and beyond," *Proc. IEEE*, vol. 48, pp. 1560–1570, Oct. 2000. DOI: [10.1109/5.888995](https://doi.org/10.1109/5.888995) — `[resolved]`
5. K. J. Kuhn, S. Ahmed, P. Vandervoorn, A. Murthy, B. Obradovic, K. Raol, W.-K. Shih, I. Chao, I. Post, and S. Chambers, "Integration of Mixed-Signal Elements into a High-Performance Digital CMOS Process," *Intel Tech. J.*, vol. 6, no. 2, pp. 31–41, May 2002. DOI: not found — `[unresolved]`
6. J. H. Kim, J. O. Plouchart, N. Zamdmer, M. Sherony, L.-H. Lu, Y. Tan, M. Y. Yoon, K. A. Jenkins, M. Kumar, A. Ray, and L. Wagner, "3-Dimensional Vertical Parallel Plate Capacitors in an SOI CMOS Technology for Integrated RF Circuits," *Proc. Symp. VLSI Tech. Dig.*, pp. 29–32, June 2003. DOI: [10.1109/vlsic.2003.1221153](https://doi.org/10.1109/vlsic.2003.1221153) — `[resolved]`
7. H. Schmid, "Analog Circuit Design on Digital CMOS: Why it is difficult, and which ideas help," Tutorial, *ISCAS 2007*, New Orleans, May 2007. DOI: [10.1109/iscas.2007.378122](https://doi.org/10.1109/iscas.2007.378122) — `[resolved]`
8. "Layout Rules for GHz-probing," Application Note, Cascade Microtech, Inc. DOI: not found — `[unresolved]`

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (4 pages, 9 figure captions, 0 table captions).
- Pass 1: initial draft (UTF-8).

### Pass 2 audit log:

- Page 1: Checked title, 4 authors, University of Zaragoza affiliation, CDE 2009 venue/dates/page 219, abstract, Section I (Introduction), and Fig. 1 caption; captured `[paper.pdf](./paper.pdf)` link and Fig. 1 embed.
- Page 2: Checked Section II (Lateral Flux Integrated Capacitors), Section III start (180-nm 6M1P process, 100 um x 100 um M5–M6 MIM, M5 thickness 580 nm), and Figs. 2–5 captions; verified all 4 figure embeds on this page.
- Page 3: Checked Section III results (280 nm width/spacing, MIM `0.0521 fF/um^2`, IC `0.2038 fF/um^2`, HC `0.4043 fF/um^2`, Rs `5.2 ohm`, SRF `3.1 GHz`, 150-um GSG pads + open de-embedding), Section IV (Conclusion + future matching work), and Figs. 6–8 captions; verified all 3 figure embeds and synthesized comparison table.
- Page 4: Checked Fig. 9 caption (`(a) GSG Hilbert capacitor and (b) Open de-embedding structure`), Acknowledgment (MEC-FEDER, I3A, MICINN), and all 8 bibliography entries `[1]`–`[8]`.

### Pass 3 accuracy audit:

- Verified: All 4 author names and order (`C. Gimeno, S. Celma, B. Calvo, J. Revuelto`), University of Zaragoza affiliation, CDE 2009 venue (pp. 219–222), 180-nm 6M1P CMOS process, 580 nm Metal 5 thickness, 280 nm width/spacing, capacitance densities (`0.0521`, `0.2038`, `0.4043 fF/um^2`), `Rs = 5.2 ohm`, `SRF = 3.1 GHz`, and 150-um GSG pad pitch.
- Verified: Cleaned Fig. 2, Fig. 7, and Fig. 8 captions where `audit_manifest.json` had concatenated adjacent body prose (`layouts: a conventional parallel-pla...`, `layout arrangement fully surrounded...`, `improved by using more than one...`) to match the exact figure captions on pages 2–3.
- Verified: Reference [4] prints `vol. 48` in the source PDF (preserved verbatim).
- Corrected: Fig. 1 and Fig. 5 default heuristic clips (`z_page_inset`) were replaced with clean single-figure clips (`z_manual` for Fig. 1, `a_column_vector` for Fig. 5).

### Pass 3: Figure selection

Reviewed `figures/candidates/` against `audit_pages/page01_render.png`–`page04_render.png` and updated `figures_manifest.json` via `select_figure.py`:

- Fig. 1: `z_manual` — manual clip (`[308, 190, 568, 323]`) excluding title/author text present in `a_column_vector`.
- Fig. 2: `a_column_vector` — complete `(a)` and `(b)` panels above caption.
- Fig. 3: `c_column_raster` — clean raster of fractal capacitor without body text from `a_column_vector`.
- Fig. 4: `a_column_vector` — includes `order 1`, `order 2`, `order 3` labels below Hilbert curves.
- Fig. 5: `a_column_vector` — clean perimeter/area vs. order plot (replaced `z_page_inset` default).
- Fig. 6: `a_column_vector` — complete Metal 5–Metal 6 MIM layout including bottom terminal.
- Fig. 7: `a_column_vector` — includes both `(a)` full structure and `(b)` detailed layout.
- Fig. 8: `a_column_vector` — includes both `(a)` full structure and `(b)` detailed layout with `(b)` label.
- Fig. 9: `a_column_vector` — includes both `(a)` GSG Hilbert capacitor and `(b)` open de-embedding with labels.

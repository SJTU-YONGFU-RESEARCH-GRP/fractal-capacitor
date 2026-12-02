# A Highly Configurable and Extensible Spiral Capacitor Design for High Density or High Precision Applications

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Jiajie Huang, Lulu Wang, Yewangqing Lu, Ting Zhou, Zhiwen Gu, Mingyi Chen, Yongfu Li |
| Affiliations | Department of Micro-Nano Electronics and MoE Key Lab of Artificial Intelligence, Shanghai Jiao Tong University, China |
| Venue | 2021 IEEE International Symposium on Circuits and Systems (ISCAS) |
| Venue type | conference |
| Year | 2021 |
| Volume / issue / pages | pp. 1–5 (5 pages; no printed page numbers) |
| Paper DOI | [10.1109/ISCAS51556.2021.9401506](https://doi.org/10.1109/ISCAS51556.2021.9401506) |
| arXiv | Not reported |
| URL | https://ieeexplore.ieee.org/document/9401506 |
| Keywords | Capacitor, metal-oxide-metal capacitor, optical proximity correction, lithography simulation, parasitic capacitance, fractal capacitance |
| Open access | No (IEEE Xplore) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Standard foundry metal-oxide-metal (MOM) and fractal capacitors suffer from either limited configurability or severe lithography distortions (corner rounding, bridging, necking, line-end pullback) at advanced CMOS nodes, making pre-lithography parasitic extraction (PEX) inaccurate.
- The authors analyze area ($C_a$), fringe ($C_f$), and lateral ($C_l$) capacitance components and show via OPC + lithography simulation that straight line-to-line spacing changes uniformly (100 nm to ~90 nm), whereas 90-degree corner-to-corner diagonal spacing varies more widely (140 nm to 130–160 nm), with inner corners shrinking to ~134 nm.
- They propose a configurable and extensible spiral MOM capacitor parameterized by iteration counts ($i_1, i_2$) and group counts ($g_1, g_2$), which can be tuned either for maximum capacitance density (maximizing iterations) or minimum post-lithography variation (maximizing groups).
- Evaluated in a 55-nm CMOS process using Mentor Graphics nmOPC (`LITHO DENSEOPC` / `LITHO OPCVERIFY`) and PEX, the high-density spiral configuration (`Cap. L`, $i_1=13, g_1=1$) achieves 58.36 fF post-OPC (1.23x higher than a conventional interdigital MOM capacitor at 47.42 fF), while the high-precision configuration (`Cap. A`, $i_1=2, g_1=8, i_2=1, g_2=1$) achieves the lowest pre- vs. post-OPC variation (7.26% vs. 8.70% for interdigital).

## Problem statement

As CMOS process technology scales down and electronics applications diversify, standard foundry-provided metal-oxide-metal (MOM) capacitors no longer serve as a "one size fits all" solution. While fractal capacitors increase capacitance density by using space-filling curves to maximize periphery length and corner count, increasing the number of 90-degree corners introduces severe lithography distortions—such as corner rounding, bridging (shorts), pinching/necking (opens), and line-end pullback (opens)—which degrade yield and cause large discrepancies between pre-lithography layout parasitic extraction (PEX) and actual fabricated capacitance.

## Motivation

MOM capacitors have largely replaced metal-insulator-metal (MIM) capacitors in advanced CMOS processes because they reuse standard copper interconnect layers without requiring extra insulating dielectric masks, reducing fabrication cost and cycle time. However, to meet the conflicting demands of high-density energy/area-constrained circuits and high-precision analog/mixed-signal circuits (e.g., SAR ADCs), designers need a MOM capacitor topology that is both geometrically extensible and predictable after optical proximity correction (OPC) and lithography.

## Prior art

- **MIM vs. MOM capacitors ([1], [2], [23]):** MIM capacitors offer high Q-factor and low ESR but require an additional dielectric layer. Multi-layer MOM capacitors (parallel-stacked, sandwiched, cross-connected) exploit vertical and lateral electric fields, with lateral capacitance $C_l$ dominating as metal aspect ratios increase and via connections are used [1].
- **Fractal capacitors ([3]–[16], [22]):** Introduced by Samavati et al. [22] using space-filling curves to boost lateral periphery, and widely applied in microwave circuits, antennas, MEMS, and SAR ADCs ([16]). Their high corner density makes them vulnerable to nanolithography hotspots [24].
- **SAR ADC capacitive arrays ([16]–[21]):** Prior work on binary-weighted and split-capacitive-array DACs relies on matching and precision of unit capacitors, motivating low-variation MOM structures.

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: Configurable and extensible single-layer spiral MOM capacitor layout and post-OPC lithography/PEX evaluation in 55-nm CMOS.

## Method / approach

1. **Capacitance Decomposition:** Total MOM capacitance is decomposed into area capacitance ($C_a$, vertical overlap), fringe capacitance ($C_f$, non-overlapping conductors across layers), and lateral capacitance ($C_l$, side-by-side conductors on the same layer). Because $C_l$ dominates in high-aspect-ratio multi-layer stacks (parallel-stacked and cross-connected), the authors simplify the study to a single-layer MOM structure.
2. **Lithography Distortion Analysis:** Any orthogonal single-layer MOM layout consists of straight line segments and 90-degree corner segments. Post-OPC lithography simulations show:
   - Straight line-to-line spacing shrinks uniformly from 100 nm to ~90 nm (91–93 nm).
   - 90-degree corner-to-corner diagonal spacing varies from 140 nm to 130–160 nm: outer corners expand (e.g., 156–161 nm), while internal adjacent corners shrink to ~134–137 nm, increasing local lateral capacitance.
3. **Configurable & Extensible Spiral Topology:** Starting from a 1st-iteration spiral unit ($i_1=1, g=1$), the capacitor can be scaled in three ways:
   - **Increase iteration ($i_1, i_2$):** Adds concentric spiral turns, increasing internal adjacent corners and thus post-OPC capacitance density.
   - **Increase grouping ($g_1, g_2$):** Repeats smaller spiral groups side-by-side, minimizing corner-spacing variation and improving post-OPC capacitance precision.
   - **Extend distance:** Stretches the straight segment length ("Extensible Distance") to adjust aspect ratio and total capacitance.

## Experimental setup

- **Technology & Design Rules:** 55-nm CMOS physical design rules (Table I): minimum line width `ME1W <= 100` (100 nm), minimum line spacing `ME1S >= 100` (100 nm), minimum line-end spacing `ME2S >= 120` (120 nm).
- **Test Footprint:** Single-layer structures drawn at 100 nm line-width and 100 nm line-space (Fig. 6 caption specifies 10 um x 10 um; Section III text prints "100 um by 100 um", likely a typographical unit slip given ~45 fF single-layer capacitance).
- **Tools & Flow:** Mentor Graphics `nmOPC` platform using `LITHO DENSEOPC` (for OPC) and `LITHO OPCVERIFY` (for lithography contour generation and hotspot/DRC verification), followed by parasitic extraction (PEX) on both original drawn layouts and simulated post-OPC contours.
- **Baselines & Variants:** Conventional interdigital MOM capacitor vs. 12 proposed spiral configurations (`Cap. A` through `Cap. L`) spanning $(i_1, i_2, g_1, g_2)$ combinations.

## Results summary

- **Hotspot / DRC Verification:** With `ME2S >= 120` nm, neither the conventional interdigital capacitor nor any of the 12 proposed spiral capacitors exhibited lithography hotspots. Reducing line-end spacing from 120 nm to 100 nm produced lithography hotspots at internal corners (104 nm measured spacing in Fig. 7).
- **High-Density Configuration (`Cap. L`, $i_1=13, i_2=0, g_1=1, g_2=0$):** Achieves 45.73 fF pre-OPC and 58.36 fF post-OPC (+27.61% / +12.63 fF), which is **1.23x** the post-OPC capacitance density of the conventional interdigital capacitor (47.42 fF).
- **High-Precision Configuration (`Cap. A`, $i_1=2, i_2=1, g_1=8, g_2=1$):** Achieves 45.25 fF pre-OPC and 48.54 fF post-OPC, yielding the smallest pre- vs. post-OPC difference (**3.29 fF / 7.26%**) among all tested structures, outperforming the conventional interdigital capacitor (3.80 fF / 8.70%).
- **Trade-off Trend:** Increasing spiral iterations increases post-OPC capacitance gain (up to +27.61%), whereas increasing group count reduces post-OPC capacitance shift (down to +7.26%).

## Contributions

- Analytical study of area, fringe, and lateral capacitance sources in MOM capacitors and how OPC/lithography alters straight-line vs. 90-degree corner spacings.
- Proposal of a configurable and extensible spiral MOM capacitor parameterized by iteration count and group count to target either high capacitance density or high precision.
- Physical verification flow (DRC, OPC via `LITHO DENSEOPC`, lithography contour verification via `LITHO OPCVERIFY`, and pre-/post-OPC PEX) in 55-nm CMOS across 12 spiral variants and an interdigital baseline.

## Innovations

- Exploiting the systematic asymmetry in post-lithography corner-to-corner spacing (inner corners shrinking from 140 nm to ~134 nm vs. outer corners expanding to ~158–161 nm) as a deliberate design knob rather than treating it solely as a parasitic defect.
- Parameterizing a single spiral architectural family $(i_1, i_2, g_1, g_2)$ to span both high-density (+1.23x over interdigital) and high-precision (7.26% post-OPC shift) regimes without changing design rules.

## Limitations and future work

- *Analysis:* The study simplifies multi-layer MOM capacitors to a single metal layer; vertical area ($C_a$) and fringe ($C_f$) coupling across stacked layers (including via resistance and interlayer misalignment) are not simulated.
- *Analysis:* All results are based on 55-nm CMOS OPC/lithography and PEX simulations; no silicon fabrication or measurement data (capacitance, Q-factor, ESR, or mismatch/Pelgrom characterization) is reported.
- *Analysis:* The paper evaluates a fixed footprint and does not provide a closed-form analytical capacitance model as a function of $(i_1, i_2, g_1, g_2)$ and extensible distance.

## Research opportunity

- **Gap from prior art:** Space-filling fractal capacitors ([22]) maximize periphery at the cost of severe corner-rounding/bridging hotspots in nanolithography ([24]), while standard interdigital MOM capacitors lack a tunable density-vs.-precision knob.
- **Gap from this paper:** Only single-layer 55-nm simulation results are presented, without multi-layer stacking, EM/ESR/Q-factor characterization, or statistical process-variation / mismatch modeling.
- **Concrete opportunities:**
  - *Analysis:* Extend the $(i_1, i_2, g_1, g_2)$ spiral family to multi-layer parallel-stacked and cross-connected configurations (Fig. 2) and evaluate 3D EM/PEX trade-offs (ESR, Q-factor, self-resonant frequency).
  - *Analysis:* Derive a compact analytical capacitance and variation model parameterized by $(i_1, i_2, g_1, g_2)$ and corner count for automated PCell/layout generation in SAR ADC DAC arrays ([16]–[21]).
  - *Analysis:* Validate post-lithography capacitance density and matching in silicon at 55-nm and more advanced FinFET/EUV nodes (e.g., 28-nm or 7-nm) under PVT and lithography defocus/dose corners.

## Pros and cons

### Pros

- Clear, intuitive physical explanation linking post-OPC corner-spacing shrinkage (~134 nm) and expansion (~158–161 nm) to macroscopic capacitance density and variation.
- Practical, DRC-clean layout family in 55-nm CMOS that achieves both a 1.23x density improvement (`Cap. L`) and lower post-OPC variation (`Cap. A`, 7.26%) than conventional interdigital MOM capacitors.
- Incorporates industry-standard OPC and lithography contour verification (`nmOPC`) rather than relying solely on ideal drawn-polygon PEX.

### Cons

- *Analysis:* Simulation-only evaluation on a single metal layer; no silicon measurements, Q-factor/ESR data, or Monte Carlo mismatch analysis are provided.
- *Analysis:* Minor editorial inconsistencies in the manuscript (Section III prints "100 um by 100 um" vs. Fig. 6 caption's "10 um x 10 um", and Section III cites Fig. 5(a)/(c) instead of Fig. 6(a)/(c)).
- *Analysis:* `Cap. L`'s 27.61% post-OPC capacitance increase implies that pre-OPC PEX severely underestimates its actual capacitance, requiring designers to run full OPC+contour PEX for accurate sizing.

## Benchmarks and tables

### Table I: A LIST OF DESIGN RULES USED IN THE CAPACITOR

Source page 2.  
Data: [CSV](./tables/table_i.csv)

| Rule Name | Descriptions | condition | value |
|-----------|--------------|-----------|-------|
| ME1W | Minimum Line width | <= | 100 |
| ME1S | Minimum Line spacing | >= | 100 |
| ME2S | Minimum Line end spacing | >= | 120 |

### Table II: COMPARISONS BETWEEN INTERDIGITAL CAPACITOR AND THE PROPOSED CAPACITOR OF DIFFERENT ITERATIONS

Source page 4.  
Data: [CSV](./tables/table_ii.csv)

| Type | Name | i1 | i2 | g1 | g2 | Original Capacitance (fF) | Post-OPC Capacitance (fF) | Difference (fF) | Difference (%) |
|------|------|----|----|----|----|---------------------------|---------------------------|-----------------|----------------|
| Interdigital Capacitor | Conventional | - | - | - | - | 43.62 | 47.42 | 3.80 | 8.70 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. A | 2 | 1 | 8 | 1 | 45.25 | 48.54 | **3.29** | **7.26** |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. B | 3 | 0 | 5 | 0 | 45.49 | 50.84 | 5.35 | 11.75 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. C | 4 | 2.5 | 2 | 1 | 45.44 | 49.05 | 3.61 | 7.94 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. D | 5 | 4 | 2 | 1 | 45.54 | 51.63 | 6.09 | 13.36 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. E | 6 | 2 | 2 | 1 | 45.56 | 55.23 | 9.67 | 21.22 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. F | 7 | 6.5 | 1 | 1 | 45.65 | 53.39 | 7.74 | 16.96 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. G | 8 | 5.5 | 1 | 1 | 45.66 | 54.21 | 8.54 | 18.71 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. H | 9 | 4.5 | 1 | 1 | 45.68 | 53.25 | 7.57 | 16.58 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. I | 10 | 3.5 | 1 | 1 | 45.66 | 54.65 | 8.99 | 19.69 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. J | 11 | 2.5 | 1 | 1 | 45.67 | 56.35 | 10.68 | 23.39 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. K | 12 | 1.5 | 1 | 1 | 45.85 | 56.81 | 10.96 | 23.90 |
| Proposed Configurable and Extensible Spiral Capacitors | Cap. L | 13 | 0 | 1 | 0 | 45.73 | 58.36 | **12.63** | **27.61** |

## Figures

### Figure 2: Two different methods of implementing multi-layer MOM capacitor (a) parallel-stacked capacitor (b) sandwiched capacitor (c) cross-connected capacitor.

![Figure 2](./figures/figure_02.png)

*Page 1. Interpretation: Compares multi-layer MOM capacitor stacking topologies—parallel-stacked, sandwiched, and cross-connected—highlighting how area ($C_a$), fringe ($C_f$), and lateral ($C_l$) capacitances form between top (A) and bottom (B) plates.*

### Figure 3: Different types of lithography classification for metal interconnect

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Illustrates common metal interconnect lithography hotspots—bridging (short), corner rounding, missing island (open), necking/pinching (open), and line-end pullback (open)—relative to the drawn layout.*

### Figure 4: Diagonal Distances between the corners of the spiral capacitor.

![Figure 4](./figures/figure_04.png)

*Page 2. Interpretation: Post-lithography contour measurements showing straight line-to-line spacing remains tight around 91–93 nm while corner-to-corner diagonal spacing expands to 156–161 nm at outer corners and shrinks to 134–137 nm at inner corners.*

### Figure 5: Examples of Proposed Extensible Spiral Structure Capacitor: (a) spiral capacitor with an iteration of i1=1 with a group of g=1, (b) method #1 is to increase iteration, i1=2 with group of g=1, and (c) method #2 is to increase the number of grouping, i1=2 with group of g=2.

![Figure 5](./figures/figure_05.png)

*Page 3. Interpretation: Schematic illustration of the basic 1st-iteration spiral unit and the two primary scaling mechanisms—increasing spiral iterations ($i_1$) for higher density or increasing group count ($g$) for lower variation.*

### Figure 6: Lithography simulation result on a 10um x 10um with 100nm line-width and 100nm line-space (a) Conventional Interdigital MOM Capacitor and Proposed Extensible Spiral Capacitor with (b) highly extensible and repeatable form with i1=0, g1=1; i2=2, g2=12, (c) highly spiral form with i1=13, g1=1.

![Figure 6](./figures/figure_06.png)

*Page 3. Interpretation: Simulated post-OPC lithography contours comparing the conventional interdigital MOM capacitor against a highly grouped/repeatable spiral form and the 13-iteration high-density spiral form (`Cap. L`).*

### Figure 7: Lithography hotspot (marked as 'Green' maker) observed at the corner of the MOM capacitor if the line end spacing is 100nm.

![Figure 7](./figures/figure_07.png)

*Page 3. Interpretation: Demonstrates that violating the 120 nm `ME2S` rule by reducing line-end spacing to 100 nm (resulting in 104 nm post-OPC spacing) triggers lithography hotspots at the internal corners.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE Journal of Solid-State Circuits*, vol. 37, no. 3, pp. 384–393, Mar. 2002.
2. H. Omran, H. Alahmadi, and K. N. Salama, "Matching Properties of Femtofarad and Sub-Femtofarad MOM Capacitors," *IEEE Transactions on Circuits and Systems I: Regular Papers*, vol. 63, no. 6, pp. 763–772, Jun. 2016.
3. C. A. Chang, Chih-Cheng Cheng, and J. A. Yeh, "Analysis and modeling of liquid-crystal tunable capacitors," *IEEE Transactions on Electron Devices*, vol. 53, no. 7, pp. 1675–1682, Jul. 2006.
4. J. A. Yeh, C. A. Chang et al., "Microwave characteristics of liquid-crystal tunable capacitors," *IEEE Electron Device Letters*, vol. 26, no. 7, pp. 451–453, Jul. 2005.
5. T. Kikkawa, K. Kimoto, and S. Watanabe, "Ultrawideband characteristics of fractal dipole antennas integrated on Si for ULSI wireless interconnects," *IEEE Electron Device Letters*, vol. 26, no. 10, pp. 767–769, Oct. 2005.
6. A. Basim Shaalan, "Design of fractal quadratic Koch antenna," in *International Multi-Conference on Systems, Signals and Devices*, Jun. 2010, pp. 1–4.
7. A. J. Mulholland, J. W. Mackersie et al., "The use of fractal geometry in the design of piezoelectric ultrasonic transducers," in *IEEE International Ultrasonics Symposium*, Oct. 2011, pp. 1559–1562.
8. C. Panchal and J. Lu, "High Frequency Planar Transformer (HFPT) for Universal Contact-Less Battery Charging Platform," *IEEE Transactions on Magnetics*, vol. 47, no. 10, pp. 2764–2767, Oct. 2011.
9. H. Hsu and C. Chien, "Multiple Turn Ratios of On-Chip Transformer With Four Intertwining Coils," *IEEE Transactions on Electron Devices*, vol. 61, no. 1, pp. 44–47, Jan. 2014.
10. T. E. Kolding, "A Study of Layout Strategies for Lowering RF CMOS Device Tolerances," in *European Microwave Conference*, vol. 2, Oct. 1999, pp. 209–212.
11. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of lateral flux integrated capacitors," in *IEEE Custom Integrated Circuits Conference (CICC)*, May 2001, pp. 365–368.
12. N. Jagatheesh, P. Muthukumaran, and S. Navin Andrew Prince, "Design and implementation of hybrid ring coupler for 800MHz–1200 MHz," in *IEEE International Conference on Advanced Communications, Control and Computing Technologies*, May 2014, pp. 60–63.
13. H. Xu, G. Wang, and Q. Peng, "A composite right/left handed transmission line using fractal-shaped dentiform capacitor and meandered-line short-circuited stub inductor," in *IEEE International Symposium on Microwave, Antenna, Propagation and EMC Technologies for Wireless Communications*, Nov. 2011, pp. 278–281.
14. M. Esa, D. Thayaparan et al., "Miniaturized microwave modified Koch fractal Hairpin Filter with harmonic suppression," in *IEEE Asia-Pacific Conference on Applied Electromagnetics (APACE)*, Nov. 2010, pp. 1–4.
15. A. M. Elshurafa, P. H. Ho et al., "Low-voltage puzzle-like fractal microelectromechanial system variable capacitor suppressing pull-in," *Micro Nano Letters*, vol. 7, no. 9, pp. 965–969, Sep. 2012.
16. Z. Lei, Z. Xiaolin, and J. Wenxin, "A lateral field non-binary split weighted capacitor array based on fractal curve for SAR ADC," *IEICE Electronics Express*, vol. 17, no. 5, pp. 20200034–20200034, 2020.
17. Y. Li, Z. Zhang, and Y. Lian, "Energy-efficient charge-recovery switching scheme for dual-capacitive arrays SAR ADC," *Electronics Letters*, vol. 49, no. 5, pp. 330–332, Feb. 2013.
18. Y. Li and Y. Lian, "Improved binary-weighted split-capacitive-array DAC for high-resolution SAR ADCs," *Electronics Letters*, vol. 50, no. 17, pp. 1194–1195, Aug. 2014.
19. W. Mao, Y. Li et al., "Area efficient non-fractional binary-weighted split-capacitive-array DAC for successive-approximation-register ADC," *Electronics Letters*, vol. 53, no. 7, pp. 452–454, Mar. 2017.
20. W. Mao, Y. Li et al., "A Low Power 12-bit 1-kS/s SAR ADC for Biomedical Signal Processing," *IEEE Transactions on Circuits and Systems I: Regular Papers*, vol. 66, no. 2, pp. 477–488, Feb. 2019.
21. Y. Li, Z. Zhang et al., "Placement for Binary-Weighted Capacitive Array in SAR ADC Using Multiple Weighting Methods," *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*, vol. 33, no. 9, pp. 1277–1287, Sep. 2014.
22. H. Samavati, A. Hajimiri et al., "Fractal capacitors," *IEEE Journal of Solid-State Circuits*, vol. 33, no. 12, pp. 2035–2041, Dec. 1998.
23. IEEE. (2020) International roadmap for devices and systems. [Online]. Available: https://irds.ieee.org/editions/2020
24. D. Z. Pan, B. Yu, and J.-R. Gao, "Design for manufacturing with emerging nanolithography," *IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems*, vol. 32, no. 10, pp. 1453–1472, Sep. 2013.

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated
- Pass 1: initial draft (UTF-8)

### Pass 2 audit log:

- Page 1: Checked title, all 7 authors, SJTU affiliation, ISCAS 2021 venue and DOI (`10.1109/ISCAS51556.2021.9401506`), abstract, Section I introduction, and Fig. 2 caption (`audit_manifest.json` lists Fig. 2 on page 1; Fig. 1 is present in the PDF text on page 1 but omitted from `audit_manifest.json` and therefore noted here without adding an extra figure heading).
- Page 2: Checked Fig. 3 (lithography defect classifications), Fig. 4 (diagonal corner-to-corner vs. line-to-line spacings), Table I (55-nm design rules `ME1W`, `ME1S`, `ME2S`), and Section II-A/II-B/II-C text.
- Page 3: Checked Fig. 5 (spiral iteration vs. grouping methods), Fig. 6 (10 um x 10 um lithography simulation contours), Fig. 7 (104 nm corner hotspot at 100 nm line-end spacing), and Section II-C completion / Section III heading.
- Page 4: Checked Table II (all 13 rows: Conventional + Cap. A through Cap. L), Section III simulation setup and results (nmOPC `LITHO DENSEOPC` / `LITHO OPCVERIFY`, PEX comparison), Section IV Conclusions, Section V Acknowledgements (grants `2019YFB2204500` and `1914220370`), and References [1]–[3].
- Page 5: Checked References [4]–[24] (all 24 references accounted for; ditto author in [20] expanded to `W. Mao, Y. Li et al.`).

### Pass 3 accuracy audit:

- Verified: All 7 author names and order (`Jiajie Huang, Lulu Wang, Yewangqing Lu, Ting Zhou, Zhiwen Gu, Mingyi Chen, Yongfu Li`), venue (`2021 IEEE International Symposium on Circuits and Systems (ISCAS)`), and DOI (`10.1109/ISCAS51556.2021.9401506`) against page 1.
- Verified: All cells of Table I against `tables/table_i.png` and all 13 rows of Table II against `tables/table_ii_full_check.png` (noting `table_ii.png` was clipped after Cap. D, so full Table II was transcribed and verified from the full-table render and PDF text).
- Verified: All 6 figure PNGs (`figure_02.png` through `figure_07.png`) visually against the PDF pages; confirmed 1.23x ratio (`58.36 / 47.42 = 1.2307`), Cap. A minimum shift (`3.29 fF / 7.26%`), and Cap. L maximum shift (`12.63 fF / 27.61%`).
- Corrected: Noted manuscript editorial discrepancies in Experimental setup and Pros/cons (Section III text states "100 um by 100 um" while Fig. 6 caption states "10 um x 10 um"; Section III cites Fig. 5(a)/(c) where Fig. 6(a)/(c) are intended).

### Pass 3: Figure selection

- Fig. 2: `z_manual` — manual clip (`[305, 340, 580, 432]` on page 1) isolating Fig. 2 with its complete legend, avoiding the paper title and Fig. 1 included in `a_column_vector`.
- Fig. 3: `a_column_vector` — complete diagram with labels (`c_column_raster` clips text labels on left and right).
- Fig. 4: `c_column_raster` — clean tight crop of diagonal/line spacing measurements.
- Fig. 5: `b_full_width_vector` — complete 3-panel spiral structure diagram (a)–(c).
- Fig. 6: `b_full_width_vector` — complete 3-panel lithography simulation contour comparison (a)–(c).
- Fig. 7: `a_column_vector` — clean single-column crop of the 104 nm corner hotspot.

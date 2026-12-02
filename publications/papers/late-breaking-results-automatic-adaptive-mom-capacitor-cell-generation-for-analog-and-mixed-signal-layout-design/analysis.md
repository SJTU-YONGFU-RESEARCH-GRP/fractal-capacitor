# Late Breaking Results: Automatic Adaptive MOM Capacitor Cell Generation for Analog and Mixed-Signal Layout Design

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Tzu-Wei Wang¹, Po-Chang Wu², and Mark Po-Hung Lin³ |
| Affiliations | ¹Department of Electrical Engineering, National Chung Cheng University, Taiwan; ²Taiwan Semiconductor Research Institute, Taiwan; ³AI College and Institute of Electronics, National Chiao Tung University, Taiwan |
| Venue | 57th ACM/IEEE Design Automation Conference (DAC) |
| Venue type | conference |
| Year | 2020 |
| Volume / issue / pages | pp. 1–2 (ISBN 978-1-7281-1085-1) |
| Paper DOI | [10.1109/DAC18072.2020.9218609](https://doi.org/10.1109/DAC18072.2020.9218609) |
| arXiv | Not applicable |
| URL | https://doi.org/10.1109/DAC18072.2020.9218609 |
| Keywords | MOM capacitor, analog layout automation, adaptive capacitance, SAR ADC, charge-scaling DAC |
| Open access | IEEE Xplore (licensed download) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Introduces the first problem formulation for automatic metal-oxide-metal (MOM) capacitor cell generation with adaptive capacitance given a target capacitance $C_{\text{target}}$, maximum cell length, available metal layers, and design rules.
- Proposes a hybrid 3-D MOM structure combining the high capacitance density of finger capacitors with the low-parasitic shielding of mortise-tenon structures, built from parameterized basic patterns ($BP_i$) of varying lengths and consecutive metal layer counts.
- Formulates optimal basic-pattern selection as a 0-1 integer linear program (branch-and-bound) to minimize total cell area $A_{\text{Cell}}$ while matching $C_{\text{target}}$ under regularity and common-centroid constraints.
- Evaluated on 6-bit to 10-bit charge-scaling DACs in a TSMC 0.18 µm process, reducing capacitor array area by 25% (`1.250×` vs. `1×`) and power consumption by 20% (`1.205×` vs. `1×`) compared to the mortise-tenon structure [1].

## Problem statement

In modern analog and mixed-signal (AMS) integrated circuits, metal-oxide-metal (MOM) capacitors are preferred over metal-insulator-metal (MIM) capacitors due to lower manufacturing cost and higher capacitance density in multi-layer processes. However, existing 3-D low-parasitic MOM structures (sandwich, pillar, mortise-tenon) are complex, fixed-dimension layouts that are rarely provided in process design kits (PDKs) and cannot easily adapt to arbitrary target capacitances or available metal-layer stacks. Consequently, generating compact, matched 3-D MOM capacitor cells has remained a manual, time-consuming, and error-prone task.

## Motivation

In charge-scaling digital-to-analog converters (DACs) used in successive-approximation-register (SAR) ADCs, parasitic capacitances—top-to-bottom plate ($C_{TB}$), top-plate-to-substrate ($C_{TS}$), and bottom-plate-to-substrate ($C_{BS}$)—degrade linearity (DNL/INL), cause gain loss, and increase switching power. Simple finger MOM structures maximize density but suffer from severe routing parasitics, while existing low-parasitic 3-D structures sacrifice density and lack dimensional adaptivity, forcing designers to use oversized unit capacitors ($C_U$). An automated generator that adapts to arbitrary target capacitances and metal-layer constraints enables smaller unit capacitors, lower power, and smaller chip area.

## Prior art

- **Finger MOM [2]:** Highest capacitance density and easiest to implement, but produces significant routing parasitics ($C_{TB}$, $C_{TS}$, $C_{BS}$) in capacitor arrays, causing gain loss and higher switching energy.
- **Sandwich [6] and Pillar [3] MOM:** Reduce unwanted parasitics and simplify routing, but have lower capacitance density than finger structures and complex 3-D geometries that are not easily parameterized for arbitrary capacitance values.
- **Mortise-Tenon MOM [1]:** Achieves low parasitics and high density for low-power SAR ADCs, but uses non-adaptive unit cell dimensions that limit capacitance granularity.
- **Parasitic-aware common-centroid capacitor layout flows [4, 5]:** Automate sizing, placement, and detailed routing for binary-weighted capacitor arrays (using MIM [4] or mortise-tenon [1]), but rely on pre-designed unit cells rather than automatically synthesizing adaptive MOM cells.

## Category of work

Primary: `circuit-design`  
Secondary: `layout-automation-algorithm`  
Note: Parameterized 3-D MOM capacitor cell synthesis and branch-and-bound pattern selection for charge-scaling DACs / SAR ADCs (new secondary tag `layout-automation-algorithm` added beyond the base vocabulary).

## Method / approach

The proposed method synthesizes an adaptive, high-density, low-parasitic MOM capacitor cell in two stages:

1. **Parameterized Basic Patterns ($BP_i$):** The unit topology (Fig. 1(e)) places top-plate metal fingers inside a closed bottom-plate metal ring across consecutive metal layers, with top-plate routing on the uppermost layer (M6 in Fig. 1(e)) and bottom-plate shielding on M1 and the outer ring. Each basic pattern $BP_i$ has fixed width $w_{BP}$ and length $l_{BP_i}$:
   $$w_{BP} = d_b \times 2 + d_c$$
   $$l_{BP_i} = d_b \times (i + 1) + d_c \times i$$
   where $d_b$ is the minimum ring metal width and $d_c$ is the sum of the finger width and the minimum spacing inside the ring. Vias are placed as densely as design rules allow along the fingers and around the ring. Patterns can also vary in the number of consecutive metal layers used.

2. **Pattern Merging & Optimal Selection:** When assembling selected basic patterns into single or multiple rows, adjacent patterns share boundary rings (both within a row and across adjacent rows) for compactness. Given a library $\mathcal{S}_{BP}$ of variants with area $A_{BP_i} = w_{BP} \times l_{BP_i}$ and post-layout extracted capacitance $C_{BP_i}$ (accounting for merging variance), the cell synthesis is formulated as a 0-1 integer optimization solved via branch-and-bound:
   $$\min A_{\text{Cell}} = \sum_{i=1}^{|\mathcal{S}_{BP}|} \sum_{j=1}^{N_{BP_i}} A_{BP_i} \times x_{ij}$$
   $$\text{s.t.} \sum_{i=1}^{|\mathcal{S}_{BP}|} \sum_{j=1}^{N_{BP_i}} C_{BP_i} \times x_{ij} \ge \left\lceil \frac{C_{\text{target}}}{2} \right\rceil, \quad \forall x_{ij} \in \{0, 1\}$$
   $$N_{BP_i} = \left\lceil \frac{C_{\text{target}}}{2 \times C_{BP_i}} \right\rceil$$
   Here $x_{ij}$ is a binary selection variable indicating whether the $j$-th instance of $BP_i$ is selected, and the factor of $1/2$ in $C_{\text{target}}/2$ reflects common-centroid symmetry pairing.

## Experimental setup

- **Integration:** Integrated into the parasitic-aware common-centroid binary-weighted capacitor layout generation flow of [1, 4].
- **Process node:** TSMC 0.18 µm CMOS process technology.
- **Benchmarks:** 6-bit, 7-bit, 8-bit, 9-bit, and 10-bit charge-scaling DACs (`DAC_6b` through `DAC_10b`).
- **Baselines:** MIM capacitor [4] and Mortise-Tenon MOM capacitor [1] in the same layout flow and process.
- **Verification & metrics:** Post-layout parasitic extraction and circuit simulation measuring unit capacitance ($C_U$ in fF), total capacitor array layout area ($\text{µm}^2$), maximum DNL (LSB), maximum INL (LSB), and capacitor network power consumption (nW).

## Results summary

- **Area and power reduction:** Across `DAC_6b` to `DAC_10b`, the proposed adaptive MOM cell achieves a geometric-mean/normalized comparison ratio of `1` vs. `1.250` (Mortise-Tenon [1]) and `4.310` (MIM [4]) in layout area (~25% reduction vs. [1]), and `1` vs. `1.205` (Mortise-Tenon [1]) and `1.799` (MIM [4]) in power (~20% reduction vs. [1]).
- **Unit capacitance scaling:** Enables smaller unit capacitances ($C_U = 4.76\text{ fF}$ for 6b, $7.41\text{ fF}$ for 7b, $10.06\text{ fF}$ for 8b, $18.03\text{ fF}$ for 9b, $28.64\text{ fF}$ for 10b) compared to Mortise-Tenon ($7.29\text{ fF}$ to $27.79\text{ fF}$) and MIM ($28\text{ fF}$ to $100\text{ fF}$), with normalized $C_U$ ratio `1` vs. `1.370` ([1]) and `4.152` ([4]).
- **Linearity trade-off:** All designs satisfy linearity specifications (< 0.5 LSB DNL and INL). INL is consistently lower than Mortise-Tenon [1] across all 5 DACs (e.g., 0.090 vs. 0.480 LSB for 6b; 0.309 vs. 0.451 LSB for 10b), whereas DNL is slightly higher for 7b–10b (e.g., 0.479 vs. 0.218 LSB for 9b; 0.463 vs. 0.239 LSB for 10b) due to aggressive unit-capacitor miniaturization.

## Contributions

- Introduces the first problem formulation in the literature for automatic MOM capacitor cell generation with adaptive capacitance given a target capacitance, maximum length, available metal layers, and design rules.
- Proposes a new 3-D MOM capacitor structure combining the high density of finger capacitors and the low-parasitic characteristics of mortise-tenon capacitors, parameterized by length and metal-layer count.
- Formulates optimal parameterized basic-pattern selection using branch-and-bound to minimize cell area while matching target capacitance under regularity and common-centroid constraints.
- Demonstrates 25% area reduction and 20% power reduction in 6-to-10-bit charge-scaling DACs compared to the prior mortise-tenon structure [1].

## Innovations

- **Hybrid ring-and-finger basic pattern ($BP_i$):** Unlike mortise-tenon [1] which uses fixed 2×2 square sub-cells, the proposed structure elongates the inner top-plate finger along one axis ($l_{BP_i}$) inside a shared bottom-plate ring, enabling fine-grained capacitance steps.
- **Boundary-sharing multi-row merging:** Adjacent basic patterns share boundary rings both horizontally and vertically, eliminating redundant spacing overhead when tiling into a multi-row cell.
- **Analysis:** By decoupling capacitance tuning into discrete pattern selection ($BP_i$ variants across length and metal-layer subsets) solved via branch-and-bound, the method bridges the gap between rigid hand-crafted 3-D MOM cells and automated PDK-independent analog layout flows.

## Limitations and future work

- **Pattern merging variance:** The paper notes that $A_{BP_i}$ and $C_{BP_i}$ change slightly after integrating and merging adjacent basic patterns, requiring variance consideration (though the exact variance model or post-merge correction loop is not detailed in this 2-page late-breaking-results paper).
- **Analysis (DNL margin at higher bit-widths):** In `DAC_9b` and `DAC_10b`, DNL rises to `0.479 LSB` and `0.463 LSB` (close to the `0.5 LSB` threshold), suggesting that further scaling $C_U$ without Monte Carlo mismatch / process-variation margins could risk yield at $\ge 10$ bits.
- **Analysis (Process node scope):** Experimental validation is limited to TSMC 0.18 µm; behavior in advanced FinFET nodes with stricter coloring/via-resistance rules is not evaluated.

## Research opportunity

- **Gap from prior art:** Earlier low-parasitic MOM structures ([1], [3], [6]) lacked dimensional adaptivity, while layout flows ([4], [5]) assumed fixed unit cells.
- **Gap from this paper:** This 2-page paper does not detail how merging-induced capacitance variance is modeled inside the branch-and-bound objective, omits Monte Carlo mismatch analysis, and only tests 6–10-bit DACs in 0.18 µm CMOS.
- **Analysis (Concrete opportunity 1):** Formulate an exact boundary-capacitance correction term in the ILP so that merged multi-row arrays match $C_{\text{target}}$ without iterative re-extraction.
- **Analysis (Concrete opportunity 2):** Extend the basic-pattern library and branch-and-bound formulation to include mismatch-aware constraints (e.g., perimeter-to-area ratio or Pelgrom-style variance bounds) to keep DNL well below `0.5 LSB` for $\ge 10$-bit DACs.
- **Analysis (Concrete opportunity 3):** Evaluate the generator on advanced FinFET nodes (e.g., 28 nm / 16 nm / 7 nm) with multi-patterning and unidirectional metal-layer rules.

## Pros and cons

### Pros

- Clear, practical hybridization of finger (high density) and mortise-tenon (low parasitic) MOM topologies that directly addresses the lack of adaptive MOM PCells in PDKs.
- Clean mathematical formulation (Eqs. 1–5) for pattern geometry and branch-and-bound area minimization.
- Strong post-layout benchmark results across five DAC resolutions (6b–10b) showing consistent area (25%) and power (20%) improvements over the state-of-the-art mortise-tenon baseline [1], while also improving INL across all resolutions.

### Cons

- **Analysis:** As a 2-page late-breaking-results abstract, several implementation details are omitted—including how merging capacitance variance is quantified, runtime of the branch-and-bound solver, and exact simulation conditions (sampling rate, $V_{DD}$, $V_{\text{REF}}$).
- **Analysis:** DNL degrades noticeably compared to [1] on `DAC_7b`–`DAC_10b` (0.479 LSB at 9b, 0.463 LSB at 10b), leaving little margin below 0.5 LSB without mismatch-aware constraints or Monte Carlo verification.
- **Analysis:** Only validated in a mature 0.18 µm planar process; no silicon measurement or advanced-node validation is provided.

## Benchmarks and tables

### Table 1: Comparison of unit capacitance, total layout area of capacitor array, maximum DNL and INL, and power consumption of the capacitor network in each charge-scaling DAC based on [4], [1], and this work.

Source page 2.  
Data: [CSV](./tables/table_01.csv) | [PNG](./tables/table_01.png)  
Compares unit capacitance ($C_U$), capacitor array area, maximum DNL/INL, and power across 6-bit to 10-bit charge-scaling DACs for MIM [4], Mortise-Tenon [1], and this work in TSMC 0.18 µm CMOS.

| Circuit Name | MIM [4] $C_U$ (fF) | MIM [4] Area ($\mu\text{m}^2$) | MIM [4] DNL (LSB) | MIM [4] INL (LSB) | MIM [4] Power (nW) | Mortise-Tenon [1] $C_U$ (fF) | Mortise-Tenon [1] Area ($\mu\text{m}^2$) | Mortise-Tenon [1] DNL (LSB) | Mortise-Tenon [1] INL (LSB) | Mortise-Tenon [1] Power (nW) | This Work $C_U$ (fF) | This Work Area ($\mu\text{m}^2$) | This Work DNL (LSB) | This Work INL (LSB) | This Work Power (nW) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DAC_6b | 28 | 7077.60 | 0.211 | 0.363 | 45.63 | 7.29 | 2195.16 | 0.117 | 0.480 | 35.69 | 4.76 | 1605.60 | 0.106 | 0.090 | 33.55 |
| DAC_7b | 39 | 19201.52 | 0.263 | 0.357 | 56.96 | 15.88 | 8234.69 | 0.220 | 0.342 | 47.21 | 7.41 | 4967.42 | 0.385 | 0.224 | 36.52 |
| DAC_8b | 51 | 37579.66 | 0.132 | 0.403 | 82.34 | 15.88 | 14997.00 | 0.050 | 0.494 | 50.98 | 10.06 | 8117.07 | 0.226 | 0.153 | 38.33 |
| DAC_9b | 73 | 94011.19 | 0.137 | 0.212 | 112.60 | 27.79 | 46808.50 | 0.218 | 0.350 | 67.46 | 18.03 | 32396.10 | 0.479 | 0.234 | 52.05 |
| DAC_10b | 100 | 275727.71 | 0.297 | 0.189 | 137.55 | 27.79 | 104402.00 | 0.239 | 0.451 | 73.05 | 28.64 | 95689.50 | 0.463 | 0.309 | 67.71 |
| Comp. | 4.152 | 4.310 | | | 1.799 | 1.370 | 1.250 | | | 1.205 | 1 | 1 | | | 1 |

## Figures

### Figure 1: Perspective view from top and different cross section views of popular MOM capacitor structures. (a) Finger; (b) Sandwich; (c) Pillar; (d) Mortise-tenon; (e) This work.

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Top-down and cross-sectional (A, B, C) views across M1–M6 comparing four prior MOM topologies against the proposed structure, which encloses parallel top-plate fingers inside a bottom-plate shielding ring.*

### Figure 2: Parasitic capacitors, CTB, CTS, CBS, in the capacitor network of a charge-scaling digital-to-analog converter [4, 5] may have great impact on performance and power.

![Figure 2](./figures/figure_02.png)

*Page 1. Interpretation: Equivalent circuit of an N-bit binary-weighted charge-scaling DAC showing top-to-bottom ($C_{TB}^k$), top-to-substrate ($C_{TS}$), and bottom-to-substrate ($C_{BS}^k$) parasitic capacitances.*

### Figure 3: The parameterized basic patterns with different variants in length.

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Top-down and cross-sectional views of parameterized basic patterns $BP_1$, $BP_2$, $BP_3$ illustrating how pattern length $l_{BP_i}$ scales in discrete steps of $d_b + d_c$ with dense via arrays.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. N.-C. Chen, P.-Y. Chou, H. Graeb, and M. P.-H. Lin. 2017. High-density MOM capacitor array with novel mortise-tenon structure for low-power SAR ADC. In *Proc. DATE*. 1757–1762. DOI: [10.23919/date.2017.7927277](https://doi.org/10.23919/date.2017.7927277) — `[resolved]`
2. P. J. A. Harpe, C. Zhou, Y. Bi, N. P. van der Meijs, X. Wang, K. Philips, G. Dolmans, and H. De Groot. 2011. A 26uW 8 bit 10 MS/s Asynchronous SAR ADC for Low Energy Radios. *IEEE JSSC* 46, 7 (2011), 1585–1595. DOI: [10.1109/jssc.2011.2143870](https://doi.org/10.1109/jssc.2011.2143870) — `[resolved]`
3. W. Kim, H.-K. Hong, Y.-J. Roh, H.-W. Kang, S.-I. Hwang, D.-S. Jo, D.-J. Chang, M.-J. Seo, and S.-T. Ryu. 2016. A 0.6 V 12 b 10 MS/s low-noise asynchronous SAR-assisted time-interleaved SAR (SATI-SAR) ADC. *IEEE JSSC* 51, 8 (2016), 1826–1839. DOI: [10.1109/jssc.2016.2563780](https://doi.org/10.1109/jssc.2016.2563780) — `[resolved]`
4. M. P.-H. Lin, V. W.-H. Hsiao, and C.-Y. Lin. 2014. Parasitic-aware sizing and detailed routing for binary-weighted capacitors in charge-scaling DAC. In *Proc. DAC*. 1–6. DOI: [10.1109/dac.2014.6881492](https://doi.org/10.1109/dac.2014.6881492) — `[resolved]`
5. M. P.-H. Lin, V. W.-H. Hsiao, C.-Y. Lin, and N.-C. Chen. 2017. Parasitic-aware common-centroid binary-weighted capacitor layout generation integrating placement, routing, and unit capacitor sizing. *IEEE TCAD* 36, 8 (2017), 1274–1286. DOI: [10.1109/tcad.2017.2685598](https://doi.org/10.1109/tcad.2017.2685598) — `[resolved]`
6. C.-C. Liu, S.-J. Chang, G.-Y. Huang, and Y.-Z. Lin. 2010. A 10-bit 50-MS/s SAR ADC with a monotonic capacitor switching procedure. *IEEE JSSC* 45, 4 (2010), 731–740. DOI: [10.1109/jssc.2010.2042254](https://doi.org/10.1109/jssc.2010.2042254) — `[resolved]`

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated
- Pass 1: initial draft (UTF-8)

### Pass 2 audit log:

- Page 1: Checked title, authors (`Tzu-Wei Wang`, `Po-Chang Wu`, `Mark Po-Hung Lin`), affiliations (CCU, TSRI, NCTU), IEEE copyright footer (`978-1-7281-1085-1/20/$31.00 ©2020 IEEE`), Abstract, Section 1 (Introduction), Section 2 start, Fig. 1, and Fig. 2. All bibliographic fields, abstract claims (25% area, 20% power), and both figures are captured.
- Page 2: Checked Section 2 equations (1)–(5) and branch-and-bound formulation, Fig. 3, Table 1, Section 3 (Experimental Results: TSMC 0.18 µm, 6–10-bit DACs), and all 6 References. All equations, Table 1, Fig. 3, results, and references [1]–[6] are captured.

### Pass 3 accuracy audit:

- Verified: Author names, superscripts, and affiliations match Page 1; 2020 DAC venue and DOI (`10.1109/DAC18072.2020.9218609`) verified; Equations (1)–(5) symbols ($w_{BP}$, $l_{BP_i}$, $d_b$, $d_c$, $\mathcal{S}_{BP}$, $A_{BP_i}$, $C_{BP_i}$, $N_{BP_i}$, $x_{ij}$, $C_{\text{target}}$) match Page 2; every numeric cell in Table 1 verified against `tables/table_01.png` (`DAC_6b` through `DAC_10b` and `Comp.` row); all 6 bibliography entries match Page 2 verbatim.
- Corrected: Re-rendered `tables/table_01.png` and excluded spurious body-text/Fig. 3 rows that appeared in `tables/table_01.md` / `tables/table_01.csv`; created clean manual crops (`z_manual`) for Figures 1–3 to eliminate title/table bleed and left-edge label clipping.

### Pass 3: Figure selection

Reviewed `figures/candidates/` for every figure against `paper.pdf`; created and selected clean `z_manual` crops via `select_figure.py`:

- Fig. 1: `z_manual` — `a_column_vector` included title/affiliations at top and clipped left-edge labels (`Perspective`, `Side view`); `z_page_inset` was full page; `z_manual` cleanly frames Fig. 1.
- Fig. 2: `z_manual` — `a_column_vector` clipped the `C` in `C_TS` on the far left; `c_column_raster` clipped both left and right; `z_manual` includes the complete schematic and `C_TS` label.
- Fig. 3: `z_manual` — `a_column_vector` included the bottom rule of Table 1 and clipped left-edge `d_b`, `d_c` labels; `z_page_inset` was full page; `z_manual` cleanly frames Fig. 3.

### Pass 3: Table extraction

- Table 1: `tables/table_01.csv` / `tables/table_01.md` captured all 6 data rows (`DAC_6b`–`DAC_10b`, `Comp.`) accurately, but `pdfplumber` also appended 7 extra rows (lines 19–25 of `table_01.md`) from the body text and Fig. 3 below the table. Re-rendered `tables/table_01.png` to frame only Table 1 and verified every cell in `analysis.md` directly against `tables/table_01.png`.

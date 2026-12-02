# High-Density MOM Capacitor Array with Novel Mortise-Tenon Structure for Low-Power SAR ADC

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Nai-Chen Chen, Pang-Yen Chou, Helmut Graeb, Mark Po-Hung Lin |
| Affiliations | Department of Electrical Engineering and AIM-HI, National Chung Cheng University, Taiwan; Institute for Electronic Design Automation, Technical University of Munich, Germany |
| Venue | 2017 Design, Automation & Test in Europe Conference & Exhibition (DATE) |
| Venue type | conference |
| Year | 2017 |
| Volume / issue / pages | pp. 1757–1762 |
| Paper DOI | Not reported in PDF (IEEE Catalog/Copyright: `978-3-9815370-8-6/17/$31.00 ©2017 IEEE`) |
| arXiv | N/A |
| URL | Not reported |
| Keywords | Not reported |
| Open access | No (IEEE Xplore) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- **Problem:** Existing MIM capacitors suffer from low capacitance density and extra mask cost, while standard MOM capacitors (IPW, woven, PSW, VB) exhibit large top-plate-to-substrate parasitic capacitance ($C^{TS}$) and multi-layer sandwich (MLS) MOM compromises density and top-plate routability.
- **Method:** Proposes a 3D **mortise-tenon MOM unit capacitor** (top-plate tenon tongue nested inside a bottom-plate mortise hole) with top-layer tenon shrinking for $C^{TS} \approx 0$ and 4-via-per-layer tenon stacks for reliability, paired with a **multiple-tenon sizing** scheme and a **progressive integer linear programming (ILP)** flow that selects per-connection bottom-plate routing metal layers to match $C^{TB}$ overlap parasitics.
- **Results:** In TSMC 180 nm (M1–M5), a minimum mortise-tenon unit capacitor achieves $1.40\text{ fF}$ in $2.22 \times 2.22\text{ }\mu\text{m}^2$ ($0.283\text{ fF}/\mu\text{m}^2$, $C^{TS} \approx 0$), outperforming MIM ($0.262\text{ fF}/\mu\text{m}^2$) and MLS MOM ($0.233\text{ fF}/\mu\text{m}^2$). Across 6-bit to 10-bit SAR ADC benchmarks, it achieves $67\%$ smaller $C_{\text{unit}}$, $71\%$ smaller array area, and $33\%$ lower switching power than Lin et al.'s MIM flow [3] while keeping $|\text{DNL}_{\max}|, |\text{INL}_{\max}| \le 0.5\text{ LSB}$.
- **Why it matters:** Demonstrates co-optimization of 3D MOM unit-cell geometry, layout reliability, and ILP-based layer-assignment parasitic matching for compact, low-power SAR ADC capacitive DACs without an extra MIM mask.

## Problem statement

In a successive-approximation-register (SAR) analog-to-digital converter (ADC), the power, linearity (DNL/INL), and silicon area are dominated by the capacitive DAC network and its layout parasitics: top-to-bottom ($C^{TB}$), top-to-substrate ($C^{TS}$), bottom-to-substrate ($C^{BS}$), and bottom-to-bottom ($C^{BB}$). In particular, $C^{TB}$ and $C^{TS}$ directly degrade ADC linearity and accuracy, while $C^{BS}$ and $C^{BB}$ affect $V_{\text{REF}}$ stability. Traditional MIM capacitors offer small $C^{TS}$ and high routability, but have low capacitance density and require an extra fabrication mask. Conversely, conventional MOM structures (interdigitated parallel wires, woven, parallel stacked wires, vertical bars) achieve higher density at no extra mask cost, but expose the top plate to large $C^{TS}$. The multi-layer sandwich (MLS) MOM structure [4] reduces $C^{TS}$ by enclosing the top plate with bottom-plate metal, but full enclosure reduces capacitance density and complicates top-plate routing across the array.

## Motivation

As process technologies advance and ultra-low-power SAR ADCs scale to smaller unit capacitors (sub-10 fF to ~1 fF), the unit capacitor structure itself—not only common-centroid placement and routing—becomes a primary lever for reducing area, switching power, and parasitic-induced nonlinearity. Furthermore, shrinking unit-cell dimensions in advanced nodes makes prior-art non-overlap routing patterns [3] geometrically infeasible, motivating a compact, self-shielded MOM unit structure with fine-grained routing-layer parasitic tunability.

## Prior art

- **Switching energy reduction [4]–[8]:** Monotonic [4], switchback [5], novel single-ended DAC [6], charge recycling [7], and two-step reset [8] switching schemes reduce capacitive DAC switching power at the circuit level.
- **Common-centroid placement and routing [2], [3], [9]–[13]:** Automated common-centroid placement with dummy-aware mismatch optimization [9], multiple weighting [10], coupling-aware length-ratio-matching routing [11], spatial correlation optimization [12], differential procedural placement [13], and parasitic-aware sizing/routing with genetic algorithms (GA) and overlap/non-overlap/single routing patterns [2], [3].
- **Integrated capacitor structures [4], [14], [15]:** Comparative studies of lateral/vertical MOM topologies (IPW, woven, PSW, VB) [14], [15] and the shielded multi-layer sandwich (MLS) MOM capacitor [4].
- **Positioning:** Unlike [2], [3], [9]–[13] which treat the unit capacitor as a fixed MIM block, and unlike [4] which lacks automated sizing and layout generation, this work co-designs a novel mortise-tenon MOM unit cell with an ILP-based progressive sizing and layer-assignment router.

## Category of work

Primary: `circuit-design`  
Secondary: `calibration-algorithm`  
Note: 3D MOM unit-capacitor geometry design and ILP-based routing parasitic matching / progressive sizing for SAR ADC capacitor arrays (uses `calibration-algorithm` loosely for physical parasitic matching/sizing automation; no runtime digital calibration).

## Method / approach

### 1. Mortise-Tenon MOM Unit Capacitor Structure
- **Geometry:** Inspired by woodworking mortise-and-tenon joints, the unit cell uses 5 metal layers (M1–M5 in TSMC 180 nm) where the **bottom plate** forms a hollow "mortise" enclosure (walls and base) and the **top plate** forms an interior "tenon" tongue connected to a top-layer plate (Fig. 3).
- **Parasitic $C^{TS}$ reduction:** Simply aligning the tenon's topmost layer with the outer edge of the mortise causes large fringing $C^{TS}$ (Fig. 3(a)). Shrinking the tenon top layer inward eliminates fringing to the substrate such that $C^{TS} \approx 0$ in commercial parasitic extraction (Fig. 3(b)).
- **Reliability enhancement:** Instead of a single via per layer on the tenon tongue (Fig. 3(b)), **four vias per layer** are used for the tenon stack (Fig. 3(c)) to improve electromigration/via reliability.

### 2. Multiple-Tenon vs. Single-Tenon Sizing
- **Single-tenon sizing (Fig. 4(a),(c)):** Expands one tenon horizontally. Because lateral electric field is only along the outer perimeter, capacitance density *decreases* as area grows (Fig. 5).
- **Multiple-tenon sizing (Fig. 4(b),(d)):** Duplicates minimum mortise-tenon cells and merges adjacent mortise walls. Capacitance density *increases slightly* with area (Fig. 5), so multiple-tenon sizing is adopted for the SAR ADC flow.

### 3. Common-Centroid Placement, Routing, and Progressive ILP
- **Placement & base routing:** Uses simulated annealing placement and bipartite-matching trunk wire planning from [2], [3], connected-component bottom-plate routing, and minimum-spanning-tree (MST) top-plate routing (Fig. 6).
- **Multi-layer overlap routing patterns (Fig. 7):** Replaces the non-overlap pattern of [3] (which is unnecessary and infeasible at small unit sizes) with **layer-selectable overlap patterns** ($l \in \{1, \dots, N-1\}$) where the bottom-plate wire routes on different metal layers beneath the top-plate wire, yielding distinct $C_{\text{overlap}, l}^{TB}$ values to tune capacitor ratios.
- **ILP formulation:** For an $n$-bit SAR ADC with $N$ metal layers, ideal ratios $R_i$, and $P_{\text{overlap}}^{C_i}$ overlap routing patterns per capacitor $C_i$, binary variable ${}^l p_j^{C_i} \in \{0, 1\}$ selects metal layer $l$ for the $j$-th bottom-plate connection of $C_i$:

$$\min \sum_{i=0}^{n} \left| \tilde{C}_i - R_i \cdot \tilde{C}_{\text{unit}} \right|$$

$$\text{s.t.} \quad \sum_{l=1}^{N-1} {}^l p_j^{C_i} = 1 \quad \forall (i, j) \in \{1, \dots, n\} \times \{1, \dots, P_{\text{overlap}}^{C_i}\}$$

$$\tilde{C}_i = \sum_{j=1}^{P_{\text{overlap}}^{C_i}} \sum_{l=1}^{N-1} \left( C_i + C_{\text{overlap}, l}^{TB} \cdot {}^l p_j^{C_i} \right)$$

| Symbol | Meaning |
|--------|---------|
| $\tilde{C}_i$ | Estimated total capacitance of the $i$-th ratioed capacitor |
| $R_i$ | Ideal binary weight ratio of capacitor $C_i$ |
| $\tilde{C}_{\text{unit}}$ | Slack variable dynamically adjusting the target unit capacitance |
| $N$ | Number of available metal layers |
| $P_{\text{overlap}}^{C_i}$ | Number of overlap routing patterns in capacitor $C_i$ |
| ${}^l p_j^{C_i}$ | Binary variable selecting layer $l$ for the $j$-th bottom-plate connection of $C_i$ |
| $C_i$ | Simulated unit capacitor value |
| $C_{\text{overlap}, l}^{TB}$ | Top-to-bottom parasitic capacitance for an overlap pattern on layer $l$ |

- **Progressive sizing loop:** If the ILP solution fails $|\text{DNL}| \le 0.5\text{ LSB}$ or $|\text{INL}| \le 0.5\text{ LSB}$, each unit capacitor is sized up by one unit in width and height using the multiple-tenon method (e.g., Fig. 3(c) $\to$ Fig. 4(d)), and the ILP is re-solved until DNL/INL pass.

## Experimental setup

- **Implementation:** C++ on an Intel Xeon 16-core CPU @ 2.4 GHz with 48 GB RAM.
- **Process node & metal stack:** TSMC 180 nm process; mortise-tenon MOM uses 5 metal layers (M1–M5) for both capacitor structure and routing; baseline MIM [3] uses 2 metal layers (M5–M6) for the capacitor and 3 layers for routing.
- **Parasitic extraction:** Capacitance and $C^{TS}$ extracted using a commercial parasitic extraction/simulation tool.
- **Benchmarks:** Six binary-weighted SAR ADC capacitor arrays from 6-bit to 10-bit (Table III lists 6b, 7b, 8b, 9b, 10b — 5 circuits, 64 to 1024 unit capacitors; text on p. 5 says "Six sets" while Table III and Table IV report 5 circuits: 6b–10b).
- **Baselines:** Lin et al. [3] with MIM capacitors (Table IV, Fig. 8); Liu et al. [4] MLS MOM capacitor (Table II unit cell, Fig. 9 placement metrics $M$ and $L$ from [9]).

## Results summary

- **Unit-cell density (Table II):** Minimum mortise-tenon MOM ($2.22 \times 2.22\text{ }\mu\text{m}^2$, $1.40\text{ fF}$) achieves $0.283\text{ fF}/\mu\text{m}^2$ with $C^{TS} \approx 0$, outperforming MIM ($0.262\text{ fF}/\mu\text{m}^2$, $8.80 \times 8.80\text{ }\mu\text{m}^2$) and MLS MOM [4] ($0.233\text{ fF}/\mu\text{m}^2$, $3.33 \times 3.33\text{ }\mu\text{m}^2$).
- **6b–10b SAR ADC array comparison vs. [3] (Table IV):** Across all five benchmarks (6b–10b), both flows meet $|\text{DNL}_{\max}| \le 0.5\text{ LSB}$ and $|\text{INL}_{\max}| \le 0.5\text{ LSB}$. On average, the proposed flow achieves **$67\%$ smaller $C_{\text{unit}}$** (ratio 0.33), **$71\%$ smaller layout area** (ratio 0.29), and **$33\%$ lower power** (ratio 0.67), with runtime within a few seconds for the largest (10b) circuit.
- **9-bit placement comparison vs. [4] (Fig. 9):** Achieves lower systematic mismatch ($M = 1.179$ vs. $8.161$) and higher spatial correlation/dispersion ($L = 36.990$ vs. $31.284$), indicating stronger resistance to process variation.

## Contributions

- Comprehensive comparison of MIM and five MOM capacitor structures (IPW, woven, PSW, VB, MLS) for SAR ADC arrays in terms of density, $C^{TS}$, and routability.
- Novel **mortise-tenon MOM unit capacitor structure** with top-layer tenon shrinking ($C^{TS} \approx 0$) and 4-via-per-layer tenon reliability enhancement.
- Analysis and comparison of **single-tenon vs. multiple-tenon sizing**, demonstrating that multiple-tenon sizing preserves/slightly increases capacitance density as $C_{\text{unit}}$ scales up.
- **Progressive ILP-based dynamic capacitor sizing and multi-layer overlap parasitic matching** method integrated with common-centroid placement and routing, achieving 67% smaller $C_{\text{unit}}$, 71% smaller area, and 33% lower power than [3] across 6b–10b SAR ADCs.

## Innovations

- **3D self-shielded mortise-tenon geometry with recessed top-layer tenon:** Unlike MLS [4] which fully encloses the top plate (hurting density and top-plate routing), the open-top mortise with a recessed tenon top layer achieves $C^{TS} \approx 0$ while keeping top-plate interconnects directly accessible on the upper metal layer.
- **Multiple-tenon wall merging for scalable density:** Merging adjacent mortise walls when tiling unit cells avoids the perimeter-to-area density roll-off of single-tenon scaling.
- **ILP layer-assignment for $C^{TB}$ matching:** *Analysis:* Replacing the stochastic genetic algorithm and area-hungry non-overlap patterns in [3] with an exact ILP over metal-layer overlap patterns ($C_{\text{overlap}, l}^{TB}$) turns parasitic matching into a deterministic, few-second optimization compatible with small MOM unit cells.

## Limitations and future work

- **No silicon fabrication / measurement:** Results are based on commercial parasitic extraction and layout metrics (DNL/INL from capacitance ratios, switching power, $M/L$); no fabricated chip measurements or Monte Carlo random-mismatch simulations are reported.
- **Single process node:** Evaluated only in TSMC 180 nm (5 metal layers M1–M5); behavior in advanced FinFET/nanosheet nodes with stricter metal-density, DRC, and via-enclosure rules is not tested.
- **Baseline coverage in Table IV:** Direct full-array comparison is only against MIM [3]; MLS [4] could not be compared for full layout/area/power because [4] lacked an automated sizing and layout flow.
- **Text discrepancy:** Section V states "Six sets of binary weighted capacitors... ranging from 6 to 10 bits", whereas 6 to 10 bits is 5 sets (6b, 7b, 8b, 9b, 10b), matching Tables III and IV.

## Research opportunity

1. **Gap from prior art:** Prior MOM structures either suffered large $C^{TS}$ (IPW, woven, PSW, VB) [14], [15] or sacrificed density and top-plate routability via full enclosure (MLS [4]), while automated SAR DAC routers [3] assumed MIM capacitors and relied on genetic algorithms with non-overlap patterns.
2. **Gap from this paper:** The mortise-tenon cell is only demonstrated in 180 nm CMOS with 5 metal layers, lacks a closed-form analytical capacitance/parasitic model (relying on commercial extraction per size), and does not evaluate random mismatch ($\sigma(\Delta C / C)$) or post-layout transient ADC SNDR/SFDR.
3. **Concrete opportunities:**
   - *Analysis:* **Fractal / multi-scale mortise-tenon hybrids:** Combine the recessed-tenon $C^{TS} \approx 0$ shielding concept with fractal (Peano/Hilbert/recursive) lateral fingers inside the mortise cavity to push density beyond $0.283\text{ fF}/\mu\text{m}^2$ while preserving $C^{TS} \approx 0$.
   - *Analysis:* **Analytical + EM surrogate modeling:** Derive a closed-form or surrogate capacitance/parasitic model for parameterized mortise-tenon arrays (varying tenon count, metal layer count, and recess margin) so ILP sizing does not require pre-characterizing every discrete size in a commercial extractor.
   - *Analysis:* **1–3 layer & advanced-node adaptation:** Evaluate whether a 3-layer or 4-layer mortise-tenon variant retains $C^{TS} \approx 0$ and high density in constrained metal stacks or advanced nodes (e.g., 28 nm / 65 nm) where M1–M2 pitch differs from M3–M5.
   - *Analysis:* **Differential / split-capacitor SAR DAC extension:** Extend the ILP layer-assignment formulation to differential and bridge-capacitor SAR DACs, incorporating $C^{BB}$ and $C^{BS}$ constraints alongside $C^{TB}$.

## Pros and cons

### Pros

- **Strong practical area and power gains:** Achieves 71% area reduction and 33% power reduction over [3] across 6b–10b SAR ADCs without requiring an extra MIM mask.
- **Clean co-design of unit cell and EDA flow:** Bridges device-level 3D MOM geometry (recessed tenon + 4-via reliability + wall-merged multiple-tenon sizing) with fast, deterministic ILP routing-layer parasitic matching.
- **Superior placement uniformity:** Demonstrates substantially lower systematic mismatch ($M = 1.179$ vs. $8.161$) and higher spatial dispersion ($L = 36.990$ vs. $31.284$) than [4] on a 9-bit array.

### Cons

- **No silicon or Monte Carlo mismatch validation:** *Analysis:* DNL/INL and power are derived from extracted nominal capacitances; random process variation and comparator/switch parasitics in silicon are unverified, especially for ultra-small $7.29\text{ fF}$–$27.79\text{ fF}$ unit cells.
- **Single-node (180 nm) evaluation:** *Analysis:* Relying on M1–M5 for a single unit cell leaves fewer lower metal layers free for local digital/clock routing underneath or adjacent to the DAC array compared to M5–M6 MIM.
- **Discrete unit-sizing granularity:** *Analysis:* Sizing up by integer multiples of the unit cell (width and height by +1 unit) forces coarse jumps in $C_{\text{unit}}$ (e.g., $7.29 \to 15.88 \to 27.79\text{ fF}$ in Table IV), which may over-design area when only slight extra $C_{\text{unit}}$ is needed for DNL/INL convergence.

## Benchmarks and tables

### Table I: Comparison of density and top plate to substrate parasitic capacitance $C^{TS}$ for the MIM capacitor and MOM capacitor with the structures of interdigitated parallel wires (IPW), woven, parallel stacked wires (PSW), vertical bars (VB), and multi-layer sandwich (MLS).

Source page 2.  
Image: [table_i.png](./tables/table_i.png) (image-only transcription; verified against PNG).

| Structure | MIM | IPW | Woven | PSW | VB | MLS |
|-----------|-----|-----|-------|-----|----|-----|
| Density | Low | Medium | Medium | High | High | Medium |
| $C^{TS}$ | Small | Large | Large | Large | Large | Small |
| Routibility | High | Medium | Medium | Medium | Low | Medium |

*(Note: "Routibility" preserves the exact spelling printed in Table I of the paper.)*

### Table II: Comparison of unit capacitor characteristics for MIM, multi-layer sandwich (MLS) MOM [4], and mortise-tenon MOM capacitors. (All unit capacitors are of minimum area according to design rules of the TSMC 180 nm process.)

Source page 3.  
Image: [table_ii.png](./tables/table_ii.png) (image-only transcription; verified against PNG).

| Structure | MIM | MLS [4] | Mortise-Tenon |
|-----------|-----|---------|---------------|
| Capacitance (fF) | 20.28 | 2.59 | 1.40 |
| Area ($\mu\text{m} \times \mu\text{m}$) | $8.80 \times 8.80$ | $3.33 \times 3.33$ | $2.22 \times 2.22$ |
| Metal layers | M5–M6 | M1–M5 | M1–M5 |
| Density ($\text{fF}/\mu\text{m}^2$) | 0.262 | 0.233 | 0.283 |
| $C^{TS}$ (fF) | $\approx 0$ | $\approx 0$ | $\approx 0$ |

### Table III: The benchmark circuits.

Source page 5.  
Image: [table_iii.png](./tables/table_iii.png) (image-only transcription; verified against PNG).

| Circuit | # of Cap. | Capacitor Ratio | # of Unit Cap. |
|---------|-----------|-----------------|----------------|
| SAR_ADC_6b | 7 | 1 : 1 : 2 : 4 : 8 : 16 : 32 | 64 |
| SAR_ADC_7b | 8 | 1 : 1 : 2 : 4 : 8 : 16 : 32 : 64 | 128 |
| SAR_ADC_8b | 9 | 1 : 1 : 2 : 4 : 8 : 16 : 32 : 64 : 128 | 256 |
| SAR_ADC_9b | 10 | 1 : 1 : 2 : 4 : 8 : 16 : 32 : 64 : 128 : 256 | 512 |
| SAR_ADC_10b | 11 | 1 : 1 : 2 : 4 : 8 : 16 : 32 : 64 : 128 : 256 : 512 | 1024 |

### Table IV: Comparison of unit capacitance, total layout area of the capacitor array, maximum absolute DNL and INL, and power consumption of the capacitor network in each SAR ADC based on Lin et al.’s approach with MIM capacitors [3] and our approach with mortise-tenon MOM capacitors.

Source page 6.  
Image: [table_iv.png](./tables/table_iv.png) (image-only transcription; verified against PNG).

| Circuit Name | MIM [3] $C_{\text{unit}}$ (fF) | MIM [3] Area ($\mu\text{m}^2$) | MIM [3] $\text{DNL}_{\max}$ (LSB) | MIM [3] $\text{INL}_{\max}$ (LSB) | MIM [3] Power (nW) | Ours $C_{\text{unit}}$ (fF) | Ours Area ($\mu\text{m}^2$) | Ours $\text{DNL}_{\max}$ (LSB) | Ours $\text{INL}_{\max}$ (LSB) | Ours Power (nW) |
|--------------|-------------------------------|----------------------------------|------------------------------------|------------------------------------|--------------------|----------------------------|-----------------------------|---------------------------------|---------------------------------|-----------------|
| SAR_ADC_6b | 28 | 7077.60 | 0.211 | 0.363 | 45.63 | 7.29 | 2195.16 | 0.117 | 0.480 | 35.69 |
| SAR_ADC_7b | 39 | 19201.52 | 0.263 | 0.357 | 56.96 | 15.88 | 8234.69 | 0.220 | 0.342 | 47.21 |
| SAR_ADC_8b | 51 | 37579.66 | 0.132 | 0.403 | 82.34 | 15.88 | 14997.01 | 0.050 | 0.494 | 50.98 |
| SAR_ADC_9b | 73 | 94011.19 | 0.137 | 0.212 | 112.60 | 27.79 | 46808.54 | 0.218 | 0.350 | 67.46 |
| SAR_ADC_10b | 100 | 275727.71 | 0.297 | 0.189 | 137.55 | 27.79 | 104402.21 | 0.239 | 0.451 | 73.05 |
| **Comparison** | **1** | **1** | | | **1** | **0.33** | **0.29** | | | **0.67** |

## Figures

### Figure 1: The comparator and capacitor network of a SAR ADC with layout parasitics [3].

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Schematic of an N-bit binary-weighted SAR ADC capacitive DAC showing the four layout parasitic components ($C^{TB}$, $C^{TS}$, $C^{BS}$, and $C^{BB}$) that impact linearity and $V_{\text{REF}}$ stability.*

### Figure 2: (a) MIM capacitor. (b) MOM capacitor: interdigitated parallel wires. (c) MOM capacitor: woven. (d) MOM capacitor: parallel stacked wires. (e) MOM capacitor: vertical bars. (f) MOM capacitor: multi-layer sandwich.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: 3D structural comparison of MIM and five MOM capacitor topologies, illustrating how unshielded MOM structures (b)–(e) incur significant top-plate-to-substrate parasitic $C^{TS}$ whereas MIM (a) and MLS (f) shield it.*

### Figure 3: The proposed mortise-tenon structure, (a) without parasitic reduction and reliability consideration, (b) with parasitic reduction but without reliability consideration, and (c) with both parasitic reduction and reliability consideration.

![Figure 3](./figures/figure_03.png)

*Page 3. Interpretation: Evolution of the proposed mortise-tenon MOM unit cell from the baseline structure (a) to recessed top-layer tenon for $C^{TS}$ reduction (b) and four-via-per-layer tenon stack for reliability enhancement (c).*

### Figure 4: (a)(c) Cross section and layout of a sized unit capacitor with a single large tenon. (b)(d) Cross section and layout of a sized unit capacitor with multiple small tenons.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Cross-sectional diagrams and physical layouts contrasting single-tenon horizontal expansion (a),(c) against wall-merged multiple-tenon tiling (b),(d) when sizing up a unit capacitor.*

### Figure 5: Comparison of capacitance when sizing up a mortise-tenon unit capacitor with single tenon and multiple tenons.

![Figure 5](./figures/figure_05.png)

*Page 4. Interpretation: Plot of capacitance (fF) versus area ($\mu\text{m}^2$) showing linear/super-linear scaling for multiple-tenon sizing versus sub-linear density degradation for single-tenon sizing.*

### Figure 6: Stick diagram layout of a common-centroid unit capacitor array in a 6-bit SAR ADC generated using the placement and detail routing method in [3]. The dashed circles show different top and bottom plate routing patterns.

![Figure 6](./figures/figure_06.png)

*Page 4. Interpretation: 8×8 common-centroid placement and MST/connected-component routing stick diagram for a 6-bit SAR ADC, highlighting distinct adjacent-cell routing patterns with dashed circles.*

### Figure 7: Routing patterns between two adjacent unit capacitors in a capacitor array. (a)(b)(c) Overlapped top plate and bottom plate routing wires with different metal layers of the bottom plate routing wire. (d) Non-overlapped top plate and bottom plate routing wires. (e) A single top plate routing wire when the two unit capacitors belong to different capacitors in a SAR ADC.

![Figure 7](./figures/figure_07.png)

*Page 5. Interpretation: Five inter-cell routing configurations illustrating how routing the bottom-plate wire on different metal layers (a)–(c) yields tunable $C_{\text{overlap},l}^{TB}$ values without needing the non-overlap pattern (d).*

### Figure 8: The layouts of the capacitor network in a 9-bit SAR ADC based on (a) the approach in [3] with MIM capacitors, and (b) our approach with mortise-tenon MOM capacitors.

![Figure 8](./figures/figure_08.png)

*Page 5. Interpretation: Side-by-side 9-bit SAR ADC capacitor array layouts comparing the $290.4 \times 323.73\text{ }\mu\text{m}^2$ MIM array [3] (a) against the compact $206.82 \times 226.33\text{ }\mu\text{m}^2$ mortise-tenon MOM array (b).*

### Figure 9: Comparison of two different placements of the capacitor network in a 9-bit SAR ADC, as well as the corresponding systematic mismatch (M) and spatial correlation (L). (a) The placement given in [4]. (b) The placement based on our approach.

![Figure 9](./figures/figure_09.png)

*Page 6. Interpretation: 9-bit capacitor array placement grids showing that the proposed common-centroid placement (b) reduces systematic mismatch $M$ from $8.161$ to $1.179$ and increases spatial correlation $L$ from $31.284$ to $36.990$ relative to [4] (a).*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. R. J. Baker, *CMOS Circuit Design, Layout, and Simulation*, 3rd ed. Wiley-IEEE Press, 2010. DOI: [10.1002/9780470891179](https://doi.org/10.1002/9780470891179) — `[resolved]`
2. M. P.-H. Lin, Y.-T. He, V. W.-H. Hsiao, R.-G. Chang, and S.-Y. Lee, "Common-centroid capacitor layout generation considering device matching and parasitic minimization," *IEEE TCAD*, vol. 30, no. 23, pp. 32–45, Jul. 2013. DOI: not found — `[unresolved]` (Crossref 429 rate limit)
3. M. P.-H. Lin, V. W.-H. Hsiao, and C.-Y. Lin, "Parasitic-aware sizing and detailed routing for binary-weighted capacitors in charge-scaling DAC," in *Proc. DAC*, 2014, pp. 165:1–165:6. DOI: [10.1109/dac.2014.6881492](https://doi.org/10.1109/dac.2014.6881492) — `[resolved]`
4. C. C. Liu, S. J. Chang, G. Y. Huang, and Y. Z. Lin, "A 10-bit 50-MS/s SAR ADC with a monotonic capacitor switching procedure," *IEEE JSSC*, vol. 45, no. 4, pp. 731–740, Apr. 2010. DOI: [10.1109/jssc.2010.2042254](https://doi.org/10.1109/jssc.2010.2042254) — `[resolved]`
5. G. Y. Huang, S. J. Chang, C. C. Liu, and Y. Z. Lin, "10-bit 30-MS/s SAR ADC using a switchback switching method," *IEEE TVLSI*, vol. 21, no. 3, pp. 584–588, Mar. 2013. DOI: not found — `[unresolved]` (Crossref 429 rate limit)
6. W. Hu, Y. T. Liu, T. Nguyen, D. C. Lie, and B. P. Ginsburg, "An 8-bit single-ended ultra-low-power SAR ADC with a novel DAC switching method and a counter-based digital control circuitry," *IEEE TCAS-I*, vol. 60, no. 7, pp. 1726–1739, Jul. 2013. DOI: [10.1109/tcsi.2012.2230587](https://doi.org/10.1109/tcsi.2012.2230587) — `[resolved]`
7. K. H. Chiang, S. J. Chang, G. Y. Huang, and Y. Z. Lin, "A 10b 100ks/s SAR ADC with charge recycling switching method," in *Proc. A-SSCC*, 2014, pp. 329–332. DOI: [10.1109/asscc.2014.7008927](https://doi.org/10.1109/asscc.2014.7008927) — `[resolved]`
8. D. Osipov and S. Paul, "Two-step reset method for energy-efficient SAR ADC switching schemes," *Electronics Letters*, vol. 52, no. 10, pp. 816–817, 2016. DOI: [10.1049/el.2016.0890](https://doi.org/10.1049/el.2016.0890) — `[resolved]`
9. C.-W. Lin, J.-M. Lin, Y.-C. Chiu, C.-P. Huang, and S.-J. Chang, "Mismatch-aware common-centroid placement for arbitrary-ratio capacitor arrays considering dummy capacitors," *IEEE TCAD*, vol. 31, no. 12, pp. 1789–1802, Dec. 2012. DOI: [10.1109/tcad.2012.2204993](https://doi.org/10.1109/tcad.2012.2204993) — `[resolved]`
10. Y. Li, Z. Zhang, D. Chua, and Y. Lian, "Placement for binary-weighted capacitive array in SAR ADC using multiple weighting methods," *IEEE TCAD*, vol. 33, no. 9, pp. 1277–1287, Sep. 2014. DOI: [10.1109/tcad.2014.2323217](https://doi.org/10.1109/tcad.2014.2323217) — `[resolved]`
11. K.-H. Ho, H.-C. Ou, Y.-W. Chang, and H.-F. Tsao, "Coupling-aware length-ratio-matching routing for capacitor arrays in analog integrated circuits," *IEEE TCAD*, vol. 34, no. 2, pp. 161–172, Feb. 2015. DOI: [10.1109/tcad.2014.2379656](https://doi.org/10.1109/tcad.2014.2379656) — `[resolved]`
12. C. F. T. Soares and A. Petraglia, "Automatic placement to improve capacitance matching using a generalized common-centroid layout and spatial correlation optimization," *IEEE TCAD*, vol. 34, no. 10, pp. 1691–1695, Oct. 2015. DOI: [10.1109/tcad.2015.2419624](https://doi.org/10.1109/tcad.2015.2419624) — `[resolved]`
13. H. Habal, F. Burcea, and H. Graeb, "Procedural capacitor placement in differential charge-scaling converters by nonlinearity analysis," in *Proc. DAC*, 2016, pp. 102:1–102:6. DOI: [10.1145/2897937.2898073](https://doi.org/10.1145/2897937.2898073) — `[resolved]`
14. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE JSSC*, vol. 37, no. 3, pp. 384–393, Mar. 2002. DOI: [10.1109/4.987091](https://doi.org/10.1109/4.987091) — `[resolved]`
15. P. J. A. Harpe, C. Zhou, Y. Bi, N. P. van der Meijs, X. Wang, K. Philips, G. Dolmans, and H. de Groot, "A 26 uW 8 bit 10 MS/s asynchronous SAR ADC for low energy radios," *IEEE JSSC*, vol. 46, no. 7, pp. 1585–1595, Jul. 2011. DOI: [10.1109/jssc.2011.2143870](https://doi.org/10.1109/jssc.2011.2143870) — `[resolved]`

## Extraction notes

- Pass 0: scaffold; `audit_manifest.json` and `figures_manifest.json` present (6 pages, 9 figures, 4 tables). Skipped `capture_tables.py` because `pdfplumber` hangs on the dense vector layout; manually clipped Tables I–IV with `render_pdf_clip.py` and wrote `tables/tables_manifest.json` (`extraction_method: "image_only"`, `needs_manual_review: true`).
- Pass 1: initial draft (UTF-8).

### Pass 2 audit log:

- Page 1: Verified title, authors (Nai-Chen Chen, Pang-Yen Chou, Helmut Graeb, Mark Po-Hung Lin), affiliations (National Chung Cheng University, Technical University of Munich), IEEE copyright line (`978-3-9815370-8-6/17/$31.00 ©2017 IEEE`), abstract, Section I (Introduction), and Fig. 1 caption/embedding.
- Page 2: Verified Fig. 2 (a)–(f) caption/embedding, Section II (MIM, IPW, woven, PSW, VB, MLS), Table I caption and all 6 columns × 4 rows, and Section III-A1 start (DATE 2017 p. 1758).
- Page 3: Verified Fig. 3 (a)–(c) caption/embedding, Table II caption and all 3 columns × 6 rows, Section III-A2 (4-via reliability), Section III-B (single vs. multiple tenon), Fig. 4 (a)–(d) caption/embedding, and Section IV-A start (p. 1759).
- Page 4: Verified Fig. 5 caption/embedding, Fig. 6 caption/embedding, Section IV-A completion, and Section IV-B (routing patterns + ILP formulation Eq. (1) and progressive sizing loop) (p. 1760).
- Page 5: Verified Fig. 7 (a)–(e) caption/embedding, Section V (Experimental Results, C++ / Xeon 16-core 2.4 GHz / 48 GB, TSMC 180 nm, 67% smaller $C_{\text{unit}}$, 71% smaller area, 33% less power), Table III (5 benchmark circuits 6b–10b), Fig. 8 (a)–(b) caption/embedding, and Section VI (Conclusions) (p. 1761).
- Page 6: Verified Table IV caption and all 11 columns × 7 rows (including Comparison row), Fig. 9 (a)–(b) caption/embedding ($M=8.161, L=31.284$ vs. $M=1.179, L=36.990$), and all 15 references `[1]`–`[15]` (p. 1762).

### Pass 3 accuracy audit:

- Verified: Author names/order/affiliations, venue (`2017 Design, Automation & Test in Europe (DATE)`, pp. 1757–1762), all 9 figure captions and visual PNGs, all 4 tables cell-by-cell against clipped PNGs, ILP equation symbols/bounds, and all 15 references.
- Corrected: Re-clipped `table_i.png` and `table_ii.png` (earlier auto-clips captured Fig. 2/3 captions above the tables instead of the table bodies below); created clean manual clips (`z_manual`) for Figs. 1, 5, 8, and 9 to eliminate title bleed (Fig. 1), right/bottom axis clipping (Fig. 5), left/bottom dimension clipping (Fig. 8), and Table IV bleed (Fig. 9). Noted the paper's internal text discrepancy ("Six sets" in Section V vs. 5 circuits 6b–10b in Tables III–IV).

### Pass 3: Table extraction

- `capture_tables.py` was not run due to `pdfplumber` hanging on dense vector layout. All 4 tables (`table_i.png` through `table_iv.png`) were clipped directly from `paper.pdf` via `render_pdf_clip.py` (`extraction_method: "image_only"`, `needs_manual_review: true` in `tables/tables_manifest.json`) and manually transcribed and verified cell-by-cell against the PNGs.

### Pass 3: Figure selection

- Fig. 1: `z_manual` — manual clip (`[305, 186, 555, 292]`) includes full $C^{TS}$ parasitic on left and excludes title/author text (`a_column_vector` clipped $C^{TS}$ and included title).
- Fig. 2: `b_full_width_vector` — confirmed; includes all 6 panels (a)–(f) and Top/Bottom plate legend.
- Fig. 3: `b_full_width_vector` — confirmed; includes all 3 panels (a)–(c) with 3D views, cross sections, and layouts.
- Fig. 4: `a_column_vector` — confirmed; includes all 4 panels (a)–(d) without column bleed.
- Fig. 5: `z_manual` — manual clip (`[45, 45, 308, 175]`) includes full `Area (um^2)` label and x-axis tick labels (`a_column_vector` clipped the right-edge `Area` label).
- Fig. 6: `a_column_vector` — switched from `z_page_inset`; clean 8×8 stick diagram without page bleed.
- Fig. 7: `b_full_width_vector` — switched from `z_page_inset`; clean 5-panel routing pattern diagram without page bleed.
- Fig. 8: `z_manual` — manual clip (`[306, 210, 564, 384]`) includes full `323.73 um` vertical dimension label and `(a)`/`(b)` sublabels.
- Fig. 9: `z_manual` — manual clip (`[50, 208, 564, 426]`) includes both 9-bit placement grids `(a)`/`(b)` and $M$/$L$ metrics while excluding Table IV above it.

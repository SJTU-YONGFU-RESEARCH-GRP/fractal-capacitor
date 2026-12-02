# Matched-Routing Common-Centroid 3-D MOM Capacitors for Low-Power Data Converters

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Pang-Yen Chou, Nai-Chen Chen, Mark Po-Hung Lin, and Helmut Graeb |
| Affiliations | Institute for Electronic Design Automation, Technical University of Munich, 80333 Munich, Germany (P.-Y. Chou, H. Graeb); Department of Electrical Engineering & Advanced Institute of Manufacturing with Hightech Innovations, National Chung Cheng University, Chiayi 621, Taiwan (N.-C. Chen, M. P.-H. Lin) |
| Venue | IEEE Transactions on Very Large Scale Integration (VLSI) Systems |
| Venue type | journal |
| Year | 2017 |
| Volume / issue / pages | Vol. 25, No. 8, pp. 2234–2247 (August 2017) |
| Paper DOI | [10.1109/TVLSI.2017.2687980](https://doi.org/10.1109/TVLSI.2017.2687980) |
| arXiv | Not reported |
| URL | https://ieeexplore.ieee.org/document/7900350 |
| Keywords | Analog, automation, capacitor, design, layout |
| Open access | No (IEEE copyrighted) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- **Problem:** Traditional MIM capacitors have high mask cost and large minimum capacitance (several fF), while existing 3-D MOM structures (multilayer sandwich, parallel stacked wires) suffer from suboptimal density, high aspect ratios, or unroutable/unmatched routing parasitics when automated with place-then-route flows.
- **Method:** Proposes a reliability-enhanced, low-fringing-parasitic Vertical Bars (VB) 3-D MOM unit capacitor with two Layer-1 vertical trunks per column, a routing tree/forest data structure (6 cell types, 3 trunk types), a guaranteed-legal **route-then-place** synthesis flow with simulated-annealing perturbation, and matched-parasitic Layer-$N$ top-plate routing ($C_{i,H}^{TB} = C_{i,V}^{TB}$).
- **Results:** In 0.18-$\mu$m CMOS (6- to 10-bit SAR ADCs), achieves 1.02 fF unit capacitance, 0.462 fF/$\mu\text{m}^2$ density (1.67$\times$ multilayer sandwich, 3.12$\times$ parallel stacked wires), lowest top-plate-to-substrate parasitic $\Sigma C^{TS}$ (6.012 fF at 9-bit vs. 23.61 fF and 21.80 fF), lowest systematic mismatch $M$, highest spatial correlation $L$, and runtime under 1 s for up to 7-bit (34.52 s for 10-bit).
- **Why it matters:** Enables automated, DRC-regular, parasitic-matched common-centroid MOM capacitor array synthesis for ultra-low-power data converters without requiring dedicated MIM layers.

## Problem statement

In charge-scaling DACs and SAR ADCs, conversion linearity depends critically on the precision of binary-weighted capacitor ratios ($1 : 1 : 2 : 4 : \dots : 2^{n-1}$) including their top-plate-to-bottom-plate routing parasitics ($C_i + C_i^{TB}$), while top-plate-to-substrate parasitic capacitance ($C^{TS}$) couples substrate noise to the comparator input node $V_X$. Furthermore, SAR ADC switching power is proportional to the unit capacitance value, and the capacitor array often dominates converter silicon area.

While 3-D metal-oxide-metal (MOM) Vertical Bars (VB) structures offer the highest capacitance density and sub-femtofarad unit capacitance in standard CMOS without extra MIM masks, they are extremely difficult to place and route automatically. Because routing wires in MOM arrays have dimensions comparable to the unit capacitors themselves, routing-induced parasitics strongly perturb capacitor ratios, and strict Layer-1/Layer-2 routing track limits (only two vertical trunks per column) render most placements produced by traditional place-then-route tools unroutable.

## Motivation

- **Cost and scaling limits of MIM:** MIM capacitors require dedicated metal and high-$k$ insulator masks unavailable in many standard CMOS processes and are foundry-limited to several femtofarads minimum capacitance.
- **Lateral matching and power flexibility:** Lateral MOM capacitors leverage Pelgrom's inverse-area law across multiple metal layers (where metal thickness is typically 2–3$\times$ minimum width) and allow capacitance reduction by widening plate spacing without altering vertical dielectric thickness, enabling lower power while preserving matching.
- **Lithography-driven random mismatch:** Because MOM capacitors are defined laterally by photolithography (line-edge roughness), local random mismatch dominates over linear gradients, making high unit-capacitor dispersion (spatial correlation) essential alongside common-centroid symmetry.
- **Lack of MOM layout automation:** Prior automated common-centroid tools targeted MIM capacitors and used place-then-route flows that fail under MOM's tight routing-resource constraints.

## Prior art

- **Common-centroid MIM placement & routing:** Early works focused on common-centroid placement for systematic/random mismatch [4], [11], [15], [20], [22]; later tools added routing estimation [10], [12] and parasitic-aware sizing/matching [13] for MIM arrays, but assume dedicated routing layers and fail when applied to 3-D VB MOM structures (e.g., [12] requires $>2$ vertical tracks per column, as shown in Fig. 6).
- **MOM unit capacitor topologies:**
  - *Aparicio & Hajimiri [2]:* Surveyed parallel-plate, quasi-fractal, woven, and vertical bars (VB) structures, identifying VB as highest density, while noting quasi-fractal complicates masks at scaled nodes and woven has hard-to-avoid routing fringing.
  - *Liu et al. [14]:* Multilayer sandwich structure encapsulating the top plate inside the bottom plate to reduce $C^{TS}$, at the cost of larger unit area (3.3 $\times$ 3.3 $\mu\text{m}^2$) and lower density (0.277 fF/$\mu\text{m}^2$).
  - *Harpe et al. [7], [8]:* Parallel stacked wires forming an interdigitated array using only the top two metal layers to minimize $C^{TS}$, resulting in long, narrow aspect ratios (e.g., 1146.04 $\times$ 19.14 $\mu\text{m}^2$ at 10-bit), lower density (0.148 fF/$\mu\text{m}^2$), and large systematic mismatch ($>100\%$ for 8–10 bit).

## Category of work

Primary: `circuit-design`  
Secondary: `layout-synthesis-algorithm`  
Note: 3-D Vertical Bars (VB) MOM unit capacitor topology and route-then-place common-centroid layout automation for low-power SAR ADCs.

## Method / approach

### 1. Matched-Routing-Parasitic 3-D VB Unit Capacitor Structure
- **Layer assignment:** Layer $N$ (topmost) is used for top-plate routing (farthest from substrate to minimize $C^{TS}$). Layers 1 and 2 (bottommost) are reserved for bottom-plate routing (vertical trunks in Layer 1, horizontal connections in Layer 2). Middle layers (3 to $N-1$) form the regular 3-D VB array.
- **Fringing minimization:** Instead of alternating single top/bottom bars (which caused $\sim 12\%$ fringing capacitance $C_{f1}^{TB}$ from top plate to Layer 1), each unit merges two top-plate bars in the middle flanked by two bottom-plate bars on the sides, reducing $C_{f2}^{TB}$ to nearly zero.
- **Reliability & regularity:** Each unit is widened 2$\times$ to support double vias between all adjacent layers and provide **dual vertical trunks** in Layer 1 per column. Dummy capacitors are placed on the edges for uniform boundary surroundings and CMP density uniformity.
- **Routing constraints:** Horizontal connections in Layer 2 are restricted to within the same row, and only in alternating directions by column parity (odd columns connect left, even columns connect right) to prevent branching chains and preserve row-swapping. Vertical connections in Layer 1 are limited to at most 2 distinct capacitors per column.
- **Top-plate parasitic matching:** Every unit capacitor receives exactly one Layer-$N$ top-plate connection (either horizontal or vertical) directly above a bottom-plate connection, keeping $C^{TS}$ near zero and sizing Layer-1/Layer-2 geometries so $C_{i,H}^{TB} = C_{i,V}^{TB}$.

### 2. Routing Tree/Forest Data Structure
- **Cell (Layer 2):** Bottom-plate piece of a unit capacitor. Classified into 6 connection types governing removability: (A) Branch end (removable), (B) Connecting branch (unremovable), (C) Bridging branch (removable), (D) Isolated trunk (removable), (E) Strongly connecting trunk (unremovable), (F) Weakly connecting trunk (removable).
- **Trunk (Layer 1):** Vertical wire spanning array height (2 per column). Classified into 3 types: *Slidable* (can move within a valid range), *Free* (redundant, removable), and *Fixed* (contains Type D cells; sliding range 1).
- **Branch, Routing Tree, Routing Forest:** Horizontally connected homogeneous cells form branches; a trunk plus connected branches forms a tree; a set of homogeneous trees forms a forest.

### 3. Route-Then-Place Synthesis Flow (Left-Half + Point-Symmetric Mirroring)
Because $C_0$ and $C_1$ are single units, they are mirrored symmetrically; only the left half of the array is synthesized and mirrored.

1. **Array dimensions ($H, W$):** Must satisfy routability inequality:
   $$n \ge \log_2 H + 1 + \log_2(\log_2 H - 1)$$
   Aspect ratio chosen near 1: $H = W$ for even $n$, $2H = W$ for odd $n$.
2. **Trunk assignment & pairing (Algorithm 1):** Maximizes minimum degree of freedom across capacitors:
   $$O(t) = \min_{i=2}^{n} \left( \frac{t_i}{2^{i - \log_2 H - 2}} \right)$$
   subject to $t_i \ge 1$ for $i \le \log_2 H + 1$ (underheight capacitors), $t_i \ge 2^{i - \log_2 H - 2}$ otherwise, and $\sum_{i=2}^n t_i = 2^{n - \log_2 H}$. Remaining auxiliary trunks are iteratively halved and assigned to the largest capacitors, then paired in 6 deterministic steps so every column is 100% routable without horizontal connections.
3. **Initial trunk order & placement:** Trunk pairs are ordered from center outward; unit capacitors are distributed evenly across their assigned trunks and shuffled within columns for maximum initial dispersion (all cells start as Type D).
4. **Simulated annealing optimization:** Minimizes weighted systematic mismatch ($M$, linear gradient [20]) and negative spatial correlation ($L$ [15]):
   $$\mathcal{C} = \alpha \times \frac{M - M_{\text{avg}}}{M_{\text{avg}}} + (1 - \alpha) \times \frac{L_{\text{avg}} - L}{L_{\text{avg}}}$$
   with $\alpha \in [0, 1]$ (set small, e.g., $<0.2$, since lateral MOM dimensions reduce linear gradient sensitivity). Five routability-preserving perturbation operations are used: (Op 1) swap two movable heterogeneous cells with adjacent homogeneous cell/trunk ($O(k)$), (Op 2) swap two entire rows ($O(k)$, no type update), (Op 3) swap two slidable/free trunks within mutual sliding ranges ($O(m)$), (Op 4) reassign a free/Type-F trunk ($O(m)$), and (Op 5) swap two heterogeneous on-trunk cells with their trunks ($O(m)$).

## Experimental setup

- **Implementation:** C/C++ on an Intel Xeon 16-core CPU @ 2.4 GHz with 48 GB memory.
- **Process node:** 0.18-$\mu$m CMOS technology.
- **Test cases:** 6-bit, 7-bit, 8-bit, 9-bit, and 10-bit SAR-ADC binary-weighted capacitor arrays (`SAR_6bit` to `SAR_10bit`).
- **Extraction tool:** Commercial 3-D field solver (Mentor Graphics Calibre xACT 3D [24]).
- **Baselines:** Manually laid out (preserving original topology, area-optimized in the same 0.18-$\mu$m process) multilayer sandwich [14] and parallel stacked wires [7] MOM structures, plus MIM comparison from [12] at 9-bit.
- **Metrics:** Unit capacitance (fF), unit area ($\mu\text{m}^2$), capacitance density (fF/$\mu\text{m}^2$), extracted capacitor ratios, total top-plate-to-substrate parasitic $\Sigma C^{TS}$ (fF), total array area ($\mu\text{m} \times \mu\text{m}$), systematic mismatch $M$ (%), spatial correlation $L$, and synthesis runtime (s).

## Results summary

- **Unit capacitor & density (Table II):** Proposed VB unit achieves 1.02 fF in $0.92 \times 2.4\ \mu\text{m}^2$ ($2.208\ \mu\text{m}^2$, reported as $2.2\ \mu\text{m}^2$ in Table I), yielding **0.462 fF/$\mu\text{m}^2$**, which is 1.67$\times$ multilayer sandwich (0.277 fF/$\mu\text{m}^2$) and 3.12$\times$ parallel stacked wires (0.148 fF/$\mu\text{m}^2$).
- **Ratio accuracy (Table III):** Extracted ratios across 6- to 10-bit closely match ideal binary weights (e.g., 10-bit: `1.00:1.00:2.00:4.13:8.05:16.3:31.9:64.1:128:256:513`), comparable to or better than [14] and [7].
- **Substrate parasitic & array area (Table IV):** Proposed VB achieves the lowest $\Sigma C^{TS}$ across all bit widths (e.g., 10.712 fF at 10-bit vs. 62.08 fF for [14] and 43.31 fF for [7]) and dramatically smaller, nearly square array areas ($95.60 \times 40.52\ \mu\text{m}^2$ at 10-bit vs. $236.28 \times 133.44\ \mu\text{m}^2$ and $1146.04 \times 19.14\ \mu\text{m}^2$).
- **Mismatch, dispersion, and runtime (Table V):** Before optimization, initial legal layouts already match [14] in $M$ and $L$ in $\sim 0$ s. After SA optimization, proposed VB achieves the lowest $M$ (1.116% at 6-bit to 4.521% at 10-bit, vs. 3.841%–17.234% for [14] and 2.594%–$>100\%$ for [7]) and highest $L$ (18.480 at 6-bit to 34.733 at 10-bit). Runtime is 0.75 s (6-bit), 1.17 s (7-bit), 2.19 s (8-bit), 9.04 s (9-bit), and 34.52 s (10-bit).

## Contributions

- Introduced a new matched-routing-parasitic Vertical Bars (VB) 3-D MOM unit capacitor structure with double vias, dual Layer-1 trunks, and near-zero fringing capacitance to Layer 1 ($C_{f2}^{TB} \approx 0$).
- Presented a routing tree/forest data structure (6 cell connection types, 3 trunk types) to model and maintain routability during layout optimization.
- Proposed the first route-then-place synthesis algorithm for common-centroid MOM capacitor arrays, guaranteeing 100% routability from initial legal layout generation through simulated-annealing perturbations.
- Demonstrated superior capacitance density, lower $\Sigma C^{TS}$, smaller systematic mismatch, and higher spatial correlation compared to multilayer sandwich [14] and parallel stacked wires [7] structures across 6- to 10-bit SAR ADCs.

## Innovations

- **Route-then-place paradigm for MOM:** Unlike MIM place-then-route tools that fail when Layer-1 tracks are capped at 2 per column, pre-assigning and pairing trunks with guaranteed routability (proven via inequalities (6)–(7)) eliminates infeasible placements.
- **Parasitic-matched Layer-$N$ top-plate routing:** Enforcing one top-plate connection per unit cell directly over a bottom-plate connection equalizes $C_{i,H}^{TB} = C_{i,V}^{TB}$ while shielding top plates from the substrate.
- *Analysis:* Restricting Layer-2 horizontal connections to alternating column-parity directions is a key structural innovation that prevents arbitrary branching trees, bounding perturbation update complexity to $O(k)$ or $O(m)$ and enabling whole-row swaps to escape local minima.

## Limitations and future work

- **Simulation-only validation:** Capacitance, ratios, and $\Sigma C^{TS}$ are verified using a 3-D field solver (Calibre xACT 3D [24]) rather than fabricated silicon measurements.
- **Technology node evaluation:** All quantitative experiments are conducted in 0.18-$\mu$m CMOS; migration to advanced nodes is discussed qualitatively (scaling dimensions, increasing spacing for lower power, or extending the routing tree to $\ge 3$ trunks per column).
- **Fixed binary-weighted SAR-ADC scope:** Algorithm 1 and trunk pairing target binary-weighted $1 : 1 : 2 : \dots : 2^{n-1}$ arrays; arbitrary-ratio arrays or split/bridge-capacitor DACs are not directly formulated.
- **Author-noted flexibility:** If common-centroid symmetry is not required in smaller nodes, the method can be applied to the full array rather than mirrored halves.

## Research opportunity

- **Gap from prior art:** Earlier common-centroid CAD tools [10], [12], [13] assumed MIM capacitors with abundant routing layers, while MOM designs [7], [14] relied on manual layouts with suboptimal density or aspect ratio.
- **Gap from this paper:** Verification stops at 3-D EM/parasitic extraction in 0.18-$\mu$m CMOS without silicon Monte Carlo/INL/DNL measurement, and the trunk-pairing formulation is limited to binary-weighted arrays with 2 trunks per column.
- **Concrete opportunities:**
  - *Analysis:* Extend the routing tree/forest and Algorithm 1 to **bridge/attenuation-capacitor (split-DAC) arrays** and **arbitrary-ratio** switched-capacitor circuits, since the authors note edge dummies can serve as attenuation capacitors (Section II-A3).
  - *Analysis:* Implement and silicon-validate the generated 9-bit/10-bit VB MOM arrays in **28-nm or FinFET CMOS** (where metal-thickness-to-width ratios and CMP/double-patterning rules differ from 0.18-$\mu$m) and measure actual INL/DNL against $M$ and $L$ predictions.
  - *Analysis:* Generalize the data structure to **3+ Layer-1 trunks per column** (suggested in Section VIII) and benchmark whether extra trunks improve $L$ enough to offset increased $C_{f}^{TB}$ or area.
  - *Analysis:* Integrate **timing/RC-delay** into the SA cost function (Section V-B1) alongside $M$ and $L$, since long horizontal branches or shared trunks impact settling time in high-speed ($>100$ MS/s) SAR ADCs.

## Pros and cons

### Pros
- **Rigorous routability guarantee:** The 6-step trunk pairing proof (Eqs. (6)–(7)) and 5 routability-preserving SA moves ensure 100% routability without wasted infeasible trials, achieving $<10$ s runtime up to 9-bit.
- **Co-design of unit cell and CAD algorithm:** Widening the VB cell for double vias simultaneously creates dual Layer-1 trunks, directly enabling the route-then-place synthesis flow.
- **Fair, apples-to-apples baseline comparison:** Both [7] and [14] were manually re-implemented and area-optimized in the exact same 0.18-$\mu$m process and extracted with the same 3-D field solver [24].

### Cons
- **No silicon or circuit-level ADC simulation:** *Analysis:* While extracted ratios and $\Sigma C^{TS}$ are strong proxies, the paper does not report post-layout SAR ADC dynamic metrics (SNDR, SFDR, ENOB) or Monte Carlo mismatch distributions.
- **Manual-baseline comparison caveat:** *Analysis:* Because no prior MOM layout automation tool existed, runtime and optimality are not benchmarked against an automated ILP/SAT or place-then-route baseline with relaxed constraints.
- **Fixed SA weight $\alpha$:** *Analysis:* The paper recommends $\alpha < 0.2$ qualitatively without reporting a sensitivity sweep showing how $\alpha$ trades off $M$ vs. $L$ across bit widths.

## Benchmarks and tables

### Table I: Comparison of MIM Capacitors in [12] and the Proposed VB MOM Capacitors for a 9-bit SAR ADC in 0.18-$\mu$m Technology

Source page 3. Clip: [table_i.png](./tables/table_i.png).  
Compares unit capacitance, area, substrate parasitic, mask cost, and routing layers between MIM [12] and proposed VB MOM at 9-bit.

| Metric | MIM | MOM (VB) |
|---|---|---|
| Minimum unit capacitance (fF) | 20.28 | 1.02 |
| Unit capacitor size ($\mu\text{m}^2$) | 16 | 2.2 |
| Parasitic capacitance to substrate (fF) | 86.040 | 6.012 |
| Mask cost | High (extra layers) | Low |
| Routing layers | 3 | 3 |

### Table II: Comparison of Unit Capacitor Properties for Multilayer Sandwiches Structure [14], Parallel Stacked Wires Structure [7], and the Proposed VB Structure

Source page 12. Clip: [table_ii.png](./tables/table_ii.png) (body transcribed from PDF page 12).  
Compares unit cell capacitance, dimensions, and capacitance density across the three MOM structures in 0.18-$\mu$m CMOS.

| Properties | Multi-layer sandwich [14] | Parallel stacked wires [7] | Proposed VB structure |
|---|---|---|---|
| Capacitance (fF) | 3.02 | 1.07 | 1.02 |
| Area ($\mu\text{m} \times \mu\text{m}$) | 3.3 $\times$ 3.3 | 1.12 $\times$ 6.44 | 0.92 $\times$ 2.4 |
| Density (fF/$\mu\text{m}^2$) | 0.277 | 0.148 | 0.462 |

### Table III: Comparison of the Extracted Capacitor Ratios Resulting From the Optimized Capacitor Layouts With Different MOM Structures

Source page 13. Clip: [table_iii.png](./tables/table_iii.png).  
3-D field-solver extracted binary-weighted capacitor ratios for 6-bit to 10-bit SAR ADCs.

| Circuit | Multi-layer sandwich [14] | Parallel stacked wires [7] | Proposed VB structure |
|---|---|---|---|
| SAR_6bit | 1.00:1.00:1.99:3.93:8.00:15.9:31.8 | 1.00:1.95:3.87:7.73:15.4:30.6 | 1.00:1.00:2.00:4.06:8.22:16.0:32.6 |
| SAR_7bit | 1.00:1.00:1.99:3.93:8.01:15.9:31.8:64.1 | 1.00:1.90:3.70:7.38:14.7:29.3:58.4 | 1.00:1.00:2.00:4.03:8.07:16.5:32.2:65.1 |
| SAR_8bit | 1.00:1.00:1.99:3.93:7.72:16.2:31.8:63.5:128 | 1.00:1.96:3.91:7.82:15.7:31.5:62.8:126 | 1.00:1.00:2.00:4.04:8.01:16.1:32.2:64.0:129 |
| SAR_9bit | 1.00:1.00:1.98:3.93:7.72:16.2:31.8:63.5:128:256 | 1.00:2.00:4.00:8.01:16.0:32.3:64.5:129:257 | 1.00:1.00:2.00:4.06:8.07:16.0:32.4:64.5:128:257 |
| SAR_10bit | 1.00:1.00:2.01:4.07:8.29:18.23:33.1:66.4:136:264:526 | 1.00:2.00:4.02:8.02:16.0:32.0:64.3:129:258:516 | 1.00:1.00:2.00:4.13:8.05:16.3:31.9:64.1:128:256:513 |

### Table IV: Comparison of the Parasitic Capacitance ($C^{TS}$) Between the Top Plate of Unit Capacitors and Substrate and Total Layout Areas Resulting From the Optimized Common-Centroid Capacitor Layouts With Different MOM Structures

Source page 13. Clip: [table_iv.png](./tables/table_iv.png).  
Compares total top-plate-to-substrate parasitic $\Sigma C^{TS}$ and total layout area across 6- to 10-bit SAR ADCs.

| Circuit | Multi-layer sandwich [14] $\Sigma C^{TS}$ (fF) | Multi-layer sandwich [14] Area ($\mu\text{m} \times \mu\text{m}$) | Parallel stacked wires [7] $\Sigma C^{TS}$ (fF) | Parallel stacked wires [7] Area ($\mu\text{m} \times \mu\text{m}$) | Proposed VB $\Sigma C^{TS}$ (fF) | Proposed VB Area ($\mu\text{m} \times \mu\text{m}$) |
|---|---|---|---|---|---|---|
| SAR_6bit | 3.86 | 35.40 $\times$ 28.06 | 3.85 | 70.90 $\times$ 14.40 | 1.641 | 28.36 $\times$ 11.72 |
| SAR_7bit | 6.87 | 64.94 $\times$ 28.76 | 7.36 | 142.00 $\times$ 15.50 | 2.364 | 29.09 $\times$ 21.32 |
| SAR_8bit | 11.79 | 64.94 $\times$ 51.82 | 11.42 | 286.00 $\times$ 16.90 | 3.597 | 51.26 $\times$ 21.32 |
| SAR_9bit | 23.61 | 123.21 $\times$ 51.91 | 21.80 | 572.00 $\times$ 18.10 | 6.012 | 52.46 $\times$ 40.52 |
| SAR_10bit | 62.08 | 236.28 $\times$ 133.44 | 43.31 | 1146.04 $\times$ 19.14 | 10.712 | 95.60 $\times$ 40.52 |

### Table V: Comparison of Systematic Mismatch ($M$) and Spatial Correlation Coefficients ($L$) From the Optimized Common-Centroid Capacitor Arrays With Different MOM Structures

Source page 13. Clip: [table_v.png](./tables/table_v.png).  
Compares $M$ (%), $L$, and runtime (s) before and after SA optimization for the proposed VB structure against [14] and [7].

| Circuit | Sandwich [14] $M$ (%) | Sandwich [14] $L$ | Parallel wires [7] $M$ (%) | Parallel wires [7] $L$ | Proposed VB (before opt.) $M$ (%) | Proposed VB (before opt.) $L$ | Proposed VB (before opt.) Time (s) | Proposed VB (opt.) $M$ (%) | Proposed VB (opt.) $L$ | Proposed VB (opt.) Time (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| SAR_6bit | 3.841 | 17.466 | 2.594 | 10.608 | 1.116 | 17.473 | $\sim 0$ | 1.116 | 18.480 | 0.75 |
| SAR_7bit | 3.841 | 22.816 | 12.180 | 12.334 | 1.300 | 22.015 | $\sim 0$ | 1.198 | 23.073 | 1.17 |
| SAR_8bit | 8.161 | 26.402 | $>$100 | 13.513 | 1.821 | 26.370 | $\sim 0$ | 1.355 | 28.468 | 2.19 |
| SAR_9bit | 8.161 | 31.284 | $>$100 | 14.337 | 4.699 | 29.009 | $\sim 0$ | 3.474 | 32.066 | 9.04 |
| SAR_10bit | 17.234 | 32.804 | $>$100 | 14.918 | 5.572 | 31.288 | $\sim 0$ | 4.521 | 34.733 | 34.52 |

## Figures

### Figure 1: Typical capacitor array subcircuit in a data converter.

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Binary-weighted SAR-ADC capacitor array ($C_0$ to $C_n$) sharing common comparator node $V_X$, annotated with parasitic capacitances $C^{TS}$, $C_i^{TB}$, $C^{BB}$, and $C_i^{BS}$.*

### Figure 2: Comparison of MIM capacitors and MOM capacitors.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Top, 3-D, and side views comparing vertical-field MIM capacitors (a)–(c) against lateral-field Vertical Bars (VB) 3-D MOM capacitors (d)–(f).*

### Figure 3: Development of low fringing parasitic MOM capacitors.

![Figure 3](./figures/figure_03.png)

*Page 4. Interpretation: Evolution from simple VB (a)–(c) with $\sim 12\%$ $C_{f1}^{TB}$ fringing, to merged-top-bar low-fringing VB (d)–(f), to the proposed double-via, dual-trunk regular VB unit cell (g)–(i).*

### Figure 4: Top view of bottom plate connection for the two bottommost layers, Layers 1 and 2, of a 5-bit SAR-ADC capacitor array.

![Figure 4](./figures/figure_04.png)

*Page 5. Interpretation: Layer-2 bottom-plate rectangles and horizontal links combined with Layer-1 vertical trunks; the dashed box marks the left half optimized before point-symmetric mirroring.*

### Figure 5: On the left-hand side are all potential horizontal connections for Ca. On the right-hand side is an example that shows a long path with branch point at Cb; this may occur if more than two horizontal connections are allowed.

![Figure 5](./figures/figure_05.png)

*Page 5. Interpretation: Illustrates restricting horizontal Layer-2 connections by column parity ((1)–(2) vs. (3)–(4)) to prevent long branching chains like $C_b$ that degrade RC settling and reliability.*

### Figure 6: Partial placement and routing (columns 6–8 in the middle of the figure) of a capacitor array (SAR_8bit) generated using the proposed method in [12].

![Figure 6](./figures/figure_06.png)

*Page 6. Interpretation: Shows that an existing MIM place-then-route solution [12] requires more than two Layer-1 vertical tracks in the middle columns, making it unroutable under the 2-trunk VB MOM topology.*

### Figure 7: Two kinds of top plate to bottom plate routing parasitic capacitance are shown. The side views of horizontal and vertical connections and their corresponding parasitic capacitance can be seen in (a) and (b), respectively.

![Figure 7](./figures/figure_07.png)

*Page 6. Interpretation: Cross-sections showing how Layer-$N$ top-plate links sit directly over Layer-2 horizontal (a) or Layer-1 vertical (b) bottom-plate links, matched so $C_{i,H}^{TB} = C_{i,V}^{TB}$.*

### Figure 8: Example illustrating the terms of the proposed routing data structure.

![Figure 8](./figures/figure_08.png)

*Page 6. Interpretation: Visualizes Cells, Trunks, Branches, and Rows on a 12-column $\times$ 4-row array for capacitors $C_i$ and $C_j$.*

### Figure 9: Example that shows all six types of tree cells for connecting bottom plates of Ci and Cj.

![Figure 9](./figures/figure_09.png)

*Page 7. Interpretation: Annotates all six cell connection types (A: branch end, B: connecting branch, C: bridging branch, D: isolated trunk, E: strongly connecting trunk, F: weakly connecting trunk).*

### Figure 10: Example that shows the three trunk types.

![Figure 10](./figures/figure_10.png)

*Page 7. Interpretation: Illustrates slidable trunks (4a for $C_i$, 5b for $C_j$ with sliding-range arrows), free trunks (8b, 9b), and a fixed trunk (8a).*

### Figure 11: Flowchart of our route-then-place method.

![Figure 11](./figures/figure_11.png)

*Page 7. Interpretation: End-to-end synthesis flow separating initial legal layout generation (Section V-A) from iterative SA placement optimization (Section V-B).*

### Figure 12: (a) Trunk assignment for a 5-bit capacitor array. (b) Trunk pairing result of (a).

![Figure 12](./figures/figure_12.png)

*Page 8. Interpretation: Shows necessary (black) and auxiliary (white) trunk assignment in (a) and their column-level pairing in (b) for the left half of a 5-bit SAR-ADC array.*

### Figure 13: (a) Trunk ordering result after pairing of the 5-bit SAR-ADC capacitor array in Fig. 12(b). (b) Capacitor distribution after trunk ordering in (a) for generating initial placement.

![Figure 13](./figures/figure_13.png)

*Page 10. Interpretation: Demonstrates ordering trunk pairs from center outward in (a) and distributing unit capacitors across assigned trunks in (b).*

### Figure 14: Initial Placement for a 5-bit SAR-ADC capacitor array with height H = 4. All cells are of Type D.

![Figure 14](./figures/figure_14.png)

*Page 10. Interpretation: Full common-centroid initial placement for the 5-bit array with zero horizontal connections, where every cell is Type D and 100% routable.*

### Figure 15: Cell connection types change after swapping the two circled capacitors in Fig. 9. The updated cells and trunks are marked with a star (*).

![Figure 15](./figures/figure_15.png)

*Page 11. Interpretation: Example of Operation 1 cell swapping between (1,4) and (4,8), illustrating the localized chain reaction of cell-type updates along row 4.*

### Figure 16: Cell types change after swapping two slidable trunks and removing the 9b trunk of Ci in Fig. 10. The updated cells and trunks are marked with a star (*).

![Figure 16](./figures/figure_16.png)

*Page 11. Interpretation: Example of Operation 3 trunk swapping (4a and 5b) and Operation 4 trunk reassignment (9b), showing resulting cell-type updates.*

### Figure 17: (a) Example of a unit capacitor array in a 5-bit SAR ADC. (b) Top plate routing of (a).

![Figure 17](./figures/figure_17.png)

*Page 12. Interpretation: Complete 5-bit array with edge dummy cells ("D") in (a) and its corresponding Layer-$N$ top-plate routing in (b) following bottom-plate connections.*

### Figure 18: Automatically generated layout of an optimized 3-D MOM capacitor array in the 9-bit SAR ADC based on the proposed method.

![Figure 18](./figures/figure_18.png)

*Page 13. Interpretation: Full physical layout of the synthesized 9-bit 3-D VB MOM capacitor array including dummy ring and bottom-plate bus routing.*

## Reproducibility

| Artifact | Link / status |
|---|---|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. A. Abusleme, A. Dragone, G. Haller, and B. Murmann, "Mismatch of lateral field metal-oxide-metal capacitors in 180 nm CMOS process," *Electron. Lett.*, vol. 48, no. 5, pp. 286–287, Mar. 2012. DOI: [10.1049/el.2011.3804](https://doi.org/10.1049/el.2011.3804) — `[resolved]`
2. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE J. Solid-State Circuits*, vol. 37, no. 3, pp. 384–393, Mar. 2002. DOI: [10.1109/4.987091](https://doi.org/10.1109/4.987091) — `[resolved]`
3. V. D. Bem, P. Butzen, F. S. Marranghello, A. I. Reis, and R. P. Ribas, "Impact and optimization of lithography-aware regular layout in digital circuit design," in *Proc. ICCD*, Oct. 2011, pp. 279–284. DOI: [10.1109/iccd.2011.6081409](https://doi.org/10.1109/iccd.2011.6081409) — `[resolved]`
4. J.-E. Chen, P.-W. Luo, and C.-L. Wey, "Placement optimization for yield improvement of switched-capacitor analog integrated circuits," *IEEE Trans. Comput.-Aided Des. Integr. Circuits Syst.*, vol. 29, no. 2, pp. 313–318, Feb. 2010. DOI: [10.1109/tcad.2009.2035587](https://doi.org/10.1109/tcad.2009.2035587) — `[resolved]`
5. K. D. Choo, J. Bell, and M. P. Flynn, "27.3 Area-efficient 1GS/s 6b SAR ADC with charge-injection-cell-based DAC," in *IEEE Int. Solid-State Circuits Conf. Symp. (ISSCC) Dig. Tech. Paper*, Feb. 2016, pp. 460–461. DOI: [10.1109/isscc.2016.7418106](https://doi.org/10.1109/isscc.2016.7418106) — `[resolved]`
6. M. E. Elta, A. Chu, L. J. Mahoney, R. T. Cerretani, and W. E. Courtney, "Tantalum oxide capacitors for GaAs monolithic integrated circuits," *IEEE Electron Device Lett.*, vol. 3, no. 5, pp. 127–129, May 1982. DOI: [10.1109/edl.1982.25508](https://doi.org/10.1109/edl.1982.25508) — `[resolved]`
7. P. J. A. Harpe et al., "A 26 $\mu$W 8 bit 10 MS/s asynchronous SAR ADC for low energy radios," *IEEE J. Solid-State Circuits*, vol. 46, no. 7, pp. 1585–1595, Jul. 2011. DOI: [10.1109/jssc.2011.2143870](https://doi.org/10.1109/jssc.2011.2143870) — `[resolved]`
8. P. Harpe, H. Gao, R. van Dommele, E. Cantatore, and A. H. M. van Roermund, "A 0.20 $\text{mm}^2$ 3 nW signal acquisition IC for miniature sensor nodes in 65 nm CMOS," *IEEE J. Solid-State Circuits*, vol. 51, no. 1, pp. 240–248, Jan. 2016. DOI: [10.1109/jssc.2015.2487270](https://doi.org/10.1109/jssc.2015.2487270) — `[resolved]`
9. S. Kirkpatrick, C. D. Gelatt, and M. P. Vecchi, "Optimization by simulated annealing," *Science*, vol. 220, no. 4598, pp. 671–680, 1983. DOI: [10.1126/science.220.4598.671](https://doi.org/10.1126/science.220.4598.671) — `[resolved]`
10. Y. Li, Z. Zhang, D. Chua, and Y. Lian, "Placement for binary-weighted capacitive array in SAR ADC using multiple weighting methods," *IEEE Trans. Comput.-Aided Des. Integr. Circuits Syst.*, vol. 33, no. 9, pp. 1277–1287, Sep. 2014. DOI: [10.1109/tcad.2014.2323217](https://doi.org/10.1109/tcad.2014.2323217) — `[resolved]`
11. C.-W. Lin, J.-M. Lin, Y.-C. Chiu, C.-P. Huang, and S.-J. Chang, "Mismatch-aware common-centroid placement for arbitrary-ratio capacitor arrays considering dummy capacitors," *IEEE Trans. Comput.-Aided Design Integr. Circuits Syst.*, vol. 31, no. 12, pp. 1789–1802, Dec. 2012. DOI: [10.1109/tcad.2012.2204993](https://doi.org/10.1109/tcad.2012.2204993) — `[resolved]`
12. M. P.-H. Lin, Y.-T. He, V. W.-H. Hsiao, R.-G. Chang, and S.-Y. Lee, "Common-centroid capacitor layout generation considering device matching and parasitic minimization," *IEEE Trans. Comput.-Aided Design Integr. Circuits Syst.*, vol. 32, no. 7, pp. 991–1002, Jul. 2013. DOI: [10.1109/tcad.2012.2226457](https://doi.org/10.1109/tcad.2012.2226457) — `[resolved]`
13. M. P.-H. Lin, V. W.-H. Hsiao, and C.-Y. Lin, "Parasitic-aware sizing and detailed routing for binary-weighted capacitors in charge-scaling DAC," in *Proc. DAC*, 2014, pp. 1–6. DOI: [10.1109/dac.2014.6881492](https://doi.org/10.1109/dac.2014.6881492) — `[resolved]`
14. C.-C. Liu, S.-J. Chang, G.-Y. Huang, and Y.-Z. Lin, "A 10-bit 50-MS/s SAR ADC with a monotonic capacitor switching procedure," *IEEE J. Solid-State Circuits*, vol. 45, no. 4, pp. 731–740, Apr. 2010. DOI: [10.1109/jssc.2010.2042254](https://doi.org/10.1109/jssc.2010.2042254) — `[resolved]`
15. P. W. Luo, J. E. Chen, C. L. Wey, L. C. Cheng, J. J. Chen, and W. C. Wu, "Impact of capacitance correlation on yield enhancement of mixed-signal/analog integrated circuits," *IEEE Trans. Comput.-Aided Design Integr.*, vol. 27, no. 11, pp. 2097–2101, Nov. 2008. DOI: [10.1109/tcad.2008.2006139](https://doi.org/10.1109/tcad.2008.2006139) — `[resolved]`
16. P. Kamalinejad, S. Mirabbasi, and V. C. M. Leung, "An ultra-low-power SAR ADC with an area-efficient DAC architecture," in *Proc. IEEE ISCAS*, May 2011, pp. 13–16. DOI: [10.1109/iscas.2011.5937489](https://doi.org/10.1109/iscas.2011.5937489) — `[resolved]`
17. H. Omran, H. Alahmadi, and K. N. Salama, "Matching properties of femtofarad and sub-femtofarad MOM capacitors," *IEEE Trans. Circuits Syst. I, Reg. Papers*, vol. 63, no. 6, pp. 763–772, Jun. 2016. DOI: [10.1109/tcsi.2016.2537824](https://doi.org/10.1109/tcsi.2016.2537824) — `[resolved]`
18. M. J. M. Pelgrom, A. C. J. Duinmaijer, and A. P. G. Welbers, "Matching properties of MOS transistors," *IEEE J. Solid-State Circuits*, vol. 24, no. 5, pp. 1433–1439, Oct. 1989. DOI: [10.1109/jssc.1989.572629](https://doi.org/10.1109/jssc.1989.572629) — `[resolved]`
19. G. Roberts, F. Taenzler, and M. Burns, *An Introduction to Mixed-Signal IC Test and Measurement*, 2nd ed. Oxford, U.K.: Oxford Univ. Press, 2011. DOI: not found — `[unresolved]`
20. D. Sayed and M. Dessouky, "Automatic generation of common-centroid capacitor arrays with arbitrary capacitor ratio," in *Proc. DATE*, 2002, pp. 576–580. DOI: [10.1109/date.2002.998358](https://doi.org/10.1109/date.2002.998358) — `[resolved]`
21. J. B. Shyu, G. C. Temes, and F. Krummenacher, "Random error effects in matched MOS capacitors and current sources," *IEEE J. Solid-State Circuits*, vol. 19, no. 6, pp. 948–956, Dec. 1984. DOI: [10.1109/jssc.1984.1052250](https://doi.org/10.1109/jssc.1984.1052250) — `[resolved]`
22. C. F. T. Soares and A. Petraglia, "Automatic placement to improve capacitance matching using a generalized common-centroid layout and spatial correlation optimization," *IEEE Trans. Comput.-Aided Des. Integr. Circuits Syst.*, vol. 34, no. 10, pp. 1691–1695, Oct. 2015. DOI: [10.1109/tcad.2015.2419624](https://doi.org/10.1109/tcad.2015.2419624) — `[resolved]`
23. K. Yoshioka, A. Shikata, R. Sekimoto, T. Kuroda, and H. Ishikuro, "An 8b extremely area efficient threshold configuring SAR ADC with source voltage shifting technique," in *Proc. IEEE ASP-DAC*, Jan. 2014, pp. 31–32. DOI: [10.1109/aspdac.2014.6742859](https://doi.org/10.1109/aspdac.2014.6742859) — `[resolved]`
24. Calibre xACT 3D, accessed on Apr. 4, 2017. [Online]. Available: https://www.mentor.com/produts/ic_nanometer_design/verification-signoff/circuit-verification/calibre-xact-3d. DOI: not found — `[unresolved]`

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (14 pages, 18 figure captions, 5 table captions).
- Pass 1: initial draft (UTF-8), full PDF text read page-by-page, all 24 references listed.

### Pass 2 audit log:

- Page 1: fig_caps=[1] table_caps=[] raster_imgs=[1]; Pass 2 — captured title, authors, affiliations, DOI `10.1109/TVLSI.2017.2687980`, Eq. (1), Fig. 1, and Section I-A intro.
- Page 2: fig_caps=[2] table_caps=[] raster_imgs=[0]; Pass 2 — captured Fig. 2, MIM vs. MOM comparison, and prior art [1], [2], [7], [8], [13], [14], [17].
- Page 3: fig_caps=[] table_caps=[I] raster_imgs=[0]; Pass 2 — captured Table I (MIM vs. VB MOM at 9-bit), Section I-B motivation (matching, power flexibility, scalability), and 4 author-stated contributions.
- Page 4: fig_caps=[3] table_caps=[] raster_imgs=[0]; Pass 2 — captured Fig. 3, Section II-A (routing layer decision, 12% $C_{f1}^{TB}$ vs. $\approx 0$ $C_{f2}^{TB}$, double vias, dummy caps, CMP regularity).
- Page 5: fig_caps=[4, 5] table_caps=[] raster_imgs=[0]; Pass 2 — captured Figs. 4–5, Section II-B (column-parity horizontal routing, max 2 Layer-1 vertical trunks), and Section II-C ($C^{TS}, C^{TB}, C^{BB}, C^{BS}$).
- Page 6: fig_caps=[6, 7, 8] table_caps=[] raster_imgs=[0]; Pass 2 — captured Figs. 6–8, Section II-D ($C_{i,H}^{TB} = C_{i,V}^{TB}$), Section III problem formulation, and Section IV Definitions 1–6.
- Page 7: fig_caps=[9, 10, 11] table_caps=[] raster_imgs=[0]; Pass 2 — captured Figs. 9–11, 6 cell connection types (A–F), 3 trunk types (slidable, free, fixed), and Section V route-then-place overview.
- Page 8: fig_caps=[12] table_caps=[] raster_imgs=[1]; Pass 2 — captured Fig. 12, Eq. (2) array dimension inequality, Definitions 7–10, and Eqs. (3)–(5) trunk assignment optimization.
- Page 9: fig_caps=[] table_caps=[] raster_imgs=[1]; Pass 2 — captured Algorithm 1, 6-step trunk pairing procedure, and routability proof Eqs. (6)–(7).
- Page 10: fig_caps=[13, 14] table_caps=[] raster_imgs=[1]; Pass 2 — captured Figs. 13–14, initial trunk ordering & placement, Section V-B1 cost function Eq. (8), and Op 1 of placement perturbation.
- Page 11: fig_caps=[15, 16] table_caps=[] raster_imgs=[0]; Pass 2 — captured Figs. 15–16, Ops 2–5 ($O(k)$ and $O(m)$), and cell/trunk type update examples.
- Page 12: fig_caps=[17] table_caps=[II] raster_imgs=[0]; Pass 2 — captured Fig. 17, Section VI top-plate routing, Section VII setup (C/C++, Xeon 16-core 2.4 GHz, 48 GB, 0.18-$\mu$m CMOS, Calibre xACT 3D), and Table II.
- Page 13: fig_caps=[18] table_caps=[III, IV, V] raster_imgs=[1]; Pass 2 — captured Fig. 18, Tables III–V, Section VIII technology migration, and Section IX conclusion.
- Page 14: fig_caps=[] table_caps=[] raster_imgs=[4]; Pass 2 — captured references [8]–[24] (completing all 24 references) and verified no extra figures/tables on biography page.

### Pass 3 accuracy audit:

- Verified: All 4 author names, IEEE member grades, and TUM/CCU affiliations match page 1; DOI `10.1109/TVLSI.2017.2687980`, Vol. 25, No. 8, pp. 2234–2247, Aug. 2017 match page 1 header/footer.
- Verified: All 18 figure captions and numbers match `audit_manifest.json` and the PDF; all 5 tables (Tables I–V) cell-verified against PDF/PNGs.
- Verified: Key numbers (1.02 fF, 0.92 $\times$ 2.4 $\mu\text{m}$, 0.462 fF/$\mu\text{m}^2$, 12% $C_{f1}^{TB}$, $\Sigma C^{TS}$ 1.641–10.712 fF, $M$ 1.116%–4.521%, $L$ 18.480–34.733, runtimes 0.75–34.52 s) match PDF text and tables.
- Corrected: Replaced clipped or multi-column-bleeding Pass 0 figure defaults with clean `z_manual` clips for 13 figures and `c_column_raster` for Fig. 18; transcribed Tables I, II, and IV manually instead of using Pass 0 CSVs that captured surrounding prose.

### Pass 3: Figure selection

- Fig. 1: `z_manual` — manual clip of schematic without title bleed or clipped $V_{\text{IN}}/V_{\text{REF}}$
- Fig. 2: `b_full_width_vector` (default kept) — full-width MIM vs. VB MOM comparison (a)–(f)
- Fig. 3: `b_full_width_vector` (default kept) — full-width low-fringing VB MOM development (a)–(i)
- Fig. 4: `z_manual` — manual clip including full rightmost mirrored columns
- Fig. 5: `a_column_vector` (default kept) — single-column vector clip of horizontal connections $C_a, C_b$
- Fig. 6: `z_manual` — manual clip of left column only (`SAR_8bit`) without Fig. 8 bleed
- Fig. 7: `a_column_vector` (default kept) — single-column vector clip of horizontal/vertical $C^{TB}$
- Fig. 8: `z_manual` — manual clip including full Column/Row labels on left
- Fig. 9: `z_manual` — manual clip of left column only (6 tree cell types) without Fig. 10 bleed
- Fig. 10: `z_manual` — manual clip of full-height right column (3 trunk types)
- Fig. 11: `z_manual` — manual clip including full left dashed box border of flowchart
- Fig. 12: `z_manual` — manual clip including full `1x C1` label on left
- Fig. 13: `z_manual` — manual clip including full rightmost `1x C1` label in (b)
- Fig. 14: `z_manual` — manual clip of right column initial placement ($H=4$); vector default was broken (31 px)
- Fig. 15: `z_manual` — manual clip of left column only (Op 1 swap) without Fig. 16 bleed
- Fig. 16: `z_manual` — manual clip of full-height right column (Op 3/4 swap)
- Fig. 17: `z_manual` — manual clip including full right edge of (b) top-plate routing
- Fig. 18: `c_column_raster` — clean layout raster without Tables III–V above it

### Pass 3: Table extraction

- Table I: `table_i.csv` captured surrounding prose; transcribed manually from `table_i.png` and verified cell-by-cell.
- Table II: `table_ii.png` and `tables_manifest.json` clipped below the table body (y=156..346 instead of y=68..156); transcribed manually from PDF page 12 and verified cell-by-cell.
- Table III: `needs_manual_review: true` (`image_only`); transcribed manually from `table_iii.png` and verified cell-by-cell.
- Table IV: `table_iv.csv` captured Table V caption and prose; transcribed manually from `table_iv.png` and verified cell-by-cell.
- Table V: `needs_manual_review: true` (`image_only`); transcribed manually from `table_v.png` and verified cell-by-cell.

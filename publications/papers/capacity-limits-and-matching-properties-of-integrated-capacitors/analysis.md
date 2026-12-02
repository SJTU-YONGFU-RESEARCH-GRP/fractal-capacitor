# Capacity Limits and Matching Properties of Integrated Capacitors

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Roberto Aparicio, Ali Hajimiri |
| Affiliations | California Institute of Technology, Pasadena, CA 91125 USA |
| Venue | IEEE Journal of Solid-State Circuits (IEEE JSSC) |
| Venue type | journal |
| Year | 2002 |
| Volume / issue / pages | Vol. 37, No. 3, pp. 384–393 (March 2002) |
| Paper DOI | Not printed in PDF (Publisher Item Identifier: S 0018-9200(02)01684-0) |
| arXiv | N/A |
| URL | Not printed in PDF |
| Keywords | Analog–digital conversion, calibration, capacitance measurement, capacitors, digital–analog conversion, fractals, integrated circuits, LC tank, passive circuits, resonators, sampled data circuits |
| Open access | No (IEEE copyrighted: 0018-9200/02$17.00 © 2002 IEEE) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Derives two theoretical upper bounds on the volumetric capacitance density of Manhattan-geometry integrated capacitors via orthogonal Cartesian electrostatic energy decomposition: Theoretical Limit 1 (TL1, arithmetic sum of directional maxima) and a tighter Semi-Empirical Upper Bound (Euclidean vector sum).
- Shows that because minimum lateral dimensions ($L_{\min}, W_{\min}$) scale faster and are controlled more tightly by lithography/etching than vertical oxide/metal thicknesses ($t_{\mathrm{ox}}, t_{\mathrm{metal}}$), purely lateral-field structures outperform hybrid lateral-vertical designs in both density and matching.
- Introduces two purely lateral-field CMOS-compatible capacitor structures—Vertical Parallel Plates (VPP) and Vertical Bars (VB)—along with modified variants for via-stack or layer-spacing constraints.
- In a 7-metal digital CMOS process ($L_{\min} = W_{\min} = 0.24\,\mu\mathrm{m}$), 1-pF and 10-pF VPP capacitors achieve $7.4\times$ and $8.0\times$ capacitance density enhancement over horizontal parallel plates (HPP), $>40\,\mathrm{GHz}$ (1 pF) and $11.3\,\mathrm{GHz}$ (10 pF) self-resonance frequency, $34\text{–}37\%$ higher density than a mixed-signal MIM capacitor, and up to $5\times$ better wafer-scale tolerance ($\sigma_c / C_{\mathrm{ave}} = 0.0050$ at 1 pF) with $0.6\%$ 10:1 ratio matching ($\sigma_r / r_{\mathrm{ave}}$).

## Problem statement

On-chip capacitors in analog, mixed-signal (sample-and-holds, A/D and D/A converters, switched-capacitor and continuous-time filters), and RF circuits consume a large fraction of die area. Standard horizontal parallel-plate (HPP) metal-to-metal or metal-to-poly capacitors offer high linearity and quality factor ($Q$), but suffer from low capacitance density because vertical inter-layer oxide thickness ($t_{\mathrm{ox}}$) does not scale down as aggressively as minimum lateral spacing ($L_{\min}$) in order to limit digital crosstalk. Special high-permittivity or thin-insulator metal-insulator-metal (MIM) layers mitigate this but require extra fabrication steps unavailable in standard digital CMOS processes.

To increase capacitance density in standard CMOS, prior art proposed interdigitated/parallel-wire (PW), woven, and quasifractal lateral-flux structures. However, these structures tightly couple lateral and vertical electric field components, making their absolute values difficult and time-consuming to predict/simulate and degrading their tolerance and matching because vertical oxide thickness varies more across a wafer than lithographically defined lateral dimensions. Furthermore, no unified theoretical framework existed to bound the maximum achievable capacitance density of a process technology or to rank competing topologies.

## Motivation

In modern CMOS technologies, lateral feature sizes ($L_{\min}, W_{\min}$) are significantly smaller than vertical dimensions ($t_{\mathrm{ox}}, t_{\mathrm{metal}}$) and continue to shrink with each technology node, while back-end lithography and etching provide tighter dimensional control than oxide deposition. Higher capacitance density directly reduces capacitor footprint, which in turn shortens ac current paths (lowering series inductance $L_s$ and raising self-resonance frequency $f_{\mathrm{res}}$), reduces metal length (lowering series resistance $R_s$ and improving $Q$), and shrinks bottom-plate parasitic capacitance. Establishing fundamental capacity limits clarifies which field components to exploit and guides the design of standard-CMOS capacitors that outperform even dedicated MIM capacitors in density, $f_{\mathrm{res}}$, tolerance, and matching.

## Prior art

- **Special dielectric / MIM capacitors [1]:** Deposit a thin insulator (e.g., tantalum oxide) between metal/poly layers to boost vertical capacitance density, but require extra process steps not available in standard digital CMOS and yield lower $f_{\mathrm{res}}$ than compact lateral structures.
- **Interdigitated / Parallel Wires (PW) [2]–[6], [10]–[14]:** Alternating fingers in the same and adjacent layers (Fig. 2) exploit both lateral and vertical fields to raise density and reduce bottom-plate capacitance, but tightly couple lateral and vertical field variations, degrading matching and tolerance.
- **Quasifractal and Woven capacitors [5]:** Increase lateral periphery using fractal-inspired patterns (Fig. 10) or orthogonal woven meshes (Fig. 9(b)). While denser than HPP, quasifractal layouts are time-consuming to generate and simulate, and both woven and quasifractal structures retain strong vertical-lateral field coupling that limits matching and density at small $L_{\min}/t_{\mathrm{ox}}$.
- **Earlier author publications [7], [8]:** Preliminary conference/withdrawn versions introducing the capacity limit decomposition and lateral-flux VPP/VB structures (2000 Symp. VLSI Tech. withdrawn [7]; IEEE CICC 2001 [8]).

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: On-chip passive device theory (electrostatic capacity upper bounds) and CMOS capacitor layout topologies (VPP, VB) verified by 3D field simulation and two silicon test-chip runs.

## Method / approach

### 1. Orthogonal Capacitance Decomposition and Theoretical Limits

Starting from total stored electrostatic energy $U_E$ in a capacitor $C$ with terminal voltage $\Delta V$:

$$U_E = \frac{C \cdot \Delta V^2}{2} \tag{1}$$

$$C = \frac{2 \cdot U_E}{\Delta V^2} = \frac{2}{\Delta V^2} \int_{\mathrm{Vol}} u(\mathbf{r})\,dv \tag{2}$$

For an isotropic dielectric with relative permittivity $\varepsilon_r$, the electrostatic energy density $u(\mathbf{r})$ separates into three Cartesian components:

$$u(\mathbf{r}) = \frac{\mathbf{E}(\mathbf{r}) \cdot \mathbf{D}(\mathbf{r})}{2} = \frac{\varepsilon_r \varepsilon_0}{2} \mathbf{E}^2(\mathbf{r}) = \frac{\varepsilon_r \varepsilon_0}{2}\left[E_x^2(\mathbf{r}) + E_y^2(\mathbf{r}) + E_z^2(\mathbf{r})\right] = u_x(\mathbf{r}) + u_y(\mathbf{r}) + u_z(\mathbf{r}) \tag{3}$$

Integrating over the dielectric volume $\mathrm{Vol}$ gives the volumetric capacitance density $c$ (in $\mathrm{F/m^3}$):

$$c = \frac{C}{\mathrm{Vol}} = \frac{1}{\mathrm{Vol}} \cdot \frac{2}{\Delta V^2}\left[\int_{\mathrm{Vol}} u_x(\mathbf{r})\,dv + \int_{\mathrm{Vol}} u_y(\mathbf{r})\,dv + \int_{\mathrm{Vol}} u_z(\mathbf{r})\,dv\right] = c_x + c_y + c_z \tag{4}$$

Maximizing each component independently using minimum-pitch parallel plates normal to the $x$, $y$, and $z$ axes (Fig. 4) yields **Theoretical Limit 1 (TL1)**:

$$c_{\max} = c_{x,\max} + c_{y,\max} + c_{z,\max} = \varepsilon_r \varepsilon_0 \left[\frac{1}{L_{x,\min}(L_{x,\min} + W_{x,\min})} + \frac{1}{L_{y,\min}(L_{y,\min} + W_{y,\min})} + \frac{1}{t_{\mathrm{ox}}(t_{\mathrm{ox}} + t_{\mathrm{metal}})}\right] \tag{5}$$

For isotropic lateral design rules ($L_{x,\min} = L_{y,\min} \equiv L_{\min}$ and $W_{x,\min} = W_{y,\min} \equiv W_{\min}$):

$$c_{\max} = \varepsilon_r \varepsilon_0 \left[\frac{2}{L_{\min}(L_{\min} + W_{\min})} + \frac{1}{t_{\mathrm{ox}}(t_{\mathrm{ox}} + t_{\mathrm{metal}})}\right] \tag{6}$$

Because $c_{x,\max}$, $c_{y,\max}$, and $c_{z,\max}$ cannot occupy the same spatial volume simultaneously, the Appendix introduces a tighter **Semi-Empirical Upper Bound** using the Euclidean vector norm of the orthogonal basis:

$$c_{\max} = \sqrt{c_{x,\max}^2 + c_{y,\max}^2 + c_{z,\max}^2} = \varepsilon_r \varepsilon_0 \sqrt{\frac{2}{L_{\min}^2(L_{\min} + W_{\min})^2} + \frac{1}{t_{\mathrm{ox}}^2(t_{\mathrm{ox}} + t_{\mathrm{metal}})^2}} \tag{7}$$

### 2. Purely Lateral-Field Capacitor Structures

- **Vertical Parallel Plates (VPP, Fig. 5):** Metal slabs stacked across multiple layers and connected vertically by dense arrays of parallel vias form vertical plates separated by $L_{\min}$. Eliminates vertical inter-plate fields, scales as $1/L_{\min}^2$ (with $L_{\min}=W_{\min}$), uses parallel vias to keep effective $R_s$ low, and is predictable via simple parallel-plate-with-fringing formulas [9].
- **Vertical Bars (VB, Fig. 6):** Vertical pillars of minimum-width metal squares connected by vias utilize *both* lateral field dimensions ($E_x$ and $E_y$), achieving higher theoretical density than VPP at the cost of higher via-dominated series resistance and requiring at least one routing layer for terminal interconnection.
- **Modified VB (Fig. 7):** Extends the vertical bars in one lateral dimension to trade off between VB's higher density and VPP's higher $Q$.
- **Modified VPP (Fig. 8):** Places orthogonal VPP sub-structures across layers with interleaved vias for processes where $L_{\min}$ varies significantly by metal layer (reduces to woven in the limit, introducing vertical field coupling).

| Symbol | Meaning |
|--------|---------|
| $c, c_x, c_y, c_z$ | Total and Cartesian-component volumetric capacitance densities ($\mathrm{aF/\mu m^3}$ or $\mathrm{F/m^3}$) |
| $L_{\min}, W_{\min}$ | Minimum lateral metal spacing and minimum metal width |
| $t_{\mathrm{ox}}, t_{\mathrm{metal}}$ | Vertical inter-layer oxide spacing and metal layer thickness |
| $\varepsilon_0, \varepsilon_r$ | Permittivity of free space and relative permittivity of dielectric |
| $\sigma_c / C_{\mathrm{ave}}$ | Normalized standard deviation of absolute capacitance (tolerance) |
| $\sigma_r / r_{\mathrm{ave}}$ | Normalized standard deviation of 10-pF to 1-pF adjacent capacitor ratio (matching) |

## Experimental setup

- **3D Capacitance Simulator:** Custom special-purpose 3D electrostatic field solver based on an enhanced relaxation algorithm [15], sweeping $L_{\min} = W_{\min}$ from $0.2\,\mu\mathrm{m}$ to $2.0\,\mu\mathrm{m}$ with $t_{\mathrm{ox}} = t_{\mathrm{metal}} = 0.8\,\mu\mathrm{m}$ (plus normalized comparison at $L_{\min} = W_{\min} = 0.1\,\mu\mathrm{m}$, $t_{\mathrm{ox}} = t_{\mathrm{metal}} = 1\,\mu\mathrm{m}$).
- **Fabrication Run 1 (First Set):** 3-metal-layer Al/$\mathrm{SiO}_2$ process (two thin lower layers with $L_{\min} = W_{\min} = 0.5\,\mu\mathrm{m}$, $t_{\mathrm{ox}} = 0.95\,\mu\mathrm{m}$, $t_{\mathrm{metal}} = 0.63\,\mu\mathrm{m}$, plus one thick top layer). Fabricated 2-layer VPP ($0.12\,\mathrm{mm}^2$), PW ($0.33\,\mathrm{mm}^2$), and HPP ($0.19\,\mathrm{mm}^2$). Measured across 22 sites on two quarters of two 8-in wafers.
- **Fabrication Run 2 (Second Set):** Purely digital 7-metal-layer Al/$\mathrm{SiO}_2$ CMOS process ($L_{\min} = W_{\min} = 0.24\,\mu\mathrm{m}$, $t_{\mathrm{ox}} = 0.7\,\mu\mathrm{m}$, $t_{\mathrm{metal}} = 0.53\,\mu\mathrm{m}$ for bottom 5 layers). Fabricated equal-value 1-pF and 10-pF versions of 5-layer HPP, 5-layer VPP, and 4-layer modified VB on the same die. Measured across 37 usable sites on an 8-in wafer, with high-frequency admittance up to $40\,\mathrm{GHz}$ fitted to a series $R_s$-$L_s$-$C$ equivalent circuit, and compared against design-manual data for a mixed-signal $0.28\,\mu\mathrm{m}$ MIM capacitor.

## Results summary

- **Simulated density ($L_{\min}/t_{\mathrm{ox}} = 0.1$):** VB reaches $64\%$ of TL1 ($91\%$ of Semi-Empirical Upper Bound) and VPP reaches $50\%$ of TL1 ($71\%$ of Semi-Empirical Upper Bound), outperforming Woven ($38\%$/$54\%$), Cubes 3-D ($35\%$/$49\%$), PW ($28\%$/$40\%$), Quasifractal c ($25\%$/$36\%$), and HPP ($0.5\%$/$0.7\%$). When $L_{\min}/t_{\mathrm{ox}} \gg 1$, the ranking reverses and HPP dominates.
- **First silicon set ($0.5\,\mu\mathrm{m}$ 3-metal):** VPP achieves $158.3\,\mathrm{aF/\mu m^2}$ ($4.4\times$ HPP's $35.8\,\mathrm{aF/\mu m^2}$), $R_s = 0.57\,\Omega$ (vs. $1.1\,\Omega$ HPP), size-scaled $f_{\mathrm{res}} = 9.99\,\mathrm{GHz}$ (vs. $6.0\,\mathrm{GHz}$ HPP), $>350\,\mathrm{V}$ breakdown ($355\,\mathrm{V}$), and $\sigma_c/C_{\mathrm{ave}} = 0.0054$ ($11.4\times$ tighter than HPP's $0.0615$).
- **Second silicon set ($0.24\,\mu\mathrm{m}$ 7-metal, 1 pF & 10 pF):**
  - **1 pF:** VPP reaches $1512.2\,\mathrm{aF/\mu m^2}$ ($7.4\times$ HPP, $37\%$ higher than MIM's $1100\,\mathrm{aF/\mu m^2}$), $f_{\mathrm{res}} > 40\,\mathrm{GHz}$ ($2\times$ HPP's $21\,\mathrm{GHz}$, $\sim 4\times$ MIM's $11\,\mathrm{GHz}$), $Q = 83.2$ at $1\,\mathrm{GHz}$ (exceeding HPP's $63.8$), and $\sigma_c/C_{\mathrm{ave}} = 0.0050$ ($4.8\times$ better than HPP's $0.0239$). VB reaches $1281.3\,\mathrm{aF/\mu m^2}$ ($6.3\times$ HPP), $f_{\mathrm{res}} = 37.1\,\mathrm{GHz}$, $Q = 48.7$.
  - **10 pF:** VPP reaches $1480.0\,\mathrm{aF/\mu m^2}$ ($8.0\times$ HPP, $34\%$ higher than MIM), $f_{\mathrm{res}} = 11.3\,\mathrm{GHz}$ ($1.8\times$ HPP, $2.8\times$ MIM), $Q = 26.6$ at $1\,\mathrm{GHz}$, and $\sigma_c/C_{\mathrm{ave}} = 0.0064$ ($2.8\times$ better than HPP).
  - **Matching (10-pF / 1-pF ratio):** $\sigma_r / r_{\mathrm{ave}}$ is $0.6\%$ for VPP, $1\%$ for VB, and $1.3\%$ for HPP.
- **Trade-off / failure mode:** Breakdown voltage of VPP/VB ($124\text{–}128\,\mathrm{V}$ in the $0.24\,\mu\mathrm{m}$ process) is lower than HPP ($495\text{–}500\,\mathrm{V}$) due to smaller minimum lateral spacing ($0.24\,\mu\mathrm{m}$ vs. $0.7\,\mu\mathrm{m}$), though still far above typical CMOS supply voltages. VB exhibits lower $Q$ ($48.7$ at 1 pF, $17.8$ at 10 pF) than VPP due to higher via resistance.

## Contributions

- Derived an orthogonal 3D electrostatic energy decomposition of capacitance density into $c_x$, $c_y$, and $c_z$ components, yielding Theoretical Limit 1 (Eq. 6) and a tighter Semi-Empirical Upper Bound (Eq. 7) for Manhattan integrated capacitors.
- Defined field usage efficiency ($c_x/c$, $c_y/c$, $c_z/c$) and analyzed the crossover between $L_{\min}/t_{\mathrm{ox}} \ll 1$ and $L_{\min}/t_{\mathrm{ox}} \gg 1$ regimes across HPP, PW, woven, 3D-cube, quasifractal, VPP, and VB geometries.
- Proposed two purely lateral-field standard-CMOS capacitor structures—Vertical Parallel Plates (VPP) and Vertical Bars (VB)—plus modified VB and modified VPP variants.
- Experimentally demonstrated in two fabricated CMOS processes that purely lateral VPP and VB capacitors achieve higher capacitance density, higher self-resonance frequency, comparable or higher $Q$ (for VPP), tighter wafer-scale tolerance, and superior ratio matching compared to HPP, PW, and MIM capacitors.

## Innovations

- **Orthogonal vector-norm upper bound (Eq. 7):** Analysis: Moves beyond naive arithmetic summation of 1D bounds (TL1) by recognizing spatial mutual exclusion of $x$, $y$, and $z$ parallel plates, providing a tight empirical-theoretical ceiling ($91\%$ achieved by VB).
- **Decoupling lateral from vertical fields for matching:** Analysis: Turns conventional wisdom on its head—rather than mixing vertical and lateral fields (as in PW, woven, and quasifractal capacitors), *eliminating* vertical inter-plate fields removes oxide-thickness variation from the capacitor value, making smaller-area VPP capacitors *better* matched and *more* accurate than larger-area HPP capacitors.
- **Via-stack lateral-field enhancement:** Demonstrates that stacked/interleaved vias in VPP and VB not only connect metal layers vertically in parallel (reducing $R_s$) but also add lateral capacitance within the inter-layer dielectric itself (proven by comparing Woven vs. Woven-no-vias in Fig. 11 and Table I).

## Limitations and future work

- **Stacked via requirement:** VPP relies on stacked vias, which may not be permitted by design rules in all process technologies (mitigated by interleaved vias as an approximation).
- **Routing overhead in VB:** Interconnecting vertical bars to the two capacitor terminals consumes at least one metal layer, reducing the effective capacitance volume of VB in technologies with few metal layers and increasing via-dominated series resistance (lowering $Q$ compared to VPP).
- **Lower breakdown voltage:** Smaller lateral spacing reduces breakdown voltage ($124\text{–}128\,\mathrm{V}$ in $0.24\,\mu\mathrm{m}$ vs. $495\text{–}500\,\mathrm{V}$ for HPP), which may constrain very-high-voltage applications.
- **Layer-dependent spacing:** In processes where $L_{\min}$ varies significantly across metal layers, modified VPP (Fig. 8) is needed to use all layers, reintroducing vertical field coupling and degrading matching.

## Research opportunity

- **Gap from prior art:** Prior lateral-flux and quasifractal work [2]–[6] focused on maximizing periphery without separating lateral and vertical field sensitivity, leaving designers without closed-form bounds or matching data against MIM/HPP.
- **Gap from this paper:** The paper evaluates matching using a single 10-pF-to-1-pF ratio ($\sigma_r/r_{\mathrm{ave}}$) across 37 sites rather than unit-cell Pelgrom mismatch ($A_C$) of identical adjacent 1:1 arrays, and does not quantify bottom-plate parasitic capacitance ($C_{\mathrm{bot}}/C$) or temperature coefficient (TCC) experimentally.
- **Concrete opportunities:**
  - *Analysis:* Characterize Pelgrom area-scaling mismatch coefficient $A_C$ and local random mismatch for unit-cell VPP/modified-VB arrays in modern FinFET/FD-SOI BEOL (Cu/low-$k$ damascene with strict metal-fill and via-enclosure rules), where stacked vias and CMP dishing differ from $0.24\,\mu\mathrm{m}$ Al/$\mathrm{SiO}_2$.
  - *Analysis:* Quantify bottom-plate parasitic ratio ($C_{\mathrm{bot}}/C$) and substrate-noise coupling for VPP vs. VB vs. fractal capacitors using lower-metal shielding, directly relevant to high-speed SAR/pipeline ADCs.
  - *Analysis:* Optimize modified-VB aspect ratio (Fig. 7) jointly for $C_{\mathrm{density}}$, $Q$, and $f_{\mathrm{res}}$ in millimeter-wave LC tanks ($>60\,\mathrm{GHz}$), where VB's via resistance limits $Q$ (Table III/IV).
  - *Analysis:* Develop automated layout generators and analytical fringe-corrected parasitic models for modified VPP/VB under modern multi-patterning / color-aware DRC rules.

## Pros and cons

### Pros

- Provides both a clean physical upper bound (TL1 and Semi-Empirical Upper Bound) and a fair, equal-value ($1\,\mathrm{pF}$, $10\,\mathrm{pF}$) silicon comparison on the same die.
- Solves a major practical bottleneck: VPP outperforms dedicated mixed-signal MIM capacitors in density ($+34\text{–}37\%$), $f_{\mathrm{res}}$ ($2.8\text{–}4\times$), and process compatibility (pure digital CMOS, zero extra masks).
- Directly refutes the common assumption that smaller capacitor area worsens fractional variation, backed by 22-site and 37-site wafer measurements showing $3\text{–}11\times$ tighter tolerance and $2\times$ better ratio matching than HPP.
- VPP layout is regular and Manhattan-compatible, avoiding the CAD/simulation complexity of quasifractal geometries while achieving $2\times$ higher density ($50\%$ vs. $25\%$ of TL1).

### Cons

- *Analysis:* MIM comparison numbers in Tables III and IV are taken from a design manual for a similar $0.28\,\mu\mathrm{m}$ process rather than fabricated on the same $0.24\,\mu\mathrm{m}$ test chip, so MIM tolerance/matching ($\sigma_c/C_{\mathrm{ave}}$) and breakdown are left blank.
- *Analysis:* Matching metric ($\sigma_r/r_{\mathrm{ave}}$) is measured between a 10-pF and 1-pF structure rather than identical unit-capacitor pairs (which the authors themselves note is standard practice), conflating perimeter/area scaling with pure local mismatch.
- *Analysis:* Bottom-plate parasitic capacitance and temperature/voltage coefficients (TCC, VCC) are discussed qualitatively but not reported quantitatively in Tables II–IV.
- *Analysis:* VB's via-resistance penalty ($Q = 17.8$ at 10 pF vs. $26.6$ for VPP) and top-layer routing overhead limit its advantage over VPP in practical multi-layer processes.

## Benchmarks and tables

### Table I: CAPACITANCE COMPARISON

Source page 7.  
Data: [PNG](./tables/table_i.png) (image-only in PDF; transcribed from PNG).  
Simulated capacitance density normalized to Theoretical Limit 1 (TL1, Eq. 6) and Semi-Empirical Upper Bound (Eq. 7) for $L_{\min} = W_{\min} = 0.1\,\mu\mathrm{m}$ and $t_{\mathrm{ox}} = t_{\mathrm{metal}} = 1\,\mu\mathrm{m}$.

| Structure | Ratio to TL1 | Ratio to Semi-Empirical Upper Bound |
|-----------|--------------|-------------------------------------|
| VB | 64% | 91% |
| VPP | 50% | 71% |
| Woven | 38% | 54% |
| Cubes 3-D | 35% | 49% |
| Parallel Wires | 28% | 40% |
| Woven no vias | 28% | 40% |
| Quasifractal c | 25% | 36% |
| Quasifractal b | 23% | 33% |
| Quasifractal a | 18% | 25% |
| HPP | 0.5% | 0.7% |

### Table II: MEASUREMENT RESULTS—FIRST SET

Source page 8.  
Data: [PNG](./tables/table_ii.png) (transcribed from PNG; PDF table is rasterized).  
Measured performance of 2-layer VPP ($0.12\,\mathrm{mm}^2$), PW ($0.33\,\mathrm{mm}^2$), and HPP ($0.19\,\mathrm{mm}^2$) capacitors in a 3-metal $0.5\,\mu\mathrm{m}$ process across 22 sites on two 8-in quarter-wafers.

| Structure | Cap. Density ($c$) [$\mathrm{aF/\mu m^2}$] | Ave. ($C_{\mathrm{ave}}$) [$\mathrm{pF}$] | Std. Dev. ($\sigma_c$) [$\mathrm{fF}$] | $\sigma_c / C_{\mathrm{ave}}$ | $f_{\mathrm{res}}$ [$\mathrm{GHz}$] | $Q$ @ $1\,\mathrm{GHz}$ | $f_{\mathrm{res}}$ (fixed $L$)$^a$ ($C=6.94\,\mathrm{pF}$) [$\mathrm{GHz}$] | $f_{\mathrm{res}}$ (scaled $L$)$^b$ ($C=6.94\,\mathrm{pF}$) [$\mathrm{GHz}$] | $R_s$ ($\Omega$) | Break-Down [Volts] |
|-----------|----------------------------------------------|--------------------------------------------|----------------------------------------|-------------------------------|---------------------------------------|-------------------------|---------------------------------------------------------------------------------|----------------------------------------------------------------------------------|------------------|-----------|
| VPP | 158.3 | 18.99 | 103 | 0.0054 | 3.65 | 14.5 | 6.04 | 9.99 | 0.57 | 355 |
| PW | 101.5 | 33.5 | 315 | 0.0094 | 1.1 | 8.6 | 2.42 | 5.31 | 0.55 | 380 |
| HPP | 35.8 | 6.94 | 427 | 0.0615 | 6.0 | 21 | 6.0 | 6.0 | 1.1 | 690 |

Notes: $^a$ Normalized self-resonance frequency calculated for $C = 6.94\,\mathrm{pF}$ (HPP value) assuming only the capacitor changes and inductor does not scale. $^b$ Normalized self-resonance frequency calculated for $C = 6.94\,\mathrm{pF}$ scaling both capacitor and inductor with size.

### Table III: MEASUREMENT RESULTS—SECOND SET (1 pF)

Source page 8.  
Data: [PNG](./tables/table_iii.png) (transcribed from PDF page 8; `table_iii.png` clip misaligned).  
Measured performance of 1-pF VPP (5-layer), modified VB (4-layer), and HPP (5-layer) capacitors in a 7-metal $0.24\,\mu\mathrm{m}$ digital CMOS process across 37 sites, compared with design-manual MIM ($0.28\,\mu\mathrm{m}$).

| Structure | Cap. Density ($c$) [$\mathrm{aF/\mu m^2}$] | Ave. ($C_{\mathrm{ave}}$) [$\mathrm{pF}$] | Area [$\mu\mathrm{m^2}$] | Cap. Enhancement | Std. Dev. ($\sigma_c$) [$\mathrm{fF}$] | $\sigma_c / C_{\mathrm{ave}}$ | $f_{\mathrm{res}}$ [$\mathrm{GHz}$] | Measured $Q$ @ $1\,\mathrm{GHz}$ | Break-Down [Volts] |
|-----------|----------------------------------------------|--------------------------------------------|--------------------------|------------------|----------------------------------------|-------------------------------|---------------------------------------|----------------------------------|--------------------|
| VPP | 1512.2 | 1.01 | 669.9 | 7.4 | 5.06 | 0.0050 | >40 | 83.2 | 128 |
| VB | 1281.3 | 1.07 | 839.7 | 6.3 | 14.19 | 0.0132 | 37.1 | 48.7 | 124 |
| HPP | 203.6 | 1.09 | 5378.2 | 1.0 | 26.11 | 0.0239 | 21 | 63.8 | 500 |
| MIM | 1100 | 1.05 | 960.9 | 5.4 | | | 11 | 95 | |

### Table IV: MEASUREMENT RESULTS—SECOND SET (10 pF)

Source page 9.  
Data: [PNG](./tables/table_iv.png) (transcribed from PNG; PDF table is rasterized).  
Measured performance of 10-pF VPP, modified VB, and HPP capacitors in the 7-metal $0.24\,\mu\mathrm{m}$ digital CMOS process, compared with design-manual MIM ($0.28\,\mu\mathrm{m}$).

| Structure | Cap. Density ($c$) [$\mathrm{aF/\mu m^2}$] | Ave. ($C_{\mathrm{ave}}$) [$\mathrm{pF}$] | Area [$\mu\mathrm{m^2}$] | Cap. Enhancement | Std. Dev. ($\sigma_c$) [$\mathrm{fF}$] | $\sigma_c / C_{\mathrm{ave}}$ | $f_{\mathrm{res}}$ [$\mathrm{GHz}$] | Measured $Q$ @ $1\,\mathrm{GHz}$ | Break-Down [Volts] |
|-----------|----------------------------------------------|--------------------------------------------|--------------------------|------------------|----------------------------------------|-------------------------------|---------------------------------------|----------------------------------|--------------------|
| VPP | 1480.0 | 11.46 | 7749 | 8.0 | 73.43 | 0.0064 | 11.3 | 26.6 | 125 |
| VB | 1223.2 | 10.60 | 8666 | 6.6 | 73.21 | 0.0069 | 11.1 | 17.8 | 121 |
| HPP | 183.6 | 10.21 | 55615 | 1.0 | 182.14 | 0.0178 | 6.17 | 23.5 | 495 |
| MIM | 1100 | 10.13 | 9216 | 6.0 | | | 4.05 | 25.6 | |

## Figures

### Figure 1: Parallel plate capacitor.

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Standard multi-layer horizontal parallel-plate (HPP) capacitor exploiting primarily vertical electric fields across inter-layer oxide.*

### Figure 2: Parallel wires configuration.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Interdigitated or parallel wires (PW) capacitor shown in 3D lateral view and top view, combining lateral and vertical electric fields.*

### Figure 3: Dimensions of the metal lines.

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Cross-sectional geometric definition of process technology parameters $L_{\min}$, $W_{\min}$, $t_{\mathrm{ox}}$, and $t_{\mathrm{metal}}$.*

### Figure 4: Parallel plate structures normal to the Cartesian axis.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Idealized minimum-spacing parallel-plate structures oriented normal to $x$, $y$, and $z$ axes used to derive $c_{x,\max}$, $c_{y,\max}$, and $c_{z,\max}$ for Theoretical Limit 1.*

### Figure 5: Vertical parallel plates structure.

![Figure 5](./figures/figure_05.png)

*Page 4. Interpretation: Proposed Vertical Parallel Plates (VPP) capacitor using metal slabs stacked vertically with parallel vias to realize purely lateral electric fields.*

### Figure 6: Vertical bars structure.

![Figure 6](./figures/figure_06.png)

*Page 4. Interpretation: Proposed Vertical Bars (VB) capacitor using metal squares stacked with vias to exploit lateral electric fields in both $x$ and $y$ dimensions.*

### Figure 7: Modified vertical bars structure.

![Figure 7](./figures/figure_07.png)

*Page 4. Interpretation: Modified VB structure extending bar widths in one lateral dimension to trade off between VB's higher capacitance density and VPP's higher quality factor.*

### Figure 8: Modified vertical parallel plates structure.

![Figure 8](./figures/figure_08.png)

*Page 4. Interpretation: Modified VPP structure placing orthogonal VPP layers connected via interleaved vias to accommodate layer-dependent minimum lateral spacings.*

### Figure 9: Manhattan capacitor structures. (a) Parallel wires (PW). (b) Woven. (c) Woven no via. (d) Cubes 3D.

![Figure 9](./figures/figure_09.png)

*Page 5. Interpretation: Four lateral-flux Manhattan capacitor geometries benchmarked in simulation: (a) PW, (b) woven with vias, (c) woven without vias, and (d) idealized 3D cubes.*

### Figure 10: Quasifractal capacitor structures.

![Figure 10](./figures/figure_10.png)

*Page 5. Interpretation: Three fractal-inspired capacitor topologies (a)–(c) ranging from vertical-field-dominant (a) to balanced lateral-vertical field utilization (b)–(c).*

### Figure 11: Capacitance density versus minimum lateral dimensions for $t_{\mathrm{ox}} = t_{\mathrm{metal}} = 0.8\,\mu\mathrm{m}$.

![Figure 11](./figures/figure_11.png)

*Page 5. Interpretation: Log-log plot of simulated volumetric capacitance density ($\mathrm{aF/\mu m^3}$) versus $L_{\min}=W_{\min}$ ($0.2\text{–}2.0\,\mu\mathrm{m}$), showing VB and VPP approaching the Semi-Empirical Upper Bound (Eq. 7) at small $L_{\min}$ with $1/L_{\min}^2$ scaling.*

### Figure 12: Field usage efficiencies for $L_{\min}/t_{\mathrm{ox}} \ll 1$, $L_{\min}/t_{\mathrm{ox}} \approx 1$ and $L_{\min}/t_{\mathrm{ox}} \gg 1$.

![Figure 12](./figures/figure_12.png)

*Page 6. Interpretation: 3D bar charts of $c_x/c$, $c_y/c$, and $c_z/c$ across three $L_{\min}/t_{\mathrm{ox}}$ regimes, illustrating purely lateral field usage in VB/VPP versus regime-dependent vertical coupling in PW, woven, and quasifractal designs.*

### Figure 13: Capacitance densities for $L_{\min}/t_{\mathrm{ox}} \ll 1$ and $L_{\min}/t_{\mathrm{ox}} \gg 1$.

![Figure 13](./figures/figure_13.png)

*Page 7. Interpretation: Comparison of capacitance density across seven topologies showing complete rank reversal between $L_{\min}/t_{\mathrm{ox}} \ll 1$ (VB/VPP best) and $L_{\min}/t_{\mathrm{ox}} \gg 1$ (HPP best).*

### Figure 14: Die micrographs of the test capacitors. (a) First set for $L_{\min} = W_{\min} = 0.5\,\mu\mathrm{m}$. (b) Second set for $L_{\min} = W_{\min} = 0.24\,\mu\mathrm{m}$.

![Figure 14](./figures/figure_14.png)

*Page 7. Interpretation: Die photographs of (a) the 3-metal $0.5\,\mu\mathrm{m}$ test structures (VPP, HPP, HB/PW) and (b) the 7-metal $0.24\,\mu\mathrm{m}$ same-die 1-pF and 10-pF test structures (VPP, VB, HPP).*

### Figure 15: Capacitance distribution of the VPP, PW, and HPP structures.

![Figure 15](./figures/figure_15.png)

*Page 8. Interpretation: Quarter-wafer histogram of normalized capacitance showing VPP tightly clustered at $100\%$ while PW and HPP exhibit much wider spread ($94\%\text{–}106\%$).*

### Figure 16: High frequency admittance measurement results for the HPP, VB, and VPP structures.

![Figure 16](./figures/figure_16.png)

*Page 9. Interpretation: Measured admittance magnitude ($2\text{–}40\,\mathrm{GHz}$) and $R_s$-$L_s$-$C$ circuit fits for 1-pF capacitors, confirming $f_{\mathrm{res}} > 40\,\mathrm{GHz}$ for VPP and $37.1\,\mathrm{GHz}$ for VB versus $21\,\mathrm{GHz}$ for HPP.*

### Figure 17: Ortho-normal decomposition into lateral and vertical parallel plates.

![Figure 17](./figures/figure_17.png)

*Page 10. Interpretation: Geometric vector representation of $c_{\max} = \sqrt{c_{x,\max}^2 + c_{y,\max}^2 + c_{z,\max}^2}$ underlying the Semi-Empirical Upper Bound (Eq. 7).*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported (custom 3D relaxation field solver described via [15]) |
| Data | Not reported |
| Supplement | Not reported |

## References

1. M. E. Elta, A. Chu, L. J. Mahoney, R. T. Cerretani, and W. E. Courtney, "Tantalum oxide capacitors for GaAs monolithic integrated circuits," *IEEE Electron Device Lett.*, vol. EDL-3, May 1982.
2. M. N. Yoder, "Recessed interdigitated integrated capacitor," U.S. Patent 4 409 608, Oct. 11, 1983.
3. O. E. Akcasu, "High capacitance structure in a semiconductor device," U.S. Patent 5 208 725, May 4, 1993.
4. A. C. C. Ng and M. Saran, "Capacitor structure for an integrated circuit," U.S. Patent 5 583 359, Dec. 10, 1996.
5. H. Samavati, A. Hajimiri, A. R. Shahani, G. N. Nasserbakht, and T. H. Lee, "Fractal capacitors," *IEEE J. Solid-State Circuits*, vol. 33, pp. 2035–2041, Dec. 1998.
6. A. Stolmeijer and D. C. Greenlaw, "High quality capacitor for sub-micrometer integrated circuits," U.S. Patent 5 939 766, Aug. 17, 1999.
7. A. Hajimiri and R. Aparicio, "Capacity limits of lateral flux and quasifractal capacitors," in *2000 Symp. VLSI Technology*, withdrawn after submission.
8. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of lateral flux integrated capacitors," in *IEEE CICC Dig. Tech. Papers*, May 2001, pp. 365–368.
9. J. B. Marion and W. F. Hornyak, *Principles of Physics*. New York: Holt-Saunders, 1984.
10. G. D. Alley, "Interdigital capacitors and their application to lumped-element microwave integrated circuits," *IEEE Trans. Microwave Theory Tech.*, vol. 18, pp. 1028–1033, Dec. 1970.
11. J. L. Hobdell, "Optimization of interdigital capacitors," *IEEE Trans. Microwave Theory Tech.*, vol. 27, pp. 788–791, Sept. 1979.
12. R. Esfandiari, D. W. Maki, and M. Siracusa, "Design of integrated capacitors and their application to gallium arsenide monolithic filters," *IEEE Trans. Microwave Theory Tech.*, vol. 31, pp. 57–64, Jan. 1983.
13. E. Pattenpaul, H. Kapusta, A. Weisgerber, H. Mampe, J. Luginsland, and I. Wolff, "CAD models of lumped elements on GaAs up to 18 GHz," *IEEE Trans. Microwave Theory Tech.*, vol. 36, pp. 294–304, Feb. 1988.
14. K. C. Huang, D. Hyland, A. Jenkins, D. Edwards, and D. Dew-Hughes, "A miniaturized interdigital microstrip bandpass filter," *IEEE Trans. Appl. Superconduct.*, vol. 9, pp. 3889–3892, June 1999.
15. J. C. Strikwerda, *Finite Difference Schemes and Partial Differential Equations*. Belmont, CA: Wadsworth, 1989.
16. J. D. Jackson, *Classical Electrodynamics*. New York: Wiley, 1999.

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (10 pages, 17 figures, 4 tables).
- Pass 1: initial draft (UTF-8); equations transcribed from PDF page renders; tables transcribed from PNG/PDF because PDF tables are rasterized.

### Pass 2 audit log:

- Page 1: fig_caps=[1] table_caps=[] raster_imgs=[1]; Pass 2 — captured full bibliographic block (authors, Caltech affiliation, JSSC Vol. 37 No. 3 March 2002 pp. 384–393, PII, Index Terms), abstract/problem statement/motivation, and Figure 1 embed.
- Page 2: fig_caps=[2, 3] table_caps=[] raster_imgs=[2]; Pass 2 — captured Section II (density effects on $f_{\mathrm{res}}$, $Q$, bottom-plate cap), Section III Eq. (1)–(3), and Figures 2 and 3 embeds.
- Page 3: fig_caps=[4] table_caps=[] raster_imgs=[1]; Pass 2 — captured Eq. (4)–(6) (Theoretical Limit 1, TL1), notation for $L_{\min}, W_{\min}, t_{\mathrm{ox}}, t_{\mathrm{metal}}$, and Figure 4 embed.
- Page 4: fig_caps=[5, 6, 7, 8] table_caps=[] raster_imgs=[4]; Pass 2 — captured Section IV descriptions of VPP, VB, modified VB, and modified VPP, via-resistance parallel-reduction argument, and Figures 5–8 embeds.
- Page 5: fig_caps=[9, 10, 11] table_caps=[] raster_imgs=[6]; Pass 2 — captured lithography vs. oxide-thickness matching hypothesis, Section V simulation setup ($t_{\mathrm{ox}}=t_{\mathrm{metal}}=0.8\,\mu\mathrm{m}$), and Figures 9–11 embeds.
- Page 6: fig_caps=[12] table_caps=[] raster_imgs=[1]; Pass 2 — captured $L_{\min}/t_{\mathrm{ox}}$ scaling regimes ($1/L_{\min}^2$ vs. plateau), via field-enhancement explanation, and Figure 12 embed.
- Page 7: fig_caps=[13, 14] table_caps=[I] raster_imgs=[3]; Pass 2 — captured Figure 13, Figure 14, Table I ($L_{\min}=W_{\min}=0.1\,\mu\mathrm{m}$, $t_{\mathrm{ox}}=t_{\mathrm{metal}}=1\,\mu\mathrm{m}$), and Section VI First Set process/measurement details ($0.5\,\mu\mathrm{m}$ 3-metal).
- Page 8: fig_caps=[15] table_caps=[II, III] raster_imgs=[3]; Pass 2 — captured Table II, Table III, Figure 15, wafer-to-wafer tolerance results (22 sites), and Second Set 1-pF process/measurement details ($0.24\,\mu\mathrm{m}$ 7-metal, 37 sites).
- Page 9: fig_caps=[16] table_caps=[IV] raster_imgs=[2]; Pass 2 — captured Figure 16, Table IV (10-pF results), 10-pF/1-pF ratio matching ($\sigma_r/r_{\mathrm{ave}}$: $0.6\%$, $1\%$, $1.3\%$), Section VII Conclusions, and Appendix Eq. (7) Semi-Empirical Upper Bound.
- Page 10: fig_caps=[17] table_caps=[] raster_imgs=[3]; Pass 2 — captured Figure 17, Acknowledgment (Conexant Systems), and all 16 bibliography entries [1]–[16].

### Pass 3 accuracy audit:

- Verified: Author names/order (Roberto Aparicio, Ali Hajimiri), venue (IEEE JSSC, Vol. 37, No. 3, March 2002, pp. 384–393), all 7 equations (Eq. 1–7) against PDF page renders, all 16 references, and all numeric values in Tables I–IV against PDF pages 7–9 and `table_*.png`.
- Corrected: Fixed 6 figure crops via `render_pdf_clip.py` (`z_manual`) where automatic candidates bled into adjacent figures/tables or cropped panels (Figs. 5, 8, 10, 14, 15, 16), and switched 11 figures from vector/default candidates to clean raster candidates to eliminate page-header/edge bleed. Replaced garbled `table_ii.md`/`table_iii.md`/`table_iv.md` auto-extractions with full cell-verified transcriptions from PDF pages 7–9. Fixed minor typo in `Table IV` description ($0.28\,\mu\mathrm{m}$).

### Pass 3: Figure selection

- Fig. 1: `c_column_raster` — clean raster without title text bleed.
- Fig. 2: `c_column_raster` — clean raster without header text.
- Fig. 3: `c_column_raster` — clean raster without header text.
- Fig. 4: `d_full_width_raster` — clean full-width raster without header text.
- Fig. 5: `z_manual` — `manual_clip` isolating Fig. 5 VPP from Fig. 7.
- Fig. 6: `c_column_raster` — clean raster of Fig. 6 VB structure.
- Fig. 7: `c_column_raster` — clean raster without left-edge crop or header text.
- Fig. 8: `z_manual` — `manual_clip` isolating Fig. 8 modified VPP.
- Fig. 9: `d_full_width_raster` — clean full-width raster without header text.
- Fig. 10: `z_manual` — `manual_clip` capturing all three quasifractal panels (a)–(c).
- Fig. 11: `c_column_raster` — clean raster preserving y-axis labels.
- Fig. 12: `d_full_width_raster` — clean full-width raster without header text.
- Fig. 13: `c_column_raster` — clean raster without page-number bleed or right-edge crop.
- Fig. 14: `z_manual` — `manual_clip` capturing both die micrograph panels (a) and (b).
- Fig. 15: `z_manual` — `manual_clip` isolating Fig. 15 histogram from Tables II and III.
- Fig. 16: `z_manual` — `manual_clip` isolating Fig. 16 admittance plot from Table IV.
- Fig. 17: `c_column_raster` — clean raster without header text.

### Pass 3: Table extraction

- Table I: `needs_manual_review: true` (`image_only` in `tables_manifest.json`); transcribed manually from `table_i.png` and verified all 10 rows × 3 columns against PDF page 7.
- Table II: PDF table is rasterized (`table_ii.md` captured only caption text); transcribed manually from `table_ii.png` and verified all 3 structure rows × 11 columns plus footnotes `a` and `b` against PDF page 8.
- Table III: `table_iii.png` clip was misplaced below caption and `table_iii.md` contained body prose; transcribed manually from PDF page 8 render (`paper.pdf`) and verified all 4 rows × 10 columns.
- Table IV: PDF table is rasterized (`table_iv.md` captured only caption text); transcribed manually from `table_iv.png` and verified all 4 rows × 10 columns against PDF page 9.

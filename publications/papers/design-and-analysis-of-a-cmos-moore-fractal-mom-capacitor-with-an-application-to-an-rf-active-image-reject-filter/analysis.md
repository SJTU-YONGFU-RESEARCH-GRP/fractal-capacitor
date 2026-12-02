# Design and Analysis of a CMOS Moore Fractal MOM Capacitor With an Application to an RF Active Image Reject Filter

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Arup Ray, Arijit De, and Tarun Kanti Bhattacharyya |
| Affiliations | Advanced Technology Development Centre, and Department of Electronics and Electrical Communication Engineering, Indian Institute of Technology Kharagpur (IIT Kharagpur), Kharagpur 721302, India |
| Venue | IEEE Transactions on Electron Devices |
| Venue type | journal |
| Year | 2022 (published online Dec. 7, 2021; current version Jan. 24, 2022) |
| Volume / issue / pages | Vol. 69, No. 2, pp. 704-710 |
| Paper DOI | https://doi.org/10.1109/TED.2021.3131640 |
| arXiv | Not applicable |
| URL | https://doi.org/10.1109/TED.2021.3131640 |
| Keywords | Fractal capacitor, image reject filter (IRF), lateral flux capacitor, on-chip capacitor, Q factor, radio frequency (RF) passive component, self-resonance frequency (SRF) |
| Open access | No (IEEE copyright 2021) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Proposes a four-metal-layer lateral-flux metal-oxide-metal (FMLC) capacitor using a 5th-order Moore fractal geometry in a 0.18-um RF CMOS process without extra masking steps.
- Vertical shorting vias (36 vias per capacitor plate per inter-metal dielectric layer) connect M4-M3-M2-M1 in parallel to maximize horizontal flux linkage while keeping bottom-plate parasitic capacitance $C_b$ around 7.4 fF.
- Achieves 1.15 pF capacitance ($272.2 \times 10^{-3}\text{ fF}/\mu\text{m}^2$ at 1 GHz, 125.6 Q at 1 GHz), Q = 51.68 at 2.4 GHz, and a self-resonance frequency (SRF) of 13.5 GHz in a $65 \times 65\ \mu\text{m}^2$ silicon area.
- Demonstrates a 3-D statistical variability analysis ($\sigma_C = 48.56\text{ fF}$ for 5% Gaussian variation in $L_{\min} = 0.5\ \mu\text{m}$) and provides closed-form design equations.
- Validates the capacitor in a fabricated active third-order RF image reject filter (IRF) with a 9.6-nH on-chip inductor ($Q = 3.8$ at 1.8 GHz), achieving >35 dB (36.2 dB) image rejection at 1.8 GHz and near-zero insertion loss at 2.4 GHz.

## Problem statement

On-chip RF capacitors in CMOS processes must simultaneously achieve high capacitance density, high quality factor ($Q$), high linearity, high breakdown voltage, low bottom-plate parasitics, and low process variability while scaling in area alongside active devices. Gate-oxide and MOSFET capacitors offer high density but suffer from nonlinearity, high series resistance, and dc biasing requirements; conventional vertical-flux metal-metal (MM) capacitors are linear and passive but have low capacitance density due to thick, low-$\kappa$ ($\approx 4$) inter-metal silicon oxide dielectrics; and metal-insulator-metal (MIM) capacitors require extra masking steps and high-$\kappa$ ($\approx 25$) deposition, increasing fabrication cost and imposing minimum-size foundry constraints. Prior lateral-flux fractal MOM capacitors either waste edge area (Koch quasi-fractal), use single metal layers with lower density, or rely on complex non-uniform geometries (chord fractal) without variability or circuit-model characterization.

## Motivation

As CMOS technology scales, back-end-of-line (BEOL) lateral metal spacing $L_{\min}$ shrinks while inter-metal dielectric (IMD) thickness $t_{\text{ox}}$ remains relatively thick to suppress vertical crosstalk, making lateral-flux MOM capacitors increasingly attractive because their capacitance density scales naturally with lithography without extra process masks. Furthermore, in integrated heterodyne RF front-ends (such as 2.4-GHz receivers with a 2.1-GHz LO and 1.8-GHz LTE interferer image band), replacing bulky off-chip SAW filters with on-chip active image reject filters (IRFs) requires high-density, high-$Q$ capacitors at the lower image frequency.

## Prior art

- **Gate-oxide / MOSFET capacitors [1]:** High capacitance density, but nonlinear, high parasitic series resistance, and require dc bias.
- **MIM capacitors [2], [3]:** High-$\kappa$ ($\approx 25$) dielectric between metal layers gives high density, but adds extra masking steps/cost and foundry minimum-size limits.
- **Koch quasi-fractal MOM capacitor (Samavati et al. [5]):** 4-layer CMOS capacitor cross-connected vertically to use both horizontal and vertical flux; achieves $225 \times 10^{-3}\text{ fF}/\mu\text{m}^2$ and $Q = 23$ at 1 GHz (SRF = 3.7 GHz), but wastes edge silicon area and uses an extra metal layer for contacts.
- **Theoretical capacity limits (Aparicio & Hajimiri [6]):** Derived upper bounds for orthogonal capacitance densities and showed that horizontal and vertical capacitances are correlated and cannot be maximized simultaneously; 4-layer H-flux achieved $158.3 \times 10^{-3}\text{ fF}/\mu\text{m}^2$, $Q = 14.5$, SRF = 3.65 GHz.
- **Single-layer fractal MOM capacitors [7]-[10]:** Hilbert [7], fractal spiral on PCB [8] ($16 \times 10^{-3}\text{ fF}/\mu\text{m}^2$, $Q = 250$), RF MEMS fractal [9] ($3.5 \times 10^{-3}\text{ fF}/\mu\text{m}^2$, $Q = 5$), and chord-fractal in 0.18-um CMOS [10] ($111 \times 10^{-3}\text{ fF}/\mu\text{m}^2$, $Q = 18$, SRF = 17.1 GHz). None of [7]-[10] include variability analysis, and [7]-[9] lack a parasitic circuit model.
- **Active image reject filters [11]-[16]:** BJT-based [11] and CMOS-based [12]-[16] active IRFs use negative feedback to cancel low inductor $Q$ (3-10), including minimum-$g_m$ zero-loss formulation [15] and tunable varactor IRFs [16].

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: CMOS lateral-flux Moore fractal MOM capacitor design, parasitic/variability modeling, and active RF image reject filter application in 0.18-um RF CMOS.

## Method / approach

### 1. Moore Fractal Geometry and Four-Metal-Layer Stacking

A Moore fractal (closed-loop variant of the Hilbert curve) of order $n = 5$ is chosen because its perimeter-to-area ratio grows steadily up to $n = 5$ and saturates thereafter, and it permits feeding the capacitor plates from the center of opposite edges without disturbing the fractal symmetry. The smallest straight segment $s$ for outer inner-plate edge dimension $d = 62\ \mu\text{m}$ is:

$$s = \frac{d}{2^n - 1}$$

With $n = 5$ and $d = 62\ \mu\text{m}$, $s = 2\ \mu\text{m}$. Including the $0.5\ \mu\text{m}$ gap $L_{\min}$ between inner and outer plates on M4 and $1\ \mu\text{m}$ outer-plate periphery width, the total capacitor footprint is $65 \times 65\ \mu\text{m}^2$.

Instead of cross-connecting plates across layers (which [6] proved suboptimal because orthogonal fluxes cannot be maximized simultaneously), identical fractal plates on M4, M3, M2, and M1 are connected in parallel using straight vertical vias (36 vias per plate per IMD layer, modeled as $2 \times 2$ arrays of $1.07 \times 1.07\ \mu\text{m}^2$ between M4-M3 and $0.78 \times 0.78\ \mu\text{m}^2$ between M3-M2 and M2-M1). From [6], the theoretical volume capacitance density bound is:

$$c_{\max} = \epsilon_0 \epsilon_r \left[ \frac{2}{L_{\min}(L_{\min} + W_{\min})} + \frac{1}{t_{\text{ox}}(t_{\text{ox}} + t_m)} \right]$$

Because $t_{\text{ox}} > L_{\min}$, lateral flux dominates; stacking 4 layers in parallel theoretically scales the first term from 2 to 8, though practical gains are lower because M3/M2/M1 metal thicknesses $t_m$ are less than half that of M4.

### 2. Analytical Design Equations

For Moore fractal order $n$:
1. Count of smallest segment $s$: $s_n = 4 s_{n-1} + 3$ with $s_1 = 3$ (gives $s_5 = 1023$).
2. Lateral plate length: $L_l = s_n + 1$ ($L_l = 1024$).
3. Per-layer capacitance: $C_i = \epsilon_0 \epsilon_{\text{re}} \cdot L_l \cdot s \cdot t_m / L_{\min}$ for $i = 1\text{ to }4$ (M4 to M1), where $\epsilon_{\text{re}}$ is the effective relative permittivity.
4. Total capacitance: $C_t = \sum_{i=1}^{4} C_i$ (yields $C_1 = 0.43768\text{ pF}$, $C_2 = C_3 = C_4 = 0.19695\text{ pF}$, $C_t = 1.03\text{ pF}$, closely matching 1.15 pF simulated/measured when fringing corner capacitance is included).

### 3. Parameter Extraction and Active IRF Design

Two-port $Y$-parameters give:

$$C = -\frac{\text{Im}(Y_{21})}{2\pi f}, \qquad Q = \frac{\text{Im}(Y_{11})}{\text{Re}(Y_{11})}$$

An ideal passive third-order IRF (shunt $L_1$-$C_1$ resonator in parallel with shunt $C_2$) has input impedance:

$$Z_{\text{in}} = \frac{s^2 L_1 C_1 + 1}{s(s^2 L_1 C_1 C_2 + C_1 + C_2)}$$

With finite inductor $Q = 3.8$, passive isolation degrades to $<10\text{ dB}$. Placing the passive network in the negative-feedback loop of an nMOS ($M_1$) yields gate-looking impedance:

$$Z_{\text{inG}} = s L_1 + \frac{1}{s C_{\text{eqs1}}} + \frac{g_m}{s^2 C_{\text{gs}} C_1} + R_1 + R_g$$

Adjusting $I_{\text{bias}}$ (via tail nMOS $M_2$) sets $g_m$ to cancel inductor series resistance $R_1$ and gate resistance $R_g$. A bias tee ($R_c$, $C_c$) is added at $M_1$'s gate, and shunt $C_1, C_2$ are placed across $M_1$ gate-source to absorb intrinsic $c_{\text{gs}}$ ($C_{\text{gs}} = C_1 + C_2 + c_{\text{gs}}$). Using $C_1 = 1.15\text{ pF}$ (4-layer FMLC), $C_2 = 0.94\text{ pF}$ (3-layer M4-M2), and $L_1 = 9.6\text{ nH}$ ($Q = 3.8$ at 1.8 GHz), the IRF targets a 1.8-GHz notch and 2.4-GHz passband.

## Experimental setup

- **Technology:** Four-metal-layer, one-passivation-layer 0.18-um RF CMOS process (Al-alloy metal, USG IMD $\epsilon_r = 4.2$, passivation $\epsilon_r = 7$).
- **EM & Circuit Simulation:** Ansys HFSS full-wave 3-D EM solver (with $2 \times 2$ lumped via arrays to reduce simulation time); Keysight ADS circuit simulator for curve-fitting de-embedded $S$-parameters to the 5-element parasitic model ($C, C_b, R_s, L_s$).
- **Statistical Variability:** 3-D full-wave HFSS sweep assuming Gaussian $L_{\min}$ ($\mu = 0.5\ \mu\text{m}$, $\sigma = 5\%$).
- **On-Wafer RF Measurement:** Cascade Microtech PLV 50 thermal-chuck probe station, 200-um pitch |Z| GSG probes, Keysight PNA-X N5242A VNA, short-open-load-thru (SOLT) calibration on impedance standard substrate, followed by pad de-embedding [21].

## Results summary

- **Capacitance & $Q$ scaling across layers (at 2.4 GHz):** M4 only gives $C = 0.51\text{ pF}$, $Q = 109.27$, SRF = 20.5 GHz; M4-M3 gives $C = 0.72\text{ pF}$; M4-M3-M2 gives $C = 0.94\text{ pF}$; M4-M3-M2-M1 (FMLC) gives $C = 1.15\text{ pF}$, $Q = 51.68$, SRF = 13.5 GHz (13.4 GHz in Fig. 4 text vs 13.5 GHz in abstract/Table II), and $C_b = 7.4\text{ fF}$, $R_s = 1.11\ \Omega$, $L_s = 124.7\text{ pH}$.
- **Comparison at 1 GHz (Table II):** FMLC achieves $272.2 \times 10^{-3}\text{ fF}/\mu\text{m}^2$ capacitance density and $Q = 125.6$, outperforming prior CMOS lateral-flux fractal MOM capacitors [5], [6], [10].
- **Variability:** For 5% Gaussian variation in $L_{\min}$ ($\mu = 0.5\ \mu\text{m}$), modal capacitance is 1.08 pF with standard deviation $\sigma_C = 48.56\text{ fF}$ ($\approx 4.5\%$).
- **Active IRF:** Measured $L_1 = 9.6\text{ nH}$ with $Q = 3.8$ at 1.8 GHz; post-layout simulated and measured $|S|$-parameters show $>35\text{ dB}$ (36.2 dB in Table II) notch attenuation at 1.8 GHz and practically zero insertion loss at 2.4 GHz.

## Contributions

- Design and silicon demonstration of a four-metal-layer lateral-flux Moore fractal MOM capacitor (FMLC) in 0.18-um RF CMOS using straight vertical vias rather than cross-connections.
- Full-wave EM, on-wafer RF measurement, and high-frequency parasitic circuit-model extraction ($C, C_b, R_s, L_s$) across 1- to 4-layer configurations and via counts (4, 9, 36 vias/plate/layer).
- Statistical 3-D full-wave variability analysis quantifying capacitance sensitivity to $L_{\min}$ contour variation.
- Closed-form four-step analytical design procedure to size a Moore fractal MOM capacitor for a target capacitance.
- Design and fabrication of an active third-order RF image reject filter (1.8-GHz notch, 2.4-GHz passband) using the FMLC and an on-chip inductor.

## Innovations

- **Moore fractal over Koch/Hilbert/chord fractals:** Unlike Koch [5] or chord [10] fractals, the 5th-order Moore fractal fills a square area uniformly up to the edges and supports symmetric center-edge port feeding without disrupting the fractal pattern.
- **Parallel vertical via stacking without cross-connection:** Exploiting [6]'s finding that orthogonal fluxes cannot be simultaneously maximized, connecting identical plates on M4-M1 in parallel maximizes lateral flux linkage and keeps bottom-plate capacitance $C_b \approx 7.4\text{ fF}$ negligible.
- *Analysis:* **Correlated single-parameter variability:** Because the Moore fractal is a closed loop in a fixed $65 \times 65\ \mu\text{m}^2$ area, $L_{\min}$ and total inner-plate length $s$ are inversely coupled, simplifying 3-D statistical variation analysis to a single independent variable ($L_{\min}$).

## Limitations and future work

- **Layer thickness asymmetry:** Lower metal layers (M3, M2, M1) have less than half the metal thickness $t_m$ of top metal M4, preventing the theoretical $4\times$ ($2 \to 8$) lateral-flux scaling from being fully realized and reducing $Q$ from 109.27 (M4) to 51.68 (FMLC) at 2.4 GHz.
- **SRF and $L_s$ trade-off:** Longer fractal current paths and vertical via stacks increase series inductance $L_s$ (118.5 pH to 124.7 pH), shifting SRF down from 20.5 GHz to 13.4-13.5 GHz.
- **Unaccounted fringing corners:** The analytical formula underpredicts the 1.15-pF extracted capacitance ($C_t = 1.03\text{ pF}$) because fringing corner capacitances are omitted.
- **IRF metrics:** The paper does not report active IRF dc power consumption, noise figure (NF), or linearity (IIP3/P1dB), nor temperature/corner measurements of the fabricated chip.

## Research opportunity

1. **Gap from prior art:** Earlier fractal MOM works [7]-[10] lacked statistical variability analysis and/or parasitic circuit models, while cross-connected 4-layer designs [5] suffered lower $Q$ (23 at 1 GHz) and lower SRF (3.7 GHz).
2. **Gap from this paper:** Evaluated only in a 0.18-um 4-metal Al CMOS node at a single $65 \times 65\ \mu\text{m}^2$ footprint, with an analytical model that omits corner fringing and an active IRF characterized only by small-signal $|S|$-parameters (no NF, IIP3, or dc power).
3. **Concrete opportunities:**
   - *Analysis:* Extend the analytical design equations in Section III-D to include a closed-form corner-fringing capacitance term (fixing the 1.03 pF vs. 1.15 pF ~10% gap) and an analytical $L_s$ estimator for SRF prediction.
   - *Analysis:* Port the Moore FMLC topology to advanced FinFET/FD-SOI copper BEOL nodes (e.g., 28 nm / 22 nm / 16 nm with 6-10 metal layers) to quantify how uniform Cu thickness and tighter $L_{\min}$ scale $C$-density vs. $R_s$-induced $Q$ degradation.
   - *Analysis:* Characterize the active IRF's noise figure, linearity (IIP3), and dc power consumption, and explore varactor-assisted tuning on $C_1$/$C_2$ for multi-band LTE/5G image rejection.

## Pros and cons

### Pros

- **Strong measured silicon performance:** Achieves the highest capacitance density ($272.2 \times 10^{-3}\text{ fF}/\mu\text{m}^2$ at 1 GHz) and $Q$ (125.6 at 1 GHz, 51.68 at 2.4 GHz) among compared CMOS lateral-flux MOM capacitors in Table II, with 13.5 GHz SRF and no extra masks.
- **Complete characterization flow:** Combines 3-D EM simulation (HFSS), on-wafer VNA measurements with de-embedding, 5-element parasitic extraction, 3-D statistical $L_{\min}$ variability analysis, and a fabricated RFIC demonstrator (active IRF).
- **Negligible substrate/bottom-plate coupling:** Vertical E-field confinement (Fig. 6) keeps $C_b \approx 7.4\text{ fF}$ (<0.7% of total $C$).

### Cons

- **Incomplete RFIC system metrics:** The active IRF demonstrator reports only $|S_{21}|$ and $|S_{11}|$ (Fig. 13(b)) and IRR (36.2 dB), omitting dc power consumption, noise figure, and linearity (IIP3), which are critical for LNA/receiver adoption.
- *Analysis:* **Minor internal inconsistencies:** The abstract and Table II list SRF = 13.5 GHz and $Q = 51.6$, while Section III-A text reports SRF = 13.4 GHz and $Q = 51.68$; Fig. 2 caption contains a typo ("explored view" for "exploded view").
- *Analysis:* **Simplified via modeling in EM:** Modeling 36 vias per plate as $2 \times 2$ lumped arrays to save HFSS runtime may slightly underestimate high-frequency current-crowding resistance $R_s$.

## Benchmarks and tables

### Table 1: EXTRACTED PARAMETERS OF THE DESIGNED CAPACITOR AT 2.4 GHz

Source page 4 (Table I).  
Data: [table_i.png](./tables/table_i.png) (note: automated CSV `table_i.csv` captured adjacent prose; table transcribed manually from PDF page 4).

| Capacitance due to Metal Layer | C (pF) | C_b (fF) | R_s (Ohm) | L_s (pH) |
| --- | --- | --- | --- | --- |
| M4 | 0.51 | 7.5 | 1.21 | 118.5 |
| M4-M3 | 0.72 | 7.2 | 1.17 | 120.7 |
| M4-M3-M2 | 0.94 | 7.6 | 1.14 | 122.3 |
| M4-M3-M2-M1 | 1.15 | 7.4 | 1.11 | 124.7 |

### Table 2: STATE-OF-ART LATERAL FLUX MOM CAPACITORS

Source page 6 (Table II).  
Data: [table_ii.png](./tables/table_ii.png) (image-only table; transcribed manually from PDF page 6).  
Notes: $^1$Capacitance density and $Q$ factor at 1 GHz; $^2$Center frequency = passband; $^3$Image reject ratio = max. power at passband / power at $f_{\text{stop}}$; NA = Not Applicable; H = horizontal, V = vertical.

| Reference, Technology | Capacitor designed | Structure | Capacitance density (fF/um^2) | Q factor | SRF (GHz) | RFIC designed | Center frequency (GHz) | Image frequency (GHz) | Image Reject Ratio (dB) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [5], CMOS | Yes | 4 layers, H- and V-flux | 225 x 10^-3 | 23 | 3.7 | No | NA | NA | NA |
| [6], CMOS | Yes | 4 layers, H-flux | 158.3 x 10^-3 | 14.5 | 3.65 | No | NA | NA | NA |
| [8], PCB | Yes | Single layer, H-flux | 16 x 10^-3 | 250 | 10.8 | No | NA | NA | NA |
| [9], MEMS | Yes | Single layer, H-flux | 3.5 x 10^-3 | 5 | 20 | No | NA | NA | NA |
| [10], 0.18 um CMOS | Yes | Single layer, H-flux | 111 x 10^-3 | 18 | 17.1 | No | NA | NA | NA |
| [12], 0.18 um CMOS | No | NA | NA | NA | NA | Yes, IRF | 5.25 | 4.25 | ~35 |
| [13], 0.13 um CMOS | No | NA | NA | NA | NA | Yes, IRF | 4.0 | 5.2 | ~35 |
| [14], 0.13 um CMOS | No | NA | NA | NA | NA | Yes, IRF | 8.0 | 5.77 | 40.91 |
| [15], 0.18 um CMOS | No | NA | NA | NA | NA | Yes, IRF | 7.0 | 5.8 | 35.7 |
| [16], 65 nm CMOS | No | NA | NA | NA | NA | Yes, IRF | 2.0 | 1.8 | 30 |
| Here, 0.18 um CMOS | Yes | 4 layers, H-flux | 272.2 x 10^-3 | 125.6 | 13.5 | Yes, IRF | 2.4 | 1.8 | 36.2 |

## Figures

### Figure 1: Recursive iteration of Moore fractal.

![Figure 1](./figures/figure_01.png)

*Page 2. Interpretation: Shows Moore fractal iterations $n = 1$ to $n = 4$, illustrating how segment size $s$ and outer edge $d$ scale to fill a square area uniformly with center-edge feeding.*

### Figure 2: Top and explored view of the designed four-metal layer capacitor.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Top and 3-D exploded views of the 5th-order FMLC showing the two interdigitated aluminum plates on M4-M1, $L_{\min} = 0.5\ \mu\text{m}$ spacing, and vertical connecting vias above SiOx and silicon.*

### Figure 3: Capacitor (a) simulation model and (b) die microphotograph.

![Figure 3](./figures/figure_03.png)

*Page 3. Interpretation: (a) HFSS 2-port simulation setup with ground ring and lumped ports 1 and 2, and (b) fabricated 0.18-um CMOS die microphotograph with GSG probe pads and zoomed DUT capacitor.*

### Figure 4: Variation of capacitance and Q factor with frequency.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Simulated (M4, M4-M3, M4-M3-M2, M4-M3-M2-M1) and measured FMLC capacitance and $Q$ vs. frequency (1-23 GHz), showing SRF shifting from 20.5 GHz down to 13.4 GHz as layers are added.*

### Figure 5: (a) Variation of Q with frequency for different number of vias per capacitor plate per layer and (b) RLC circuit for parasitic extraction.

![Figure 5](./figures/figure_05.png)

*Page 3. Interpretation: (a) $Q$-factor improvement when increasing via count from 4 to 9 to 36 per plate per layer, and (b) 5-element 2-port RLC model ($C, R_s, L_s, C_b$) used for ADS parasitic extraction.*

### Figure 6: Electric flux confinement in the FMLC at 2.4 GHz.

![Figure 6](./figures/figure_06.png)

*Page 4. Interpretation: Top and vertical cross-section E-field distributions at 2.4 GHz confirming strong lateral flux confinement between same-layer plates and minimal vertical leakage to adjacent layers or substrate.*

### Figure 7: (a) Capacitance and (b) histogram—PDF of capacitance values, for variation of Lmin, the minimum gap between metal lines.

![Figure 7](./figures/figure_07.png)

*Page 4. Interpretation: (a) Linear decrease of 2.4-GHz capacitance as $L_{\min}$ varies from $0.45$ to $0.55\ \mu\text{m}$, and (b) derived PDF histogram with 1.08 pF mode and $\sigma_C = 48.56\text{ fF}$ for 5% Gaussian $L_{\min}$ variation.*

### Figure 8: (a) Single LC resonator as band stop filter, (b) double LC resonator as bandpass filter, and (c) ideal passive IRF.

![Figure 8](./figures/figure_08.png)

*Page 5. Interpretation: Evolution from (a) a single shunt $L_1 C_1$ notch filter to (b) a dual-resonator bandpass filter and (c) the third-order ideal passive IRF obtained by removing $L_2$.*

### Figure 9: (a) |S|-parameter and (b) transmission phase response comparison of a lossless and lossy IRF.

![Figure 9](./figures/figure_09.png)

*Page 5. Interpretation: Comparison of ideal ($Q = \infty$) and lossy ($Q = 3.8$) passive IRFs, showing that finite inductor $Q$ degrades 1.8-GHz image rejection to $<10\text{ dB}$ and flattens the $180^\circ$ phase transition.*

### Figure 10: (a) General third-order active IRF and its (b) equivalent small-signal circuit model.

![Figure 10](./figures/figure_10.png)

*Page 5. Interpretation: (a) Third-order active IRF using nMOS $M_1$ in negative feedback to compensate inductor loss, and (b) its small-signal equivalent circuit with $R_1, R_g, C_{\text{gs}}, g_m v_{\text{gs}}$.*

### Figure 11: Schematic of the implemented active IRF.

![Figure 11](./figures/figure_11.png)

*Page 6. Interpretation: Complete implemented active IRF schematic incorporating bias tee ($R_c, C_c$), shunt $C_1, C_2$ across $M_1$ gate-source to absorb $c_{\text{gs}}$, and tail current source $M_2$ for $I_{\text{bias}}$ control.*

### Figure 12: (a) Die microphotograph of the test inductor and its (b) inductance L and Q variation with frequency.

![Figure 12](./figures/figure_12.png)

*Page 6. Interpretation: (a) Fabricated 9.6-nH test inductor die photo with GSG pads, and (b) simulated vs. measured $L_1$ and $Q$ over 0-8.5 GHz, confirming $Q = 3.8$ at 1.8 GHz.*

### Figure 13: (a) Implemented active IRF with lateral flux fractal capacitors and its (b) S-parameter variation with frequency.

![Figure 13](./figures/figure_13.png)

*Page 6. Interpretation: (a) Active IRF die microphotograph labeling $L_1, C_1, C_2, C_{\text{gs}}, R_c, C_c$, and (b) post-layout simulated vs. measured $|S_{21}|$ and $|S_{11}|$, demonstrating $>35\text{ dB}$ notch at 1.8 GHz and near-zero insertion loss at 2.4 GHz.*

## Reproducibility

| Artifact | Link / status |
| --- | --- |
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. J. Y. Yang, J. Ma, C. H. Lee, and G. Yoo, "Polycrystalline/amorphous HfO2 bilayer structure as a gate dielectric for beta-Ga2O3 MOS capacitors," *IEEE Trans. Electron Devices*, vol. 68, no. 3, pp. 1011-1015, Mar. 2021. DOI: [10.1109/TED.2021.3053189](https://doi.org/10.1109/TED.2021.3053189)
2. C. Lien et al., "The demonstration of high-performance multilayer BaTiO3/BiFeO3 Stack MIM capacitors," *IEEE Trans. Electron Devices*, vol. 65, no. 11, pp. 4834-4838, Nov. 2018. DOI: [10.1109/TED.2018.2868849](https://doi.org/10.1109/TED.2018.2868849)
3. H. Omran, H. Alahmadi, and K. N. Salama, "Matching properties of femtofarad and sub-femtofarad MOM capacitors," *IEEE Trans. Circuits Syst. I, Reg. Papers*, vol. 63, no. 6, pp. 763-772, Jun. 2016. DOI: [10.1109/TCSI.2016.2537824](https://doi.org/10.1109/TCSI.2016.2537824)
4. S. Jeyaraman, V. N. R. Vanukuru, D. Nair, and A. Chakravorty, "Modeling of high-Q conical inductors and MOM capacitors for millimeter-wave applications," *IEEE Trans. Electron Devices*, vol. 67, no. 12, pp. 5646-5652, Dec. 2020. DOI: [10.1109/TED.2020.3029236](https://doi.org/10.1109/TED.2020.3029236)
5. H. Samavati, A. Hajimiri, A. R. Shahani, G. N. Nasserbakht, and T. H. Lee, "Fractal capacitors," *IEEE J. Solid-State Circuits*, vol. 33, no. 12, pp. 2035-2041, Dec. 1998. DOI: [10.1109/4.735545](https://doi.org/10.1109/4.735545)
6. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE J. Solid-State Circuits*, vol. 37, no. 3, pp. 384-393, Mar. 2002. DOI: [10.1109/4.987091](https://doi.org/10.1109/4.987091)
7. C. Gimeno, S. Celma, B. Calvo, and J. Revuelto, "Hilbert curve based lateral flux capacitors," in *Proc. Spanish Conf. Electron Devices*, Santiago de Compostela, Spain, Feb. 2009, pp. 219-222. DOI: [10.1109/SCED.2009.4800470](https://doi.org/10.1109/SCED.2009.4800470)
8. P. Akhendra Kumar and N. Bheema Rao, "Fractal spiral capacitor for wireless applications," *Electron. Lett.*, vol. 52, no. 6, pp. 481-483, Mar. 2016. DOI: [10.1049/el.2015.3420](https://doi.org/10.1049/el.2015.3420)
9. A. M. Elshurafa, A. G. Radwan, A. Emira, and K. N. Salama, "RF MEMS fractal capacitors with high self-resonant frequencies," *J. Microelectromech. Syst.*, vol. 21, no. 1, pp. 10-12, Feb. 2012. DOI: [10.1109/JMEMS.2011.2175367](https://doi.org/10.1109/JMEMS.2011.2175367)
10. C.-T. Chien and H.-M. Hsu, "Chord-fractal capacitor in CMOS technology," *IEEE Trans. Electron Devices*, vol. 63, no. 12, pp. 4642-4646, Dec. 2016. DOI: [10.1109/TED.2016.2615866](https://doi.org/10.1109/TED.2016.2615866)
11. J. A. Macedo and M. A. Copeland, "A 1.9-GHz silicon receiver with monolithic image filtering," *IEEE J. Solid-State Circuits*, vol. 33, no. 3, pp. 378-386, Mar. 1998. DOI: [10.1109/4.661203](https://doi.org/10.1109/4.661203)
12. T.-K. Nguyen, N.-J. Oh, C.-Y. Cha, Y.-H. Oh, G.-J. Ihm, and S.-G. Lee, "Image-rejection CMOS low-noise amplifier design optimization techniques," *IEEE Trans. Microw. Theory Techn.*, vol. 53, no. 2, pp. 538-547, Feb. 2005. DOI: [10.1109/TMTT.2004.840744](https://doi.org/10.1109/TMTT.2004.840744)
13. A. Vallese, A. Bevilacqua, C. Sandner, M. Tiebout, A. Gerosa, and A. Neviani, "Analysis and design of an integrated notch filter for the rejection of interference in UWB systems," *IEEE J. Solid-State Circuits*, vol. 44, no. 2, pp. 331-343, Feb. 2009. DOI: [10.1109/JSSC.2008.2010984](https://doi.org/10.1109/JSSC.2008.2010984)
14. Y. Li et al., "A novel low-power notch-enhanced active filter for ultrawideband interferer rejected LNA," *IEEE Trans. Microw. Theory Techn.*, vol. 69, no. 3, pp. 1684-1697, Mar. 2021. DOI: [10.1109/TMTT.2021.3053264](https://doi.org/10.1109/TMTT.2021.3053264)
15. J.-Y. Lin and H.-K. Chiou, "Power-constrained third-order active notch filter applied in IR-LNA for UWB standards," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 58, no. 1, pp. 11-15, Jan. 2011. DOI: [10.1109/TCSII.2010.2092825](https://doi.org/10.1109/TCSII.2010.2092825)
16. K. Kwon, S. Kim, and K. Y. Son, "A hybrid transformer-based CMOS duplexer with a single-ended notch-filtered LNA for highly integrated tunable RF front-ends," *IEEE Microw. Wireless Compon. Lett.*, vol. 28, no. 11, pp. 1032-1034, Nov. 2018. DOI: [10.1109/LMWC.2018.2869302](https://doi.org/10.1109/LMWC.2018.2869302)
17. H. Sagan, *Space-Filling Curves*. New York, NY, USA: Springer-Verlag, 1994. DOI: not found
18. A. Ray, A. De, and T. K. Bhattacharyya, "A package-cognizant CMOS on-chip antenna for 2.4 GHz free-space and implantable applications," *IEEE Trans. Antennas Propag.*, vol. 69, no. 11, pp. 7355-7363, Nov. 2021. DOI: [10.1109/TAP.2021.3076555](https://doi.org/10.1109/TAP.2021.3076555)
19. A. Bhattacharya and T. K. Bhattacharyya, "Effect of temperature variation and packaging on SOI MEMS inductor with DRIE trench on low-resistivity substrate," *IEEE Trans. Electron Devices*, vol. 61, no. 2, pp. 400-407, Feb. 2014. DOI: [10.1109/TED.2013.2295535](https://doi.org/10.1109/TED.2013.2295535)
20. A. Bhattacharya and T. K. Bhattacharyya, "Electrothermal characteristics of electroplated ni-based tunable MEMS inductor on high-resistivity substrate with displacement actuator," *IEEE Magn. Lett.*, vol. 6, 2015, Art. no. 6500204. DOI: [10.1109/LMAG.2015.2412631](https://doi.org/10.1109/LMAG.2015.2412631)
21. S. A. Wartenberg, *RF Measurements of Die and Packages*, 1st ed. Norwood, MA, USA: Artech House, 2002. DOI: not found
22. J. Sathyasree, V. Vanukuru, D. R. Nair, and A. Chakravorty, "A substrate model for on-chip tapered spiral inductors with forward and reverse excitations," *IEEE Trans. Electron Devices*, vol. 66, no. 1, pp. 802-805, Jan. 2019. DOI: [10.1109/TED.2018.2873796](https://doi.org/10.1109/TED.2018.2873796)
23. S. Tayenjam, V. Vanukuru, and K. Sundaram, "An analytical model for distributed capacitance in up-down series stacked inductors," *IEEE Trans. Electron Devices*, vol. 67, no. 9, pp. 3510-3515, Sep. 2020. DOI: [10.1109/TED.2020.3006160](https://doi.org/10.1109/TED.2020.3006160)
24. P. Maffezzoni, Z. Zhang, S. Levantino, and L. Daniel, "Variation-aware modeling of integrated capacitors based on floating random walk extraction," *IEEE Trans. Comput.-Aided Design Integr. Circuits Syst.*, vol. 37, no. 10, pp. 2180-2184, Oct. 2018. DOI: [10.1109/TCAD.2018.2789730](https://doi.org/10.1109/TCAD.2018.2789730)
25. A. Abusleme, A. Dragone, G. Haller, and B. Murmann, "Mismatch of lateral field metal-oxide-metal capacitors in 180 nm CMOS process," *Electron. Lett.*, vol. 48, no. 5, pp. 286-287, Mar. 2012. DOI: [10.1049/el.2011.3804](https://doi.org/10.1049/el.2011.3804)
26. W. K. W. Ali and S. H. Al-Charchafchi, "Using equivalent dielectric constant to simplify the analysis of patch microstrip antenna with multi layer substrates," in *Proc. IEEE AP-S Int. Symp.*, vol. 2, Jun. 1998, pp. 676-679. DOI: [10.1109/APS.1998.702028](https://doi.org/10.1109/APS.1998.702028)
27. C. A. Chang, C.-C. Cheng, and J. A. Yeh, "Analysis and modeling of liquid-crystal tunable capacitors," *IEEE Trans. Electron Devices*, vol. 53, no. 7, pp. 1675-1682, Jul. 2006. DOI: [10.1109/TED.2006.875818](https://doi.org/10.1109/TED.2006.875818)

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (7 pages, 13 figures, 2 tables).
- Pass 1: initial draft (UTF-8) with all 19 sections, equations (1)-(9), Tables I-II, Figures 1-13, and 27 references.

### Pass 2 audit log:

- Page 1: Verified title, authors (Arup Ray, Arijit De, Tarun Kanti Bhattacharyya), IIT Kharagpur affiliation, IEEE TED Vol. 69 No. 2 Feb. 2022 pp. 704-710, DOI `10.1109/TED.2021.3131640`, abstract numbers (1.15 pF, Q = 51.6 at 2.4 GHz, 65x65 um^2, SRF = 13.5 GHz, 1.8 GHz notch >35 dB, 2.4 GHz passband), index terms, and Section I prior-art comparisons [1]-[10].
- Page 2: Verified active IRF motivation and prior art [11]-[16], Section II-A Moore fractal Eq. (1) ($s = d/(2^n-1)$) and order $n = 5$ rationale, Section II-B 0.18-um 4M1P process ($\epsilon_r = 4.2$ USG, $\epsilon_r = 7$ passivation, $d = 62\ \mu\text{m}$, $L_{\min} = 0.5\ \mu\text{m}$, $1\ \mu\text{m}$ outer plate, $65\ \mu\text{m}$ total edge), and Fig. 1 & Fig. 2 captions.
- Page 3: Verified Eq. (2) ($c_{\max}$), Eq. (3) ($C, Q$ from $Y$-parameters), HFSS & VNA measurement setup (PLV 50, |Z| GSG 200 um, PNA-X N5242A, SOLT, de-embedding [21]), M4 ($Q = 109.27$) vs FMLC ($Q = 51.68$, SRF 20.5 to 13.4 GHz), via count sweep (4, 9, 36 vias), and Fig. 3, Fig. 4, Fig. 5 captions.
- Page 4: Verified Table I values (M4 through M4-M3-M2-M1), via array modeling ($2 \times 2$ arrays, $1.07\ \mu\text{m}$ and $0.78\ \mu\text{m}$), ADS parasitic extraction, Section III-B electric flux confinement (Fig. 6), Section III-C variability analysis (Fig. 7, mode 1.08 pF, $\sigma_C = 48.56\text{ fF}$), and Section III-D 4-step design equations ($s_5 = 1023, L_l = 1024, C_1 = 0.43768\text{ pF}, C_2=C_3=C_4=0.19695\text{ pF}, C_t = 1.03\text{ pF}$).
- Page 5: Verified Section IV-A notch filter theory Eqs. (4)-(7), 2.4 GHz RF / 2.1 GHz LO / 300 MHz IF / 1.8 GHz image frequency, $Q = 3.8$ lossy inductor degradation ($<10\text{ dB}$ isolation), and Fig. 8, Fig. 9, Fig. 10 captions.
- Page 6: Verified Eq. (8)-(9), Section IV-B active IRF implementation ($C_1 = 1.15\text{ pF}$, $C_2 = 0.94\text{ pF}$, $L_1 = 9.6\text{ nH}$, bias tee $R_c, C_c$, tail source $M_2$), Table II (all 11 rows, 10 columns + footnotes), and Fig. 11, Fig. 12, Fig. 13 captions.
- Page 7: Verified Fig. 12(b) ($Q = 3.8$ at 1.8 GHz) and Fig. 13(b) ($>35\text{ dB}$ notch at 1.8 GHz, ~0 dB IL at 2.4 GHz), Section V Conclusion, and all 27 bibliography entries [1]-[27].

### Pass 3 accuracy audit:

- Verified: All author names, order, affiliations, IEEE TED citation (Vol. 69, No. 2, pp. 704-710, Feb. 2022), and paper DOI (`10.1109/TED.2021.3131640`) match page 1; all 9 equations match pages 2-6; all 4 rows of Table I and all 11 rows of Table II verified cell-by-cell against PDF pages 4 and 6; all 13 figure PNGs visually inspected against PDF pages 2-6.
- Corrected: Replaced default `z_page_inset` full-page fallbacks for Figs. 1, 4, 5, 7, 8, 9, 10 with clean `a_column_vector` clips; replaced Fig. 6 `a_column_vector` (which bled into Table I) with `c_column_raster`; created manual clip `z_manual` for Fig. 11 to remove Table II and Fig. 12 bleed; transcribed Table I and Table II manually due to automated table extractor errors.

### Pass 3: Figure selection

- Fig. 1: `a_column_vector` — clean single-column vector clip of Moore fractal iterations n=1..4; replaces full-page inset.
- Fig. 2: `c_column_raster` — complete top and exploded views with full legend and port labels.
- Fig. 3: `a_column_vector` — includes (a) simulation model and (b) die microphotograph with subfigure labels.
- Fig. 4: `a_column_vector` — clean single-column vector plot of C and Q vs frequency; replaces full-page inset.
- Fig. 5: `a_column_vector` — clean single-column vector clip of (a) Q vs via count and (b) RLC model; replaces full-page inset.
- Fig. 6: `c_column_raster` — electric flux confinement top and vertical section views without Table I bleed.
- Fig. 7: `a_column_vector` — clean single-column vector plot of (a) C vs Lmin and (b) PDF histogram; replaces full-page inset.
- Fig. 8: `a_column_vector` — clean single-column vector schematics (a)-(c); replaces full-page inset.
- Fig. 9: `a_column_vector` — clean single-column vector plots of |S|-parameters and phase; replaces full-page inset.
- Fig. 10: `a_column_vector` — clean single-column vector schematics of active IRF and small-signal model; replaces full-page inset.
- Fig. 11: `z_manual` — manual_clip of single-column active IRF schematic without Table II or Fig. 12 bleed.
- Fig. 12: `a_column_vector` — complete (a) inductor die photo and (b) L and Q vs frequency plot.
- Fig. 13: `a_column_vector` — complete (a) active IRF die photo and (b) S-parameter plot.

### Pass 3: Table extraction

- Table I: `capture_tables.py` (`table_i.csv` / `table_i.md`) captured the body prose immediately below Table I instead of the table cells; transcribed manually and verified against PDF page 4.
- Table II: `capture_tables.py` flagged `needs_manual_review: true` (`extraction_method: image_only`); transcribed manually and verified against `tables/table_ii.png` and PDF page 6.

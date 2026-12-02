# Matching Properties of Femtofarad and Sub-Femtofarad MOM Capacitors

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Hesham Omran, Hamzah Alahmadi, and Khaled N. Salama |
| Affiliations | King Abdullah University of Science and Technology (KAUST), CEMSE Division, Thuwal, Saudi Arabia (all authors); School of Electrical and Computer Engineering, Purdue University, West Lafayette, IN, USA (H. Alahmadi) |
| Venue | IEEE Transactions on Circuits and Systems—I: Regular Papers |
| Venue type | journal |
| Year | 2016 |
| Volume / issue / pages | Vol. 63, No. 6, pp. 763–772 |
| Paper DOI | [10.1109/TCSI.2016.2537824](https://doi.org/10.1109/TCSI.2016.2537824) |
| arXiv | Not reported |
| URL | http://ieeexplore.ieee.org |
| Keywords | Analog-to-digital converter (ADC), capacitance-to-digital converter (CDC), capacitive digital-to-analog converter (CapDAC), capacitor mismatch, energy-efficient circuits, metal-oxide-metal (MOM) capacitors, mismatch characterization, programmable capacitor array (PCA) |
| Open access | No (IEEE copyright 2016) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Characterizes matching properties of femtofarad (2 fF, 1 fF) and sub-femtofarad (0.5 fF) vertical-field parallel-plate and lateral-field fringing MOM capacitors across 4800 test structures (6 chips, 8 arrays of 100 structures each) fabricated in a 0.18 μm CMOS process.
- Employs a simple, portable direct mismatch measurement technique using an Agilent E4980A LCR meter (11 aF single-reading rms noise, reduced to ~1 aF with 100-sample averaging) and an on-chip SPI-controlled switch matrix.
- Demonstrates—contrary to conventional wisdom—that vertical-field and lateral-field MOM capacitors exhibit the **same** mismatch behavior ($\sigma(\Delta C/C)$) when evaluated against **actual capacitor area** ($A_{\text{top}}$ vs. $A_{\text{lateral}} = 2 N_M T_M L_L$), because dielectric permittivity variation $\sigma^2(\Delta\epsilon_r/\epsilon_r)$ dominates over spacing variation $\sigma^2(\Delta S/S)$.
- Shows that lateral-field capacitor mismatch is independent of finger spacing $S$, allowing arbitrarily small unit capacitance for a fixed mismatch specification by increasing $S$ at the cost of top-view chip area.
- Derives a closed-form area-efficiency ratio $\mu_{\text{Area}} = N_M T_M / (W + N_{\text{OX}} T_{\text{OX}})$ showing that vertical capacitors are 2x more area efficient than single-layer lateral capacitors ($N_M=1, N_{\text{OX}}=1$), while multi-layer lateral capacitors win when $N_M > N_{\text{OX}} + 1$.

## Problem statement

Energy-efficient mixed-signal circuits such as low- and medium-resolution SAR ADCs and capacitive sensor interfaces (CDCs) rely on femtofarad and sub-femtofarad unit capacitors, where performance is limited by capacitor mismatch rather than $kT/C$ thermal noise. Metal-oxide-metal (MOM) capacitors are the preferred implementation in modern digital CMOS processes because they use standard interconnect layers without dedicated process steps or strict minimum-capacitance design rules.

However, reliable measured mismatch data for femtofarad and sub-femtofarad MOM capacitors is scarce. Existing characterization methods either require dedicated on-chip ADCs per test structure (high area, design effort, and poor portability across nodes) or rely on indirect frequency-based simulation-tuning flows that are complex and error-prone. Furthermore, prior literature lacked a direct experimental comparison of vertical-field vs. lateral-field MOM capacitors and the separate effects of finger length ($L$) vs. finger spacing ($S$) on mismatch.

## Motivation

Charging a capacitor $C$ to voltage $V$ consumes fundamental energy $CV^2$, driving mixed-signal designers to scale unit capacitances down to the femtofarad and sub-femtofarad regime. While poly-insulator-poly (PIP) capacitors are no longer supported beyond 180 nm and metal-insulator-metal (MIM) capacitors impose minimum capacitance rules of several to tens of femtofarads and require extra mask/process steps, MOM capacitors can be custom-crafted as arbitrarily small layout parasitic elements bounded only by metal width and spacing rules.

To design CapDACs and programmable capacitor arrays (PCAs) with predictable linearity and minimal area, designers need statistically reliable Pelgrom mismatch coefficients and clear guidelines on whether vertical-field or lateral-field MOM topologies offer better matching or area efficiency.

## Prior art

- **Omran et al. (TCAS-II 2016) [1]:** Introduced the direct mismatch characterization technique for femtofarad capacitors and reported edge-effect mismatch degradation in PIP structures (not observed in MOM structures in this work).
- **Pelgrom et al. (JSSC 1989) [2] and Shyu et al. (JSSC 1982) [16]:** Established the inverse-area mismatch law $\sigma(\Delta C/C) \propto 1/\sqrt{A}$ and the oxide-variation decomposition into permittivity and spacing/thickness terms.
- **Tripathi & Murmann (TCAS-I 2014) [13]:** Studied finger-length effects on lateral-field MOM mismatch using two test structures (1.2 fF and 0.45 fF), but used a dedicated on-chip ADC per test structure, consuming large silicon area and impeding portability. Also suggested (along with **Aparicio & Hajimiri, JSSC 2002 [17]**) that lateral capacitors should match better than vertical capacitors due to lithographic spacing control—a claim disproved by this paper.
- **Verma & Razavi (CICC 2006) [14]:** Characterized MOM capacitors down to 8 fF using a frequency-based measurement requiring error-prone simulation tuning to match measured data.

## Category of work

Primary: `measurement-characterization`  
Secondary: `circuit-theory`  
Note: Direct mismatch characterization of 0.5–2 fF vertical and lateral MOM capacitors in 0.18 μm CMOS, with Pelgrom modeling and area-efficiency analysis.

## Method / approach

### 1. Direct mismatch measurement
Each test structure consists of a matched pair ($C_{\text{eq1}}, C_{\text{eq2}}$), where each capacitor is an array of $N_E$ independent unit capacitors $C$ connected in parallel (pitch $\ge 2.72\,\mu\text{m}$) to boost the measurable absolute difference above the LCR meter noise floor:

$$\sigma(C_{\text{eq}}) = \sqrt{N_E} \times \sigma(\Delta C)$$

On-chip switches connect one capacitor at a time to the LCR meter (HIGH/LOW terminals). The short-term repeatability (rms noise $\sigma_{\text{noise}} \approx 11\,\text{aF}$ for Agilent E4980A) is reduced by averaging $N_{\text{avg}}$ readings ($\propto 1/\sqrt{N_{\text{avg}}}$), and residual noise variance is subtracted from the measured variance:

$$\sigma_{\text{corrected}}\left(\frac{\Delta C}{C}\right) = \sqrt{\sigma_{\text{noisy}}^2\left(\frac{\Delta C}{C}\right) - \frac{\sigma_{\text{noise}}^2}{N_{\text{avg}}}}$$

### 2. Capacitor topologies and Pelgrom modeling
Two MOM topologies are implemented in 0.18 μm CMOS (interlayer dielectric thickness $T_{\text{OX}} \approx 0.55\,\mu\text{m}$, Metal5 thickness $T_M \approx 0.48\,\mu\text{m}$):
- **Vertical-field parallel-plate (Set A):** Metal5/Metal4 overlap of area $A_{\text{top}} = L^2$, with Metal2 bottom-plate routing and Metal3 shielding.
- **Lateral-field fringing (Sets B & C):** Interdigitated Metal5 fingers parameterized by overlap length $L$, finger width $W = 0.36\,\mu\text{m}$, and finger spacing $S$. Set B varies $L$ at fixed $S = 0.32\,\mu\text{m}$; Set C varies $S$ ($0.32, 0.76, 1.55\,\mu\text{m}$) at fixed $L = 11.84\,\mu\text{m}$.

From oxide random-variation theory [16, eq. (16)]:

$$\sigma\left(\frac{\Delta C}{C}\right) \propto \frac{1}{\sqrt{A}} \cdot \sqrt{\sigma^2\left(\frac{\Delta \epsilon_r}{\epsilon_r}\right) + \sigma^2\left(\frac{\Delta S}{S}\right)}$$

Three Pelgrom forms are fitted via nonlinear least squares (MATLAB):

$$\sigma\left(\frac{\Delta C}{C}\right) = \frac{K_{A,\text{top}}}{\sqrt{A_{\text{top}}}}, \qquad \sigma\left(\frac{\Delta C}{C}\right) = \frac{K_{A,\text{lateral}}}{\sqrt{A_{\text{lateral}}}}, \qquad \sigma\left(\frac{\Delta C}{C}\right) = \frac{K_C}{\sqrt{C}}$$

### 3. Area-efficiency comparison
Equating both capacitance and $\sigma(\Delta C/C)$ between a vertical capacitor ($L_V^2$) and a lateral capacitor ($N_M$ metal layers, overlap length $L_L$) requires equal capacitor area and equal plate spacing:

$$L_V^2 = 2 N_M T_M L_L, \qquad N_{\text{OX}} T_{\text{OX}} = S$$

Yielding the occupied silicon area ratio $\mu_{\text{Area}}$ (vertical better when $\mu_{\text{Area}} < 1$; lateral better when $\mu_{\text{Area}} > 1$):

$$\mu_{\text{Area}} = \frac{L_V^2}{2 L_L (W + S)} = \frac{N_M T_M}{W + N_{\text{OX}} T_{\text{OX}}}$$

## Experimental setup

- **Technology & test-chip:** 0.18 μm CMOS process; 8 physical arrays (A1, A2, A3, B1/C1, B2, B3, C2, C3), each with 100 identical mismatch pairs (800 structures/chip), all covered by a Metal6 top shield and controlled via an on-chip SPI interface and register file.
- **Sample size:** 6 packaged/wire-bonded chips (65 μm × 65 μm pads directly bonded to custom test boards via Hybond 676 wedge wire bonder), totaling 4800 mismatch structures (600 per structure type).
- **Instrumentation:** Agilent E4980A LCR meter connected via shielded cables and SMA connectors (1 MHz measurement frequency), Aardvark USB-to-SPI adapter, GPIB data acquisition, automated in LabVIEW.
- **Averaging & noise:** $N_{\text{avg}} = 100$ readings per capacitor (960 000 total LCR readings across the campaign), achieving $\approx 1\,\text{aF}$ rms measurement noise.
- **Simulation & extraction:** Mentor Calibre for parasitic extraction of unit capacitance values; MATLAB Monte Carlo simulations (1000 runs of 6 chips × 100 structures) to validate switch $R_{\text{ON}}$ error ($< 0.01\%$ at $W/L = 0.5\,\mu\text{m}/0.18\,\mu\text{m}$, $N_E = 50$, 1 MHz) and estimator rms error ($\mu = 0.2\%$, $\sigma = 0.006\%$).

## Results summary

- **Measurement accuracy & repeatability:** Switch $R_{\text{ON}}$ mismatch error is $<0.01\%$; terminal parasitics $C_{P,H}, C_{P,L}$ cancel by virtual ground and common-mode symmetry. Across 10 repeated measurement cycles on A1, B1/C1, and B2, $\sigma(\Delta C/C)$ shows flat repeatability; noise correction Eq. (2) converges even at $N_{\text{avg}} = 10$.
- **Vertical (Set A) vs. Lateral length-scaled (Set B):** Both follow Pelgrom's $1/\sqrt{A}$ law closely (fit RMSE = 0.006% for Set A, 0.004% for Set B). Mean $\sigma(\Delta C/C)$ values are 0.10%, 0.15%, 0.21% for A1–A3 ($C \approx 1.95, 0.94, 0.48\,\text{fF}$) and 0.14%, 0.19%, 0.28% for B1–B3 ($C \approx 1.99, 1.02, 0.53\,\text{fF}$).
- **Spacing-scaled lateral (Set C):** Despite unit capacitance dropping from 1.99 fF (C1) to 1.03 fF (C2) to 0.45 fF (C3) as spacing $S$ increases from $0.32\,\mu\text{m}$ to $1.55\,\mu\text{m}$, $\sigma(\Delta C/C)$ stays essentially constant at 0.14%, 0.13%, 0.14%, and $K_{A,\text{lateral}}$ stays constant at $0.48, 0.46, 0.46\% \cdot \mu\text{m}$.
- **Vertical vs. lateral equivalence:** When plotted against **actual capacitor area** ($A_{\text{top}}$ for Set A, $A_{\text{lateral}} = 2 N_M T_M L$ for Sets B & C), all three sets collapse onto the exact same Pelgrom curve ($K_{A,\text{top}} = 0.49\%\cdot\mu\text{m}$ vs. $K_{A,\text{lateral}} = 0.48\%\cdot\mu\text{m}$).
- **Area efficiency:** For $N_{\text{OX}}=1, N_M=1$, vertical capacitors are ~2× more area efficient ($\mu_{\text{Area}} \approx 0.5$). Lateral capacitors become more area efficient when $N_M > N_{\text{OX}} + 1$ (e.g., $N_M \ge 2$ for $N_{\text{OX}}=1$, or $N_M \ge 4$ for $N_{\text{OX}}=2$).

## Contributions

- Characterized femtofarad and sub-femtofarad (down to 0.45 fF measured) vertical-field and lateral-field MOM capacitors using a simple, portable direct mismatch measurement setup across 4800 test structures (6 chips).
- Investigated the independent effects of finger length ($L$) and finger spacing ($S$) on lateral-field MOM capacitor mismatch.
- Demonstrated experimentally that vertical-field and lateral-field MOM capacitors have identical matching properties when compared at equal actual capacitor area, disproving the prior assumption that lateral capacitors match better due to lithography.
- Showed that lateral-field MOM capacitors can achieve arbitrarily small capacitance for a given mismatch specification by increasing finger spacing $S$ (at the expense of chip area).
- Derived a practical area-efficiency criterion ($\mu_{\text{Area}}$) comparing vertical-field and multi-layer lateral-field MOM capacitors.

## Innovations

- **Analysis:** Isolating the lateral-area invariant (Set C: varying $S$ at fixed $L$) cleanly decouples $\sigma(\Delta\epsilon_r/\epsilon_r)$ from $\sigma(\Delta S/S)$ in Shyu/Pelgrom theory, providing direct empirical proof that dielectric permittivity variation—not lithographic edge/spacing variation—governs MOM mismatch in 0.18 μm CMOS.
- **Analysis:** Reconciling the apparent discrepancy between $K_C$ (where vertical appears better) and $K_A$ (where both are equal) by distinguishing top-view footprint area from physical 3D plate area ($2 N_M T_M L_L$).

## Limitations and future work

- **Single technology node:** All test-chips were fabricated in 0.18 μm CMOS; experimental verification in advanced FinFET/deep-submicron nodes is needed to confirm validity under scaling (though the authors argue top-metal pitches remain much larger than minimum feature size, so conclusions should hold).
- **Simplified area-efficiency model:** Eq. (9) ignores the effect of vias in multi-layer lateral capacitors and assumes identical $\epsilon_r$ for vertical (inter-metal) and lateral (intra-metal) dielectrics.
- **Practical layout factors:** Layout design rules, routing complexity, and parasitic capacitance to substrate/shielding also influence topology selection beyond pure $\mu_{\text{Area}}$.

## Research opportunity

- **Gap from prior art:** Earlier studies ([13], [14], [17]) either lacked large-sample statistical power, used non-portable on-chip ADCs, or claimed lateral capacitors inherently out-match vertical ones without normalizing to physical plate area.
- **Gap from this paper:** Only 1-layer lateral (Metal5) and 2-layer vertical (Metal4–Metal5) structures in 0.18 μm CMOS were measured; multi-layer stacked lateral MOMs (including vias and fringing/fractal geometries) and advanced nodes (<65 nm) were not measured.
- **Concrete opportunities:**
  - *Analysis:* Extend the direct SPI-multiplexed LCR mismatch test-chip to multi-layer stacked and fractal MOM geometries ($N_M = 3\text{--}6$) in an advanced CMOS node to empirically measure via-induced mismatch and intra- vs. inter-layer $\epsilon_r$ differences.
  - *Analysis:* Quantify the parasitic bottom-plate/shield capacitance penalty of spacing-scaled sub-femtofarad lateral capacitors (Set C) when used in real CapDACs, since increasing $S$ increases top-view area ($45.2\,\mu\text{m}^2$ for C3 vs. $4.0\,\mu\text{m}^2$ for B3) and thus increases parasitic loading on the DAC summing node.
  - *Analysis:* Evaluate edge/fringing mismatch in non-rectangular or custom-crafted 0.1–0.5 fF MOM unit cells where $L$ approaches $W$ or $T_M$.

## Pros and cons

### Pros

- Statistically rigorous dataset: 4800 test structures across 6 chips (960 000 LCR readings), with Monte Carlo validation of both switch error ($<0.01\%$) and estimator uncertainty ($\sigma = 0.006\%$).
- Clean experimental design (Sets A, B, C with shared B1/C1 baseline) that cleanly separates capacitance, top-view area, finger length, and finger spacing effects.
- Highly portable, low-area test architecture (SPI + switch matrix) that does not require calibrating or porting an on-chip ADC per array.
- Clear, actionable design takeaway for mixed-signal designers (when to choose vertical vs. multi-layer lateral MOM).

### Cons

- *Analysis:* Only single-layer lateral capacitors ($N_M = 1$) were fabricated and measured; the multi-layer lateral advantage ($N_M > N_{\text{OX}} + 1$) in Fig. 16 is purely analytical and unverified against via mismatch or lateral-oxide $\epsilon_r$ differences in silicon.
- *Analysis:* Demonstrated only in 0.18 μm CMOS with thick Metal5 ($T_M \approx 0.48\,\mu\text{m}$) and $T_{\text{OX}} \approx 0.55\,\mu\text{m}$; in finer-pitch BEOL stacks where intra-layer spacing $S$ is much smaller than $T_M$ and CMP dishing/air-gaps exist, $\sigma(\Delta S/S)$ could become non-negligible.
- Does not report parasitic capacitance ratios ($C_{\text{par}}/C$) for the Set C spacing-scaled structures, which is critical for SAR ADC linearity and attenuation.

## Benchmarks and tables

### Table 1: Parameters of the test structures used in the mismatch study

Source: Page 4 ([Table I PNG](./tables/table_i.png), transcribed from PDF page 4). Set A comprises vertical-field capacitors with different side lengths ($L$), Set B comprises lateral-field capacitors with length ($L$) varied while spacing ($S$) is constant, and Set C comprises lateral-field capacitors with spacing ($S$) varied while length ($L$) is constant.

| Structure | Type | Unit Cap ($C$) (fF) | No. of elements ($N_E$) | Equivalent Cap ($C_{\text{eq}}$) (fF) | $L$ ($\mu\text{m}$) | $W$ ($\mu\text{m}$) | $S$ ($\mu\text{m}$) | Unit Cap Chip Area ($\mu\text{m}^2$) |
|-----------|------|---------------------|-------------------------|---------------------------------------|---------------------|---------------------|---------------------|----------------------------------------|
| A1 | Vertical | 2 | 6 | 12 | **5.12** | - | - | 26.2 |
| A2 | Vertical | 1 | 21 | 21 | **3.42** | - | - | 11.7 |
| A3 | Vertical | 0.5 | 80 | 40 | **2.32** | - | - | 5.4 |
| B1 | Lateral | 2 | 6 | 12 | **11.84** | 0.36 | 0.32 | 16.1 |
| B2 | Lateral | 1 | 20 | 20 | **5.92** | 0.36 | 0.32 | 8.0 |
| B3 | Lateral | 0.5 | 80 | 40 | **2.96** | 0.36 | 0.32 | 4.0 |
| C1 | Lateral | 2 | 6 | 12 | 11.84 | 0.36 | **0.32** | 16.1 |
| C2 | Lateral | 1 | 20 | 20 | 11.84 | 0.36 | **0.76** | 26.5 |
| C3 | Lateral | 0.5 | 80 | 40 | 11.84 | 0.36 | **1.55** | 45.2 |

### Table 2: Measured unit capacitor mean values, mean $\sigma(\Delta C/C)$, and Pelgrom's coefficients extracted by curve fitting

Source: Page 7 ([Table II PNG](./tables/table_ii.png), transcribed from PDF page 7). Three points were used for fitting Set A and Set B models; Set C coefficients are evaluated per structure.

| Structure | Type | Unit Cap ($C$) (fF) | $\sigma(\Delta C/C)$ | $K_{A,\text{top}}$ | $K_{A,\text{lateral}}$ | $K_C$ |
|-----------|------|---------------------|-----------------------|--------------------|------------------------|-------|
| A1 | Vertical | 1.95 | 0.10% | $0.49\%\cdot\mu\text{m}$ (RMSE = 0.006%) | - | $0.14\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.002%) |
| A2 | Vertical | 0.94 | 0.15% | $0.49\%\cdot\mu\text{m}$ (RMSE = 0.006%) | - | $0.14\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.002%) |
| A3 | Vertical | 0.48 | 0.21% | $0.49\%\cdot\mu\text{m}$ (RMSE = 0.006%) | - | $0.14\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.002%) |
| B1 | Lateral | 1.99 | 0.14% | $0.57\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.48\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.20\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.004%) |
| B2 | Lateral | 1.02 | 0.19% | $0.57\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.48\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.20\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.004%) |
| B3 | Lateral | 0.53 | 0.28% | $0.57\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.48\%\cdot\mu\text{m}$ (RMSE = 0.004%) | $0.20\%\cdot\sqrt{\text{fF}}$ (RMSE = 0.004%) |
| C1 | Lateral | 1.99 | 0.14% | $0.57\%\cdot\mu\text{m}$ | $0.48\%\cdot\mu\text{m}$ | $0.20\%\cdot\sqrt{\text{fF}}$ |
| C2 | Lateral | 1.03 | 0.13% | $0.70\%\cdot\mu\text{m}$ | $0.46\%\cdot\mu\text{m}$ | $0.14\%\cdot\sqrt{\text{fF}}$ |
| C3 | Lateral | 0.45 | 0.14% | $0.92\%\cdot\mu\text{m}$ | $0.46\%\cdot\mu\text{m}$ | $0.10\%\cdot\sqrt{\text{fF}}$ |

## Figures

### Figure 1: Simplified schematic illustrating direct mismatch measurement between one pair of capacitors ($C_{\text{eq1}}$ and $C_{\text{eq2}}$). The parasitic capacitance at the HIGH and LOW terminals are denoted as $C_{P,H}$ and $C_{P,L}$, respectively.

![Figure 1](./figures/figure_01.png)

*Page 2. Interpretation: Shows the on-chip switch matrix connecting $C_{\text{eq1}}$ or $C_{\text{eq2}}$ (each composed of $N_E$ parallel unit capacitors $C$) to the LCR meter, where $C_{P,L}$ is nulled by the virtual-ground I-to-V converter.*

### Figure 2: Results of Monte Carlo simulation showing the percent of error in the capacitance mismatch measurement due to the mismatch in the switch ON resistance vs. the number of unit capacitors connected in parallel ($N_E$).

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Demonstrates that even for $N_E = 50$ ($C = 1\,\text{fF}$, $\sigma(\Delta C/C) = 0.2\%$, 1 MHz) and minimum-width switches ($W/L = 0.5\,\mu\text{m}/0.18\,\mu\text{m}$), switch $R_{\text{ON}}$ mismatch error remains below 0.01%.*

### Figure 3: Standard deviation of measurement noise vs. number of averaged LCR meter readings ($N_{\text{avg}}$) plotted on a log-log scale. The data set is obtained from 30 000 consecutive LCR meter readings of a 2 fF unit capacitor with $N_E = 6$.

![Figure 3](./figures/figure_03.png)

*Page 3. Interpretation: Confirms that Agilent E4980A LCR meter rms noise starts at ~11 aF for $N_{\text{avg}} = 1$ and scales inversely with $\sqrt{N_{\text{avg}}}$, reaching ~1 aF at $N_{\text{avg}} = 100$.*

### Figure 4: Simplified schematic of (a) the vertical-field parallel-plate capacitor, and (b) the lateral-field fringing capacitor used in the mismatch study.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Defines the Metal4/Metal5 vertical overlap $L \times L$ (Set A) and the Metal5 interdigitated lateral fingers parameterized by overlap length $L$, width $W$, and spacing $S$ (Sets B and C).*

### Figure 5: Simplified schematic of the implemented test-chip. Each array is comprised of 100 identical mismatch structures. Each mismatch structure contains two matched capacitors ($C_{\text{eq1}}$ and $C_{\text{eq2}}$).

![Figure 5](./figures/figure_05.png)

*Page 4. Interpretation: Shows the 8 multiplexed arrays (A1–A3, B1/C1, B2–B3, C2–C3) sharing global CTOP/CBOT buses and controlled via an on-chip SPI interface and register file.*

### Figure 6: Monte Carlo simulation results to illustrate the effect of LCR meter noise on the estimated $\sigma(\Delta C/C)$. The estimated $\sigma(\Delta C/C)$ is plotted vs. the number of averaged LCR meter readings ($N_{\text{avg}}$).

![Figure 6](./figures/figure_06.png)

*Page 4. Interpretation: Shows that subtracting LCR meter noise variance via Eq. (2) recovers accurate $\sigma(\Delta C/C)$ estimates (0.15% for B1, 0.20% for B2) with as few as 10 averaged readings.*

### Figure 7: Monte Carlo simulation results for the estimated $\sigma(\Delta C/C)$ using six chips where each chip contains 100 mismatch structures.

![Figure 7](./figures/figure_07.png)

*Page 5. Interpretation: Across 1000 Monte Carlo trials emulating B2 ($\sigma = 0.2\%$), averaging 6 chips of 100 structures yields $\mu = 0.2\%$ with an rms estimation error of only $0.006\%$.*

### Figure 8: Micrograph of the fabricated MOM mismatch characterization test-chip.

![Figure 8](./figures/figure_08.png)

*Page 5. Interpretation: Die photo of the 0.18 μm CMOS test-chip (500 μm scale bar) showing the 8 capacitor arrays covered by Metal6 shielding and the SPI/register-file strip at the bottom.*

### Figure 9: Schematic of the test setup used for mismatch characterization.

![Figure 9](./figures/figure_09.png)

*Page 5. Interpretation: Automated LabVIEW setup interfacing with the Agilent E4980A LCR meter over USB-to-GPIB (via shielded cables) and the test-chip over an Aardvark USB-to-SPI adapter.*

### Figure 10: Measured $\sigma(\Delta C/C)$ for structures B1 and B2 vs. number of averaged readings.

![Figure 10](./figures/figure_10.png)

*Page 5. Interpretation: Experimental verification of Fig. 6, showing measured and noise-corrected $\sigma(\Delta C/C)$ converging by $N_{\text{avg}} = 10$–$100$.*

### Figure 11: Repeatability of the measured $\sigma(\Delta C/C)$ for three test structures: A1, B1/C1, and B2.

![Figure 11](./figures/figure_11.png)

*Page 5. Interpretation: Ten repeated measurement cycles on one chip demonstrate stable, repeatable $\sigma(\Delta C/C)$ around 0.11% (A1), 0.15% (B1/C1), and 0.19% (B2).*

### Figure 12: Histograms of the measured relative variation ($\Delta C/C$) for each type of mismatch structures using one test-chip.

![Figure 12](./figures/figure_12.png)

*Page 6. Interpretation: Mismatch distributions from one chip show $\sigma$ increasing with decreasing $C$ for Set A (0.11% to 0.22%) and Set B (0.13% to 0.30%), while Set C remains nearly constant (0.13%–0.15%) despite $C$ scaling from 2 fF to 0.5 fF.*

### Figure 13: Measured $\sigma(\Delta C/C)$ for the structures of six different chips.

![Figure 13](./figures/figure_13.png)

*Page 7. Interpretation: Chip-to-chip consistency across all 6 chips confirms Pelgrom $1/\sqrt{A}$ scaling in Sets A and B and spacing-independent matching in Set C.*

### Figure 14: Measured mean $\sigma(\Delta C/C)$ vs. capacitance for the three sets of structures overlaid on fitted Pelgrom's model. (a) Set A compared to set B and (b) set B compared to set C.

![Figure 14](./figures/figure_14.png)

*Page 8. Interpretation: (a) At equal capacitance, Set A has lower mismatch than Set B; (b) Set C maintains constant $\sigma(\Delta C/C)$ across capacitance, enabling arbitrarily small $C$ at fixed mismatch (horizontal line) or arbitrarily small mismatch at fixed $C$ (vertical line).*

### Figure 15: Measured mean $\sigma(\Delta C/C)$ vs. area for the three sets of structures overlaid on fitted Pelgrom's model.

![Figure 15](./figures/figure_15.png)

*Page 8. Interpretation: (a) Using top-view area, Set A appears better than Set B, but (b) using actual physical capacitor area ($A_{\text{top}}$ for A, $A_{\text{lateral}}$ for B and C), all three sets collapse onto the same Pelgrom curve.*

### Figure 16: Ratio between the occupied silicon area of vertical capacitor and lateral capacitor having the same capacitance value and the same $\sigma(\Delta C/C)$ vs. the number of metal layers used in the lateral capacitor ($N_M$).

![Figure 16](./figures/figure_16.png)

*Page 9. Interpretation: Plots Eq. (9) for $N_{\text{OX}} = 1$ and $N_{\text{OX}} = 2$, showing vertical capacitors are ~2× more area efficient for $N_M = 1$, while lateral capacitors win when $N_M > N_{\text{OX}} + 1$.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. H. Omran, R. ElAfandy, M. Arsalan, and K. Salama, "Direct mismatch characterization of femtofarad capacitors," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 63, no. 2, pp. 151–155, Feb. 2016.
2. M. Pelgrom, A. C. J. Duinmaijer, and A. Welbers, "Matching properties of MOS transistors," *IEEE J. Solid-State Circuits*, vol. 24, no. 5, pp. 1433–1439, 1989.
3. P. Harpe, C. Zhou, Y. Bi, N. van der Meijs, X. Wang, K. Philips, G. Dolmans, and H. De Groot, "A 26 $\mu$W 8 bit 10 MS/s asynchronous SAR ADC for low energy radios," *IEEE J. Solid-State Circuits*, vol. 46, no. 7, pp. 1585–1595, 2011.
4. B. Murmann, "Energy limits in A/D converters," in *Proc. IEEE Faible Tension Faible Consommation (FTFC)*, Jun. 2013, pp. 1–4.
5. M. Pertijs and Z. Tan, "Energy-Efficient Capacitive Sensor Interfaces," in *Nyquist AD Converters, Sensor Interfaces, Robustness*, A. H. van Roermund, A. Baschirotto, and M. Steyaert, Eds. New York, NY, USA: Springer, 2013, pp. 129–147.
6. H. Lee, S. Park, C. Lim, and C. Kim, "A 100-nW 9.1-ENOB 20-kS/s SAR ADC for portable pulse oximeter," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 62, no. 4, pp. 357–361, Apr. 2015.
7. J.-H. Tsai, H.-H. Wang, Y.-J. Chen, Y.-H. Wei, Y.-H. Kao, Y.-C. Yen, P.-C. Huang, M.-H. Shen, and H. Chen, "A 1-V - 0.6-V 9-b 1.5-MS/s reference-free charge-sharing SAR ADC for wireless-powered implantable telemetry," *IEEE Trans. Circuits Syst. II, Exp. Briefs*, vol. 61, no. 11, pp. 825–829, Nov. 2014.
8. H. Omran, M. Arsalan, and K. N. Salama, "An integrated energy-efficient capacitive sensor digital interface circuit," *Sensors Actuators A, Phys.*, vol. 216, pp. 43–51, 2014.
9. P. Harpe, E. Cantatore, and A. van Roermund, "A 2.2/2.7fJ/conversion-step 10/12b 40kS/s SAR ADC with data-driven noise reduction," in *IEEE Int. Solid-State Circuits Conf. Dig. Tech. Papers (ISSCC)*, Feb. 2013, pp. 270–271.
10. J. McCreary and P. Gray, "All-MOS charge redistribution analog-to-digital conversion techniques. I," *IEEE J. Solid-State Circuits*, vol. 10, no. 6, pp. 371–379, Dec. 1975.
11. M. Saberi, R. Lotfi, K. Mafinezhad, and W. Serdijn, "Analysis of power consumption and linearity in capacitive digital-to-analog converters used in successive approximation ADCs," *IEEE Trans. Circuits Syst. I, Reg. Papers*, vol. 58, no. 8, pp. 1736–1748, 2011.
12. H. Omran, M. Arsalan, and K. N. Salama, "A robust parasitic-insensitive successive approximation capacitance-to-digital converter," in *Proc. IEEE Custom Integr. Circuits Conf. (CICC)*, San Jose, CA, Sep. 2014, pp. 1–4. DOI: [10.1109/CICC.2014.6946080](https://doi.org/10.1109/CICC.2014.6946080)
13. V. Tripathi and B. Murmann, "Mismatch characterization of small metal fringe capacitors," *IEEE Trans. Circuits Syst. I, Reg. Papers*, vol. 61, no. 8, pp. 2236–2242, Aug. 2014.
14. A. Verma and B. Razavi, "Frequency-based measurement of mismatches between small capacitors," in *Proc. IEEE Custom Integr. Circuits Conf. (CICC '06)*, Sep. 2006, pp. 481–484.
15. C. Kraaikamp, F. Dekking, H. Lopuhaa, and L. Meester, *A Modern Introduction to Probability and Statistics*. New York, NY, USA: Springer, 2005.
16. J.-B. Shyu, G. Temes, and K. Yao, "Random errors in MOS capacitors," *IEEE J. Solid-State Circuits*, vol. 17, no. 6, pp. 1070–1076, Dec. 1982.
17. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE J. Solid-State Circuits*, vol. 37, no. 3, pp. 384–393, Mar. 2002.
18. R. Ho, K. Mai, and M. Horowitz, "The future of wires," *Proc. IEEE*, vol. 89, no. 4, pp. 490–504, Apr. 2001.

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (10 pages, 16 figures, 2 tables).
- Pass 1: initial draft written in UTF-8 with all 19 sections, equations, tables, figures, and 18 references.

### Pass 2 audit log:

- Page 1: Checked title, authors (Hesham Omran, Hamzah Alahmadi, Khaled N. Salama), affiliations (KAUST, Purdue), venue (IEEE TCAS-I, Vol. 63, No. 6, June 2016, pp. 763–772), DOI (`10.1109/TCSI.2016.2537824`), abstract, index terms, and Section I introduction (PIP/MIM/MOM comparison, prior art [1]–[13]).
- Page 2: Checked remainder of Section I (prior art [14], 4800 test structures in 0.18 μm CMOS), Section II direct mismatch measurement, Eq. (1), Figs. 1 and 2, and Monte Carlo switch $R_{\text{ON}}$ error ($<0.01\%$ at $W/L=0.5/0.18\,\mu\text{m}$, $N_E=50$, 1 MHz).
- Page 3: Checked parasitic cancellation ($C_{P,H}, C_{P,L}$), LCR meter repeatability (11 aF single-reading rms noise, ~1 aF at $N_{\text{avg}}=100$, Fig. 3), Section III capacitive test structures (Metal4/Metal5 vertical $T_{\text{OX}} \approx 0.55\,\mu\text{m}$, Metal5 lateral $T_M \approx 0.48\,\mu\text{m}$, Fig. 4, pitch $\ge 2.72\,\mu\text{m}$).
- Page 4: Checked Fig. 5 (test-chip schematic with 8 physical arrays), Table I (all 9 structure definitions A1–C3), Mentor Calibre verification, MATLAB Monte Carlo noise simulation (Fig. 6), and Eq. (2) noise correction.
- Page 5: Checked Fig. 7 (6-chip Monte Carlo distribution: $\mu=0.2\%$, $\sigma=0.006\%$), Section IV-A die micrograph (Fig. 8, Metal6 shield), wire-bonding (65 μm × 65 μm pads, Hybond 676), SPI + LabVIEW + Aardvark + Agilent E4980A setup (Fig. 9), and Figs. 10–11.
- Page 6: Checked Section IV-B averaging and repeatability, Section IV-C measured capacitor variation (Fig. 12 histograms), and Section IV-D Pelgrom's coefficients with Eq. (3) showing $\sigma^2(\Delta\epsilon_r/\epsilon_r)$ dominance.
- Page 7: Checked Fig. 13 (6-chip $\sigma(\Delta C/C)$), Table II (measured unit cap, mean $\sigma(\Delta C/C)$, and fitted $K_{A,\text{top}}, K_{A,\text{lateral}}, K_C$ with RMSE), Eqs. (4)–(6), and Section IV-E comparison and discussion.
- Page 8: Checked Figs. 14 and 15 (capacitance vs. mismatch and top-view vs. actual-area collapse), discussion of prior claims [13], [17], [18], and Section IV-F area efficiency derivation Eqs. (7)–(9).
- Page 9: Checked Fig. 16 ($\mu_{\text{Area}}$ vs. $N_M$ for $N_{\text{OX}}=1,2$), Section V conclusions (6 key designer takeaways), Acknowledgment, and all 18 References [1]–[18].
- Page 10: Checked author biographies (Hamzah Alahmadi, Khaled N. Salama) — no figures, tables, or technical equations missed.

### Pass 3 accuracy audit:

- Verified: Author names, order, affiliations, venue (`IEEE Transactions on Circuits and Systems—I: Regular Papers`, Vol. 63, No. 6, June 2016, pp. 763–772), and DOI (`10.1109/TCSI.2016.2537824`) match PDF page 1.
- Verified: All numeric cells in Table I (unit cap 2/1/0.5 fF, $N_E$, $C_{\text{eq}}$, $L, W, S$, chip area) and Table II (measured $C$, $\sigma(\Delta C/C)$, $K_{A,\text{top}}, K_{A,\text{lateral}}, K_C$, RMSE values) match PDF pages 4 and 7 and the re-clipped `table_i.png` / `table_ii.png`.
- Verified: All equations (1)–(9) and key metrics (11 aF noise, 1 aF at $N_{\text{avg}}=100$, $<0.01\%$ switch error, 4800 test structures, 960 000 total readings, $T_{\text{OX}} \approx 0.55\,\mu\text{m}$, $T_M \approx 0.48\,\mu\text{m}$) match PDF text.
- Corrected: Re-clipped `tables/table_i.png` and `tables/table_ii.png` below their captions (Pass 0 `capture_tables.py` had clipped above the captions, capturing Figs. 5 and 13 instead).
- Corrected: Created clean manual clips for Figs. 6, 15, and 16 (`z_manual`) to eliminate neighboring-column/table bleed, and updated all 16 figure selections from `z_page_inset` defaults via `select_figure.py`.

### Pass 3: Figure selection

- Fig. 1: `a_column_vector` — clean single-column schematic of direct mismatch measurement (overrode `z_page_inset` default).
- Fig. 2: `a_column_vector` — clean single-column Monte Carlo switch ON resistance error plot (overrode `z_page_inset` default).
- Fig. 3: `a_column_vector` — clean single-column LCR meter noise vs. $N_{\text{avg}}$ log-log plot (overrode `z_page_inset` default).
- Fig. 4: `a_column_vector` — clean single-column vertical and lateral capacitor schematics (overrode `z_page_inset` default).
- Fig. 5: `b_full_width_vector` — clean full-width test-chip array schematic (overrode `z_page_inset` default).
- Fig. 6: `z_manual` — manual clip (`[315, 440, 558, 588]` on page 4) removing Table I and left-column text bleed present in `b_full_width_vector`.
- Fig. 7: `a_column_vector` — clean single-column Monte Carlo 6-chip histogram (overrode `z_page_inset` default).
- Fig. 8: `c_column_raster` — clean tight die micrograph raster without extra margins (overrode `a_column_vector` default).
- Fig. 9: `a_column_vector` — clean single-column test setup schematic (confirmed default).
- Fig. 10: `a_column_vector` — clean single-column measured $\sigma(\Delta C/C)$ vs. $N_{\text{avg}}$ plot (overrode `z_page_inset` default).
- Fig. 11: `a_column_vector` — clean single-column repeatability plot (overrode `z_page_inset` default).
- Fig. 12: `b_full_width_vector` — clean full-width 3×3 mismatch histograms (confirmed default).
- Fig. 13: `b_full_width_vector` — clean full-width 6-chip $\sigma(\Delta C/C)$ comparison plots (overrode `z_page_inset` default).
- Fig. 14: `a_column_vector` — clean single-column $\sigma(\Delta C/C)$ vs. capacitance plots (overrode `z_page_inset` default).
- Fig. 15: `z_manual` — manual clip (`[36, 355, 279, 624]` on page 8) removing right-column Eqs. (7)–(8) bleed present in `b_full_width_vector`.
- Fig. 16: `z_manual` — manual clip (`[36, 36, 279, 197]` on page 9) removing right-column References bleed present in `b_full_width_vector`.

### Pass 3: Table extraction

- Both Table I and Table II had `needs_manual_review: true` in `tables_manifest.json` (`extraction_score` 10.1 and 0.0, `cols: 1`) because `capture_tables.py` placed the body bbox above the caption (capturing Figs. 5 and 13 instead of the tables below the captions).
- Re-rendered `tables/table_i.png` (page 4, `[80, 255, 515, 440]`) and `tables/table_ii.png` (page 7, `[70, 210, 520, 390]`) using `render_pdf_clip.py` and transcribed every cell manually from the verified PNGs.

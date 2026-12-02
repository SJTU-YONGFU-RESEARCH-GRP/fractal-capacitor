# Analysis and Design of On-Chip Decoupling Capacitors

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Tasreen Charania, Ajoy Opal, Manoj Sachdev |
| Affiliations | Department of Electrical and Computer Engineering, University of Waterloo, Waterloo, ON N2L 3G1, Canada |
| Venue | IEEE Transactions on Very Large Scale Integration (VLSI) Systems |
| Venue type | journal |
| Year | 2013 |
| Volume / issue / pages | Vol. 21, No. 4, pp. 648–658 (April 2013; published online July 13, 2012) |
| Paper DOI | [10.1109/TVLSI.2012.2198501](https://doi.org/10.1109/TVLSI.2012.2198501) |
| arXiv | N/A |
| URL | https://ieeexplore.ieee.org/document/6238340 |
| Keywords | Decoupling capacitor (decap), integrated circuit (IC) design, power supply noise |
| Open access | No (IEEE Xplore subscription) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Characterizes 10 single-type decap implementations (MOS variants, MIM, and M1 interdigitated MOM) and 4 multilayer metal decap topologies (Metals 2–7) using 65-nm CMOS postlayout simulations from 100 MHz to 30 GHz.
- Standard nMOS and nMOS_LVT decaps achieve the highest area efficiency (~9.12–9.14 fF/um^2 at 10 GHz), whereas thick-oxide nMOS (`nMOS_25`), MIM, and MOM_M1 exhibit near-zero dielectric leakage at the cost of ~60% (nMOS_25) or >95% (MIM/MOM_M1) area-efficiency loss.
- pMOS and accumulation-mode nMOS (`A_nMOS`) decaps offer a practical area–power compromise: ~70% lower DC dielectric leakage than nMOS for only ~10% lower capacitance per unit area.
- Among multilayer metal decaps (Metals 2–7), rotative MOM (`RTMOM`) and alternating MOM deliver ~2.4x higher capacitance than vertical metal sheets (0.117 vs. 0.062 fF/um in a 2-layer M2–M3 comparison) while doubling as CMP metal fill.
- Hybrid `nMOS + RTMOM` decaps placed vertically over whitespace boost effective capacitance by ~25% and reduce impedance by up to 28% with negligible additional area or leakage power; a ~3 um gate length is optimal for MOS decaps over 100 MHz–30 GHz.

## Problem statement

As CMOS technology scales into the deep-submicrometer regime, power supply (switching) noise caused by transient current draw through inductive, capacitive, and resistive power-grid parasitics increasingly degrades gate delay, clock jitter, SRAM stability, and oxide reliability. While on-chip decoupling capacitors (decaps) are the primary suppression mechanism—often occupying >20% of microprocessor die area and contributing 10%–20% of total chip leakage power—designers face a proliferation of implementation choices (standard/LVT/thick-oxide/accumulation MOS, back-to-back, gated, MIM, and multilayer MOM) whose frequency-dependent effective capacitance ($C_{\mathrm{eff}}$), equivalent series resistance (ESR), impedance ($|Z|$), and leakage trade-offs are not uniformly compared under a common postlayout baseline.

## Motivation

In 65-nm CMOS, thin gate oxides (~1.2–2 V breakdown voltage near a 1-V supply) cause exponential gate-tunneling leakage, while additional process options (multi-$V_T$ devices, thick-oxide I/O transistors, 8–9 metal layers, and optional MIM layers) complicate decap selection. Designers need quantitative, frequency-resolved (100 MHz–30 GHz) postlayout guidelines mapping chip-level constraints (area, leakage power, or both) and physical placement locations (whitespace, standard cells, device whitespace, metal whitespace) to optimal decap topologies—and ways to extract extra capacitance from mandatory metal-fill layers without area or power penalties.

## Prior art

- **Supply noise impact:** Pant et al. [1] showed a 10% supply voltage variation causes a 30% gate-delay variation in 0.13-um CMOS; Strak and Tenhunen [2] linked supply noise linearly to NAND/NOR timing jitter; Hook et al. [3] analyzed supply noise impact on ultralow-leakage SRAM stability.
- **MOS decap modeling & sizing:** Rius and Meijer [4] developed a high-frequency non-quasi-static analytical model for MOS decaps including gate leakage, showing channel-length-dependent roll-off; Gowan et al. [5] reported decaps occupying >20% of Alpha 21264 microprocessor area; Gu et al. [6] noted decap leakage accounts for 10%–20% of chip power and <15% typical supply variation; Larsson [7] analyzed resonance damping by decap ESR.
- **Leakage & ESD mitigation:** Chen et al. [10] used thick-oxide MOS decaps for leakage reduction; Meng et al. [8] proposed cross-coupled back-to-back (B2B) MOS decaps for local ESD protection; Chen et al. [13] proposed gated decaps to turn off inactive decap leakage and isolate oxide shorts.
- **Metal capacitors:** Samavati et al. [14] introduced fractal/quasifractal lateral capacitors, though the authors note minimum-rule interdigitated MOM structures provide higher lateral coupling capacitance per unit area.

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: 65-nm CMOS postlayout characterization and design-guideline synthesis across MOS, MIM, MOM, and hybrid decap topologies.

## Method / approach

1. **General Equivalent Circuit Model (Section II & IV-A):**
   Each decap is modeled by effective capacitance $C_{\mathrm{eff}} = C + C_{\mathrm{fringe}} + C_{\mathrm{coupling}}$, equivalent series resistance $\mathrm{ESR}$, equivalent series inductance $\mathrm{ESL}$ (neglected on-chip), and parallel dielectric leakage resistance $R_{\mathrm{leakage}}$. At frequencies $>100\text{ MHz}$ where $R_{\mathrm{leakage}} \gg \mathrm{ESR}$, impedance simplifies to:
   $$Z \approx \mathrm{ESR} + \frac{1}{j \omega C_{\mathrm{eff}}}$$
   From AC postlayout simulation (sinusoidal AC test voltage on a 1-V DC bias), $C_{\mathrm{eff}}$ and $\mathrm{ESR}$ are extracted from impedance magnitude $|Z|$ and phase $\theta$:
   $$C_{\mathrm{eff}} = \frac{1}{2\pi f |Z| \sin\theta} = \frac{|I|}{2\pi f |V| \sin\theta}, \qquad \mathrm{ESR} = |Z|\cos\theta = \frac{|V|\cos\theta}{|I|}$$

2. **Standardized 65-nm Postlayout Benchmark (Section IV):**
   Ten single-type decaps (Table I) are laid out in a standard 65-nm CMOS process and sized for $C_{\mathrm{eff}} \approx 500\text{ fF}$ at 100 MHz (Table II). MOS decaps use a $6\times 6$ array with $L = 1\ \mu\text{m}$ (to avoid high-frequency channel roll-off); MIM uses a $7\times 7$ array between M7 and M8; `MOM_M1` uses minimum-rule interdigitated Metal 1 traces.

3. **Multilayer Metal Decaps (Section V):**
   Four M2–M7 metal structures of equal footprint are compared: (a) stacked MOM, (b) alternating MOM, (c) rotative MOM (`RTMOM`, orthogonal layers), and (d) vertical metal sheets. A 2-layer (M2–M3) analytical/extracted comparison quantifies lateral vs. vertical capacitance per unit width $W$.

4. **Finger-Length / Array Sizing & Hybrid Integration (Sections VI–VII):**
   - MOS finger length $L \in \{1, 3, 6, 12\}\ \mu\text{m}$ is swept at fixed total gate area ($36\times 1\ \mu\text{m}$ down to $3\times 12\ \mu\text{m}$) for nMOS, pMOS, and `A_nMOS`.
   - Hybrid decaps stack M2–M7 `RTMOM` (or M2–M6 `RTMOM` + M7–M8 `MIM`) directly above an `nMOS` decap and connect them in parallel, repurposing mandatory CMP metal fill into active decoupling capacitance.

## Experimental setup

- **Technology node:** Standard 65-nm CMOS process (9 metal layers; 1-V nominal supply; optional M7–M8 MIM layer).
- **Simulation methodology:** Postlayout RC-extracted AC and DC simulations (100 MHz to 30 GHz, within model validity); CV curves measured at 100 MHz across $-1.5\text{ V}$ to $+1.5\text{ V}$.
- **Baselines:** Ten single-type decaps sized to ~500 fF at 100 MHz (`nMOS`, `nMOS_25`, `nMOS_LVT`, `A_nMOS`, `pMOS`, `CMOS`, `MIM`, `GATED`, `B2B`, `MOM_M1`), four M2–M7 metal decaps (`M2to7Stacked`, `M2to7Alternating`, `M2to7Rotative`, `M2to7Sheets`), and two hybrids (`nMOS_M2to7Rotative`, `nMOS_M2to6Rotative_MIM`).
- **Metrics:** $C_{\mathrm{eff}}$ (fF), area efficiency $C_{\mathrm{eff}}/A$ ($\text{fF}/\mu\text{m}^2$), $\mathrm{ESR}$ ($\Omega$), normalized impedance $|Z|$ per $1\ \mu\text{m}^2$ ($\text{k}\Omega$), and DC dielectric leakage current ($\mu\text{A}$).

## Results summary

- **Area efficiency & impedance (Table III, Figs. 10–14):** `nMOS` ($9.12\text{ fF}/\mu\text{m}^2$ at 10 GHz) and `nMOS_LVT` ($9.14\text{ fF}/\mu\text{m}^2$) are the most area-efficient, achieving $0.60\text{ k}\Omega$ and $0.55\text{ k}\Omega$ normalized $|Z|$ at 30 GHz. `CMOS` ($6.60\text{ fF}/\mu\text{m}^2$) is less efficient than standalone `nMOS` or `pMOS` ($8.16\text{ fF}/\mu\text{m}^2$). `MIM` ($0.37\text{ fF}/\mu\text{m}^2$) and `MOM_M1` ($0.19\text{ fF}/\mu\text{m}^2$) are >20x less area-efficient than `nMOS`.
- **Frequency roll-off & ESR (Figs. 10, 12):** `B2B` suffers severe high-frequency roll-off (dropping from 500 fF at 100 MHz to ~155 fF above 5 GHz) due to high series channel resistance (ESR ~650 $\Omega$ at low frequency), followed by `MOM_M1` (dropping to ~140 fF at 30 GHz). All other MOS decaps maintain ESR $<11\ \Omega$ over most of the band.
- **Leakage vs. area trade-off (Fig. 14):** `nMOS` and `GATED` (when ON) have the highest DC leakage ($3.6\ \mu\text{A}$), followed by `nMOS_LVT` ($3.5\ \mu\text{A}$). `pMOS` ($1\ \mu\text{A}$) and `A_nMOS` ($1.2\ \mu\text{A}$) cut leakage by ~70% for only ~10% area-efficiency loss ($8.16$ and $8.29\text{ fF}/\mu\text{m}^2$ at 10 GHz). `nMOS_25`, `MIM`, and `MOM_M1` have negligible DC leakage, with `nMOS_25` retaining $3.68\text{ fF}/\mu\text{m}^2$ (~60% area-efficiency penalty vs. `nMOS`).
- **CV stability (Fig. 15):** `MIM` and `MOM_M1` are voltage-invariant, whereas MOS decaps exhibit varactor behavior; however, within the typical $\pm 15\%$ supply variation window around 1 V (shaded region), all decaps show minimal $C_{\mathrm{eff}}$ variation.
- **Multilayer metal decaps (Table IV, Figs. 18–20):** In a 2-layer M2–M3 comparison, interdigitated MOM yields $0.117\text{ fF}/\mu\text{m}$ vs. $0.062\text{ fF}/\mu\text{m}$ for vertical metal sheets (~47% less capacitance for sheets). Across M2–M7, `RTMOM` achieves the highest $C_{\mathrm{eff}}$ (~119 fF, ~$2.16\text{ fF}/\mu\text{m}^2$) and lowest impedance with simpler layout and lower ESR (~1 $\Omega$) than `Alternating` (~16 $\Omega$ ESR).
- **Optimal MOS finger length (Table V, Fig. 21):** Increasing $L$ from $1\ \mu\text{m}$ to $3\ \mu\text{m}$ reduces spacing overhead (area drops from ~55 to ~49 $\mu\text{m}^2$) without degrading high-frequency response, making $L \approx 3\ \mu\text{m}$ optimal across `nMOS`, `pMOS`, and `A_nMOS`. Above $L=6\ \mu\text{m}$ (`A_nMOS`) or $L=12\ \mu\text{m}$ (`pMOS`), high-frequency $C_{\mathrm{eff}}$ degrades sharply.
- **Hybrid decaps (Figs. 22–24):** `nMOS + RTMOM` (M2–M7) boosts $C_{\mathrm{eff}}$ by ~25% (from ~500 fF to ~620 fF at 100 MHz; ~$11.3\text{ fF}/\mu\text{m}^2$), lowers ESR, and reduces $|Z|$ by up to 28% with negligible leakage increase. Adding `MIM` (`nMOS_M2to6Rotative_MIM`) forces M7 omission and yields no net capacitance gain.

## Contributions

- Comprehensive postlayout characterization in 65-nm CMOS of MOS-based, MIM, and metal-based decaps over 100 MHz–30 GHz for $C_{\mathrm{eff}}$, area efficiency, ESR, normalized impedance, DC leakage, and CV response.
- Comparative evaluation of four M2–M7 multilayer metal decap topologies (stacked, alternating, rotative `RTMOM`, and sheets) and demonstration of their dual role as CMP metal fill.
- Identification of optimal MOS decap finger length ($L \approx 3\ \mu\text{m}$) balancing spacing area overhead against non-quasi-static high-frequency roll-off.
- Investigation of vertical hybrid decap structures (`nMOS + RTMOM` and `nMOS + RTMOM + MIM`), showing a ~25% capacitance boost and up to 28% impedance reduction with no area or leakage penalty.
- Actionable decap selection guidelines (Table VI) indexed by design constraint (area, power, area+power) and physical chip location (whitespace, standard cell, device whitespace, metal whitespace).

## Innovations

- Vertical co-integration of M2–M7 `RTMOM` directly over `nMOS` decaps to convert mandatory floating/grounded CMP metal fill into ~25% additional decoupling capacitance at zero extra silicon area or leakage power.
- Analysis: Unified 500-fF@100-MHz iso-capacitance normalization across 10 single-type topologies plus equal-footprint multilayer metal and hybrid comparisons, isolating intrinsic area-efficiency and ESR/impedance trade-offs from layout-size artifacts.

## Limitations and future work

- All results are obtained from 65-nm CMOS postlayout simulations (100 MHz–30 GHz model validity); no fabricated silicon test-chip measurements are reported.
- ESL is neglected in the analytical and extracted model; while typically small on-chip, inductive effects could matter for very large decap arrays or package–die resonance.
- High-$k$ metal-gate dielectrics in nodes beyond 65 nm are noted to exponentially reduce gate leakage, which the authors predict will make standard `nMOS` the preferred decap for both area and power in future nodes (not simulated here).

## Research opportunity

1. **Gap from prior art:** Prior analytical models [4] and point solutions ([8], [13]) studied MOS channel roll-off, B2B ESD protection, or gated leakage control in isolation, without a unified postlayout comparison across MOS, MIM, multilayer MOM, and hybrid stacks.
2. **Gap from this paper:** The study is simulation-only in planar 65-nm CMOS, neglects on-chip ESL, and omits FinFET/GAA or high-$k$ metal-gate nodes as well as fractal/quasifractal multilayer routing comparisons (briefly dismissed at M1 [14]).
3. **Concrete opportunities:**
   - Analysis: Validate the `nMOS + RTMOM` hybrid decap in FinFET/high-$k$ silicon test structures to quantify whether 3D fin capacitance and high-$k$ leakage reduction alter the ~25% hybrid boost and optimal $L \approx 3\ \mu\text{m}$ finger length (Sections VI–VII).
   - Analysis: Co-optimize `RTMOM` metal-fill density rules and via-resistance/EM limits with power-grid IR-drop and CMP dummy-fill tools, since `Alternating` MOM showed 16 $\Omega$ ESR vs. 1 $\Omega$ for `RTMOM` (Fig. 19).
   - Analysis: Extend the hybrid comparison to include fractal/quasifractal multilayer topologies [14] in upper thick-metal stacks where minimum spacing vs. thickness ratios differ from M2–M7.
   - Analysis: Incorporate distributed ESL and package-inductance resonance damping (building on [7]) into the Table VI selection framework for >30 GHz / multi-GHz SerDes and processor power-delivery networks.

## Pros and cons

### Pros

- Fair, iso-capacitance (~500 fF at 100 MHz) postlayout comparison across 10 decap types and equal-area multilayer/hybrid benchmarks in a commercial 65-nm PDK.
- Practical, immediately usable design rules—especially Table VI's location-by-constraint matrix and the `nMOS + RTMOM` metal-fill reuse strategy (+25% $C_{\mathrm{eff}}$, -28% $|Z|$).
- Clear physical explanations linking layout/device physics (channel resistance, spacing overhead, lateral vs. vertical metal rules, M7 exclusion under MIM) to simulated $C_{\mathrm{eff}}$, ESR, and leakage trends.

### Cons

- Analysis: Simulation-only validation without silicon measurements leaves process-variation, via-resistance, and high-frequency (>10 GHz) model-accuracy margins unverified.
- Analysis: Neglecting ESL and power-grid inductance prevents evaluating how the low ESR of `nMOS` / `RTMOM` interacts with package–die $LC$ resonance peaks.
- Analysis: Table III and Fig. 14 evaluate `GATED` only in the ON state (showing 3.6 $\mu\text{A}$ leakage), without quantifying system-level duty-cycle leakage savings against its area/ESR penalty.

## Benchmarks and tables

### Table I: Legend for Various Decap Configurations Analyzed

Source page 4.  
Data: [CSV](./tables/table_i.csv)

| Symbol | Description |
|--------|-------------|
| nMOS | nMOS decap |
| nMOS_25 | 2.5-V thick oxide nMOS capacitor |
| nMOS_LVT | Low threshold voltage nMOS capacitor |
| A_nMOS | A_nMOS capacitor |
| pMOS | pMOS capacitor |
| CMOS | nMOS and pMOS capacitors |
| MIM | MIM capacitor |
| GATED | Gated nMOS capacitor |
| B2B | Back-to-back capacitor |
| MOM_M1 | Interdigitated Metal 1 MOM capacitor |

### Table II: Design Parameters for Various Decap Configurations Analyzed

Source page 4.  
Data: [CSV](./tables/table_ii.csv)

| Decap | Layout configuration | Unit L ($\mu\text{m}$) | Unit W ($\mu\text{m}$) | Area ($\mu\text{m}^2$) | Layout-extracted $C_{\mathrm{eff}}$ (fF) |
|-------|----------------------|------------------------|------------------------|------------------------|------------------------------------------|
| nMOS | 6 x 6 array | 1 | 0.83 | 55 | 500 |
| nMOS_25 | 6 x 6 array | 1 | 2.29 | 135 | 500 |
| nMOS_LVT | 6 x 6 array | 1 | 0.82 | 55 | 501 |
| A_nMOS | 6 x 6 array | 1 | 0.80 | 61 | 498 |
| pMOS | 6 x 6 array | 1 | 0.91 | 61 | 501 |
| CMOS | 6 x 6 p-array / 6 x 6 n-array | 1 / 1 | 0.42 / 0.42 | 75 | 493 |
| MIM | 7 x 7 array | 2.01 | 2.01 | 1343 | 507 |
| GATED | 6 x 6 array (Gate: L=0.06, W=40) | 1 | 0.83 | 73 | 500 |
| B2B | 6 x 6 p-array / 6 x 6 n-array | 1 / 1 | 0.43 / 0.43 | 75 | 500 |
| MOM_M1 | Interdigitated | 6.7 | 0.09 | 1201 | 507 |

### Table III: Numerical Values of Normalized Impedance Magnitude for Various Decap Configurations

Source page 6.  
Data: [CSV](./tables/table_iii.csv)

| Decap | Normalized $\|Z\|$ @ 100 MHz ($\text{k}\Omega$) | 900 MHz ($\text{k}\Omega$) | 10 GHz ($\text{k}\Omega$) | 30 GHz ($\text{k}\Omega$) |
|-------|-------------------------------------------------|----------------------------|---------------------------|---------------------------|
| nMOS | 174 | 19 | 1.6 | 0.60 |
| nMOS_25 | 430 | 47 | 4.0 | 1.52 |
| nMOS_LVT | 180 | 20 | 1.6 | 0.55 |
| A_nMOS | 193 | 21 | 1.8 | 0.64 |
| pMOS | 194 | 21 | 1.8 | 0.71 |
| CMOS | 240 | 26 | 2.3 | 0.98 |
| MIM | 4212 | 462 | 40.7 | 18.24 |
| GATED | 230 | 25 | 2.4 | 1.15 |
| B2B | 244 | 51 | 7.2 | 2.68 |
| MOM_M1 | 3632 | 418 | 86.7 | 41.21 |

### Table IV: Comparison of an MOM Decap and a Vertical Metal Decap

Source page 7.  
Data: [CSV](./tables/table_iv.csv)

| Decap | Formula | Total Capacitance Per Unit W |
|-------|---------|------------------------------|
| MOM | $\frac{C_a}{W} = 2\frac{C_{a\_\mathrm{vertical}}}{W} + 2\frac{C_{a\_\mathrm{lateral}}}{W}$ | 0.117 fF/um |
| Vertical metal | $\frac{C_b}{W}$ | 0.062 fF/um |

### Table V: Effective Capacitance of Various nMOS Decap Configurations

Source page 9.  
Data: [CSV](./tables/table_v.csv)

| Unit L ($\mu\text{m}$) | Number of Fingers | Layout Configuration | Unit W ($\mu\text{m}$) | Area ($\mu\text{m}^2$) | Layout Extracted $C_{\mathrm{eff}}$ @ 100 MHz (fF) |
|------------------------|-------------------|----------------------|------------------------|------------------------|--------------------------------------------------|
| 1 | 36 | 6 x 6 array | 0.83 | ~55 | 501 |
| 3 | 12 | 2 x 6 array | 0.83 | ~49 | 508 |
| 6 | 6 | 1 x 6 array | 0.83 | ~49 | 510 |
| 12 | 3 | 1 x 3 array | 0.83 | ~49 | 511 |

### Table VI: Selection of Decaps Based on Various Design Constraints

Source page 10.  
Data: [CSV](./tables/table_vi.csv)

| Constraint | Location | Decap |
|------------|----------|-------|
| Area | Whitespace | nMOS + RTMOM\* |
| Area | Standard cell | CMOS + RTMOM\*/\*\* |
| Area | Device whitespace | nMOS |
| Area | Metal whitespace | RTMOM\* |
| Power‡ | Whitespace | Thick nMOS + RTMOM\* |
| Power‡ | Standard cell | Thick CMOS + RTMOM\*/\*\* |
| Power‡ | Device whitespace | Thick nMOS |
| Power‡ | Metal whitespace | RTMOM\* |
| Area and power‡ | Whitespace | pMOS\*\*\*/A_nMOS\*\*\*\* + RTMOM\* |
| Area and power‡ | Standard cell | CMOS + RTMOM\*/\*\* |
| Area and power‡ | Device whitespace | pMOS\*\*\*/A_nMOS\*\*\*\* |
| Area and power‡ | Metal whitespace | RTMOM\* |

Notes: \* Alternating multilayer metal decaps provide similar capacitance. \*\* RTMOM can be omitted where there is dense metal routing present. \*\*\* Where power is more important than area. \*\*\*\* Where area is more important than power. ‡ Gating can also be used to reduce power consumption.

## Figures

### Figure 1: General decap model.

![Figure 1](./figures/figure_01.png)

*Page 2. Interpretation: Equivalent circuit of an on-chip decap showing ESL, $C_{\mathrm{eff}}$, and ESR in series, shunted by dielectric leakage resistance $R_{\mathrm{leakage}}$ between $V_{\mathrm{dd}}$ and $\mathrm{Gnd}$.*

### Figure 2: Capacitive components of a parallel plate decap.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Cross-sectional diagram illustrating parallel-plate area capacitance $C$, sidewall-to-ground $C_{\mathrm{fringe}}$, and same-layer lateral $C_{\mathrm{coupling}}$.*

### Figure 3: Configurations for (a) nMOS decap, (b) pMOS decap, and (c) CMOS decap.

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Schematic connections for (a) nMOS (gate to $V_{\mathrm{dd}}$, S/D/B to $\mathrm{Gnd}$), (b) pMOS (S/D/B to $V_{\mathrm{dd}}$, gate to $\mathrm{Gnd}$), and (c) parallel CMOS decap.*

### Figure 4: Back-to-back decap configuration.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Cross-coupled pMOS and nMOS decap topology where each transistor's channel resistance adds series impedance for local ESD/oxide-breakdown protection.*

### Figure 5: Gated decap configuration.

![Figure 5](./figures/figure_05.png)

*Page 3. Interpretation: Decap placed in series with an nMOS control switch to gate leakage power during idle modes and isolate oxide shorts.*

### Figure 6: Cross section of a MIM capacitor.

![Figure 6](./figures/figure_06.png)

*Page 3. Interpretation: Cross-sectional stack of a Metal-Insulator-Metal capacitor fabricated using dedicated CTM and CBM plates between Metal 7 and Metal 8.*

### Figure 7: Top view of an interdigitated MOM decap.

![Figure 7](./figures/figure_07.png)

*Page 3. Interpretation: Planar interdigitated finger layout of alternating $V_{\mathrm{dd}}$ and $\mathrm{Gnd}$ metal traces maximizing lateral coupling capacitance.*

### Figure 8: Layout of an nMOS decap.

![Figure 8](./figures/figure_08.png)

*Page 4. Interpretation: 65-nm CMOS layout of the $6\times 6$ array nMOS decap ($L=1\ \mu\text{m}$, $W=0.83\ \mu\text{m}$, $55\ \mu\text{m}^2$, $C_{\mathrm{eff}}=500\text{ fF}$).*

### Figure 9: (a) Full decap model. (b) Simplified decap model with leakage. (c) Simplified decap model without leakage.

![Figure 9](./figures/figure_09.png)

*Page 5. Interpretation: Progressive model reduction from (a) full RLC+leakage model to (b) ESL-neglected model and (c) high-frequency series $C_{\mathrm{eff}}$–ESR model.*

### Figure 10: Effective capacitance versus frequency for various decaps.

![Figure 10](./figures/figure_10.png)

*Page 5. Interpretation: $C_{\mathrm{eff}}$ from 100 MHz to 30 GHz; `B2B` and `MOM_M1` roll off sharply above 1 GHz while `nMOS`, `pMOS`, `nMOS_LVT`, and `nMOS_25` remain flat near 500 fF.*

### Figure 11: Effective capacitance per unit area versus frequency for various decaps.

![Figure 11](./figures/figure_11.png)

*Page 5. Interpretation: Area efficiency ($C_{\mathrm{eff}}/A$) vs. frequency, showing `nMOS` and `nMOS_LVT` highest (~9 $\text{fF}/\mu\text{m}^2$) and `MIM`/`MOM_M1` lowest (<0.5 $\text{fF}/\mu\text{m}^2$).*

### Figure 12: ESR for various decaps.

![Figure 12](./figures/figure_12.png)

*Page 5. Interpretation: Frequency-dependent ESR showing `B2B` highest at low frequency (~650 $\Omega$) and standard MOS decaps converging below 11 $\Omega$ above 1 GHz.*

### Figure 13: Normalized impedance magnitude for various decaps.

![Figure 13](./figures/figure_13.png)

*Page 6. Interpretation: Impedance magnitude normalized to $1\ \mu\text{m}^2$ vs. frequency, confirming `nMOS`/`nMOS_LVT` achieve the lowest normalized $|Z|$ and `MIM`/`MOM_M1` the highest.*

### Figure 14: Effective capacitance per unit area (at 10 GHz) and dielectric leakage current (at DC) for various decap configurations.

![Figure 14](./figures/figure_14.png)

*Page 6. Interpretation: Bar comparison of 10-GHz $C_{\mathrm{eff}}/A$ and DC leakage, highlighting `pMOS` (8.16 $\text{fF}/\mu\text{m}^2$, 1 $\mu\text{A}$) and `A_nMOS` (8.29 $\text{fF}/\mu\text{m}^2$, 1.2 $\mu\text{A}$) as balanced area–power choices.*

### Figure 15: Capacitance-voltage plots for various decaps measured at 100 MHz.

![Figure 15](./figures/figure_15.png)

*Page 7. Interpretation: 100-MHz $C_{\mathrm{eff}}$ vs. bias voltage ($-1.5\text{ V}$ to $+1.5\text{ V}$), showing flat response for `MIM`/`MOM_M1` and minimal variation for all decaps within the $\pm 15\%$ supply window around 1 V.*

### Figure 16: Cross sectional view (not to scale) of (a) stacked multilayer MOM decap, (b) alternating multilayer MOM decap, (c) RTMOM decap, and (d) multilayer decap using metal sheets.

![Figure 16](./figures/figure_16.png)

*Page 7. Interpretation: 3D/cross-sectional architectures of M2–M7 metal decaps comparing stacked, alternating, rotative (`RTMOM`), and solid-sheet implementations.*

### Figure 17: (a) Two-layer MOM decap. (b) Two-layer vertical metal decap.

![Figure 17](./figures/figure_17.png)

*Page 7. Interpretation: Equal-footprint M2–M3 geometries with 65-nm dimensions ($0.2\ \mu\text{m}$ thickness, $0.175\ \mu\text{m}$ inter-layer dielectric, $0.1\ \mu\text{m}$ trace width, $0.13\ \mu\text{m}$ spacing) used in Table IV.*

### Figure 18: Effective capacitance and effective capacitance per unit area versus frequency for various multilayer metal decaps.

![Figure 18](./figures/figure_18.png)

*Page 8. Interpretation: M2–M7 $C_{\mathrm{eff}}$ and $C_{\mathrm{eff}}/A$ vs. frequency, showing `M2to7Rotative` (~119 fF) slightly ahead of `Alternating` (~116 fF), `Stacked` (~107 fF), and `Sheets` (~48 fF).*

### Figure 19: ESR for various multilayer metal decaps.

![Figure 19](./figures/figure_19.png)

*Page 8. Interpretation: M2–M7 ESR vs. frequency, where `Alternating` has the highest ESR (~16 $\Omega$) due to routing complexity and `Sheets` (~0.4 $\Omega$) and `Rotative` (~1 $\Omega$) have low ESR.*

### Figure 20: Impedance magnitude and normalized impedance magnitude for various multilayer metal decaps.

![Figure 20](./figures/figure_20.png)

*Page 8. Interpretation: Absolute and normalized $|Z|$ for M2–M7 decaps, confirming `M2to7Rotative` and `M2to7Alternating` achieve the lowest impedance.*

### Figure 21: Effective capacitance per unit area for various lengths for nMOS, pMOS, and A_nMOS decaps.

![Figure 21](./figures/figure_21.png)

*Page 9. Interpretation: Three-panel $C_{\mathrm{eff}}/A$ vs. frequency for $L \in \{1, 3, 6, 12\}\ \mu\text{m}$, showing $L=3\ \mu\text{m}$ optimal across all three types and severe high-frequency roll-off for `pMOS` at $L=12\ \mu\text{m}$ and `A_nMOS` at $L\ge 6\ \mu\text{m}$.*

### Figure 22: Effective capacitance and effective capacitance per unit area versus frequency for hybrid decaps and an nMOS decap.

![Figure 22](./figures/figure_22.png)

*Page 9. Interpretation: `nMOS_M2to7Rotative` and `nMOS_M2to6Rotative_MIM` both achieve ~620 fF (~25% higher than standalone `nMOS` at 500 fF), showing M7 omission offsets any MIM gain.*

### Figure 23: ESR for hybrid decaps and an nMOS decap.

![Figure 23](./figures/figure_23.png)

*Page 10. Interpretation: Both hybrid decaps reduce ESR compared to standalone `nMOS` across 100 MHz–30 GHz due to parallel multilayer metal conduction paths.*

### Figure 24: Impedance magnitude and normalized impedance magnitude for hybrid decaps and an nMOS decap.

![Figure 24](./figures/figure_24.png)

*Page 10. Interpretation: Hybrid decaps reduce $|Z|$ and normalized $|Z|$ by up to 28% relative to standalone `nMOS` across the 100 MHz–30 GHz band.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported |

## References

1. S. Pant, D. Blaauw, V. Zolotov, S. Sundareswaran, and R. Panda, "Vectorless analysis of supply noise induced delay variation," in *Proc. Int. Conf. Comput. Aided Design*, Nov. 2003, pp. 184–191. DOI: [10.1109/iccad.2003.159688](https://doi.org/10.1109/iccad.2003.159688) — `[resolved]`
2. A. Strak and H. Tenhunen, "Investigation of timing jitter in NAND and NOR gates induced by power-supply noise," in *Proc. 13th IEEE Int. Conf. Electron., Circuits Syst.*, Dec. 2007, pp. 1160–1163. DOI: not found — `[unresolved]`
3. T. B. Hook, M. Breitwisch, J. Brown, P. Cottrell, D. Hoyniak, C. Lam, and R. Mann, "Noise margin and leakage in ultralow leakage SRAM cell design," *IEEE Trans. Electron Devices*, vol. 49, no. 8, pp. 1499–1501, Aug. 2002. DOI: [10.1109/ted.2002.801433](https://doi.org/10.1109/ted.2002.801433) — `[resolved]`
4. J. Rius and M. Meijer, "A high-frequency nonquasi-static analytical model including gate leakage effects for on-chip decoupling capacitors," *IEEE Trans. Adv. Packag.*, vol. 29, no. 1, pp. 88–97, Feb. 2006. DOI: [10.1109/tadvp.2005.862658](https://doi.org/10.1109/tadvp.2005.862658) — `[resolved]`
5. M. K. Gowan, L. L. Biro, and D. B. Jackson, "Power considerations in the design of the Alpha 21264 microprocessor," in *Proc. 35th Design Autom. Conf.*, Jun. 1998, pp. 726–731. DOI: [10.1145/277044.277226](https://doi.org/10.1145/277044.277226) — `[resolved]`
6. J. Gu, R. Harjani, and C. H. Kim, "Design and implementation of active decoupling capacitor circuits for power supply regulation in digital ICs," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 17, no. 2, pp. 292–301, Feb. 2009. DOI: [10.1109/tvlsi.2008.2004543](https://doi.org/10.1109/tvlsi.2008.2004543) — `[resolved]`
7. P. Larsson, "Resonance and damping in CMOS circuits with on-chip decoupling capacitance," *IEEE Trans. Circuits Syst. I, Fundam. Theory Appl.*, vol. 45, no. 8, pp. 849–858, Aug. 1998. DOI: [10.1109/81.704824](https://doi.org/10.1109/81.704824) — `[resolved]`
8. X. Meng, R. Saleh, and K. Arabi, "Layout of decoupling capacitors in IP blocks for 90-nm CMOS," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 16, no. 11, pp. 1581–1588, Nov. 2008. DOI: not found — `[unresolved]`
9. S. Mukhopadhyay, C. Neau, R. T. Cakici, A. Agarwal, C. H. Kim, and K. Roy, "Gate leakage reduction for scaled devices using transistor stacking," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 11, no. 4, pp. 716–730, Aug. 2003. DOI: not found — `[unresolved]`
10. H. H. Chen, J. S. Neely, M. F. Wang, and G. Co, "On-chip decoupling capacitor optimization for noise and leakage reduction," in *Proc. 16th Symp. Integr. Circuits Syst. Design*, Sep. 2003, pp. 251–255. DOI: not found — `[unresolved]`
11. A. Amerasekera and C. Duvvury, *ESD in Silicon Integrated Circuits*, 2nd ed. Hoboken, NJ: Wiley, 2002. DOI: [10.1002/0470846054](https://doi.org/10.1002/0470846054) — `[resolved]`
12. O. Semenov, H. Sarbishaei, and M. Sachdev, *ESD Protection Device and Circuit Design for Advanced CMOS Technologies*. New York: Springer-Verlag, 2008. DOI: [10.1007/978-1-4020-8301-3](https://doi.org/10.1007/978-1-4020-8301-3) — `[resolved]`
13. Y. Chen, H. Li, K. Roy, and C. Koh, "Gated decap: Gate leakage control of on-chip decoupling capacitors in scaled technologies," *IEEE Trans. Very Large Scale Integr. (VLSI) Syst.*, vol. 17, no. 12, pp. 1749–1752, Dec. 2009. DOI: [10.1109/tvlsi.2008.2007843](https://doi.org/10.1109/tvlsi.2008.2007843) — `[resolved]`
14. H. Samavati, A. Hajimiri, A. R. Shahani, G. N. Nasserbakht, and T. H. Lee, "Fractal capacitors," *IEEE J. Solid-State Circuits*, vol. 33, no. 12, pp. 2035–2041, Dec. 1998. DOI: [10.1109/4.735545](https://doi.org/10.1109/4.735545) — `[resolved]`

## Extraction notes

- Pass 0: scaffold; extracted 24 figures and 6 tables; `audit_manifest.json` generated (11 pages).
- Pass 1: initial draft written in UTF-8 covering all sections, tables, figures, and 14 references.

### Pass 2 audit log:

- Page 1: Checked title, authors (Tasreen Charania, Ajoy Opal, Manoj Sachdev), affiliations (University of Waterloo), DOI (`10.1109/TVLSI.2012.2198501`), IEEE TVLSI Vol. 21 No. 4 pp. 648–658, abstract, Section I–II intro, and refs [1]–[5]; all captured.
- Page 2: Checked Figs. 1–3 captions/diagrams, Eq. (1), ESR/ESL/leakage discussion, and Section III-A MOS decap survey (nMOS/pMOS/CMOS, thick oxide, variable-$V_T$); all captured.
- Page 3: Checked Figs. 4–7 captions/diagrams, Section III-B–E (A-nMOS, B2B ESD, Gated, MIM, Metal/MOM + quasifractal ref [14]), and Section IV intro; all captured.
- Page 4: Checked Table I, Table II, Fig. 8 caption, and Eqs. (2)–(6) for $Z$, $C_{\mathrm{eff}}$, and 100 MHz–30 GHz postlayout setup; all captured.
- Page 5: Checked Figs. 9–12 captions/plots, Eq. (7) for ESR, and Section IV-A–C analysis; all captured.
- Page 6: Checked Fig. 13, Fig. 14, Table III, and Section IV-D–E (leakage and CV response); all captured.
- Page 7: Checked Figs. 15–17, Table IV, and Section V intro (M2–M7 stacked, alternating, RTMOM, sheets, and 2-layer M2–M3 comparison); all captured.
- Page 8: Checked Figs. 18–20, Section V-A–D ($C_{\mathrm{eff}}$, ESR, $|Z|$, metal-fill placement), and Section VI intro (finger count/spacing); all captured.
- Page 9: Checked Table V, Figs. 21–22, and Section VII hybrid decaps (`nMOS + RTMOM` and `nMOS + RTMOM + MIM`); all captured.
- Page 10: Checked Figs. 23–24, Table VI (constraint/location guidelines + footnotes), and Section VIII rules 1–6; all captured.
- Page 11: Checked Section VIII rule 7 ($L \approx 3\ \mu\text{m}$), Section IX Conclusion, and all 14 references [1]–[14]; all captured.

### Pass 3 accuracy audit:

- Verified: All author names, order, and University of Waterloo affiliations; IEEE TVLSI Vol. 21, No. 4, pp. 648–658 (April 2013) and DOI `10.1109/TVLSI.2012.2198501`.
- Verified: All numeric cells in Tables I–VI against PDF text and extracted table PNGs (`table_i.png`–`table_vi.png`), including `nMOS_LVT` (fixed `MOS_LVT` OCR drop in `table_ii.md`), `493` fF for CMOS, `500`/`501`/`507` fF values, `kOhm` units in Table III (fixed `k(cid:6)` in `table_iii.md`), `0.117`/`0.062 fF/um` in Table IV, `~55`/`~49` $\mu\text{m}^2$ and `501`/`508`/`510`/`511` fF in Table V (which `table_v.md` had corrupted with Fig. 21 axis ticks), and all 12 constraint/location rows + footnotes in Table VI.
- Verified: All 24 figure captions and PNGs visually against the PDF; corrected 11 figures with `z_manual` clips and replaced 5 `z_page_inset` defaults with `a_column_vector`.
- Corrected: Rebuilt Tables II, III, IV, V, and VI markdown manually from PDF text/PNGs where `capture_tables.py` had header truncation, `(cid:6)` Ohm glyph artifacts, or plot-tick bleed (Table V).

### Pass 3: Figure selection

- Fig. 1: `a_column_vector` (default OK) — clean single-column schematic.
- Fig. 2: `a_column_vector` (default OK) — clean single-column parallel-plate diagram.
- Fig. 3: `a_column_vector` (default OK) — clean single-column nMOS/pMOS/CMOS schematics.
- Fig. 4: `a_column_vector` (default OK) — clean single-column B2B schematic.
- Fig. 5: `a_column_vector` — overrides `b_full_width_vector` to avoid Fig. 4 bleed on left.
- Fig. 6: `a_column_vector` (default OK) — clean single-column MIM cross section.
- Fig. 7: `a_column_vector` (default OK) — clean single-column MOM top view.
- Fig. 8: `z_manual` — `manual_clip` isolates nMOS layout from Table I and Table II.
- Fig. 9: `a_column_vector` (default OK) — clean single-column equivalent circuit models.
- Fig. 10: `a_column_vector` (default OK) — clean single-column $C_{\mathrm{eff}}$ vs. frequency plot.
- Fig. 11: `a_column_vector` — replaces `z_page_inset` fallback with clean single-column $C_{\mathrm{eff}}/A$ plot.
- Fig. 12: `a_column_vector` — replaces `z_page_inset` fallback with clean single-column ESR plot.
- Fig. 13: `z_manual` — `manual_clip` widens right margin so 30 GHz tick is unclipped.
- Fig. 14: `z_manual` — `manual_clip` widens left margin so y-axis label is unclipped.
- Fig. 15: `z_manual` — `manual_clip` widens right margin so `MOM_M1` legend is unclipped.
- Fig. 16: `a_column_vector` — replaces `z_page_inset` fallback with clean single-column M2–M7 cross sections.
- Fig. 17: `z_manual` — `manual_clip` excludes Table IV above Fig. 17.
- Fig. 18: `a_column_vector` — replaces `z_page_inset` fallback with clean single-column multilayer $C_{\mathrm{eff}}$ plot.
- Fig. 19: `z_manual` — `manual_clip` widens right margin for ESR plot.
- Fig. 20: `z_manual` — `manual_clip` widens left margin so 35000 tick is unclipped.
- Fig. 21: `z_manual` — `manual_clip` includes all three panels (`nMOS`, `pMOS`, `A_nMOS`) below Table V.
- Fig. 22: `z_manual` — `manual_clip` isolates right-column plot from Table V.
- Fig. 23: `z_manual` — `manual_clip` isolates left-column ESR plot from Table VI.
- Fig. 24: `z_manual` — `manual_clip` isolates left-column impedance plot from Table VI footnotes.

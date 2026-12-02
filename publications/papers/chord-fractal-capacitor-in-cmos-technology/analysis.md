# Chord-Fractal Capacitor in CMOS Technology

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Chun-Tsai Chien, Heng-Ming Hsu |
| Affiliations | Electrical Engineering Department, National Chung-Hsing University, Taichung 402-27, Taiwan |
| Venue | IEEE Transactions on Electron Devices |
| Venue type | journal |
| Year | 2016 |
| Volume / issue / pages | Vol. 63, No. 12, pp. 4642–4646 |
| Paper DOI | [10.1109/TED.2016.2615866](https://doi.org/10.1109/TED.2016.2615866) |
| arXiv | N/A |
| URL | https://ieeexplore.ieee.org/document/7605490 |
| Keywords | Chord iteration, fractal capacitor, partial iteration, various initiators |
| Open access | No |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Traditional outward-growing fractal capacitors [19] increase lateral peripheral capacitance at the cost of expanding the bounding-box silicon area like an "octopus," wasting unused corner space.
- The authors propose a **chord-fractal algorithm** that performs inner *partial* $(1/2)$-iterations on an internal chord using nonuniform and vacant-area initiators, keeping the bounding rectangle strictly fixed at $L \times L$.
- Fabricated in UMC 0.18-$\mu\text{m}$ CMOS within a $(72.2\ \mu\text{m})^2$ area ($n=7$, $N=15936$ chords, $N_f=6554$ corners, $\Delta W = \Delta S = 0.28\ \mu\text{m}$), the capacitor achieves $C_{\text{sim}} = 0.58\ \text{pF}$ ($5.63\times$ over a traditional $k=1/8, n=2$ fractal at $43.53\%$ of its area) and $C_{\text{mea}} = 0.63\ \text{pF}$ with $Q_{\max} = 138$ at $0.1\ \text{GHz}$.
- Extracted series RLC equivalent-circuit parameters are $C = 0.63\ \text{pF}$, $L = 0.15\ \text{nH}$, and $R = 16\ \Omega$, with $4.7\%$ model-to-measurement error and $7.94\%$ EM-simulation-to-measurement error.

## Problem statement

On-chip fractal capacitors boost capacitance density by increasing the lateral perimeter between two interdigitated/intertwined metal plates. However, conventional fractal generation [19] applies outward-protruding initiators to the outer sides of a unit square, causing the bounding rectangle of the device to grow geometrically with iteration count $n$ as $\left(\sum_{i=0}^{n} h^i\right)^2 L^2$. Because integrated circuits must allocate rectangular bounding regions, the "octopus-leg" protrusions leave substantial unused area inside the bounding box, inflating wafer cost—especially in scaled CMOS technologies.

## Motivation

Wafer area directly drives IC manufacturing cost in nanometer CMOS processes. While fractal geometries can exploit minimum metal width ($\Delta W$) and spacing ($\Delta S$) to maximize lateral fringe capacitance per unit area, an outward-expanding fractal sacrifices chip area efficiency and complicates floorplanning. An automated fractal layout algorithm that confines all geometric growth inside a fixed rectangular footprint—while also filling internal vacant pockets—enables high capacitance density without bounding-box area bloat.

## Prior art

- **Traditional outward fractal capacitors [19] (Samavati et al., IEEE JSSC 1998):** Introduced fractal perimeter patterns on CMOS metal layers to increase lateral capacitance, but used single outward initiators on unit-cell sides, expanding the bounding box (e.g., $(1+2h)^2 = 9/4$ after 1st iteration for $h=1/4$, or $(97/64)^2$ after 2nd iteration for $k=1/8, h=3/8, m=24$).
- **Other CMOS capacitor density & matching works [12]–[14]:** Studied layout strategies for lowering RF CMOS device tolerances [12], capacity limits and matching properties [13], and high-density submicron CMOS structures [14].
- **Related fractal & passive device works [4]–[11], [15]–[18]:** Applied fractal geometries to antennas [6]–[8], ultrasonic transducers [9], transformers [10], [11], couplers [15], transmission lines [16], filters [17], and MEMS capacitors [18], and used $Y_{21}$-based capacitance extraction [20] and pad-parasitic de-embedding [21].

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: Chord-fractal passive capacitor layout generation algorithm, analytical capacitance/area formulation, EM simulation, and UMC 0.18-$\mu\text{m}$ CMOS silicon validation.

## Method / approach

1. **Analysis of traditional outward fractal area growth:**
   For an initiator with segment length factor $k$, height factor $h$, and $m$ segments on a square of side $L$, the side perimeter length after $n$ $k$-iterations is:
   $$P = [(k \cdot m)^n \cdot L]$$
   while the bounding-box device area grows as:
   $$A_{\text{device}}(n) = \left[\left(1 + h^1 + \cdots + h^n\right) \cdot L\right]^2 = \left(\sum_{i=0}^{n} h^i\right)^2 \cdot L^2$$
   which converges as $n \to \infty$ to $A_{\text{device}}(\infty) = \left(\frac{1}{1-h}\right)^2 \cdot L^2$.

2. **Chord-fractal algorithm with partial iterations and various initiators:**
   - Instead of iterating outward on the four outer sides, an internal arrow line ("initial chord") separates the positive and negative plates inside a fixed $L \times L$ square.
   - A **nonuniform master initiator** ($m=12$) containing two chord lengths ($L/2$ and $L/4$) replaces the initial chord.
   - **Partial $(1/2)$-iterations:** Only selected half-length ($k=1/2$) subsegments are iterated per step (e.g., segments 1–2 in the 1st partial $(1/2)$-iteration, then quarter-length segment 3 and segments 4–8 in the 2nd partial $(1/2)$-iteration), keeping all geometry strictly inside the fixed $L \times L$ boundary.
   - **Vacant-area initiators:** Remaining empty pockets inside the fixed box are filled using four specialized vacant initiators (Fig. 5) across three vacant iterations.

3. **Design-rule stopping criterion and analytical capacitance model:**
   Iteration stops when the minimum chord length reaches the foundry minimum width + spacing rule:
   $$[L \cdot (k)^n] \ge (\Delta W + \Delta S)$$
   For UMC 0.18-$\mu\text{m}$ CMOS ($\Delta W = \Delta S = 0.28\ \mu\text{m}$) and $L = 72.2\ \mu\text{m}$ with $k = 1/2$, $n \le 7$ (minimum chord factor $(1/2)^7 = 1/128$). Total capacitance is approximated from minimal chord count $N$ and corner count $N_f$ as:
   $$C_{\text{total}} \cong N_p \cdot C_{pp,u} + N_f \cdot C_{ff,u}, \quad N_p = N + (N - N_f)$$
   where $C_{pp,u}$ is the unit parallel-plate/chord capacitance and $C_{ff,u}$ is the unit corner capacitance.

## Experimental setup

- **Technology & layout:** UMC 0.18-$\mu\text{m}$ CMOS technology; minimum metal width and spacing $\Delta W = \Delta S = 0.28\ \mu\text{m}$; fixed device area $(72.2\ \mu\text{m})^2 = 5212.84\ \mu\text{m}^2$.
- **Algorithm configuration:** CAD program executing 1 initial iteration + 6 partial $(1/2)$-iterations + 3 vacant iterations ($n=7$ total), yielding $N = 15936$ chords, $N_f = 6554$ corners, and total plate length $N \cdot \Delta W = 4462.08\ \mu\text{m}$.
- **Baseline:** Traditional outward fractal [19] with $k = 1/8$, $h = 3/8$, $m = 24$, $n = 2$ ($N = 2304$, $N_f = 2000$, area $(109.4\ \mu\text{m})^2$).
- **EM simulation:** Keysight EM simulator (`http://www.keysight.com`) comparing traditional vs. proposed patterns.
- **Silicon measurement:** Ground-signal-ground (GSG) pad test structure measured via vector network analyzer and probe station; pad parasitics removed via S-parameter de-embedding [21]; capacitance extracted via $C = \text{Im}(-Y_{21}) / (2\pi \cdot \text{freq})$ [20] and fitted to a series $L$–$C$–$R$ equivalent circuit.

## Results summary

- **Area and capacitance vs. traditional fractal (EM simulation):** The proposed chord-fractal occupies $((72.2)/(109.4))^2 \times 100\% = 43.53\%$ of the traditional fractal's bounding-box area while achieving $C_{\text{sim}} = 0.58\ \text{pF}$ vs. $0.103\ \text{pF}$—a $5.63\times$ increase in capacitance (and $\sim 12.9\times$ higher capacitance density per unit bounding-box area).
- **Silicon measurement:** Measured capacitance is $C_{\text{mea}} = 0.63\ \text{pF}$ at $0.1\ \text{GHz}$ ($7.94\%$ difference vs. $0.58\ \text{pF}$ EM simulation), with maximum quality factor $Q_{\max} = 138$ at $0.1\ \text{GHz}$.
- **Equivalent circuit:** Fitted series RLC parameters are $L = 0.15\ \text{nH}$, $C = 0.63\ \text{pF}$, and $R = 16\ \Omega$, matching measurement within $4.7\%$ across frequency (self-resonance near $\sim 16.4\ \text{GHz}$ in Fig. 9). The $16\ \Omega$ series resistance and $0.15\ \text{nH}$ inductance arise from the long $4462.08\ \mu\text{m}$ minimum-width ($0.28\ \mu\text{m}$) fractal trace.

## Contributions

- Proposed an area-saving chord-fractal layout generation algorithm using partial $(1/2)$-iterations and various (nonuniform + vacant-area) initiators to keep the device bounding box strictly fixed.
- Derived analytical expressions for bounding-box area expansion in traditional outward fractals (Eqs. (1)–(3)) and a chord/corner-based total capacitance approximation (Eq. (4)).
- Automated CAD generation of a 7th-iteration chord-fractal capacitor in UMC 0.18-$\mu\text{m}$ CMOS ($\Delta W = \Delta S = 0.28\ \mu\text{m}$, $(72.2\ \mu\text{m})^2$).
- Fabricated and characterized the test chip, demonstrating $C_{\text{mea}} = 0.63\ \text{pF}$, $Q_{\max} = 138$ at $0.1\ \text{GHz}$, and a $5.63\times$ simulated capacitance improvement in $43.53\%$ of the traditional fractal area.

## Innovations

- **Fixed-boundary inner chord iteration:** Replaces outward side-based fractal expansion (which radiates "octopus legs" and wastes bounding-box area) with inward chord-splitting inside a fixed square.
- **Nonuniform and vacant-area initiators:** Introduces asymmetric multi-scale initiators ($L/2, L/4$) and four specialized vacant-box initiators to harvest otherwise unused interior silicon area.
- **Analysis:** Shifting from uniform outward $k$-iteration to partial inner $(1/2)$-iteration decouples capacitance density scaling from bounding-box growth, making fractal capacitors compatible with rectangular standard-cell/macro floorplanning.

## Limitations and future work

- **High parasitic series resistance and inductance:** Because the fractal uses minimum metal width ($\Delta W = 0.28\ \mu\text{m}$) over a total plate length of $4462.08\ \mu\text{m}$, the extracted series resistance ($R = 16\ \Omega$) and inductance ($L = 0.15\ \text{nH}$) are relatively high, causing $Q$ to roll off rapidly above $1\ \text{GHz}$ (Fig. 9).
- **Single-layer / unspecified metal stack comparison:** The paper evaluates a single fabricated test device without reporting multi-layer stacking, MIM/MOM commercial PDK capacitor baselines, or process-variation/mismatch statistics.
- **Heuristic initiator selection:** Vacant-area initiators (Fig. 5) are custom-crafted for the remaining pockets rather than derived from a generalizable optimization formulation.

## Research opportunity

- **Gap from prior art:** Traditional outward fractal capacitors [19] wasted bounding-box area, while standard interdigitated/finger MOM capacitors [13], [14] lack automated multi-scale corner/fringe harvesting.
- **Gap from this paper:** The paper benchmarks only against a 1998 outward fractal [19] (not against modern multi-layer MOM finger capacitors or Hilbert/Peano space-filling curves), reports only single-die measurements in 0.18-$\mu\text{m}$ CMOS, and exhibits $R = 16\ \Omega$ series resistance that limits high-GHz $Q$.
- **Concrete opportunities:**
  - *Analysis:* Extend the chord-fractal algorithm to **multi-layer stacked/interleaved metal** (e.g., M1–M6 with via arrays) to boost vertical + lateral capacitance density and reduce series resistance $R$ by paralleling metal layers.
  - *Analysis:* Formulate a **resistance-aware chord-fractal optimization** that trades off minimum-width $\Delta W$ trunks vs. wider main feed spines to improve $Q$ at GHz frequencies while preserving $N$ and $N_f$.
  - *Analysis:* Benchmark the chord-fractal against **standard PDK finger MOM** and **Hilbert/Peano** capacitors in the same technology node (and in advanced FinFET/nanometer nodes where minimum-pitch rules differ) including mismatch ($\sigma_{\Delta C / C}$) characterization.
  - *Analysis:* Open-source a parameterized GDSII generator implementing the nonuniform + vacant-initiator rules with automated DRC/LVS verification.

## Pros and cons

### Pros

- Solves a real physical-design pain point of [19] by locking the bounding box to a fixed rectangle ($43.53\%$ area vs. traditional fractal) while increasing simulated capacitance by $5.63\times$.
- Backed by fabricated silicon in UMC 0.18-$\mu\text{m}$ CMOS with GSG de-embedded S-parameter measurements ($C_{\text{mea}} = 0.63\ \text{pF}$, $Q_{\max} = 138$ at $0.1\ \text{GHz}$) and close agreement with EM simulation ($7.94\%$) and RLC modeling ($4.7\%$).
- Clear geometric exposition of initiator construction, partial $(1/2)$-iteration, and vacant-area filling.

### Cons

- **Analysis:** Benchmarking only against a single traditional outward fractal ($k=1/8, n=2$) omits comparison with standard interdigitated/finger MOM capacitors, making it hard to assess absolute density competitiveness against commercial PDK passives.
- **Analysis:** High series resistance ($R = 16\ \Omega$) from the $4462.08\ \mu\text{m}$ minimum-width trace limits high-frequency $Q$ (dropping below $\sim 10$ above $2\ \text{GHz}$ in Fig. 9), restricting RF/mmWave utility without wider feedlines or multi-layer paralleling.
- **Analysis:** Paper omits details on which metal layer(s) were used, substrate-loss modeling ($C_{\text{sub}}, R_{\text{sub}}$), and die-to-die variation; also contains minor typographical/notation slips (e.g., caption of Fig. 6 writes `72.2 μm^2` instead of `(72.2 μm)^2`, and Conclusion writes `72.2^2 μm^2`).

## Benchmarks and tables

### Table I: Summary Table of Traditional and the Proposed Fractal Patterns

Source page 4.  
Note: `capture_tables.py` clipped [table_i.png](./tables/table_i.png) at `y = 236 pt`, capturing only the top 4 rows; the full 11-row table below is transcribed directly from [page04_render.png](./audit_pages/page04_render.png).

| Parameter | Traditional [19] | Proposed |
|---|---|---|
| Pattern | Outward radial fractal | Fixed-box chord-fractal |
| Shape | Large radial octopus | Fixed rectangular |
| Element | Side / Outside | Chord / Inside |
| Type | Iteration | Partial iteration |
| Iteration factor | $k = (1/8)$ | Partial $k = (1/2)$ |
| Initiators | Single | Various |
| Number of iteration | $n = 2$ | $n = 7$ |
| Chord number, $N$ | 2304 | 15936 |
| Corner number, $N_f$ | 2000 | 6554 |
| Device area in silicon chip | $(109.4\ \mu\text{m})^2$ | $(72.2\ \mu\text{m})^2$ |
| Simulation capacitance, $C_{\text{sim}}$ | $0.103\ \text{pF}$ | $0.58\ \text{pF}$ |

## Figures

### Figure 1: (a) Unit cell of fractal pattern. (b) Fractal initiator and corresponding parameter (L, k, h, and m). (c) Step 1 of pattern generation. (d) First iteration of fractal pattern.

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Illustrates traditional outward fractal generation on a square unit cell ($k=1/4, h=1/4, m=8$), showing how one iteration doubles perimeter while expanding the bounding box by $(3/2)^2 = 9/4$ and leaving unused corner area.*

### Figure 2: (a) Two capacitor plates as a unit cell. (b) Pattern after first k-iteration. (c) Pattern after second k-iteration.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Extends the traditional fractal unit cell to four-quadrant positive/negative capacitor plates and shows bounding-box expansion $(1+h)\cdot L$ and $(1+h+h^2)\cdot L$ after one and two iterations.*

### Figure 3: (a) Initiator of a traditional pattern. (b) First iteration of pattern. (c) Second iteration of pattern.

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Shows the $k=1/8, h=3/8, m=24$ traditional outward fractal baseline whose "octopus-leg" protrusions expand the bounding box to $(97/64)^2$ times the original area after two iterations.*

### Figure 4: (a) Nonuniform initiator used in the proposed algorithm. (b) Unit capacitor cell. (c) Pattern in initial iteration. (d) First partial (1/2)-iteration; replace arrow lines (1, 2) by master initiator in (c). (e) Replace arrow line (3) using master initiator in (d). (f) Final pattern after three iterations. (g) Vacant box after third (1/2)-iteration. (h) Specified initiator in vacant box. (i) Replacement of vacant box by specified initiator. (j) Final pattern obtained using various initiators.

![Figure 4](./figures/figure_04.png)

*Page 3. Interpretation: Step-by-step construction of the proposed chord-fractal capacitor inside a fixed square using a nonuniform $m=12$ initiator, partial $(1/2)$-iterations, and vacant-box filling.*

### Figure 5: Vacant initiators used in the vacant area to increase capacitance.

![Figure 5](./figures/figure_05.png)

*Page 4. Interpretation: Depicts the four specialized vacant-area initiators inserted into remaining interior pockets to maximize lateral capacitance within the fixed bounding box.*

### Figure 6: Final pattern after seventh iteration. Device area (=72.2 μm²) is fixed in this algorithm.

![Figure 6](./figures/figure_06.png)

*Page 4. Interpretation: Shows the complete 7th-iteration chord-fractal layout ($N=15936$ chords, $N_f=6554$ corners) confined to a $(72.2\ \mu\text{m})^2$ square (caption notes `72.2 μm²` meaning $(72.2\ \mu\text{m})^2$).*

### Figure 7: Minimal chord capacitance (Cpp,u) and the corner capacitance (Cff,u).

![Figure 7](./figures/figure_07.png)

*Page 4. Interpretation: Defines the unit parallel-plate/chord capacitance $C_{pp,u}$ across spacing $\Delta S$ and corner fringing capacitance $C_{ff,u}$ used in Eq. (4).*

### Figure 8: Photograph of the manufactured chip, the enlargement shows the device.

![Figure 8](./figures/figure_08.png)

*Page 4. Interpretation: Die micrograph of the UMC 0.18-$\mu\text{m}$ CMOS test chip showing the GSG probe pads and an enlarged view of the $(72.2\ \mu\text{m})^2$ chord-fractal DUT.*

### Figure 9: Measurement and simulation capacitances and Q values of the proposed fractal pattern. Inset: equivalent circuit and extracted model parameters.

![Figure 9](./figures/figure_09.png)

*Page 5. Interpretation: Plots measured vs. modeled capacitance ($0.63\ \text{pF}$ at $0.1\ \text{GHz}$) and quality factor ($Q_{\max} = 138$ at $0.1\ \text{GHz}$) from $0.1$ to $16.5\ \text{GHz}$, with inset series RLC model ($L=0.15\ \text{nH}$, $C=0.63\ \text{pF}$, $R=16\ \Omega$).*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported (custom CAD program mentioned, not released) |
| Data | Not reported |
| Supplement | Not reported |

## References

1. Y. Rao, Y. Wang, Y. Zou, and C. Li, "A new algorithm of geometric fractal in dynamic geometry," in *Proc. 4th Int. Conf. Digital Home*, Nov. 2012, pp. 13–17.
2. S. Xu, J. Yang, Y. Wang, H. Liu, and J. Gao, "Application of fractal art for the package decoration design," in *Proc. Int. Comput.-Aided Ind. Design Conceptual Design*, Nov. 2009, pp. 705–709.
3. J. Kim and R. Harjani, "An ISM band CMOS integrated wireless telemetry transceiver (in a 0.18 $\mu$m copper CMOS process)," in *Proc. IEEE VTS 53rd Veh. Technol. Conf.*, vol. 4, 2001, pp. 2813–2817.
4. C. A. Chang, C.-C. Cheng, and J. A. Yeh, "Analysis and modeling of liquid-crystal tunable capacitors," *IEEE Trans. Electron Devices*, vol. 53, no. 7, pp. 1675–1682, Jul. 2006.
5. J. A. Yeh, C. A. Chang, C.-C. Cheng, J.-Y. Huang, and S. S. H. Hsu, "Microwave characteristics of liquid-crystal tunable capacitors," *IEEE Electron Device Lett.*, vol. 26, no. 7, pp. 451–453, Jul. 2005.
6. T. Kikkawa, K. Kimoto, and S. Watanabe, "Ultrawideband characteristics of fractal dipole antennas integrated on Si for ULSI wireless interconnects," *IEEE Electron Device Lett.*, vol. 26, no. 10, pp. 767–769, Oct. 2005.
7. A. B. Shaalan, "Design of fractal quadratic Koch antenna," in *Proc. 7th Int. Multi-Conf. Syst. Signals Devices*, Jun. 2010, pp. 1–4.
8. S. F. Jilani, H. Ur-Rahman, and M. N. Iqbal, "Novel star-shaped fractal design of rectangular patch antenna for improved gain and bandwidth," in *Proc. IEEE Antennas Propag. Soc. Int. Symp.*, Jul. 2013, pp. 1486–1487.
9. A. J. Mulholland, J. W. Mackersie, R. L. O'Leary, A. Gachagan, A. J. Walker, and N. Ramadas, "The use of fractal geometry in the design of piezoelectric ultrasonic transducers," in *Proc. IEEE Int. Ultrason. Symp.*, Oct. 2011, pp. 1559–1562.
10. C. Panchal and J.-W. Lu, "High frequency planar transformer (HFPT) for universal contact-less battery charging platform," *IEEE Trans. Magn.*, vol. 47, no. 10, pp. 2764–2767, Oct. 2011.
11. H.-M. Hsu and C.-T. Chien, "Multiple turn ratios of on-chip transformer with four intertwining coils," *IEEE Trans. Electron Devices*, vol. 61, no. 1, pp. 44–47, Jan. 2014.
12. T. E. Kolding, "A study of layout strategies for lowering RF CMOS device tolerances," in *Proc. Eur. Microw. Conf.*, vol. 2, Oct. 1999, pp. 209–212.
13. R. Aparicio and A. Hajimiri, "Capacity limits and matching properties of integrated capacitors," *IEEE J. Solid-State Circuits*, vol. 37, no. 3, pp. 384–393, Mar. 2002.
14. T. Sowlati, V. Vathulya, and D. Leenaerts, "High density capacitance structures in submicron CMOS for low power RF applications," *Int. Symp. Low Power Electron. Design*, Aug. 2001, pp. 243–246.
15. N. Jagatheesh, P. Muthukumaran, and S. N. A. Prince, "Design and implementation of hybrid ring coupler for 800 MHz–1200 MHz," in *Proc. Int. Conf. Adv. Commun. Control Comput. Technol.*, May 2014, pp. 60–63.
16. H. X. Xu, G. M. Wang, and Q. Peng, "A composite right/left handed transmission line using fractal-shaped dentiform capacitor and meandered-line short-circuited stub inductor," in *Proc. Int. Symp. Microw. Antenna, Propag., EMC Technol. Wireless Commun.*, 2011, pp. 278–281.
17. M. Esa, D. Thayaparan, M. S. Abdullah, N. N. N. A. Malik, and N. A. Murad, "Miniaturized microwave modified Koch fractal hairpin filter with harmonic suppression," in *Proc. IEEE Asia-Pacific Conf. Appl. Electromagn.*, Nov. 2010, pp. 1–4.
18. A. M. Elshurafa, P. H. Ho, A. G. Radwan, M. H. Ouda, and K. N. Salama, "Low-voltage puzzle-like fractal microelectromechanical system variable capacitor suppressing pull-in," *IET Micro Nano Lett.*, vol. 7, no. 9, pp. 965–969, Sep. 2012.
19. H. Samavati, A. Hajimiri, A. R. Shahani, G. N. Nasserbakht, and T. H. Lee, "Fractal capacitors," *IEEE J. Solid-State Circuits*, vol. 33, no. 12, pp. 2035–2041, Dec. 1998.
20. C. A. Chang, C.-C. Cheng, J.-Y. Huang, and J. A. Yeh, "Analysis and modeling of liquid-crystal tunable capacitors," *IEEE Trans. Electron Devices*, vol. 53, no. 7, pp. 1675–1682, 2006.
21. H.-M. Hsu, J.-H. Huang, T.-H. Peng, and N.-C. Liu, "Design of coil length of on-chip transformer with high turn ratio and high coupling performance," *IEEE Trans. Electron Devices*, vol. 59, no. 11, pp. 3061–3068, Nov. 2012.

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (5 pages, 9 figure captions, 1 table caption).
- Pass 1: initial draft (UTF-8).

### Pass 2 audit log:

- Page 1: Verified bibliographic metadata (IEEE TED Vol. 63, No. 12, Dec. 2016, pp. 4642–4646, DOI `10.1109/TED.2016.2615866`), authors Chun-Tsai Chien and Heng-Ming Hsu, National Chung-Hsing University affiliation, abstract, Section I, start of Section II, and Fig. 1 caption.
- Page 2: Verified Eq. (1)–(3), traditional fractal example ($k=1/8, h=3/8, m=24$, $(97/64)^2$ area), Figs. 2 and 3 captions, and chord-fractal algorithm narrative (initial chord, partial $(1/2)$-iterations, $n=7$ total with 1 initial + 6 partial + 3 vacant iterations).
- Page 3: Verified Fig. 4(a)–(j) complete caption, design-rule stopping criterion $\Delta W = \Delta S = 0.28\ \mu\text{m}$, $L = 72.2\ \mu\text{m}$, $N = 15936$, $N_f = 6554$, Eq. (4) for $C_{\text{total}}$, and $43.53\%$ area ratio / $5.63\times$ capacitance ratio.
- Page 4: Verified Figs. 5, 6, 7, 8 captions, Table I ("Summary Table of Traditional and the Proposed Fractal Patterns", all 11 rows), Section III setup (UMC 0.18-$\mu\text{m}$ CMOS, GSG pads, $Y_{21}$ extraction, $N \cdot \Delta W = 4462.08\ \mu\text{m}$, $L = 0.15\ \text{nH}$, $R = 16\ \Omega$, $C_{\text{mea}} = 0.63\ \text{pF}$ at $0.1\ \text{GHz}$).
- Page 5: Verified Fig. 9 caption and plot values ($Q_{\max} = 138$ at $0.1\ \text{GHz}$, $4.7\%$ model error, $C_{\text{sim}} = 0.58\ \text{pF}$ vs. $0.103\ \text{pF}$, $7.94\%$ sim-to-meas error), Section IV Conclusion, and all 21 references [1]–[21].

### Pass 3 accuracy audit:

- Verified: All author names, affiliations, DOI (`10.1109/TED.2016.2615866`), Eqs. (1)–(4), Table I 11-row values against `audit_pages/page04_render.png`, and all 9 figure captions and visual PNG pairings against `audit_pages/page01_render.png`–`page05_render.png`.
- Corrected: Transcribed full 11-row Table I from `audit_pages/page04_render.png` because `tables/table_i.png` and `tables/table_i.md` from `capture_tables.py` were clipped at `y = 236 pt`; noted `72.2 μm²` typo in Fig. 6 caption vs. $(72.2\ \mu\text{m})^2$ actual area.

### Pass 3: Figure selection

Reviewed `figures/candidates/` for all 9 figures against `audit_pages/page01_render.png`–`page05_render.png` and updated via `select_figure.py`:

- Fig. 1: `c_column_raster` — clean crop of (a)–(d) without paper title text bleed present in `a_column_vector`.
- Fig. 2: `a_column_vector` — preserves $(1+h)\cdot L$ and $(1+h+h^2)\cdot L$ dimension labels and `(c)` panel (clipped in `c_column_raster`).
- Fig. 3: `c_column_raster` — clean crop of (a)–(c) without bleed.
- Fig. 4: `b_full_width_vector` — includes all panels (a)–(j) (`d_full_width_raster` omits (g)–(j)).
- Fig. 5: `c_column_raster` — clean crop of all four vacant initiators without running header bleed.
- Fig. 6: `c_column_raster` — complete 7th-iteration layout without right-border clip.
- Fig. 7: `c_column_raster` — tight clean crop of $C_{pp,u}$ and $C_{ff,u}$ unit cell.
- Fig. 8: `z_manual` — `manual_clip` rendered via `render_pdf_clip.py` (`311 387 564 498`, page 4) to exclude Table I above Fig. 8.
- Fig. 9: `c_column_raster` — complete plot including right y-axis `Q Value` label (clipped in `a_column_vector`).

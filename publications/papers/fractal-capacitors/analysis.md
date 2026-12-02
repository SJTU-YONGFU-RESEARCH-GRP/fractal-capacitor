# Fractal Capacitors

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | Hirad Samavati, Ali Hajimiri, Arvin R. Shahani, Gitty N. Nasserbakht, and Thomas H. Lee |
| Affiliations | H. Samavati, A. R. Shahani, T. H. Lee: Stanford University, Stanford, CA 94305-4070 USA; A. Hajimiri: Stanford University (now California Institute of Technology, Pasadena, CA 91125 USA); G. N. Nasserbakht: Texas Instruments, Dallas, TX 75265 USA (now Proxim, Mountain View, CA 94043 USA) |
| Venue | IEEE Journal of Solid-State Circuits |
| Venue type | journal |
| Year | 1998 |
| Volume / issue / pages | Vol. 33, No. 12, December 1998, pp. 2035–2041 |
| Paper DOI | Not printed on PDF (Publisher Item Identifier: S 0018-9200(98)08864-7) |
| arXiv | N/A |
| URL | https://ieeexplore.ieee.org/ (IEEE Xplore, 0018-9200/98) |
| Keywords | Fractal capacitors, lateral flux, metal-to-metal capacitors, capacitance density, bottom-plate parasitic, layout generator |
| Open access | No (IEEE copyrighted) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- Introduces linear metal-to-metal capacitors using quasi-fractal geometries and cross-connected metal layers to exploit lateral fringing electric fields in standard digital CMOS processes without extra masks.
- Derives perimeter scaling as a function of fractal dimension $D$, area $A$, and lithography resolution $l$, showing that capacitance density increases with process scaling as lateral spacing $s$ shrinks while metal thickness $t$ and vertical oxide spacing $t_{\text{ox}}$ remain nearly constant.
- Reduces bottom-plate parasitic capacitance both by shrinking die area and by terminating field lines on adjacent plates rather than the substrate.
- Implements an interactive CAD tool (LGFC) that generates custom fractal layouts and 3-D field-solver inputs (e.g., Maxwell) from a technology file and fractal library.
- Demonstrates a 5-metal-layer prototype (four cross-coupled body layers + fifth routing layer) with 0.6-$\mu$m lateral spacing and 24,000-$\mu$m$^2$ area, achieving 5.5-pF mean capacitance (2.3$\times$ boost over parallel-plate), 0.3-pF bottom-plate parasitic, $f_{\text{res}} = 3.7\text{ GHz}$, $Q \approx 23$ at 1 GHz, and $<0.2\%$ central-site wafer matching ($\sigma_{\text{central}} = 9.4\text{ fF}$).

## Problem statement

Conventional linear metal-to-metal and metal-to-poly parallel-plate capacitors suffer from low capacitance density because interlevel oxide thickness $t_{\text{ox}}$ is relatively large and scales slowly with CMOS technology generations. Alternative high-density integrated capacitors either exhibit strong nonlinearity, low breakdown voltage, dc bias dependence, and high temperature/process sensitivity (gate and junction capacitors) or require additional masks and process steps not available in standard digital CMOS processes (double-poly and MIM capacitors).

## Motivation

As CMOS technologies scale, lateral metal spacing $s$ shrinks rapidly while metal thickness $t$ and vertical oxide spacing $t_{\text{ox}}$ remain relatively constant, causing the aspect ratio $t/s$ to rise (Fig. 3). Exploiting lateral electric flux between same-layer metal edges turns process scaling from a liability into an asset for linear passive capacitors, while simultaneously reducing bottom-plate parasitic capacitance and improving matching by shifting matching sensitivity from oxide thickness variation to tighter lithographic control.

## Prior art

- **Gate and junction capacitors:** High capacitance density, but nonlinear, dc-bias-dependent, low breakdown voltage (thin gate oxide), medium/poor $Q$, and large temperature/process sensitivity.
- **Double-poly and MIM thin-insulator capacitors [1]:** Linear with high $Q$, but require extra masks and process steps, increasing cost and excluding them from standard digital processes.
- **Cross-connected lateral-flux / interdigitated capacitors [2], [7]:** Break plates into cross-connected sections to exploit lateral flux, but interdigitated fingers carry current in the same direction (high parasitic series inductance), accumulate electrostatic energy less efficiently than rough fractal edges (15% lower capacitance than a $D=1.63$ fractal of equal area and perimeter), and are more vulnerable to etching nonuniformity.
- **Woven metal-1/metal-2 structure:** Orthogonal metal-1 and metal-2 lines reduce series inductance and via resistance compared to interdigitated capacitors, but achieve lower capacitance density at the same pitch due to smaller vertical-field contribution.

## Category of work

Primary: `circuit-design`  
Secondary: `circuit-theory`  
Note: Fractal lateral-flux MOM capacitor geometry, perimeter/dimension scaling theory, LGFC CAD layout generator, and 8-inch wafer silicon characterization.

## Method / approach

The capacitor replaces straight parallel-plate edges with a quasi-fractal border (e.g., Koch islands) across one or multiple cross-connected metal layers, terminated at the minimum lithographic feature size $l$.

1. **Fractal construction and dimension:** Starting from an $M$-sided initiator of area $A$ and initial perimeter $P_0 = k\sqrt{A}$ ($k=4$ for a square, $k=2\sqrt[4]{27}$ for an equilateral triangle), each segment is recursively replaced $n$ times by an $N$-segment generator of segment ratio $r$. The fractal dimension $D \in (1, 2)$ is:
$$D = \frac{\log(N)}{\log(1/r)}$$
2. **Perimeter and resolution scaling:** After $n$ iterations, the total perimeter and minimum feature size $l$ are:
$$P = k\sqrt{A} \cdot (Nr)^n, \qquad l = \frac{k\sqrt{A}}{M} \cdot r^n$$
Eliminating $n$ yields the practical perimeter bound as a function of area $A$ and lithography resolution $l$:
$$P = \frac{k^D}{M^{D-1}} \cdot \frac{(\sqrt{A})^D}{l^{D-1}}$$
3. **Electromagnetic and layout properties:**
   - Higher $D$ increases perimeter per unit area and capacitance boost factor, while lower $D$ trades density for shorter thin-metal segments and lower series resistance $r_s$.
   - Pseudorandom current directions in fractal branches reduce effective series inductance $L_s$ relative to parallel-finger interdigitated layouts.
   - Lateral-flux field lines from bottom metal layers terminate on adjacent plates rather than the substrate, converting bottom-plate parasitic capacitance into useful plate-to-plate capacitance.
4. **CAD Automation (LGFC):** The Layout Generator for Fractal Capacitors accepts a technology design-rule file, a fractal family library, and user parameters (target area, final shape) to output GDS-style layout, a report, and 3-D field-solver input files (e.g., Maxwell [8]) for $C$, $L_s$, and $r_s$ extraction.

## Experimental setup

- **Simulation:** First-order 3-D electromagnetic field-solver simulations comparing two fractal families ($D=1.63$ and $D=1.80$) over lateral spacing $0.1\text{–}10\ \mu\text{m}$ with fixed vertical spacing $0.8\ \mu\text{m}$, metal thickness $0.8\ \mu\text{m}$, and area $24{,}000\ \mu\text{m}^2$; also an equal-area, equal-perimeter comparison between a $D=1.63$ fractal and an interdigitated capacitor.
- **Prototype silicon:** Fabricated in a five-metal-layer process with $0.6\text{-}\mu\text{m}$ lateral metal spacing, $0.8\text{-}\mu\text{m}$ vertical spacing, $0.8\text{-}\mu\text{m}$ metal thickness, and $24{,}000\text{-}\mu\text{m}^2$ total area using a Koch-island geometry (chosen for aesthetics despite wasted side area). Four cross-coupled metal layers form the capacitor body; metal-5 is used solely for terminal connections.
- **Characterization:** High-frequency two-port $Y$-parameter measurements using Cascade probes (measuring $Y_{12}$ and $Y_{11}$ from $0.1$ to $10\text{ GHz}$), fitted to a symmetric $\pi$-type RLC lumped model ($C$, $C_b$, $L_s$, $r_s$). Wafer-level matching measured across 15+ sites on an 8-inch wafer ($\ge 22\text{ mm}$ site spacing), including 5 central sites within a $60 \times 60\text{ mm}^2$ region.

## Results summary

- **Capacitance density and boost:** Field-solver predicted $5.4\text{ pF}$; measured mean capacitance is $5.5\text{ pF}$ across the wafer, representing a **2.3$\times$** density boost over a standard parallel-plate capacitor of the same area ($24{,}000\ \mu\text{m}^2$). Simulations project $>10\times$ boost at $0.1\text{–}0.15\ \mu\text{m}$ lateral spacing for $D=1.80$.
- **High-frequency RLC model (Fig. 15):** Best-fit parameters give $C = 5.5\text{ pF}$, bottom-plate parasitic $C_b = 0.3\text{ pF}$ (extracted from $Y_{11} - Y_{12}$, only ~5.5% of $C$), $L_s = 0.34\text{ nH}$, $r_s = 1.3\ \Omega$, self-resonant frequency $f_{\text{res}} = 3.7\text{ GHz}$, and $Q \approx 23$ at $1\text{ GHz}$.
- **Parasitic attribution:** Connecting stubs account for $0.3\text{ nH}$ (90% of $L_s$), and vias + connecting stubs account for ~80% of $r_s$, indicating much higher intrinsic $f_{\text{res}}$ and $Q$ with optimized via/stub layout.
- **Fractal vs. interdigitated (simulated):** At identical area and perimeter ($D=1.63$ fractal), the interdigitated capacitor has 15% lower capacitance.
- **Wafer matching:** Across the full 8-inch wafer, $m = 5.5\text{ pF}$ with $\sigma = 83\text{ fF}$ ($1.5\%$). Across the 5 central sites ($60 \times 60\text{ mm}^2$), $C \approx 5.4\text{ pF}$ with $\sigma_{\text{central}} = 9.4\text{ fF}$ ($<0.2\%$), with outer-wafer drift attributed to systematic oxide-thickness variation.

## Contributions

- Introduces a linear metal-to-metal capacitor topology using fractal geometries and cross-connected metal layers to harness lateral electric flux in standard digital CMOS processes.
- Derives the analytical relationship between fractal dimension $D$, area $A$, minimum lithographic feature size $l$, and total perimeter $P$.
- Demonstrates reduced bottom-plate parasitic capacitance and improved wafer-level matching by shifting sensitivity from vertical oxide thickness to lateral lithography.
- Develops LGFC, an automated CAD layout generator and field-solver interface for custom fractal capacitors.
- Fabricates and characterizes a 0.6-$\mu$m prototype achieving 2.3$\times$ capacitance density boost, $Q \approx 23$ at 1 GHz, $f_{\text{res}} = 3.7\text{ GHz}$, and $<0.2\%$ central-site matching.

## Innovations

- **Perimeter-boosting quasi-fractals for MOM capacitors:** Replaces regular parallel fingers with high-dimension fractal borders ($D=1.63\text{–}1.80$) to maximize fringing perimeter per unit area while randomizing current paths to suppress series inductance.
- **Analysis:** Compared to Akcasu's [2] cross-connected parallel plates and interdigitated combs [7], the fractal border provides a continuous design knob ($D$) to trade capacitance density against series resistance and achieves 15% higher capacitance at equal perimeter due to rough-edge field concentration.
- **Analysis:** Shifting the dominant capacitance contribution from $t_{\text{ox}}$ to lateral spacing $s$ converts CMOS interconnect scaling from a density penalty into a monotonic capacitance-density gain.

## Limitations and future work

- Lithography resolution $l$ bounds the maximum practical recursion depth $n$ and total perimeter $P$.
- The fabricated Koch-island prototype wastes area on the outer sides and requires a fifth metal layer solely for terminal routing (though square-shaped fractals like Fig. 6 avoid this).
- Measured $L_s$ (90% from connecting stubs) and $r_s$ (80% from vias and stubs) are dominated by test-structure parasitics, requiring careful via placement to realize full intrinsic $Q$ and $f_{\text{res}}$.
- Ratio matching in precision analog circuits still requires using multiple copies of a unit cell.

## Research opportunity

- **Gap from prior art:** Prior lateral-flux structures [2], [7] used uniform interdigitated fingers, which suffer from aligned-current parasitic inductance, lower edge-energy efficiency, and higher etch-nonuniformity sensitivity.
- **Gap from this paper:** The prototype used a single aesthetically chosen Koch-island ($D=1.63$) with unoptimized via/stub parasitics and no quantitative comparison against a woven or unit-cell-arrayed fractal on the same wafer.
- **Analysis:** Extending LGFC to optimize via placement and multi-layer vertical/lateral cross-connections (e.g., combining fractal borders with woven vertical shielding) could simultaneously maximize $Q$ and density in nanometer FinFET/GAA nodes.
- **Analysis:** Investigating compact unit-cell fractal tiles (like Fig. 6) in differential or capacitive-DAC arrays would quantify whether pseudorandom fractal edges improve DNL/INL matching over standard MOM finger arrays under modern CMP and lithographic etch biases.
- **Analysis:** Automating surrogate/analytical capacitance and $r_s$ models inside LGFC would remove the slow 3-D field-solver bottleneck for large capacitor arrays.

## Pros and cons

### Pros

- Directly compatible with standard digital CMOS processes without extra MIM or double-poly masks, while preserving metal-to-metal linearity and low temperature coefficient.
- Strong theoretical and experimental validation: analytical scaling equations, 3-D EM field-solver sweeps, custom CAD generator (LGFC), and 8-inch wafer S-parameter/matching measurements.
- Quantifies both density boost (2.3$\times$ at $0.6\ \mu\text{m}$) and bottom-plate parasitic reduction ($C_b / C \approx 5.5\%$).

### Cons

- Analysis: Prototype Koch-island geometry wastes bounding-box area and consumed an extra metal layer (M5) just for terminal access, making the raw 2.3$\times$ area comparison optimistic if bounding-box area is counted.
- Analysis: No silicon measurement of an interdigitated or woven control structure on the same die/wafer; the 15% advantage over interdigitated capacitors is simulation-only.
- Analysis: Stub and via parasitics dominated 80–90% of measured $r_s$ and $L_s$, leaving the intrinsic $Q$ and $f_{\text{res}}$ of the fractal core unmeasured.

## Benchmarks and tables

No formal `TABLE` captions appear in the paper. Key prototype and simulation metrics reported in Section VI and Fig. 15 are summarized below for reference:

| Metric | Value | Source |
|--------|-------|--------|
| Lateral metal spacing ($s$) | $0.6\ \mu\text{m}$ | Sec. VI (p. 2039) |
| Vertical spacing ($t_{\text{ox}}$) / Metal thickness ($t$) | $0.8\ \mu\text{m}$ / $0.8\ \mu\text{m}$ | Sec. VI (p. 2039) |
| Prototype area ($A$) | $24{,}000\ \mu\text{m}^2$ | Sec. VI (p. 2039) |
| Simulated / Measured mean capacitance ($C$) | $5.4\text{ pF}$ / $5.5\text{ pF}$ | Sec. VI, Fig. 15 (p. 2040) |
| Capacitance density boost vs. parallel-plate | $2.3\times$ | Sec. VI (p. 2040) |
| Bottom-plate parasitic capacitance ($C_b$) | $0.3\text{ pF}$ | Sec. VI, Fig. 15 (p. 2040) |
| Series inductance ($L_s$) | $0.34\text{ nH}$ (90% from stubs) | Sec. VI, Fig. 15 (p. 2040) |
| Series resistance ($r_s$) | $1.3\ \Omega$ (80% from vias/stubs) | Sec. VI, Fig. 15 (p. 2040) |
| Self-resonant frequency ($f_{\text{res}}$) | $3.7\text{ GHz}$ | Sec. VI, Fig. 14 (p. 2040) |
| Quality factor ($Q$ at 1 GHz) | $\approx 23$ | Sec. VI (p. 2040) |
| Wafer-wide std. dev. ($\sigma$, 8-in wafer) | $83\text{ fF}$ ($1.5\%$) | Sec. VI, Fig. 17 (p. 2040) |
| Central-site std. dev. ($\sigma_{\text{central}}$, $60\times 60\text{ mm}^2$) | $9.4\text{ fF}$ ($<0.2\%$) | Sec. VI, Fig. 17 (p. 2040) |

## Figures

### Figure 1: Effect of scaling on lateral flux capacitors (a) before scaling and (b) after scaling.

![Figure 1](./figures/figure_01.png)

*Page 2. Interpretation: Illustrates how shrinking lateral spacing $s$ while keeping metal thickness $t$ constant increases lateral electric flux density between adjacent same-layer conductors.*

### Figure 2: Vertical flux versus lateral flux. (a) A standard parallel-plate structure and (b) cross-connected metal layers.

![Figure 2](./figures/figure_02.png)

*Page 2. Interpretation: Shows how partitioning and cross-connecting stacked metal plates adds lateral fringing flux to vertical parallel-plate flux to increase total capacitance per unit area.*

### Figure 3: Ratio of metal thickness to horizontal metal spacing versus technology (channel length).

![Figure 3](./figures/figure_03.png)

*Page 2. Interpretation: Plots $t/s$ across CMOS technology nodes from $2.0\ \mu\text{m}$ down to $0.2\ \mu\text{m}$, showing an upward trend exceeding $1.5$ below $0.25\ \mu\text{m}$ that favors lateral-flux capacitors.*

### Figure 4: Construction of a Koch curve. (a) An initiator, (b) a generator, and (c) the first step of the process.

![Figure 4](./figures/figure_04.png)

*Page 2. Interpretation: Demonstrates one recursive step of replacing each side of an $M=4$ square initiator with an $N=8, r=1/4$ generator to increase perimeter at constant enclosed area.*

### Figure 5: A Koch island with $M = 4$, $N = 32$, and $r = 1/8$.

![Figure 5](./figures/figure_05.png)

*Page 3. Interpretation: Depicts a self-similar Koch island with fractal dimension $D = 1.667$, illustrating high perimeter-to-area complexity.*

### Figure 6: Three-dimensional representation of a fractal capacitor using a single metal layer.

![Figure 6](./figures/figure_06.png)

*Page 3. Interpretation: Visualizes a square-shaped single-layer fractal capacitor whose two terminals interlock along a fractal border without requiring an extra routing metal layer.*

### Figure 7: Reduction of the bottom-plate parasitic capacitance.

![Figure 7](./figures/figure_07.png)

*Page 4. Interpretation: Cross-section showing electric field lines from the bottom metal plates terminating on adjacent plates rather than the substrate, converting parasitic capacitance into useful plate-to-plate capacitance.*

### Figure 8: Fractal dimension of (a) is smaller than that of (b).

![Figure 8](./figures/figure_08.png)

*Page 4. Interpretation: Compares two fractal capacitor borders, illustrating how a higher fractal dimension in (b) packs greater periphery and capacitance density into the same area.*

### Figure 9: Boost factor versus lateral spacing.

![Figure 9](./figures/figure_09.png)

*Page 4. Interpretation: Simulated capacitance boost $C_{\text{total}}/C_{\text{parallel}}$ versus minimum horizontal spacing for $D=1.63$ and $D=1.80$ ($A=24{,}000\ \mu\text{m}^2$, $t=t_{\text{ox}}=0.8\ \mu\text{m}$), marking the fabricated $2.3\times$ point at $0.6\ \mu\text{m}$ and projecting $>15\times$ at $0.1\ \mu\text{m}$ for $D=1.80$.*

### Figure 10: An interdigitated capacitor.

![Figure 10](./figures/figure_10.png)

*Page 5. Interpretation: Shows a conventional interdigitated finger capacitor whose aligned parallel currents produce higher series inductance and 15% lower capacitance than an equal-area, equal-perimeter $D=1.63$ fractal.*

### Figure 11: A woven structure.

![Figure 11](./figures/figure_11.png)

*Page 5. Interpretation: Depicts an orthogonal Metal-1/Metal-2 woven capacitor with vias that lowers series inductance and via resistance compared to interdigitated fingers at the cost of lower capacitance density.*

### Figure 12: Overview of LGFC, the layout generator for fractal capacitors.

![Figure 12](./figures/figure_12.png)

*Page 5. Interpretation: Block diagram of the LGFC CAD flow taking a technology file, fractal library, and user input to produce layout, a report, and 3-D field-solver inputs for extracting $C$, $L_s$, and $r_s$.*

### Figure 13: Die micrograph of a prototype fractal capacitor.

![Figure 13](./figures/figure_13.png)

*Page 5. Interpretation: Optical die micrograph of the $24{,}000\text{-}\mu\text{m}^2$ Koch-island prototype fabricated with $0.6\text{-}\mu\text{m}$ lateral spacing across four cross-coupled body layers and a fifth terminal-routing layer.*

### Figure 14: Two-port network measurements.

![Figure 14](./figures/figure_14.png)

*Page 6. Interpretation: Log-log plot of measured $|Y_{12}|$ versus frequency ($0.1\text{–}10\text{ GHz}$) alongside the best-fit RLC model, showing a self-resonant frequency of $f_{\text{res}} = 3.7\text{ GHz}$.*

### Figure 15: Best fit parameters.

![Figure 15](./figures/figure_15.png)

*Page 6. Interpretation: Equivalent symmetric $\pi$-model extracted from two-port measurements with $C = 5.5\text{ pF}$, $C_b = 0.3\text{ pF}$, $L_s = 0.34\text{ nH}$, and $r_s = 1.3\ \Omega$.*

### Figure 16: Measurement sites across the wafer.

![Figure 16](./figures/figure_16.png)

*Page 6. Interpretation: Wafer map of an 8-inch wafer showing tested die locations ($\ge 22\text{ mm}$ spacing) and highlighting the five central sites within a $60 \times 60\text{ mm}^2$ area.*

### Figure 17: Capacitance distribution across the wafer.

![Figure 17](./figures/figure_17.png)

*Page 6. Interpretation: Histogram of measured capacitance across the wafer ($m = 5.5\text{ pF}$, $\sigma = 83\text{ fF}$), with the five central sites tightly clustered at $5.4\text{ pF}$ ($\sigma_{\text{central}} = 9.4\text{ fF}$, $<0.2\%$) and outer sites shifted higher due to oxide-thickness variation.*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | LGFC CAD tool described in Sec. V; source code not publicly released |
| Data | Not reported |
| Supplement | Not reported |

## References

1. J. N. Burghartz, M. Soyeur, K. A. Jenkins, M. Kies, M. Dolan, K. J. Stein, J. Malinowski, and D. L. Harame, "Integrated RF components in a SiGe bipolar technology," *IEEE J. Solid-State Circuits*, vol. 32, pp. 1440–1445, Sept. 1997.
2. O. E. Akcasu, "High capacitance structures in a semiconductor device," U.S. Patent 5 208 725, May 1993.
3. M. Bohr, "Interconnect scaling—The real limiter to high performance ULSI," in *Int. Electron Devices Meeting Tech. Dig.*, 1995, pp. 241–244.
4. M. Bohr, S. S. Ahmed, S. U. Ahmed, M. Bost, T. Ghani, J. Greason, R. Hainsey, C. Jan, P. Packan, S. Sivakumar, S. Thompson, J. Tsai, and S. Yang, "A high performance 0.25 $\mu$m logic technology optimized for 1.8 V operation," in *Int. Electron Devices Meeting Tech. Dig.*, 1996, pp. 847–850.
5. S. Venkatesan, A. V. Gelatos, V. Misra, B. Smith, R. Islam, J. Cope, B. Wilson, D. Tuttle, R. Cardwell, S. Anderson, M. Angyal, R. Bajaj, C. Capasso, P. Crabtree, S. Das, J. Farkas, S. Filipiak, B. Fiordalice, M. Freeman, P. V. Gilbert, M. Herrick, A. Jain, H. Kawasaki, C. King, J. Klein, T. Lii, K. Reid, T. Saaranen, C. Simpson, T. Sparks, P. Tsui, R. Venkatraman, D. Watts, E. J. Witzman, R. Woodruff, I. Yang, N. Bhat, G. Hamilton, and Y. Yu, "A high performance 1.8 V, 0.20 $\mu$m CMOS technology with copper metallization," *Int. Electron Devices Meeting Tech. Dig.*, 1997, pp. 769–772.
6. B. B. Mandelbrot, *The Fractal Geometry of Nature*. New York: Freeman, 1983.
7. E. Pettenpaul, H. Kapusta, A. Weisgerber, H. Mampe, J. Luginsland, and I. Wolff, "Models of lumped elements on GaAs up to 18 GHz," *IEEE Trans. Microwave Theory Tech.*, vol. 36, pp. 294–304, Feb. 1988.
8. Ansoft Corp., *Maxwell 3D Parameter Extractor*, 1997.

## Extraction notes

- Pass 0: scaffold; extract figures/tables; `audit_manifest.json` generated (7 pages, 17 figures, 0 tables)
- Pass 1: initial draft (UTF-8); rendered all 7 pages to `figures/audit_pages/` because PDF uses embedded symbol/equation fonts not extracted in plain text (`get_text`)

### Pass 2 audit log:

- Page 1: Verified title, all 5 authors and affiliations (Stanford, Caltech, TI, Proxim), IEEE JSSC Vol. 33 No. 12 Dec. 1998 pp. 2035–2041, PII S 0018-9200(98)08864-7, Abstract, Section I (Introduction), and start of Section II (Lateral Flux Capacitors, symbols $s$, $t$, $t_{\text{ox}}$, $Q$).
- Page 2: Verified Figs. 1–4 captions and artwork; Section II ($t/s$ scaling) and Section III (Fractals, Koch curve $M=4$, $N=8$, $r=1/4$, Eq. (1) $D = \log(N)/\log(1/r)$).
- Page 3: Verified Figs. 5–6 captions and artwork; Eqs. (2)–(5) for $P_0$, $P$, $l$, and $P(A, l)$, $D=1.5$ (Fig. 4(c)) and $D=1.667$ (Fig. 5); Section IV (Fractal Capacitor Structures, bottom-plate reduction, fractal dimension comparison).
- Page 4: Verified Figs. 7–9 captions and artwork; Section IV EM simulation ($D=1.63$ vs $D=1.80$, $t=t_{\text{ox}}=0.8\ \mu\text{m}$, $24{,}000\ \mu\text{m}^2$), $Q$ trade-off, matching, interdigitated comparison (15% smaller capacitance), and woven structure start.
- Page 5: Verified Figs. 10–13 captions and artwork; Section IV woven structure conclusion, Section V (LGFC CAD tool), and Section VI (Measurements: 5-metal process, $0.6\ \mu\text{m}$ lateral spacing, $0.8\ \mu\text{m}$ vertical/thickness, $24{,}000\ \mu\text{m}^2$, $Y_{12}$).
- Page 6: Verified Figs. 14–17 captions and artwork; Section VI results ($f_{\text{res}}=3.7\text{ GHz}$, $C=5.4\text{ pF}$ sim / $5.5\text{ pF}$ meas, $L_s=0.34\text{ nH}$ with $0.3\text{ nH}$ stubs, $r_s=1.3\ \Omega$, $Q\approx 23$ at 1 GHz, $C_b=0.3\text{ pF}$, 2.3$\times$ boost, 8-in wafer $\sigma=83\text{ fF}$, central 5 sites $\sigma=9.4\text{ fF} < 0.2\%$), and Section VII (Conclusion).
- Page 7: Verified Acknowledgment (D. K. Shaeffer, H. Rategh), all 8 References [1]–[8], and author biographies.

### Pass 3 accuracy audit:

- Verified: All 5 equations (1)–(5) transcribed directly from Page 2–3 PNGs; all numeric values in Section VI and Fig. 15 ($5.5\text{ pF}$, $0.3\text{ pF}$, $0.34\text{ nH}$, $1.3\ \Omega$, $3.7\text{ GHz}$, $Q \approx 23$, $2.3\times$, $83\text{ fF}$, $9.4\text{ fF}$) cross-checked against Page 6 PNG and text; all 17 figure captions and page numbers match `audit_manifest.json`; all 8 references match Page 7 PNG.
- Corrected: Fixed missing math symbols from `pdftotext`/`fitz` text extraction ($t$, $s$, $t_{\text{ox}}$, $Q$, $\mu\text{m}$, $\Omega$, $Y_{12}$, $Y_{11}$, Eqs. (1)–(5)) by reading rendered page PNGs; created manual PDF clips (`z_manual`) for Figs. 1, 3, 4, and 13 where automated heuristics clipped subfigures or bled across columns.

### Pass 3: Figure selection

- Fig. 1: `z_manual` — manual clip of full `(a)` and `(b)` lateral scaling diagram (auto `a_column_vector` clipped only `(b)` label; `z_page_inset` was full page).
- Fig. 2: `a_column_vector` — includes both `(a)` and `(b)` subfigure labels cleanly.
- Fig. 3: `z_manual` — manual clip of right-column $t/s$ plot without left-column Fig. 1 bleed.
- Fig. 4: `z_manual` — manual clip including left border of `(a)` and `(a)(b)(c)` subfigure labels.
- Fig. 5: `c_column_raster` — clean Koch island without page header sliver.
- Fig. 6: `c_column_raster` — clean 3-D single-layer fractal capacitor.
- Fig. 7: `c_column_raster` — clean bottom-plate parasitic reduction diagram.
- Fig. 8: `a_column_vector` — includes both `(a)` and `(b)` subfigure labels cleanly.
- Fig. 9: `c_column_raster` — clean boost factor vs. lateral spacing plot.
- Fig. 10: `c_column_raster` — clean interdigitated capacitor.
- Fig. 11: `c_column_raster` — clean woven structure.
- Fig. 12: `c_column_raster` — clean LGFC CAD tool overview.
- Fig. 13: `z_manual` — manual clip of right-column die micrograph (auto `b_full_width_vector` was 45px sliver; `z_page_inset` was full page).
- Fig. 14: `c_column_raster` — clean two-port $Y_{12}$ measurement plot.
- Fig. 15: `c_column_raster` — clean best-fit RLC model schematic.
- Fig. 16: `c_column_raster` — clean wafer measurement sites diagram.
- Fig. 17: `c_column_raster` — clean wafer capacitance distribution histogram.

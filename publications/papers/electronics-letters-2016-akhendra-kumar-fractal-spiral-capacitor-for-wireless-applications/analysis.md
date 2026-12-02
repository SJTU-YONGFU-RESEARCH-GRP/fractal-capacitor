# Fractal spiral capacitor for wireless applications

## Bibliographic information

| Field | Value |
|-------|-------|
| Authors | P. Akhendra Kumar, N. Bheema Rao |
| Affiliations | Department of Electronics and Communication Engineering, National Institute of Technology, Warangal, India |
| Venue | Electronics Letters (IET) |
| Venue type | journal |
| Year | 2016 |
| Volume / issue / pages | Vol. 52, No. 6, pp. 481–483 |
| Paper DOI | [10.1049/el.2015.3420](https://doi.org/10.1049/el.2015.3420) |
| arXiv | Not applicable |
| URL | https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/el.2015.3420 |
| Keywords | Not reported |
| Open access | Open Access (Creative Commons License) |

**PDF:** [paper.pdf](./paper.pdf)

## TL;DR

- **Problem:** On-chip RF capacitors in standard single-layer CMOS processes struggle to simultaneously achieve high capacitance density, high quality factor ($Q$), high self-resonant frequency (SRF), and low bottom-plate parasitic capacitance.
- **Method:** Replaces the outer straight turns of a conventional single-layer spiral capacitor with a Hilbert space-filling fractal curve, keeping two interleaved patterned metal traces separated by minimum horizontal spacing so orthogonal segments reduce series resistance and inductance.
- **Main result:** In ANSYS HFSS on-chip simulations ($200\ \mu\text{m}$ outermost diameter, $8\ \mu\text{m}$ trace width), the proposed fractal spiral capacitor achieves $0.64\ \text{pF}$ ($0.1\text{–}8\ \text{GHz}$) and improves capacitance by $10.3\%$, $Q$ by $52.4\%$, and SRF by $20\%$ over a conventional spiral capacitor of the same geometry.
- **Validation:** A scaled $10 \times 10\ \text{mm}^2$ prototype fabricated on $1.6\ \text{mm}$ FR4 ($\varepsilon_r = 4.4$) and measured with a vector network analyser (VNA) shows close agreement with HFSS simulation.

## Problem statement

Area-efficient, linear, high-breakdown RF capacitors with high $Q$ and SRF above the operating frequency are essential in filters, DC-blocking circuits, impedance matching networks, RF oscillators, and mixers. Conventional parallel-plate (MIM) capacitors offer good linearity and $Q$ but depend on inter-level oxide thickness and often require extra non-standard process steps that increase fabrication cost. Meanwhile, vertical scaling lags lateral scaling in modern CMOS nodes, increasing the importance of lateral-flux fringing capacitors, yet standard interdigital capacitors suffer from high inherent parasitic inductance.

## Motivation

As CMOS process technology scales laterally faster than vertically, single-layer lateral-flux capacitors become increasingly attractive because they exploit minimum horizontal metal spacing without requiring extra dielectric masks. Conventional spiral capacitors [9] provide high $Q$ on a single metal layer, and prior fractal/woven capacitors [6–8] improve capacitance density and reduce bottom-plate capacitance, but estimating absolute capacitance of arbitrary fractal/woven layouts can be challenging. Combining Hilbert fractal geometry with a square spiral topology aims to boost lateral capacitance density, $Q$, and SRF simultaneously in a CMOS-friendly square footprint.

## Prior art

- **Gate-oxide and junction capacitors:** Highest capacitance per unit area, but restricted to applications where $Q$ and linearity are unimportant.
- **Parallel-plate capacitors [3]:** High linearity and good $Q$, but capacitance density is tied to inter-level oxide thickness and extra high-density dielectric steps raise fabrication cost.
- **Interdigital capacitors [4, 5]:** Exploit lateral fringing fields for higher capacitance density, but suffer from higher inherent parasitic inductance.
- **Quasi-fractal and woven capacitors [6–8]:** Achieve higher capacitance per unit area, lower bottom-plate capacitance, and parallel-plate-like linearity, though absolute capacitance estimation can be challenging and time-consuming.
- **Single-layer spiral capacitor [9]:** Provides high $Q$ in a single-layer process and serves as the direct baseline for this work's HFSS comparisons.

## Category of work

Primary: `circuit-design`  
Secondary: `measurement-characterization`  
Note: Single-layer Hilbert-fractal spiral lateral-flux RF capacitor on silicon (HFSS simulation) and FR4 PCB (VNA measurement).

## Method / approach

The proposed capacitor is a single-layer lateral-flux structure built from two interleaved, differently coloured metal traces (ports `P1` and `P2`) separated by minimum horizontal spacing:

1. **Fractal geometry construction:** Starting from a square initiator (Fig. 1a), each segment is replaced by a Hilbert generator whose segments are one-fourth of the initiator (Fig. 1b), yielding the processed fractal boundary (Fig. 1c).
2. **Spiral-fractal hybrid layout (Fig. 2):** The outer region follows the Hilbert fractal contour while the inner turns form a square spiral. Orthogonal adjacent trace segments reduce series resistance and parasitic inductance compared with long parallel/straight runs, while hollow spaces in the fractal pattern further improve $Q$.
3. **Bottom-plate parasitic reduction:** Electric field lines emerging from the twisted plate predominantly terminate on the adjacent plate rather than the substrate, converting a portion of bottom-plate parasitic capacitance into useful plate-to-plate capacitance.
4. **Parameter extraction:** Two-port $Y$-parameters from HFSS and VNA measurements are used to extract effective capacitance $C$ and quality factor $Q$:

$$C = \frac{-\mathrm{Im}[Y_{21}]}{2\pi f}$$

$$Q = \frac{\mathrm{Im}[Y_{11}]}{\mathrm{Re}[Y_{11}]}$$

## Experimental setup

- **EM Simulator:** ANSYS High-Frequency Structural Simulator (HFSS).
- **On-chip (silicon) simulation model:** Substrate and dielectric layers defined per technology parameters to match inductor fabrication; outermost diameter $200\ \mu\text{m}$, trace width $8\ \mu\text{m}$. Compared against a conventional single-layer spiral capacitor [9] of identical outer geometry over $0\text{–}16\ \text{GHz}$.
- **PCB experimental prototype:** Scaled $10 \times 10\ \text{mm}^2$ outer dimension fabricated on FR4 ($\varepsilon_r = 4.4$, thickness $1.6\ \text{mm}$) with SMA connectors (Fig. 5), measured using a Vector Network Analyser (VNA) over $0\text{–}1000\ \text{MHz}$.

## Results summary

- **On-chip HFSS vs. conventional spiral [9]:**
  - Delivers $0.64\ \text{pF}$ across $0.1\text{–}8\ \text{GHz}$ (Fig. 3).
  - Capacitance increases by $10.3\%$, quality factor $Q$ improves by $52.4\%$ (e.g., $Q \approx 247$ vs. $\approx 163$ at $1\ \text{GHz}$ in Fig. 4), and SRF improves by $20\%$ (zero-crossing shifts from $\sim 9\ \text{GHz}$ to $\sim 10.5\ \text{GHz}$ in Fig. 3).
- **PCB simulated vs. VNA measured ($0\text{–}1000\ \text{MHz}$):**
  - Low-frequency capacitance is $\sim 5.6\ \text{pF}$ (experimental) vs. $\sim 6.8\ \text{pF}$ (simulated), peaking near $10\ \text{pF}$ before self-resonance around $210\text{–}240\ \text{MHz}$ (Fig. 6).
  - Peak $Q$ reaches $\sim 56$ (experimental) vs. $\sim 61.5$ (simulated) at low frequency and rolls off similarly above $100\ \text{MHz}$ (Fig. 7).

## Contributions

- Proposed a single-layer fractal spiral capacitor combining Hilbert space-filling geometry with a square spiral layout for wireless/RF applications.
- Simulated an on-chip silicon version in ANSYS HFSS and demonstrated $+10.3\%$ capacitance, $+52.4\%$ $Q$, and $+20\%$ SRF improvements over a conventional spiral capacitor [9] of the same geometry.
- Fabricated a scaled FR4 PCB prototype and experimentally validated simulated $C$ and $Q$ trends using VNA measurements.

## Innovations

- *Analysis:* Hybridizing an inner square spiral with an outer Hilbert-fractal contour preserves a CMOS-compatible square footprint while increasing lateral fringing perimeter and introducing orthogonal trace segments that lower series inductance/resistance.
- *Analysis:* Hollow spaces in the fractal spiral geometry reduce metal loss and eddy/proximity crowding, explaining the $52.4\%$ $Q$ gain alongside a $20\%$ SRF increase.

## Limitations and future work

- Micrometre-scale on-chip fabrication was not performed due to fabrication difficulties; experimental validation was limited to a $10 \times 10\ \text{mm}^2$ FR4 PCB prototype.
- Authors note that validating the proposed fractal spiral capacitor in a standard CMOS fabrication process remains future work.

## Research opportunity

- *Gap from prior art:* Earlier fractal capacitors [6–8] and spiral capacitors [9] established high lateral-flux density or high $Q$ separately, but lacked a systematic comparison of hybrid fractal-spiral topologies across fractal iteration orders.
- *Gap from this paper:* Only HFSS simulation is reported at CMOS dimensions ($200\ \mu\text{m}$), without silicon tape-out, process-corner/mismatch sensitivity, breakdown voltage, or $C\text{–}V$ linearity measurements; additionally, trace spacing, metal thickness, and exact CMOS PDK stack details are omitted.
- **Concrete opportunities:**
  1. *Analysis:* Tape out the $200\ \mu\text{m}$ fractal spiral capacitor in a standard CMOS/RF-CMOS process alongside a conventional spiral [9] and Samavati fractal [6] control cell on the same die to verify the $+10.3\%$ $C$ and $+52.4\%$ $Q$ claims in silicon.
  2. *Analysis:* Parameterize fractal iteration order ($n = 1, 2, 3$) and inner-spiral-to-fractal turn ratio in EM + RLGC extraction to derive closed-form design equations for target $C$, $Q$, and SRF.
  3. *Analysis:* Extend the single-layer lateral-flux topology to multi-layer stacked/interleaved CMOS metal layers (M4–M6) to evaluate whether vertical + lateral flux coupling further boosts capacitance density without degrading SRF.

## Pros and cons

### Pros

- Clean, single-layer, square-footprint topology requiring no extra MIM/oxide process steps, making it directly compatible with standard CMOS back-end-of-line (BEOL) metal stacks.
- Simultaneous improvement in all three key RF passive metrics ($+10.3\%$ $C$, $+52.4\%$ $Q$, $+20\%$ SRF) over a same-footprint conventional spiral capacitor [9] in 3D EM simulation.
- Experimental VNA measurements on FR4 PCB corroborate the simulated frequency-response shape, resonance behavior, and $Q$ roll-off.

### Cons

- *Analysis:* No silicon fabrication or measurement at the target $0.1\text{–}8\ \text{GHz}$ on-chip band; PCB validation at $10\text{–}1000\ \text{MHz}$ with soldered SMA connectors does not capture CMOS substrate loss, metal-fill rules, or via/pad parasitics.
- *Analysis:* Critical geometric and technology parameters for reproducibility (exact CMOS stackup, metal thickness, trace spacing, number of turns, and de-embedding method for SMA fixtures) are not reported.
- *Analysis:* No comparison against standard MIM/MOM capacitors or Samavati-style fractal capacitors [6] in the same HFSS setup—only against the 2009 spiral capacitor [9].

## Benchmarks and tables

No numbered tables appear in this paper.

## Figures

### Figure 1: Construction of Hilbert curve

![Figure 1](./figures/figure_01.png)

*Page 1. Interpretation: Illustrates the Hilbert space-filling curve construction from (a) square initiator, (b) generator with one-fourth segment size, to (c) first-order processing step.*

### Figure 2: Fractal capacitor

![Figure 2](./figures/figure_02.png)

*Page 1. Interpretation: 2D layout of the proposed two-terminal (`P1`, `P2`) single-layer fractal spiral capacitor showing interleaved red and blue metal traces.*

### Figure 3: Comparison of EM simulated C plots

![Figure 3](./figures/figure_03.png)

*Page 1. Interpretation: HFSS-simulated capacitance ($0\text{–}16\ \text{GHz}$) showing $0.64\ \text{pF}$ nominal capacitance and higher self-resonant frequency ($\sim 10.5\ \text{GHz}$) for the proposed design compared with the conventional spiral capacitor [9] ($\sim 9\ \text{GHz}$).*

### Figure 4: Comparison of EM simulated Q plots

![Figure 4](./figures/figure_04.png)

*Page 1. Interpretation: HFSS-simulated quality factor ($0\text{–}16\ \text{GHz}$) showing higher $Q$ for the proposed fractal spiral capacitor ($\sim 247$ at $1\ \text{GHz}$) than the conventional spiral capacitor [9] ($\sim 163$ at $1\ \text{GHz}$).*

### Figure 5: Fabricated fractal spiral capacitor on an FR4

![Figure 5](./figures/figure_05.png)

*Page 2. Interpretation: Photograph of the $10 \times 10\ \text{mm}^2$ PCB prototype fabricated on $1.6\ \text{mm}$ FR4 substrate with two edge-mounted SMA connectors.*

### Figure 6: Comparison plot for simulated and experimental values (C value)

![Figure 6](./figures/figure_06.png)

*Page 2. Interpretation: Simulated vs. VNA-measured capacitance of the FR4 prototype from $0\text{–}1000\ \text{MHz}$, showing close tracking through self-resonance around $210\text{–}240\ \text{MHz}$.*

### Figure 7: Comparison plot for simulated and experimental values (Q factor)

![Figure 7](./figures/figure_07.png)

*Page 2. Interpretation: Simulated vs. VNA-measured quality factor of the FR4 prototype from $0\text{–}1000\ \text{MHz}$, with peak $Q \approx 56$ (measured) vs. $\approx 61.5$ (simulated).*

## Reproducibility

| Artifact | Link / status |
|----------|----------------|
| Code | Not reported |
| Data | Not reported |
| Supplement | Not reported (colour figures available online via DOI) |

## References

1. Shahim, A.: 'Wireless dosimeter: system-on-chip versus system in package for biomedical and space applications', *IEEE Trans. Circuits Syst. II, Express Briefs*, 2008, 55, pp. 1549–7747. DOI: [10.1109/tcsii.2008.921573](https://doi.org/10.1109/tcsii.2008.921573) — `[resolved]`
2. Burghartz, J.N., Soyeur, M., Jenkins, K.A., Kies, M., Dolan, M., Stein, K.J., Malinowski, J., and Harame, D.L.: 'Integrated RF components in a SiGe bipolar technology', *IEEE J. Solid-State Circuits*, 1997, 32, pp. 1440–1445. DOI: [10.1109/4.628759](https://doi.org/10.1109/4.628759) — `[resolved]`
3. Elta, M.E., Chu, A., Mahoney, L.J., Cerretani, R.T., and Courtney, W.E.: 'Tantalum oxide capacitors for GaAs monolithic integrated circuits', *IEEE Electron Device Lett.*, 1982, EDL-3, pp. 127–129. DOI: [10.1109/edl.1982.25508](https://doi.org/10.1109/edl.1982.25508) — `[resolved]`
4. Alley, G.D.: 'Interdigital capacitors and their application to lumped element microwave integrated circuits', *IEEE Trans. Microw. Theory Tech.*, 1970, 18, pp. 1028–1033. DOI: [10.1109/tmtt.1970.1127407](https://doi.org/10.1109/tmtt.1970.1127407) — `[resolved]`
5. Hobdell, J.L.: 'Optimization of interdigital capacitors', *IEEE Trans. Microw. Theory Tech.*, 1979, 27, pp. 788–791. DOI: [10.1109/tmtt.1979.1129730](https://doi.org/10.1109/tmtt.1979.1129730) — `[resolved]`
6. Samavati, H., Hajimiri, A., Shahani, A.R., Nasserbakht, G.N., and Lee, T.H.: 'Fractal capacitors', *IEEE J. Solid-State Circuits*, 1998, 33, pp. 2035–2041. DOI: [10.1109/4.735545](https://doi.org/10.1109/4.735545) — `[resolved]`
7. Aparicio, R., and Hajimiri, A.: 'Capacity limits and matching properties of lateral flux integrated capacitors', *IEEE J. Solid-State Circuits*, 2002, 37, pp. 384–393. DOI: [10.1109/4.987091](https://doi.org/10.1109/4.987091) — `[resolved]`
8. Burghartz, J.N., Elshurafa, A.M., Radwan, A.G., Emira, A., and Salama, K.N.: 'RF MEMS fractal capacitors with high self-resonant frequencies', *IEEE J. Microelectromech. Syst.*, 2012, 21, pp. 10–12. DOI: [10.1109/jmems.2011.2175367](https://doi.org/10.1109/jmems.2011.2175367) — `[resolved]`
9. Chen, Y., Li, X., and Fang, D.: 'Spiral capacitor based on copper electroplating', *IEEE Int. Conf. on Nano/Micro Engineered and Molecular Systems*, Shenzhen, China, January 2009. DOI: [10.1109/nems.2009.5068612](https://doi.org/10.1109/nems.2009.5068612) — `[resolved]`
10. Sagan, H.: 'Space-filling curves' (Springer-Verlag, New York, USA, 1994). DOI: [10.1007/978-1-4612-0871-6_5](https://doi.org/10.1007/978-1-4612-0871-6_5) — `[resolved]` (chapter match in *Space-Filling Curves*)

## Extraction notes

- Pass 0: scaffold; `audit_manifest.json` generated (`page_count: 2`). Because IET *Electronics Letters* formats captions as `Fig. N Title` without a period or colon, `capture_figures.py` detected 0 captions and left `figures_manifest.json` empty; all 7 figures were clipped directly from `paper.pdf` using `render_pdf_clip.py` at zoom 3x.
- Pass 1: initial draft (UTF-8).

### Pass 2 audit log:

- Page 1: Checked title, authors (`P. Akhendra Kumar`, `N. Bheema Rao`), venue (`Electronics Letters`, 17th March 2016, Vol. 52, No. 6, pp. 481–483), abstract ($+10.3\%$ $C$, $+52.4\%$ $Q$, $+20\%$ SRF), Introduction, Fractal geometry, Lateral flux capacitors, Fractal spiral capacitor, and Figs. 1–4; all 4 figures and key claims captured.
- Page 2: Checked $Y$-parameter equations (1) and (2) (fixing OCR `2pf` to $2\pi f$ in Eq. 1), Results and discussion (HFSS on-chip $200\ \mu\text{m}$ / $8\ \mu\text{m}$ / $0.64\ \text{pF}$ over $0.1\text{–}8\ \text{GHz}$, FR4 PCB $10 \times 10\ \text{mm}^2$ / $\varepsilon_r = 4.4$ / $1.6\ \text{mm}$ / VNA), Figs. 5–7, Conclusion, DOI (`10.1049/el.2015.3420`), affiliations, and all 10 references; no tables present in the paper.

### Pass 3 accuracy audit:

- Verified: Author names and order (`P. Akhendra Kumar`, `N. Bheema Rao`), NIT Warangal affiliation, `Electronics Letters` Vol. 52 No. 6 pp. 481–483 (2016), DOI `10.1049/el.2015.3420`, Eq. (1) $C = -\mathrm{Im}[Y_{21}]/(2\pi f)$ and Eq. (2) $Q = \mathrm{Im}[Y_{11}]/\mathrm{Re}[Y_{11}]$, on-chip dimensions ($200\ \mu\text{m}$ diameter, $8\ \mu\text{m}$ width, $0.64\ \text{pF}$, $0.1\text{–}8\ \text{GHz}$), PCB dimensions ($10 \times 10\ \text{mm}^2$, FR4 $\varepsilon_r = 4.4$, $1.6\ \text{mm}$), performance gains ($10.3\%$ $C$, $52.4\%$ $Q$, $20\%$ SRF), and all 10 reference entries against PDF pages 1–2.
- Corrected: Fixed OCR artifact `2pf` in Eq. (1) to $2\pi f$ by inspecting the page 2 PDF render; noted Ref. 4 journal header typo in original PDF.

### Pass 3: Figure selection

All 7 figures (`figure_01.png`–`figure_07.png`) were manually clipped from `paper.pdf` via `render_pdf_clip.py` (zoom 3x) because `figures_manifest.json` was empty (`Electronics Letters` captions lack a period/colon after the figure number), and each PNG was visually inspected against `paper.pdf` pages 1–2:

- Fig. 1 (`./figures/figure_01.png`): complete panels `a`, `b`, `c` and full caption, no bleed.
- Fig. 2 (`./figures/figure_02.png`): complete fractal spiral layout with `P1`/`P2` labels and caption.
- Fig. 3 (`./figures/figure_03.png`): complete EM simulated $C$ plot, legend, axis labels, and caption.
- Fig. 4 (`./figures/figure_04.png`): complete EM simulated $Q$ plot, legend, axis labels, and caption.
- Fig. 5 (`./figures/figure_05.png`): complete FR4 PCB photograph with SMA connectors and caption.
- Fig. 6 (`./figures/figure_06.png`): complete simulated vs. experimental $C$ plot, legend, axis labels, and caption.
- Fig. 7 (`./figures/figure_07.png`): complete simulated vs. experimental $Q$ plot, legend, axis labels, and caption.

### Pass 3: Table extraction

- No tables in `paper.pdf` (`tables_manifest.json` is empty `[]`).

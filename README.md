# 2.4 GHz Inset-Fed Microstrip Patch Antenna (Rogers RO4350B)

![Frequency](https://img.shields.io/badge/Frequency-2.40%20GHz%20(S--Band%20%2F%20ISM)-0A66C2)
![Substrate](https://img.shields.io/badge/Substrate-Rogers%20RO4350B%20(60%20mil)-1F6FEB)
![Return Loss](https://img.shields.io/badge/Min%20S11--24.30%20dB%20(VSWR%201.13)-2EA043)
![Directivity](https://img.shields.io/badge/Peak%20Directivity-6.86%20dBi-8250DF)
![Tools](https://img.shields.io/badge/Toolchain-openEMS%20%7C%20Python%20%7C%20KiCad-D97706)

![Project Overview Infographic](plots/project_overview.png)

End-to-end RF engineering design, full-wave 3D Finite-Difference Time-Domain (FDTD) electromagnetic verification (**openEMS**), iterative impedance matching, Touchstone S-parameter extraction, and fabrication-ready 2-layer PCB layout (**KiCad**) of a **2.4 GHz inset-fed microstrip patch antenna** on **Rogers RO4350B**.

---

## 1. Project Overview (Simple Explanation)

### What is this project?
A **microstrip patch antenna** is a flat, low-profile metallic radiator etched onto a printed circuit board (PCB) over a solid copper ground plane. Unlike bulky whip or dipole antennas that stick out from an aircraft or drone, a patch antenna sits flush against a surface and beams radio energy cleanly outward (broadside).

### How does it work—and why is it designed this way?
1. **The Copper Patch Sets the Frequency:** The rectangular copper patch (`28.85 mm × 40.95 mm`) acts like an electromagnetic resonator—similar to how the length of a guitar string determines its musical pitch. Its length (`L = 28.85 mm`) is tuned to roughly half a guided wavelength so it resonates sharply at **2.40 GHz**.
2. **The Inset Slot Matches 50 Ω:** Standard RF cables, connectors, and transceivers operate at **50 Ω**, whereas the outer radiating edge of a patch antenna naturally has a high impedance (~240 Ω). Cutting two narrow recessed slots (`y0 = 10.50 mm` deep, `g = 1.00 mm` wide) moves the feed point inward to where the patch's input impedance drops to **50 Ω**—eliminating signal reflections without needing extra external matching components.
3. **Why Rogers RO4350B Instead of Cheap FR-4?** Standard FR-4 fiberglass absorbs significant RF power as heat (`tan δ ≈ 0.020`) and its dielectric constant varies widely between PCB batches, detuning narrowband antennas. **Rogers RO4350B** provides a tightly controlled dielectric constant (`εr = 3.66`) and ultra-low loss (`tan δ = 0.0037`), maximizing radiation efficiency and frequency repeatability.
4. **From Physics Simulation to Real Hardware:** Rather than trusting textbook approximations alone, the exact 3D structure was simulated in **openEMS** (solving Maxwell's equations in the time domain) across 4 tuning iterations, then programmatically converted into a DRC-clean 2-layer **KiCad** PCB with a 50 Ω edge-launch SMA connector and fabrication Gerbers.

---

## 2. Industry & Real-World Applications

Because this antenna combines a **low-profile planar footprint**, **6.86 dBi directional broadside gain**, and **18.9 dB front-to-back isolation** (shielding sensitive electronics behind the ground plane), it maps directly to aerospace, defense, and industrial RF systems:

| Application Domain | Specific Use Case | Why This Design Fits |
| :--- | :--- | :--- |
| **Unmanned Aerial Vehicles (UAVs)** | 2.4 GHz Command-and-Control (C2), telemetry, and video downlinks | Flush-mounted planar profile adds near-zero aerodynamic drag; solid ground plane shields onboard flight controllers from RF interference. |
| **Aerospace & Defense Platforms** | Tactical S-band short-range data links, missile/pod telemetry, and ruggedized ground terminals | Hydrocarbon-ceramic Rogers RO4350B maintains stable `εr` across temperature swings where FR-4 drifts out of band. |
| **Phased-Array & MIMO Sub-Arrays** | Single radiating element scaled into 2×2 or 4×4 beam-steering arrays | Predictable 50 Ω input match (`VSWR 1.13`), clean broadside main lobe, and low backside radiation simplify corporate feed network design. |
| **Autonomous Robotics & Field IoT** | Long-range directional wireless links for UGVs, rover telemetry, and industrial sensor hubs | Higher directional gain (6.86 dBi) extends link budget over standard ~2 dBi omnidirectional PCB trace or rubber-duck antennas. |
| **RF Lab & Academic Benchmarking** | VNA S-parameter correlation and anechoic chamber radiation reference | Supplied with full open-source FDTD scripts, Touchstone `.s1p` data, and fab-ready Gerbers for reproducible simulation-to-measurement validation. |

---

## 3. Design Specifications & Final Geometry

Designed on **Rogers RO4350B** (`εr = 3.66`, `tan δ = 0.0037`, core thickness `h = 1.524 mm` / 60 mil, 1 oz / 35 µm copper, ENIG finish) over a `70.0 mm × 70.0 mm` continuous ground plane.

| Parameter | Symbol | Final Value | Engineering Purpose |
| :--- | :---: | :---: | :--- |
| Substrate Material | — | Rogers RO4350B | Low dielectric loss (`tan δ = 0.0037`) and tight `εr` tolerance |
| Substrate Dimensions | Ls × Ws × h | 70.0 × 70.0 × 1.524 mm | Stabilizes ground return currents and maximizes Front-to-Back ratio |
| Patch Width | W | 40.95 mm | Governs radiation efficiency, bandwidth, and edge input resistance |
| Patch Length (Tuned) | L | 28.85 mm | Sets fundamental TM10 resonant frequency (`fres = 2.396 GHz`) |
| 50 Ω Feed Line Width | Wf | 3.28 mm | Microstrip transmission line with `Z0 = 50 Ω` on 60 mil RO4350B |
| Inset Feed Depth | y0 | 10.50 mm | Transforms ~240 Ω radiating-edge impedance down to 50 Ω |
| Inset Slot Gap | g | 1.00 mm | Isolates the microstrip feed line from patch edge fields |

---

## 4. 3D FDTD Electromagnetic Simulation (openEMS / AppCSXCAD)

The complete 3D geometry—including the Rogers RO4350B dielectric core (`Material::RO4350B`), copper patch/feed/ground layers (`Metal::Copper`), microstrip port excitation, and graded rectilinear FDTD mesh (`37 × 45 × 34` grid lines across `x ∈ [-75, 75] mm`, `y ∈ [-75, 75] mm`, `z ∈ [-50, 50] mm` with absorbing boundary padding)—was constructed and visually inspected in **AppCSXCAD** prior to running the full-wave time-domain solver:

![3D openEMS Simulation Geometry in AppCSXCAD](plots/sim_3d_view.png)

### Iterative FDTD Tuning Log
Starting from analytical Transmission Line Model equations, full-wave FDTD simulation revealed fringing-field extension and capacitive inset-slot loading that shifted the baseline resonance below target. Four systematic iterations locked both resonant frequency and 50 Ω return loss:

| Iteration | Patch Length (L) | Inset Depth (y0) | fres (GHz) | Min S11 (dB) | Engineering Action & Insight |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **1 (Baseline)** | 32.27 mm | 10.50 mm | 2.202 | -10.50 | Analytical baseline; fringing + inset loading shifted resonance down by ~200 MHz |
| **2 (Freq Shift)** | 29.60 mm | 8.80 mm | 2.360 | -10.00 | Scaled `L` by `f1 / f0`; reducing `y0` moved too close to high-impedance edge |
| **3 (50 Ω Match)** | 29.10 mm | 10.50 mm | 2.380 | -22.00 | Restored `y0 = 10.50 mm`; impedance snapped near 50 Ω (`VSWR = 1.17`) |
| **4 (Final Locked)** | **28.85 mm** | **10.50 mm** | **2.396** | **-24.30** | Fine-tuned `L` to within **-0.17%** of 2.400 GHz with `VSWR = 1.13` |

---

## 5. Final Simulated RF Performance

| Metric | Simulated Result | Engineering Evaluation |
| :--- | :--- | :--- |
| **Resonant Frequency (`fres`)** | **2.396 GHz** | -0.17% offset from 2.400 GHz center target |
| **Minimum Return Loss (`S11` at `fres`)** | **-24.30 dB** | **VSWR = 1.13** — **99.6%** incident power delivered to antenna |
| **Return Loss at 2.400 GHz** | **-20.74 dB** | **VSWR = 1.20** — **99.2%** power transfer at exact target frequency |
| **-10 dB Impedance Bandwidth** | **36.0 MHz** | 2.378–2.414 GHz (**1.50%** fractional bandwidth) |
| **Peak Directivity** | **6.86 dBi** | Clean broadside main lobe at `θ = 0°` |
| **Front-to-Back (F/B) Ratio** | **18.9 dB** | Strong rear rejection protecting behind-panel avionics/RF front-ends |
| **Touchstone Export** | `patch_24ghz.s1p` | 1.8–3.0 GHz (1 MHz resolution, `R = 50 Ω`) ready for ADS/VNA overlay |

> **Engineering Tradeoff Note:** A 1.50% fractional bandwidth (`36.0 MHz`) is physically expected for a single-layer patch on an electrically thin (`0.012 λ0`) `εr = 3.66` substrate. If wider ISM-band coverage (e.g., full 2.400–2.4835 GHz Wi-Fi/Bluetooth) is required in Revision 2, bandwidth can be expanded without changing the architecture concept by using a thicker substrate (`h = 3.048 mm`), parasitic U-slot loading, or an aperture-coupled stacked patch.

---

## 6. RF Verification Plots

### Return Loss (`S11`) & Voltage Standing Wave Ratio (`VSWR`)
*Shows how much RF power is accepted by the antenna instead of reflected back to the transmitter. Values below `-10 dB` (`VSWR < 2.0`) indicate effective radiation; this design reaches `-24.30 dB` (`VSWR 1.13`).*

![S11 Return Loss](plots/s11_return_loss.png)
![VSWR Plot](plots/vswr_plot.png)

### Input Impedance (Smith Chart) & Far-Field Radiation Pattern
*The Smith Chart verifies the 2.40 GHz locus passes directly through the normalized `50 Ω` center (`1 + j0`), while the far-field pattern confirms a clean broadside beam (`6.86 dBi`) with minimal back-lobe leakage (`18.9 dB F/B`).*

![Smith Chart](plots/smith_chart.png)
![Radiation Pattern](plots/radiation_pattern.png)

---

## 7. 2-Layer KiCad PCB Layout & Manufacturing Outputs

To bridge simulation and physical fabrication with zero manual redrawing error, `gen_kicad_pcb.py` programmatically translates the locked openEMS coordinates into a 2-layer KiCad PCB (`kicad_pcb/patch_24ghz.kicad_pcb`):

* **RF Stackup:** 2-layer **Rogers RO4350B** (`1.524 mm` dielectric core, `35 µm` / 1 oz copper on `F.Cu` and `B.Cu`, **ENIG** gold surface finish for low skin-effect loss and flat SMA soldering).
* **Solder Mask Relief (`F.Mask`):** Solder mask is intentionally removed over the radiating patch and 50 Ω microstrip feed line so green LPI solder mask (`εr ≈ 3.3–3.8`, high loss) does not load the fringing fields and shift resonance downward.
* **50 Ω Edge-Launch SMA Interface (`J1`):** Dedicated edge-launch SMA footprint with **6 through-hole ground-stitching vias** (`0.4 mm` drill / `0.8 mm` pad) tying top and bottom connector ground pads directly to the solid `B.Cu` plane to suppress launch inductance.
* **DRC & Fabrication Package:** Verified with **0 unconnected items** and **0 net-to-net clearance errors** (edge-clearance flags on `J1` pads are expected for an edge-launch connector). Complete Gerber (`.gbr`), job (`.gbrjob`), and Excellon drill (`.drl`) outputs are stored in `kicad_pcb/gerbers/` and packaged in `kicad_pcb/patch_24ghz_gerbers.zip`.

![3D KiCad PCB Render](plots/pcb_3d.png)

---

## 8. Hardware Validation & VNA Lab Test Plan

To correlate a fabricated Rogers RO4350B board directly against `patch_24ghz.s1p` in an RF test lab:

1. **1-Port VNA Calibration (SOL):** Sweep **1.8 GHz – 3.0 GHz** (`1201 points`, `IF BW ≤ 1 kHz`, `-10 dBm` stimulus) and execute a precision Short-Open-Load calibration at the test cable SMA reference plane.
2. **SMA Fixture De-Embedding:** Apply VNA **Port Extension** (electrical delay offset) to shift the measurement reference plane past the SMA connector pin onto the microstrip launch transition.
3. **Return Loss & Impedance Correlation:** Point the antenna toward RF pyramidal absorbers (or open free space away from metal benches), capture S11/VSWR/Smith traces, and overlay the measured `.s1p` against `patch_24ghz.s1p` to quantify any fabrication tolerance shift.
4. **Far-Field Gain & Pattern Measurement:** Mount the Antenna Under Test (AUT) on an azimuth/elevation turntable inside an anechoic chamber beyond the Fraunhofer far-field distance (`R > 2D² / λ`) and characterize E-plane (`φ = 0°`) and H-plane (`φ = 90°`) realized gain via the **Gain-Comparison Method** against a calibrated S-band standard gain horn.

---

## 9. Repository Structure & Reproduction

```text
patch-antenna-24ghz-openems/
├── sim_patch_24ghz.py              # 3D geometry definition & openEMS FDTD solver script
├── finalize_patch.py               # S-parameter post-processing, plotting & .s1p export
├── gen_kicad_pcb.py                # Programmatic KiCad 2-layer PCB layout generator
├── patch_24ghz.s1p                 # Simulated 1-port Touchstone file (1.8–3.0 GHz, 50 Ω)
├── plots/
│   ├── project_overview.png        # End-to-end project workflow infographic
│   ├── sim_3d_view.png             # AppCSXCAD 3D FDTD geometry & rectilinear mesh view
│   ├── s11_return_loss.png         # Simulated S11 return loss curve
│   ├── vswr_plot.png               # Voltage Standing Wave Ratio plot
│   ├── smith_chart.png             # 50 Ω normalized impedance locus
│   ├── radiation_pattern.png       # E-plane / H-plane far-field radiation pattern
│   └── pcb_3d.png                  # 3D ENIG KiCad PCB render
├── kicad_pcb/
│   ├── patch_24ghz.kicad_pcb       # Fabrication-ready 2-layer Rogers RO4350B PCB
│   ├── patch_24ghz_gerbers.zip     # Zipped Gerber + Excellon drill fab bundle
│   └── gerbers/                    # Individual .gbr, .gbrjob & .drl layers
└── README.md
```

### How to Reproduce Locally (Ubuntu / Linux)
```bash
# 1. Activate Python environment with openEMS / CSXCAD bindings
source .venv/bin/activate

# 2. Run 3D FDTD simulation
python3 sim_patch_24ghz.py

# 3. Generate RF plots and Touchstone (.s1p) file
python3 finalize_patch.py

# 4. Generate the exact 2-layer KiCad PCB layout
python3 gen_kicad_pcb.py
```
---

## 10. Author

**Hemanth Narasimhareddy**  
B.E. Electronics & Communication Engineering — Mangalore Institute of Technology & Engineering (MITE)  
Focus Areas: RF & Antenna Design | VLSI / ASIC Physical Design | Embedded Systems

[![GitHub](https://img.shields.io/badge/GitHub-Hemanth--n--reddy-181717?logo=github)](https://github.com/Hemanth-n-reddy)
[![Email](https://img.shields.io/badge/Email-Contact-D14836?logo=gmail&logoColor=white)](hemanthreddy.n1984@gmail.com)

*Open to Aerospace & Defence RF Engineering, VLSI, and Semiconductor Hardware internships and graduate roles.*

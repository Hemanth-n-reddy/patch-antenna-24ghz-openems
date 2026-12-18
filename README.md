# 2.4 GHz Inset-Fed Microstrip Patch Antenna (Rogers RO4350B)

End-to-end RF design, full-wave 3D FDTD simulation (**openEMS**), iterative impedance tuning, and fabrication-ready 2-layer PCB layout (**KiCad**) of a **2.4 GHz microstrip patch antenna** targeting UAV telemetry, tactical data links, and flush-mounted aerospace/defence platforms.

---

## 1. Design Specifications & Final Geometry

Designed on **Rogers RO4350B** (εr = 3.66, tan δ = 0.0037, thickness h = 1.524 mm / 60 mil, ENIG finish) with a 70 mm × 70 mm full copper ground plane and a 50 Ω edge-launch SMA inset feed.

| Parameter | Symbol | Value | Engineering Purpose |
| :--- | :---: | :---: | :--- |
| Substrate Material | — | Rogers RO4350B | Low dielectric loss (tan δ = 0.0037) |
| Substrate Dimensions | Ls × Ws × h | 70.0 × 70.0 × 1.524 mm | Ground plane stability & F/B isolation |
| Patch Width | W | 40.95 mm | Controls radiation efficiency & input impedance |
| Patch Length (Tuned) | L | 28.85 mm | Sets TM10 resonant frequency (2.40 GHz) |
| 50 Ω Feed Line Width | Wf | 3.28 mm | Characteristic impedance Z0 = 50 Ω |
| Inset Feed Depth | y0 | 10.50 mm | Transforms edge impedance (~240 Ω) to 50 Ω |
| Inset Slot Gap | g | 1.00 mm | Isolates feed line from radiating edge fields |

---

## 2. Iterative FDTD Tuning Log (openEMS)

Starting from the analytical Transmission Line Model, full-wave FDTD simulation captured fringing-field extension and inset-slot capacitive loading, converging on 2.400 GHz over 4 iterations:

| Iteration | Patch Length (L) | Inset Depth (y0) | fres (GHz) | Min S11 (dB) | Engineering Action |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **1 (Baseline)** | 32.27 mm | 10.50 mm | 2.202 | -10.5 | Analytical baseline; fringing + inset lowered fres |
| **2 (Freq Shift)** | 29.60 mm | 8.80 mm | 2.360 | -10.0 | Scaled L by f1/f0; shallower inset reduced match |
| **3 (50 Ω Match)** | 29.10 mm | 10.50 mm | 2.380 | -22.0 | Restored inset depth; achieved VSWR 1.17 |
| **4 (Final Locked)** | **28.85 mm** | **10.50 mm** | **2.396** | **-24.30** | Fine-tuned L within 0.17% of 2.400 GHz |

---

## 3. Final Simulated Performance

| Metric | Result | Evaluation |
| :--- | :--- | :--- |
| **Resonant Frequency (fres)** | **2.396 GHz** | -0.17% offset from 2.400 GHz target |
| **Min Return Loss (S11 at fres)** | **-24.30 dB** | VSWR **1.13** (99.6% power transfer) |
| **Return Loss at 2.400 GHz** | **-20.74 dB** | VSWR **1.20** (99.2% power transfer) |
| **-10 dB Impedance Bandwidth** | **36.0 MHz** | 2.378–2.414 GHz (1.50% FBW) |
| **Peak Directivity** | **6.86 dBi** | Clean broadside (0°) radiation lobe |
| **Front-to-Back (F/B) Ratio** | **18.9 dB** | Strong backside rejection |
| **Touchstone Export** | `patch_24ghz.s1p` | 1.8–3.0 GHz (1 MHz step, R = 50 Ω) |

*Design Tradeoff Note:* The 1.50% fractional bandwidth is expected for an electrically thin (0.012 λ0) single-layer patch on εr = 3.66. Bandwidth can be expanded in future revisions via thicker substrates, U-slot loading, or aperture-coupled stacking.

---

## 4. Simulation Results

### Return Loss (S11) & VSWR
![S11 Return Loss](plots/s11_return_loss.png)
![VSWR Plot](plots/vswr_plot.png)

### Input Impedance (Smith Chart) & Far-Field Radiation Pattern
![Smith Chart](plots/smith_chart.png)
![Radiation Pattern](plots/radiation_pattern.png)

---

## 5. 2-Layer KiCad PCB Layout & Manufacturing Outputs

The locked FDTD geometry was programmatically translated into a fabrication-ready 2-layer PCB (`kicad_pcb/patch_24ghz.kicad_pcb`) with exact sub-millimeter alignment:

* **Stackup:** 2-layer Rogers RO4350B (1.524 mm core, 1 oz / 35 µm copper, ENIG surface finish).
* **Solder Mask Relief:** Full `F.Mask` opening over the radiating patch and 50 Ω feed line prevents solder mask dielectric loading from shifting resonance downward.
* **RF Launch:** 50 Ω edge-launch SMA footprint (`J1`) stitched to the solid `B.Cu` ground plane using 6 through-vias (0.4 mm drill / 0.8 mm pad) to minimize ground return inductance.
* **DRC & Fabrication:** 0 unconnected items and 0 net-to-net clearance errors; complete Gerber (`.gbr`) and Excellon drill (`.drl`) files exported in `kicad_pcb/gerbers/` and archived in `kicad_pcb/patch_24ghz_gerbers.zip`.

![3D PCB Render](plots/pcb_3d.png)

---

## 6. Hardware Validation & VNA Test Plan

To verify a fabricated prototype against the simulated `.s1p` model in an RF lab:

1. **VNA Calibration (SOL):** Configure a VNA from 1.8 GHz to 3.0 GHz (1201 points, IF BW ≤ 1 kHz, -10 dBm source power) and perform a 1-port Short-Open-Load calibration at the coaxial cable reference plane.
2. **Fixture De-embedding:** Apply VNA Port Extension to shift the reference plane from the edge-launch SMA connector pin onto the microstrip feed transition.
3. **Return Loss & Impedance Verification:** Measure S11 magnitude, VSWR, and Smith chart trace pointed toward RF absorbers or open space and overlay the measured `.s1p` against `patch_24ghz.s1p`.
4. **Far-Field Radiation & Gain Measurement:** Mount the AUT on an azimuth/elevation positioner inside an anechoic chamber at distance R > 2D²/λ and measure E-plane (φ = 0°) and H-plane (φ = 90°) gain via the Gain-Comparison Method against a calibrated S-band standard gain horn.

---

## 7. Repository Structure & Reproduction

    patch_antenna_24ghz/
    ├── sim_patch_24ghz.py              # 3D geometry & openEMS FDTD solver script
    ├── finalize_patch.py               # Post-processing, plotting & Touchstone export
    ├── gen_kicad_pcb.py                # Programmatic KiCad PCB layout generator
    ├── patch_24ghz.s1p                 # Simulated 1-port S-parameter file (1.8-3.0 GHz)
    ├── plots/
    │   ├── s11_return_loss.png
    │   ├── vswr_plot.png
    │   ├── smith_chart.png
    │   ├── radiation_pattern.png
    │   └── pcb_3d.png
    ├── kicad_pcb/
    │   ├── patch_24ghz.kicad_pcb       # 2-layer Rogers RO4350B KiCad PCB
    │   ├── patch_24ghz_gerbers.zip     # Fab-ready Gerber + Excellon drill bundle
    │   └── gerbers/                    # Individual .gbr & .drl fabrication layers
    └── README.md

Run commands:

    source .venv/bin/activate
    python3 sim_patch_24ghz.py
    python3 finalize_patch.py
    python3 gen_kicad_pcb.py

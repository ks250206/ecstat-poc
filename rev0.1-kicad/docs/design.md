# ECStat 0.1 circuit design / review checklist

## Electrical concept
U1 is TI OPA4192IDR, SOIC-14. Datasheet pin table verified against https://www.ti.com/lit/ds/symlink/opa4192.pdf (p. 5).
U1A is a WE transimpedance amplifier: WE at virtual AGND, R1=1 kΩ, C1=1 nF parallel feedback.
Define I_WE > 0 as conventional current leaving WE toward the cell. I_TIA ≈ R1 I_WE (DC).
U1B buffers RE via R2. E_WE-RE ≈ -RE_BUF (WE error and lead resistance neglected).
U1C inverts I_TIA: I_NEG ≈ -I_TIA (R3=R4=10 kΩ).
U1D drives CE. R5=10 kΩ and C2=100 nF provide local integrating compensation, not an optimized stability network. R6=1 MΩ provides weak DC feedback from CE_DRV to FB_SEL if J4 is open. R6 is not a safety device. It slightly loads the selected buffer.
R9=1 kΩ/≥0.5 W is series passive fault limitation. It reduces compliance: V_CE_DRV = V_CE + I_CE R9. Current is NOT limited to a universally safe value; cell EMF, transient and faults must be considered.
R7/R8 attenuate an ideal low-Z source by 1M/(1M+1k) ≈ 0.999001; calibrate. R10-R12 isolate monitoring outputs; use high impedance external acquisition.
With CV mode feedback = RE_BUF, U1D enforces RE_BUF ≈ SET_IN; E_WE-RE ≈ -SET_IN.
With CC mode feedback = I_NEG, U1D enforces I_NEG ≈ SET_IN; I_WE ≈ -SET_IN/1kΩ.
For either mode increasing CE voltage drives more cathodic WE current and increases RE potential, thus the loop is negative-feedback in a passive dummy cell. This does not guarantee stability for a real electrochemical load.

## Headers and procedure
| Header | Pinout |
| --- | --- |
| J1 | +12V, GND, -12V |
| J2 | WE, RE, CE |
| J3 | GND, VSET, RE_MON, I_MON, CE_MON |
| J4 | RE_BUF, FB_SEL, I_NEG |
| J5 | CE_LIMITED, CE |

Power OFF before changing any shunt or wiring. Start with J4/J5 open, VSET=0, no cell, current-limited isolated supply. For CV, fit J4 1-2; for CC fit 2-3; never both. For OCV remove J4/J5; CE physically open (WE TIA still powered); use dummy cell only and confirm actual current leakage before calling this an OCV instrument. A low-impedance source is required on J3. J3 outputs are bipolar analog; never connect directly to a 0–3.3 V MCU ADC. Use differential or isolated instrument and check ground connections. No earth-referenced multiple supplies without ground-loop analysis.

## Required gates (all pending)
1. Open in KiCad 8+, compare every U1 pin against TI datasheet. Replace/check embedded PCB footprints against official libs and exact mechanical drawings; synchronize PCB from schematic and resolve UUID/path differences if needed.
2. ERC; check netlist against pin-net-map.csv. Power connector pins modeled as source. Inspect schematic readability, pin numbers and labels.
3. DRC including copper-to-edge, courtyard, silk/mask, pad clearances, unrouted nets and via rules. Route report is only a computational draft, not DRC. Improve WE/RE routing, shortest TIA feedback, supply bypass, analog return path, ground plane, shielding/guarding and connector keying; prefer four layers for instrument revision.
4. Verify power-up/down and open-RE behavior, worst-case cell EMF/fault current, resistor dissipation, independent hardware current cutoff, default CE disconnect, ESD, ADC protection and safe external wiring. No real cells before hardware interlock.
5. Simulate real op-amp macromodels with electrode/cable capacitance, load range, phase/gain margin, saturation recovery and both control modes. The behavioral netlist is a topology aid only.
6. Bench dummy-cell check: resistor network (R_CE-RE=100 Ω; R_RE-WE=900 Ω), current-limited supply and oscilloscope. CV VSET=+0.5 V -> RE approx +0.5 V, I_WE ≈ -0.556 mA at steady state; CC VSET=+0.5 V -> I_WE approx -0.5 mA, RE ≈ +0.45 V. Begin at ±50 mV. Check overload and oscillation.
7. Calibrate zero/offset, bipolar gain, linearity, temperature drift, noise, time-domain stability and leakage against a commercial instrument. Specify actual usable current and potential ranges only after measurement.
8. Approve verified procurement BOM and assembly files. Generate Gerbers, drill, CPL, and assembly drawings only after review. Do not submit this revision to fabrication.

## Later stages
- Rev 0.2: integrated bipolar DAC, simultaneous precision ADC, MCU, isolation, auto-range and fail-safe disconnect; choose ADC range and references before PCB.
- Rev 0.3: synchronized low-frequency PEIS/GEIS, calibration via known RC loads; separately engineered high-frequency EIS path if needed. Never infer 1 MHz performance from op-amp GBW.
- Rev 1.0: 4-wire remote sensing, pressure/temperature synchronization and cross-validation for solid-state cells.

## KiCad CLI (run locally)
```sh
cd hardware
kicad-cli sch erc ecstat.kicad_sch -o erc.rpt
kicad-cli sch export netlist ecstat.kicad_sch -o ecstat.net
kicad-cli pcb drc ecstat.kicad_pcb -o drc.rpt
```
Do not suppress reported errors. Inspect the schematic/PCB in the GUI and resolve all findings before producing manufacturing data.

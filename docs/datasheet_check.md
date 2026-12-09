# Datasheet cross-check (rev 0.2)

Every pin assignment and every behaviour this design depends on, checked against the
manufacturer document.

- **Checked on:** 2026-12-08. The OPA2192 and KF2EDGR-3.81-7P rows (CE sense line) were
  added on 2026-12-09. Findings 8–12 and the rows for LM393, 74LVC1G17, SN74LVC1G74 and the
  LEDs were added on 2026-12-09, after an external review (OpenAI Codex) pointed at them; each
  was re-checked here against the document named.
- **Method:** the PDFs were read locally with `pdftotext -layout`. Where a PDF had no text
  layer, a page render was inspected instead.
- **Datasheets are not committed** (licence). Re-fetch each from the doc ID given.
- **EasyEDA symbols:** the pin names (`parts/symbols.json`) were compared with the tables
  below. Pin numbers match unless a row says otherwise.

## Findings that changed the design

| # | Part | Finding (document, section) | Consequence |
|---|---|---|---|
| 1 | TMUX6111 | Switch is ON at SELx = 0. The SEL pins have a 6 MΩ internal pull-down, so every switch is ON at power-up (SCDS383F, Table 7-1 and §8.4). | Replaced by **TMUX6112PWR (C2673384)**. Same pinout, ON at logic 1. |
| 2 | TMUX7211 | This is the "Logic Low" variant. The SEL pins have a 4 MΩ pull-down, so all four ranges are ON at power-up (SCDS416D, Table 4-1 / Table 5-1). | Replaced by **TMUX7212PWR (C5220038)**. Same pinout, ON at logic 1. The 20 mA range is held ON by an external 100 kΩ pull-up. |
| 3 | TMUX7219 | EN is active-high and has an internal 4 MΩ pull-up **to VDD**. SEL has a pull-down. EN = 0 means all switches are off (SCDS407F, Table 4-1, §7.3.4, Table 7-1). | CE_SW gets an external 100 kΩ pull-down, so the CE switch is open whenever the 3.3 V logic is unpowered. SEL is tied to GND, so S1 is used. S2 is tied to GND (§7.4). |
| 4 | TPS3823-33 | RESET# is push-pull (SLVS165O, §4 Device Comparison). It would fight the bidirectional open-drain NRST of the STM32. | Replaced by **TPS3828-33DBVR (C20032)**, which has an open-drain RESET#. |
| 5 | ADS131M04 | Input pins: absolute maximum AGND−1.6 V to AVDD+0.3 V, and **±10 mA** maximum input current (§6.1). The drivers run from ±13 V. | The antialias resistors are 1.5 kΩ instead of the 1 kΩ in Figure 9-1, keeping a railed driver below 10 mA. The ~1 % gain error from Zin = 300 kΩ is calibrated out. |
| 6 | ADS131M04 | Internal 1.2 V reference only, with no reference input. FSR = ±1.2 V / gain. Gain 1 to 4 allows AGND−1.3 V to AVDD (§6.3). | All scaling targets ±1.2 V full scale, with ≥4 % headroom. See `design_calc.md`. |
| 7 | A0515S-2WR3 | Minimum load is ±7 mA (10 %). Load regulation is 7 %. Maximum capacitive load is 220 µF (EVISUN datasheet, product table and Table 1). | The ±13 V LDOs take 11–15 mA of quiescent load, which meets the minimum. Total output capacitance is kept below 220 µF. |
| 8 | KT-0603YG (C2289) | Pin 1 is the cathode and pin 2 the anode (EasyEDA symbol pin names). The red KT-0603R (C2286) is the other way round. LED1 and LED4 had been wired like the red part, so they were reverse-biased and never lit. | LED1 and LED4 swapped: pin 1 to GND, pin 2 to the anode resistor. |
| 9 | ADuM3160 | For full speed, D+ and D− on **each side** need a 24 Ω ±1 % series termination resistor (ADI ADuM3160 Rev. A, PC Board Layout). | R77–R80 (24 Ω ±1 %) added between U3 and J1 / the MCU. |
| 10 | SN74LVC1G74 | Input transition rate Δt/Δv ≤ 10 ns/V at VCC = 3.3 V; the inputs are not Schmitt triggers (SCES794G, Recommended Operating Conditions). PRE̅ was driven by the 10 kΩ × 1 µF power-on ramp (milliseconds). CLK (FLT_CLR) floated while the MCU was in reset, so a rising edge could clear the latch. | FAULT_N reaches PRE̅ through a 74LVC1G17 Schmitt buffer (U29). FLT_CLR has a 100 kΩ pull-down (R85). |
| 11 | DAC8563 | VREFIN/VREFOUT must stay within −0.3 V … AVDD + 0.3 V (SLAS719E, Absolute Maximum Ratings). The REF5025 ran from P13V and the DAC from 3V3_A, so the reference could stay at 2.5 V while AVDD fell. | REF5025 now runs from 3V3_A, the DAC supply (VIN ≥ VOUT + 0.2 V = 2.7 V, SBOS410). The ±13 V rails are monitored (LM393, U28) into FAULT_N. |
| 12 | LM339 + protection resistors | Input offset ±5 mV max at 25 °C, ±9 mV over 0 … 70 °C (SLCS006Z, LM339 Electrical Characteristics). With ±1 % resistors the trip points moved to 5.1 … 8.2 V of cell voltage. | Level-shift and ladder resistors are ±0.1 %. Worst case at 25 °C, with the TL431 at ±0.5 %: 102 … 119 % of range and ±6.14 … 7.16 V (`design_calc.md`). The 0 … 70 °C case is still open (below). |

## Pin / behaviour verification

| Part (LCSC) | Item | Datasheet | Symbol |
|---|---|---|---|
| OPA192IDR (C2861286) | 2 −IN, 3 +IN, 4 V−, 6 OUT, 7 V+, 1/5/8 NC. IB ±5 pA typ / ±20 pA max. VOS ±25 µV. ISC ±65 mA. GBW 10 MHz. 20 V/µs (SBOS620, §6.5) | ✓ | ✓ |
| OPA2140AIDR (C335586) | Dual pinout. IB ±0.5 pA typ / ±10 pA max at 25 °C, ±3 nA max at 125 °C. VOS ±120 µV. ISC +36 / −30 mA (SBOS498, §6.5) | ✓ | ✓ (sub-parts .1/.2) |
| OPA4192IDR (C2057908) | Quad pinout 1 OUTA … 4 V+, 11 V−, 14 OUTD | ✓ | ✓ |
| OPA2192IDR (C110074) | SOIC-8: 1 OUT A, 2 −IN A, 3 +IN A, 4 V−, 5 +IN B, 6 −IN B, 7 OUT B, 8 V+. IB ±5 pA typ / ±20 pA max at 25 °C. VOS ±25 µV max. IQ 1.2 mA max per amplifier. ISC ±65 mA (SBOS620E, Pin Functions and §7.5) | ✓ | ✓ (VINA+/VINA−/VOUTA … VDD/VSS) |
| KF2EDGR-3.81-7P (C441187) | 7 positions, 3.81 mm pitch, pluggable, through-hole. Same series as the 6-position part it replaces. Footprint: pads 1–7 in one row at 150 mil (3.81 mm), all round (Ø2.4 mm, 1.6 mm hole), so pin 1 has no square pad; the silkscreen is the only pin-1 mark | no PDF read: pitch and pin order taken from the EasyEDA footprint (PCB probe) | numeric pins only |
| ADS131M04IPWR (C2862562) | TSSOP-20 pin table. CAP needs 220 nF to DGND. AVDD and DVDD each need 1 µF. CLKIN 0.3–8.4 MHz in HR mode. Startup 0.5 ms. VREF 1.2 V ±0.1 %, 7.5 / 20 ppm/°C (SBAS788, Table 5-1, §6.3, §6.5) | ✓ | ✓ |
| DAC8563SDGSR (C1554729) | At power-up the internal reference is **disabled** and gain = 1. A DACx63 powers up at **mid-scale**. CLR is falling-edge and sets mid-scale. LDAC is tied low for synchronous mode. Output range 0–AVDD (SLAS719E, Pin Functions, §8.4 Gain registers, Table 17) | ✓ | ✓ |
| REF5025AIDGKR (C2156492) | 2 VIN, 4 GND, 5 TRIM/NR, 6 VOUT, 3 TEMP. A grade: ±0.1 %, 8 ppm/°C, VIN ≤ 18 V. CL 1–100 µF. TEMP 2.64 mV/°C (SBOS410O, Tables 4-2, 6.3, 6.5) | ✓ | ✓ |
| TMUX6112PWR (C2673384) | Pin table identical to TMUX6111 (SCDS383F, Table 5-1). ON at SEL = 1. RON ≈ 120 Ω. IS(OFF) 5 pA typ / 20 pA max at 25 °C. VIH 2.0 V | ✓ | to probe |
| TMUX7212PWR (C5220038) | Pin table identical to TMUX7211 (SCDS416D, Table 5-1). ON at SEL = 1. RON ≈ 2 Ω. IDC 220 mA (TSSOP, ±15 V). VIH 1.3 V | ✓ | to probe |
| TMUX7219DGKR (C2862901) | 1 D, 2 S1, 3 GND, 4 VDD, 5 EN, 6 SEL, 7 VSS, 8 S2. IDC 330 mA (DGK, ±15 V) | ✓ | ✓ |
| TPS7A4901DGNR (C16430) | VFB 1.185 V. R1 = R2·(VOUT/VFB − 1). Divider current ≥ 5 µA. COUT ≥ 2.2 µF. EN may be tied to IN (SBVS121E, §9.1.1) | ✓ | ✓ |
| TPS7A3001DGNR (C33835) | VFB −1.176 V. Same divider equation. EN may be tied to IN (\|VEN\| ≤ \|VIN\|). PowerPAD goes to GND (SBVS125D, Pin Functions, §11) | ✓ | ✓ |
| LM393DR2G (C7955) | 1 OUT A, 2 −IN A, 3 +IN A, 4 GND, 5 +IN B, 6 −IN B, 7 OUT B, 8 VCC. Open-collector outputs, so they wire-OR into FAULT_N | standard dual-comparator pinout; onsemi PDF not re-read | ✓ (OUT/A, IN/A/2 = −A, …) |
| 74LVC1G17W5-7 (C151394) | SOT-25: 1 NC, 2 A, 3 GND, 4 Y, 5 VCC. Schmitt-trigger input | symbol pin names; Diodes Inc. PDF not re-read | ✓ |
| SN74LVC1G74DCUR (C70285) | 1 CLK, 2 D, 3 Q̅, 4 GND, 5 Q, 6 CLR̅, 7 PRE̅, 8 VCC. Δt/Δv ≤ 10 ns/V at 3.3 V (SCES794G, Pin Functions and Recommended Operating Conditions) | ✓ | ✓ |
| KT-0603YG (C2289) / KT-0603R (C2286) | YG: pin 1 cathode, pin 2 anode. R: pin 1 anode, pin 2 cathode | symbol pin names | ✓ |
| TL431BCDBZR (C6971) | DBZ: 1 CATHODE, 2 REF, 3 ANODE (TL432 is different). Imin ≤ 1 mA (SLVS543S, Table 5-1) | ✓ | ✓ |
| LM339DR (C7948) | Pin 1 is the output of the comparator whose inputs are pins 6/7. Pin 2 pairs with 4/5, 14 with 8/9, 13 with 10/11. VICR up to VCC−2 V over temperature (SLCS006, Table 5-1, §6.5) | ✓ | ✓ (naming differs, pairing identical) |
| HFD4/5-SR (C64399) | Bottom-view wiring, de-energized: coil 1(+)/8(−), **polarized**. Pole 1: COM 3, NC 2, NO 4. Pole 2: COM 6, NC 7, NO 5. 178 Ω, 140 mW, pick-up ≤ 3.75 V, drop-out ≥ 0.5 V, 3 ms. AgNi + Au contacts (Hongfa HFD4 2024 Rev 1.00, p.67–70) | ✓ (page render) | numeric pins only |
| BAV199,215 (C40919) | 1 = A1, 2 = K2, 3 = K1 + A2 (series pair). IR 3 pA typ / 5 nA max at 75 V (Nexperia BAV199, Table 2, §8) | ✓ | numeric pins only |
| TS-1187A-B-A-B (C318884) | A–B and C–D are bonded pairs. The switch is between the pairs (XKB drawing TS-1187A-X-X-X) | ✓ (page render) | A/B/C/D = 1/2/3/4 |
| A0515S-2WR3 (C7465204) | 1 Vin, 2 GND, 4 −Vo, 5 0V, 6 +Vo. Cout 1 µF/25 V recommended | ✓ | ✓ |
| B0505S-1WR3 (C5183119) | 1 −Vin, 2 +Vin, 3 −Vout (0V), 4 +Vout. Cin 4.7 µF, Cout 10 µF (HLK-B_S-1WR3, p.4) | ✓ (page render) | ✓ |
| ADuM3160BRWZ-RL (C284149) | Side 1 (UD±) is upstream (host). PDEN and SPU go to VDD1. SPD goes to VDD2. PIN goes to VDD2 for enumeration at power-up. With a 5 V VBUSx, VDDx is the internal 3.3 V output and needs a bypass (ADI ADuM3160 Rev A, Table 9) | ✓ | ✓ |
| TPS2553DBVR (C55266) | EN active-high, pin 3. RILIM 49.9 kΩ gives IOS 475–565 mA (SLVS841, Table 5-1, §6.5) | ✓ | ✓ |
| TPS3828-33DBVR (C20032) | Open-drain RESET#, pin 1. WDI is pin 4. MR# has an internal pull-up (SLVS165O) | ✓ | to probe |
| USBLC6-2SC6 (C7519) | 1/6 I/O1, 3/4 I/O2, 2 GND, 5 VBUS | ✓ | ✓ |
| 1C208000BC0R (C57131) | 8 MHz, CL 12 pF, ±20 ppm | ✓ | ✓ |
| STM32G431CBT6 (C529355) | LQFP48 names taken from the symbol. SPI1 = PA5/6/7 (AF5). SPI2 = PB13/14/15. MCO = PA8. USB = PA11/12. BOOT0 = PB8. UCPD dead-battery pins are PA9/PA10 → PB4/PB6, so no safety-critical line uses PB4/PB6 (DS12589, Table 13) | ✓ | ✓ |

## Not verifiable from the documents (open)

- BAV199 leakage at the actual reverse bias (~13 V) is only given as a typical curve. The
  electrometer input bias budget assumes ≤ 50 pA worst case at 25 °C. This must be measured.
- **ADS131M04 negative input clamp (review A4).** The inputs have no ESD diode to AGND; a
  negative input is clamped only by the reverse breakdown of the diode to AVDD, and must stay
  above AGND − 1.6 V (SBAS890D, §6.1 and §8.3.1). A driver railed at −13 V behind the 1.5 kΩ
  antialias resistor exceeds that. An external clamp is still to be designed.
- **LM339 offset over temperature.** At ±9 mV (0 … 70 °C) the trip points spread to
  98 … 123 % of range and ±5.90 … 7.41 V; the 25 °C limits hold only for a board near room
  temperature. The LM339B (±5.5 mV over −40 … 85 °C, same pinout, SLCS006Z §6.7) would keep
  them; JLCPCB stocks only a few hundred in SOIC-14 (C22416291, 2026-12-09).
- HFD4 thermal EMF is not specified. A µV-level offset is possible in OCV measurement.
  It is removed by offset calibration with the dummy cell.

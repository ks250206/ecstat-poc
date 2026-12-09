#!/usr/bin/env python3
"""ECStat rev0.2 netlist: the single source of truth for the EasyEDA Pro design.

Everything the EasyEDA generator scripts place and wire comes from here:
components (LCSC part or passive spec), value, sheet and pin -> net mapping.

    python3 scripts/design.py            # summary + sanity checks
    python3 scripts/design.py --json out # dump netlist JSON for the JS generator

Passives are given as specs (kind, value, package, tolerance ...).  The LCSC code
for each spec is resolved by resolve_passives.py and cached in
parts/passives.json, so the netlist stays readable and the part
choice stays reproducible.

Pin numbers are the EasyEDA symbol pin numbers (== footprint pad numbers),
which were cross-checked against the datasheets in docs/datasheet_check.md.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Comp:
    ref: str
    value: str
    sheet: str
    pins: dict[str, str]                 # pin number -> net ("" = no connect)
    lcsc: str | None = None              # explicit LCSC code (ICs, connectors, ...)
    spec: dict | None = None             # passive spec, resolved to LCSC later
    note: str = ""
    dnp: bool = False


COMPS: list[Comp] = []
_counters: dict[str, int] = collections.defaultdict(int)


def _ref(prefix: str) -> str:
    _counters[prefix] += 1
    return f"{prefix}{_counters[prefix]}"


def part(prefix, lcsc, value, sheet, pins, note="", dnp=False):
    c = Comp(_ref(prefix), value, sheet, {str(k): v for k, v in pins.items()}, lcsc=lcsc, note=note, dnp=dnp)
    COMPS.append(c)
    return c


def R(value, a, b, sheet, pkg="0603", tol="1%", note=""):
    spec = {"kind": "R", "value": value, "pkg": pkg, "tol": tol}
    if tol == "0.1%":
        spec["tc"] = "25ppm"
    c = Comp(_ref("R"), value, sheet, {"1": a, "2": b}, spec=spec, note=note)
    COMPS.append(c)
    return c


def C(value, a, b, sheet, pkg="0603", diel="X7R", volt="25V", note=""):
    c = Comp(_ref("C"), value, sheet, {"1": a, "2": b},
             spec={"kind": "C", "value": value, "pkg": pkg, "diel": diel, "volt": volt}, note=note)
    COMPS.append(c)
    return c


def FB(a, b, sheet, note=""):
    c = Comp(_ref("FB"), "600R@100MHz", sheet, {"1": a, "2": b},
             spec={"kind": "FB", "value": "600R", "pkg": "0603"}, note=note)
    COMPS.append(c)
    return c


def decouple(net, sheet, values=("100nF",), gnd="GND"):
    for v in values:
        if v in ("10uF",):
            C(v, net, gnd, sheet, pkg="0805")
        else:
            C(v, net, gnd, sheet)


# ------------------------------------------------------------------ LCSC parts
P = dict(
    OPA192="C2861286", OPA2140="C335586", OPA4192="C2057908", ADS131M04="C2862562",
    DAC8563="C1554729", REF5025="C2156492", TMUX7212="C5220038", TMUX6112="C2673384",
    TMUX7219="C2862901", STM32G431="C529355", ADUM3160="C284149", A0515S="C7465204",
    B0505S="C5183119", TPS7A4901="C16430", TPS7A3001="C33835", TLV75733="C485517",
    TPS7A2033="C2862740", HFD4_5="C64399", LM339="C7948", LVC1G74="C70285",
    LVC1G08="C7666", TPS3828="C20032", TL431="C6971", AO3400A="C20917", BAV199="C40919",
    USBLC6="C7519", USBC="C165948", TPS2553="C55266", KF7P="C441187", KF2P="C441182",
    XTAL8M="C57131", TACT="C318884", HDR1X6="C37208", LED_R="C2286", LED_G="C2289", D1N4148W="C81598",
    OPA2192="C110074", LM393="C7955", LVC1G17="C151394",
    LM2901B="C20345483", LM2903B="C2869804", TLV9004="C2058050", TLV431="C56765", LTV357="C119091",
    LVC1G27="C128410", LVC1G32="C10096",
)

# ============================================================== USB + isolation
S = "USB_ISO"
part("J", P["USBC"], "USB-C", S, {
    "A4B9": "VBUS_USB", "B4A9": "VBUS_USB", "A1B12": "GND_USB", "B1A12": "GND_USB",
    "A5": "CC1", "B5": "CC2", "A6": "USB_DP_C", "B6": "USB_DP_C", "A7": "USB_DM_C", "B7": "USB_DM_C",
    "A8": "", "B8": "", "1": "GND_USB", "2": "GND_USB", "3": "GND_USB", "4": "GND_USB"},
    note="USB 2.0 FS device, 5.1k Rd on CC1/CC2")
R("5.1k", "CC1", "GND_USB", S)
R("5.1k", "CC2", "GND_USB", S)
part("U", P["USBLC6"], "USBLC6-2SC6", S, {"1": "USB_DP_C", "6": "USB_DP_C", "3": "USB_DM_C", "4": "USB_DM_C",
                                         "2": "GND_USB", "5": "VBUS_USB"})
part("U", P["TPS2553"], "TPS2553 520mA", S, {"1": "VBUS_USB", "2": "GND_USB", "3": "VBUS_USB",
                                             "4": "USB_FLT_N", "5": "ILIM", "6": "VBUS_P"},
     note="RILIM 49.9k -> 475..565 mA")
R("49.9k", "ILIM", "GND_USB", S)
R("100k", "USB_FLT_N", "VBUS_P", S)
C("1uF", "VBUS_USB", "GND_USB", S)
C("10uF", "VBUS_P", "GND_USB", S, pkg="0805")
part("U", P["ADUM3160"], "ADuM3160", S, {
    "1": "VBUS_P", "2": "GND_USB", "3": "ADUM_VDD1", "4": "ADUM_VDD1", "5": "ADUM_VDD1",
    "6": "UD_N", "7": "UD_P", "8": "GND_USB", "9": "GND", "10": "DD_P", "11": "DD_N",
    "12": "ADUM_VDD2", "13": "ADUM_VDD2", "14": "ADUM_VDD2", "15": "GND", "16": "5V_ISO"},
    note="side1 = host (upstream), side2 = MCU; full speed (SPU/SPD high), PIN high")
C("100nF", "VBUS_P", "GND_USB", S)
C("1uF", "ADUM_VDD1", "GND_USB", S)
C("100nF", "ADUM_VDD1", "GND_USB", S)
C("100nF", "5V_ISO", "GND", S)
C("1uF", "ADUM_VDD2", "GND", S)
C("100nF", "ADUM_VDD2", "GND", S)
# isolated DC-DC modules
part("PS", P["A0515S"], "A0515S-2WR3", S, {"1": "VBUS_A", "2": "GND_USB", "4": "N15V_RAW", "5": "GND",
                                           "6": "P15V_RAW"},
     note="2 W, +-15 V, 1.5 kV isolation; fed through the second TPS2553 (off until the MCU sets ANA_EN)")
C("4.7uF", "VBUS_A", "GND_USB", S, pkg="0805")
C("1uF", "P15V_RAW", "GND", S, volt="50V")
C("1uF", "N15V_RAW", "GND", S, volt="50V")
FB("P15V_RAW", "P15V_F", S)
FB("N15V_RAW", "N15V_F", S)
part("PS", P["B0505S"], "B0505S-1WR3", S, {"1": "GND_USB", "2": "VBUS_P", "3": "GND", "4": "5V_ISO_RAW"},
     note="1 W, 5 V isolated logic + relays")
C("4.7uF", "VBUS_P", "GND_USB", S, pkg="0805")
C("10uF", "5V_ISO_RAW", "GND", S, pkg="0805")
FB("5V_ISO_RAW", "5V_ISO", S)
C("10uF", "5V_ISO", "GND", S, pkg="0805")

# ============================================================== regulators
S = "POWER"
part("U", P["TPS7A4901"], "TPS7A4901 +13V", S, {"8": "P15V_F", "5": "P15V_F", "1": "P13V", "2": "FB_P13",
                                                "6": "NR_P13", "4": "GND", "9": "GND", "3": "", "7": ""})
R("100k", "P13V", "FB_P13", S, note="VOUT = 1.185*(1+100k/10k) = 13.04 V")
R("10k", "FB_P13", "GND", S)
C("10nF", "NR_P13", "GND", S)  # LDO caps 1206: >=2.2 uF effective at 13-15 V DC bias
C("10uF", "P15V_F", "GND", S, pkg="1206", volt="25V")
C("10uF", "P13V", "GND", S, pkg="1206", volt="25V")
part("U", P["TPS7A3001"], "TPS7A3001 -13V", S, {"8": "N15V_F", "5": "N15V_F", "1": "N13V", "2": "FB_N13",
                                                "6": "NR_N13", "4": "GND", "9": "GND", "3": "", "7": ""})
R("100k", "N13V", "FB_N13", S, note="VOUT = -1.176*(1+100k/10k) = -12.94 V")
R("10k", "FB_N13", "GND", S)
C("10nF", "NR_N13", "GND", S)
C("10uF", "N15V_F", "GND", S, pkg="1206", volt="25V")
C("10uF", "N13V", "GND", S, pkg="1206", volt="25V")
part("U", P["TLV75733"], "TLV75733 3V3_D", S, {"1": "5V_ISO", "3": "5V_ISO", "2": "GND", "5": "3V3_D", "4": ""})
C("1uF", "5V_ISO", "GND", S)
C("1uF", "3V3_D", "GND", S)
part("U", P["TPS7A2033"], "TPS7A2033 3V3_A", S, {"1": "5V_ISO", "3": "5V_ISO", "2": "GND", "5": "3V3_A", "4": ""})
C("1uF", "5V_ISO", "GND", S)
C("1uF", "3V3_A", "GND", S)
R("1k", "3V3_D", "LED_PWR", S)
part("LED", P["LED_G"], "PWR green", S, {"1": "GND", "2": "LED_PWR"},
     note="KT-0603YG: pin 1 = K, pin 2 = A (KT-0603R red is the other way round)")

# ============================================================== reference + DAC
S = "REF_DAC"
part("U", P["REF5025"], "REF5025A", S, {"2": "3V3_A", "4": "GND", "6": "VREF2V5", "5": "REF_NR",
                                        "3": "", "1": "", "7": "", "8": ""},
     note="VIN = 3V3_A (min 2.7 V), the DAC8563 supply: VREF stays below AVDD + 0.3 V while both ramp")
C("1uF", "3V3_A", "GND", S)
C("10uF", "VREF2V5", "GND", S, pkg="0805", volt="16V")
C("1uF", "REF_NR", "GND", S)
part("U", P["DAC8563"], "DAC8563", S, {"1": "DAC_A", "2": "DAC_B", "3": "GND", "4": "GND", "5": "DAC_CLR",
                                       "6": "DAC_SYNC", "7": "DAC_SCK", "8": "DAC_DIN", "9": "3V3_A",
                                       "10": "VREF2V5"},
     note="internal ref off at POR (default), gain 1, mid-scale at POR; LDAC low = synchronous update")
R("10k", "DAC_CLR", "3V3_A", S)
C("100nF", "3V3_A", "GND", S)
C("1uF", "3V3_A", "GND", S)
C("100nF", "VREF2V5", "GND", S)

# ============================================================== control amplifier
S = "CONTROL"
part("U", P["OPA192"], "OPA192 CA", S, {"2": "SUM", "3": "GND", "6": "CA_OUT", "7": "P13V", "4": "N13V",
                                        "1": "", "5": "", "8": ""}, note="control amplifier (integrator)")
decouple("P13V", S)
decouple("N13V", S)
R("49.9k", "DAC_A", "SUM", S, pkg="0805", tol="0.1%", note="coarse setpoint")
R("806k", "DAC_B", "SUM", S, pkg="0805", tol="0.1%", note="fine setpoint / EIS injection")
R("93.1k", "VREFN2V5", "SUM", S, pkg="0603", tol="0.1%", note="offset: mid-scale -> 0 V / 0 A (0805 0.1% not stocked)")
C("4.7pF", "CA_OUT", "SUM", S, diel="C0G", volt="50V", note="base compensation (S0)")
R("1.5M", "CA_OUT", "PZ", S, note="PI zero resistor Rz = 5*R_P/k; shorted by SEL_RZ (integrator)")
C("100pF", "PZ", "CC2N", S, diel="C0G", volt="50V", note="S1")
C("1nF", "PZ", "CC3N", S, diel="C0G", volt="50V", note="S2")
C("10nF", "PZ", "CC4N", S, diel="C0G", volt="50V", note="S3")
C("100nF", "PZ", "CC5N", S, pkg="1206", diel="C0G", volt="50V", note="S4")
R("49.9k", "E_RE", "FBP_N", S, pkg="0805", tol="0.1%", note="potentiostatic feedback")
R("49.9k", "I_FB", "FBG_N", S, pkg="0805", tol="0.1%", note="galvanostatic feedback")
R("301k", "CA_OUT", "FBL_N", S, note="LOCAL (OCV/standby) feedback")
part("U", P["TMUX6112"], "TMUX6112 FB select", S, {
    "1": "SEL_P", "2": "SUM", "3": "FBP_N", "16": "SEL_G", "15": "SUM", "14": "FBG_N",
    "9": "SEL_LOC", "10": "SUM", "11": "FBL_N", "8": "SEL_CC2", "7": "SUM", "6": "CC2N",
    "13": "P13V", "4": "N13V", "5": "GND", "12": ""}, note="ON at SEL=1")
part("U", P["TMUX6112"], "TMUX6112 comp select", S, {
    "1": "SEL_CC3", "2": "SUM", "3": "CC3N", "16": "SEL_CC4", "15": "SUM", "14": "CC4N",
    "9": "SEL_CC5", "10": "SUM", "11": "CC5N", "8": "SEL_RZ", "7": "PZ", "6": "CA_OUT",
    "13": "P13V", "4": "N13V", "5": "GND", "12": ""}, note="ch4 shorts Rz (pure integrator)")
decouple("P13V", S)
decouple("N13V", S)
R("100k", "SEL_LOC", "3V3_D", S, note="LOCAL feedback ON by default (bumpless start)")
R("100k", "SEL_RZ", "3V3_D", S, note="Rz shorted by default (integrator)")
R("22", "CA_OUT", "CE_R", S, pkg="0805", note="CE isolation resistor")
part("U", P["TMUX7219"], "TMUX7219 CE switch", S, {"1": "CE_INT", "2": "CE_R", "3": "GND", "4": "P13V",
                                                   "5": "CE_SW", "6": "GND", "7": "N13V", "8": "GND"},
     note="EN=CE_SW (internal pull-up to VDD overridden by 100k pull-down), SEL=0 -> S1")
R("100k", "CE_SW", "GND", S)
decouple("P13V", S)
decouple("N13V", S)
R("100k", "CA_OUT", "CE_MON", S, note="CE monitor 1/12")
R("9.09k", "CE_MON", "GND", S)

# ============================================================== electrometer
S = "ELECTROMETER"
part("U", P["OPA2140"], "OPA2140 electrometer", S, {"3": "RE_P", "2": "RE_BUF", "1": "RE_BUF",
                                                    "5": "WES_P", "6": "WES_BUF", "7": "WES_BUF",
                                                    "8": "P13V", "4": "N13V"})
decouple("P13V", S)
decouple("N13V", S)
R("1k", "RE_INT", "RE_P", S, note="input protection")
part("D", P["BAV199"], "BAV199", S, {"3": "RE_P", "1": "N13V", "2": "P13V"}, note="low-leakage clamp")
R("1k", "WES_INT", "WES_P", S)
part("D", P["BAV199"], "BAV199", S, {"3": "WES_P", "1": "N13V", "2": "P13V"})
R("100", "RE_BUF", "GUARD_T", S, note="driven guard / shield")
# difference amplifier (OPA4192 section A): E_RE = (10k/60.4k)(RE - WES)
R("60.4k", "RE_BUF", "DA_P", S, pkg="0805", tol="0.1%")
R("10k", "DA_P", "GND", S, pkg="0805", tol="0.1%")
R("60.4k", "WES_BUF", "DA_N", S, pkg="0805", tol="0.1%")
R("10k", "E_RE", "DA_N", S, pkg="0805", tol="0.1%")
part("U", P["OPA4192"], "OPA4192 (A diff, B sense, C inv, D vref inv)", S, {
    "3": "DA_P", "2": "DA_N", "1": "E_RE",
    "5": "I_SENSE", "6": "IV_RAW", "7": "IV_RAW",
    "10": "GND", "9": "INV_N", "8": "I_FB",
    "12": "GND", "13": "VRI_N", "14": "VREFN2V5",
    "4": "P13V", "11": "N13V"})
decouple("P13V", S)
decouple("N13V", S)
# section C: I_FB = -IV_RAW ; section D: VREFN2V5 = -VREF2V5
R("10k", "IV_RAW", "INV_N", S, pkg="0805", tol="0.1%")
R("10k", "INV_N", "I_FB", S, pkg="0805", tol="0.1%")
R("10k", "VREF2V5", "VRI_N", S, pkg="0805", tol="0.1%")
R("10k", "VRI_N", "VREFN2V5", S, pkg="0805", tol="0.1%")

# ============================================================== TIA + ranges
S = "TIA"
part("U", P["OPA192"], "OPA192 TIA", S, {"2": "WE_SUM", "3": "GND", "6": "TIA_OUT", "7": "P13V", "4": "N13V",
                                         "1": "", "5": "", "8": ""})
decouple("P13V", S)
decouple("N13V", S)
part("D", P["BAV199"], "BAV199", S, {"3": "WE_SUM", "1": "GND", "2": "GND"}, note="+-0.6 V clamp of WE summing node")
RANGE_DEF = [("49.9", "100nF", "X7R"), ("499", "10nF", "C0G"), ("4.99k", "1nF", "C0G"), ("49.9k", "100pF", "C0G")]
for i, (rf, cf, diel) in enumerate(RANGE_DEF):
    R(rf, "WE_SUM", f"RF{i}", S, pkg="0805", tol="0.1%", note=f"range {i}")
    C(cf, "WE_SUM", f"RF{i}", S, pkg="0805" if cf == "100nF" else "0603", diel=diel, volt="50V")
part("U", P["TMUX7212"], "TMUX7212 range force", S, {
    "1": "RNG0", "2": "RF0", "3": "TIA_OUT", "16": "RNG1", "15": "RF1", "14": "TIA_OUT",
    "9": "RNG2", "10": "RF2", "11": "TIA_OUT", "8": "RNG3", "7": "RF3", "6": "TIA_OUT",
    "13": "P13V", "4": "N13V", "5": "GND", "12": ""}, note="force path, ON at SEL=1")
part("U", P["TMUX6112"], "TMUX6112 range sense", S, {
    "1": "RNG0", "2": "I_SENSE", "3": "RF0", "16": "RNG1", "15": "I_SENSE", "14": "RF1",
    "9": "RNG2", "10": "I_SENSE", "11": "RF2", "8": "RNG3", "7": "I_SENSE", "6": "RF3",
    "13": "P13V", "4": "N13V", "5": "GND", "12": ""}, note="Kelvin sense path")
decouple("P13V", S)
decouple("N13V", S)
R("100k", "RNG0_REQ", "3V3_D", S, note="20 mA range ON by default")

# ============================================================== ADC
S = "ADC"
part("U", P["ADS131M04"], "ADS131M04", S, {
    "1": "3V3_A", "2": "GND", "3": "ADC0P", "4": "ADC0N", "5": "ADC1N", "6": "ADC1P", "7": "ADC2P",
    "8": "ADC2N", "9": "ADC3N", "10": "ADC3P", "11": "ADC_SYNC", "12": "ADC_CS", "13": "ADC_DRDY",
    "14": "SPI1_SCK", "15": "SPI1_MISO", "16": "SPI1_MOSI", "17": "ADC_CLK", "18": "ADC_CAP",
    "19": "GND", "20": "3V3_D"}, note="CH0 E_RE, CH1 IV_RAW, CH2 CE_MON, CH3 E_CE (through the TLV9004 buffers); "
          "SYNC/RESET on PA15 (ADC_SYNC): reset with MCO running")
C("1uF", "3V3_A", "GND", S)
C("100nF", "3V3_A", "GND", S)
C("1uF", "3V3_D", "GND", S)
C("100nF", "3V3_D", "GND", S)
C("220nF", "ADC_CAP", "GND", S)
for ch, sig in enumerate(["E_RE", "IV_RAW", "CE_MON", "E_CE"]):
    R("1.5k", f"ADB{ch}", f"ADC{ch}P", S, note=f"antialias ({sig} via the TLV9004 buffer)")
    R("1.5k", "GND", f"ADC{ch}N", S)
    C("10nF", f"ADC{ch}P", f"ADC{ch}N", S, diel="C0G", volt="50V")
R("33", "MCO", "ADC_CLK", S, note="8 MHz from MCU MCO (HSE)")

# ============================================================== protection + safety logic
S = "PROTECT"
part("U", P["LM2901B"], "LM2901B window comparators", S, {
    "3": "5V_ISO", "12": "GND",
    "1": "FAULT_N", "6": "XI", "7": "TH_HI",          # I high: XI > TH_HI
    "2": "FAULT_N", "4": "TH_LO", "5": "XI",          # I low : XI < TH_LO
    "14": "FAULT_N", "8": "XE", "9": "TH_HI",         # E high
    "13": "FAULT_N", "10": "TH_LO", "11": "XE"})      # E low
decouple("5V_ISO", S)
part("U", P["TL431"], "TL431 2.495V", S, {"1": "VT431", "2": "VT431", "3": "GND"})
R("1k", "5V_ISO", "VT431", S)
# level shift X = 0.0993*S + 1.5013 (S in +-13 V -> X in 0.21..2.79 V, inside LM339 VICR at 5 V)
# 0.1 %: the trip points are a small difference on a 1.5 V offset, so 1 % parts moved them to 5.1 ... 8.2 V
for sig, x in (("IV_RAW", "XI"), ("E_RE", "XE")):
    R("100k", sig, x, S, tol="0.1%")
    R("16.5k", "VT431", x, S, tol="0.1%")
    R("33.2k", x, "GND", S, tol="0.1%")
    C("10nF", x, "GND", S, note="~100 us filter")
# threshold ladder (values from design_calc.py)
R("11.3k", "VT431", "TH_HI", S, tol="0.1%")
R("2.8k", "TH_HI", "TH_LO", S, tol="0.1%")
R("17.8k", "TH_LO", "GND", S, tol="0.1%")
C("100nF", "TH_HI", "GND", S)
C("100nF", "TH_LO", "GND", S)

# fault latch and interlock gates (own schematic page: PROTECT no longer fits an A3 frame)
S = "FAULT"
R("10k", "FAULT_N", "3V3_D", S)
C("1uF", "FAULT_N", "GND", S, note="power-on: holds FAULT_N low ~10 ms -> latch set at power-up")
part("SW", P["TACT"], "E-STOP", S, {"1": "FAULT_N", "2": "FAULT_N", "3": "GND", "4": "GND"})
part("U", P["LVC1G74"], "fault latch", S, {"1": "FLT_CLR", "2": "GND", "3": "FLT_OK", "4": "GND", "5": "FLT_Q",
                                           "6": "3V3_D", "7": "FLT_PRE_N", "8": "3V3_D"},
     note="PRE#=FLT_PRE_N (FAULT_N through the Schmitt buffer) sets Q (fault); rising FLT_CLR clocks D=0 to clear")
decouple("3V3_D", S)
R("1k", "FLT_Q", "LED_FLT", S)
part("LED", P["LED_R"], "FAULT red", S, {"1": "LED_FLT", "2": "GND"})
part("U", P["LVC1G08"], "CELL_ON = FLT_OK & CELL_EN", S, {"1": "FLT_OK", "2": "CELL_EN", "4": "CELL_ON",
                                                          "5": "3V3_D", "3": "GND"})
decouple("3V3_D", S)
part("U", P["LVC1G08"], "CE_SW = FLT_OK & CE_EN", S, {"1": "FLT_OK", "2": "CE_EN", "4": "CE_SW",
                                                      "5": "3V3_D", "3": "GND"})
decouple("3V3_D", S)
R("100k", "CELL_EN", "GND", S)
R("100k", "CE_EN", "GND", S)

# ============================================================== relays, dummy cell, connector
S = "RELAY_CELL"
part("Q", P["AO3400A"], "AO3400A K1 hold", S, {"1": "K1_G", "2": "GND", "3": "K1_HLD"},
     note="hold path through the 33 Ohm resistor; Q2 adds the full-voltage pull-in pulse")
R("100", "CELL_ON", "K1_G", S)
R("100k", "K1_G", "GND", S)
# The coils hang on 5V_ISO_RAW, ahead of FB3: their pull-in current and switching steps then share no
# copper with the filtered 5V_ISO that feeds the protection comparators and the TL431 threshold, and
# FB3 + its 10 uF filter what the coils leave on the module output.
part("D", P["D1N4148W"], "flyback", S, {"1": "5V_ISO_RAW", "2": "K1_DRV"}, note="for the three coils K1-K3")
# Poles in J2 order (CE, CE_S, RE, WE_S, WE from the bottom), so the board-side lines leave the
# relays without crossing and the WE input has a relay to itself:
#   K1: A = CE,  B = CE_S   (CE_S sits next to CE, which is at nearly the same potential)
#   K2: A = RE,  B = WE_S   (at most the cell voltage between them, not the CE swing)
#   K3: B = WE,  A tied to GND (WE is the TIA virtual ground: the spare pole guards it inside the relay)
# COM = internal, NO = terminal, NC = dummy cell.  All three coils hang on the K1 driver, so CELL_ON
# connects / disconnects all five cell lines at once.
part("K", P["HFD4_5"], "HFD4/5-SR cell CE/CE_S", S, {"1": "5V_ISO_RAW", "8": "K1_DRV",
                                                     "3": "CE_INT", "4": "CE_T", "2": "DUM_CE",
                                                     "6": "CES_INT", "5": "CES_T", "7": "DUM_CE"})
part("K", P["HFD4_5"], "HFD4/5-SR cell RE/WE_S", S, {"1": "5V_ISO_RAW", "8": "K1_DRV",
                                                     "3": "RE_INT", "4": "RE_T", "2": "DUM_RE",
                                                     "6": "WES_INT", "5": "WES_T", "7": "DUM_WE"})
part("K", P["HFD4_5"], "HFD4/5-SR cell WE", S, {"1": "5V_ISO_RAW", "8": "K1_DRV",
                                                "6": "WE_SUM", "5": "WE_T", "7": "DUM_WE",
                                                "3": "GND", "4": "GND", "2": "GND"},
     note="WE alone on pole B, so WE_SUM leaves the relay on the side away from the other cell lines "
          "(the TIA sits there); the spare pole A is grounded (same potential as the WE virtual ground)")
R("1k", "DUM_CE", "DUM_RE", S, pkg="0805", tol="0.1%", note="dummy cell (calibration)")
R("10k", "DUM_RE", "DUM_WE", S, pkg="0805", tol="0.1%", note="dummy cell 10.00 kOhm")
R("1k", "CELL_ON", "LED_CELL", S)
part("LED", P["LED_R"], "CELL ON red", S, {"1": "LED_CELL", "2": "GND"})
part("J", P["KF7P"], "CELL", S, {"1": "CE_T", "2": "CES_T", "3": "RE_T", "4": "WES_T", "5": "WE_T",
                                 "6": "GUARD_T", "7": "GND"},
     note="1 CE, 2 CE sense, 3 RE, 4 WE sense, 5 WE, 6 guard, 7 GND (BioLogic P2 S3 S2 S1 P1)")
part("J", P["KF2P"], "NTC", S, {"1": "NTC", "2": "GND"}, note="10k NTC (B3435) at the cell")

# ============================================================== MCU
S = "MCU"
part("U", P["STM32G431"], "STM32G431CBT6", S, {
    "1": "3V3_D", "2": "CE_EN", "3": "SEL_P", "4": "FLT_CLR", "5": "OSC_IN", "6": "OSC_OUT", "7": "NRST",
    "8": "NTC", "9": "LED_STAT", "10": "WDI", "11": "FLT_OK", "12": "ADC_CS", "13": "SPI1_SCK",
    "14": "SPI1_MISO", "15": "SPI1_MOSI", "16": "ADC_DRDY", "17": "SEL_RZ", "18": "RNG0_REQ",
    "19": "GND", "20": "VDDA", "21": "VDDA", "22": "RNG1", "23": "GND", "24": "3V3_D",
    "25": "RNG2", "26": "RNG3", "27": "DAC_SCK", "28": "DAC_SYNC", "29": "DAC_DIN", "30": "MCO",
    "31": "ANA_EN", "32": "SEL_CC5", "33": "USB_DM", "34": "USB_DP", "35": "GND", "36": "3V3_D",
    "37": "SWDIO", "38": "SWCLK", "39": "ADC_SYNC", "40": "SEL_G", "41": "SEL_CC3", "42": "SEL_LOC",
    "43": "SEL_CC4", "44": "SEL_CC2", "45": "BOOT0", "46": "CELL_EN", "47": "GND", "48": "3V3_D"},
    note="PB4/PB6 (UCPD dead-battery CC) only carry non-safety compensation selects; SEL_P on PC14 (high-Z at "
          "reset, unlike PA15 whose JTDI pull-up turned P mode on); PA15 = ADC_SYNC; PA9 = ANA_EN (PS1 enable)")
for _ in range(4):
    C("100nF", "3V3_D", "GND", S)
C("4.7uF", "3V3_D", "GND", S, pkg="0805")
FB("3V3_D", "VDDA", S)
C("1uF", "VDDA", "GND", S)
C("100nF", "VDDA", "GND", S)
part("Y", P["XTAL8M"], "8MHz CL12pF", S, {"1": "OSC_IN", "3": "OSC_OUT", "2": "GND", "4": "GND"})
C("18pF", "OSC_IN", "GND", S, diel="C0G", volt="50V")
C("18pF", "OSC_OUT", "GND", S, diel="C0G", volt="50V")
part("U", P["TPS3828"], "TPS3828-33 watchdog", S, {"1": "NRST", "2": "GND", "3": "", "4": "WDI", "5": "3V3_D"},
     note="open-drain RESET#, WDI ~1.6 s timeout; WDI floating at boot")
C("100nF", "NRST", "GND", S)
decouple("3V3_D", S)
R("10k", "BOOT0", "GND", S)
part("SW", P["TACT"], "BOOT (DFU)", S, {"1": "BOOT0", "2": "BOOT0", "3": "3V3_D", "4": "3V3_D"})
R("1k", "LED_STAT", "LED_STAT_A", S)
part("LED", P["LED_G"], "STATUS green", S, {"1": "GND", "2": "LED_STAT_A"},
     note="KT-0603YG: pin 1 = K, pin 2 = A")
R("10k", "VDDA", "NTC", S, note="NTC divider, ratiometric to VDDA")
C("100nF", "NTC", "GND", S)
# debug header: SWD + UART (2.54 mm, not assembled: footprint only, excluded from the BOM)
part("J", P["HDR1X6"], "DEBUG SWD/UART", S, {"1": "3V3_D", "2": "SWDIO", "3": "SWCLK", "4": "NRST", "5": "GND",
                                             "6": ""}, note="DNP; pogo / hand-solder header (SWD only: PA9 is ANA_EN now; log over SWD/RTT or USB)", dnp=True)

# ============================================================== CE sense (5th cell line)
# The counter electrode gets its own sense line, like BioLogic's S3: E_CE measures the CE
# potential against RE without the IR drop of the CE lead, relay and connector.
# Defined last so the reference designators of the first rev0.2 layout stay unchanged.
S = "ELECTROMETER"
# Section B is the buffer: its +IN (pin 5) is the corner pin next to its own output, which faces the
# relays on the board, so the guard ring around CES_P needs no gap and no rail pin is beside it.
part("U", P["OPA2192"], "OPA2192 (A E_CE diff, B CE_S buffer)", S, {
    "5": "CES_P", "6": "CES_BUF", "7": "CES_BUF",
    "3": "DB_P", "2": "DB_N", "1": "E_CE",
    "8": "P13V", "4": "N13V"}, note="CE is a current-carrying electrode: pA bias is irrelevant here")
decouple("P13V", S)
decouple("N13V", S)
R("1k", "CES_INT", "CES_P", S, note="input protection")
part("D", P["BAV199"], "BAV199", S, {"3": "CES_P", "1": "N13V", "2": "P13V"})
R("10M", "CES_INT", "CE_INT", S, note="CE_S not wired: reads the CE force line instead of floating")
# difference amplifier (OPA2192 section A): E_CE = (10k/60.4k)(RE - CES), same form and scale as E_RE
R("60.4k", "RE_BUF", "DB_P", S, pkg="0805", tol="0.1%")
R("10k", "DB_P", "GND", S, pkg="0805", tol="0.1%")
R("60.4k", "CES_BUF", "DB_N", S, pkg="0805", tol="0.1%")
R("10k", "E_CE", "DB_N", S, pkg="0805", tol="0.1%")

# ============================================================== review fixes (Codex review, 2026-12-09)
# Defined last so the reference designators of the earlier layout stay unchanged.
S = "USB_ISO"
# ADuM3160: 24 ohm +-1 % series resistors on D+ / D- of both sides (ADuM3160 data sheet, PCB layout)
R("24", "USB_DP_C", "UD_P", S, note="ADuM3160 UD+ series termination")
R("24", "USB_DM_C", "UD_N", S, note="ADuM3160 UD- series termination")
R("24", "DD_P", "USB_DP", S, note="ADuM3160 DD+ series termination")
R("24", "DD_N", "USB_DM", S, note="ADuM3160 DD- series termination")
S = "PROTECT"
# analog rail monitor: either +-13 V rail low -> FAULT_N low (wired-OR with the LM339 windows)
part("U", P["LM393"], "LM393 rail monitor", S, {
    "8": "5V_ISO", "4": "GND",
    "1": "FAULT_N", "3": "PMON", "2": "TH_LO",        # P13V low : PMON < TH_LO
    "7": "FAULT_N", "5": "TH_LO", "6": "NMON"},       # N13V low : NMON > TH_LO
    note="open-collector outputs wired-OR into FAULT_N; trips at P13V < 10.7 V or N13V > -9.6 V (design_calc.py)")
decouple("5V_ISO", S)
R("100k", "P13V", "PMON", S)
R("15k", "PMON", "GND", S)
C("100nF", "PMON", "GND", S)
R("10k", "VT431", "NMON", S)
R("100k", "NMON", "N13V", S)
C("100nF", "NMON", "GND", S)
# Schmitt buffer between the slow FAULT_N node (10k x 1uF, open-collector pull-downs) and the latch PRE#
S = "FAULT"
part("U", P["LVC1G17"], "74LVC1G17 Schmitt buffer", S, {"2": "FAULT_N", "4": "FLT_PRE_N", "5": "3V3_D", "3": "GND",
                                                       "1": ""},
     note="LVC1G74 inputs need <= 10 ns/V; FAULT_N ramps in ms")
decouple("3V3_D", S)
R("100k", "FLT_CLR", "GND", S, note="latch clock held low while the MCU is in reset (PC15 is high-Z)")

# ============================================================== open review items (2026-12-09, second round)
# Defined last so the reference designators of the earlier layout stay unchanged.

# --- USB 2.0: <= 100 mA before enumeration.  PS1 (+-15 V, the largest load) sits behind a second
# current-limited switch that the MCU enables through an optocoupler once the host has configured it.
S = "USB_ISO"
part("U", P["TPS2553"], "TPS2553 PS1 switch", S, {"1": "VBUS_P", "2": "GND_USB", "3": "ANA_EN_U", "4": "",
                                                 "5": "ILIM_A", "6": "VBUS_A"},
     note="RILIM 78.7k -> ~300 ... 370 mA: PS1 starts on its own limit while VBUS_P stays below the 475 mA of U2")
R("78.7k", "ILIM_A", "GND_USB", S)
R("100k", "ANA_EN_U", "GND_USB", S, note="PS1 off unless the optocoupler conducts")
part("U", P["LTV357"], "LTV-357T-C ANA_EN", S, {"1": "ANA_EN_A", "2": "GND", "3": "ANA_EN_U", "4": "VBUS_P"},
     note="LED on the MCU side (PA9), phototransistor pulls the PS1 switch EN up to VBUS_P")
R("2.2k", "ANA_EN", "ANA_EN_A", S, note="~0.95 mA LED current; PA9 high-Z at reset -> PS1 off")

# --- ADC input protection (review A4) + equal antialias filters (CE_MON).
# The ADS131M04 inputs must stay inside AGND - 1.6 V ... AVDD + 0.3 V and have no diode to AGND.  Unity-gain
# buffers powered from 3V3_A (the ADC's AVDD) and a -1.45 V shunt rail can only drive the ADC inside that
# window, whatever their inputs do.  20 kOhm in front of each buffer limits the current into its input
# clamp diodes (+-13 V -> < 0.5 mA, which 3V3_A's own load absorbs).
S = "ADC"
part("U", P["TLV9004"], "TLV9004 ADC drivers", S, {
    "3": "ADI0", "2": "ADB0", "1": "ADB0",
    "5": "ADI1", "6": "ADB1", "7": "ADB1",
    "10": "CE_MON", "9": "ADB2", "8": "ADB2",
    "12": "ADI3", "13": "ADB3", "14": "ADB3",
    "4": "3V3_A", "11": "VNEG_A"}, note="followers; supply 3V3_A / VNEG_A = -1.45 V")
decouple("3V3_A", "ADC")
C("100nF", "VNEG_A", "GND", S)
R("20k", "E_RE", "ADI0", S, note="buffer input current limit")
R("20k", "IV_RAW", "ADI1", S, note="buffer input current limit")
R("20k", "E_CE", "ADI3", S, note="buffer input current limit (CE_MON is a 1/12 divider: <= 1.1 V)")
part("U", P["TLV431"], "TLV431 -1.45 V", S, {"1": "VNEG_REF", "2": "GND", "3": "VNEG_A"},
     note="DBZ: 1 REF, 2 CATHODE, 3 ANODE.  VKA = 1.24 V x (1 + 1.69k/10k) = 1.45 V")
R("1.69k", "GND", "VNEG_REF", S)
R("10k", "VNEG_REF", "VNEG_A", S)
R("10k", "VNEG_A", "N13V", S, note="shunt bias ~1.15 mA (TLV431 + buffer supply current)")
C("4.7uF", "VNEG_A", "GND", S, pkg="0805", volt="16V",
  note="TLV431A is unstable for ~0.005 ... 0.8 uF (SLVS139 Fig. 5-18): 4.7 uF + 0.1 uF is on the stable side")

# --- Cell voltage WE - CE window (review B1).  E_CE - E_RE = k (V_WE_S - V_CE_S): compare E_CE, level
# shifted up and down by the trip distance, with XE (E_RE through the same level shift).
S = "PROTECT"
part("U", P["LM2903B"], "LM2903B WE-CE window", S, {
    "8": "5V_ISO", "4": "GND",
    "1": "FAULT_N", "3": "XE", "2": "XCL",            # WE - CE high: XCL > XE
    "7": "FAULT_N", "5": "XCH", "6": "XE"},           # WE - CE low : XE > XCH
    note="open-collector outputs wired-OR into FAULT_N; trips at |V_WE_S - V_CE_S| ~ 6.8 V (design_calc.py)")
decouple("5V_ISO", S)
R("113k", "E_CE", "XCH", S, tol="0.1%")
R("17.4k", "VT431", "XCH", S, tol="0.1%")
R("44.2k", "XCH", "GND", S, tol="0.1%")
C("10nF", "XCH", "GND", S)
R("115k", "E_CE", "XCL", S, tol="0.1%")
R("20.5k", "VT431", "XCL", S, tol="0.1%")
R("33.2k", "XCL", "GND", S, tol="0.1%")
C("10nF", "XCL", "GND", S)

# --- At least one current range is always on (review B2): RNG0 = RNG0_REQ OR NOR(RNG1, RNG2, RNG3).
# The firmware keeps make-before-break switching; it just cannot turn the last range off.
S = "TIA"
part("U", P["LVC1G27"], "NOR: no range 1-3", S, {"1": "RNG1", "3": "RNG2", "6": "RNG3", "4": "RNG_NONE",
                                                "5": "3V3_D", "2": "GND"})
decouple("3V3_D", S)
part("U", P["LVC1G32"], "RNG0 = REQ | NONE", S, {"1": "RNG0_REQ", "2": "RNG_NONE", "4": "RNG0_OR",
                                                "5": "3V3_D", "3": "GND"})
decouple("3V3_D", S)
R("10k", "RNG0_OR", "RNG0", S,
  note="TMUX6112 SEL abs max is VDD + 0.3 V: limits the current while the +-13 V rails are off")

# --- Relay economy (review A3): full 5 V for the pull-in, then the coils hold at ~64 % through 33 Ohm.
S = "RELAY_CELL"
part("Q", P["AO3400A"], "AO3400A K1 pull-in", S, {"1": "K1P_G", "2": "GND", "3": "K1_DRV"},
     note="on for ~27 ms after CELL_ON rises (1 uF x 100k), shorts the hold resistor during pull-in")
R("1k", "CELL_ON", "K1P_C", S, note="limits the LVC1G08 output current when the pulse capacitor resets")
C("1uF", "K1P_C", "K1P_G", S)
R("100k", "K1P_G", "GND", S)
part("D", P["D1N4148W"], "1N4148W", S, {"1": "K1P_G", "2": "GND"},
     note="clamps the gate at -0.6 V when CELL_ON falls and resets the pulse capacitor at once")
R("33", "K1_HLD", "K1_DRV", S, pkg="1206", note="hold: 3 x 178 Ohm coils at 64 % (54 mA instead of 84 mA)")

# --- MCU pins whose reset state matters (review A8, A9)
S = "MCU"
R("100k", "SEL_P", "GND", S, note="PC14 is high-Z at reset: P-mode feedback stays off")
R("100k", "ADC_SYNC", "3V3_D", S, note="ADC SYNC/RESET held inactive while the MCU is in reset")

# nets that get bare test pads on the PCB (no schematic symbol, not in the BOM)
TEST_PADS = ["E_RE", "IV_RAW", "CE_MON", "VREF2V5", "VREFN2V5", "P13V", "N13V", "5V_ISO", "3V3_A", "FAULT_N", "GND",
             "E_CE"]


# ------------------------------------------------------------------ checks
POWER_NETS = {"GND", "GND_USB", "VBUS_USB", "VBUS_P", "VBUS_A", "VNEG_A", "P15V_RAW", "N15V_RAW", "P15V_F", "N15V_F",
              "5V_ISO_RAW", "5V_ISO", "P13V", "N13V", "3V3_D", "3V3_A", "VDDA", "ADUM_VDD1", "ADUM_VDD2",
              "VREF2V5", "VREFN2V5", "VT431"}
GROUND_NETS = {"GND", "GND_USB"}
USB_SIDE_NETS = {"GND_USB", "VBUS_USB", "VBUS_P", "USB_DP_C", "USB_DM_C", "UD_P", "UD_N", "CC1", "CC2", "ILIM",
                 "USB_FLT_N", "ADUM_VDD1", "VBUS_A", "ILIM_A", "ANA_EN_U"}


def nets() -> dict[str, list[tuple[str, str]]]:
    out: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for c in COMPS:
        for pin, net in c.pins.items():
            if net:
                out[net].append((c.ref, pin))
    return out


def check() -> list[str]:
    errs = []
    refs = [c.ref for c in COMPS]
    if len(refs) != len(set(refs)):
        errs.append("duplicate reference designators")
    for net, members in nets().items():
        if len(members) < 2 and net not in TEST_PADS:
            errs.append(f"net {net} has a single connection {members}")
    # a two-pin part with both pins on one net does nothing, and is usually a wrong net name
    for c in COMPS:
        used = [n for n in c.pins.values() if n]
        if len(c.pins) == 2 and len(used) == 2 and used[0] == used[1]:
            errs.append(f"{c.ref} has both pins on {used[0]}")
    # both isolation domains must not touch
    usb_side = USB_SIDE_NETS
    for c in COMPS:
        nets_c = set(n for n in c.pins.values() if n)
        if nets_c & usb_side and nets_c - usb_side and c.lcsc not in (P["ADUM3160"], P["A0515S"], P["B0505S"],
                                                                      P["LTV357"]):
            errs.append(f"{c.ref} bridges the isolation barrier: {sorted(nets_c)}")
    return errs


PASSIVES = ROOT / "parts" / "passives.json"


def spec_key(spec: dict) -> str:
    return "|".join(f"{k}={spec[k]}" for k in sorted(spec))


def apply_passives() -> list[str]:
    """Fill Comp.lcsc of spec parts from parts/passives.json; return unresolved refs."""
    cache = json.loads(PASSIVES.read_text())["parts"] if PASSIVES.exists() else {}
    missing = []
    for c in COMPS:
        if c.spec and not c.lcsc:
            choice = (cache.get(spec_key(c.spec)) or {}).get("choice")
            if choice:
                c.lcsc = choice["lcsc"]
            else:
                missing.append(c.ref)
    return missing


def bom() -> list[dict]:
    """One line per LCSC code (JLC BOM grouping), refs sorted naturally."""
    cache = json.loads(PASSIVES.read_text())["parts"] if PASSIVES.exists() else {}
    mpn = {r["choice"]["lcsc"]: r["choice"]["mpn"] for r in cache.values() if r.get("choice")}
    groups: dict[str, list[Comp]] = collections.defaultdict(list)
    for c in COMPS:
        if not c.dnp:
            groups[c.lcsc or "?"].append(c)
    key = lambda r: (re.sub(r"\d", "", r), int(re.sub(r"\D", "", r) or 0))
    out = []
    for code, cs in groups.items():
        refs = sorted((c.ref for c in cs), key=key)
        out.append({"ref": ",".join(refs), "lcsc": code, "mpn": mpn.get(code, ""), "value": cs[0].value,
                    "qty": len(cs), "boards": 5})
    return sorted(out, key=lambda b: key(b["ref"].split(",")[0]))


def to_json() -> dict:
    return {
        "design": "ECStat rev0.2",
        "components": [asdict(c) for c in COMPS],
        "power_nets": sorted(POWER_NETS),
        "ground_nets": sorted(GROUND_NETS),
        "test_pads": TEST_PADS,
    }


if __name__ == "__main__":
    unresolved = apply_passives()
    errs = check()
    if unresolved:
        print(f"note: {len(unresolved)} passives without LCSC code (run resolve_passives.py): {unresolved[:8]}")
    n = nets()
    by_sheet = collections.Counter(c.sheet for c in COMPS)
    print(f"{len(COMPS)} components, {len(n)} nets; per sheet: {dict(by_sheet)}")
    for e in errs:
        print("CHECK:", e)
    if len(sys.argv) > 2 and sys.argv[1] == "--json":
        Path(sys.argv[2]).write_text(json.dumps(to_json(), indent=1, ensure_ascii=False))
        print("wrote", sys.argv[2])
    if len(sys.argv) > 2 and sys.argv[1] == "--bom":
        b = bom()
        Path(sys.argv[2]).write_text(json.dumps(b, indent=1, ensure_ascii=False))
        print(f"wrote {sys.argv[2]}: {len(b)} lines, {sum(x['qty'] for x in b)} placements")
    sys.exit(1 if errs else 0)

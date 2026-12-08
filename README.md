# ECStat POC

> **最新版は rev0.2（EasyEDA Pro 版）です → [easyeda/README.md](easyeda/README.md)**
> USB 接続・マイコン・24 bit ADC・独立した保護回路・セル切り離しリレーまで含めた 4 層基板
> （100 × 100 mm、JLCPCB 実装対応）。回路図・基板・製造ファイル・3D と、それらを作り直す
> スクリプトがあります。未製造・未評価です。
>
> 以下は旧版 rev0.1（KiCad、アナログ部のみ）の説明です。

## revision 0.1 (KiCad)

全固体電池などの電気化学研究向け、1チャンネルのポテンショガルバノスタット・アナログフロントエンドの試作。

**設計ドラフト。製造発注不可・実セル接続不可。** KiCad CLI が実行環境にないため、KiCadによる読み込み、ERC、DRC、実機評価は未実施。Gerberはまだ発行しない。

### Open in KiCad
Open [hardware/ecstat.kicad_pro](hardware/ecstat.kicad_pro) in KiCad 8 or newer. The [schematic](hardware/ecstat.kicad_sch) and [PCB](hardware/ecstat.kicad_pcb) are native editable text files. A project-local symbol library and standard-library-compatible footprint names are included. PCB footprints are embedded draft geometry; compare them to the installed library and manufacturer land pattern before release.

| Feature | Rev 0.1 target (unverified) |
| --- | --- |
| Topology | grounded WE TIA; CE-driven 3-electrode analog feedback |
| CV/CC | manual mode shunt, bipolar external setpoint |
| OCV | CE physically disconnected; RE buffer remains powered |
| Supply | external isolated current-limited ±12 V |
| Current | ±2 mA conservative initial target; ±5 mA stretch at low cell impedance |
| Cell potential | ±4 V target, compliance-dependent |
| Rf | 1 kΩ fixed, no switching |
| PCB | 76.2 × 55.88 mm, 2-layer, 24 footprints |
| Routing | generated draft, 46 pair connections, 0 failed pair connections; not KiCad-DRC verified |
| ADC/DAC / MCU / USB / EIS | external / future revision |

### Files
- [Design notes and validation gates](docs/design.md)
- [BOM](hardware/bom.csv)
- [Pin/net audit](hardware/pin-net-map.csv)
- [Idealized SPICE circuit](simulation/ecstat.cir)
- [Routing report and independent static audit](hardware/routing-report.md)
- [PCB layout preview (SVG, generated from PCB)](hardware/pcb-preview.svg)

A separate external bipolar source and high-impedance bipolar ADC/DMM are required; this is not a standalone instrument. Do not order the board as-is. No independent hardware cutoff, relay or digital watchdog is present.

Main part: [TI OPA4192](https://www.ti.com/product/OPA4192) / [DigiKey Japan OPA4192IDR](https://www.digikey.jp/ja/products/detail/texas-instruments/OPA4192IDR/5647258). Other passive/header parts are standard packages; complete sourcing and assembly eligibility are unverified.

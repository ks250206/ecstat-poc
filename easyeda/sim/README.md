# 制御ループの安定性シミュレーション (`loop_sim.py`)

ポテンショスタットは「測って → 比べて → 直す」を高速で繰り返す**帰還ループ**です。
ループの設計が悪いと、セルをつないだ瞬間に発振（勝手に振動）して、測定が狂ったりセルを
傷めたりします。このフォルダでは、回路図と同じアナログ回路を SPICE（回路シミュレータ）で
組み、**どのセル・どのモード・どの電流レンジ・どの応答速度設定なら安定か**を総当たりで
調べました。

## 何を調べたか

- **回路**：制御アンプ OPA192（応答速度切替つき）、CE 経路（22 Ω + TMUX7219 + リレー）、
  電位計 OPA2140（1 kΩ + BAV199 入力保護）、差動アンプ、TIA OPA192（ケルビン接続の
  レンジ切替）、センスバッファ、反転アンプ。TMUX のオン抵抗も含みます。
- **セルのモデル**（6種類）

  | 名前 | 想定 | Rce | Ru | Rct | Cdl | Rre |
  |---|---|---|---|---|---|---|
  | dummy | 基板上のダミーセル | 1 kΩ | ≈0 | 10 kΩ | ≈0 | ≈0 |
  | liquid | 一般的な液系セル | 10 Ω | 10 Ω | 1 kΩ | 10 µF | 1 kΩ |
  | ssb | 全固体電池（ペレット、Li-In 参照極） | 1 kΩ | 1 kΩ | 10 kΩ | 1 µF | 100 kΩ |
  | ssb_hiR | 全固体・低温／薄膜（高抵抗） | 10 kΩ | 10 kΩ | 100 kΩ | 100 nF | 100 kΩ |
  | bigC | 大容量（コイン電池、EDLC） | 1 Ω | 0.5 Ω | 1 MΩ | 1 mF | 10 Ω |
  | leadlag | 最悪ケース（対極抵抗大・溶液抵抗小） | 10 kΩ | 10 Ω | 100 kΩ | 10 µF | 10 kΩ |

- **モード**：P（定電位）／G（定電流）
- **電流レンジ**：20 mA / 2 mA / 200 µA / 20 µA
- **応答速度（補償）設定**：S0〜S4、S1pi〜S4pi の 9 通り
- **判定基準**：位相余裕 ≥ 45°、ゲイン余裕 ≥ 6 dB で「OK」

ループの開ループ特性は、制御アンプ出力でループを切り、Tian の方法（電圧注入と電流注入の
2 回の AC 解析）で求めています。

## 結果（TI 公式モデル使用）

- 324 ケース中 **187 ケースが OK**。
- **すべてのセル × モード × レンジに、少なくとも 1 つ安定な設定がある**ことを確認しました。
  例：最悪ケース leadlag の定電位モードでは「S3pi」（帯域 10.9 Hz、位相余裕 55°）。
- 不安定な組み合わせもあります（例：定電流モード・20 µA レンジ・S0）。**ファームウェアは
  セルとレンジに応じて安定な設定を選ぶ必要があります。**設定表は
  [results/loop_summary_ti.md](results/loop_summary_ti.md) の末尾
  「Fastest stable setting per case」にあります。
- 自作の簡易モデル（`--macro`）では 133/324 が OK で、leadlag の定電位モードは安定な設定が
  見つかりませんでした。簡易モデルと公式モデルで結果が違うため、**最終判断は実機で
  ダミーセルを使って確認**してください。

## 実行方法

```bash
# 1. ngspice を入れる（macOS）
brew install ngspice

# 2. TI の SPICE モデルを取ってくる（ライセンスの都合でリポジトリには入れていません）
mkdir -p ~/ti-models && cd ~/ti-models
curl -LO https://www.ti.com/lit/zip/sbom862f   # OPA192 PSpice モデル
curl -LO https://www.ti.com/lit/zip/sbom493d   # OPA140 PSpice モデル
unzip -o sbom862f && unzip -o sbom493d
# 展開後のフォルダから OPAx192.LIB と OPAx140.LIB を ~/ti-models 直下に置く

# 3. 実行（リポジトリのルートで）
ECSTAT_TI_MODELS=~/ti-models uv run easyeda/sim/loop_sim.py          # 全ケース
ECSTAT_TI_MODELS=~/ti-models uv run easyeda/sim/loop_sim.py --quick  # 定電位・2 セルだけ
uv run easyeda/sim/loop_sim.py --macro                                # TI モデルなし（簡易モデル）
```

- `curl` で取れない場合は、TI の製品ページ（OPA192 / OPA140 の「設計ツールとシミュレーション」
  → PSpice model）からダウンロードしてください。
- **取ってきたモデルファイルはコミットしないでください**（`.gitignore` で除外済み）。

結果は `results/` に出ます：`loop_summary_*.md / .csv`（全ケースの表）と `bode_*.svg`
（ボード線図）。

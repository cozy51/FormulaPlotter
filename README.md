# Formula Canvas — ブラウザ版 数式グラフ作成

数式から、技術資料や説明資料に使える高品質な2次元グラフを作るローカルWebアプリです。Pythonでサーバーを起動すると既定ブラウザが自動で開きます。作成データは外部サービスへ送信されず、自分のPC内で処理されます。

## 主な機能

- 複数関数の表示、色、線種、太さ、凡例名
- 一次・二次・多項式、三角、指数、対数、平方根、絶対値、分数
- `x^2+y^2=25`などの円、`x^2/9+y^2/4=1`などの楕円
- X/Y表示範囲、軸ごとの自動調整、1:1表示、原点を通る座標軸
- タイトル、軸ラベル、文字サイズ、主・補助グリッド、凡例、背景
- 水平線、垂直線、点、矢印注釈、X/Y領域塗りつぶし
- 標準、技術資料、数学、モノクロのプリセット
- ベクターPDF、PNG（150/300/600 dpi）、SVG出力
- JSONプロジェクトのブラウザへの保存・再読込
- 入力変更後の自動更新と分かりやすいエラー表示

## 動作環境

- Python 3.10以上（3.11または3.12推奨）
- 最新版のMicrosoft Edge、Google Chrome、Firefox、Safari
- Flask、Matplotlib、SymPy、NumPy

## インストールと起動

### Windows PowerShell

```powershell
cd C:\path\to\2026-08_FormulaPlotter
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

ブラウザが自動で開かない場合は、表示された `http://127.0.0.1:8765` をブラウザで開いてください。PowerShellの実行ポリシーで仮想環境を有効化できない場合は直接実行できます。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

自動でブラウザを開かない場合や、ポートを変える場合：

```bash
python main.py --no-browser --port 9000
```

終了するときは、起動したターミナルで `Ctrl+C` を押します。LANへの公開が必要な場合のみ `--host 0.0.0.0` を指定してください。

## 基本的な使い方

1. **数式**で式を入力します。`＋`で複数の式を追加できます。
2. カラーピッカー、線種、太さ、凡例名で見た目を調整します。
3. **軸**と**表示**で範囲、ラベル、グリッド、プリセットなどを選びます。
4. 自動更新がONなら変更後に描画されます。OFFでは「グラフを更新」を押します。
5. **追加**で基準線、点、注釈、塗りつぶし領域を登録します。
6. **出力**でPDF、PNGまたはSVGを保存します。GUI部分は出力されません。
7. 上部の「保存」でJSONプロジェクトをダウンロードし、「プロジェクトを開く」で再読込します。

## 数式入力例

| 種類 | 入力例 |
|---|---|
| 一次・二次・多項式 | `2*x+3`, `x^2`, `x^3-2*x` |
| 三角関数 | `sin(x)`, `cos(x)`, `tan(x)` |
| 指数・対数 | `exp(-x)`, `log(x)`, `ln(x)` |
| 平方根・絶対値 | `sqrt(x)`, `abs(x)` |
| 分数 | `1/(x^2+1)` |
| 円 | `x^2+y^2=25` |
| 楕円 | `x^2/9+y^2/4=1` |

入力欄では先頭の`y =`が画面に表示されるため、通常の関数は右辺だけ入力できます。`^`と`**`の両方が累乗として使え、`2x`のような暗黙の乗算にも対応します。

## ファイル構成

```text
main.py                              Webサーバーの起動
formula_plotter/web.py               Flask画面・描画/出力API
formula_plotter/templates/index.html ブラウザ画面
formula_plotter/static/app.css        レスポンシブなUIデザイン
formula_plotter/static/app.js         画面操作・自動描画・保存
formula_plotter/models.py             プロジェクトデータモデル
formula_plotter/parser.py             SymPy数式解析
formula_plotter/renderer.py           Matplotlib描画
formula_plotter/exporter.py           再利用可能なファイル出力処理
formula_plotter/persistence.py        再利用可能なJSON保存処理
tests/test_core.py                    コア機能テスト
tests/test_web.py                     Web APIテスト
```

## 現在の制限

- サーバー停止後も使える常時ホスティング型サービスではなく、利用時に`python main.py`を起動するローカルWebアプリです。
- 陰関数はSymPyが`y`について解ける円・楕円などに限られます。
- 注釈の説明文位置は対象点から一定のオフセットで、ドラッグ配置には未対応です。

## テスト

```bash
python -m pytest -q
```

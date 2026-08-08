# 数式グラフ作成 (Formula Plotter)

数式を入力して、技術資料や説明資料に適した高品質な2次元グラフを作成する日本語デスクトップアプリです。複数関数、陰関数（円・楕円）、補助線、点、注釈、領域を1つのグラフに重ね、PDF（ベクター）、PNG、SVGへ出力できます。

## 動作環境と必要ライブラリ

- Python 3.10 以上（推奨: Python 3.11/3.12）
- PySide6（GUI）
- Matplotlib（描画と出力）
- SymPy（数式解析）
- NumPy（数値計算）
- pytest（テスト実行時のみ）

## インストール

### Windows PowerShell

```powershell
cd C:\path\to\2026-08_FormulaPlotter
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

PowerShellの実行ポリシーで有効化できない場合は、仮想環境のPythonを直接使えます。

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

## 基本的な使い方

1. **数式**タブの表へ式を入力します。「＋ 関数を追加」で複数登録できます。
2. 表示チェック、色（`#RRGGBB`）、線種（`-`, `--`, `:`, `-.`）、太さ、凡例名を編集します。
3. **軸**タブで表示範囲、自動範囲、1:1表示、原点を通る座標軸を指定します。
4. **表示**タブでタイトル、ラベル、文字サイズ、グリッド、凡例、背景、グラフ寸法やプリセットを調整します。
5. **注釈**タブでは水平線・垂直線・点・矢印注釈・X/Y領域を追加します。表の値を編集してください。
6. **描画**を押します。入力に問題があれば、アプリを終了せず日本語のエラーを表示します。
7. `ファイル > 保存` で、全設定をUTF-8のJSONプロジェクトとして保存します。

## 数式の入力例

| 種類 | 入力例 |
|---|---|
| 一次・二次・多項式 | `y=2*x+3`, `y=x^2`, `y=x^3-2*x` |
| 三角関数 | `y=sin(x)`, `y=cos(x)`, `y=tan(x)` |
| 指数・対数 | `y=exp(-x)`, `y=log(x)` または `y=ln(x)` |
| 平方根・絶対値 | `y=sqrt(x)`, `y=abs(x)` |
| 分数 | `y=1/(x^2+1)` |
| 円 | `x^2+y^2=25` |
| 楕円 | `x^2/9+y^2/4=1` |

`^` と `**` の両方を累乗として利用でき、`2x` のような暗黙の乗算にも対応します。定義域外や不連続点は描画から除外されます。

## PDF・画像保存

1. **出力**タブを開きます。
2. PDFでは「A4縦」「A4横」「グラフサイズそのまま」を選びます。
3. PNGでは150/300/600 dpiを選びます。
4. 「PDF / PNG / SVGを書き出す…」を押し、拡張子を選びます。

PDFとSVGはMatplotlibがベクターとして保存します。出力されるのはグラフのみで、GUIは含まれません。

## ファイル構成

```text
main.py                       起動エントリーポイント
formula_plotter/gui.py        PySide6の画面、操作、各タブ
formula_plotter/models.py     プロジェクトと描画要素のデータモデル
formula_plotter/parser.py     SymPyによる式解析とNumPy関数への変換
formula_plotter/renderer.py   Matplotlibへの描画
formula_plotter/exporter.py   PDF/PNG/SVG出力
formula_plotter/persistence.py JSONプロジェクト保存・読込
tests/test_core.py            基本ロジックの自動テスト
```

## 実装済み機能

- 複数関数と表示/色/線種/太さ/凡例名
- 指定範囲・軸ごとの自動範囲・1:1・教科書型座標軸
- タイトル、軸ラベル、主/補助グリッド、凡例、背景、文字とグラフサイズ
- 水平線、垂直線、点、矢印注釈、X/Y区間の塗りつぶし
- 標準、技術資料、数学グラフ、モノクロ印刷プリセット
- PDF（A4対応）、PNG（DPI指定）、SVG出力
- JSONプロジェクトの保存と再読込
- 数式エラーの通知

## 現在の制限（今後の拡張候補）

- 陰関数は現在、SymPyが `y` について陽に解ける円・楕円などに限定されます。
- 注釈の文字位置は対象点から一定のオフセットです。マウスによるドラッグ配置は未実装です。
- 色やマーカーの編集は一部で表への直接入力です（背景色のみカラーダイアログ対応）。
- 自動更新は表の数式編集を対象とし、すべての設定ウィジェットにはまだ連動しません。

## テスト

```bash
python -m pytest -q
```

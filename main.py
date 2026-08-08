import argparse

from formula_plotter.web import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ブラウザ版 数式グラフ作成")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    run(args.host, args.port, not args.no_browser)

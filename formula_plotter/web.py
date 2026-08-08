from __future__ import annotations

import io
import threading
import webbrowser

from flask import Flask, Response, jsonify, render_template, request
from matplotlib.figure import Figure

from .models import Project
from .renderer import PlotRenderer


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/render")
    def render_plot():
        try:
            project = _project_from_request()
            figure = Figure(figsize=(project.settings.width, project.settings.height))
            errors = PlotRenderer(figure).render(project)
            output = io.StringIO()
            figure.savefig(output, format="svg", bbox_inches="tight")
            return jsonify(svg=output.getvalue(), errors=errors)
        except (TypeError, ValueError, KeyError) as exc:
            return jsonify(error=f"設定または数式を確認してください: {exc}"), 400

    @app.post("/api/export/<file_type>")
    def export_plot(file_type: str):
        if file_type not in {"pdf", "png", "svg"}:
            return jsonify(error="対応していない出力形式です"), 404
        try:
            project = _project_from_request()
            figure = Figure(figsize=(project.settings.width, project.settings.height))
            errors = PlotRenderer(figure).render(project)
            if errors:
                return jsonify(error="\n".join(errors)), 400
            options = request.get_json(silent=True) or {}
            paper = options.get("paper", "graph")
            if file_type == "pdf" and paper in {"a4_portrait", "a4_landscape"}:
                figure.set_size_inches((8.27, 11.69) if paper == "a4_portrait" else (11.69, 8.27))
            output = io.BytesIO()
            figure.savefig(output, format=file_type, dpi=int(options.get("dpi", 300)),
                           bbox_inches="tight", facecolor=figure.get_facecolor())
            mime = {"pdf": "application/pdf", "png": "image/png", "svg": "image/svg+xml"}[file_type]
            return Response(output.getvalue(), mimetype=mime,
                            headers={"Content-Disposition": f'attachment; filename="formula-plot.{file_type}"'})
        except (TypeError, ValueError, KeyError) as exc:
            return jsonify(error=f"出力できませんでした: {exc}"), 400

    return app


def _project_from_request() -> Project:
    payload = request.get_json(force=True)
    data = payload.get("project", payload)
    if not isinstance(data, dict):
        raise ValueError("プロジェクト形式が不正です")
    return Project.from_dict(data)


def run(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True) -> None:
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    create_app().run(host=host, port=port, debug=False)

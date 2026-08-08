from __future__ import annotations

import numpy as np
from matplotlib.figure import Figure

from .models import Project
from .parser import FormulaParser


class PlotRenderer:
    def __init__(self, figure: Figure, parser: FormulaParser | None = None):
        self.figure = figure
        self.parser = parser or FormulaParser()

    def render(self, project: Project) -> list[str]:
        s = project.settings
        self.figure.set_size_inches(s.width, s.height, forward=True)
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(s.background)
        values = np.linspace(s.xmin, s.xmax, 3000)
        errors: list[str] = []
        for item in project.functions:
            if not item.visible:
                continue
            try:
                branches = self.parser.evaluate(item.expression, values)
                for index, result in enumerate(branches):
                    label = item.label or item.expression
                    ax.plot(values, result, color=item.color, linestyle=item.linestyle,
                            linewidth=item.linewidth, label=label if index == 0 else "_nolegend_")
            except ValueError as exc:
                errors.append(str(exc))
        for guide in project.guides:
            kwargs = dict(color=guide.color, linestyle=guide.linestyle,
                          linewidth=guide.linewidth, label=guide.label or None)
            (ax.axhline if guide.orientation == "horizontal" else ax.axvline)(guide.value, **kwargs)
        for fill in project.fills:
            fn = ax.axvspan if fill.axis == "x" else ax.axhspan
            fn(fill.minimum, fill.maximum, color=fill.color, alpha=fill.alpha, label=fill.label or None)
        for point in project.points:
            ax.scatter(point.x, point.y, color=point.color, s=point.size,
                       marker=point.marker, label=point.label or None, zorder=5)
        for note in project.annotations:
            arrowprops = {"arrowstyle": "->", "color": "#374151"} if note.arrow else None
            ax.annotate(note.text, xy=(note.x, note.y), xytext=(10, 15),
                        textcoords="offset points", arrowprops=arrowprops)
        ax.set_title(s.title, fontsize=s.title_size)
        ax.set_xlabel(s.xlabel, fontsize=s.label_size)
        ax.set_ylabel(s.ylabel, fontsize=s.label_size)
        ax.tick_params(labelsize=s.tick_size)
        ax.minorticks_on()
        ax.grid(s.grid, which="major", linestyle=s.grid_linestyle, alpha=.55)
        ax.grid(s.grid and s.minor_grid, which="minor", linestyle=":", alpha=.2)
        if not s.auto_x:
            ax.set_xlim(s.xmin, s.xmax)
        if not s.auto_y:
            ax.set_ylim(s.ymin, s.ymax)
        if s.equal_aspect:
            ax.set_aspect("equal", adjustable="box")
        if s.textbook_axes:
            ax.spines["left"].set_position("zero")
            ax.spines["bottom"].set_position("zero")
            ax.spines["right"].set_color("none")
            ax.spines["top"].set_color("none")
        handles, labels = ax.get_legend_handles_labels()
        if s.legend and handles:
            ax.legend(loc=s.legend_location, frameon=True)
        self.figure.tight_layout()
        return errors

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class FunctionSpec:
    expression: str = "y = x^2"
    visible: bool = True
    color: str = "#2563eb"
    linestyle: str = "-"
    linewidth: float = 2.0
    label: str = ""


@dataclass
class GuideLine:
    orientation: str = "horizontal"
    value: float = 0.0
    color: str = "#dc2626"
    linestyle: str = "--"
    linewidth: float = 1.2
    label: str = ""


@dataclass
class PointSpec:
    x: float = 0.0
    y: float = 0.0
    color: str = "#dc2626"
    size: float = 45.0
    marker: str = "o"
    label: str = ""


@dataclass
class AnnotationSpec:
    text: str = "注釈"
    x: float = 0.0
    y: float = 0.0
    arrow: bool = True


@dataclass
class FillSpec:
    axis: str = "x"
    minimum: float = 0.0
    maximum: float = 1.0
    color: str = "#93c5fd"
    alpha: float = 0.25
    label: str = ""


@dataclass
class PlotSettings:
    title: str = ""
    xlabel: str = "x"
    ylabel: str = "y"
    xmin: float = -10.0
    xmax: float = 10.0
    ymin: float = -10.0
    ymax: float = 10.0
    auto_x: bool = False
    auto_y: bool = False
    grid: bool = True
    minor_grid: bool = True
    grid_linestyle: str = ":"
    legend: bool = True
    legend_location: str = "best"
    textbook_axes: bool = False
    equal_aspect: bool = False
    background: str = "#ffffff"
    title_size: int = 16
    label_size: int = 12
    tick_size: int = 10
    width: float = 8.0
    height: float = 5.0


@dataclass
class Project:
    functions: list[FunctionSpec] = field(default_factory=lambda: [FunctionSpec()])
    guides: list[GuideLine] = field(default_factory=list)
    points: list[PointSpec] = field(default_factory=list)
    annotations: list[AnnotationSpec] = field(default_factory=list)
    fills: list[FillSpec] = field(default_factory=list)
    settings: PlotSettings = field(default_factory=PlotSettings)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Project":
        return cls(
            functions=[FunctionSpec(**v) for v in data.get("functions", [])],
            guides=[GuideLine(**v) for v in data.get("guides", [])],
            points=[PointSpec(**v) for v in data.get("points", [])],
            annotations=[AnnotationSpec(**v) for v in data.get("annotations", [])],
            fills=[FillSpec(**v) for v in data.get("fills", [])],
            settings=PlotSettings(**data.get("settings", {})),
        )

from pathlib import Path

from matplotlib.figure import Figure


class PlotExporter:
    @staticmethod
    def save(figure: Figure, path: str | Path, dpi: int = 300,
             paper: str = "graph") -> None:
        path = Path(path)
        original = figure.get_size_inches().copy()
        try:
            if paper == "a4_portrait":
                figure.set_size_inches(8.27, 11.69)
            elif paper == "a4_landscape":
                figure.set_size_inches(11.69, 8.27)
            figure.savefig(path, format=path.suffix.lstrip(".").lower(), dpi=dpi,
                           bbox_inches="tight", facecolor=figure.get_facecolor())
        finally:
            figure.set_size_inches(original)

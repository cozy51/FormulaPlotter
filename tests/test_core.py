import json

import numpy as np
from matplotlib.figure import Figure

from formula_plotter.models import FunctionSpec, Project
from formula_plotter.parser import FormulaError, FormulaParser
from formula_plotter.persistence import ProjectStore
from formula_plotter.renderer import PlotRenderer


def test_parser_functions_and_circle():
    parser = FormulaParser()
    x = np.array([0.0, 1.0, 2.0])
    np.testing.assert_allclose(parser.evaluate("y=x^2", x)[0], [0, 1, 4])
    assert len(parser.evaluate("x^2+y^2=4", x)) == 2


def test_invalid_formula():
    try:
        FormulaParser().parse("y=not_a_function(")
    except FormulaError:
        pass
    else:
        raise AssertionError("FormulaError was not raised")


def test_project_roundtrip(tmp_path):
    path = tmp_path / "project.json"
    original = Project(functions=[FunctionSpec("y=sin(x)", label="正弦")])
    ProjectStore.save(original, path)
    loaded = ProjectStore.load(path)
    assert loaded.to_dict() == original.to_dict()
    assert json.loads(path.read_text(encoding="utf-8"))["functions"][0]["label"] == "正弦"


def test_renderer():
    fig = Figure()
    errors = PlotRenderer(fig).render(Project(functions=[FunctionSpec("y=sqrt(x)")]))
    assert not errors
    assert len(fig.axes[0].lines) == 1

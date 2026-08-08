import io

import pytest

from formula_plotter.web import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def project(expression="y=x^2"):
    return {"project": {"functions": [{"expression": expression}], "settings": {}}}


def test_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Formula Canvas" in response.get_data(as_text=True)


def test_render_returns_svg(client):
    response = client.post("/api/render", json=project())
    assert response.status_code == 200
    assert "<svg" in response.get_json()["svg"]


@pytest.mark.parametrize(("kind", "mime"), [("pdf", "application/pdf"),
                                               ("png", "image/png"),
                                               ("svg", "image/svg+xml")])
def test_export(client, kind, mime):
    response = client.post(f"/api/export/{kind}", json=project("y=sin(x)"))
    assert response.status_code == 200
    assert response.content_type.startswith(mime)
    assert len(response.data) > 100


def test_bad_formula_is_reported(client):
    response = client.post("/api/render", json=project("y=sin("))
    assert response.status_code == 200
    assert response.get_json()["errors"]

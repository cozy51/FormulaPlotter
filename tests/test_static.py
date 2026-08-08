import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class StaticAppTests(unittest.TestCase):
    def test_required_files_exist(self):
        for name in ("index.html", "styles.css", "app.js", ".nojekyll"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_page_links_local_assets(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Formula Plotter", html)
        self.assertNotIn("Formula Graph", html)
        self.assertIn('href="styles.css"', html)
        self.assertIn('src="app.js"', html)
        self.assertNotIn('<script src="http', html)
        self.assertNotIn('<link rel="stylesheet" href="http', html)

    def test_core_graph_features_are_present(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        for feature in ("drawFunction", "drawImplicit", "findIntersections",
                        "findExplicitIntersections", "drawIntersections",
                        "drawLegend", "updateStatusDot", "openObjectDialog", "eventPosition",
                        "copyCoordinates", "copyCoordinateRows",
                        "excelCoordinateTable", "displayCoordinate",
                        "markGraphDirty", "clearGraphDirty", "MOVABLE_POINT_COLOR",
                        "FIXED_POINT_COLOR", "localStorage", "exportGraph"):
            self.assertIn(feature, script)

    def test_intersection_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="intersectionBtn"', html)
        self.assertIn('id="intersectionA"', html)
        self.assertIn('id="intersectionB"', html)
        self.assertIn('id="showCoordinates"', html)
        self.assertIn('id="intersectionList"', html)
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn("refreshIntersectionList", script)
        self.assertIn("data-delete-intersection", script)
        self.assertIn("hiddenPoints", script)
        self.assertIn("data-copy-intersection", script)
        self.assertIn('id="copyAllIntersections"', html)

    def test_point_and_annotation_management_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for control in ("objectX", "objectY", "pickPosition", "createObject",
                        "objectList", "copyAllPoints", "clearObjects"):
            self.assertIn(f'id="{control}"', html)

    def test_excel_clipboard_format_is_tab_separated(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn("属性\\tX座標\\tY座標", script)
        self.assertIn("X座標\\tY座標", script)
        self.assertIn("displayedIntersections", script)
        self.assertIn("pointAttribute", script)
        self.assertIn("graphAttribute", script)
        self.assertIn("の交点", script)

    def test_point_click_editor_is_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        for control in ("editPointDialog", "editPointX", "editPointY",
                        "editPointLabel", "copyEditedPoint", "saveEditedPoint",
                        "deleteEditedPoint"):
            self.assertIn(f'id="{control}"', html)
        self.assertIn("openPointEditor", script)
        self.assertIn("openPointEditor(completed.index)", script)
        self.assertNotIn("'dblclick'", script)

    def test_annotation_click_editor_is_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        for control in ("editNoteDialog", "editNoteText", "editNoteX", "editNoteY",
                        "saveEditedNote", "deleteEditedNote"):
            self.assertIn(f'id="{control}"', html)
        self.assertIn("openNoteEditor", script)
        self.assertIn("openNoteEditor(completed.index)", script)

    def test_dialog_readability_styles_are_present(self):
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn("#intersectionDialog .form{gap:20px}", styles)
        self.assertIn(".form label>select", styles)
        self.assertIn("font-size:16px", styles)

    def test_manual_graph_update_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="updateGraph"', html)
        self.assertIn('id="updateNotice"', html)
        self.assertIn(".expression.dirty", styles)
        self.assertIn(".update-panel.dirty", styles)
        self.assertIn("$('#updateGraph').onclick", script)

    def test_legend_uses_entered_labels_and_line_styles(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn("item.label?.trim()", script)
        self.assertIn("'stroke-dasharray'", script)
        self.assertIn("drawLegend(b)", script)


if __name__ == "__main__":
    unittest.main()

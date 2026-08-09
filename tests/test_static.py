import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]


class StaticAppTests(unittest.TestCase):
    def test_favicon_matches_the_app_brand(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        favicon = (ROOT / "favicon.svg").read_text(encoding="utf-8")
        self.assertIn('<link rel="icon" href="favicon.svg" type="image/svg+xml">', html)
        self.assertIn("#6554d9", favicon)
        self.assertIn("ƒ", favicon)

    def test_required_files_exist(self):
        for name in ("index.html", "styles.css", "app.js", "favicon.svg", "VERSION", ".nojekyll"):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_version_is_visible_and_consistent(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn(f'id="appVersion">v{version}</span>', html)
        self.assertIn(f"APP_VERSION='{version}'", script)
        self.assertIn("`v${APP_VERSION}`", script)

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
        self.assertIn("printGraph", script)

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
        self.assertIn("data-toggle-coordinates", script)
        self.assertIn("intersection-group", script)
        self.assertIn("item.showCoordinates=toggle.checked", script)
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
        self.assertIn("low:Math.min(item.a,item.b)", script)
        self.assertIn("high:Math.max(item.a,item.b)", script)
        self.assertIn("rows.sort((left,right)=>left.low-right.low", script)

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

    def test_two_point_line_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        for control in ("lineBtn", "lineDialog", "linePointA", "linePointB",
                        "createLine", "lineList", "clearLines"):
            self.assertIn(f'id="{control}"', html)
        for feature in ("availablePoints", "lineEquation", "drawLines",
                        "refreshLineList", "openLineDialog", "state.lines"):
            self.assertIn(feature, script)
        self.assertIn("グラフ${low+1} × グラフ${high+1}の交点", script)
        self.assertIn("移動点 ${index+1}", script)
        self.assertIn("drawLines(b)", script)
        self.assertEqual(html.count('data-pick-line-point='), 2)
        self.assertIn("nearestAvailablePoint", script)
        self.assertIn("startLinePointPick", script)
        self.assertIn("pickMode.type==='line-point'", script)
        self.assertIn("line-picking", script)

    def test_curve_tangent_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        for control in ("tangentBtn", "tangentDialog", "tangentGraph",
                        "tangentPoint", "tangentMode", "tangentGraph2", "pickTangentPoint", "createTangent",
                        "tangentList", "clearTangents"):
            self.assertIn(f'id="{control}"', html)
        for feature in ("tangentAt", "tangentEquation", "pointTangents", "commonTangents",
                        "newtonSystem", "drawTangents", "refreshTangentList", "openTangentDialog"):
            self.assertIn(feature, script)
        self.assertIn("pickMode.type==='tangent-point'", script)
        self.assertIn("g.x*(source.x-x)+g.y*(source.y-y)", script)
        self.assertIn("a.x*dx+a.y*dy", script)
        self.assertIn("mode==='common'", script)
        self.assertIn("drawTangents(b,errors)", script)

    def test_line_and_tangent_formula_copy_is_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        for control in ("copyAllLines", "copyAllTangents"):
            self.assertIn(f'id="{control}"', html)
        for feature in ("excelFormulaTable", "copyFormulaRows", "lineFormulaRows",
                        "tangentFormulaRows", "tangentAttribute",
                        "data-copy-line", "data-copy-tangent"):
            self.assertIn(feature, script)
        self.assertIn("属性\\t数式", script)
        self.assertIn("を通る直線", script)
        self.assertIn("の共通接線", script)
        self.assertIn(".formula-object", styles)

    def test_tangent_contact_points_are_plotted_and_exported(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn("contacts:[contact]", script)
        self.assertIn("contacts:[p,q]", script)
        self.assertIn("class:'tangent-contact'", script)
        self.assertIn("接点${tangent.contacts.length", script)
        self.assertIn("属性\\t数式\\t接点\\tX座標\\tY座標", script)
        self.assertIn("contact:`接点", script)
        self.assertIn(".tangent-contact", styles)

    def test_inequality_fill_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        for control in ("fillBtn", "fillDialog", "fillMode", "fillGraph1",
                        "fillGraph2", "fillColor", "fillOpacity", "createFill",
                        "fillList", "clearFills"):
            self.assertIn(f'id="{control}"', html)
        for feature in ("fillSegments", "drawFills", "fillAttribute",
                        "refreshFillList", "openFillDialog", "state.fills"):
            self.assertIn(feature, script)
        self.assertIn("y ≦ 関数1", html)
        self.assertIn("関数1 ≦ y ≦ 関数2", html)
        self.assertIn("class:'inequality-fill'", script)
        self.assertIn("a<=c", script)
        self.assertIn(".inequality-fill", styles)
        self.assertIn("editFillIndex", script)
        self.assertIn("startEditFill", script)
        self.assertIn("resetFillEditor", script)
        self.assertIn("data-edit-fill", script)
        self.assertIn("領域を更新", script)
        self.assertIn("state.fills[editFillIndex]=fill", script)
        self.assertIn('value="xleft"', html)
        self.assertIn('value="xright"', html)
        self.assertIn('value="xbetween"', html)
        self.assertIn("x ＜ 関数1（左側）", html)
        self.assertIn("関数1 ＜ x（右側）", html)
        self.assertIn("verticalValue", script)
        self.assertIn("item.mode==='xleft'?b.x0", script)
        self.assertIn("item.mode==='xright'?b.x1", script)
        self.assertIn("x=3", html)
        self.assertIn("left>=right", script)
        self.assertIn("el('rect'", script)
        self.assertIn("< x <", script)

    def test_fill_intersection_and_visibility_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        for control in ("fillRegion1", "fillRegion2", "createFillIntersection"):
            self.assertIn(f'id="{control}"', html)
        for feature in ("fillContains", "drawFillIntersection",
                        "refreshFillIntersectionOptions", "data-toggle-fill",
                        "mode:'intersection'", "item.visible===false"):
            self.assertIn(feature, script)
        self.assertIn("2つの領域の共通領域", html)
        self.assertIn(".fill-visibility", styles)

    def test_pretty_formula_display_preserves_text_input(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn('class="formula"', html)
        self.assertIn('class="pretty-formula"', html)
        self.assertIn("formatFormula", script)
        self.assertIn("updatePrettyFormula", script)
        self.assertIn("<sup>$1</sup>", script)
        self.assertIn("'π'", script)
        self.assertIn("math-function", script)
        self.assertIn("math-root", script)
        self.assertIn("math-fraction", script)
        self.assertIn("radicand", styles)
        self.assertIn("formula.focus()", script)
        self.assertIn(".expression .formula{display:none}", styles)
        self.assertIn(".expression.editing .formula{display:block}", styles)
        self.assertIn("Cambria Math", styles)

    def test_normal_distribution_unary_power_and_rail_readability(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn("'-($1**$2)'", script)
        self.assertIn("formatStandardNormal", script)
        self.assertIn("1/sqrt(2*pi)*exp(-(x^2)/2)", script)
        self.assertIn("1/sqrt(2*pi)*exp(-(x^2)/2)", (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn(".rail small{font-size:12px", styles)
        self.assertIn("font-weight:600", styles)

    def test_configurable_coordinate_aspect_ratio(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn('id="aspectX"', html)
        self.assertIn('id="aspectY"', html)
        self.assertIn("座標1単位の表示比（X : Y）", html)
        self.assertIn("1 : 1では円が正円", html)
        self.assertNotIn('id="equal"', html)
        self.assertIn("function yScale()", script)
        self.assertIn("aspectY/state.settings.aspectX", script)
        self.assertIn("y1:state.view.cy+r.height/(2*ys)", script)
        self.assertIn("py/yScale()", script)
        self.assertIn("niceStep(yScale())", script)
        self.assertIn(".aspect-setting", styles)

    def test_dialog_readability_styles_are_present(self):
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        self.assertIn("#intersectionDialog .form{gap:20px}", styles)
        self.assertIn(".form label>select", styles)
        self.assertIn("font-size:16px", styles)
        self.assertIn(".intersection-group-head", styles)

    def test_pdf_prints_only_graph_in_a4_landscape(self):
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn("@page{size:A4 landscape", styles)
        self.assertIn("dialog[open]{display:none!important}", styles)
        self.assertIn("height:180mm!important", styles)
        self.assertIn("$('#exportDialog').close()", script)
        self.assertIn("requestAnimationFrame", script)
        self.assertIn("createPrintableGraph", script)
        self.assertIn("preserveAspectRatio','xMidYMid meet", script)
        self.assertIn("`0 0 ${width} ${height}`", script)
        self.assertIn(".print-graph-page", styles)
        self.assertIn("body>main{display:none!important}", styles)
        self.assertIn("afterprint", script)

    def test_visibility_toggle_redraws_immediately(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        handler = script.split("n.querySelector('.dot').onclick=", 1)[1].split("n.querySelector('.more').onclick", 1)[0]
        self.assertIn("state.expressions[index].visible", handler)
        self.assertIn("collect(false)", handler)
        self.assertIn("draw()", handler)
        self.assertNotIn("markGraphDirty", handler)
        self.assertNotIn("collect(true)", handler)

    def test_formula_deletion_redraws_immediately(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        handler = script.split("n.querySelector('.remove').onclick=", 1)[1].split("$('#items').append", 1)[0]
        self.assertIn("state.expressions.splice(index,1)", handler)
        self.assertIn("collect(false)", handler)
        self.assertIn("draw()", handler)
        self.assertIn("clearGraphDirty()", handler)
        self.assertNotIn("markGraphDirty", handler)
        self.assertNotIn("collect(true)", handler)

    def test_manual_graph_update_controls_are_present(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        styles = (ROOT / "styles.css").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="updateGraph"', html)
        self.assertIn('id="updateNotice"', html)
        self.assertIn(".expression.dirty", styles)
        self.assertIn(".update-panel.dirty", styles)
        self.assertIn("$('#updateGraph').onclick", script)

    def test_formula_help_lists_supported_graph_examples(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="formulaHelp"', html)
        self.assertIn('id="formulaHelpDialog"', html)
        self.assertIn("<th>No.</th>", html)
        self.assertIn("<th>表記</th>", html)
        self.assertEqual(html.count('class="example-notation"'), 19)
        self.assertIn("renderFormulaExamples", script)
        self.assertEqual(html.count('class="example-number"'), 19)
        self.assertIn('>1</td><td>定数関数・水平線', html)
        self.assertIn('>18</td><td>円周率・自然対数の底', html)
        self.assertIn('>19</td><td>正規分布（標準）', html)
        for graph_type in ("定数関数・水平線", "一次関数", "二次関数", "多項式",
                           "正弦関数", "余弦関数", "正接関数", "指数関数",
                           "対数関数", "平方根", "絶対値", "分数・有理関数",
                           "垂直線", "円", "楕円", "一般の陰関数", "正規分布（標準）"):
            self.assertIn(graph_type, html)
        for example in ("2*x+3", "sin(x)", "log(x)", "sqrt(x)",
                        "1/(x^2+1)", "x=3", "x^2+y^2=25",
                        "x^2/9+y^2/4=1", "1/sqrt(2*pi)*exp(-(x^2)/2)"):
            self.assertIn(f'data-formula-example="{example}"', html)
        self.assertIn("button.dataset.formulaExample", script)
        example_handler = script.split("$$('[data-formula-example]')", 1)[1].split("$('#updateGraph')", 1)[0]
        self.assertIn("collect(true)", example_handler)
        self.assertIn("clearGraphDirty()", example_handler)
        self.assertIn("draw()", example_handler)

    def test_legend_uses_entered_labels_and_line_styles(self):
        script = (ROOT / "app.js").read_text(encoding="utf-8")
        self.assertIn("item.label?.trim()", script)
        self.assertIn("'stroke-dasharray'", script)
        self.assertIn("drawLegend(b)", script)


if __name__ == "__main__":
    unittest.main()

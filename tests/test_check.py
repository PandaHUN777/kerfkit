from conftest import EXAMPLES, svg

from kerfkit import check_file

CUT = 'fill="none" stroke="#ff0000" stroke-width="0.01"'


def status(rep, cid):
    return next(c for c in rep["checks"] if c["id"] == cid)["status"]


def test_clean_file_passes(write):
    p = write("ok.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><path {CUT} d="M20,10 H23 V40 H20 Z"/>'))
    rep = check_file(p, thickness_mm=3.0, kerf_mm=0.0)
    assert rep["pass"], rep
    assert status(rep, "slot-width") == "pass"
    assert rep["summary"]["parts"] == 1


def test_units_in_px_fail(write):
    p = write("px.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/>', w="377.95", h="226.77"))
    assert status(check_file(p), "units") == "fail"


def test_open_path_fails(write):
    p = write("open.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 V1"/>'))
    rep = check_file(p)
    assert status(rep, "closed-paths") == "fail"
    assert not rep["pass"]


def test_double_line_fails(write):
    p = write("dup.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><path {CUT} d="M10,0 H90"/>'))
    assert status(check_file(p), "no-duplicates") == "fail"


def test_stray_and_zero_segments(write):
    p = write("tiny.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><path {CUT} d="M5,5 L5.2,5"/>'
                              f'<path {CUT} d="M30,20 L30,20 L40,20 L40,30 L30,30 Z"/>'))
    rep = check_file(p)
    assert status(rep, "tiny-strays") == "fail"
    assert status(rep, "tiny-segments") == "warn"


def test_thin_bridge_fails(write):
    # two holes 0.6 mm apart leave a 0.6 mm wall
    p = write("thin.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><path {CUT} d="M20,20 H40 V40 H20 Z"/>'
                              f'<path {CUT} d="M40.6,20 H60 V40 H40.6 Z"/>'))
    rep = check_file(p)
    assert status(rep, "min-feature") == "fail"


def test_min_feature_reports_failing_strip_not_passing_neck(write):
    # A thin tab on a solid piece is lost by opening but does not disconnect the piece.
    p = write("thin-tab.svg", svg(f'<path {CUT} d="M10,10 H40 V20 H48 V20.75 H40 V40 H10 Z"/>'))
    check = next(c for c in check_file(p)["checks"] if c["id"] == "min-feature")
    assert check["status"] == "fail"
    assert check["metrics"]["narrowest_neck_mm"] > check["metrics"]["limit_mm"]
    assert [(item["kind"], item["width_mm"]) for item in check["items"]] == [("thin", 0.75)]
    assert "1 strip narrower than 1.2 mm (narrowest strip 0.75 mm)" in check["message"]
    assert "neck" not in check["message"]


def test_min_feature_omits_width_when_strip_measurement_fails(write, monkeypatch):
    import shapely

    def unavailable(*args, **kwargs):
        raise ValueError("could not measure the strip")

    monkeypatch.setattr(shapely, "maximum_inscribed_circle", unavailable)
    p = write("thin-tab.svg", svg(f'<path {CUT} d="M10,10 H40 V20 H48 V20.75 H40 V40 H10 Z"/>'))
    check = next(c for c in check_file(p)["checks"] if c["id"] == "min-feature")
    assert check["status"] == "fail"
    assert check["items"][0]["width_mm"] is None
    assert "1 strip narrower than 1.2 mm" in check["message"]
    assert "narrowest" not in check["message"]


def test_slot_width_against_kerf(write):
    p = write("slots.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><path {CUT} d="M20,10 H23 V40 H20 Z"/>'))
    assert status(check_file(p, thickness_mm=3.0, kerf_mm=0.15), "slot-width") == "fail"
    assert status(check_file(p, thickness_mm=3.15, kerf_mm=0.15), "slot-width") == "pass"


def test_colour_map_metric_and_strict(write):
    p = write("col.svg", svg('<path fill="none" stroke="#e8251b" d="M0,0 H100 V60 H0 Z"/>'))
    rep = check_file(p)
    layers = next(c for c in rep["checks"] if c["id"] == "layers")
    assert layers["metrics"]["colours"]["stroke #e8251b"]["layer"] == "CUT"
    assert status(check_file(p, strict=True), "layers") == "fail"


def test_live_text_fails(write):
    p = write("text.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/><text x="10" y="10">Hi</text>'))
    assert status(check_file(p), "text-outlined") == "fail"


def test_bed(write):
    p = write("big.svg", svg(f'<path {CUT} d="M0,0 H100 V60 H0 Z"/>'))
    assert status(check_file(p, bed_mm=[80, 80]), "fits-bed") == "fail"
    assert status(check_file(p, bed_mm=[300, 200]), "fits-bed") == "pass"


def test_examples_messy_panel_fails_many():
    rep = check_file(EXAMPLES / "messy-panel.svg")
    fails = {c["id"] for c in rep["checks"] if c["status"] == "fail"}
    assert {"units", "closed-paths", "no-duplicates", "tiny-strays"} <= fails


def test_dxf(tmp_path):
    ezdxf = __import__("pytest").importorskip("ezdxf")
    d = ezdxf.new()
    d.header["$INSUNITS"] = 4
    msp = d.modelspace()
    msp.add_lwpolyline([(0, 0), (100, 0), (100, 60), (0, 60)], close=True, dxfattribs={"layer": "CUT"})
    msp.add_lwpolyline([(20, 10), (23, 10), (23, 40), (20, 40)], close=True, dxfattribs={"layer": "CUT"})
    f = tmp_path / "a.dxf"
    d.saveas(f)
    rep = check_file(f, thickness_mm=3.0)
    assert rep["pass"], rep

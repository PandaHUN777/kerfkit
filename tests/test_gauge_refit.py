from conftest import EXAMPLES

from kerfkit import check_file, find_slots, refit_slots, slot_gauge
from kerfkit import test_sheet as make_test_sheet


def test_gauge_is_clean(tmp_path):
    svg, rows = slot_gauge(3.0, 0.15)
    p = tmp_path / "g.svg"
    p.write_text(svg)
    rep = check_file(p, profile="layered", strict=True)
    assert rep["pass"], [c for c in rep["checks"] if c["status"] == "fail"]
    assert len(rows) == 5


def test_test_sheet_fits_and_is_clean(tmp_path):
    svg, info = make_test_sheet(3.0, 0.15)
    p = tmp_path / "t.svg"
    p.write_text(svg)
    assert info["size_mm"][0] <= 150 and info["size_mm"][1] <= 60
    rep = check_file(p, profile="layered", strict=True)
    assert rep["fails"] == 0


def test_refit_slots(tmp_path):
    svg, rep = refit_slots(EXAMPLES / "box-side-3mm.svg", thickness=3.2, kerf=0.15)
    assert rep["slots"] == 3
    assert rep["design_thickness_mm"] == 3.0
    assert all(c["after_mm"] == 3.05 for c in rep["changes"])
    p = tmp_path / "r.svg"
    p.write_text(svg)
    _, _, slots, _ = find_slots(p, design_thickness=3.05)
    assert sorted(round(s["width_mm"], 2) for s in slots) == [3.05, 3.05, 3.05]
    assert check_file(p, thickness_mm=3.2, kerf_mm=0.15)["pass"]

"""Generators for the small calibration cuts: a slot gauge with its key, and a test sheet that adds a kerf square.

Slot gauge: five notches drawn (thickness - kerf + d) for d = -0.10 ... +0.10 mm. Each is labelled with the kerf you
should set if THAT notch holds the key snugly (kerf - d). The key is a plain rectangle cut from the same sheet, so its
thickness is the sheet's.

Kerf square: a 20 mm square hole in a 30 mm plate. The hole comes out 20 + kerf, the square that drops out 20 - kerf;
measure both and kerf = (hole - square) / 2, which cancels most caliper and material error.

Cut lines are red hairlines, labels are blue score lines (set that layer to a fast, low-power pass, or engrave).
"""
from __future__ import annotations

from shapely.geometry import box

from . import font
from .kerf import GAUGE_OFFSETS, gauge_rows
from .svgout import poly_d, write_svg

PITCH = 13.0


def _label(d: float) -> str:
    s = f"{max(0.0, d):.2f}"
    return s[1:] if s.startswith("0") else s


def _gauge_geometry(thickness, kerf, offsets, x0, y0):
    n = len(offsets)
    gl, gh = 8.0 + PITCH * n, 24.0
    plate = box(x0, y0, x0 + gl, y0 + gh)
    score = []
    for i, d in enumerate(offsets):
        cx = x0 + 8.0 + PITCH * i + PITCH / 2 - 2.0
        w = thickness - kerf + d
        plate = plate.difference(box(cx - w / 2, y0 + gh - 10.0, cx + w / 2, y0 + gh + 1))
        txt = _label(kerf - d)
        score += font.text(txt, cx - font.text_width(txt, 3.0) / 2, y0 + 8.0, 3.0)
    score += font.text("KERF", x0 + 3, y0 + 4.2, 2.2)
    return plate, score, (gl, gh)


def _cut_d(g):
    out = [poly_d(g.exterior.coords)]
    out += [poly_d(r.coords) for r in g.interiors]
    return out


def slot_gauge(thickness: float, kerf: float = 0.15, offsets=GAUGE_OFFSETS, margin: float = 4.0):
    """(svg text, rows). rows = [{offset_mm, drawn_mm, kerf_if_snug_mm}]."""
    if thickness <= 0.5:
        raise ValueError("thickness must be > 0.5 mm")
    if min(offsets) + thickness - kerf <= 0.2:
        raise ValueError("kerf too large for this thickness")
    plate, score, (gl, gh) = _gauge_geometry(thickness, kerf, offsets, margin, margin)
    kx, ky = margin, margin + gh + 3.0
    key = box(kx, ky, kx + 34.0, ky + 12.0)
    score += font.text(f"T{thickness:.2f}", kx + 3, ky + 8.0, 3.0)
    W = margin * 2 + max(gl, 34.0)
    H = ky + 12.0 + margin
    layers = {"cut": _cut_d(plate) + _cut_d(key), "score": [poly_d(p, False) for p in score]}
    svg = write_svg(W, H, layers, comment=f"kerfkit slot gauge: sheet {thickness:g} mm, drawn for kerf {kerf:g} mm")
    return svg, gauge_rows(thickness, kerf, offsets)


def test_sheet(thickness: float, kerf: float = 0.15, sheet=(150.0, 60.0), offsets=GAUGE_OFFSETS, margin: float = 4.0):
    """(svg text, info): slot gauge + key + kerf square on one small sheet."""
    plate, score, (gl, gh) = _gauge_geometry(thickness, kerf, offsets, margin, margin)
    kx, ky = margin, margin + gh + 3.0
    key = box(kx, ky, kx + 34.0, ky + 12.0)
    score += font.text(f"T{thickness:.2f}", kx + 3, ky + 8.0, 3.0)
    sx, sy = margin + gl + 4.0, margin
    sq_plate = box(sx, sy, sx + 30.0, sy + 30.0)
    hole = box(sx + 5.0, sy + 5.0, sx + 25.0, sy + 25.0)
    score += font.text("20", sx + 6.5, sy + 12.0, 3.0)  # on the square that drops out
    W = max(sx + 30.0 + margin, kx + 34.0 + margin)
    H = max(ky + 12.0, sy + 30.0) + margin
    if W > sheet[0] + 1e-6 or H > sheet[1] + 1e-6:
        if W > sheet[1] + 1e-6 or H > sheet[0] + 1e-6:
            raise ValueError(f"the test sheet needs {W:.0f} x {H:.0f} mm")
    layers = {"cut": _cut_d(plate) + _cut_d(key) + [poly_d(hole.exterior.coords), poly_d(sq_plate.exterior.coords)],
              "score": [poly_d(p, False) for p in score]}
    svg = write_svg(W, H, layers, comment=f"kerfkit test sheet: sheet {thickness:g} mm, drawn for kerf {kerf:g} mm")
    info = {"size_mm": [round(W, 2), round(H, 2)], "gauge": gauge_rows(thickness, kerf, offsets),
            "kerf_square": {"drawn_mm": 20.0, "how": "measure the hole and the square that drops out; "
                                                     "kerf = (hole - square) / 2  (kerfkit kerf square HOLE SQUARE)"}}
    return svg, info

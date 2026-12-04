"""Refit the slots of a cut file to your real sheet thickness and kerf.

v0.1 scope: closed rectangular slots (a narrow rectangular hole inside a part, at any angle). Each one keeps its
centre, angle and length; only its width changes, to thickness + clearance - kerf. Edge notches, tabs and finger
joints are found by `kerfkit check` and reported, but not moved yet.
"""
from __future__ import annotations

import io
import math
from collections import Counter

from shapely.geometry import Polygon

from .fix import Sub, _flatten
from .kerf import slot_verdict, slot_width
from .model import parse_svg
from .svgout import write_svg

RECTNESS = 0.9


def _rect(poly):
    mrr = poly.minimum_rotated_rectangle
    c = list(mrr.exterior.coords)
    a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    rectness = poly.area / mrr.area if mrr.area > 0 else 0
    if a <= b:
        short, long_, axis = a, b, (c[1][0] - c[0][0], c[1][1] - c[0][1])
    else:
        short, long_, axis = b, a, (c[2][0] - c[1][0], c[2][1] - c[1][1])
    cen = mrr.centroid
    return short, long_, rectness, axis, (cen.x, cen.y), math.degrees(math.atan2(c[2][1] - c[1][1], c[2][0] - c[1][0]))


def _rect_poly(center, short_axis, short, long_):
    ux, uy = short_axis
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    vx, vy = -uy, ux
    cx, cy = center
    hs, hl = short / 2, long_ / 2
    return [(cx + sx * hs * ux + sl * hl * vx, cy + sx * hs * uy + sl * hl * vy)
            for sx, sl in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def find_slots(path_or_text, design_thickness=None):
    """Closed rectangular slots in the cut layer: [{element, width_mm, length_mm, at, ...}], plus the guessed design
    thickness when none is given."""
    doc, items = _load(path_or_text)
    holes = []
    rings = [(it, s, Polygon(_flatten(s.segs, 0.05)).buffer(0)) for it in items for s in it["subs"] if s.closed]
    rings = [r for r in rings if not r[2].is_empty]
    for it, s, poly in rings:
        probe = poly.representative_point()
        depth = sum(1 for _, s2, p2 in rings if s2 is not s and p2.area > poly.area and p2.contains(probe))
        if depth % 2 == 1:
            short, long_, rectness, axis, cen, _ = _rect(poly)
            if rectness >= RECTNESS and long_ >= 1.5 * short and 0.5 <= short <= 25:
                holes.append({"it": it, "sub": s, "width_mm": round(short, 3), "length_mm": round(long_, 3),
                              "at": [round(cen[0], 2), round(cen[1], 2)], "axis": axis, "center": cen})
    guess = None
    if design_thickness:
        lo, hi = 0.8 * design_thickness, 1.2 * design_thickness
    else:
        if holes:
            c = Counter(round(h["width_mm"] / 0.05) * 0.05 for h in holes)
            guess = round(c.most_common(1)[0][0], 3)
            lo, hi = guess - 0.1, guess + 0.1
        else:
            lo, hi = 0, -1
    slots = [h for h in holes if lo <= h["width_mm"] <= hi]
    return doc, items, slots, guess


def _load(path_or_text):
    src = path_or_text
    if isinstance(src, (bytes, str)) and (isinstance(src, bytes) or src.lstrip().startswith("<")):
        src = io.BytesIO(src if isinstance(src, bytes) else src.encode("utf-8"))
    doc = parse_svg(src)
    items = []
    for e in doc.elements:
        if e.layer not in ("CUT", "UNKNOWN") or e.stroke in (None, "none"):
            layer = {"SCORE": "score", "ENGRAVE": "engrave"}.get(e.layer, "asis")
        else:
            layer = "cut"
        subs = [Sub(list(p), abs(p[0].start - p[-1].end) <= 0.01) for p in e.paths]
        items.append({"e": e, "layer": layer, "subs": subs})
    return doc, items


def refit_slots(path_or_text, thickness, kerf=0.0, clearance=0.0, design_thickness=None):
    """Return (svg text, report). The report lists every slot found, its old and new drawn width and the verdict of
    cutting it unchanged."""
    target = slot_width(thickness, kerf, clearance)
    doc, items, slots, guess = find_slots(path_or_text, design_thickness)
    changes = []
    for h in slots:
        before = h["width_mm"]
        v = slot_verdict(before, thickness, kerf, clearance)
        changes.append({"at": h["at"], "length_mm": h["length_mm"], "before_mm": before, "after_mm": target,
                        "as_drawn": v.state})
        h["sub"].segs = None
        h["sub"].poly = _rect_poly(h["center"], h["axis"], target, h["length_mm"])
    layers = {"cut": [], "score": [], "engrave": [], "asis": []}
    for it in items:
        for s in it["subs"]:
            d = s.d()
            if not d:
                continue
            if it["layer"] == "asis":
                layers["asis"].append((d, it["e"].stroke, it["e"].fill))
            else:
                layers[it["layer"]].append(d)
    W = doc.width_mm or (doc.viewbox[2] * doc.scale[0] if doc.viewbox else 100.0)
    H = doc.height_mm or (doc.viewbox[3] * doc.scale[1] if doc.viewbox else 100.0)
    svg = write_svg(W, H, layers, comment=f"slots refit with kerfkit: sheet {thickness:g} mm, kerf {kerf:g} mm, "
                                          f"clearance {clearance:g} mm, slots drawn {target:g} mm")
    report = {"target_mm": target, "thickness_mm": thickness, "kerf_mm": kerf, "clearance_mm": clearance,
              "design_thickness_mm": design_thickness or guess, "design_thickness_guessed": design_thickness is None,
              "slots": len(changes), "changes": changes,
              "note": "Closed rectangular slots only in v0.1; edge notches, tabs and finger joints are left as drawn."}
    return svg, report

"""kerfkit MCP server (stdio, JSON-RPC 2.0, one message per line). No dependencies beyond kerfkit itself.

Run:  kerfkit-mcp            (or: python -m kerfkit.mcp_server)
Tools: check_laser_file, fix_laser_svg, slot_width, kerf_from_test, refit_slots, make_slot_gauge, make_test_sheet.
Files are read from and written to local paths; SVG text can be passed inline instead of a path.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import traceback

from . import __version__, check_file, fix_svg, kerf as K, refit_slots, slot_gauge, test_sheet

PROTOCOL = "2025-06-18"
SUPPORTED = ("2025-06-18", "2025-03-26", "2024-11-05")

_FILE = {
    "path": {"type": "string", "description": "Path to a local .svg or .dxf file."},
    "svg": {"type": "string", "description": "SVG text, instead of a path."},
}
_OUT = {"output_path": {"type": "string", "description": "Where to write the resulting SVG. If omitted, the SVG text "
                                                         "is returned in the result."}}
_NUM = lambda d: {"type": "number", "description": d}  # noqa: E731

TOOLS = [
    {"name": "check_laser_file",
     "description": "Check a laser cutting file (SVG or DXF) before cutting: units and real size, colour-to-layer "
                    "mapping (cut/score/engrave), live text, open paths, double/overlapping cut lines, tiny stray "
                    "paths and zero-length segments, self-intersections, minimum feature/bridge width, minimum hole, "
                    "loose islands, bed fit and slot widths against thickness and kerf. Returns pass/warn/fail per "
                    "check with locations in mm (origin top-left).",
     "inputSchema": {"type": "object", "properties": {
         **_FILE,
         "profile": {"type": "string", "description": "generic (default), strict, box, tray, kerf-test, ornament, "
                                                      "name, silhouette, engrave, layered, refit"},
         "thickness_mm": _NUM("Sheet thickness; enables the slot-width check."),
         "kerf_mm": _NUM("Laser kerf (full cut width)."),
         "clearance_mm": _NUM("Wanted joint play; 0 = press fit."),
         "min_bridge_mm": _NUM("Minimum feature / bridge width (default 1.2)."),
         "min_hole_mm": _NUM("Minimum cut-out width (default 1.0)."),
         "bed_mm": {"type": "array", "items": {"type": "number"}, "description": "Bed size [w, h] in mm."},
     }}},
    {"name": "fix_laser_svg",
     "description": "Apply the safe automatic repairs to an SVG and write a clean millimetre SVG: real size in mm, "
                    "zero-length segments removed, colours mapped to cut (red hairline) / score (blue) / engrave "
                    "(black fill), fill-only shapes turned into cut outlines when unambiguous, double cuts merged, "
                    "small gaps closed. Optional kerf compensation. Never changes bridges, holes or slot widths.",
     "inputSchema": {"type": "object", "properties": {
         **_FILE, **_OUT,
         "gap_max_mm": _NUM("Close open ends up to this gap (default 0.2)."),
         "kerf_mm": _NUM("If > 0, offset cut outlines by kerf/2 so parts come out at drawn size."),
         "colour_map": {"type": "object", "additionalProperties": {"type": "string"},
                        "description": "Override the layer guess per style key, e.g. {\"stroke:#e8251b\": \"cut\"}. "
                                       "Layers: cut, score, engrave, remove, keep."},
     }}},
    {"name": "slot_width",
     "description": "Slot width to draw so a sheet of this thickness fits, given the kerf: thickness + clearance - "
                    "kerf. Optionally judge a slot already drawn (tight / ok / loose) and size a dowel hole.",
     "inputSchema": {"type": "object", "required": ["thickness_mm"], "properties": {
         "thickness_mm": _NUM("Measured sheet thickness."), "kerf_mm": _NUM("Kerf, default 0."),
         "clearance_mm": _NUM("Play, default 0."), "drawn_mm": _NUM("A slot width already in the file."),
         "dowel_mm": _NUM("Dowel / pin diameter to size a hole for.")}}},
    {"name": "kerf_from_test",
     "description": "Work out the kerf from a test cut. Methods: square (hole and the square that dropped out of "
                    "it: a=hole, b=square), part (a=drawn, b=measured), hole (a=drawn, b=measured), comb (a=drawn "
                    "total, b=measured total, cuts=N), gauge (a=kerf the gauge was drawn for, b=offset of the snug "
                    "notch).",
     "inputSchema": {"type": "object", "required": ["method", "a", "b"], "properties": {
         "method": {"type": "string", "enum": ["square", "part", "hole", "comb", "gauge"]},
         "a": _NUM("First measurement (mm)."), "b": _NUM("Second measurement (mm)."),
         "cuts": {"type": "integer", "description": "Comb method: number of cuts."}}}},
    {"name": "refit_slots",
     "description": "Refit the closed rectangular slots of an SVG to a real sheet thickness and kerf (each slot keeps "
                    "its centre, angle and length; only its width changes). Edge notches, tabs and finger joints are "
                    "not moved in v0.1.",
     "inputSchema": {"type": "object", "required": ["thickness_mm"], "properties": {
         **_FILE, **_OUT, "thickness_mm": _NUM("Real sheet thickness."), "kerf_mm": _NUM("Kerf."),
         "clearance_mm": _NUM("Play."), "design_thickness_mm": _NUM("Thickness the file was drawn for (guessed if "
                                                                    "omitted).")}}},
    {"name": "make_slot_gauge",
     "description": "Generate a slot gauge SVG (five notches around thickness - kerf, each labelled with the kerf to "
                    "use if it is the snug one) plus a key cut from the same sheet.",
     "inputSchema": {"type": "object", "required": ["thickness_mm"], "properties": {
         **_OUT, "thickness_mm": _NUM("Sheet thickness."), "kerf_mm": _NUM("Kerf to centre the gauge on, "
                                                                            "default 0.15.")}}},
    {"name": "make_test_sheet",
     "description": "Generate a small test sheet SVG (about 120 x 50 mm): slot gauge, key and a 20 mm kerf square. "
                    "Cut it once, then use kerf_from_test.",
     "inputSchema": {"type": "object", "required": ["thickness_mm"], "properties": {
         **_OUT, "thickness_mm": _NUM("Sheet thickness."), "kerf_mm": _NUM("Kerf guess, default 0.15.")}}},
]


def _src(args):
    if args.get("path"):
        return os.path.expanduser(args["path"]), None
    if args.get("svg"):
        fd, tmp = tempfile.mkstemp(suffix=".svg")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(args["svg"])
        return tmp, tmp
    raise ValueError("give either path or svg")


def _emit_svg(args, svg, extra):
    out = args.get("output_path")
    if out:
        out = os.path.expanduser(out)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(svg)
        extra["output_path"] = out
        return [{"type": "text", "text": json.dumps(extra, indent=1)}]
    return [{"type": "text", "text": json.dumps(extra, indent=1)}, {"type": "text", "text": svg}]


def call_tool(name, args):
    if name == "check_laser_file":
        path, tmp = _src(args)
        try:
            params = {k: args[k] for k in ("profile", "thickness_mm", "kerf_mm", "clearance_mm", "min_bridge_mm",
                                           "min_hole_mm", "bed_mm") if args.get(k) is not None}
            rep = check_file(path, **params)
        finally:
            if tmp:
                os.unlink(tmp)
        if tmp:
            rep["file"] = "(inline svg)"
        return [{"type": "text", "text": json.dumps(rep, indent=1)}]
    if name == "fix_laser_svg":
        path, tmp = _src(args)
        try:
            r = fix_svg(path, gap_max=args.get("gap_max_mm", 0.2), kerf=args.get("kerf_mm", 0.0) or 0.0,
                        colour_map=args.get("colour_map"))
        finally:
            if tmp:
                os.unlink(tmp)
        return _emit_svg(args, r.svg, r.as_dict())
    if name == "slot_width":
        t, k, c = args["thickness_mm"], args.get("kerf_mm", 0.0) or 0.0, args.get("clearance_mm", 0.0) or 0.0
        res = {"draw_slot_mm": K.slot_width(t, k, c)}
        if args.get("drawn_mm") is not None:
            res["as_drawn"] = K.slot_verdict(args["drawn_mm"], t, k, c).as_dict()
        if args.get("dowel_mm"):
            res["draw_hole_for_dowel_mm"] = K.hole_diameter(args["dowel_mm"], k, c)
        return [{"type": "text", "text": json.dumps(res)}]
    if name == "kerf_from_test":
        m, a, b = args["method"], args["a"], args["b"]
        fn = {"square": K.kerf_from_square, "part": K.kerf_from_part, "hole": K.kerf_from_hole, "gauge": K.kerf_from_gauge}
        k = K.kerf_from_comb(a, b, int(args.get("cuts", 1))) if m == "comb" else fn[m](a, b)
        return [{"type": "text", "text": json.dumps({"kerf_mm": k})}]
    if name == "refit_slots":
        path, tmp = _src(args)
        try:
            svg, rep = refit_slots(path, args["thickness_mm"], args.get("kerf_mm", 0.0) or 0.0,
                                   args.get("clearance_mm", 0.0) or 0.0, args.get("design_thickness_mm"))
        finally:
            if tmp:
                os.unlink(tmp)
        return _emit_svg(args, svg, rep)
    if name == "make_slot_gauge":
        svg, rows = slot_gauge(args["thickness_mm"], args.get("kerf_mm", 0.15))
        return _emit_svg(args, svg, {"notches": rows})
    if name == "make_test_sheet":
        svg, info = test_sheet(args["thickness_mm"], args.get("kerf_mm", 0.15))
        return _emit_svg(args, svg, info)
    raise KeyError(name)


def handle(msg):
    """One JSON-RPC message in, one response dict out (None for notifications)."""
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:
        return None  # notification (initialized, cancelled, ...)
    if method == "initialize":
        want = params.get("protocolVersion")
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": want if want in SUPPORTED else PROTOCOL,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "kerfkit", "version": __version__},
            "instructions": "kerfkit checks, fixes and fits laser cutting files. Check a file with check_laser_file "
                            "before cutting; fix_laser_svg repairs what is safe to repair automatically. Results are "
                            "geometry checks, not a test cut: suggest a small test cut (make_test_sheet)."}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        if name not in {t["name"] for t in TOOLS}:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"unknown tool {name}"}}
        try:
            content = call_tool(name, params.get("arguments") or {})
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": content, "isError": False}}
        except Exception as exc:  # tool errors are results, not protocol errors
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": f"{type(exc).__name__}: {exc}"}],
                                                            "isError": True}}
    if method in ("resources/list", "prompts/list"):
        key = method.split("/")[0]
        return {"jsonrpc": "2.0", "id": mid, "result": {key: []}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            out = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
        else:
            try:
                out = handle(msg)
            except Exception:  # pragma: no cover
                traceback.print_exc(file=sys.stderr)
                out = {"jsonrpc": "2.0", "id": msg.get("id"), "error": {"code": -32603, "message": "internal error"}}
        if out is not None:
            sys.stdout.write(json.dumps(out) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()

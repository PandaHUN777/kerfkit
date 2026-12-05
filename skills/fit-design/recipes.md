# Fit toolkit recipes

Each recipe below passes `check_project` as written (3 mm sheet, 0.15 mm kerf). Scale the numbers, keep the rules.
t = sheet thickness.

## 1. Closed box, 120 x 80 x 60 mm outside

```json
generate_box {"project_id": "tk:…", "width_mm": 120, "depth_mm": 80, "height_mm": 60}
```

Six parts (`box-bottom`, `-front`, `-back`, `-left`, `-right`, `-top`) with finger joints on all 12 edges. Use
`"lid": false` for an open tray, `"size_is": "inside"` when the person gave inside sizes.

## 2. A divider in that box

A `yz` plate across the box at x = 60, spanning the full depth including the walls' thickness, standing on the floor:

```json
add_part {"project_id": "tk:…", "part": {"id": "divider", "plane": "yz", "at": 60,
          "outline": {"rect": {"x": 0, "y": 0, "w": 80, "h": 40}}}}
add_joint {"kind": "tabs", "a": "divider", "b": "box-bottom"}
add_joint {"kind": "tabs", "a": "divider", "b": "box-front"}
add_joint {"kind": "tabs", "a": "divider", "b": "box-back"}
```

It overlaps the floor (z 0 to 3) and both long walls (y 0 to 3 and 77 to 80), so its tabs go through slots in all three.

## 3. A facade standing on a base, with two braces (simple landmark)

```json
{"id": "base",   "plane": "xy", "at": 1.5, "outline": {"rect": {"w": 120, "h": 60}}}
{"id": "facade", "plane": "xz", "at": 30,
 "outline": {"svg_path": "M0,140 L0,40 L20,0 L40,40 L40,140 Z", "origin": [40, 0]},
 "holes": [{"rect": {"x": 55, "y": 60, "w": 10, "h": 20}}, {"circle": {"cx": 60, "cy": 110, "r": 6}}]}
{"id": "brace-l", "plane": "yz", "at": 48, "outline": {"polygon": [[28.5, 0], [52, 0], [52, 6], [34, 50], [28.5, 50]]}}
{"id": "brace-r", "plane": "yz", "at": 72, "outline": {"polygon": [[28.5, 0], [52, 0], [52, 6], [34, 50], [28.5, 50]]}}
```

Joints: `tabs` facade→base, brace-l→base, brace-r→base, brace-l→facade, brace-r→facade. The SVG path is drawn y down
(a pointed roof on a 40 mm tower) and placed with its lower-left corner at (40, 0). The braces start at y = 28.5, the
facade's back face, so they overlap it; their ends are blunt (a pointed brace fails the cut-file check).

## 4. Round tower skeleton (lighthouse)

```json
{"id": "base",    "plane": "xy", "at": 1.5, "outline": {"circle": {"r": 45}}}
{"id": "spine-x", "plane": "xz", "at": 0,   "outline": {"polygon": [[-20, 0], [20, 0], [14, 150], [-14, 150]]}}
{"id": "spine-y", "plane": "yz", "at": 0,   "outline": {"polygon": [[-20, 0], [20, 0], [14, 150], [-14, 150]]}}
{"id": "ring1",   "plane": "xy", "at": 50,    "outline": {"circle": {"r": 23}}}
{"id": "ring2",   "plane": "xy", "at": 100,   "outline": {"circle": {"r": 21}}}
{"id": "ring3",   "plane": "xy", "at": 148.5, "outline": {"circle": {"r": 19}}}
```

Joints: `halving` spine-x/spine-y; `tabs` spine-x→base and spine-y→base; `own` spine-x→ringN and spine-y→ringN for
each ring. Each ring is at least 4 mm wider than the spine at its height, or the cross slot leaves a strip that snaps.

## 5. Layered papercut, 5 layers

Five `xy` plates stacked face to face: layer i at `at` = t/2 + i·t, the same 120 x 90 outline, each with its own
window cut deeper into the scene; layer 0 is the solid back. Join each neighbour pair with `glue`.

## Not in this version

Sloped plates (gable roofs, pyramids) and curved shells. Use stepped flat roofs or crossed spines, or the Jig side path
for a detailed landmark.

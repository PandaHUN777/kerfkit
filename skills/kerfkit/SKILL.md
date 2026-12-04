---
name: kerfkit
description: Check, fix and fit laser cutting files (SVG/DXF) with kerfkit. Use when someone wants to check a file before laser cutting, repair an SVG (open paths, double lines, stray nodes, wrong units, wrong colours), work out kerf or slot widths for their sheet, refit slots to a different thickness, or make a slot gauge / kerf test sheet.
---

# kerfkit: laser file check, fix and fit

kerfkit is a CLI (`kerfkit`) and an MCP server (`kerfkit-mcp`). If the MCP tools `check_laser_file`, `fix_laser_svg`,
`slot_width`, `kerf_from_test`, `refit_slots`, `make_slot_gauge`, `make_test_sheet` are available, use them. Otherwise
use the CLI; if it is not installed, run it through uv:

```bash
uvx --with ezdxf --from git+https://github.com/junixlabs/kerfkit kerfkit <command> ...
```

## Workflow

1. **Ask for the two numbers that matter** if slots are involved and they were not given: the measured sheet
   thickness (calipers, not the label) and the kerf. Do not invent them. If the kerf is unknown, offer the test sheet
   (step 6) and use 0.15 mm only as a clearly labelled assumption.
2. **Check**: `kerfkit check FILE [--thickness T --kerf K] [--bed WxH] [--profile box]`. Add `--json` to read the
   details. Report fails first, each with what it means for the cut and where it is (mm from the top-left corner).
3. **Fix what is safe**: `kerfkit fix FILE -o FILE.fixed.svg`. It fixes units, zero-length segments, stray nodes,
   colours to layers, fill-only shapes to cut outlines (when unambiguous), double cuts and small gaps (up to 0.2 mm).
   Show the colour mapping it chose; if a colour landed on `keep`, ask which layer it should be and rerun with
   `--map 'stroke:#RRGGBB=cut'`.
4. **Re-check the fixed file.** What is left (thin bridges, small holes, self-intersections, loose islands, slot
   widths) is a design decision: explain each and suggest the edit in the user's design app. Never claim these were
   fixed.
5. **Slots**: draw slot = thickness - kerf + clearance (`kerfkit slot --thickness T --kerf K [--clearance C]
   [--drawn W]`). Clearance: -0.05 press, 0 snug, +0.05 easy, +0.10 loose. To change an existing file:
   `kerfkit refit FILE -o OUT --thickness T --kerf K` (closed rectangular slots only; say so if the file uses edge
   notches or finger joints).
6. **Test cut**: `kerfkit testsheet -o test.svg --thickness T`. The user cuts it once and measures the 20 mm square
   hole and the square that drops out: `kerfkit kerf square HOLE SQUARE`. The slot gauge labels the kerf to use on
   the notch that holds the key snugly.

## Rules

- These are geometry checks against cut rules, not a test cut. Say so once and suggest the test sheet for anything
  with joints.
- Never make up material settings (power, speed, passes). kerfkit does not know them.
- Keep the original file; always write fixes to a new file.
- Units: everything is millimetres, origin at the top-left, y down.

## Formulas

- slot to draw = t - kerf + clearance; part or tab to draw = size + kerf; hole for a dowel d = d + clearance - kerf
- kerf from a square hole and its drop-out = (hole - square) / 2
- kerf from an outside part = drawn - measured; from a hole = measured - drawn
- comb test: kerf = (drawn total - measured total) / number of cuts
- kerf compensation: offset outlines out and holes in by kerf / 2

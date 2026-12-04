---
description: Check an SVG or DXF laser file before cutting (units, open paths, double lines, slots, bed fit)
argument-hint: "<file.svg|file.dxf> [thickness mm] [kerf mm] [bed WxH]"
---

Check the laser file I name in $ARGUMENTS with kerfkit. Use the kerfkit skill.

1. Take the file path from $ARGUMENTS. If there is none, ask me which file. Take the sheet thickness, kerf and bed
   size from $ARGUMENTS if I gave them; do not invent them.
2. Run the check: the `check_laser_file` MCP tool if it is available, otherwise
   `kerfkit check <file> --json` (add `--thickness`, `--kerf` and `--bed` when I gave them).
3. Tell me the result in a short list: failures first, then warnings, each with what it means for the cut and where
   it is (mm from the top-left). Say plainly when the file passes.
4. If there are problems that the automatic fix can repair (units, colours, double lines, small gaps, zero-length
   segments), offer `/kerfkit:fix`. Problems it never changes (bridges, holes, slot widths) need a change in the
   drawing: say so.

This is a check of the file, not a test cut. For a new material, suggest a small test cut first.

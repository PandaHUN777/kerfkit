---
description: Repair an SVG for laser cutting and write a clean millimetre copy (your original is kept)
argument-hint: "<file.svg> [output.svg] [kerf mm]"
---

Repair the SVG I name in $ARGUMENTS with kerfkit. Use the kerfkit skill.

1. Take the file path from $ARGUMENTS; ask me if there is none. Write the result next to it as `<name>.fixed.svg`
   unless I named an output file. Never overwrite my original.
2. Check the file first (`check_laser_file`, or `kerfkit check <file> --json`) so you can tell me what changed.
3. Repair it: the `fix_laser_svg` MCP tool if it is available, otherwise `kerfkit fix <file> -o <output> --json`.
   Add kerf compensation (the kerf option of the fix, `--kerf` on the CLI) only when I asked for it and gave the kerf.
4. Check the repaired file again and tell me, in a short list, what the fix changed and what is still left. The fix
   never changes bridges, holes or slot widths; anything like that still needs a change in the drawing.

This is a check of the file, not a test cut. For a new material, suggest a small test cut first.

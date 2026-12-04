# Changelog

All notable changes to kerfkit. Versions follow [SemVer](https://semver.org/).

## 0.1.2

- Plugin: `/kerfkit:feedback` (prefilled GitHub issue link for kerfkit; nothing is sent automatically) and `/kerfkit:fit-feedback` (MocMakes Fit feedback through the `fit` server's `send_feedback`, sent only after you confirm). The fit-projects skill now covers feedback.

## 0.1.1

- Plugin: optional MocMakes Fit server (`fit`, remote, OAuth) in `.mcp.json`, the `fit-projects` skill and the `/kerfkit:fit-projects` and `/kerfkit:fit-build` commands. kerfkit's local tools are unchanged and need no account.

## [0.1.0] - 2026-12-04

First public release.

### Added
- `kerfkit check`: units, colour to layer mapping, live text, stray paths, zero-length and tiny segments, open paths
  (with slits and holding bridges told apart), loose fragments, self-intersections, double/overlapping cut lines,
  islands, overlapping parts, minimum feature/bridge width, minimum hole, bed fit, slot width against thickness and
  kerf, finger depth. Profiles for common jobs. SVG and DXF input. JSON output and exit codes for scripts.
- `kerfkit fix`: millimetre units, zero-length segments and stray nodes removed, colours mapped to cut/score/engrave
  (with overrides), fill-only shapes to cut outlines, double cuts merged, small gaps closed, optional kerf
  compensation.
- `kerfkit slot`, `kerfkit kerf`: slot, tab and dowel-hole widths; kerf from a square, part, hole, comb or slot gauge.
- `kerfkit refit`: redraw closed rectangular slots for a new thickness and kerf.
- `kerfkit gauge`, `kerfkit testsheet`: slot gauge with key, and a small test sheet with a kerf square.
- `kerfkit-mcp`: a dependency-free stdio MCP server with seven tools.
- Claude Code plugin and skill.

[0.1.0]: https://github.com/junixlabs/kerfkit/releases/tag/v0.1.0

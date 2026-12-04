---
description: Start or rebuild a laser-cut landmark model in MocMakes Fit from a short brief
argument-hint: "<what to model, size, sheet thickness> | <project id> rebuild [setup]"
---

Use the `fit` MCP server and the fit-projects skill.

- If $ARGUMENTS starts with a project id and says rebuild, call `build_project` for that project. Pass any setup I
  gave (bed size, thickness, kerf).
- Otherwise use $ARGUMENTS as the brief for `start_project`. Before starting, ask me for anything missing that matters,
  such as the size in mm or the sheet thickness. Do not guess.

Follow the job with `check_build_status` (`wait_seconds: 20`) and tell me each new step in one short line. When it is
done, show me the preview (`get_preview`) and the files (`get_files`). If Fit refuses or a limit is reached, give me
its sentence exactly as it is.

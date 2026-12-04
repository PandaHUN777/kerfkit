---
description: List my MocMakes Fit projects and what each one has ready to download
argument-hint: "[project name or id]"
---

Use the `fit` MCP server.

If $ARGUMENTS names a project, find it with `list_projects`. Then call `get_project` and `get_files` for it. Give me
the download links grouped by kind (cut sheets, day zips, guides), with the time they expire.

If $ARGUMENTS is empty, call `list_projects` and show each project on one line: id, title, kind, stage and when it
was last updated.

If the server asks me to sign in, tell me to run `/mcp`, pick `fit` and choose Authenticate.

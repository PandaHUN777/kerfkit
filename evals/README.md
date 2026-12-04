# Plugin evals

Run with `claude plugin eval . --mocks off --allow-tools mcp__plugin_kerfkit_kerfkit__check_laser_file
mcp__plugin_kerfkit_kerfkit__fix_laser_svg --no-publish` (the kerfkit MCP server must be able to start, so `uvx`
must be on PATH). Cases: check an SVG, fix an SVG, slot width, and an unrelated prompt the plugin must leave alone.

# Security policy

kerfkit reads files you give it and writes files where you tell it to. It makes no network calls and runs no code
from the files it reads.

## Supported versions

The latest release receives fixes.

## Reporting a vulnerability

Please report privately through GitHub: **Security > Report a vulnerability** on this repository
(https://github.com/junixlabs/kerfkit/security/advisories/new). Include a sample file if one triggers the problem.
You should get a first answer within 7 days. Please do not open a public issue for security problems.

Things we treat as security issues: a crafted SVG/DXF that makes kerfkit read or write files outside the paths given,
run code, or use memory/CPU far beyond the file's size; the MCP server acting on paths or tools it was not asked to.

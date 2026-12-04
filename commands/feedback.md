---
description: Report a kerfkit bug or idea as a GitHub issue (opens a prefilled issue link; nothing is sent automatically)
argument-hint: "[what happened, in your words]"
---

Help me file a kerfkit issue on GitHub. kerfkit runs on my machine and has no feedback server.

1. From $ARGUMENTS and this conversation, write:
   - a title (one line);
   - a body with what I ran (the kerfkit command or MCP tool and its options), what happened, and what I expected;
   - the kerfkit version (`kerfkit --version` if it is installed) and my OS.
   Do not paste my design file. If the problem depends on a file, say that I can attach a small example to the issue
   myself.
2. Show me the title and body and ask whether they are right.
3. When I confirm, give me this link with the title and body URL-encoded, for me to open:
   `https://github.com/junixlabs/kerfkit/issues/new?title=<title>&body=<body>&labels=feedback`
   Do not open it or send anything yourself.

If the problem is with MocMakes Fit (the `fit` server) rather than kerfkit, use `/kerfkit:fit-feedback` instead.

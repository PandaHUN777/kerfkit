---
description: Send feedback about MocMakes Fit (a bug, a file problem, an idea, a question or praise) to the MocMakes team
argument-hint: "[what happened, in your words]"
---

Use the `fit` MCP server's `send_feedback` tool.

1. Work out the kind (bug, file_problem, idea, question or praise) from $ARGUMENTS and this conversation. Then write
   a one-line title and a short description in my words: what I did, what happened, what I expected. Leave out
   passwords and personal details.
2. Show me the title, the description and the kind. Ask whether to attach the technical context: my last 10 Fit MCP
   calls (tool names, error codes, a hash of the arguments, times) and the ids of the project or job involved. That
   never includes file contents or anything from my files. Also ask whether I want an email when MocMakes replies.
3. Send only after I say yes, with `attach_context` and `notify_me` set as I answered. Then give me the feedback id
   (FB-...) and what happens next.

Later, `get_feedback_status` with that id shows the status and the reply.

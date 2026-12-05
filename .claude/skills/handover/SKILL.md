---
name: handover
description: Hand the work over to a fresh conversation (smaller context, cheaper requests). Use when the user agrees to a handover or types /handover.
---

# Handover to a fresh conversation

1. Write `.claude/cache/tkit/handover.md` in the project root (the folder with `.claude/tkit.toml`), at most 400
   words, with these headings:
   - `## Goal`: what the user wants now; quote their words where the wording matters.
   - `## Done`: results of this conversation: commits (hash, branch, pushed or not), changed files, numbers.
   - `## State`: branch, uncommitted changes (`git status --short`), running jobs, temporary files still needed.
   - `## Rules`: constraints and decisions of the user that still apply. Quote standing permissions in the user's
     words. An approval of one specific commit or action that is done does not carry over.
   - `## Next`: the next steps, in order.
   - `## Pointers`: files with line ranges and commands to start with.
   Leave out what CLAUDE.md, the project files or the git log already say.
2. Answer with exactly: "Handover written (N words). Type /clear: the next conversation starts with it. Then send
   your next message." Nothing else.

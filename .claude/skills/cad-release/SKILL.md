---
name: cad-release
description: Full rebuild, checks, export and documentation pass of the CAD project before a commit or a release; the mechanical steps run on cheaper models.
disable-model-invocation: true
model: sonnet
---

# CAD release pass

Orchestrate; subagents do the mechanical work. Stop and report at the first failure.

1. task-runner: `tkit run all` (every non-manual target, required ones first; up-to-date ones are skipped).
   It reports the verdicts and the metrics changes.
2. If anything failed: stop and report the failing checks.
3. task-runner: `tkit publish` (every target with a publish mapping). Only changed files are copied; it reports
   new, changed and no-longer-produced files.
4. Renders: if the project has a target for the committed pictures (usually `manual`) and the geometry changed
   since they were made (`tkit status`), task-runner runs it with `tkit run NAME --detach` and `tkit wait`.
5. doc-sync: give it the metrics changes and the list of changed parts; it updates READMEs, part tables and
   numbers.
6. change-reviewer: review `git diff` against the requirements.
7. Report: what was rebuilt, what changed in the outputs, which docs were edited, the reviewer's findings, and
   `git status --short` (counted when long). Don't commit unless the user asked for it.

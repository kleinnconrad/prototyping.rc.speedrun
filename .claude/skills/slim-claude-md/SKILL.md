---
name: slim-claude-md
description: Split an oversized CLAUDE.md into a short always-loaded core, path-scoped rules that load only with the files they concern, and on-demand skills, without losing a single requirement.
disable-model-invocation: true
---

# Slim CLAUDE.md

CLAUDE.md is loaded into every session and into every subagent that doesn't set `omitClaudeMd`. Claude Code
loads a rule in `.claude/rules/*.md` that has `paths:` frontmatter only once a matching file is read or edited.
Of a skill, only the description is always loaded. `@imports` do NOT reduce context: imported files load with
the file that imports them.

Goal: CLAUDE.md under ~150 lines that holds only what every task needs, nothing lost.

1. `tkit doctor`: note the always-loaded size. Copy CLAUDE.md to `.claude/cache/tkit/CLAUDE.before.md`.
2. Sort every paragraph and bullet of CLAUDE.md into one of these:
   - **core** (every task needs it): what the project is, global hard rules, layout, how to build and check
     (point to the tkit targets), documentation conventions, the tkit block.
   - **area rule** (only relevant when working on certain files): `.claude/rules/<area>.md` with frontmatter
     ```
     ---
     paths:
       - "src/module_a/**"
       - "docs/module_a.md"
     ---
     ```
     List the files of each area (code, its docs, its outputs) with `tkit map` and `tkit impact FILE`. A rule
     that concerns two areas goes into both files, or stays in the core.
   - **procedure** (steps used now and then: release, render everything, cost estimate):
     `.claude/skills/<name>/SKILL.md` with `name` and a one-line `description`.
   - **looks stale or duplicated** (repeats the README or the code, history of rejected attempts): keep it in
     its place and list it in your report. Never delete a requirement on your own.
3. Move text verbatim. No rewording in this pass: the coverage check compares sentences.
4. Keep a short "Where the rules are" list in CLAUDE.md: each rules file, what it covers, the paths that load
   it; each new skill.
5. Run `tkit coverage .claude/cache/tkit/CLAUDE.before.md CLAUDE.md .claude/rules/*.md .claude/skills/*/SKILL.md`.
   It must print "coverage OK"; put back every sentence it lists.
6. Keep each path-scoped rules file well under the on-demand limit (40,000 characters on a 200K context
   window); split a larger one.
7. `tkit doctor` again. Report: always-loaded size before and after, the files created with what they hold, and
   the rules you think are stale, for the user to decide.

Note: path-scoped rules load when Claude uses Read/Edit/Write (or `cat`) on a matching file, not on
`tkit show`. Edits always need a Read first, so a rule is in context before its files are changed.

---
name: tkit-tune
description: Fill in or improve .claude/tkit.toml for this project once - targets (build, test, render commands, success lines, metrics JSON, publish mappings), source and doc locations, guard limits.
disable-model-invocation: true
---

# Tune tkit for this project

Read `.claude/tkit.toml` and run `tkit doctor`. Then, spending as few tokens as you can (`tkit outline`,
`tkit find`, targeted reads; no whole-file reads):

1. Sources and docs: `project.source_dirs` (where the Python code is), `project.doc_globs` (READMEs, docs).
2. Targets: one `[targets.NAME]` for each thing that gets built or checked (a build per module, tests, lint,
   export, render).
   - `cmd`: the exact command, run from the project root, with the project's interpreter (`uv run python`,
     `.venv/bin/python`, ...).
   - `script`: the Python entry file when `cmd` doesn't name one; its import closure is the target's input.
   - `inputs`: input globs the import closure misses (data and parameter files, shell scripts, the outputs of
     other targets).
   - `success`: a regex for the line that means "all checks passed" (look at the script's last print).
   - `summary`: regexes for result lines worth seeing on every run (check results, key numbers).
   - `metrics`: JSON files the run writes (part lists, scores); tkit prints their value changes after each run.
   - `requires`: targets that must be up to date first (a render needs its build).
   - `timeout` in seconds; `manual = true` for long jobs that should run only when named (a full render set).
   - `[targets.NAME.publish]`: `"out/step/*.step" = "cad/module/step/"` copies outputs into the repo, only
     files whose content changed.
3. Slow checks or renders: add a quick preview variant (lower resolution or sample count) as its own target.
4. Python files without a module docstring (`tkit doctor` lists them): add a one-line docstring; the session
   map shows it as the file's purpose.
5. `tkit status`, then run one cheap target (`tkit run NAME`) to prove the config works. Report the final
   targets in a few lines.

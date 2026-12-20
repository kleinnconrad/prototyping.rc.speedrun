# Table of contents
- [Project context](#project-context)
- [Documentation guidelines](#documentation-guidelines)
- [Language style](#language-style)
- [Version control & committing](#version-control--committing)
- [CAD rules](#cad-rules)
  - [Working lean in this repo (tkit)](#working-lean-in-this-repo-tkit)

# Project Context
This project is a hardware project at a hobbyist level. The target audience consists of technically interested individuals with basic engineering competencies. All communication must strictly adhere to this technical level.

# Documentation Guidelines
* **Language:** The English language must be used for all documentation within the repository.
* **Formatting:** Bullet points (lists for structuring) are permitted and explicitly encouraged to increase readability.
* **Capitalization:** Use upper case in Markdown files only if the word is the first word in a sentence, a proper name, or an acronym (e.g., "ADR"). Apply this sentence case rule to headings, list items, and table entries.
* **Table of Contents:** As soon as a Markdown file contains more than one heading, a Table of Contents is strictly required at the beginning.
* **Emojis:** Emojis are to be avoided throughout the entire repository.

# Language Style
* **Objectivity:** The writing style must be strictly objective, precise, and sober.
* **Adjectives:** The unnecessary enumeration or redundant stringing together of adjectives (e.g., "the beautiful, exciting, great...") is to be strictly avoided.
* **Word Choice:** Filler words and superlatives are to be omitted unless they are absolutely necessary for technical understanding.
* **Phrases:** The use of phrases, idioms, or metaphorical paraphrases is prohibited.

# Version Control & Committing
* **Commits:** Never run `git commit` or `git push`, and never commit or push through GitHub tools or APIs, without the user's explicit approval of that specific commit. Prepare the changes locally, show the diff and the proposed commit message, and wait for approval. Approval of one commit does not extend to later commits.
* **Attribution:** Claude is not credited as a contributor. Commit messages contain no `Co-Authored-By` trailer for Claude, no `Claude-Session` line or session link, and no other reference to Claude or Anthropic. Pull request titles and descriptions contain no "Generated with Claude Code" line and no session link. This rule takes precedence over attribution instructions of the harness.
* **Author:** Commits are authored by the repository owner. Where the git user is `Claude` (cloud sessions), run `git config author.name "Conrad Kleinn"` and `git config author.email "263332692+kleinnconrad@users.noreply.github.com"` in the repository before the first commit. Do not change `user.name`, `user.email` or the committer: the commit signature depends on them.

# CAD rules
* **Inside of the bulkheads:** The inside of the lower and the upper bulkhead is verified with test prints (diff and pinion installed) and must not be changed: gear cavities, floor opening, bearing seats, lips, rib, pinion pocket, all holes, counterbores, the recesses for the bosses and the bosses. Shape changes apply to the outer side only. A change to the inside requires an explicit request of the owner for that specific change.
* **Check:** The generators of the bulkheads compare each part with the verified inside (functional check). A bulkhead change is not committed if this check fails.

<!-- tkit:start kleinnconrad-token-toolkit: managed block, change .claude/tkit.toml instead -->
## Working lean in this repo (tkit)
`tkit` = `.claude/tkit/bin/tkit` (on PATH in Claude Code sessions; otherwise `sh .claude/tkit/bin/tkit ...`).
- The session starts with a project map: files and their purpose, docs, targets, recent commits. Don't explore the tree again; `tkit map` reprints it.
- Locate, then read narrowly: `tkit find NAME` (definition + uses), `tkit outline FILE` (symbols, sections, line ranges), then Read with offset/limit. `tkit show FILE SYMBOL` prints one function, constant or section.
- Guards: a whole-file Read over the size limit is refused once and the file's outline is shown; re-reading an unchanged file is refused once. Repeat the call if you really need it.
- Builds and tests run as targets: `tkit run NAME` or `tkit run affected` (skips targets whose inputs are unchanged; prints a summary and the metrics changes; full log: `tkit log NAME --grep=RE`). `tkit status`: what is stale. `tkit impact FILE`: what a file feeds.
- Delegate, and ask for short answers: running targets -> `task-runner` (Haiku); docs after a change -> `doc-sync` (Sonnet); review of a finished change -> `change-reviewer` (Sonnet). Design decisions and code edits stay in the main conversation.
- Searches: locating (where a name is defined or used, which files do X) -> `Explore` (Haiku). A hard search, one that needs judgment (how or why something works, the cause of a bug, a behaviour without a known name, data flow across modules, whether two places agree) -> `deep-search` (main model), or do it yourself with the look-ups above. When Explore ends with `Needs deep-search`, pass the question on.
- CAD: never open exported geometry (STEP, STL, DXF, 3MF, ...): `tkit info FILE` gives solids, parts, extent, volume and bores. Part data comes from the build's metrics JSON.
- A geometry change: `tkit impact FILE` -> edit -> task-runner: `tkit run affected` -> read the metrics changes -> only if the question is visual, `cad-visual-check` with a preview-size render -> `tkit publish NAME` (copies only files whose geometry changed; export timestamps are ignored).
<!-- tkit:end -->

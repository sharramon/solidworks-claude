# Contributing

Everyone who uses these skills teaches them something: a call that fails on their SolidWorks version, a better way to build
a feature, a printing rule from the lab. This guide says where each kind of knowledge goes and how it gets back to everyone.
You do not need to write code to contribute; most of it is plain text that Claude writes while you work.

## Where knowledge goes

| You learned... | It goes in | Example |
|---|---|---|
| how to design or make a part well (any version) | `sw-design-rules/` (`SKILL.md`, `printing.md`, `fasteners.md`, or a new topic file) | "print M3 holes at 3.4, not 3.2" |
| an API call that failed, and why | a NEW file in `sw-api-errorlog/log/` | `log/2026-12-22_AddDimension2_returns-None.md` |
| the way that works for an API task (all versions) | `solidworks-native/RECIPES.md` | "to chamfer an edge, do ..." |
| something that differs only on your SolidWorks version | `sw-version-compat/versions/<year>.md` | "2026: SaveAs3 needs X" |
| your version's API snapshot | `sw-version-compat/manifests/sw<year>.json` (written by `version_check.py`) | |
| facts about one project (files, receivers, the robot head) | that project's own `CLAUDE.md`, NOT this repo | |

Claude does most of this itself while working (the skills tell it to). You can also just say it in plain words -
"remember: always leave 0.5 mm for sliding fits" - and Claude writes it to the right place and tells you where.

## Rules that keep merges painless
- **One file per log entry**, named by date and topic. Never renumber or rename existing entries (recipes link to them).
- **Version notes only in your own version's file** (`versions/2026.md` if you are on 2026).
- **Design rules**: add a bullet at the end of the right section, with `[source, date, confidence]`. If you disagree with an existing
  rule, change it in the pull request and say why in the description; don't delete it silently.
- **Recipes**: small edits. Mark a recipe *verified* only after it ran; say on which version.
- **No machine paths, no personal details** (names, emails, licence info) in anything shared. Say "a collaborator", "the project folder".
- Keep each skill's `## Purpose` section as it is; improve the instructions under it.

## How to send it back
1. Pull first: `git pull`.
2. Work as usual. When you are done for the day, look at what changed: `git status` (or ask Claude: "what did you add to the skills today?").
3. Make a branch and commit: `git checkout -b <your-name>/<topic>`, `git add .claude/skills`, `git commit -m "2026: save-as notes, printing hole sizes"`.
4. Push and open a pull request: `git push -u origin <branch>`, then open the PR on the repo host (or ask Claude to).
5. The other side reviews and merges. After their next `git pull`, their Claude knows what yours learned.

## First time on a new machine or version
```
pip install -r requirements.txt
python .claude/skills/sw-version-compat/version_check.py --build
```
Commit the new `manifests/sw<year>.json` and your `versions/<year>.md` in your first pull request: it tells everyone how the
skills behave on your version.

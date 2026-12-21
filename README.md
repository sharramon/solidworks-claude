# solidworks-claude

**AI tooling for SolidWorks.** A set of [Claude Code](https://docs.claude.com/en/docs/claude-code) skills and Python helpers
that let Claude build and edit **native, editable SolidWorks models** through the SolidWorks API, and get better at it
every time it is used.

This repo is about the *tooling*, not about any one 3D model. The model in `examples/` is a demo of what the tooling produces;
your own CAD projects live in their own folders and use these skills.

## The idea

Asking an AI for CAD usually gets you a mesh or a script-generated body: it may look right, but the moment something has to
change, nobody can edit it. Here the goal is the opposite: **a model a person can own.** Claude works inside SolidWorks the
way an engineer would, so the result is a normal SolidWorks model:

- every shape is a **named sketch, dimensions/relations and a named feature** ("Wing holes", not "Cut-Extrude12");
- every design decision is a **global variable** (Tools > Equations) with a **round value** (4.0, not 3.93);
- changes are made **in place** in the existing feature tree (change a variable, edit a sketch, suppress a feature), never by
  regenerating the part;
- you can edit the model by hand between sessions; Claude re-reads it before every change.

Three problems have to be solved for that to work, and each has its own part of the repo:

| problem | how this repo solves it |
|---|---|
| Driving SolidWorks reliably from code is full of traps (COM binding quirks, enum values, silent failures) and an AI misremembers APIs with confidence | a **recipe book** ("to do X, do it this way") backed by an **error log** of every failure and its cause. Claude checks the recipes before an API task, checks past failures first when something breaks, and turns every solved failure into a recipe. |
| People use different SolidWorks versions (2026, 2027, ...) | the helpers detect the installed version; an **API snapshot per version** shows exactly what differs; **per-version notes** hold only the differences, so the shared knowledge stays shared |
| Good modelling and making know-how (round numbers, naming, printability, fastener access) lives in people's heads | a **design-rules** skill in plain language, where people who know better than Claude teach it, no code needed |

Everything Claude learns is written to plain files in this repo, so it is shared: a collaborator's lessons on their machine and
version come back by pull request and every user's next session knows them.

## How it works

Open [`docs/flow.html`](docs/flow.html) in a browser (download it; GitHub shows the source) for an interactive walk-through of
the architecture and six scenarios: startup on a new machine, changing a value, adding a feature, hand edits, a failing call,
and review + send.

```
 you ──► Claude Code ──► skill (picked by its description) ──► Python helper ──► SolidWorks COM API ──► your model
            ▲                      │            ▲
            │                      ▼            │
     project CLAUDE.md      recipes / log / version notes / design rules  (plain files, shared via git)
```

1. **Startup** (first use on a machine or a new SolidWorks version): `version_check.py` reads the installed API (no SolidWorks
   needed), records `manifests/sw<year>.json`, compares it with the versions already recorded, then a build test makes and edits
   a throwaway part.
2. **Modelling**: your request ("make the wings 6 mm", "add four M3 holes on a 20 x 30 pattern") goes to `solidworks-native`:
   recipe lookup -> backup -> re-read the model -> smallest native change -> rebuild check -> measurements of what changed.
3. **When a call fails**: search the recipes, the log and the notes for your version for the method and symptom; apply the known
   fix, or diagnose, classify and log it; then update the recipe and the helper.
4. **Before sharing**: `sw-design-review` audits the model against the design rules and proposes fixes; `sw-export-share` makes
   STEP / STL / copies for an older SolidWorks version.

## What's inside

| skill (`.claude/skills/`) | purpose |
|---|---|
| `solidworks-native` | build and edit parts and assemblies in place; `RECIPES.md`, `swlib.py`, `check_setup.py` |
| `sw-api-errorlog` | `log/`: every API failure, its cause and class, one file per entry |
| `sw-version-compat` | API snapshots and notes per SolidWorks version; `version_check.py` |
| `sw-design-rules` | how to design a good, editable, printable part: numbers, naming, structure, fasteners, printing |
| `sw-design-review` | audit a model against the rules and propose fixes (changes nothing) |
| `sw-measure` | measurements a person can model with: hole centre to centre, X/Y/Z sizes, clearances, as a table |
| `sw-export-share` | STEP / STL / screenshots, copies for an older SolidWorks version, send folders |

Every skill starts with a **Purpose** section (why it exists, what success looks like) before its instructions. The purpose
stays fixed; the instructions are improved by Claude as it learns, and a version-specific copy keeps the same purpose.

Also: `templates/CLAUDE.project.md` (project facts for your own CAD project), `docs/flow.html`, `examples/`, `CONTRIBUTING.md`.

## Requirements
- Windows with a licensed **SolidWorks** (used with 2027; 2026 support is built in and being verified)
- **Python 3.10+** with `pywin32` and `numpy`
- **Claude Code**

## Setup
```
git clone https://github.com/sharramon/solidworks-claude
cd solidworks-claude
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python .claude\skills\sw-version-compat\version_check.py --build
```

## Use it in your project
- Copy `.claude/skills/*` into your CAD project's `.claude/skills/` (or into `%USERPROFILE%\.claude\skills\` for every project),
  or link the folder so updates arrive with `git pull`.
- Copy `templates/CLAUDE.project.md` to your project root as `CLAUDE.md` and fill it in: which files are the master model,
  the part frame, key variables, values that must stay as they are. Skills never hard-code a path; project facts live there.
- Then just ask: "make the wall 4 mm", "review the model before I send it", "measure the hole pattern on the plate",
  "save a 2026 copy for a collaborator".

## Demo
`examples/g1-twist2-head-mount/`: a printed mount that puts the TWIST2 neck on a Unitree G1 robot head, designed with these
skills. Native SolidWorks 2026 files (feature tree + global variables), STEP and STL. See its README.

![demo](examples/g1-twist2-head-mount/images/assembly_iso.jpg)

## Contributing
New log entries, recipes, version notes and design rules are the most valuable contributions; most are written by Claude
while you work. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Status and limits
- Windows + SolidWorks only (COM API); a SolidWorks licence is needed.
- Recipes marked *verified* ran on SolidWorks 2027. The newest helpers (design review, hole/feature measurements, packaged
  2026 export) are marked *unverified* until their first run on a real model.
- Claude can make mistakes in CAD like anywhere else: keep backups (the skills make one before every edit), review the
  feature tree, and check fit-critical numbers.

## Licence
MIT for the tooling (`LICENSE`). Third-party reference geometry in the demo: see `THIRD_PARTY_NOTICES.md`.

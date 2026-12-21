# solidworks-claude

**AI tooling for SolidWorks.** Claude Code skills that build and edit native, editable SolidWorks models.

## Executive summary

Ask an AI for CAD and you usually get a dead mesh. This repo makes [Claude Code](https://code.claude.com/docs/en/setup) work
*inside* SolidWorks through its API, the way an engineer would. Every shape is a named sketch and feature, and every design
decision is a global variable with a round value. Changes are made in place, so a person can open the result and keep
editing it by hand. The tooling also learns: each API failure is logged with its cause and turned into a recipe, and
version differences and design know-how are written to shared files. Lessons from any user, on any SolidWorks version, reach
everyone through git. This repo is the tooling; the model in `examples/` is only a demo.

## Use it

1. Install everything below, then open your CAD project folder in Claude Code.
2. Copy `.claude/skills/` from this repo into your project (or link it), and copy `templates/CLAUDE.project.md` to your
   project as `CLAUDE.md`. Fill it in: which files are the master model, the axes, and the key variables.
3. Ask in plain words:

| you say | what happens |
|---|---|
| "make the wall 4 mm" | backs up the part, changes the global variable in place, checks the rebuild, reports old → new |
| "add four M3 holes on a 20 × 30 pattern" | named sketch + cut, sizes as globals, then a hole table |
| "measure the hole pattern on the plate" | hole centres and centre-to-centre distances, as a table |
| "review the model before I send it" | lists non-round values, unnamed features, under-defined sketches; proposes fixes |
| "save a 2026 copy for a collaborator" | STEP / STL plus SolidWorks 2026 copies that keep the feature history |

On first use, Claude runs a version check and a build test before touching your model.

## Installation

| what | where | notes |
|---|---|---|
| **SolidWorks** 2026 or 2027, licensed, Windows | [SOLIDWORKS Downloads](https://www.solidworks.com/support/downloads) (subscription customers; otherwise your reseller) · [install guide 2026](https://files.solidworks.com/Supportfiles/SW_Installation_Guide/2026/English/install_guide.pdf) | The API ships with SolidWorks: no extra SDK. Start SolidWorks once after installing. |
| **Python** 3.10+ (64-bit) | [python.org/downloads/windows](https://www.python.org/downloads/windows/) | Tick "Add python.exe to PATH". |
| **pywin32** | [pypi.org/project/pywin32](https://pypi.org/project/pywin32/) | Python ↔ COM bridge to SolidWorks. Installed by `requirements.txt`. |
| **numpy** | [numpy.org/install](https://numpy.org/install/) | Geometry maths. Installed by `requirements.txt`. |
| **Claude Code** | [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup) | PowerShell: `irm https://claude.ai/install.ps1 \| iex` |
| **Git** | [git-scm.com/downloads/win](https://git-scm.com/downloads/win) | To clone, pull updates and contribute. |

```
git clone https://github.com/sharramon/solidworks-claude
cd solidworks-claude
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python .claude\skills\sw-version-compat\version_check.py --build
```
The last line compares the SolidWorks API on your machine with the versions already recorded. It then makes and edits a
throwaway part to prove the setup works, and closes it without saving.

## More

### How it works

```mermaid
flowchart LR
    U[You: request or hand edit] --> C[Claude Code]
    P[project CLAUDE.md] --> C
    C --> S[skill picked by its description]
    S --> H[Python helper] --> A[SolidWorks COM API] --> M[(your model)]
    K[(recipes · failure log · version notes · design rules)] <--> S
    K <-. "git pull / PR" .-> O[other users and versions]
```

Before an API task, Claude looks up the **recipe**. When a call fails, it checks the **log** of past failures first. When it
solves something new, it writes a log entry and a recipe. Differences between SolidWorks versions go in **per-version notes**,
and know-how from people goes in the **design rules**.

For an interactive walk-through of the architecture and six scenarios, download [`docs/flow.html`](docs/flow.html) and open it
in a browser.

### Skills (`.claude/skills/`)

| skill | purpose |
|---|---|
| `solidworks-native` | build and edit in place; `RECIPES.md`, `swlib.py` |
| `sw-api-errorlog` | every API failure and its cause, one file per entry |
| `sw-version-compat` | API snapshot and notes per SolidWorks version |
| `sw-design-rules` | round numbers, naming, fasteners, printing: plain language, anyone can add |
| `sw-design-review` | audit a model and propose fixes |
| `sw-measure` | hole centres, X/Y/Z sizes, clearances |
| `sw-export-share` | STEP / STL / older-version copies |

Each skill starts with a **Purpose** section. The purpose stays fixed, and the instructions under it are improved as Claude learns.

### Demo
`examples/g1-twist2-head-mount/` is a printed mount that puts the TWIST2 neck on a Unitree G1 robot head. It was built with
these skills and includes SolidWorks 2026 files, STEP and STL.

![demo](examples/g1-twist2-head-mount/images/assembly_iso.jpg)

### Contributing · status · licence
- New log entries, recipes, version notes and design rules are the most useful contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).
- Windows only (COM API). Recipes marked *verified* ran on SolidWorks 2027. The newest helpers (review, measurements, packaged
  2026 export) stay *unverified* until their first run. Keep backups and check fit-critical numbers.
- MIT ([LICENSE](LICENSE)). Third-party reference geometry in the demo: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

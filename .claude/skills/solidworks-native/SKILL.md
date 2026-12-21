---
name: solidworks-native
description: Build or edit 3D parts and assemblies NATIVELY in SolidWorks - real sketches, dimensions, relations, global-variable equations and named features, edited in place in the open model - driven through the SolidWorks COM API from Python. Use for any CAD shape creation or change (new part, add/remove/resize a feature, change a design variable, add hardware to an assembly). Do NOT generate geometry in CadQuery, OpenSCAD or another kernel and import it. For exports and sharing use sw-export-share, for measurements and fit checks sw-measure, for a model audit sw-design-review.
---

# SolidWorks-native CAD

## Purpose
Let Claude produce CAD that a human engineer can **own**: open it, understand it, and change any design decision by hand,
long after the conversation is gone. Generated or imported geometry can look right and still be useless the moment
something must change. So the model in SolidWorks is the master, and every decision in it is a named, editable thing.
Success = a person opens the file, finds each design decision as a named variable, sketch or feature, changes it, and the
model rebuilds without errors.

## Maintaining these skills
These skills are meant to be improved by Claude as it works: **the Purpose of each skill stays fixed, the function evolves.**
- New way that works -> a recipe in RECIPES.md. A failure -> a new file in `sw-api-errorlog/log/`. Only one version differs -> `sw-version-compat/versions/<year>.md`. User or reviewer feedback on design -> `sw-design-rules`.
- Project facts (files, frames, variables, receivers) -> the project's CLAUDE.md, never a skill.
- A different SolidWorks version needs something different -> see `sw-version-compat` (branch in the helper first; a parallel
  `<skill>-sw<year>/` folder only when the instructions themselves diverge). A parallel folder keeps the Purpose section word for word.
- A new kind of task that fits no skill's Purpose -> a new skill with its own Purpose section, not a bolt-on to this one.

The model in SolidWorks is the **master**. Every shape is a named sketch + dimensions/relations + a named feature,
and design numbers live in **global variables** (Tools > Equations). Changes are made **in place** in the existing
feature tree - the way a person would edit it - never by regenerating the part from a script or importing bodies.
The goal: a model a person can open, understand and edit by hand (change a variable, edit a sketch, suppress a feature).
Python (pywin32) is only the remote control; the helper library is `swlib.py` in this skill's folder.

## Where things are (no hard-coded paths)
- `SKILL_DIR` = the folder this SKILL.md is in (Claude Code shows it when the skill loads). Sibling skills are in `SKILL_DIR/..`.
- The project's own facts - which files are the master model, its frame (axes, units), its global variables, who receives
  the files - live in the project's `CLAUDE.md`, never in this skill. If a project has none, ask, then write it
  (template: `templates/CLAUDE.project.md` in this repo).
- Paths in scripts are relative to the project root or come from `CLAUDE.md`. SolidWorks' own files are found by asking
  SolidWorks: `install_dir()`, `enum()`, `tlb_module_file()` in swlib.

## Recipes first, failures second - every time
- **Before** an API task: look it up in `RECIPES.md` (this folder) - "to do X, do it this way". Use that way.
  If the task is not there, check the real signature (`tlb_module_file()`) and enum values (`enum("sw..._e")`) instead of recalling them.
- **When something fails**: grep `RECIPES.md`, `../sw-api-errorlog/log/` and `../sw-version-compat/versions/<installed year>.md` for the method name and the symptom. If we hit
  it before, apply that fix and name the entry. If not, follow the `sw-api-errorlog` skill: diagnose, classify, log, retry.
- **After it works**: add or correct the recipe (`Why: E-nnn`), so the next attempt is right the first time.
- **Design feedback** from the user or reviewers (not API errors) goes into `sw-design-rules` (or the project's CLAUDE.md if it is only about that project), not the log.

## Setup
- Windows, a licensed SolidWorks (tested on 2026 and 2027), Python 3.10+ with `pywin32` and `numpy` (`pip install -r requirements.txt`
  at the repo root, ideally in a venv).
- **First use on a machine or a new SolidWorks version**: run `python SKILL_DIR/../sw-version-compat/version_check.py --build` (API differences
  from the recorded versions, then the build test) and follow `sw-version-compat`. After a swlib change, or when a basic call fails strangely:
  `python SKILL_DIR/check_setup.py --build`
  BEFORE touching the user's model. It names the missing piece (packages, type library, connection, constants) and builds and edits a
  throwaway box. Report its output to the user in plain words.
- Task scripts go in a scratch folder, not the project: `sys.path.insert(0, SKILL_DIR)`, `from swlib import *`.

## SolidWorks versions
- `swlib` uses the newest SolidWorks type library installed (major = year - 1992: 2026 = 34, 2027 = 35) and connects to THAT version
  (`SldWorks.Application.<major>`), so with two versions installed the API and the running program match. `SW_TLB_MAJOR=34` forces 2026.
- The helpers only use API calls that exist in both 2026 and 2027. Log entries say which version they were found on; a recipe verified
  on one version is *likely* on the other - if it fails there, log it with the version and add the difference to the recipe.
- Files only open in the SAME or a NEWER SolidWorks. A model saved by 2027 cannot be opened by 2026: to share, make a copy for the older
  version (`sw-export-share`, up to two releases back) or send STEP.
- Saving as a previous version works up to two releases back from the INSTALLED version (2027 -> 2026, 2025; 2026 -> 2025, 2024).

## Workflow for an EDIT (the normal case)
1. **Backup first**: `P.save_copy(<name>_before_<change>.SLDPRT)` or a dated copy in the project's snapshot folder. Never overwrite a file the user did not ask to change.
2. **Inspect**: `P = attach(path)`, then `P.features()` (tree order, types, suppressed) and `P.equations()` (globals + linked dimensions). The user may have edited by hand since last time: always re-read, never assume.
3. **Prefer the smallest native change**, in this order:
   - change a global variable: `P.set_global("WALL_T", 4)`
   - suppress a feature (reversible) while the user decides: `P.suppress([...])`; delete only once confirmed: `P.delete([...])`
   - edit a sketch / add a feature: `P.rollback_before("<feature it must precede>")`, build with the helpers, `P.rollback_end()`
4. **Rebuild and verify**: `P.rebuild()`, `P.rebuild_errors()` must be empty; new sketches fully defined (`end_dims()` == 3);
   before saving, every original feature name still exists except the ones meant to go. Run big edits in stages with a check after each.
5. **Save**, then report what changed in plain words: which feature, which variable, old -> new (and measurements per `sw-measure`).

## Building NEW geometry
`P = Part(sw, new_part(sw))`, `P.init_dims()`, `P.var("NAME", value)` for each design number, then per feature:
`P.sketch(plane, "Name")` -> draw (`rect`, `circle_dims`, `hexagon`, `poly`, `arc3`, `spline`) with `L=`/`pos=`/`D_expr=` expressions
that reference the globals -> `P.end_sketch()`, `P.end_dims()` -> `P.extrude/cut/loft/mirror(...)` -> `P.link_feature(name, '"VAR"')` for depths.
Draw geometry at its exact value first, then add dimensions and equations, so nothing jumps when the equations solve.
Geometry fitted to scanned/measured data uses Fixed relations (`fix_all()`); designed geometry uses dimensions.

## Design rules
How the part should be designed - round numbers, naming, globals, fully defined sketches, fasteners, printing - is in
`sw-design-rules`, shared by every version. Follow it on every build and edit. Rules this skill adds for working through the API:
- Never leave a part with rebuild errors; never silently delete user geometry; never close or overwrite documents the user has open.
- If a change is one click in the UI, say so and give the steps instead of scripting it.
## The five traps that bite most often (all in RECIPES.md)
- Wrap objects with `T(obj, "IModelDoc2")`; pass `0` for [out] params and unpack the tuple.
- Enum values come from `enum("sw..._e")`, never from memory.
- Find a new feature by diffing names, never `FeatureByPositionReverse(0)`.
- After a delete, `clean_equations()`; after every stage, `rebuild_errors()` must be empty.
- API units are metres; swlib helpers take mm.

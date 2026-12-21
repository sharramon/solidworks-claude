---
name: sw-design-review
description: Audit a SolidWorks part or assembly against the design rules (sw-design-rules) before it is shared or after a big edit - non-round globals and dimensions, design numbers not tied to a global variable, unused globals, sketches not fully defined, default feature names ("Boss-Extrude37"), rebuild and equation errors, suppressed leftovers - and propose a fix for each, without changing the model. Use when asked to review, clean up, audit or "make it a good model", or before sending files to someone.
---

# Design review

## Purpose
A model is good when someone else can open, understand and change it. Odd numbers (3.93), anonymous features
("Cut-Extrude12"), under-defined sketches and stray variables make a model hard to own even if its shape is right.
This review catches them **before** the model is shared or built on, while fixing is cheap. Success = no "fix" items left,
and a conscious decision recorded for every "look" item.

Helper: `swreview.py` in this folder. It only READS the model and returns findings; the fixes are made afterwards with
`solidworks-native`, one decision at a time, after the user agreed to them.

## Run it
```python
sys.path.insert(0, os.path.join(SKILL_DIR))            # this folder
from swreview import *
P = attach(<part path from the project's CLAUDE.md>)
F = audit(P, keep=[...])                              # keep: standard sizes / purchased-part dims listed in CLAUDE.md
print(report(F, "head_mount"))
```
For an assembly, audit each part that the project owns (not imported reference bodies or library hardware).
`audit` is *unverified* until its first run: check a few findings by hand, then log it (sw-api-errorlog) and mark it verified here.

## What it checks, and the rule behind each
The rules themselves live in `sw-design-rules`; this table is what the script can check automatically. Rules it cannot check
(fastener access, printing) are reviewed by reading `sw-design-rules/fasteners.md` and `printing.md` against the model.

| check | rule | severity |
|---|---|---|
| rebuild errors | never leave a part with rebuild errors | fix |
| equations pointing at deleted features | delete leaves them behind (LOG E-018) | fix |
| non-round global (e.g. 3.93) | whole mm, then 0.1 steps, 0.25 last resort | fix |
| global on a 0.25 step | 0.1 steps first | look |
| non-round literal dimension | same | fix |
| literal dimension not tied to a global | design numbers live in globals | look |
| unused global | keep the equation list readable | look |
| sketch not fully defined (status != 3) | dimension it, or Fix it if it is fitted to scan data | fix |
| default name (Sketch12, Cut-Extrude3) | name everything for what it is | fix |
| suppressed feature | decide: keep or delete | look |

## Then
1. Show the report, grouped: **fix** first, then **look**. For every non-round value give the proposal and what it moves
   (which features follow that global), and ask before changing anything the user did not ask to change.
2. Round the DRIVING values only; derived values follow. Values fitted to scan data may stay odd if they are Fixed geometry, not typed numbers.
3. Make the agreed changes with `solidworks-native` (backup first), re-run `audit`, and report old -> new.
4. Not checked by the script, look by eye: feature order (cuts after what they trim), sensible global names (UPPER_SNAKE, a unit-free
   meaning), a comment on globals whose meaning is not obvious, and that the model opens without missing references.

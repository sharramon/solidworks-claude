---
name: sw-design-rules
description: How to design a good, editable, makeable part - independent of SolidWorks version and of the API. Round design values, naming and model structure, global variables, fully defined sketches, fitted vs designed geometry, fasteners and access, 3D-printing practice. Use whenever choosing a dimension, a feature or a structure for a part, when the user or a reviewer gives design feedback (record it here), and together with solidworks-native for every build or edit and sw-design-review for every audit.
---

# Design rules

## Purpose
How to drive SolidWorks from code changes with every version; how to design a good part does not. This skill holds the
**modelling and making knowledge** that is true on any version and with any API: what makes a model easy to own, and a part
easy to build. It is also the place where people who know SolidWorks and printing better than Claude teach it, in plain
language, no code needed. Success = a model built by Claude follows these rules without being reminded, and every piece of
design feedback a person gives is written here once, with who gave it and why.

## How a rule is written
One bullet per rule: **the rule**, then *why*, then the source and how sure (`[source, date, confidence]`).
Confidence: `agreed` (the team decided), `measured` (checked on a real part), `starting value` (sensible default, not yet checked).
Core rules are in this file. Topics that grow (printing, fasteners) have their own file in this folder, so two people adding
rules about different topics do not edit the same file. Project-only facts (this robot head, this receiver) go in the
project's CLAUDE.md, not here.

## Numbers
- Every value a person types or reads (globals, sketch dimensions, feature depths) is round: whole mm first (4.0, not 3.93); if a finer
  step is really needed, 0.1 steps (4.1, 4.2); 0.25 only as a last resort; never 0.01 steps. *Odd numbers are hard to read, check and
  communicate, and the precision is usually not real.* [user, 2026-12-20, agreed]
- Round the DRIVING value, so derived values come out round too. *Rounding a derived value alone breaks the link to its cause.* [user, 2026-12-20, agreed]
- When a measurement or fit gives an odd number, round it and say which way and why: up for clearance, down for interference.
  [2026-12-20, agreed]
- Scanned or measured geometry never justifies more precision than its source (a ±2 mm scan: 0.5 mm at best). [2026-12-20, agreed]
- Keep as given, and say so: standard sizes (M4 clearance 4.3 / 4.5, nut across-flats 7.0) and dimensions fixed by a purchased part.
  [2026-12-20, agreed]

## Model structure
- Name every sketch, plane and feature for what it is ("Wing holes", "Wing holes sketch"). No "Boss-Extrude37". *The tree is the
  documentation.* [2026-12-17, agreed]
- Design decisions live in global variables (Tools > Equations) with UPPER_SNAKE names; features reference them. *One place to change
  a decision.* [2026-12-17, agreed]
- Designed sketches are fully defined by dimensions; geometry fitted to scan or measured data is Fixed instead, and named as fitted.
  *Under-defined sketches move when something else changes.* [2026-12-17, agreed]
- Feature order matters: anything a cut must trim goes before the cut. [2026-12-17, agreed]
- Edit in place: change a variable, then a sketch, then add or suppress a feature. Never rebuild a part from scratch to change it,
  never import bodies for designed parts. *The person who owns the model must recognise it after the edit.* [user, 2026-12-17, agreed]
- Suppress first, delete once the user confirms. [2026-12-17, agreed]

## Fasteners and access
See `fasteners.md` (this folder).

## 3D printing
See `printing.md` (this folder).

## Reporting
- Measurements a person can model with: hole centre to hole centre, X/Y/Z size and position of features, walls, clearances at named
  spots. Not volumes or raw box corners. Details: `sw-measure`. [reviewer via user, 2026-12-20, agreed]

## Adding a rule
When a person gives design feedback ("too thick", "always leave 0.2 mm", "I can't reach that nut"), write it here (or in the topic
file) in the format above before the session ends, and tell them in one line where it went. If it contradicts a rule, do not
overwrite silently: show both and ask which one holds. Shared back to the repo by pull request (CONTRIBUTING.md).

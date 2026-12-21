# Demo: a printed mount for a robot head, built with these skills

![assembly](images/assembly_iso.jpg)

A slide-on mount that puts the 2-DoF [TWIST2](https://yanjieze.com/projects/TWIST2/) neck on a Unitree G1 humanoid head,
designed by talking to Claude Code with the skills in this repo. It is here as an **example of the kind of model the tooling
produces**, not as a product: open the SolidWorks files and look at the feature tree and the global variables.

## What to look at
- `sw2026/G1_head_mount.SLDASM` (SolidWorks 2026 or newer). Every printed part is native: named sketches, dimensions,
  relations and named features ("Deck fill", "Wings L", "Head clearance"), with the design numbers as global variables
  (Tools > Equations: `DECK_*`, `WING_*`, `BOLT_D`, `SPACER_*`...). Change one and rebuild.
- The geometry fitted to the scanned head (cap arches, the "Head clearance" loft) is Fixed instead of dimensioned, and named as such.
- `CLAUDE.md`: the project facts the skills read (files, part frame, values to keep). This is the filled-in version of
  `templates/CLAUDE.project.md`.

## Files
| folder | contents |
|---|---|
| `sw2026/` | native SolidWorks 2026 files with full history: assembly, `head_mount` (the blue mount / cap), `top_plate` (red), `spacers/` (rear 11.5, front 16.1), `hardware/` (M4 bolt, washer, nyloc nut, sizes as globals), `reference/` (imported head, neck, screws: not parametric) |
| `step/` | exact geometry without history: the two printed parts and the whole assembly |
| `stl/` | print files in mm: mount, top plate, rear and front spacer (print 2 of each) |
| `images/` | renders |

## The parts
- **Mount** (`head_mount`): slides onto the head from behind, 3 mm cap wall, solid deck zone ("Deck fill"), six flat wings with
  4.5 mm holes. Print at ~30 % infill; the flat underside behind the head may need removable support depending on orientation.
- **Top plate**: carries the TWIST2 neck (16 x 30 pattern, d2.4) and an M3 grid; clamped to the wings by 6 x M4x20 bolts, washers
  and nyloc nuts, tightened from the top.
- **Spacers**: replace the stock TWIST2 10 mm spacer (each = 10 mm + the drop from the TWIST2 stop to this mount's seat).
  4 x M4x25 head screws from below.

## Status
- This is the design as printed for the first fit test. It has **not** been through `sw-design-review` yet; some values are
  still odd (for example spacers 11.51 / 16.07 in the model, printed as 11.5 / 16.1). Running the review on it is a good first exercise.
- The head pocket depth (10 mm) is assumed, not measured. The head mesh is accurate to about ±2-4 mm.
- `reference/` parts are imported meshes (see the licence notes in `THIRD_PARTY_NOTICES.md` at the repo root).

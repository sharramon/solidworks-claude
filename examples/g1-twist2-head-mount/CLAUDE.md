# G1 + TWIST2 head mount (SolidWorks) - example project CLAUDE.md

Filled-in version of `templates/CLAUDE.project.md`. All paths are relative to this folder.

## Rule: SolidWorks is the master
- The design lives in `sw2026/` (open `sw2026/G1_head_mount.SLDASM`). It is the only source of truth.
- Every creation or edit of geometry goes through SolidWorks with the `solidworks-native` skill, edited IN PLACE.
- The user may edit the model by hand between sessions: re-read the feature tree and equations before changing anything.
- Back up before an edit (a dated copy in `snapshots/`). Do not close or overwrite documents the user has open.

## The model
| file | what it is | frame / units |
|---|---|---|
| `sw2026/head_mount.SLDPRT` | the printed mount ("cap" = its top / deck zone). Globals DECK_*, WING_*, BOLT_D, NUT_AF/H, PLATE_T, BOSS_D, HEAD_SCREW_D, CB_D, VENT_D, DECK_FILL_DEPTH | X = robot left, Y = up, Z = forward, mm |
| `sw2026/top_plate.SLDPRT` | the separate top plate. Globals CAVITY, T_PLAT, T_WALLS, T_WING, NECK_*, GRID_D | same |
| `sw2026/spacers/*.SLDPRT` | printed head spacers. Globals SPACER_OD, SPACER_ID, SPACER_L, SPACER_CHAMFER | axis along Y |
| `sw2026/hardware/` | M4x20 bolt, washer, nyloc nut: Fixed in the mount frame, no mates; rerun placement if WING_* change | |
| `sw2026/reference/` | imported head, neck, head screws, stock spacers: not parametric | |

- Fitted geometry (cap arches, "Head clearance" loft, hoops, plate outline) uses Fixed relations: it is fitted to the head scan (±2-4 mm).
- Assembly: head_mount-1 / top_plate-1 at t = (0, 461.82, 24.2) mm, tilted 2.5 deg; the head at identity.

## Keep as given (the design review will not round these)
- M4 clearance 4.3 / 4.5, counterbore d8, nut across-flats 7.0, spacer tube OD 7.8 / ID 4.3.
- TWIST2 neck holes d2.4 on 16 x 30; TWIST2 head hole pattern 72.000 / 87.000 / 52.538.

## Trusted facts and open questions
- Head M4 points are d8 pockets on the underside; spacers are pressed up into them and stand 1.5 mm below the head.
- Head pocket depth 10 mm: assumed, NOT measured.
- Cap gap: 1 mm on top, 0.5 mm on the sides; the cap is open at the front; the mount slides on from behind.
- Fasteners are tightened from the top; wings are flat with plain holes so any M4 bolt type works.

## Sharing
- Receiver: a collaborator in the lab who prints the parts, on SolidWorks 2026. Send: STL per printed part, STEP, and 2026 copies
  (`sw-export-share`), in a dated send folder with zips named by type.

# <Project name> (SolidWorks)

Copy this file to the root of your CAD project as `CLAUDE.md` and fill it in. The skills read their project facts from here,
so they never need a hard-coded path. All paths below are RELATIVE to this file's folder.

## Rule: SolidWorks is the master
- The design lives in `<master folder>/` (open `<master folder>/<assembly>.SLDASM`). It is the only source of truth.
- Every creation or edit of geometry goes through SolidWorks with the `solidworks-native` skill: named sketches, dimensions,
  relations, global variables and named features, edited IN PLACE. No geometry from other kernels, no imported bodies for designed parts.
- I may edit the model by hand between sessions: re-read the feature tree and equations before changing anything.
- Back up before an edit (a dated copy in `<snapshots folder>/`). Do not close or overwrite documents I have open.

## The model
| file | what it is | frame / units |
|---|---|---|
| `<master>/<part>.SLDPRT` | <printed part ...> | X = <...>, Y = up, Z = <...>, mm |
| `<master>/reference/...` | imported reference bodies (not parametric) | |

Main global variables: `<NAME>` = <meaning>, ...

## Keep as given (the design review will not round these)
- Standard sizes: <e.g. BOLT_D 4.3 (M4 clearance), NUT_AF 7.0>
- Fixed by a purchased part: <e.g. the motor's hole pattern 72.0 x 87.0>

## Trusted facts and open questions
- <measured facts, with how sure: "pocket depth 10 is assumed, not measured">

## Sharing
- Receivers: <who, which SolidWorks version, what they need (STL to print, 2026 files, STEP)>.
- Send folder: `<send folder>/YYYY-MM-DD/`, zips named by type.

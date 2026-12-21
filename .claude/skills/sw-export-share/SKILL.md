---
name: sw-export-share
description: Export and share SolidWorks models through the API - STEP / STL / screenshots, copies saved for an older SolidWorks version (e.g. 2027 -> 2026) that keep the feature history, and send-to-someone folders and zips. Use when a SolidWorks part or assembly has to leave SolidWorks or go to another person. Geometry changes belong to solidworks-native.
---

# Export and share

## Purpose
A model is only useful once it reaches the person who prints, machines, checks or edits it, **complete and in a form
they can open**. Missing parts, the wrong SolidWorks version, or a file that silently did not save cost a print cycle or a
round trip. Success = the receiver can open and use everything they got without asking back.

Helper: `swshare.py` in this folder (imports `swlib` from `../solidworks-native`). All paths come from the caller:
relative to the project root, or from the project's `CLAUDE.md` (which says where send folders go and who receives what).

## Which format
| Receiver needs | Send | Notes |
|---|---|---|
| to edit it in SolidWorks, same or newer version | the .SLDPRT / .SLDASM (copy) | keeps history |
| to edit it in an OLDER SolidWorks (up to two releases back) | `copy_for_version(files, out, 2026)` | keeps history; verify each file |
| other CAD | STEP (`export(path, out, ["x.step"])`) | exact geometry, no history |
| a 3D printer | STL per printed part | mesh; one file per part, in print units (mm) |
| a look | screenshot (`screenshot(path, "x.png")`) | |

## Recipes
- **Export**: `export(path, out_dir, ["part.step", "part.stl"])` - Save As Copy; the open document keeps its name. *verified* (pattern)
- **STL position**: the export shifts the part into positive space by -GetPartBox min, and GetPartBox is loose on splines (up to ~4 mm).
  Do not rely on STL coordinates for fit; measure in SolidWorks or re-centre by a known symmetry (`sw-measure`). A part drawn on Top has its axis along Y. Why: E-012, E-022, E-025
- **Older version**: `copy_for_version(files, out_dir, 2026)` copies the files first, then down-saves each COPY in place, parts first, assembly last,
  and returns each file's version (`19000[...]` = 2026). Never down-save from the open master: SolidWorks re-points the session to the copies.
  Afterwards `close_docs_in(out_dir)`. *verified* (pattern), the packaged function is *unverified* until its first run. Why: E-020, E-024, E-025
- **By hand** (one click is fine): File > Save As > *Save as Previous Version* keeps history; do it on a copy; the Previous Release Check may list items to fix.
- **Copy an assembly with its parts**: copy the files, then `sw.ReplaceReferencedDocument(asm, old, new)` on the closed assembly and check every
  `Component2.GetPathName()`; `list_references(asm)` shows what it points to. Pack and Go does not work from pywin32. Why: E-014
- **Close what you opened**: `close_docs_in(folder)` closes only documents inside that folder. Never `CloseAllDocuments`. Why: E-015

## A send folder
- One dated folder per send (e.g. `<send folder>/YYYY-MM-DD/`), plus zips named by type (`..._stl.zip`, `..._step.zip`, `..._sw2026.zip`), if the receiver wants zips.
- Include every part that must be printed or bought (spacers, hardware) and a short README: what each file is, quantity, material/infill if printed, screws and their lengths.
- Before sending, run the `sw-design-review` audit and fix what it finds; list measurements per `sw-measure`.
- Check the list against the assembly: every printed component has a file, every fastener is listed. (A past send missed the spacers and the head screws.)

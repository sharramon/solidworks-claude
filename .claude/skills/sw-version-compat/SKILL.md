---
name: sw-version-compat
description: Check whether the SolidWorks skills work on the SolidWorks version installed HERE (e.g. 2026 when they were built on 2027) - compare the API members, arguments and enum values this repo uses against other recorded versions, run the build test, and record what differs and what is verified per version. Use on first use on a machine, when SolidWorks is upgraded or downgraded, when a recipe that is verified on another version fails here, or before sending files to someone on another version.
---

# SolidWorks version compatibility

## Purpose
The other skills were written and verified on one SolidWorks version, but people use different ones (a collaborator on 2026,
the author on 2027, someone else on 2028). Between versions the API can gain or drop methods, change arguments or enum values,
or behave differently with the same call, and files only open in the same or a newer version. This skill exists so that
**every version gets the same reliable result**: differences are found deliberately, early, and once - then written down
where the other skills will see them - instead of being discovered as a confusing failure in the middle of someone's edit.
Success = for the installed version, `versions/<year>.md` says what is verified, what differs and how the skills handle it.

## Run it
1. `python SKILL_DIR/version_check.py` - no SolidWorks needed. Records `manifests/sw<year>.json` (the API members, arguments and enum
   values this repo uses, on this version) and lists every difference from the other recorded versions.
2. `python SKILL_DIR/version_check.py --build` - also runs `solidworks-native/check_setup.py --build` (needs SolidWorks): a real
   build-and-edit on this version.
3. Report the result in plain words: "2026: 0 API differences, build test passed" or the list of differences.
4. Update `versions/<year>.md` for the INSTALLED version only (status, differences, recipes verified here). One file per version, so
   people on different versions never edit the same file. Commit it with the new manifest so the next machine compares against it.

## When something differs
- **API-level** (found by the check: a member missing, arguments changed, an enum value changed): make the helper branch on
  `swlib.TLB_MAJOR` (one code path per version, in the same function), add a line to `versions/<year>.md` ("2026: use X instead"), log it (sw-api-errorlog).
- **Behaviour-level** (same call, different result - found when a recipe runs): log it with the version and add the note to `versions/<year>.md`. The shared recipe stays as it is; the
  version file says where this version differs. If ALL versions turn out to behave the new way, update the shared recipe instead.
- **Files**: a file saved by a newer version never opens in an older one. Copies for an older version: `sw-export-share`.
- **Parallel skill folders**: only when one version's way of doing things has diverged so far that version branches would make a skill
  hard to read. Then copy the skill to `<skill>-sw<year>/`, keep its Purpose section word for word, put the version in its `name` and
  `description` ("... for SolidWorks 2026"), and add one line to the original's description pointing to it. Keep shared helpers
  (`swlib.py`) in one place with version branches; fork the instructions, not the library.

## Files
- `version_check.py` - the check. `manifests/sw<year>.json` - one API snapshot per version. `versions/<year>.md` - the notes per version:
  status, differences, recipes verified on that version. Claude reads the file for the installed version (`swlib.TLB_MAJOR + 1992`).

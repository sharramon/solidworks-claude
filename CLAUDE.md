# solidworks-claude (the tool itself)

This repo is a set of Claude Code skills for driving SolidWorks natively. It holds no user project.

- Skills: `.claude/skills/` - `solidworks-native` (main, RECIPES.md, swlib.py), `sw-api-errorlog` (log/, one file per entry), `sw-design-rules` (design knowledge, any version), `sw-export-share`,
  `sw-measure`, `sw-design-review`, `sw-version-compat` (manifests/ and versions/<year>.md, one per version). Each helper finds `swlib` through its own path; keep it that way.
- No absolute paths in skills, helpers or the log: paths are relative to the repo / project, or asked from SolidWorks
  (`swlib.install_dir`, `swlib.enum`, `swlib.tlb_module_file`). No personal names or machine paths in log entries either.
- A user's project facts belong in that project's `CLAUDE.md` (template in `templates/`), never in a skill.
- When an API call is verified for the first time, flip its recipe from *unverified* to *verified* and log it.
- Test changes to swlib with `python .claude/skills/solidworks-native/check_setup.py --build` (needs SolidWorks).
- Every SKILL.md starts with ## Purpose (why, what success looks like). Keep it when editing; a parallel `<skill>-sw<year>/` copy keeps it word for word.
- After running on a new SolidWorks version, commit its `sw-version-compat/manifests/sw<year>.json` and update `versions/<year>.md`. Contribution rules: CONTRIBUTING.md.

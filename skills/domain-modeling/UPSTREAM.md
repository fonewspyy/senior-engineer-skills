# Upstream

This skill is vendored from [mattpocock/skills](https://github.com/mattpocock/skills)
(MIT, copyright in `LICENSE` next to this file).

- Source path: `skills/engineering/domain-modeling/`
- Source commit: `349eb107553f051004ac8fb48323ba4e0e804193` (2026-12-18)
- Files copied: `SKILL.md`, `ADR-FORMAT.md`, `GLOSSARY-FORMAT.md`, `agents/openai.yaml`, and the
  repository's root `LICENSE`
- Line endings normalised to LF, as the repo's `.gitattributes` requires

It ships together with `grill-with-docs`, which calls it, and `grilling`.

In this pack it is the single owner of the domain glossary (`GLOSSARY.md`, format in
`GLOSSARY-FORMAT.md`) and of the ADR format and the test for when to write one (`ADR-FORMAT.md`).
Other skills point here instead of keeping their own copy; `conventions` maps glossary terms to code
identifiers without redefining them.

## The one change from upstream

In `ADR-FORMAT.md`, § When a decision changes, upstream tells the agent to delete an ADR that was
replaced or that fails the bar. Here the agent proposes the deletion and waits for the user to agree:
an ADR is the user's file, and the bar is a judgement call. Nothing else in the files changed.

## Updating

Do not edit any other part of these files here. Improvements go upstream; to update, copy the files
again from upstream, make the ADR change again unless upstream has it, and change the commit above.

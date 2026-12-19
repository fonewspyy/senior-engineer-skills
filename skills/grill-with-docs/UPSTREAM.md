# Upstream

This skill is vendored from [mattpocock/skills](https://github.com/mattpocock/skills)
(MIT, copyright in `LICENSE` next to this file).

- Source path: `skills/engineering/grill-with-docs/`
- Source commit: `349eb107553f051004ac8fb48323ba4e0e804193` (2026-12-18)
- Files copied: `SKILL.md`, `agents/openai.yaml`, and the repository's root `LICENSE`
- Line endings normalised to LF, as the repo's `.gitattributes` requires

It only calls `grilling` and `domain-modeling`, so all three ship together.

## The one change from upstream

`SKILL.md` drops the frontmatter line `disable-model-invocation: true`. That field is a Claude Code
extension outside the six Agent Skills fields; claude.ai upload, the Skills API and `package_skill.py`
reject the whole file because of it, and `scripts/validate-skills.py` fails on it. Nothing else in the
file changed.

Upstream means the skill to be manual-only: the user starts it, the model does not pick it on its own.
`agents/openai.yaml` still says so for other agents (`policy.allow_implicit_invocation: false`) and is
kept as it is. In Claude Code, a user who wants it manual-only can restore that in their own copy or
settings, for example by adding `disable-model-invocation: true` back to the installed `SKILL.md`.

## Updating

Do not edit any other part of these files here. Improvements go upstream; to update, copy the files
again from upstream, remove the `disable-model-invocation` line again, and change the commit above.

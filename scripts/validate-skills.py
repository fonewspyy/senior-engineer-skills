# -*- coding: utf-8 -*-
"""Check that every SKILL.md still installs through every channel this repo says it supports.

A different job from the other two: `validate-catalog.sh` guards the catalog's shape,
`build-summary.py` guards the declared numbers, and this one guards *packaging*.

Why it exists: the Agent Skills standard accepts only six frontmatter fields. Claude Code's extra
fields (such as `disable-model-invocation`, `argument-hint`, `paths`) make claude.ai upload, the
Skills API and package_skill.py reject *the whole file* with
"Unexpected key(s) in SKILL.md frontmatter". It breaks when someone else installs, not when we
edit, so without a gate there is no way to find out.

It also guards the two files a storefront reads. A skill left out of `skills.sh.json` still shows up,
but under "Other skills" where nobody looks, and a stale plugin version means `/plugin` users never
get the update. Neither fails anywhere else.

    python scripts/validate-skills.py
"""
import collections
import glob
import io
import json
import os
import re
import sys

try:
    import yaml
except ImportError:                                    # loud beats silent
    sys.stderr.write('pyyaml is required — python -m pip install pyyaml\n')
    raise SystemExit(2)

# The six fields the Agent Skills standard accepts (agentskills.io). Claude Code accepts all six plus
# its own, but other channels do not accept extras, so the narrowest set is used to install everywhere
SPEC_FIELDS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}
NAME_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')


def check(path):
    """Return the problems of one file; empty means it passes."""
    out = []
    text = io.open(path, encoding='utf-8').read()
    if not text.startswith('---\n'):
        return ['no YAML frontmatter delimited by --- on the first line']
    try:
        end = text.index('\n---\n', 4)
    except ValueError:
        return ['frontmatter is not closed with ---']
    try:
        fm = yaml.safe_load(text[4:end])
    except yaml.YAMLError as e:
        return ['frontmatter is not readable YAML: %s' % e]
    if not isinstance(fm, dict):
        return ['frontmatter must be a mapping']

    extra = sorted(set(fm) - SPEC_FIELDS)
    if extra:
        out.append('non-standard fields %s — other install channels reject the whole file; '
                   'accepted fields are %s' % (extra, sorted(SPEC_FIELDS)))

    name = fm.get('name') or ''
    folder = os.path.basename(os.path.dirname(path))
    if not NAME_RE.match(name):
        out.append('name %r is malformed: a-z 0-9 separated by single hyphens, not starting or ending with one' % name)
    if len(name) > 64:
        out.append('name is %d long, over 64' % len(name))
    if name != folder:
        # The command name of a personal/project skill comes from the folder name, not from name.
        # When they differ, people type the command the docs give and it is not found.
        out.append('name %r does not match the folder name %r' % (name, folder))

    desc = fm.get('description') or ''
    if not desc.strip():
        out.append('description is empty — skill selection decides from this field')
    elif len(desc) > 1024:
        out.append('description is %d long, over 1024' % len(desc))

    compat = fm.get('compatibility') or ''
    if len(compat) > 500:
        out.append('compatibility is %d long, over 500' % len(compat))

    meta = fm.get('metadata')
    if meta is not None and not isinstance(meta, dict):
        out.append('metadata must be a mapping, or it is silently dropped')
    return out


def check_storefront(names):
    """Return the problems of skills.sh.json and .claude-plugin/; empty means they match the repo."""
    out = []
    conf = json.load(io.open('skills.sh.json', encoding='utf-8'))
    listed = collections.Counter(s for g in conf['groupings'] for s in g['skills'])
    for s in sorted(names - set(listed)):
        out.append('skills.sh.json — %s is in no group' % s)
    for s in sorted(set(listed) - names):
        out.append('skills.sh.json — %s is listed but skills/%s does not exist' % (s, s))
    for s in sorted(s for s, n in listed.items() if n > 1):
        out.append('skills.sh.json — %s is listed %d times; the site keeps only the first' % (s, listed[s]))

    for old, new in sorted(conf.get('redirects', {}).items()):
        if new not in names or old in names:
            out.append('skills.sh.json — redirect %s -> %s needs an existing target and a retired source' % (old, new))

    plugin = json.load(io.open('.claude-plugin/plugin.json', encoding='utf-8'))['version']
    released = re.search(r'^## \[(\d+\.\d+\.\d+)\]', io.open('CHANGELOG.md', encoding='utf-8').read(), re.M)
    if not released or plugin != released.group(1):
        out.append('.claude-plugin/plugin.json — version is %s, the newest release in CHANGELOG.md is %s'
                   % (plugin, released and released.group(1)))
    return out


def main():
    paths = sorted(glob.glob('skills/*/SKILL.md'))
    if not paths:
        sys.stderr.write('FAIL  no skills/*/SKILL.md found — `npx skills` scans this layout\n')
        return 1
    fail = 0
    for p in paths:
        problems = check(p)
        for msg in problems:
            sys.stderr.write('FAIL  %s — %s\n' % (p, msg))
        fail += bool(problems)
    for msg in check_storefront({os.path.basename(os.path.dirname(p)) for p in paths}):
        sys.stderr.write('FAIL  %s\n' % msg)
        fail += 1
    if fail:
        return 1
    print('OK    %d skills · frontmatter within the six standard fields, installable through every channel' % len(paths))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

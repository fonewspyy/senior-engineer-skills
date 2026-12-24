#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""nohell-check — runner for the `kind: regex` rules in hell-rules.yaml

The main mode is **diff-only**: read only the lines *added* by git diff and run the rules on them.
A hit on an added line is new by definition => diff-only **is** a ratchet in itself
(`gate.mode: ratchet` = forbid adding, not having), so this mode needs no baseline.

    python scripts/nohell-check.py                    # diff-only against origin/main
    python scripts/nohell-check.py --base HEAD~1      # against another ref
    python scripts/nohell-check.py --full             # scan the whole repo
    python scripts/nohell-check.py --full --baseline  # write .nohell-baseline.json

The exit code is a contract
    0  pass
    1  a rule at a gate.block_on level hit an added line
    2  **could not run** — no rg / no PCRE2 / a pattern does not compile / git unusable
       Never swallow this as 0: a gate that goes quiet and passes everything is worse than no gate.

Rules this runner does **not** run; they appear in every report (never silently dropped)
    kind: cmd                calls an outside tool (eslint / gitleaks / pnpm audit / nohell CLI);
                             running commands from config opens the door to arbitrary execution
    kind: sql                needs a database — use detect-sqlserver.sql yourself
    kind: manual-checklist   needs a person to read
"""
import argparse, json, os, re, subprocess, sys

SKILL = 'anti-pattern-check'
OLD_SKILL = 'nohell'                    # its name up to v2.1.1; installs made before then still use it
REL = os.path.join('skills', SKILL, 'hell-rules.yaml')
BASELINE = '.nohell-baseline.json'      # belongs to the repo being checked — cwd-relative is right
IGNORE = '.nohellignore'                # likewise


def find_rules(explicit):
    """Find hell-rules.yaml in the order real users would have it.

    This runner exists to gate *other people's* repos, so looking for the rules file in cwd alone
    breaks the moment it leaves this repo — measured: run from another repo it said
    "hell-rules.yaml not found" while the user stood correctly at their own repo root.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    home = os.path.expanduser('~')
    for p in ([explicit] if explicit else []) + [
        os.path.join(os.path.dirname(here), REL),        # repo cloned next to the script
        os.path.join(os.getcwd(), REL),                  # run from this repo's root
    ] + [
        os.path.join(home, *base, 'skills', name, 'hell-rules.yaml')
        for name in (SKILL, OLD_SKILL) for base in (['.claude'], ['.config', 'claude'])
    ]:
        if p and os.path.exists(p):
            return p
    die('hell-rules.yaml not found; tried --rules · next to the script · '
        './skills/anti-pattern-check/ · ~/.claude/skills/anti-pattern-check/\n'
        '  pass it yourself with --rules /path/to/hell-rules.yaml')


def die(msg):
    sys.stderr.write('nohell-check: %s\n' % msg)
    raise SystemExit(2)


def load_rules(explicit=None):
    try:
        import yaml
    except ImportError:
        die('pyyaml is required — install it with `pip install pyyaml`\n'
            '  (a home-made YAML parser reinvents a library, and a parser that is silently wrong '
            'is exactly the bug this tool exists to prevent)')
    path = find_rules(explicit)
    with open(path, encoding='utf-8') as fh:
        return yaml.safe_load(fh), path


def check_engine():
    try:
        out = subprocess.run(['rg', '--version'], capture_output=True, text=True)
    except FileNotFoundError:
        die('ripgrep (rg) not found — this tool needs rg, there is no way around it')
    if out.returncode != 0:
        die('rg --version failed: %s' % out.stderr.strip())
    if '+pcre2' not in out.stdout:
        die('this ripgrep was built without PCRE2 (%s)\n'
            '  rules that declare engine: pcre2 would fail to parse, and if that were swallowed '
            'the gate would go quiet and pass everything, so it stops here' % out.stdout.splitlines()[0])


def git(*args):
    out = subprocess.run(('git',) + args, capture_output=True, text=True)
    if out.returncode != 0:
        die('git %s failed: %s' % (' '.join(args), out.stderr.strip()))
    return out.stdout


def added_lines(base):
    """{path: set(added line numbers)} from git diff -U0"""
    diff = git('diff', '-U0', '--no-color', '--diff-filter=d', base)
    out, path, ln = {}, None, 0
    for line in diff.split('\n'):
        if line.startswith('+++ b/'):
            path = line[6:]
        elif line.startswith('@@'):
            m = re.search(r'\+(\d+)', line)
            ln = int(m.group(1)) if m else 0
        elif line.startswith('+') and not line.startswith('+++') and path:
            out.setdefault(path, set()).add(ln)
            ln += 1
    return out


def glob_re(glob):
    """ripgrep-style glob -> regex

    Hand-made because fnmatch cannot do `{a,b}` or tell `**` from `*`, and the rules use both
    (`**/*.{test,spec}.{ts,tsx,js}` · `**/routes/**/*.ts` · `migrations/**/*.sql`)
    """
    out, i, n = [], 0, len(glob)
    while i < n:
        if glob.startswith('**/', i):
            out.append('(?:[^/]+/)*'); i += 3
        elif glob.startswith('**', i):
            out.append('.*'); i += 2
        elif glob[i] == '*':
            out.append('[^/]*'); i += 1
        elif glob[i] == '?':
            out.append('[^/]'); i += 1
        elif glob[i] == '{':
            j = glob.index('}', i)
            out.append('(?:%s)' % '|'.join(re.escape(x) for x in glob[i + 1:j].split(',')))
            i = j + 1
        else:
            out.append(re.escape(glob[i])); i += 1
    return re.compile('^' + ''.join(out) + '$')


def load_ignores():
    """Repo-level globs from .nohellignore.

    Needed because the files that *define* the rules match their own rules (`hell-rules.yaml` holds
    patterns as text · the catalog describes what not to do). Without an exemption, eating our own
    dog food would block every PR that edits the catalog. Kept in a file, not in the runner, because
    the runner must hold no rules of its own.
    """
    if not os.path.exists(IGNORE):
        return []
    pats = []
    with open(IGNORE, encoding='utf-8') as fh:
        for line in fh:
            line = line.split('#')[0].strip()
            if line:
                pats.append(glob_re(line))
    return pats


def files_for(rule, candidates, ignores=()):
    """Filter files by the rule's own glob.

    Do not hand this to `rg -g` — measured: rg **does not apply globs to paths named on the command
    line** (`rg -g '**/*.sql' -- a.md` still matches a.md) => rules would silently leak onto the
    wrong file types.
    """
    det = rule['detect']
    inc = glob_re(det['glob']) if det.get('glob') else None
    exc = [glob_re(g) for g in (rule.get('exclude') or [])] + list(ignores)
    keep = []
    for p in candidates:
        q = p.replace('\\', '/')
        if inc and not inc.match(q):
            continue
        if any(e.match(q) for e in exc):
            continue
        keep.append(p)
    return keep


MARKS = {'.sql': '--', '.ts': '//', '.tsx': '//', '.js': '//', '.cs': '//',
         '.py': '#', '.sh': '#', '.yaml': '#', '.yml': '#'}


def in_comment(path, text, start):
    """Does this match sit after a comment marker on the same line?

    Sampling 8 hits on repo A showed comments are the largest source of false positives
    (SQL-05 six of eight · SQL-31 four of eight were old code commented out).
    Enabled per rule with `skip_comments: true`, not for the whole set, because silently dropping
    hits contradicts the rules file's own principle that a false positive is cheaper than a false negative.
    """
    mark = MARKS.get(os.path.splitext(path)[1].lower())
    if not mark:
        return False
    at = text.find(mark)
    return 0 <= at < start


def rg_flags(rule):
    flags = []
    if rule.get('engine') == 'pcre2':
        flags.append('-P')
    if rule.get('multiline') is True:
        flags += ['-U'] + ([] if '-P' in flags else ['-P'])
    return flags


def scan(rule, paths):
    """Return [(path, line, text, col)] — exit 2 at once if the pattern does not compile.

    `col` is the offset where the match starts on its line, used to decide skip_comments.
    """
    hits, flags = [], rg_flags(rule)
    # in chunks — the Windows command line is limited to 32k, so many files at once would not fit
    for k in range(0, len(paths), 200):
        cmd = (['rg', '--json', '--no-messages'] + flags
               + ['-e', rule['detect']['pattern'], '--'] + paths[k:k + 200])
        out = subprocess.run(cmd, capture_output=True, text=True,
                             encoding='utf-8', errors='replace')
        if out.returncode == 2:
            die('rule %s failed to run (declared flags: %s)\n  %s'
                % (rule['id'], ' '.join(flags) or 'none',
                   (out.stderr.strip().split('\n') or [''])[0]))
        for row in out.stdout.split('\n'):
            if not row.strip():
                continue
            try:
                ev = json.loads(row)
            except ValueError:
                continue
            if ev.get('type') != 'match':
                continue
            d = ev['data']
            sub = (d.get('submatches') or [{}])[0]
            hits.append((d['path'].get('text', ''), d['line_number'],
                         d['lines'].get('text', '').rstrip('\n'),
                         sub.get('start', 0)))
    return hits


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('--base', default='origin/main', help='ref to compare against (default origin/main)')
    ap.add_argument('--full', action='store_true', help='scan the whole repo, not just the diff')
    ap.add_argument('--baseline', action='store_true', help='write %s (use with --full)' % BASELINE)
    ap.add_argument('--rules', help='path to hell-rules.yaml (normally found automatically)')
    args = ap.parse_args()

    cfg, rules_path = load_rules(args.rules)
    check_engine()
    gate = cfg.get('gate') or {}
    block_on = set(gate.get('block_on') or [])
    warn_on = set(gate.get('warn_on') or [])

    rules = cfg['rules']
    runnable = [r for r in rules if (r.get('detect') or {}).get('kind') == 'regex']
    skipped = {}
    for r in rules:
        k = (r.get('detect') or {}).get('kind')
        if k != 'regex':
            skipped[k] = skipped.get(k, 0) + 1

    if args.full:
        # files git tracks — .gitignore applies for free and the set is the same on every machine
        added = None
        candidates = [p for p in git('ls-files').split('\n') if p and os.path.exists(p)]
    else:
        added = added_lines(args.base)
        candidates = sorted(p for p in added if os.path.exists(p))
        if not candidates:
            print('no files changed against %s — nothing to check' % args.base)
            print(report_skipped(skipped, len(runnable)))
            return 0

    ignores = load_ignores()
    findings, counts = [], {}
    for rule in runnable:
        paths = files_for(rule, candidates, ignores)
        counts[rule['id']] = 0
        if not paths:
            continue
        keep = []
        skipc = rule.get('skip_comments') is True
        for path, line, text, col in scan(rule, paths):
            allow = rule.get('allow_comment')
            if allow and allow in text:
                continue
            if skipc and in_comment(path, text, col):
                continue
            if added is not None and not rule.get('multiline'):
                if line not in added.get(path.replace('\\', '/'), ()):
                    continue
            keep.append((path, line, text, col))
        counts[rule['id']] = len(keep)
        if keep:
            findings.append((rule, keep))

    if args.baseline:
        with open(BASELINE, 'w', encoding='utf-8') as fh:
            json.dump({'mode': 'full', 'counts': counts}, fh, ensure_ascii=False, indent=2)
        print('wrote %s (%d rules)' % (BASELINE, len(counts)))

    blocked = warned = 0
    for rule, keep in sorted(findings, key=lambda f: f[0].get('severity', 'P9')):
        sev = rule.get('severity')
        mark = 'BLOCK' if sev in block_on else ('WARN' if sev in warn_on else 'REPORT')
        if sev in block_on:
            blocked += len(keep)
        elif sev in warn_on:
            warned += len(keep)
        print('%-6s %-9s %s  (%d hits)' % (mark, rule['id'], rule.get('title', ''), len(keep)))
        for path, line, text, _col in keep[:5]:
            print('       %s:%s  %s' % (path, line, text.strip()[:90]))
        if len(keep) > 5:
            print('       ... %d more' % (len(keep) - 5))

    scope = 'whole repo' if args.full else 'lines added against %s' % args.base
    print()
    print('rules from: %s' % rules_path)
    print('scope: %s · rules run %d · block %d · warn %d'
          % (scope, len(runnable), blocked, warned))
    print(report_skipped(skipped, len(runnable)))
    return 1 if blocked else 0


def report_skipped(skipped, n_run):
    if not skipped:
        return ''
    parts = ' · '.join('%s %d' % (k, v) for k, v in sorted(skipped.items()))
    return ('NOT CHECKED: %d rules (%s) — they need an outside tool, a database or a person to read'
            % (sum(skipped.values()), parts))


if __name__ == '__main__':
    raise SystemExit(main())

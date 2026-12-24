# -*- coding: utf-8 -*-
"""Build the public website from the skills and the catalog. Nothing on it is written by hand twice.

Why it exists: search engines and AI answers quote web pages. The catalog is one 110 kB Markdown
file, so a search for one anti-pattern never lands on it. Here every category is a page and every
entry has its own heading and link.

    python scripts/build-site.py            # writes _site/
    python scripts/build-site.py --out DIR

The build fails when an entry does not parse, a category has no title below, two pages share a title
or description, or an internal link points nowhere. Vendored skills (those with an UPSTREAM.md) get
no page: their authors own that text, so the site links to the repo instead.
"""
import argparse
import collections
import glob
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys

import yaml
from markdown_it import MarkdownIt

SITE = 'https://fonewspyy.github.io/senior-engineer-skills'
BASE = '/senior-engineer-skills'
SLUG = 'fonewspyy/senior-engineer-skills'
REPO = 'https://github.com/' + SLUG
CATALOG = 'skills/anti-pattern-check/HELL-CATALOG.md'
TAGLINE = ('Agent Skills that make a coding agent map the impact, search first and check its work against '
           'known anti-patterns. For Claude Code, Cursor, Codex, GitHub Copilot and Gemini CLI.')

# The catalog names its categories for people who already read it. These are the words others search for.
TITLES = {
    'ARCH': 'Software architecture', 'SQL': 'SQL and stored procedure', 'DATA': 'Database schema',
    'TXN': 'Transaction and concurrency', 'API': 'API design', 'CODE': 'Code structure and readability',
    'CACHE': 'Caching and state', 'ERR': 'Error handling', 'OBS': 'Logging and observability',
    'SEC': 'Application security', 'CFG': 'Configuration and environment',
    'SHIP': 'CI/CD and deployment', 'TEST': 'Software testing', 'PERF': 'Performance',
    'INT': 'System integration and messaging', 'JOB': 'Batch job and scheduler',
    'TIME': 'Date, money and localization', 'FILE': 'File export and report',
    'SSOT': 'Code duplication and consolidation', 'LEG': 'Legacy code and refactoring',
    'TEAM': 'Engineering team and process', 'AI': 'AI-generated code', 'FE': 'Frontend',
    'TYPE': 'Data type conversion', 'AGG': 'SQL aggregation and reporting',
    'MEAS': 'Metrics and measurement', 'REG': 'Out-of-sync registry', 'TOOL': 'Tool default',
    'MOBILE': 'Offline mobile app', 'ML': 'Machine learning in production',
    'PDPA': 'Personal data and privacy',
}
# Page titles of the skills, short enough to survive in a search result. A skill without one uses the
# start of its description.
SKILL_TITLES = {
    'anti-pattern-check': 'Check code for anti-patterns with a coding agent',
    'archaeology': 'Understand legacy code before you change it',
    'architecture': 'Software architecture for everyday changes',
    'business-rules': 'Keep business logic correct in code',
    'conventions': 'Naming conventions a coding agent can follow',
    'data-migration': 'Zero-downtime database migration, step by step',
    'data-modeling': 'Database schema design from business vocabulary',
    'delivery': 'CI/CD and release with a rollback at every step',
    'document-craft': 'Design PDF forms, invoices and printed reports',
    'kickoff': 'Start a new software project with a coding agent',
    'kubernetes': 'Kubernetes manifests with every required setting',
    'nohell-dig': 'Find recurring bugs in git history',
    'peer-review': 'Code review for pull requests with a coding agent',
    'performance': 'Queries, lists and reports that stay fast',
    'principal-engineer': 'Make a coding agent plan before it edits',
    'product-context': 'Product requirements an agent can build from',
    'proof': 'Make a coding agent verify its work',
    'repo-blueprint': 'Repo structure and AGENTS.md for coding agents',
    'search-first': 'Make a coding agent reuse before it builds',
    'security': 'Application security from design to incident',
    'system-design': 'System design sized to your real scale',
    'takeover': 'Take over legacy or unfinished code',
    'test-integrity': 'Write tests you can trust',
    'ui-composition': 'Build UI screens from reusable components',
}
LEVELS = {'P1': 'P1: wrong data, an outage or a leak', 'P2': 'P2: unmaintainable in the long run',
          'P3': 'P3: makes life worse'}

Page = collections.namedtuple('Page', 'path title desc body source')
esc = html.escape


def slugify(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def read(path):
    return io.open(path, encoding='utf-8').read()


def clip(s, n=155):
    """Cut at a word so a search result never ends in half of one."""
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def parse_catalog():
    """[(code, title, slug, intro markdown, [entry dict])] in catalog order."""
    out = []
    text = read(CATALOG).split('\n## Summary counts')[0]
    for chunk in re.split(r'\n(?=## [A-Z]+ — )', text)[1:]:
        head, _, rest = chunk.partition('\n')
        code, declared = re.match(r'## ([A-Z]+) — .*\((\d+)\)\s*$', head).groups()
        rows, prose = [], []
        for line in rest.split('\n'):
            if not line.startswith('|'):
                prose.append(line)
                continue
            cells = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)[1:-1]]
            if re.match(r'%s-\d+$' % code, cells[0]):
                assert len(cells) == 6, 'cannot parse %s: %d cells' % (cells[0], len(cells))
                rows.append(dict(zip(('id', 'level', 'name', 'symptom', 'fix', 'applies'), cells)))
        assert len(rows) == int(declared), '%s declares %s entries, parsed %d' % (code, declared, len(rows))
        assert code in TITLES, 'category %s has no title in TITLES' % code
        title = TITLES[code] + ' anti-patterns'
        out.append((code, title, slugify(TITLES[code]), '\n'.join(prose).strip().strip('-').strip(), rows))
    return out


class Site:
    def __init__(self):
        self.catalog = parse_catalog()
        self.entry_url = {e['id']: '%s/anti-patterns/%s/#%s' % (BASE, slug, e['id'])
                          for _, _, slug, _, rows in self.catalog for e in rows}
        self.skills = {}
        for p in sorted(glob.glob('skills/*/SKILL.md')):
            _, fm, body = read(p).split('---\n', 2)
            d = yaml.safe_load(fm)
            self.skills[d['name']] = dict(desc=' '.join(d['description'].split()), body=body, path=p,
                                          vendored=os.path.exists(os.path.join(os.path.dirname(p), 'UPSTREAM.md')))
        self.groups = json.loads(read('skills.sh.json'))['groupings']
        self.md = MarkdownIt('commonmark', {'html': False}).enable(['table', 'strikethrough'])
        self.md.renderer.rules.update(
            code_inline=self._code, link_open=self._link,
            table_open=lambda *a: '<div class="table"><table>\n', table_close=lambda *a: '</table></div>\n')

    def skill_url(self, name):
        s = self.skills[name]
        return '%s/blob/main/%s' % (REPO, s['path']) if s['vendored'] else '%s/skills/%s/' % (BASE, name)

    # An ID or a skill name in backticks becomes a link, so pages point at each other like the skills do.
    def _code(self, tokens, idx, options, env):
        text = tokens[idx].content
        out = '<code>%s</code>' % esc(text)
        depth = sum({'link_open': 1, 'link_close': -1}.get(t.type, 0) for t in tokens[:idx])
        name = text.lstrip('/')
        url = self.entry_url.get(text) or (self.skill_url(name) if name in self.skills else None)
        return out if depth or not url or name == env.get('self') else '<a href="%s">%s</a>' % (url, out)

    def _link(self, tokens, idx, options, env):
        href = tokens[idx].attrs['href']
        if not re.match(r'[a-z]+:|#', href):
            path, _, frag = href.partition('#')
            path = os.path.normpath(os.path.join(env['dir'], path)).replace(os.sep, '/')
            m = re.match(r'skills/([^/]+)/SKILL\.md$', path)
            if path == CATALOG:
                href = BASE + '/anti-patterns/'
            elif m and m.group(1) in self.skills:
                href = self.skill_url(m.group(1)) + ('#' + frag if frag else '')
            else:
                assert os.path.exists(path), '%s links to %s, which does not exist' % (env['dir'], path)
                href = '%s/%s/main/%s' % (REPO, 'tree' if os.path.isdir(path) else 'blob', path)
        return '<a href="%s">' % esc(href)

    def render(self, text, where='.', me=None):
        env = {'dir': where, 'self': me}
        tokens, seen = self.md.parse(text, env), collections.Counter()
        for i, t in enumerate(tokens):
            if t.type == 'heading_open' and t.tag != 'h1':
                slug = slugify(re.sub(r'[`*]', '', tokens[i + 1].content)) or 'section'
                seen[slug] += 1
                t.attrs['id'] = slug if seen[slug] == 1 else '%s-%d' % (slug, seen[slug])
        return self.md.renderer.render(tokens, self.md.options, env)

    def inline(self, text):
        return self.md.renderInline(text, {'dir': os.path.dirname(CATALOG)})

    def plain(self, text):
        return re.sub(r'[`*]', '', text)

    def install(self, args=''):
        return '<pre class="install"><code>npx skills add %s%s</code></pre>' % (SLUG, args)

    def skill_list(self, names):
        return '<ul class="list">%s</ul>' % ''.join(
            '<li><a href="%s">%s</a><span>%s</span></li>' % (
                self.skill_url(n), n, esc(re.split(r'\.(?:\s|$)', self.skills[n]['desc'])[0] + '.'))
            for n in names)

    def pages(self):
        total = sum(len(rows) for *_, rows in self.catalog)
        proof = re.search(r'\n## See the difference\n.*?(?=\n## )', read('README.md'), re.S).group(0)
        yield Page('', 'Agent skills that make a coding agent think like a senior engineer', TAGLINE,
                   '<h1>Make your coding agent think like a senior engineer</h1><p class="lede">%s</p>%s%s'
                   '<h2 id="skills">The skills</h2>%s<h2 id="anti-patterns">The anti-pattern catalog</h2>'
                   '<p>%d anti-patterns in %d categories. Each one says what you will see and what to do instead.</p>'
                   '<ul class="names">%s</ul>' % (
                       TAGLINE, self.install(), self.render(proof),
                       ''.join('<h3>%s</h3><p>%s</p>%s' % (g['title'], esc(g['description']), self.skill_list(g['skills']))
                               for g in self.groups),
                       total, len(self.catalog),
                       ''.join('<li><a href="%s/anti-patterns/%s/">%s</a> (%d)</li>' % (BASE, slug, esc(TITLES[c]), len(rows))
                               for c, _, slug, _, rows in self.catalog)), 'README.md')

        for name, s in self.skills.items():
            if s['vendored']:
                continue
            title = SKILL_TITLES.get(name) or re.split(r'[:.](?:\s|$)', s['desc'])[0]
            group = next(g for g in self.groups if name in g['skills'])
            others = [n for n in group['skills'] if n != name]
            body = self.render(s['body'], os.path.dirname(s['path']), name)
            rest = body.partition('</h1>')[2]        # the page has its own h1, in words people search for
            yield Page('skills/%s/' % name, '%s | %s skill' % (title, name), clip(s['desc']),
                       '<p class="crumb"><a href="%s/#skills">Skills</a> / %s</p><h1>%s</h1><p class="lede">%s</p>%s%s'
                       '<hr><h2 id="more-in-this-group">More in %s</h2>%s' % (
                           BASE, name, esc(title), esc(s['desc']),
                           self.install(' --skill ' + name), rest, esc(group['title']), self.skill_list(others)),
                       s['path'])

        yield Page('anti-patterns/', '%d software anti-patterns and what to do instead' % total,
                   'A catalog of %d anti-patterns in %d categories, from SQL and transactions to AI-generated code. '
                   'Each has its symptom and a rule to follow instead.' % (total, len(self.catalog)),
                   '<h1>%d software anti-patterns and what to do instead</h1><p class="lede">Every entry gives the '
                   'symptom you will notice and a rule to follow instead. The <a href="%s">anti-pattern-check</a> skill '
                   'makes a coding agent use this list while it works.</p>%s' % (
                       total, self.skill_url('anti-pattern-check'), ''.join(
                           '<h2 id="%s"><a href="%s/anti-patterns/%s/">%s</a></h2><ul class="names">%s</ul>' % (
                               slug, BASE, slug, esc(TITLES[c]),
                               ''.join('<li><a href="%s">%s</a></li>' % (self.entry_url[e['id']], esc(self.plain(e['name'])))
                                       for e in rows))
                           for c, _, slug, _, rows in self.catalog)), CATALOG)

        for i, (code, title, slug, intro, rows) in enumerate(self.catalog):
            nxt = self.catalog[(i + 1) % len(self.catalog)]
            names = [self.plain(e['name']) for e in rows]
            yield Page('anti-patterns/%s/' % slug, '%s: %d mistakes and what to do instead' % (title, len(rows)),
                       clip('%d %s%s with symptoms and fixes: %s' % (
                           len(rows), title if title[:2].isupper() else title[0].lower() + title[1:], ',', ', '.join(names))),
                       '<p class="crumb"><a href="%s/anti-patterns/">Anti-patterns</a> / %s</p><h1>%s</h1>'
                       '<p class="lede">%d mistakes, how to recognise each one, and what to do instead.</p>%s%s'
                       '<hr><h2 id="use">Make your coding agent check for these</h2><p>The '
                       '<a href="%s">anti-pattern-check</a> skill loads this category when the work calls for it.</p>%s'
                       '<p>Next category: <a href="%s/anti-patterns/%s/">%s</a></p>' % (
                           BASE, code, esc(title), len(rows), self.render(intro, os.path.dirname(CATALOG)),
                           ''.join('<section class="entry" id="%s"><h2>%s</h2><p class="id"><a href="#%s">%s</a> · %s · '
                                   'applies to: %s</p><p><b>What you see:</b> %s</p><p class="do"><b>Do this instead:</b> %s</p>'
                                   '</section>' % (e['id'], self.inline(e['name']), e['id'], e['id'], LEVELS[e['level']],
                                                   esc(e['applies']), self.inline(e['symptom']), self.inline(e['fix']))
                                   for e in rows),
                           self.skill_url('anti-pattern-check'), self.install(' --skill anti-pattern-check'),
                           BASE, nxt[2], esc(nxt[1])), CATALOG)


def layout(p):
    url = '%s/%s' % (SITE, p.path)
    return '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(t)s</title>
<meta name="description" content="%(d)s">
<link rel="canonical" href="%(u)s">
<meta property="og:type" content="website">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta property="og:image" content="%(s)s/social-preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="%(b)s/style.css">
</head>
<body>
<header><a href="%(b)s/">senior-engineer-skills</a><a href="%(b)s/#skills">Skills</a><a href="%(b)s/anti-patterns/">Anti-patterns</a><a href="%(r)s">GitHub</a></header>
<main>
%(body)s
</main>
<footer>MIT licensed. Source and issues on <a href="%(r)s">GitHub</a>. This page comes from <a href="%(r)s/blob/main/%(src)s">%(src)s</a>.</footer>
</body>
</html>
''' % dict(t=esc(p.title), d=esc(p.desc), u=url, s=SITE, b=BASE, r=REPO, body=p.body, src=p.source)


def changed(path, cache={}):
    """Date of the last commit that touched the source, or '' outside git."""
    if path not in cache:
        r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], capture_output=True, text=True)
        cache[path] = r.stdout.strip()
    return cache[path]


def problems(pages, files):
    """Everything a visitor or a crawler would trip over."""
    for field in ('title', 'desc', 'path'):
        for v, n in collections.Counter(getattr(p, field) for p in pages).items():
            if n > 1:
                yield '%d pages share the %s %r' % (n, field, v)
    ids = {f: re.findall(r' id="([^"]+)"', t) for f, t in files.items()}
    for f, t in files.items():
        for i, n in collections.Counter(ids[f]).items():
            if n > 1:
                yield '%s: id %s appears %d times' % (f or '/', i, n)
        for href in re.findall(r'href="((?:%s/|#)[^"]*)"' % BASE, t):
            path, _, frag = html.unescape(href).partition('#')
            target = path[len(BASE) + 1:] if path else f
            if target != 'style.css' and (target not in files or (frag and frag not in ids[target])):
                yield '%s: broken link %s' % (f or '/', href)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='_site')
    out = ap.parse_args().out
    pages = list(Site().pages())
    files = {p.path: layout(p) for p in pages}
    bad = sorted(set(problems(pages, files)))
    if bad:
        sys.stderr.write(''.join('FAIL  %s\n' % b for b in bad))
        return 1
    shutil.rmtree(out, ignore_errors=True)

    def write(rel, text):
        dest = os.path.join(out, *rel.split('/'))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        io.open(dest, 'w', encoding='utf-8', newline='\n').write(text)

    for path, text in files.items():
        write(path + 'index.html', text)
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
          % ''.join('<url><loc>%s/%s</loc>%s</url>\n' % (
              SITE, p.path, '<lastmod>%s</lastmod>' % changed(p.source) if changed(p.source) else '') for p in pages))
    write('llms.txt', '# senior-engineer-skills\n\n> %s\n\nInstall: `npx skills add %s`\n\n## Pages\n\n%s' % (
        TAGLINE, SLUG, ''.join('- [%s](%s/%s): %s\n' % (p.title, SITE, p.path, p.desc) for p in pages)))
    shutil.copytree('scripts/site', out, dirs_exist_ok=True)     # the stylesheet, and the files that prove ownership to Google and Bing
    shutil.copy('assets/social-preview.png', out)
    print('OK    %d pages, %d entries, every internal link resolves -> %s' % (
        len(pages), sum(t.count('class="entry"') for t in files.values()), out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

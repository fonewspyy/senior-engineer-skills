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
TAGLINE = ('Agent Skills for Claude Code, Cursor, Codex, GitHub Copilot and Gemini CLI: map the impact, search first '
           'and check the work against known anti-patterns.')
AUTHOR = {'@type': 'Person', 'name': 'Wassaphas Thongsopa', 'url': 'https://github.com/fonewspyy'}

# Pages written by hand, in the order the home page lists them: source, (path, description, the skill whose page links to it).
ARTICLES = {
    'docs/guides/how-to-write-agents-md.md': (
        'guides/how-to-write-agents-md/',
        'A template to copy, what belongs in AGENTS.md, what to leave out, how long it should be, and when Claude Code '
        'reads it instead of CLAUDE.md.', 'repo-blueprint'),
    'docs/guides/stop-ai-agents-hardcoding-api-keys.md': (
        'guides/stop-ai-agents-hardcoding-api-keys/',
        'In our test the key ended up in the code in 6 of 6 runs without instructions. A prompt, a rule, a commit hook and '
        'a deny rule that keep it out.', 'security'),
    'docs/do-agent-skills-work.md': (
        'do-agent-skills-work/',
        'Ten coding tasks, run with and without a skill and checked by a script. Haiku went from 20 to 30 passes '
        'out of 30, Opus from 24 to 28. One task got worse.', None),
}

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
# Page titles of the skills, in the form people type: "code review skill", "claude code skills". Bing counted 4,900
# impressions for the second in three months, and 40 for "anti pattern". A skill without a title here uses the start
# of its description.
SKILL_TITLES = {
    'anti-pattern-check': 'Anti-pattern check skill for Claude Code',
    'archaeology': 'Legacy code skill for Claude Code',
    'architecture': 'Software architecture skill for Claude Code',
    'business-rules': 'Business rules skill for Claude Code',
    'conventions': 'Naming conventions skill for Claude Code',
    'data-migration': 'Database migration skill for Claude Code',
    'data-modeling': 'Database schema design skill for Claude Code',
    'delivery': 'CI/CD and release skill for Claude Code',
    'document-craft': 'PDF form and invoice design skill for Claude Code',
    'kickoff': 'Skill for starting a new project with Claude Code',
    'kubernetes': 'Kubernetes manifest skill for Claude Code',
    'nohell-dig': 'Skill for finding recurring bugs in git history',
    'peer-review': 'Code review skill for Claude Code',
    'performance': 'Performance skill for Claude Code',
    'principal-engineer': 'Planning skill for Claude Code',
    'product-context': 'Product requirements skill for Claude Code',
    'proof': 'Skill that makes Claude Code verify its work',
    'repo-blueprint': 'Skill for writing AGENTS.md and laying out a repo',
    'search-first': 'Skill that makes Claude Code reuse before building',
    'security': 'Application security skill for Claude Code',
    'system-design': 'System design skill for Claude Code',
    'takeover': 'Skill for taking over unfinished code',
    'test-integrity': 'Testing skill for Claude Code',
    'ui-composition': 'UI component skill for Claude Code',
}
LEVELS = {'P1': 'P1: wrong data, an outage or a leak', 'P2': 'P2: unmaintainable in the long run',
          'P3': 'P3: makes life worse'}

Page = collections.namedtuple('Page', 'path title desc body source crumbs', defaults=((),))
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
            elif path in ARTICLES:
                href = '%s/%s' % (BASE, ARTICLES[path][0]) + ('#' + frag if frag else '')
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

    def article_list(self, skill=None):
        return ''.join('<li><a href="%s/%s">%s</a><span>%s</span></li>' % (BASE, path, esc(heading(src)), esc(desc))
                       for src, (path, desc, owner) in ARTICLES.items() if skill in (None, owner))

    def pages(self):
        total = sum(len(rows) for *_, rows in self.catalog)
        proof = re.search(r'\n## See the difference\n.*?(?=\n## )', read('README.md'), re.S).group(0)
        yield Page('', 'Claude Code skills for software engineers: %d agent skills' % len(self.skills), TAGLINE,
                   '<h1>Agent skills that make Claude Code think like a senior engineer</h1><p class="lede">%s</p>%s%s'
                   '<h2 id="guides">Guides and test results</h2><ul class="list">%s</ul>'
                   '<h2 id="skills">The skills</h2>%s<h2 id="anti-patterns">The anti-pattern catalog</h2>'
                   '<p>%d anti-patterns in %d categories. Each one says what you will see and what to do instead.</p>'
                   '<ul class="names">%s</ul>' % (
                       TAGLINE, self.install(), self.render(proof), self.article_list(),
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
            guide = self.article_list(name)
            guide = guide and '<h2 id="guide">Guide</h2><ul class="list">%s</ul>' % guide
            yield Page('skills/%s/' % name, title, clip(s['desc']),
                       '<p class="crumb"><a href="%s/#skills">Skills</a> / %s</p><h1>%s</h1><p class="lede">%s</p>%s%s'
                       '<hr>%s<h2 id="more-in-this-group">More in %s</h2>%s' % (
                           BASE, name, esc(title), esc(s['desc']),
                           self.install(' --skill ' + name), rest, guide, esc(group['title']), self.skill_list(others)),
                       s['path'], (('Skills', '#skills'),))

        for src, (path, desc, skill) in ARTICLES.items():
            byline = '</h1>\n<p class="crumb">By <a href="%s" rel="author">%s</a>%s</p>' % (
                AUTHOR['url'], AUTHOR['name'], ', updated <time>%s</time>' % changed(src) if changed(src) else '')
            yield Page(path, heading(src), desc,
                       self.render(read(src), os.path.dirname(src)).replace('</h1>', byline, 1)
                       + self.install(' --skill ' + skill if skill else ''), src, (('Guides', '#guides'),))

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
            label = title if title[:2].isupper() else title[0].lower() + title[1:]
            yield Page('anti-patterns/%s/' % slug, '%d %s and fixes' % (len(rows), label),
                       clip('%d %s%s with symptoms and fixes: %s' % (
                           len(rows), label, ',', ', '.join(names))),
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
                           BASE, nxt[2], esc(nxt[1])), CATALOG, (('Anti-patterns', 'anti-patterns/'),))


def heading(path):
    return re.match(r'# (.+)', read(path)).group(1)


def structured(p):
    """schema.org data: what the page is, who wrote it, and where it sits. Only facts the page itself shows."""
    url = '%s/%s' % (SITE, p.path)
    out = []
    if not p.path:
        out.append({'@type': 'WebSite', 'name': 'senior-engineer-skills', 'url': url, 'description': p.desc})
        out.append({'@type': 'SoftwareSourceCode', 'name': 'senior-engineer-skills', 'codeRepository': REPO,
                    'license': REPO + '/blob/main/LICENSE', 'author': AUTHOR})
    if p.source in ARTICLES:
        d = {'@type': 'TechArticle', 'headline': p.title, 'description': p.desc, 'url': url, 'author': AUTHOR,
             'image': SITE + '/social-preview.png'}
        if changed(p.source):
            d['dateModified'] = changed(p.source)
        out.append(d)
    if p.crumbs:
        trail = [('senior-engineer-skills', '')] + list(p.crumbs) + [(p.title, p.path)]
        out.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': n, 'item': '%s/%s' % (SITE, u)} for i, (n, u) in enumerate(trail, 1)]})
    data = json.dumps({'@context': 'https://schema.org', '@graph': out}, ensure_ascii=False).replace('<', '\\u003c')
    return '<script type="application/ld+json">%s</script>\n' % data if out else ''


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
<meta property="og:type" content="%(k)s">
<meta property="og:title" content="%(t)s">
<meta property="og:description" content="%(d)s">
<meta property="og:url" content="%(u)s">
<meta property="og:image" content="%(s)s/social-preview.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="%(b)s/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="%(b)s/style.css">
%(j)s</head>
<body>
<header><a href="%(b)s/">senior-engineer-skills</a><a href="%(b)s/#skills">Skills</a><a href="%(b)s/anti-patterns/">Anti-patterns</a><a href="%(b)s/#guides">Guides</a><a href="%(r)s">GitHub</a></header>
<main>
%(body)s
</main>
<footer>MIT licensed. Source and issues on <a href="%(r)s">GitHub</a>. This page comes from <a href="%(r)s/blob/main/%(src)s">%(src)s</a>.</footer>
</body>
</html>
''' % dict(t=esc(p.title), d=esc(p.desc), u=url, s=SITE, b=BASE, r=REPO, body=p.body, src=p.source,
           j=structured(p), k='article' if p.source in ARTICLES else 'website')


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
    for p in pages:
        if len(p.desc) > 160 or len(p.title) > 65:       # longer ones are cut off in search results
            yield '%s: title %d of 65 characters, description %d of 160' % (p.path or '/', len(p.title), len(p.desc))
    ids = {f: re.findall(r' id="([^"]+)"', t) for f, t in files.items()}
    for f, t in files.items():
        for i, n in collections.Counter(ids[f]).items():
            if n > 1:
                yield '%s: id %s appears %d times' % (f or '/', i, n)
        for href in re.findall(r'href="((?:%s/|#)[^"]*)"' % BASE, t):
            path, _, frag = html.unescape(href).partition('#')
            target = path[len(BASE) + 1:] if path else f
            if target not in ('style.css', 'favicon.svg') and (target not in files or (frag and frag not in ids[target])):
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
    shutil.copytree('scripts/site', out, dirs_exist_ok=True)     # the stylesheet, and the files that prove ownership to search engines
    shutil.copy('assets/social-preview.png', out)
    print('OK    %d pages, %d entries, every internal link resolves -> %s' % (
        len(pages), sum(t.count('class="entry"') for t in files.values()), out))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

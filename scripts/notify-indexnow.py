# -*- coding: utf-8 -*-
"""Tell Bing and the other IndexNow engines which pages a push changed. Google does not use IndexNow.

    python scripts/notify-indexnow.py <commit before the push> [--dry-run]

Run by site.yml after the website is published. A page counts as changed when its source file did.
"""
import glob
import importlib.util
import json
import os
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('build_site', os.path.join(ROOT, 'build-site.py'))
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)

before = sys.argv[1]
changed = set(subprocess.run(['git', 'diff', '--name-only', before, 'HEAD'], check=True, capture_output=True, text=True)
              .stdout.split())
urls = ['%s/%s' % (site.SITE, p.path) for p in site.Site().pages() if p.source in changed]
print('%d pages changed since %s' % (len(urls), before[:7]))
print('\n'.join(urls))
if urls and '--dry-run' not in sys.argv:
    # The key file is the only .txt in scripts/site/. Its name is the key, and it is public by design.
    key = os.path.basename(glob.glob(os.path.join(ROOT, 'site', '*.txt'))[0])[:-4]
    body = {'host': site.SITE.split('/')[2], 'key': key, 'keyLocation': '%s/%s.txt' % (site.SITE, key), 'urlList': urls}
    req = urllib.request.Request('https://api.indexnow.org/indexnow', json.dumps(body).encode(),
                                 {'Content-Type': 'application/json; charset=utf-8'})
    with urllib.request.urlopen(req, timeout=30) as r:
        print('IndexNow answered %d' % r.status)

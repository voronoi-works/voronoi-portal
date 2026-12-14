"""Check publication content and ensure private/development files are not shipped."""
import json
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
page = (dist / 'index.html').read_text(encoding='utf-8')
assert 'https://voronoi.works/' in page
assert '<meta name="robots" content="noindex' not in page
assert 'G-40BMVKNFS4' in page and 'G-Q1764JCZBL' not in page
assert (dist / 'CNAME').read_text().strip() == 'voronoi.works'
assert (dist / 'privacy.html').is_file()

class DestinationLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.add(dict(attrs).get('href'))

destinations = DestinationLinks()
destinations.feed(page)
for href in ('https://ghost.voronoi.works/', 'https://build.voronoi.works/',
             'https://note.com/voronoi_works', 'https://youtu.be/OzaW9Rc9LlE'):
    assert href in destinations.links, 'Missing static activity link: ' + href

archive = json.loads((root / 'data/activities.json').read_text(encoding='utf-8'))
latest = max(row['date'] for row in archive['activities'])
assert latest.replace('-', '.') in page, 'Latest activity date must be visible in generated HTML'
for url in re.findall(r'(?:src|href)="([^"#]+)"', page):
    path = urlsplit(url).path
    if path.startswith('/') and not urlsplit(url).netloc:
        assert (dist / unquote(path.lstrip('/'))).exists(), 'Missing asset: ' + path
assert not any(p.name in ('.git', '.env', 'node_modules', 'activities.json', 'package.json') for p in dist.rglob('*'))
print(f'Publication checks passed: {len(archive["activities"])} activities, latest {latest}, assets, GA4, CNAME and privacy.')

"""Check the published site, including pages generated from archived notebooks."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class Header(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'nav' and ('navbar' in attrs.get('class', '').split() or attrs.get('id') == 'jhg-nav'):
            self.inside = True
        if self.inside and tag == 'a' and 'navbar-brand' not in attrs.get('class', ''):
            self.links.append(attrs['href'])

    def handle_endtag(self, tag):
        if tag == 'nav':
            self.inside = False


class ThemeTests(unittest.TestCase):
    def test_homepage_experience_and_selected_work(self):
        page = (DOCS / 'index.html').read_text()
        self.assertLess(page.index('id="experience"'), page.index('id="projects"'))
        self.assertEqual(page.count('class="j-tile"'), 3)
        for item in ('Design Build Fly', 'Crea Circuitos', 'D&amp;D'):
            self.assertIn(item, page)

    def test_common_navigation_and_styles(self):
        digest = hashlib.sha256((ROOT / 'styles.css').read_bytes()).hexdigest()[:12]
        asset = f'styles.{digest}.css'
        self.assertEqual((DOCS / asset).read_bytes(), (ROOT / 'styles.css').read_bytes())
        for source in [*ROOT.glob('*.qmd'), *ROOT.glob('portfolio/*/*.qmd'),
                       *ROOT.glob('archived-portfolio-items/*/*.qmd'),
                       ROOT / 'Other/Assignment_1_Stuff/File_Conversion.ipynb']:
            page = (DOCS / source.relative_to(ROOT)).with_suffix('.html')
            with self.subTest(page=page):
                html = page.read_text()
                self.assertIn(asset, html)
                header = Header()
                header.feed(html)
                links = [href.lstrip('./').replace('index.html', '') for href in header.links]
                if page == DOCS / 'index.html':
                    self.assertEqual(links[0], '#home')
                else:
                    self.assertEqual(links[0], '')
                self.assertEqual(links[1:], ['#experience', 'portfolio.html', '#about',
                                            'Resume.html', '#contact'])

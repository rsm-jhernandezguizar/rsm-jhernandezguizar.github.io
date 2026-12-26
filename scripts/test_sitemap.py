import re
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from normalize_sitemap import TAG, normalize_sitemap


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "https://juanhernandezguizar.com/"


class SitemapTest(unittest.TestCase):
    def test_published_sitemap_matches_canonical_pages(self):
        urls = {node.text for node in ET.parse(DOCS / "sitemap.xml").findall(f".//{TAG}loc")}
        expected = set()
        for source in [*ROOT.glob("*.qmd"), *ROOT.glob("portfolio/*/index.qmd"), *ROOT.glob("archived-portfolio-items/*/index.qmd")]:
            relative = source.relative_to(ROOT).with_suffix(".html")
            page = DOCS / relative
            text = page.read_text(encoding="utf-8")
            canonical = re.findall(r'<link rel="canonical" href="([^"]+)">', text)
            self.assertEqual(len(canonical), 1, relative)
            route = relative.as_posix()
            expected_url = BASE + route.removesuffix("index.html")
            self.assertEqual(canonical[0], expected_url, relative)
            expected.add(expected_url)
        self.assertEqual(urls, expected)
        self.assertEqual((DOCS / "robots.txt").read_text().strip(), f"Sitemap: {BASE}sitemap.xml")

    def test_incremental_aliases_are_deduplicated_and_legacy_pages_excluded(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "sitemap.xml"
            root = ET.Element(f"{TAG}urlset")
            for path, modified in [("portfolio/a/", "2026-12-24"), ("portfolio/a/index.html", "2026-12-25"),
                                   ("Other/Assignment_1_Stuff/File_Conversion.html", "2026-12-25"),
                                   ("portfolio/mision-15/index.html", "2026-12-25"),
                                   ("Resume.html", "2026-12-25")]:
                entry = ET.SubElement(root, f"{TAG}url")
                ET.SubElement(entry, f"{TAG}loc").text = BASE + path
                ET.SubElement(entry, f"{TAG}lastmod").text = modified
            ET.ElementTree(root).write(file)
            normalize_sitemap(file)
            entries = {entry.findtext(f"{TAG}loc"): entry.findtext(f"{TAG}lastmod") for entry in ET.parse(file).getroot()}
            self.assertEqual(entries, {BASE + "portfolio/a/": "2026-12-25", BASE + "Resume.html": "2026-12-25"})
            saved = file.read_bytes()
            normalize_sitemap(file)
            self.assertEqual(saved, file.read_bytes())

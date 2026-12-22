import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OLD = "portfolio/mision-15/index.html"
NEW = "portfolio/1-por-ciento-cada-dia/index.html"
CREA = "portfolio/crea-circuitos-youtube/index.html"


class PortfolioProjectsTest(unittest.TestCase):
    def test_legacy_url_has_a_static_fallback_and_keeps_link_context(self):
        published = (DOCS / OLD).read_text(encoding="utf-8")
        self.assertEqual(published, (ROOT / OLD).read_text(encoding="utf-8"))
        self.assertIn('href="../1-por-ciento-cada-dia/"', published)
        self.assertIn("window.location.search + window.location.hash", published)
        self.assertIn('content="noindex, follow"', published)

    def test_listing_and_search_point_to_current_routes(self):
        listing = (DOCS / "portfolio.html").read_text(encoding="utf-8")
        entries = json.loads((DOCS / "search.json").read_text(encoding="utf-8"))
        paths = {entry["href"].split("#")[0] for entry in entries}
        for route in (NEW, CREA):
            self.assertIn(f'href="./{route}"', listing)
            self.assertIn(route, paths)
        self.assertNotIn(OLD, listing)
        self.assertNotIn(OLD, paths)

    def test_both_entries_explain_tradeoffs_and_ai_assistance(self):
        for route in (NEW, CREA):
            with self.subTest(route=route):
                page = (DOCS / route).read_text(encoding="utf-8")
                self.assertIn('id="how-it-works"', page)
                self.assertIn('id="how-i-built-it"', page)
                self.assertIn("Why I built it this way", page)
                self.assertIn("I used AI assistance", page)

    def test_public_project_links_and_search(self):
        search = json.loads((DOCS / "search.json").read_text(encoding="utf-8"))
        self.assertFalse(any("File_Conversion" in entry["href"] for entry in search))
        self.assertTrue(any("Karlan" in entry["text"] for entry in search))
        for project, link in (
            ("dungeons-dragons-nlp", "https://www.youtube.com/watch?v=Sip9krNIcF4"),
            ("spotify-group-project", "https://juanhernandezguizar.com/MGTA-452-Final-Project/findings.html"),
        ):
            route = f"portfolio/{project}/index.html"
            page = (DOCS / route).read_text(encoding="utf-8")
            self.assertIn(f'href="{link}"', page)
            self.assertIn('id="my-contribution"', page)
            self.assertTrue(any(entry["href"] == route for entry in search))

    def test_legacy_project_fragments_are_preserved(self):
        aliases = {
            "dungeons-dragons-nlp": (
                "overview", "academic-context", "project-highlights",
                "explore-the-project", "key-technologies",
            ),
            "spotify-group-project": (
                "overview", "project-highlights", "key-technologies", "view-full-project",
            ),
        }
        for project, anchors in aliases.items():
            page = (DOCS / f"portfolio/{project}/index.html").read_text(encoding="utf-8")
            for anchor in anchors:
                with self.subTest(project=project, anchor=anchor):
                    self.assertEqual(page.count(f'id="{anchor}"'), 1)

    def test_spotify_archive_links(self):
        page = (DOCS / "portfolio/spotify-group-project/index.html").read_text(encoding="utf-8")
        project = "juanhernandezguizar.com/MGTA-452-Final-Project"
        for path in ("spotify-top-50.html", "Predictive_Model%20(1).html", "project-data.html",
                     "findings.html", "team.html"):
            self.assertIn(f'href="https://{project}/{path}"', page)
        self.assertNotIn("https://rsm-jhernandezguizar.github.io/MGTA-452-Final-Project/", page)
        self.assertNotIn("rsm-aburda.github.io", page)

    def test_current_resume_contact(self):
        source = ROOT / "resume_files"
        data = json.loads((source / "resume-content.json").read_text(encoding="utf-8"))
        self.assertNotIn("phone", data)
        for route in ("index.html", "Resume.html"):
            page = (DOCS / route).read_text(encoding="utf-8")
            self.assertIn(f'mailto:{data["email"]}', page)
            self.assertNotIn("blinq.me", page)
            self.assertIn(f'href="{data["linkedin"]}"', page)
        self.assertEqual(data["linkedin_label"], "LinkedIn")
        self.assertFalse((source / "juan_hernandez_resume.pdf").exists())
        pdf = "Juan_Hernandez_Guizar_Resume.pdf"
        self.assertEqual((source / pdf).read_bytes(), (DOCS / "resume_files" / pdf).read_bytes())

    def test_project_evidence_and_retired_resume(self):
        dnd = (DOCS / "portfolio/dungeons-dragons-nlp/index.html").read_text(encoding="utf-8")
        project = "https://juanhernandezguizar.com/MGTA415_Unstructured_Fellowship/"
        for path in (
            "#architecture-overview", "", "images/250805_Architecture.png", "Final.html",
            "Final.html#chatbot-evaluation-criteria", "Final.html#chatbot-evaluation-graph",
            "Roadmap.html",
        ):
            with self.subTest(path=path):
                self.assertIn(f'href="{project}{path}"', dnd)
        self.assertNotIn("https://rsm-jhernandezguizar.github.io/MGTA415_Unstructured_Fellowship/", dnd)
        spotify = (DOCS / "portfolio/spotify-group-project/index.html").read_text(encoding="utf-8")
        self.assertIn('href="https://juanhernandezguizar.com/MGTA-452-Final-Project/spotify-top-50.html"', spotify)
        for root in (ROOT, DOCS):
            self.assertFalse((root / "resume_files/251229_JHG_Resume.pdf").exists())

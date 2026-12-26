"""Keep Quarto's sitemap aligned with the published canonical URLs."""

import os
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from xml.etree import ElementTree as ET


NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
TAG = f"{{{NAMESPACE}}}"
LEGACY_PATHS = {
    "/Other/Assignment_1_Stuff/File_Conversion.html",
    "/portfolio/mision-15/",
}


def normalize_sitemap(path):
    if not path.exists():
        return

    tree = ET.parse(path)
    root = tree.getroot()
    entries = {}
    changed = False
    for entry in root.findall(f"{TAG}url"):
        location = entry.find(f"{TAG}loc")
        url = urlsplit(location.text)
        canonical_path = url.path.removesuffix("index.html") if url.path.endswith("/index.html") else url.path
        if canonical_path in LEGACY_PATHS:
            root.remove(entry)
            changed = True
            continue

        canonical = urlunsplit(url._replace(path=canonical_path))
        if location.text != canonical:
            location.text = canonical
            changed = True

        previous = entries.get(canonical)
        if previous is not None:
            # Incremental renders may add the index.html spelling again.
            latest = max(previous.findtext(f"{TAG}lastmod", ""), entry.findtext(f"{TAG}lastmod", ""))
            previous.find(f"{TAG}lastmod").text = latest
            root.remove(entry)
            changed = True
        else:
            entries[canonical] = entry

    if changed:
        ET.register_namespace("", NAMESPACE)
        ET.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=True)
        with path.open("ab") as file:
            file.write(b"\n")


if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    output = project / os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "docs")
    normalize_sitemap(output / "sitemap.xml")

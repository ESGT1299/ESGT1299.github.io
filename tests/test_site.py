"""Offline structural checks for the public static website."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import unittest

ROOT = Path(__file__).resolve().parents[1]

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.images = [], [], []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("href", "src"):
            if key in a:
                self.links.append(a[key])
        if tag == "img":
            self.images.append(a)

class SiteTests(unittest.TestCase):
    def test_local_links_and_fragments(self):
        for name in ("index.html", "cv.html"):
            source = ROOT / name
            page = Page(source)
            self.assertEqual(len(page.ids), len(set(page.ids)), name)
            for link in page.links:
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                target = (source.parent / unquote(url.path)).resolve() if url.path else source
                self.assertTrue(target.is_relative_to(ROOT), link)
                self.assertTrue(target.is_file(), link)
                if url.fragment and target.suffix == ".html":
                    self.assertIn(unquote(url.fragment), Page(target).ids, link)
    def test_image_accessibility(self):
        for image in Page(ROOT / "index.html").images:
            self.assertTrue(image.get("alt", "").strip())
            self.assertGreater(int(image["width"]), 0)
            self.assertGreater(int(image["height"]), 0)
    def test_no_raw_cv_files(self):
        for pattern in ("*.docx", "*.doc"):
            self.assertEqual(list(ROOT.rglob(pattern)), [])

if __name__ == "__main__":
    unittest.main()

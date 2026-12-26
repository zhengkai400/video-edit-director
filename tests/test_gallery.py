"""Keep README preview cards uniform as new techniques are added."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

from PIL import Image, ImageSequence

ROOT = Path(__file__).resolve().parents[1]


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag == "td":
            self.rows[-1].append([])
        elif tag == "img":
            self.rows[-1][-1].append(dict(attrs))


class GalleryTest(unittest.TestCase):
    def test_preview_cards(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.split("\n## 样片预览\n", 1)[1].split("\n## ", 1)[0]
        table = re.search(r"<table\b.*?</table>", section, re.I | re.S)
        self.assertIsNotNone(table)
        gallery = Gallery()
        gallery.feed(table.group())
        self.assertTrue(gallery.rows)
        for i, row in enumerate(gallery.rows):
            self.assertIn(len(row), (1, 2, 3) if i == len(gallery.rows) - 1 else (3,))
            for cell in row:
                self.assertEqual(len(cell), 1)
                img = cell[0]
                with self.subTest(src=img["src"]):
                    self.assertEqual((img["width"], img["height"]), ("240", "180"))
                    self.assertRegex(img["src"], r"^docs/[^/]+\.gif$")
                    with Image.open(ROOT / img["src"]) as gif:
                        self.assertEqual((gif.format, gif.size), ("GIF", (320, 240)))
                        self.assertTrue(gif.is_animated)
                        self.assertEqual(gif.info.get("loop"), 0)
                        self.assertEqual(sum(f.info["duration"] for f in ImageSequence.Iterator(gif)), 4000)

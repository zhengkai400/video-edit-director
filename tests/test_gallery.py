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
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag == "td":
            self.rows[-1].append([])
        elif tag == "a":
            self.links.append(dict(attrs)["href"])
        elif tag == "img":
            self.rows[-1][-1].append(dict(attrs))


class GalleryTest(unittest.TestCase):
    def gallery(self, filename, heading):
        readme = (ROOT / filename).read_text(encoding="utf-8")
        title = f"\n## {heading}\n"
        self.assertIn(title, readme)
        section = readme.split(title, 1)[1].split("\n## ", 1)[0]
        table = re.search(r"<table\b.*?</table>", section, re.I | re.S)
        self.assertIsNotNone(table)
        gallery = Gallery()
        gallery.feed(table.group())
        self.assertTrue(gallery.rows)
        return gallery

    def test_bilingual_gallery(self):
        zh = self.gallery("README.md", "样片预览")
        en = self.gallery("README.en.md", "Sample gallery")
        self.assertEqual(zh.links, en.links)
        for link in en.links:
            path = link.removeprefix(
                "https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/")
            self.assertTrue((ROOT / path).is_file(), link)

        def layout(gallery):
            return [[[tuple(img[k] for k in ("src", "width", "height")) for img in cell]
                     for cell in row] for row in gallery.rows]

        self.assertEqual(layout(zh), layout(en))

    def test_preview_cards(self):
        gallery = self.gallery("README.md", "样片预览")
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
                        duration = sum(f.info["duration"] for f in ImageSequence.Iterator(gif))
                        self.assertEqual(duration, 5000 if img["src"] == "docs/flash.gif" else 4000)

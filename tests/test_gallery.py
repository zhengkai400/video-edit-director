"""Check both category indexes and every preview in their linked galleries."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest

from PIL import Image, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/edit-video/scripts"))
from techniques import TECHNIQUES

RAW = "https://raw.githubusercontent.com/zhengkai400/video-edit-director/main/examples/"
# Stable ID prefixes, not the upload order, determine the destination.
GROUPS = {"intros": "D", "transitions": "T", "visual": "V", "adjustments": "GM", "endings": "E"}
MEDIA = {"doodle": "departure", "multiply": "golden-wake"}


class Gallery(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag == "td":
            self.links, self.images = [], []
            self.rows[-1].append((self.links, self.images))
        elif tag == "a":
            self.href = dict(attrs)["href"]
            self.links.append(self.href)
        elif tag == "img":
            self.images.append((dict(attrs), self.href))

    def handle_endtag(self, tag):
        if tag == "a":
            self.href = None


class GalleryTest(unittest.TestCase):
    def cards(self, path, heading=None):
        text = path.read_text(encoding="utf-8")
        if heading:
            self.assertIn(f"\n## {heading}\n", text)
            text = text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
        tables = re.findall(r"<table\b.*?</table>", text, re.I | re.S)
        self.assertEqual(len(tables), 1, path)
        gallery = Gallery()
        gallery.feed(tables[0])
        self.assertTrue(gallery.rows, path)
        headings = {re.sub(r"[^\w -]", "", s.lower()).replace(" ", "-")
                    for s in re.findall(r"^#+ (.+)$", text, re.M)}
        for i, row in enumerate(gallery.rows):
            self.assertIn(len(row), (1, 2, 3) if i == len(gallery.rows) - 1 else (3,), path)
            for links, images in row:
                self.assertEqual(len(images), 1, path)
                img, target = images[0]
                self.assertEqual((img["width"], img["height"]), ("240", "180"), path)
                if not heading:
                    self.assertTrue(links[0].startswith("#"), path)
                    self.assertIn(links.pop(0)[1:], headings, path)
                yield img["src"], target, links

    def catalog(self, filename, heading):
        home = list(self.cards(ROOT / filename, heading))
        self.assertEqual(len(home), len(GROUPS))
        label = "点击查看更多 →" if filename == "README.md" else "View more →"
        source = (ROOT / filename).read_text(encoding="utf-8")
        result = {}
        for (group, prefixes), (cover, target, links) in zip(GROUPS.items(), home):
            folder = f"effects/{group}/"
            page = folder if filename == "README.md" else folder + filename
            self.assertEqual((target, links), (page, [page, page, page]))
            self.assertIn(f'<a href="{page}">{label}</a>', source)
            previews = []
            for image, video, urls in self.cards(ROOT / folder / filename):
                self.assertEqual(len(urls), 3, image)
                config = urls[-1]
                self.assertRegex(config, r"^\.\./\.\./examples/[\w-]+\.json$")
                data = json.loads((ROOT / folder / config).read_text(encoding="utf-8"))
                style = data["style"]
                self.assertIn(TECHNIQUES[style].number[0], prefixes, config)
                stem = MEDIA.get(style, style)
                self.assertEqual(image, f"../../docs/{stem}.gif")
                self.assertEqual(video, f"{RAW}{stem}.mp4")
                self.assertEqual(urls, [video, video, config])
                self.assertTrue((ROOT / "examples" / f"{stem}.mp4").is_file())
                previews.append((style, config, image))
            self.assertIn("../../" + cover, [image for _, _, image in previews], group)
            result[cover] = previews
        self.assertCountEqual([s for cards in result.values() for s, _, _ in cards],
                              set(TECHNIQUES) - {"clean"})
        return result

    def test_bilingual_gallery(self):
        self.assertEqual(self.catalog("README.md", "样片预览"),
                         self.catalog("README.en.md", "Sample gallery"))

    def test_preview_cards(self):
        for style, spec in TECHNIQUES.items():
            if style == "clean":
                continue
            path = ROOT / "docs" / (MEDIA.get(style, style) + ".gif")
            with self.subTest(style=style), Image.open(path) as gif:
                self.assertEqual((gif.format, gif.size), ("GIF", (320, 240)))
                self.assertTrue(gif.is_animated)
                self.assertEqual(gif.info.get("loop"), 0)
                duration = sum(f.info["duration"] for f in ImageSequence.Iterator(gif))
                self.assertEqual(duration, spec.preview_seconds * 1000)

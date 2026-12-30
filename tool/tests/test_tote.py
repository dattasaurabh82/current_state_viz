import struct
import tempfile
import unittest
import zlib
from pathlib import Path
from xml.etree import ElementTree

from tool import tote

ROOT = Path(__file__).resolve().parent.parent.parent
SVG = "{http://www.w3.org/2000/svg}"
TOKENS = {
    "color-canvas": "#ffffff", "color-ink": "#000000", "color-muted": "#767676",
    "mood-gentle-tension": "#1f3fff", "mood-cautious-hope": "#b9c5ff", "mood-rare": "#ff4d00",
    "mood-no-data": "#c8c8c8", "font-sans": 'system-ui, "Segoe UI", sans-serif',
}


def fixture():
    """Five days over two months: two strong, one light, one rare, one with no data."""
    return {
        "meta": {"first_day": "2026-02-27", "last_day": "2026-03-03"},
        "totals": {"days": 4, "days_no_data": 1},
        "moods": [
            {"id": "tense", "label": "gentle tension", "days": 2, "role": "strong"},
            {"id": "calm", "label": "cautious hope", "days": 1, "role": "light"},
            {"id": "odd", "label": "odd & rare", "days": 1, "role": "rare"},
        ],
        "days": [
            {"date": "2026-02-27", "mood": "tense"},
            {"date": "2026-02-28", "mood": "calm"},
            {"date": "2026-03-01", "mood": None},
            {"date": "2026-03-02", "mood": "odd"},
            {"date": "2026-03-03", "mood": "tense"},
        ],
        "texts": {"title": "current state: 2026", "links": {"player": {"label": "player", "url": "https://example.org/"}}},
    }


def tiny_png(path, width=3, height=2):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + b"\xff" * (3 * width) for _ in range(height))
    Path(path).write_bytes(
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    )


class ToteTest(unittest.TestCase):
    def test_months_of_a_window_across_two_years(self):
        self.assertEqual(tote.months_of("2026-11-20", "2027-01-03"), [(2026, 11), (2026, 12), (2027, 1)])
        self.assertEqual(tote.months_of("2026-02-06", "2026-02-06"), [(2026, 2)])

    def test_host_of(self):
        self.assertEqual(tote.host_of("https://current-state-browser.onrender.com"), "current-state-browser.onrender.com")
        self.assertEqual(tote.host_of("https://example.org/"), "example.org")

    def test_side_drawing(self):
        root = ElementTree.fromstring(tote.side_svg(fixture(), TOKENS, "no data"))
        self.assertEqual((root.get("width"), root.get("height")), (str(tote.SIDE_W), str(tote.SIDE_H)))
        circles = root.findall(f"{SVG}circle")
        # five days and four legend entries
        self.assertEqual(len(circles), 9)
        fills = [c.get("fill") for c in circles]
        self.assertEqual(fills.count("#1f3fff"), 3)
        self.assertEqual(fills.count("#b9c5ff"), 2)
        self.assertEqual(fills.count("#ff4d00"), 2)
        rings = [c for c in circles if c.get("fill") == "none"]
        self.assertEqual(len(rings), 2)
        self.assertTrue(all(c.get("stroke") == "#c8c8c8" for c in rings))
        for c in circles:
            self.assertTrue(tote.SAFE[0] <= float(c.get("cx")) <= tote.SAFE[2])
            self.assertTrue(tote.SAFE[1] <= float(c.get("cy")) <= tote.SAFE[3])
        texts = ["".join(t.itertext()) for t in root.findall(f"{SVG}text")]
        self.assertEqual(texts, [
            "current state: 2026", "Feb", "Mar",
            "gentle tension2", "cautious hope1", "odd & rare1", "no data1",
            "example.org",
        ])

    def test_days_sit_in_the_column_of_their_date(self):
        root = ElementTree.fromstring(tote.side_svg(fixture(), TOKENS, "no data"))
        days = root.findall(f"{SVG}circle")[:5]
        step = tote.DOT + tote.DOT_GAP
        first = (tote.SIDE_W - tote.CONTENT_W) // 2 + tote.LABEL_W + tote.DOT / 2
        self.assertEqual([float(c.get("cx")) for c in days], [first + 26 * step, first + 27 * step, first, first + step, first + 2 * step])
        self.assertEqual(float(days[2].get("cy")) - float(days[0].get("cy")), step)

    def test_the_drawing_is_centred_on_the_bag_face(self):
        root = ElementTree.fromstring(tote.side_svg(fixture(), TOKENS, "no data"))
        texts = root.findall(f"{SVG}text")
        top = float(texts[0].get("y")) - tote.BASELINE * tote.TITLE
        bottom = float(texts[-1].get("y")) - tote.BASELINE * tote.LINK + tote.LINK
        self.assertAlmostEqual((top + bottom) / 2, tote.CENTRE_Y, delta=1)

    def test_no_entry_for_no_data_when_every_day_has_a_mood(self):
        data = fixture()
        data["totals"]["days_no_data"] = 0
        self.assertEqual([e[0] for e in tote.legend_of(data, "no data")], ["gentle tension", "cautious hope", "odd & rare"])

    def test_a_missing_colour_is_an_error(self):
        tokens = {k: v for k, v in TOKENS.items() if k != "mood-rare"}
        with self.assertRaises(tote.ToteError) as ctx:
            tote.side_svg(fixture(), tokens, "no data")
        self.assertIn("--mood-rare", str(ctx.exception))

    def test_print_file_holds_the_side_twice(self):
        root = ElementTree.fromstring(tote.print_svg(fixture(), TOKENS, "no data"))
        self.assertEqual((root.get("width"), root.get("height")), (str(tote.SIDE_W), str(2 * tote.SIDE_H)))
        front, back = root.findall(f"{SVG}g")
        self.assertIsNone(front.get("transform"))
        self.assertEqual(back.get("transform"), f"translate({tote.SIDE_W} {2 * tote.SIDE_H}) rotate(180)")
        self.assertEqual(len(front), len(back))
        self.assertEqual(len(front.findall(f"{SVG}circle")), 9)

    def test_the_real_template_has_what_the_drawing_needs(self):
        tokens = tote.read_tokens(ROOT / "template")
        for name in ["color-canvas", "color-ink", "color-muted", "mood-no-data", "font-sans", *tote.ROLE_TOKEN.values()]:
            self.assertIn(name, tokens)
        self.assertTrue(tote.read_no_data_label(ROOT / "template"))

    def test_png_size_and_dpi(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.png"
            tiny_png(path)
            self.assertEqual(tote.png_size(path), (3, 2))
            tote.set_png_dpi(path, 300)
            tote.set_png_dpi(path, 300)
            raw = path.read_bytes()
            self.assertEqual(raw.count(b"pHYs"), 1)
            at = raw.index(b"pHYs") + 4
            self.assertEqual(struct.unpack(">IIB", raw[at:at + 9]), (11811, 11811, 1))
            self.assertEqual(tote.png_size(path), (3, 2))
            (Path(tmp) / "b.txt").write_text("no picture", encoding="utf-8")
            with self.assertRaises(tote.ToteError):
                tote.png_size(Path(tmp) / "b.txt")

    @unittest.skipUnless(tote.find_browser(), "no browser to draw the PNG files")
    def test_write_tote_makes_the_three_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            made = tote.write_tote(fixture(), ROOT / "template", tmp, 2026)
            self.assertIsNone(made["why"])
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), sorted([made["svg"], made["side_png"], made["print_png"]]))
            self.assertEqual(tote.png_size(Path(tmp) / made["side_png"]), (tote.SIDE_W, tote.SIDE_H))
            want = (tote.SIDE_W * tote.PRINT_SCALE, 2 * tote.SIDE_H * tote.PRINT_SCALE)
            self.assertEqual(tote.png_size(Path(tmp) / made["print_png"]), want)

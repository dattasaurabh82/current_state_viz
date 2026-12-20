import json
import tempfile
import unittest
from pathlib import Path

from tool import check, config

ROOT = Path(__file__).resolve().parent.parent.parent


class TextsTest(unittest.TestCase):
    def test_texts_of_the_real_config(self):
        cfg = config.load_config(ROOT / "2026")
        texts = config.texts_of(cfg, 2026)
        self.assertEqual(texts["title"], "current state: 2026")
        self.assertEqual(config.texts_of(cfg, 2027)["title"], "current state: 2027")
        self.assertIn("2027", config.texts_of(cfg, 2027)["footer_credit"])
        self.assertNotIn("{year}", json.dumps(texts))
        self.assertEqual(texts["place"], "Berlin, daily")
        self.assertEqual(texts["intro"], "A slow archive. Every day a system in Berlin reads the news, feels the weight of it, and makes a piece of music.")
        self.assertEqual(texts["intro_parts"], [
            {"text": "A slow archive. Every day "},
            {"text": "a system in Berlin", "url": cfg["links"]["project"]},
            {"text": " reads the news, feels the weight of it, and makes a piece of "},
            {"text": "music", "url": cfg["links"]["player"]},
            {"text": "."},
        ])
        self.assertEqual(set(texts["links"]), {"player", "project"})
        self.assertEqual(set(texts["links"]["player"]), {"label", "url"})
        self.assertEqual(texts, config.texts_of(cfg, 2026))

    def test_texts_match_the_schema(self):
        schema = json.loads((ROOT / "schema" / "data.schema.json").read_text(encoding="utf-8"))
        cfg = config.load_config(ROOT / "2026")
        sub = schema["properties"]["texts"]
        self.assertEqual(check.validate(config.texts_of(cfg, 2026), sub, schema), [])

    def intro_of(self, intro, year=2026):
        """Load the real config with another intro and return its texts."""
        with tempfile.TemporaryDirectory() as tmp:
            text = (ROOT / "2026" / "report.toml").read_text(encoding="utf-8")
            lines = [("intro = " + json.dumps(intro)) if l.startswith("intro =") else l for l in text.splitlines()]
            (Path(tmp) / "report.toml").write_text("\n".join(lines), encoding="utf-8")
            return config.texts_of(config.load_config(tmp), year)

    def test_unknown_link_key_is_an_error(self):
        with self.assertRaises(config.ConfigError) as ctx:
            self.intro_of("See [this](foo).")
        self.assertIn('"foo"', str(ctx.exception))

    def test_unclosed_bracket_stays_text(self):
        texts = self.intro_of("A [broken (player) link")
        self.assertEqual(texts["intro"], "A [broken (player) link")
        self.assertEqual(texts["intro_parts"], [{"text": "A [broken (player) link"}])

    def test_year_inside_a_link_text(self):
        texts = self.intro_of("Look at [{year}](player) now.", 2027)
        self.assertEqual(texts["intro"], "Look at 2027 now.")
        self.assertEqual(texts["intro_parts"][1]["text"], "2027")
        self.assertIn("url", texts["intro_parts"][1])

    def test_place_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = (ROOT / "2026" / "report.toml").read_text(encoding="utf-8")
            text = "\n".join(l for l in text.splitlines() if not l.startswith("place ="))
            (Path(tmp) / "report.toml").write_text(text, encoding="utf-8")
            with self.assertRaises(config.ConfigError):
                config.load_config(tmp)

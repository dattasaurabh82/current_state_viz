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
        self.assertEqual(len(texts["about_steps"]), 4)
        self.assertEqual(set(texts["links"]), {"player", "project"})
        self.assertEqual(set(texts["links"]["player"]), {"label", "url"})
        self.assertEqual(texts, config.texts_of(cfg, 2026))

    def test_texts_match_the_schema(self):
        schema = json.loads((ROOT / "schema" / "data.schema.json").read_text(encoding="utf-8"))
        cfg = config.load_config(ROOT / "2026")
        sub = schema["properties"]["texts"]
        self.assertEqual(check.validate(config.texts_of(cfg, 2026), sub, schema), [])

    def test_place_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = (ROOT / "2026" / "report.toml").read_text(encoding="utf-8")
            text = "\n".join(l for l in text.splitlines() if not l.startswith("place ="))
            (Path(tmp) / "report.toml").write_text(text, encoding="utf-8")
            with self.assertRaises(config.ConfigError):
                config.load_config(tmp)

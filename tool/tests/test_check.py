import contextlib
import copy
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tool import check


def good_data():
    days = []
    for i, (d, mood) in enumerate([("2026-03-01", "calm"), ("2026-03-02", "tense"), ("2026-03-03", "calm")]):
        days.append({
            "date": d, "mood": mood, "sentence": "A day.", "themes": ["peace"], "regions": ["europe"],
            "has_music": True, "audio_start": float(i),
            "headlines": [{"lang": "en", "source": "S", "title": "T", "url": "https://x.example"}],
        })
    return {
        "meta": {"year": 2026, "first_day": "2026-03-01", "last_day": "2026-03-03",
                 "seconds_per_day": 1.0, "has_audio": False},
        "totals": {"days": 3, "days_no_data": 0, "headlines": 3, "minutes_of_music": 1},
        "moods": [{"id": "calm", "label": "Calm", "days": 2, "role": "light"},
                  {"id": "tense", "label": "Tense", "days": 1, "role": "strong"}],
        "themes": [{"id": "peace", "days": 3}],
        "regions": [{"id": "europe", "label": "Europe", "column": 0, "row": 0, "headlines": 3, "days": 3}],
        "months": [{"month": "2026-03", "words": ["one", "two"]}],
        "days": days,
        "texts": {
            "title": "current state: 2026", "intro": "Intro.", "intro_parts": [{"text": "Intro."}], "place": "Berlin, daily",
            "footer_credit": "Credit.",
            "links": {"player": {"label": "Player", "url": "https://p.example"},
                      "project": {"label": "Project", "url": "https://q.example"}},
        },
    }


def run(data, with_template=True, spoil=None):
    """Check a data dict in a temporary year folder. The folder gets the page files, as a build copies them."""
    with tempfile.TemporaryDirectory() as tmp:
        year = Path(tmp) / "2026"
        year.mkdir()
        if with_template and check.TEMPLATE.is_dir():
            shutil.copytree(check.TEMPLATE, year, dirs_exist_ok=True)
            if spoil:
                (year / spoil).write_text("an older copy", encoding="utf-8")
        (year / "data.json").write_text(json.dumps(data), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.run_check(year)
    return code, out.getvalue()


class CheckTest(unittest.TestCase):
    def test_valid_year(self):
        code, out = run(good_data())
        self.assertEqual(code, 0, out)
        self.assertIn("0 broken", out)

    def test_missing_page_files(self):
        if not check.TEMPLATE.is_dir():
            self.skipTest("no template folder")
        code, out = run(good_data(), with_template=False)
        self.assertEqual(code, 1)
        self.assertIn("page files", out)

    def test_stale_page_file(self):
        if not check.TEMPLATE.is_dir():
            self.skipTest("no template folder")
        code, out = run(good_data(), spoil="index.html")
        self.assertEqual(code, 0, out)
        self.assertIn("1 differ from template/", out)

    def test_missing_day(self):
        d = good_data()
        del d["days"][1]
        d["totals"].update(days=2, headlines=2)
        d["moods"][0]["days"] = 2
        d["moods"][1]["days"] = 0
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("missing 2026-03-02", out)

    def test_unknown_mood(self):
        d = good_data()
        d["days"][0]["mood"] = "angry"
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("mood angry", out)

    def test_bad_language(self):
        d = good_data()
        d["days"][2]["headlines"][0]["lang"] = "it"
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("days[2].headlines[0].lang", out)

    def test_wrong_headline_total(self):
        d = good_data()
        d["totals"]["headlines"] = 9
        code, out = run(d)
        self.assertEqual(code, 1)
        self.assertIn("totals.headlines", out)


class ValidatorTest(unittest.TestCase):
    schema = {
        "type": "object", "additionalProperties": False, "required": ["a"],
        "$defs": {"n": {"type": "integer", "minimum": 1}},
        "properties": {
            "a": {"$ref": "#/$defs/n"},
            "b": {"type": ["string", "null"], "pattern": "^x"},
            "c": {"enum": ["u", "v"]},
            "d": {"type": "array", "minItems": 1, "maxItems": 2, "items": {"type": "number", "exclusiveMinimum": 0}},
        },
    }

    def test_good(self):
        self.assertEqual(check.validate({"a": 1, "b": None, "c": "u", "d": [0.5]}, self.schema), [])

    def test_bad(self):
        bad = {"a": 0, "b": "y", "c": "w", "d": [0, 1, 2], "e": 1}
        paths = {p for p, _ in check.validate(bad, self.schema)}
        self.assertEqual(paths, {"$.a", "$.b", "$.c", "$.d", "$.d[0]", "$.e"})

    def test_missing_and_bool_is_not_integer(self):
        self.assertEqual(check.validate({}, self.schema), [("$.a", "is missing")])
        self.assertEqual(len(check.validate({"a": True}, self.schema)), 1)


if __name__ == "__main__":
    unittest.main()

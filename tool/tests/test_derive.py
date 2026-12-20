import unittest

from tool import derive


def result(mood, tension, themes=("politics",), summary="A day."):
    return {
        "analysis": {"tension_level": tension, "dominant_themes": list(themes), "summary": summary},
        "selection": {"primary": mood},
    }


def news(n, lang="en"):
    arts = [{"source": {"name": "S"}, "title": f"Title {i}", "url": f"https://x/{i}"} for i in range(n)]
    return {"Group": {"language": lang, "articles": arts}}


def src(res=None, nws=None, music=False):
    return {"result": res, "news": nws, "news_from": "local" if nws is not None else None, "has_music": music}


class DeriveTest(unittest.TestCase):
    def fixture(self):
        return {
            "2026-03-01": src(result("calm", 0.2, ["Politics", "sports"]), news(20), True),
            "2026-03-02": src(result("tense", 0.8, ["politics"]), news(19), True),
            # 2026-03-03 is a gap day: nothing at all
            "2026-03-04": src(result("rare_one", 0.5, ["economy"]), news(20), False),
            "2026-03-05": src(result("tense", 0.9, ["politics"]), news(20), True),
            "2026-03-06": src(result("calm", 0.3, ["sports"]), news(0), True),
            "2026-03-07": src(None, news(20), False),
        }

    def build(self):
        s = self.fixture()
        first, last = derive.pick_window(s, 2026)
        return derive.build_data(2026, s, first, last, 1.0)

    def test_window(self):
        s = self.fixture()
        self.assertEqual(derive.pick_window(s, 2026), ("2026-03-01", "2026-03-06"))
        self.assertEqual(derive.pick_window(s, 2026, None, "2026-03-04"), ("2026-03-01", "2026-03-04"))
        self.assertEqual(derive.pick_window(s, 2026, "2026-03-02", None)[0], "2026-03-02")

    def test_gap_day(self):
        d = self.build()
        self.assertEqual(len(d["days"]), 6)
        gap = d["days"][2]
        self.assertEqual(gap["date"], "2026-03-03")
        self.assertIsNone(gap["mood"])
        self.assertIsNone(gap["sentence"])
        self.assertEqual((gap["themes"], gap["regions"], gap["headlines"]), ([], [], []))
        self.assertFalse(gap["has_music"])
        self.assertEqual(d["totals"]["days"], 5)
        self.assertEqual(d["totals"]["days_no_data"], 1)

    def test_rare_mood(self):
        d = self.build()
        roles = {m["id"]: m["role"] for m in d["moods"]}
        self.assertEqual(roles["rare_one"], "rare")
        self.assertEqual(next(m for m in d["moods"] if m["id"] == "rare_one")["label"], "rare one")

    def test_day_with_19_headlines(self):
        d = self.build()
        self.assertEqual(len(d["days"][1]["headlines"]), 19)
        self.assertEqual(d["days"][1]["headlines"][0]["lang"], "en")
        self.assertEqual(d["totals"]["headlines"], 20 + 19 + 20 + 20 + 0)

    def test_article_without_title_is_kept(self):
        n = {"G": {"language": "es", "articles": [{"source": {"name": "S"}, "title": None, "url": "u"}]}}
        self.assertEqual(derive.headlines_of(n), [{"lang": "es", "source": "S", "title": "", "url": "u"}])

    def test_main_moods_strong_is_higher_tension(self):
        d = self.build()
        roles = {m["id"]: m["role"] for m in d["moods"]}
        # calm and tense both have 2 days; tense has the higher mean tension
        self.assertEqual(roles["tense"], "strong")
        self.assertEqual(roles["calm"], "light")
        self.assertEqual(sum(1 for r in roles.values() if r == "strong"), 1)
        self.assertEqual(sum(1 for r in roles.values() if r == "light"), 1)

    def test_main_moods_chosen_by_days(self):
        s = {
            "2026-01-01": src(result("a", 0.1), news(1)),
            "2026-01-02": src(result("a", 0.1), news(1)),
            "2026-01-03": src(result("b", 0.9), news(1)),
            "2026-01-04": src(result("b", 0.9), news(1)),
            "2026-01-05": src(result("c", 0.99), news(1)),
        }
        d = derive.build_data(2026, s, "2026-01-01", "2026-01-05", 1.0)
        roles = {m["id"]: m["role"] for m in d["moods"]}
        self.assertEqual(roles, {"a": "light", "b": "strong", "c": "rare"})

    def test_themes_lower_case_and_counted(self):
        d = self.build()
        themes = {t["id"]: t["days"] for t in d["themes"]}
        self.assertEqual(themes, {"politics": 3, "sports": 2, "economy": 1})
        self.assertEqual(d["themes"][0]["id"], "politics")

    def test_totals_and_audio_start(self):
        d = self.build()
        self.assertEqual(d["totals"]["minutes_of_music"], 4 * 30 // 60)
        self.assertEqual([x["audio_start"] for x in d["days"]], [0, 1, 2, 3, 4, 5])
        s = self.fixture()
        d2 = derive.build_data(2026, s, "2026-03-01", "2026-03-06", 0.5)
        self.assertEqual(d2["days"][3]["audio_start"], 1.5)

    def test_months_and_empty_values(self):
        d = self.build()
        self.assertEqual(d["months"], [{"month": "2026-03", "words": []}])
        self.assertEqual(d["regions"], [])
        self.assertFalse(d["meta"]["has_audio"])

    def test_zero_article_news_file_counts_for_window(self):
        s = {"2026-05-01": src(None, news(0)), "2026-05-02": src(result("a", 0.1), news(1))}
        self.assertEqual(derive.pick_window(s, 2026)[0], "2026-05-01")


if __name__ == "__main__":
    unittest.main()

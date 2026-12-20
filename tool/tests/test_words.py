import unittest

from tool import words


def run(rows, months=("2026-01", "2026-02")):
    """rows: list of (date, lang, title)."""
    data = {"months": [{"month": m, "words": []} for m in months]}
    nbd = {}
    for date, lang, title in rows:
        nbd.setdefault(date, []).append({"lang": lang, "source": "S", "title": title, "url": "u"})
    words.add_month_words(data, nbd)
    return {m["month"]: m["words"] for m in data["months"]}


def spread(name, langs=("en", "de"), days=(1, 2, 3), month="2026-01", text="{} says hello"):
    return [(f"{month}-0{d}", langs[i % len(langs)], text.format(name)) for i, d in enumerate(days)]


class WordsTest(unittest.TestCase):
    def test_name_in_two_languages_on_three_days_wins(self):
        self.assertEqual(run(spread("Epstein"))["2026-01"], ["Epstein"])

    def test_lower_case_word_loses(self):
        rows = spread("Epstein") + [("2026-02-01", "en", "epstein epstein files")]
        self.assertEqual(run(rows)["2026-01"], [])

    def test_one_language_word_loses(self):
        self.assertEqual(run(spread("Epstein", langs=("en",)))["2026-01"], [])

    def test_two_days_lose(self):
        self.assertEqual(run(spread("Epstein", days=(1, 2)))["2026-01"], [])

    def test_accent_variants_merge(self):
        rows = [
            ("2026-01-01", "fr", "Élysée speaks"),
            ("2026-01-02", "es", "Elysee speaks"),
            ("2026-01-03", "en", "Elysee speaks"),
        ]
        self.assertEqual(run(rows)["2026-01"], ["Elysee"])

    def test_all_upper_and_short_are_not_candidates(self):
        rows = spread("NASA") + spread("Abc")
        self.assertEqual(run(rows)["2026-01"], [])

    def test_month_specific_word_scores_above_steady_word(self):
        rows = spread("Steady") + spread("Steady", month="2026-02") + spread("Spike") + spread("Spike", days=(1, 2, 3), month="2026-02")[:0]
        self.assertEqual(run(rows)["2026-01"], ["Spike", "Steady"])

    def test_hyphen_and_apostrophe_tokens(self):
        self.assertEqual(words.tokens("Moyen-Orient et l'Iran"), ["Moyen-Orient", "et", "l'Iran"])


if __name__ == "__main__":
    unittest.main()

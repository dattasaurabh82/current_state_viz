import unittest

from tool import regions


def run(titles_by_day):
    days = [{"date": d, "regions": []} for d in titles_by_day]
    data = {"days": days, "regions": []}
    nbd = {d: [{"lang": "en", "source": "S", "title": t, "url": "u"} for t in ts] for d, ts in titles_by_day.items()}
    regions.add_regions(data, nbd)
    by_id = {r["id"]: r for r in data["regions"]}
    return data, by_id


class RegionsTest(unittest.TestCase):
    def test_four_languages(self):
        data, by_id = run({
            "2026-01-01": ["Kanada wählt", "Canada votes", "Canadá vota", "Le Canada vote"],
        })
        self.assertEqual(by_id["north_america"]["headlines"], 4)
        self.assertEqual(by_id["north_america"]["days"], 1)
        self.assertEqual(data["days"][0]["regions"], ["north_america"])

    def test_all_regions_in_file_order(self):
        _, by_id = run({"2026-01-01": ["Nothing here"]})
        self.assertEqual(len(by_id), 7)
        self.assertEqual(list(by_id)[0], "north_america")
        self.assertTrue(all(r["headlines"] == 0 for r in by_id.values()))

    def test_name_inside_longer_word_does_not_match(self):
        _, by_id = run({"2026-01-01": ["Canadaland opens", "Nordkanada rises"]})
        self.assertEqual(by_id["north_america"]["headlines"], 0)

    def test_hyphenated_compound_before_name_does_not_match(self):
        _, by_id = run({"2026-01-01": ["Pro-Canada rally", "Anti-Kanada protest"]})
        self.assertEqual(by_id["north_america"]["headlines"], 0)

    def test_case_sensitive(self):
        _, by_id = run({"2026-01-01": ["canada is lower case"]})
        self.assertEqual(by_id["north_america"]["headlines"], 0)

    def test_two_countries_of_one_region_count_once(self):
        _, by_id = run({"2026-01-01": ["Canada and USA talk"]})
        self.assertEqual(by_id["north_america"]["headlines"], 1)
        self.assertEqual(by_id["north_america"]["days"], 1)

    def test_two_regions_in_one_day_are_sorted(self):
        data, _ = run({"2026-01-01": ["Canada and Kanada", "Spain and Canada"]})
        day = data["days"][0]["regions"]
        self.assertEqual(day, sorted(day))
        self.assertIn("europe", day)
        self.assertIn("north_america", day)


if __name__ == "__main__":
    unittest.main()

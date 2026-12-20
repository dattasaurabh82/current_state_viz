"""Regions: which region each headline names, by country (work package 3)."""

import json
import re
from pathlib import Path

COUNTRIES_FILE = Path(__file__).parent / "data" / "countries.json"


def load_countries(path=COUNTRIES_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_matcher(countries):
    """One compiled regex over all country names, longest first.

    Returns (regex, {name: region id}). A name must not follow a letter, digit or hyphen
    and must not be followed by a word character. Matching is case sensitive.
    """
    name_to_region = {}
    for country in countries:
        for name in country["names"]:
            name_to_region.setdefault(name, country["region"])
    names = sorted(name_to_region, key=lambda n: (-len(n), n))
    body = "|".join(re.escape(n) for n in names)
    regex = re.compile(r"(?<![\w-])(?:" + body + r")(?!\w)")
    return regex, name_to_region


def regions_in_title(title, matcher):
    regex, name_to_region = matcher
    return {name_to_region[m.group(0)] for m in regex.finditer(title or "")}


def add_regions(data, news_by_day):
    """Fill data["regions"] and each day's "regions" in place.

    news_by_day is {date: [headline dicts with lang, source, title, url]}.
    """
    file = load_countries()
    matcher = build_matcher(file["countries"])
    headlines = {r["id"]: 0 for r in file["regions"]}
    days = {r["id"]: 0 for r in file["regions"]}
    for day in data["days"]:
        seen = set()
        for headline in news_by_day.get(day["date"], []):
            found = regions_in_title(headline.get("title"), matcher)
            for region_id in found:
                headlines[region_id] += 1
            seen |= found
        day["regions"] = sorted(seen)
        for region_id in seen:
            days[region_id] += 1
    data["regions"] = [
        {
            "id": r["id"],
            "label": r["label"],
            "column": r["column"],
            "row": r["row"],
            "headlines": headlines[r["id"]],
            "days": days[r["id"]],
        }
        for r in file["regions"]
    ]

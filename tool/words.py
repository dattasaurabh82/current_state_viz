"""Month words: the three names each month's headlines use most (work package 3)."""

import math
import re
import unicodedata
from collections import Counter, defaultdict

TOKEN = re.compile(r"[^\W\d_](?:[^\W\d_]|['\u2019-])*")
MIN_LENGTH = 4
MIN_DAYS = 3
MIN_LANGS = 2
TOP = 3


def strip_accents(text):
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def key_of(token):
    return strip_accents(token.lower())


def tokens(title):
    """Runs of letters, apostrophes and hyphens after the first letter."""
    return [t.rstrip("'\u2019-") for t in TOKEN.findall(title or "")]


def is_candidate(token):
    return len(token) >= MIN_LENGTH and token[0].isupper() and not token.isupper()


def add_month_words(data, news_by_day):
    """Fill data["months"][i]["words"] in place.

    news_by_day is {date: [headline dicts with lang, source, title, url]}.
    """
    months = [m["month"] for m in data["months"]]
    month_set = set(months)

    lower_count = Counter()
    spellings = defaultdict(Counter)
    month_spellings = defaultdict(Counter)  # (month, key) -> spelling -> count
    count = defaultdict(Counter)  # month -> key -> headlines
    days = defaultdict(lambda: defaultdict(set))
    langs = defaultdict(lambda: defaultdict(set))

    for date, headlines in news_by_day.items():
        month = date[:7]
        for headline in headlines:
            keys_here = set()
            for token in tokens(headline.get("title")):
                key = key_of(token)
                if token == token.lower():
                    lower_count[key] += 1
                elif is_candidate(token):
                    spellings[key][token] += 1
                    month_spellings[(month, key)][token] += 1
                    keys_here.add(key)
            if month not in month_set:
                continue
            for key in keys_here:
                count[month][key] += 1
                days[month][key].add(date)
                langs[month][key].add(headline.get("lang"))

    names = {k for k in spellings if lower_count[k] < 2}
    for entry in data["months"]:
        month = entry["month"]
        others = [o for o in months if o != month]
        scored = []
        for key in names:
            c = count[month][key]
            if not c:
                continue
            if len(days[month][key]) < MIN_DAYS or len(langs[month][key]) < MIN_LANGS:
                continue
            m = sum(count[o][key] for o in others) / len(others) if others else 0.0
            scored.append((-(c / (1 + m) * math.sqrt(c)), key))
        scored.sort()
        entry["words"] = [
            sorted(month_spellings[(month, key)].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            for _, key in scored[:TOP]
        ]

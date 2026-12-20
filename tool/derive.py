"""Derive: window, days, moods and roles, themes and totals, from the day sources.

A source is {"result": dict or None, "news": dict or None, "news_from": str, "has_music": bool}
as returned by tool.fetch.load_sources.
"""

from datetime import date, timedelta

AUDIO_START_DIGITS = 3
SECONDS_PER_PIECE = 30


def _day_range(first, last):
    d = date.fromisoformat(first)
    end = date.fromisoformat(last)
    while d <= end:
        yield d.isoformat()
        d += timedelta(days=1)


def mood_of(src):
    """The mood id of a source, or None when the day has no result."""
    result = (src or {}).get("result")
    if not result:
        return None
    return (result.get("selection") or {}).get("primary") or None


def pick_window(sources, year, first_arg=None, last_arg=None):
    """Return (first_day, last_day) as ISO strings.

    first_day is the first day of the year with a news file, last_day the last day
    with data. Both can be given instead.
    """
    prefix = f"{year}-"
    with_news = sorted(d for d, s in sources.items() if d.startswith(prefix) and s.get("news") is not None)
    with_mood = sorted(d for d, s in sources.items() if d.startswith(prefix) and mood_of(s))
    first = first_arg or (with_news[0] if with_news else None)
    last = last_arg or (with_mood[-1] if with_mood else None)
    if not first or not last:
        raise ValueError("no days with data found for this year")
    if first > last:
        raise ValueError("the first day is after the last day")
    return first, last


def headlines_of(news):
    """Flatten a news dict into headline dicts, in file order."""
    out = []
    for group in (news or {}).values():
        lang = group.get("language")
        for a in group.get("articles") or []:
            # an article with no title stays in the count, with an empty title
            title = (a.get("title") or "").strip()
            if lang not in ("de", "en", "es", "fr"):
                continue
            out.append({
                "lang": lang,
                "source": ((a.get("source") or {}).get("name") or "").strip(),
                "title": title,
                "url": a.get("url") or "",
            })
    return out


def assign_roles(mood_days, mean_tension):
    """Return {mood_id: role}. The two moods with most days are main moods.

    Of the two, the one with the higher mean tension is strong, the other light.
    All others are rare. Ties in days are broken by mood id, ties in tension too.
    """
    ranked = sorted(mood_days, key=lambda m: (-mood_days[m], m))
    roles = {m: "rare" for m in ranked}
    main = ranked[:2]
    if len(main) == 2:
        a, b = main
        # a tie in tension goes to the mood with more days
        strong, light = (a, b) if mean_tension[a] >= mean_tension[b] else (b, a)
        roles[strong] = "strong"
        roles[light] = "light"
    elif main:
        roles[main[0]] = "strong"
    return roles


def build_data(year, sources, first_day, last_day, seconds_per_day, audio_slice_from_second=10):
    """Build the data dict of the schema, without regions, month words and audio.

    regions and month words stay empty, has_audio is false. The caller fills them in.
    """
    days = []
    mood_days = {}
    tension_sum = {}
    theme_days = {}
    headline_total = 0
    music_days = 0

    for i, d in enumerate(_day_range(first_day, last_day)):
        src = sources.get(d) or {}
        mood = mood_of(src)
        entry = {
            "date": d,
            "mood": None,
            "sentence": None,
            "themes": [],
            "regions": [],
            "has_music": False,
            "audio_start": round(i * seconds_per_day, AUDIO_START_DIGITS),
            "headlines": [],
        }
        if src.get("has_music"):
            entry["has_music"] = True
            music_days += 1
        if mood:
            result = src["result"]
            analysis = result.get("analysis") or {}
            entry["mood"] = mood
            entry["sentence"] = (analysis.get("summary") or "").strip() or None
            themes = []
            for t in analysis.get("dominant_themes") or []:
                t = str(t).strip().lower()
                if t and t not in themes:
                    themes.append(t)
            entry["themes"] = themes
            entry["headlines"] = headlines_of(src.get("news"))
            mood_days[mood] = mood_days.get(mood, 0) + 1
            tension_sum[mood] = tension_sum.get(mood, 0.0) + float(analysis.get("tension_level") or 0)
            for t in themes:
                theme_days[t] = theme_days.get(t, 0) + 1
            headline_total += len(entry["headlines"])
        days.append(entry)

    mean_tension = {m: tension_sum[m] / mood_days[m] for m in mood_days}
    roles = assign_roles(mood_days, mean_tension)
    moods = [
        {"id": m, "label": m.replace("_", " "), "days": mood_days[m], "role": roles[m]}
        for m in sorted(mood_days, key=lambda m: (-mood_days[m], m))
    ]
    themes = [{"id": t, "days": n} for t, n in sorted(theme_days.items(), key=lambda kv: (-kv[1], kv[0]))]
    with_mood = sum(mood_days.values())
    months = []
    for d in days:
        key = d["date"][:7]
        if not months or months[-1]["month"] != key:
            months.append({"month": key, "words": []})

    return {
        "meta": {
            "year": year,
            "first_day": first_day,
            "last_day": last_day,
            "seconds_per_day": seconds_per_day,
            "has_audio": False,
        },
        "totals": {
            "days": with_mood,
            "days_no_data": len(days) - with_mood,
            "headlines": headline_total,
            "minutes_of_music": music_days * SECONDS_PER_PIECE // 60,
        },
        "moods": moods,
        "themes": themes,
        "regions": [],
        "months": months,
        "days": days,
    }


def news_by_day(data):
    """The headlines of each day of the data, as {date: [headline, ...]}."""
    return {d["date"]: d["headlines"] for d in data["days"]}

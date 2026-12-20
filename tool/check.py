"""The check command: tests a built year folder (work package 5). Changes nothing."""

import json
import os
import re
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

from tool import keys

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "data.schema.json"
TEMPLATE = ROOT / "template"
FFPROBE = "/opt/homebrew/bin/ffprobe"
MAX_SHOWN = 5


# ---------------------------------------------------------------- validator

def _type_ok(value, name):
    if name == "null":
        return value is None
    if name == "boolean":
        return isinstance(value, bool)
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "string":
        return isinstance(value, str)
    if name == "array":
        return isinstance(value, list)
    if name == "object":
        return isinstance(value, dict)
    return False


def validate(value, schema, root=None, path="$"):
    """Return a list of (path, message). Supports the keywords our schema uses."""
    root = root if root is not None else schema
    errors = []
    if "$ref" in schema:
        node = root
        for part in schema["$ref"].lstrip("#/").split("/"):
            node = node[part]
        return validate(value, node, root, path)
    if "type" in schema:
        names = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_type_ok(value, n) for n in names):
            return [(path, "must be " + " or ".join(names))]
    if "enum" in schema and value not in schema["enum"]:
        errors.append((path, "must be one of " + ", ".join(str(e) for e in schema["enum"])))
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        errors.append((path, "does not match " + schema["pattern"]))
    if _type_ok(value, "number"):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append((path, f"must be at least {schema['minimum']}"))
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errors.append((path, f"must be above {schema['exclusiveMinimum']}"))
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append((path, f"needs at least {schema['minItems']} items"))
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append((path, f"allows at most {schema['maxItems']} items"))
        if "items" in schema:
            for i, item in enumerate(value):
                errors += validate(item, schema["items"], root, f"{path}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append((f"{path}.{name}", "is missing"))
        if schema.get("additionalProperties") is False:
            for name in value:
                if name not in props:
                    errors.append((f"{path}.{name}", "is not allowed"))
        for name, sub in props.items():
            if name in value:
                errors += validate(value[name], sub, root, f"{path}.{name}")
    return errors


def _nice(path):
    return path[2:].lstrip(".") if path.startswith("$.") else path


# ---------------------------------------------------------------- helpers

class Report:
    def __init__(self):
        self.counts = {"ok": 0, "look": 0, "broken": 0}

    def say(self, state, label, value=""):
        self.counts[state] += 1
        print(f"  {state:<8}{label}{' ' * max(1, 23 - len(label))}{value}")

    def section(self, name):
        print(name)


def read_keys():
    """Return the key values that can be read. Never printed."""
    found = []
    for name in keys.NAMES:
        value = keys.read_key(name)
        if value:
            found.append(value.encode("utf-8"))
    return found


def audio_seconds(path):
    """Length of an audio file in seconds, or None when no tool can say."""
    tools = []
    ffprobe = FFPROBE if os.path.exists(FFPROBE) else shutil.which("ffprobe")
    if ffprobe:
        tools.append(([ffprobe, "-v", "error", "-show_entries", "format=duration",
                       "-of", "default=nw=1:nk=1", str(path)], None))
    afinfo = shutil.which("afinfo")
    if afinfo:
        tools.append(([afinfo, str(path)], r"estimated duration:\s*([0-9.]+)"))
    for cmd, rx in tools:
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout
            m = re.search(rx, out) if rx else re.match(r"\s*([0-9.]+)", out)
            if m:
                return float(m.group(1))
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    return None


def fmt_len(seconds):
    seconds = int(round(seconds))
    return f"{seconds // 60} min {seconds % 60} s" if seconds >= 60 else f"{seconds} s"


def _shown(items):
    items = list(items)
    text = ", ".join(items[:MAX_SHOWN])
    return text + (f" and {len(items) - MAX_SHOWN} more" if len(items) > MAX_SHOWN else "")


# ---------------------------------------------------------------- the check

def run_check(year_dir):
    """Test the built folder, print one line per test, return 0 on pass and 1 on fail."""
    year_dir = Path(year_dir)
    rep = Report()
    print(f"current_state_viz check {year_dir.name}\n")

    data_path = year_dir / "data.json"
    print("data")
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        rep.say("broken", "data.json", "is missing, run build first")
        return _finish(rep)
    except ValueError as e:
        rep.say("broken", "data.json", f"is not valid JSON ({e})")
        return _finish(rep)

    try:
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        schema = None
        rep.say("broken", "schema", "schema/data.schema.json cannot be read")
    schema_ok = False
    if schema is not None:
        errors = validate(data, schema)
        if errors:
            rep.say("broken", "schema", f"{len(errors)} problems")
            for path, msg in errors[:MAX_SHOWN]:
                rep.say("broken", "  " + _nice(path), msg)
        else:
            schema_ok = True
            rep.say("ok", "schema", "data.json matches")
    if not schema_ok:
        print("\nthe checks below need a valid shape, fix the schema problems first")
        return _finish(rep)

    meta, totals = data["meta"], data["totals"]
    days = data["days"]

    # 2: window
    first, last = date.fromisoformat(meta["first_day"]), date.fromisoformat(meta["last_day"])
    expected = [(first + timedelta(n)).isoformat() for n in range((last - first).days + 1)]
    got = [d["date"] for d in days]
    if got == expected:
        rep.say("ok", "days in the window", f"{len(days)}, {meta['first_day']} to {meta['last_day']}")
    else:
        dup = sorted({d for d in got if got.count(d) > 1})
        missing = [d for d in expected if d not in set(got)]
        extra = [d for d in got if d not in set(expected)]
        parts = []
        if missing:
            parts.append("missing " + _shown(missing))
        if dup:
            parts.append("twice " + _shown(dup))
        if extra:
            parts.append("outside the window " + _shown(extra))
        if not parts:
            parts.append("not in date order")
        rep.say("broken", "days in the window", "; ".join(parts))

    # 3: mood counts
    moods = data["moods"]
    mood_ids = [m["id"] for m in moods]
    with_mood = sum(1 for d in days if d["mood"] is not None)
    no_data = sum(1 for d in days if d["mood"] is None)
    mood_sum = sum(m["days"] for m in moods)
    if mood_sum == totals["days"] == with_mood:
        rep.say("ok", "days with a mood", str(totals["days"]))
    else:
        rep.say("broken", "days with a mood",
                f"mood counts add up to {mood_sum}, totals.days is {totals['days']}, days with a mood are {with_mood}")
    if totals["days_no_data"] == no_data:
        rep.say("ok" if no_data == 0 else "look", "days with no data", str(no_data))
    else:
        rep.say("broken", "days with no data", f"totals.days_no_data is {totals['days_no_data']}, days with no mood are {no_data}")
    per_mood = {i: sum(1 for d in days if d["mood"] == i) for i in mood_ids}
    off = [f"{m['id']} says {m['days']}, days say {per_mood[m['id']]}" for m in moods if m["days"] != per_mood[m["id"]]]
    if off:
        rep.say("broken", "mood day counts", "; ".join(off[:MAX_SHOWN]))

    # 4: roles
    strong = sum(1 for m in moods if m["role"] == "strong")
    light = sum(1 for m in moods if m["role"] == "light")
    if strong == 1 and light == 1:
        rep.say("ok", "mood roles", f"{len(moods)} moods, one strong, one light")
    else:
        rep.say("broken", "mood roles", f"{strong} strong and {light} light, each must be exactly one")
    if len(set(mood_ids)) != len(mood_ids):
        rep.say("broken", "mood ids", "an id is used twice")

    # 5: names exist
    theme_ids = {t["id"] for t in data["themes"]}
    region_ids = {r["id"] for r in data["regions"]}
    bad = []
    for d in days:
        if d["mood"] is not None and d["mood"] not in mood_ids:
            bad.append(f"{d['date']} mood {d['mood']}")
        for t in d["themes"]:
            if t not in theme_ids:
                bad.append(f"{d['date']} theme {t}")
        for r in d["regions"]:
            if r not in region_ids:
                bad.append(f"{d['date']} region {r}")
    if bad:
        rep.say("broken", "names in the lists", f"not listed: {_shown(bad)}")
    else:
        rep.say("ok", "names in the lists", f"{len(theme_ids)} themes, {len(region_ids)} regions")

    # 6: headlines
    n_head = sum(len(d["headlines"]) for d in days)
    if n_head == totals["headlines"]:
        rep.say("ok", "headlines", str(n_head))
    else:
        rep.say("broken", "headlines", f"totals.headlines is {totals['headlines']}, days hold {n_head}")

    # 11: look items
    if not data["regions"]:
        rep.say("look", "regions", "the list is empty")
    else:
        rep.say("ok", "regions", str(len(data["regions"])))
    empty = [m["month"] for m in data["months"] if not m["words"]]
    if not data["months"]:
        rep.say("look", "month words", "no months listed")
    elif empty:
        rep.say("look", "month words", "no words in " + _shown(empty))
    else:
        rep.say("ok", "month words", f"{len(data['months'])} months")

    # 7: audio start
    spd = meta["seconds_per_day"]
    wrong = [d["date"] for i, d in enumerate(days) if abs(d["audio_start"] - i * spd) > 1e-6]
    if wrong:
        rep.say("broken", "audio start", f"wrong on {_shown(wrong)}")
    else:
        rep.say("ok", "audio start", f"day i starts at i x {spd:g} s")

    # 8: audio file
    print("audio")
    mp3 = year_dir / "year.mp3"
    if meta["has_audio"]:
        if not mp3.is_file():
            rep.say("broken", "year.mp3", "is missing but meta.has_audio is true")
        else:
            length = audio_seconds(mp3)
            want = len(days) * spd
            if length is None:
                rep.say("look", "year.mp3", "exists, but no ffprobe or afinfo to measure it")
            elif abs(length - want) <= 1:
                rep.say("ok", "year.mp3", fmt_len(length))
            else:
                rep.say("broken", "year.mp3", f"is {length:.1f} s long, {len(days)} days x {spd:g} s is {want:.1f} s")
    else:
        rep.say("look", "year.mp3", "this year has no audio")

    # 9: page files
    print("page")
    if not TEMPLATE.is_dir():
        rep.say("look", "template", "folder does not exist yet, page files not checked")
    else:
        files = sorted(p.relative_to(TEMPLATE) for p in TEMPLATE.rglob("*") if p.is_file())
        gone = [str(f) for f in files if not (year_dir / f).is_file()]
        if gone:
            rep.say("broken", "page files", "missing " + _shown(gone))
        else:
            stale = [str(f) for f in files if (year_dir / f).read_bytes() != (TEMPLATE / f).read_bytes()]
            if stale:
                rep.say("look", "page files", f"{len(stale)} differ from template/, build again: " + _shown(stale))
            else:
                rep.say("ok", "page files", f"{len(files)} present, same as template/")

    # 10: keys
    found = read_keys()
    if not found:
        rep.say("look", "keys", "no Dropbox key in .env or the environment, files not scanned")
    else:
        hits = []
        downloads = year_dir / "downloads"
        for p in sorted(year_dir.rglob("*")):
            if not p.is_file() or downloads in p.parents:
                continue
            try:
                blob = p.read_bytes()
            except OSError:
                continue
            if any(k in blob for k in found):
                hits.append(str(p.relative_to(year_dir)))
        if hits:
            rep.say("broken", "keys", "a Dropbox key is inside " + _shown(hits))
        else:
            rep.say("ok", "keys", "none inside the year folder")
        if len(found) < len(keys.NAMES):
            rep.say("look", "keys read", f"only {len(found)} of {len(keys.NAMES)} could be read")

    return _finish(rep)


def _finish(rep):
    c = rep.counts
    print(f"\n{c['ok']} ok, {c['look']} look, {c['broken']} broken")
    return 1 if c["broken"] else 0

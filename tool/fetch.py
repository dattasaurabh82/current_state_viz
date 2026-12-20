"""Fetch: the Dropbox listing, the result zips, the music, and loading the day sources."""

import json
import re
import shutil
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tool import keys

FOLDER = "/currentStateMusicFilesBKP"
MUSIC_RE = re.compile(r"^world_theme_(\d{4}-\d{2}-\d{2})_\d{2}-\d{2}-\d{2}\.wav$")
ZIP_RE = re.compile(r"^generation_results_(\d{4}-\d{2}-\d{2})\.zip$")
WORKERS = 8
NEWS_LOCAL_RE = re.compile(r"^news_data_(\d{4}-\d{2}-\d{2})\.json$")


class FetchError(Exception):
    pass


def read_key(name):
    """One Dropbox key, from the environment or the .env file. The value is never printed."""
    value = keys.read_key(name)
    if value:
        return value
    raise FetchError(f"Dropbox key {keys.NAMES[name]} not found: put it into .env, see .env.example")


def get_token():
    data = urllib.parse.urlencode({
        "grant_type": "refresh_token",
        "refresh_token": read_key("refresh_token"),
        "client_id": read_key("client_id"),
        "client_secret": read_key("client_secret"),
    }).encode()
    req = urllib.request.Request("https://api.dropboxapi.com/oauth2/token", data=data)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        raise FetchError(f"Dropbox refused the token request (HTTP {e.code})")
    except (urllib.error.URLError, KeyError) as e:
        raise FetchError(f"Dropbox not reachable: {type(e).__name__}")


def _post_json(url, token, body):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise FetchError(f"Dropbox listing failed (HTTP {e.code})")
    except urllib.error.URLError as e:
        raise FetchError(f"Dropbox not reachable: {type(e).__name__}")


def list_folder(token):
    """Return all file entries of the Dropbox folder as {name, size, path_lower}."""
    entries = []
    res = _post_json("https://api.dropboxapi.com/2/files/list_folder", token,
                     {"path": FOLDER, "limit": 2000})
    while True:
        for e in res["entries"]:
            if e.get(".tag") == "file":
                entries.append({"name": e["name"], "size": e["size"], "path_lower": e["path_lower"]})
        if not res.get("has_more"):
            break
        res = _post_json("https://api.dropboxapi.com/2/files/list_folder/continue", token,
                         {"cursor": res["cursor"]})
    entries.sort(key=lambda e: e["name"])
    return entries


def save_listing(year_dir, entries):
    path = Path(year_dir) / "downloads" / "listing.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_listing(year_dir):
    path = Path(year_dir) / "downloads" / "listing.json"
    if not path.is_file():
        raise FetchError(f"{path} is missing, run the build once without --source-reuse-downloads")
    return json.loads(path.read_text(encoding="utf-8"))


def _download(token, entry, target):
    """Download one file to target, through a .part file. Skip when the size already matches."""
    target = Path(target)
    if target.is_file() and target.stat().st_size == entry["size"]:
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        "https://content.dropboxapi.com/2/files/download", data=b"",
        headers={"Authorization": f"Bearer {token}",
                 "Dropbox-API-Arg": json.dumps({"path": entry["path_lower"]})},
        method="POST",
    )
    part = target.with_name(target.name + ".part")
    try:
        with urllib.request.urlopen(req, timeout=300) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f)
    except urllib.error.HTTPError as e:
        part.unlink(missing_ok=True)
        raise FetchError(f"download of {entry['name']} failed (HTTP {e.code})")
    except urllib.error.URLError as e:
        part.unlink(missing_ok=True)
        raise FetchError(f"download of {entry['name']} failed: {type(e).__name__}")
    part.replace(target)
    return True


def _download_retry(token, entry, target):
    """One download, tried a second time when it fails. Returns (new, error text or None)."""
    error = None
    for _ in range(2):
        try:
            return _download(token, entry, target), None
        except FetchError as e:
            error = str(e)
    return False, error


def download_many(token, jobs):
    """Download (entry, target) pairs with 8 worker threads.

    A file already there with the same size is skipped. A failed file is retried once and
    then reported, the rest go on. Returns (downloaded, failed) where failed is a list of
    error lines.
    """
    new = 0
    failed = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for got, error in pool.map(lambda j: _download_retry(token, j[0], j[1]), jobs):
            if error:
                failed.append(error)
            elif got:
                new += 1
    return new, failed


def year_entries(entries, year, kind):
    """Entries of one year. kind is 'zip' or 'music'."""
    rx = ZIP_RE if kind == "zip" else MUSIC_RE
    out = []
    for e in entries:
        m = rx.match(e["name"])
        if m and m.group(1).startswith(f"{year}-"):
            out.append(e)
    return out


def music_by_day(entries, year):
    """{date: entry} with the last music file by name for each day of the year."""
    best = {}
    for e in year_entries(entries, year, "music"):
        d = MUSIC_RE.match(e["name"]).group(1)
        if d not in best or e["name"] > best[d]["name"]:
            best[d] = e
    return best


def music_path(year_dir, entry):
    return Path(year_dir) / "downloads" / "music" / entry["name"]


def download_zips(year_dir, entries, year, token):
    """Download the result zips of the year. Returns (found, downloaded, failed)."""
    zips = year_entries(entries, year, "zip")
    jobs = [(e, Path(year_dir) / "downloads" / "zips" / e["name"]) for e in zips]
    new, failed = download_many(token, jobs)
    return len(zips), new, failed


def download_music(year_dir, entries, year, token, dates=None):
    """Download the last music file of each day into downloads/music/.

    If dates is given, only those days are fetched. Returns (found, downloaded, failed).
    """
    best = music_by_day(entries, year)
    jobs = [(e, music_path(year_dir, e)) for d, e in sorted(best.items())
            if dates is None or d in dates]
    new, failed = download_many(token, jobs)
    return len(jobs), new, failed


def _news_member(zf):
    for name in zf.namelist():
        base = name.rsplit("/", 1)[-1]
        if base == "news_data.json" or (base.startswith("news_data") and base.endswith(".json")):
            return name
    return None


def load_sources(year_dir, entries, year):
    """Return {date: {"result", "news", "news_from", "has_music"}} for every day with any source.

    result: the pipeline_results.json dict or None. news: the news dict or None
    (None means no news file at all, an empty dict of groups is still a file).
    news_from: "zip" or "local". The zip member wins over the local file.
    """
    year_dir = Path(year_dir)
    days = {}

    def day(d):
        return days.setdefault(d, {"result": None, "news": None, "news_from": None, "has_music": False})

    for e in year_entries(entries, year, "music"):
        day(MUSIC_RE.match(e["name"]).group(1))["has_music"] = True

    for e in year_entries(entries, year, "zip"):
        d = ZIP_RE.match(e["name"]).group(1)
        path = year_dir / "downloads" / "zips" / e["name"]
        if not path.is_file():
            continue
        try:
            with zipfile.ZipFile(path) as zf:
                rec = day(d)
                for name in zf.namelist():
                    if name.rsplit("/", 1)[-1] == "pipeline_results.json":
                        rec["result"] = json.loads(zf.read(name).decode("utf-8"))
                        break
                member = _news_member(zf)
                if member:
                    rec["news"] = json.loads(zf.read(member).decode("utf-8"))
                    rec["news_from"] = "zip"
        except (zipfile.BadZipFile, json.JSONDecodeError):
            raise FetchError(f"{path.name} is broken, delete it and build again")

    news_dir = year_dir / "downloads" / "news"
    if news_dir.is_dir():
        for p in sorted(news_dir.iterdir()):
            m = NEWS_LOCAL_RE.match(p.name)
            if not m or not m.group(1).startswith(f"{year}-"):
                continue
            rec = day(m.group(1))
            if rec["news"] is None:
                rec["news"] = json.loads(p.read_text(encoding="utf-8"))
                rec["news_from"] = "local"
    return days

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""current_state_viz: turns one year of current_state into a folder of plain files for a static host."""

import argparse
import functools
import http.server
import json
import sys
import time
from datetime import date
from pathlib import Path

from tool import audio, check, config, derive, fetch, regions, tote, words

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "template"
SITE = ROOT / "site"


class Broken(Exception):
    """A step cannot go on. The message says what to do."""


def say(state, label, value=""):
    print(f"  {state:<8}{label}{' ' * max(1, 23 - len(label))}{value}")


def iso_day(text):
    try:
        date.fromisoformat(text)
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD")
    return text


def positive(text):
    try:
        v = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("use a number")
    if v <= 0:
        raise argparse.ArgumentTypeError("must be above 0")
    return v


def non_negative(text):
    try:
        v = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError("use a number")
    if v < 0:
        raise argparse.ArgumentTypeError("must not be below 0")
    return v


def parser():
    p = argparse.ArgumentParser(prog="main.py", description="Make the current_state page for one year.")
    sub = p.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="fetch the year, write data.json and year.mp3, copy the template, draw the tote print")
    b.add_argument("--year", type=int, required=True, help="the year to make, for example 2026")
    b.add_argument("--window-first-day", type=iso_day, metavar="YYYY-MM-DD",
                   help="first day shown (default: first day with a news file)")
    b.add_argument("--window-last-day", type=iso_day, metavar="YYYY-MM-DD",
                   help="last day shown (default: last day with data)")
    b.add_argument("--source-reuse-downloads", action="store_true",
                   help="use the files already downloaded, do not ask Dropbox again")
    b.add_argument("--audio-seconds-per-day", type=positive, default=None, metavar="SECONDS",
                   help="length of each day in the year audio (default 1.0)")
    b.add_argument("--audio-slice-from-second", type=non_negative, default=None, metavar="SECOND",
                   help="where in each 30 second piece the slice starts (default 10)")
    b.add_argument("--audio-skip", action="store_true",
                   help="build without the year audio, the page hides the play row")

    c = sub.add_parser("check", help="test a built year folder, changes nothing")
    c.add_argument("--year", type=int, required=True, help="the year to check")

    v = sub.add_parser("preview", help="serve the year folder on this Mac")
    v.add_argument("--year", type=int, required=True, help="the year to serve")
    v.add_argument("--preview-port", type=int, default=8000, metavar="PORT", help="port (default 8000)")
    return p


def fmt_duration(seconds):
    seconds = int(round(seconds))
    if seconds >= 60:
        return f"{seconds // 60} min {seconds % 60} s"
    return f"{seconds} s"


def num(x):
    return f"{x:g}"


def copy_template(year_dir):
    """Copy the page template into the page folder of the year. Returns the number of files, or None."""
    if not TEMPLATE.is_dir():
        return None
    # A file the template no longer has would stay online, so it goes. The tool's own outputs stay.
    keep = {src.relative_to(TEMPLATE) for src in TEMPLATE.rglob("*") if src.is_file()} | {Path("data.json"), Path("year.mp3")}
    for old in sorted(year_dir.rglob("*"), reverse=True):
        rel = old.relative_to(year_dir)
        if old.is_file() and rel not in keep:
            old.unlink()
        elif old.is_dir() and not any(old.iterdir()):
            old.rmdir()
    n = 0
    for src in sorted(TEMPLATE.rglob("*")):
        if src.is_file():
            dst = year_dir / src.relative_to(TEMPLATE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())
            n += 1
    return n


def write_site_index():
    """Write site/index.html, which forwards to the newest year that has a page. Returns that year, or None."""
    years = sorted(p.name for p in SITE.iterdir() if p.is_dir() and p.name.isdigit() and (p / "index.html").is_file())
    if not years:
        return None
    newest = years[-1]
    try:
        title = json.loads((SITE / newest / "data.json").read_text(encoding="utf-8"))["texts"]["title"]
    except (OSError, ValueError, KeyError):
        title = newest
    title = str(title).replace("&", "&amp;").replace("<", "&lt;")
    (SITE / "index.html").write_text(
        "<!doctype html>\n"
        '<html lang="en">\n'
        '<meta charset="utf-8">\n'
        f"<title>{title}</title>\n"
        f'<link rel="icon" href="./{newest}/icons/favicon.svg" type="image/svg+xml">\n'
        f'<link rel="apple-touch-icon" href="./{newest}/icons/apple-touch-icon.png">\n'
        f'<meta http-equiv="refresh" content="0; url=./{newest}/">\n'
        f'<a href="./{newest}/">{title}</a>\n'
        "</html>\n",
        encoding="utf-8",
    )
    # Browsers ask for /favicon.ico at the root of the site.
    ico = SITE / newest / "icons" / "favicon.ico"
    if ico.is_file():
        (SITE / "favicon.ico").write_bytes(ico.read_bytes())
    return newest


def build(args):
    start = time.time()
    year = args.year
    year_dir = ROOT / str(year)
    if not year_dir.is_dir():
        raise Broken(f"folder {year}/ is missing, make it and add report.toml")
    try:
        cfg = config.load_config(year_dir)
    except config.ConfigError as e:
        raise Broken(str(e))
    if args.audio_skip and (args.audio_seconds_per_day is not None or args.audio_slice_from_second is not None):
        raise Broken("--audio-skip cannot be combined with --audio-seconds-per-day or --audio-slice-from-second")
    # The year folder holds the config and the downloads. The page goes into site/<year>/, the folder that gets published.
    out_dir = SITE / str(year)
    out_dir.mkdir(parents=True, exist_ok=True)
    seconds_per_day = 1.0 if args.audio_seconds_per_day is None else args.audio_seconds_per_day
    slice_from_second = 10 if args.audio_slice_from_second is None else args.audio_slice_from_second

    print(f"current_state_viz build {year}\n")
    print("source")
    token = None
    try:
        if args.source_reuse_downloads:
            entries = fetch.load_listing(year_dir)
            say("look", "dropbox", "not asked, reusing the downloads")
        else:
            token = fetch.get_token()
            say("ok", "dropbox", "reached")
            entries = fetch.list_folder(token)
            fetch.save_listing(year_dir, entries)
            found, new, failed = fetch.download_zips(year_dir, entries, year, token)
            if new:
                say("look", "result files downloaded", str(new))
            for line in failed:
                say("look", "download failed", line)
        sources = fetch.load_sources(year_dir, entries, year)
    except fetch.FetchError as e:
        raise Broken(str(e))

    zips = len(fetch.year_entries(entries, year, "zip"))
    try:
        first, last = derive.pick_window(sources, year, args.window_first_day, args.window_last_day)
    except ValueError as e:
        raise Broken(str(e))
    data = derive.build_data(year, sources, first, last, seconds_per_day, slice_from_second)
    window_music = sum(1 for d in data["days"] if d["has_music"])
    say("ok", "music files", str(window_music))
    say("ok", "result files", str(zips))
    from_zip = sum(1 for s in sources.values() if s["news_from"] == "zip")
    from_local = sum(1 for s in sources.values() if s["news_from"] == "local")
    say("look" if from_local else "ok", "news files", f"{from_zip} from zips, {from_local} from the local folder")

    print("window")
    say("ok", "first day", first)
    say("ok", "last day", last)
    say("ok", "days in the window", str(len(data["days"])))

    print("data")
    totals = data["totals"]
    say("ok", "days with a mood", str(totals["days"]))
    say("ok" if totals["days_no_data"] == 0 else "look", "days with no data", str(totals["days_no_data"]))
    say("ok", "headlines", str(totals["headlines"]))
    for m in data["moods"]:
        say("ok", "mood", f"{m['label']}: {m['days']} {'day' if m['days'] == 1 else 'days'}, {m['role']}")
    say("ok", "themes", str(len(data["themes"])))
    nbd = derive.news_by_day(data)
    try:
        regions.add_regions(data, nbd)
        say("ok", "regions", str(len(data["regions"])))
    except NotImplementedError:
        say("look", "regions", "not built yet, written empty")
    try:
        words.add_month_words(data, nbd)
        say("ok", "month words", f"{len(data['months'])} months")
    except NotImplementedError:
        say("look", "month words", "not built yet, written empty")

    print("audio")
    if args.audio_skip:
        say("look", "year.mp3", "skipped, the page hides the play row")
    else:
        try:
            by_day = fetch.music_by_day(entries, year)
            wanted = {d["date"] for d in data["days"] if d["has_music"]}
            if not args.source_reuse_downloads:
                _, new, failed = fetch.download_music(year_dir, entries, year, token, wanted)
                say("look" if new else "ok", "music downloaded", str(new))
                for line in failed:
                    say("look", "download failed", line)
            paths = {d: fetch.music_path(year_dir, by_day[d]) for d in wanted if d in by_day}
            missing = sorted(d for d, p in paths.items() if not p.is_file())
            for d in sorted(wanted - set(by_day)) + missing:
                say("look", "music file missing", f"{d}, counted as a day without music")
            result = audio.build_year_audio(out_dir, data["days"], seconds_per_day, slice_from_second, paths)
        except (audio.AudioError, fetch.FetchError) as e:
            raise Broken(str(e))
        data["meta"]["has_audio"] = True
        say("ok", "slices", f"{result['slices']} x {num(seconds_per_day)} s, {result['with_music']} with music")
        say("ok", "year.mp3", fmt_duration(result["seconds"]))

    print("page")
    copied = copy_template(out_dir)
    if copied is None:
        say("look", "template", "folder template/ is missing, nothing copied")
    else:
        say("ok", "template copied", f"site/{year}/ ({copied} files)")
    data["texts"] = config.texts_of(cfg, year)
    (out_dir / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    say("ok", "data.json", f"written to site/{year}/")
    newest = write_site_index()
    if newest:
        say("ok", "site/index.html", f"forwards to {newest}/")

    # The tote print is drawn from the same data. It is not part of the page, so it goes into the year folder.
    print("tote")
    try:
        made = tote.write_tote(data, TEMPLATE, year_dir / "tote", year)
        say("ok", "drawing", f"{year}/tote/{made['svg']}")
        if made["side_png"]:
            say("ok", "one side", f"{year}/tote/{made['side_png']}")
        if made["print_png"]:
            inches = f"{num(tote.SIDE_W / tote.PX_PER_INCH)} x {num(2 * tote.SIDE_H / tote.PX_PER_INCH)} in"
            say("ok", "print file", f"{year}/tote/{made['print_png']}, {inches}")
        else:
            say("look", "print file", f"not made: {made['why']}")
    except tote.ToteError as e:
        say("look", "tote", f"not made: {e}")

    took = int(round(time.time() - start))
    print(f"\ndone in {fmt_duration(took)}")
    print(f"next: ./main.py check --year {year}")
    return 0


def run_check(args):
    out_dir = SITE / str(args.year)
    if not out_dir.is_dir():
        raise Broken(f"folder site/{args.year}/ is missing, build the year first")
    try:
        return check.run_check(out_dir)
    except NotImplementedError:
        print("  look    check not built yet")
        return 1


def preview(args):
    if not (SITE / str(args.year) / "index.html").is_file():
        raise Broken(f"folder site/{args.year}/ is missing, build the year first")
    # The whole site/ folder is served, as the host does it, so the address is the same as when published.
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", args.preview_port), handler)
    except OSError:
        raise Broken(f"port {args.preview_port} is busy, pick another with --preview-port")
    print(f"serving site/ at http://127.0.0.1:{args.preview_port}/{args.year}/  (Ctrl-C stops)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
    return 0


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "build":
            return build(args)
        if args.command == "check":
            return run_check(args)
        return preview(args)
    except Broken as e:
        print(f"  broken  {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

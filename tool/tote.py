"""Draws the tote print of a year from its data: one side of the bag, and the print file with both sides."""

import calendar
import math
import re
import shutil
import struct
import subprocess
import tempfile
import zlib
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

# All lengths are in drawing pixels, 150 to the inch. One side of the bag is 17 x 16.5 in.
PX_PER_INCH = 150
SIDE_W, SIDE_H = 2550, 2475
# The part of a side the printer keeps clear of the seams: left, top, right, bottom.
SAFE = (300, 485, 2250, 2135)
# The drawing is centred on this line, the middle of the bag face as it hangs.
CENTRE_Y = 1198
TITLE = 156
GAP = 100
LABEL_W, LABEL = 112, 32
DOT, DOT_GAP, RING = 49, 5, 5
CONTENT_W = LABEL_W + 31 * (DOT + DOT_GAP)
LEGEND_COLS, LEGEND_DOT, LEGEND_TEXT, LEGEND_GAP, LEGEND_ROW_GAP = 3, 56, 56, 22, 30
LINK = 30
# The print file has two pixels for each drawing pixel, 300 to the inch.
PRINT_SCALE = 2

# The colours belong to the roles. The names are those of template/css/tokens.css.
ROLE_TOKEN = {"strong": "mood-gentle-tension", "light": "mood-cautious-hope", "rare": "mood-rare"}

# A browser of the Chromium family draws the PNG files.
BROWSER_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
BROWSER_NAMES = ["google-chrome", "chromium", "chromium-browser", "microsoft-edge"]


class ToteError(Exception):
    pass


def read_tokens(template_dir):
    """The variables of template/css/tokens.css as a dict, names without the two dashes."""
    path = Path(template_dir) / "css" / "tokens.css"
    if not path.is_file():
        raise ToteError(f"{path} is missing")
    return {name: value.strip() for name, value in re.findall(r"--([\w-]+):\s*([^;]+);", path.read_text(encoding="utf-8"))}


def read_no_data_label(template_dir):
    """The page's word for a day with no data, from template/js/copy.js."""
    path = Path(template_dir) / "js" / "copy.js"
    match = re.search(r'noData:\s*"([^"]*)"', path.read_text(encoding="utf-8")) if path.is_file() else None
    if not match:
        raise ToteError(f"{path} has no noData label")
    return match.group(1)


def months_of(first_day, last_day):
    """The months of the window as (year, month), in order."""
    a, b = date.fromisoformat(first_day), date.fromisoformat(last_day)
    out, y, m = [], a.year, a.month
    while (y, m) <= (b.year, b.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def _n(value):
    return f"{value:g}"


def _dot(cx, cy, size, colour, empty_colour):
    """A filled day, or a ring for a day with no data."""
    if colour:
        return f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(size / 2)}" fill="{colour}"/>'
    return (f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n((size - RING) / 2)}" fill="none" '
            f'stroke="{empty_colour}" stroke-width="{RING}"/>')


# Where the baseline of a line of text sits, as a share of its size, from the top of the line.
BASELINE = 0.855


def _text(x, top, box, size, colour, body):
    """A line of text, centred in a box of the given height that starts at top."""
    y = top + box / 2 - size / 2 + BASELINE * size
    return f'<text x="{_n(x)}" y="{_n(y)}" font-size="{size}" fill="{colour}">{body}</text>'


def host_of(url):
    """https://example.org/ becomes example.org, the way the bag shows a link."""
    return re.sub(r"^[a-z]+://", "", str(url)).rstrip("/")


def legend_of(data, no_data_label):
    """The legend entries as (label, days, role). The last entry is the days with no data, its role is None."""
    entries = [(m["label"], m["days"], m["role"]) for m in data["moods"]]
    if data["totals"]["days_no_data"]:
        entries.append((no_data_label, data["totals"]["days_no_data"], None))
    return entries


def side_parts(data, tokens, no_data_label):
    """The drawing of one side as a list of SVG elements, in the 2550 x 2475 space of a side."""
    try:
        ink, muted, empty = tokens["color-ink"], tokens["color-muted"], tokens["mood-no-data"]
        colour_of_role = {role: tokens[name] for role, name in ROLE_TOKEN.items()}
    except KeyError as e:
        raise ToteError(f"template/css/tokens.css has no --{e.args[0]}")
    role_of_mood = {m["id"]: m["role"] for m in data["moods"]}
    mood_of_day = {d["date"]: d.get("mood") for d in data["days"]}
    months = months_of(data["meta"]["first_day"], data["meta"]["last_day"])
    legend = legend_of(data, no_data_label)
    legend_rows = math.ceil(len(legend) / LEGEND_COLS)

    year_h = len(months) * DOT + (len(months) - 1) * DOT_GAP
    legend_h = legend_rows * LEGEND_DOT + (legend_rows - 1) * LEGEND_ROW_GAP
    total = TITLE + GAP + year_h + GAP + legend_h + GAP + LINK
    top = int(CENTRE_Y - total / 2 + 0.5)
    left = (SIDE_W - CONTENT_W) // 2
    if top < SAFE[1] or top + total > SAFE[3] or left < SAFE[0] or left + CONTENT_W > SAFE[2]:
        raise ToteError(f"the drawing is {total} px high and does not fit the safe part of the bag")

    out = [_text(left, top, TITLE, TITLE, ink, escape(data["texts"]["title"]))]

    y = top + TITLE + GAP
    for year, month in months:
        out.append(_text(left, y, DOT, LABEL, ink, escape(calendar.month_abbr[month])))
        for day in range(1, calendar.monthrange(year, month)[1] + 1):
            iso = f"{year:04d}-{month:02d}-{day:02d}"
            if iso not in mood_of_day:
                continue
            role = role_of_mood.get(mood_of_day[iso])
            cx = left + LABEL_W + (day - 1) * (DOT + DOT_GAP) + DOT / 2
            out.append(_dot(cx, y + DOT / 2, DOT, colour_of_role.get(role), empty))
        y += DOT + DOT_GAP
    y += GAP - DOT_GAP

    col_w = CONTENT_W // LEGEND_COLS
    for i, (label, days, role) in enumerate(legend):
        x = left + (i % LEGEND_COLS) * col_w
        row_y = y + (i // LEGEND_COLS) * (LEGEND_DOT + LEGEND_ROW_GAP)
        out.append(_dot(x + LEGEND_DOT / 2, row_y + LEGEND_DOT / 2, LEGEND_DOT, colour_of_role.get(role), empty))
        body = f'{escape(label)}<tspan dx="{LEGEND_GAP}" fill="{muted}">{days}</tspan>'
        out.append(_text(x + LEGEND_DOT + LEGEND_GAP, row_y, LEGEND_DOT, LEGEND_TEXT, ink, body))
    y += legend_h + GAP

    out.append(_text(left, y, LINK, LINK, muted, escape(host_of(data["texts"]["links"]["player"]["url"]))))
    return out


def _svg(width, height, tokens, body):
    font = quoteattr(tokens.get("font-sans", "sans-serif"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family={font}>\n'
            f'<rect width="{width}" height="{height}" fill="{tokens.get("color-canvas", "#ffffff")}"/>\n'
            f"{body}\n</svg>\n")


def side_svg(data, tokens, no_data_label):
    """One side of the bag as an SVG document."""
    return _svg(SIDE_W, SIDE_H, tokens, "\n".join(side_parts(data, tokens, no_data_label)))


def print_svg(data, tokens, no_data_label):
    """The print file as an SVG document: the front on top, the back below it, turned by 180 degrees."""
    side = "\n".join(side_parts(data, tokens, no_data_label))
    body = f'<g>\n{side}\n</g>\n<g transform="translate({SIDE_W} {2 * SIDE_H}) rotate(180)">\n{side}\n</g>'
    return _svg(SIDE_W, 2 * SIDE_H, tokens, body)


def find_browser():
    """The path of a browser that can draw the PNG files, or None."""
    for path in BROWSER_PATHS:
        if Path(path).is_file():
            return path
    for name in BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return found
    return None


def png_size(path):
    """Width and height of a PNG file."""
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        raise ToteError(f"{path} is not a PNG file")
    return struct.unpack(">II", head[16:24])


def set_png_dpi(path, dpi):
    """Write the pixels per inch into a PNG file, so a print service reads the right size."""
    raw = Path(path).read_bytes()
    per_metre = round(dpi / 0.0254)
    data = struct.pack(">IIB", per_metre, per_metre, 1)
    phys = struct.pack(">I", len(data)) + b"pHYs" + data + struct.pack(">I", zlib.crc32(b"pHYs" + data))
    out, pos = [raw[:8]], 8
    while pos < len(raw):
        length = struct.unpack(">I", raw[pos:pos + 4])[0]
        kind = raw[pos + 4:pos + 8]
        chunk = raw[pos:pos + 12 + length]
        pos += 12 + length
        if kind == b"pHYs":
            continue
        out.append(chunk)
        if kind == b"IHDR":
            out.append(phys)
    Path(path).write_bytes(b"".join(out))


def render_png(svg, width, height, scale, out_path, browser):
    """Draw an SVG document into a PNG file of width x height times scale pixels."""
    out_path = Path(out_path).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(
            '<!doctype html>\n<meta charset="utf-8">\n'
            "<style>html, body { margin: 0; background: #fff; } svg { display: block; }</style>\n" + svg,
            encoding="utf-8",
        )
        shot = Path(tmp) / "shot.png"
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", f"--user-data-dir={Path(tmp) / 'profile'}",
            f"--force-device-scale-factor={scale}", f"--window-size={width},{height}",
            f"--screenshot={shot}", page.as_uri(),
        ]
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        except (OSError, subprocess.SubprocessError) as e:
            raise ToteError(f"the browser could not draw {out_path.name} ({type(e).__name__})")
        if not shot.is_file():
            raise ToteError(f"the browser wrote no picture for {out_path.name}")
        size, want = png_size(shot), (width * scale, height * scale)
        if size != want:
            raise ToteError(f"{out_path.name} came out {size[0]} x {size[1]}, it must be {want[0]} x {want[1]}")
        shutil.copyfile(shot, out_path)
    set_png_dpi(out_path, PX_PER_INCH * scale)


def write_tote(data, template_dir, out_dir, year):
    """Write the tote files of a year into out_dir. Returns the names written and, when no PNG was made, why."""
    tokens = read_tokens(template_dir)
    label = read_no_data_label(template_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"current_state_{year}_tote"
    side = side_svg(data, tokens, label)
    (out_dir / f"{stem}_side.svg").write_text(side, encoding="utf-8")
    result = {"svg": f"{stem}_side.svg", "side_png": None, "print_png": None, "why": None}
    browser = find_browser()
    if not browser:
        result["why"] = "no Chrome, Chromium or Edge found"
        return result
    try:
        render_png(side, SIDE_W, SIDE_H, 1, out_dir / f"{stem}_side.png", browser)
        result["side_png"] = f"{stem}_side.png"
        render_png(print_svg(data, tokens, label), SIDE_W, 2 * SIDE_H, PRINT_SCALE, out_dir / f"{stem}_print.png", browser)
        result["print_png"] = f"{stem}_print.png"
    except ToteError as e:
        result["why"] = str(e)
    return result

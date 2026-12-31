"""Burns captions of the voice into reel_A.mp4 and reel_B.mp4, as reel_A_captions.mp4 and reel_B_captions.mp4.

Run from the repo folder, after assemble.py: uv run --no-project python reel_build/tools/captions.py
The ffmpeg here cannot draw text, so Chrome draws all caption lines into one tall picture, which is cut into rows.
"""

import html
import json
import subprocess
import tempfile
from pathlib import Path

B = Path(__file__).resolve().parent.parent
AUDIO, OUT, WORK = B / "audio", B / "out", B / "out" / "captions"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ROW, TOP = 170, 1470      # height of a caption row, and where its top sits in the film
MAX_WORDS, MAX_CHARS = 4, 22

# What the transcript got wrong.
FIXES = [(" -", "-"), ("a .m. ish", "a.m.-ish"), ("3 a.m.-ish", "3 a.m.-ish"), (" ear ", " year "), ("track is online", "track is online")]

timeline = json.loads((AUDIO / "voice_timeline.json").read_text())
total = timeline["total"]

# The transcript splits "a.m.-ish", "grand-grands" and "Wi-Fi" into pieces. Put them back together.
words = []
for w in timeline["words"]:
    t = w["w"]
    if words and (t.startswith(("-", ".")) or (t == "ish" and words[-1]["w"].endswith(".m."))):
        words[-1]["w"] += ("-" if t == "ish" else "") + t
        words[-1]["end"] = w["end"]
    else:
        words.append(dict(w))

# Group the words into short lines. A line ends at a comma, a full stop or a question mark, or when it is full.
lines, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    text = " ".join(x["w"] for x in cur)
    nxt = words[i + 1]["w"] if i + 1 < len(words) else ""
    glued = w["w"] == "3"
    ends = w["w"].endswith((",", ".", "?")) and not w["w"].endswith(".m.")
    if not glued and (ends or len(cur) >= MAX_WORDS or len(text) >= MAX_CHARS):
        lines.append(cur)
        cur = []
if cur:
    lines.append(cur)

captions = []
for i, group in enumerate(lines):
    text = " " + " ".join(x["w"] for x in group) + " "
    for a, b in FIXES:
        text = text.replace(a, b)
    start = group[0]["start"]
    end = lines[i + 1][0]["start"] if i + 1 < len(lines) else group[-1]["end"] + 0.4
    end = min(end, group[-1]["end"] + 0.9)
    captions.append({"text": text.strip().rstrip(","), "start": start, "end": end})

WORK.mkdir(parents=True, exist_ok=True)
rows = "".join(f'<div class="row"><span>{html.escape(c["text"])}</span></div>' for c in captions)
page = f"""<!doctype html><meta charset="utf-8"><style>
html, body {{ margin: 0; background: transparent; }}
.row {{ width: 1080px; height: {ROW}px; display: flex; align-items: center; justify-content: center; }}
span {{ font: 500 58px system-ui, -apple-system, sans-serif; color: #000; background: #fff; padding: 16px 30px;
  border-radius: 16px; border: 3px solid #000; white-space: nowrap; }}
</style>{rows}"""
(WORK / "captions.html").write_text(page, encoding="utf-8")
sheet = WORK / "sheet.png"
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={tmp}",
                    "--force-device-scale-factor=1", f"--window-size=1080,{ROW * len(captions)}",
                    "--default-background-color=00000000", f"--screenshot={sheet}", (WORK / "captions.html").as_uri()],
                   check=True, capture_output=True, timeout=120)

run = lambda cmd: subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd], check=True)
run(["-f", "lavfi", "-i", f"color=c=black@0:s=1080x{ROW},format=rgba", "-frames:v", "1", str(WORK / "blank.png")])
for i in range(len(captions)):
    run(["-i", str(sheet), "-vf", f"crop=1080:{ROW}:0:{ROW * i}", "-frames:v", "1", str(WORK / f"c{i:03d}.png")])

# One list for the concat reader: a blank row in every gap, each caption for its time.
entries, at = [], 0.0
for i, c in enumerate(captions):
    if c["start"] > at + 0.001:
        entries.append(("blank.png", c["start"] - at))
    entries.append((f"c{i:03d}.png", c["end"] - c["start"]))
    at = c["end"]
entries.append(("blank.png", max(0.1, total - at)))
listing = "".join(f"file '{name}'\nduration {d:.3f}\n" for name, d in entries) + f"file '{entries[-1][0]}'\n"
(WORK / "list.txt").write_text(listing)

for version in ("A", "B"):
    src, dst = OUT / f"reel_{version}.mp4", OUT / f"reel_{version}_captions.mp4"
    run(["-i", str(src), "-f", "concat", "-safe", "0", "-i", str(WORK / "list.txt"),
         "-filter_complex", f"[1:v]fps=30,format=rgba[c];[0:v][c]overlay=0:{TOP}:eof_action=pass[v]",
         "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart", str(dst)])
    print("ok", dst.name)
print(len(captions), "captions")
for c in captions:
    print("%6.2f %6.2f  %s" % (c["start"], c["end"], c["text"]))

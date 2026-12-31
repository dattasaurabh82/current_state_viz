"""Tightens the pauses of the voice take, cleans it, and writes the timeline every section is cut to.

Run from the repo folder: uv run --no-project python reel_build/tools/voice.py
"""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "current_state_tote_instagram" / "release_voice_over_draft.m4a"
WORDS = ROOT / "reel_footage" / "voice_transcript.json"
OUT = ROOT / "reel_build" / "audio"

PAUSE = 0.40  # every pause longer than LONG is cut down to this
LONG = 0.50
LEAD, TAIL = 0.30, 1.60
PRE, POST = 0.22, PAUSE - 0.22  # how the kept pause is split around a cut

# First word time of each section in the raw take, from the transcript.
SECTIONS = [
    ("S1", "The year in dots", 1.0), ("S2", "The device", 8.3), ("S3", "What it does at night", 19.2),
    ("S4", "The player", 31.7), ("S5", "The gaps", 41.6), ("S6", "The year as one picture", 53.5),
    ("S7", "Why", 66.8), ("S8", "Poster and tote", 76.1),
]

data = json.loads(WORDS.read_text())
words = [w for s in data["segments"] for w in s["words"]]

# Pieces of the raw take that are kept, as [start, end].
pieces = [[max(0, words[0]["start"] - LEAD), None]]
for a, b in zip(words, words[1:]):
    if b["start"] - a["end"] > LONG:
        pieces[-1][1] = a["end"] + POST
        pieces.append([b["start"] - PRE, None])
pieces[-1][1] = words[-1]["end"] + 0.25

# Where a raw time lands in the tight take.
offsets, t = [], 0.0
for s, e in pieces:
    offsets.append((s, e, t))
    t += e - s
total = t + TAIL


def tight(raw):
    for s, e, at in offsets:
        if raw <= e:
            return round(at + max(0.0, raw - s), 3)
    return round(total, 3)


parts = "".join(
    f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={e - s - 0.012:.3f}:d=0.012[p{i}];"
    for i, (s, e) in enumerate(pieces)
)
chain = (
    parts + "".join(f"[p{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1,"
    "highpass=f=75,afftdn=nf=-28,acompressor=threshold=-24dB:ratio=3:attack=8:release=140:makeup=5,"
    f"loudnorm=I=-16:TP=-1.5:LRA=7,apad=pad_dur={TAIL},aresample=48000[out]"
)
OUT.mkdir(parents=True, exist_ok=True)
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-i", str(SRC), "-filter_complex", chain, "-map", "[out]", "-ac", "1",
     str(OUT / "voice_tight.wav")], check=True)

starts = [0.0] + [round(tight(raw) - 0.20, 3) for _, _, raw in SECTIONS[1:]]
ends = starts[1:] + [round(total, 3)]
timeline = {
    "total": round(total, 3),
    "fps": 30,
    "sections": [
        {"id": sid, "name": name, "start": starts[i], "end": ends[i], "frames": round((ends[i] - starts[i]) * 30)}
        for i, (sid, name, _) in enumerate(SECTIONS)
    ],
    "words": [{"w": w["word"].strip(), "start": tight(w["start"]), "end": tight(w["end"])} for w in words],
}
for sec in timeline["sections"]:
    sec["text"] = " ".join(w["w"] for w in timeline["words"] if sec["start"] <= w["start"] < sec["end"])
(OUT / "voice_timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
print("pieces", len(pieces), "total", round(total, 2))
for sec in timeline["sections"]:
    print(sec["id"], sec["start"], sec["end"], sec["frames"], "|", sec["text"])

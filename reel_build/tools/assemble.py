"""Joins the section clips, mixes voice, music and news sound, and writes reel_A.mp4 and reel_B.mp4.

Run from the repo folder: uv run --no-project python reel_build/tools/assemble.py
A has the news flashes in section 3 (clip S3A), B has not (clip S3B).
"""

import json
import subprocess
from pathlib import Path

B = Path(__file__).resolve().parent.parent
SEC, AUDIO, NEWS, OUT = B / "sections", B / "audio", B / "news", B / "out"
FPS = 30

# The music: the tracks of these days, in this order, each for an equal share of the film.
MUSIC_DAYS = ["2026-03-02", "2026-04-03", "2026-06-16", "2026-10-17", "2026-11-05"]
MUSIC_FROM = 4.0     # where in each 30 second track its piece starts
CROSSFADE = 1.5
MUSIC_DB, FLASH_DB, RUN_DB = -13, -9, -12

timeline = json.loads((AUDIO / "voice_timeline.json").read_text())
frames = {s["id"]: s["frames"] for s in timeline["sections"]}
order = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
start = {}
at = 0
for sid in order:
    start[sid] = at
    at += frames[sid]
total = at / FPS


def run(cmd):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *cmd], check=True)


def video(version):
    clips = [SEC / (f"S3{version}.mp4" if sid == "S3" else f"{sid}.mp4") for sid in order]
    cmd = []
    for c in clips:
        cmd += ["-i", str(c)]
    chain = "".join(f"[{i}:v]setsar=1,format=yuv420p[v{i}];" for i in range(len(clips)))
    chain += "".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[v]"
    out = OUT / f"video_{version}.mp4"
    run(cmd + ["-filter_complex", chain, "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)])
    return out


def audio(version):
    cmd = ["-i", str(AUDIO / "voice_tight.wav")]
    parts, labels, n = [], ["[voice]"], 1
    parts.append("[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voice]")

    # music, one piece per day, crossfaded
    piece = (total + CROSSFADE * (len(MUSIC_DAYS) - 1)) / len(MUSIC_DAYS)
    for i, day in enumerate(MUSIC_DAYS):
        cmd += ["-i", str(AUDIO / "music" / f"{day}.wav")]
        parts.append(f"[{n}:a]atrim={MUSIC_FROM}:{MUSIC_FROM + piece:.3f},asetpts=PTS-STARTPTS,"
                     f"aformat=sample_rates=48000:channel_layouts=stereo[m{i}]")
        n += 1
    last = "[m0]"
    for i in range(1, len(MUSIC_DAYS)):
        parts.append(f"{last}[m{i}]acrossfade=d={CROSSFADE}:c1=tri:c2=tri[x{i}]")
        last = f"[x{i}]"
    parts.append(f"{last}volume={MUSIC_DB}dB,afade=t=in:d=0.8,afade=t=out:st={total - 2:.3f}:d=2[music]")
    labels.append("[music]")

    # news sound: (file, frame in the film where it starts, frames it lasts, level)
    cuts = []
    if version == "A":
        cuts += [(f"n0{k + 1}_flash.mp4", start["S3"] + 128 + 14 * k, 14, FLASH_DB) for k in range(5)]
    # section 7: file, frame inside the section where it starts, frames it lasts (as in the fix of BUILDERS.md)
    runs = [("n01_run_a.mp4", 0, 47), ("n01_run_b.mp4", 55, 47), ("n02_run_a.mp4", 103, 22), ("n03_flash.mp4", 125, 23),
            ("n04_flash.mp4", 148, 24), ("n04_run_b.mp4", 172, 34), ("n05_run_a.mp4", 206, 41)]
    cuts += [(f, start["S7"] + at, length, RUN_DB) for f, at, length in runs]
    for j, (name, frame, length, level) in enumerate(cuts):
        cmd += ["-i", str(NEWS / name)]
        dur, ms = length / FPS, round(frame / FPS * 1000)
        parts.append(f"[{n}:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                     f"afade=t=in:d=0.03,afade=t=out:st={max(0.0, dur - 0.08):.3f}:d=0.08,volume={level}dB,"
                     f"adelay={ms}|{ms}[n{j}]")
        labels.append(f"[n{j}]")
        n += 1

    parts.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,"
                 f"atrim=0:{total:.3f},alimiter=limit=0.89,loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[a]")
    out = OUT / f"audio_{version}.wav"
    run(cmd + ["-filter_complex", ";".join(parts), "-map", "[a]", str(out)])
    return out


OUT.mkdir(exist_ok=True)
for version in ("A", "B"):
    v, a = video(version), audio(version)
    final = OUT / f"reel_{version}.mp4"
    run(["-i", str(v), "-i", str(a), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(final)])
    print("ok", final.name, f"{total:.2f} s")

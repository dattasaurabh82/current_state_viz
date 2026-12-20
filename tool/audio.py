"""Year audio: one slice per day of the window, joined and encoded once with ffmpeg (work package 4)."""

import array
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

FADE_SECONDS = 0.030
MP3_BITRATE = "128k"
FFMPEG_FALLBACK = "/opt/homebrew/bin/ffmpeg"


class AudioError(Exception):
    pass


def find_ffmpeg():
    return shutil.which("ffmpeg") or (FFMPEG_FALLBACK if Path(FFMPEG_FALLBACK).is_file() else None)


def read_format(path):
    """Return (channels, sample width in bytes, frame rate) of a WAV file."""
    try:
        with wave.open(str(path), "rb") as w:
            return w.getnchannels(), w.getsampwidth(), w.getframerate()
    except (wave.Error, EOFError, OSError) as e:
        raise AudioError(f"{Path(path).name} cannot be read as WAV: {e}")


def _samples(raw):
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()
    return a


def _bytes(a):
    if sys.byteorder == "big":
        a = array.array("h", a)
        a.byteswap()
    return a.tobytes()


def fade(a, channels, fade_frames):
    """Linear fade in and out, in place. The first and last frame are silent."""
    n = len(a) // channels
    f = min(fade_frames, n // 2)
    for i in range(f):
        g = i / f
        for c in range(channels):
            a[i * channels + c] = int(a[i * channels + c] * g)
            j = (n - 1 - i) * channels + c
            a[j] = int(a[j] * g)


def slice_wav(path, fmt, seconds_per_day, slice_from_second):
    """Return the faded slice of one WAV as bytes. The file must have the format fmt."""
    if read_format(path) != fmt:
        raise AudioError(f"{Path(path).name} has another format than the first file, "
                         "all music files must match")
    channels, _, rate = fmt
    want = round(seconds_per_day * rate)
    start = round(slice_from_second * rate)
    with wave.open(str(path), "rb") as w:
        if start + want > w.getnframes():
            raise AudioError(f"{Path(path).name} is too short for a slice of {seconds_per_day:g} s "
                             f"from second {slice_from_second:g}")
        w.setpos(start)
        a = _samples(w.readframes(want))
    fade(a, channels, round(FADE_SECONDS * rate))
    return _bytes(a)


def build_wav(wav_path, music_files, seconds_per_day, slice_from_second):
    """Write the joined WAV. music_files is a list in day order, a path or None per day.

    Returns (slices, slices with music, length in seconds).
    """
    first = next((p for p in music_files if p is not None), None)
    if first is None:
        raise AudioError("no day of the window has music, use --audio-skip")
    fmt = read_format(first)
    channels, width, rate = fmt
    if width != 2:
        raise AudioError(f"{Path(first).name} is not 16 bit, only 16 bit WAV is supported")
    silence = bytes(round(seconds_per_day * rate) * channels * width)
    with wave.open(str(wav_path), "wb") as out:
        out.setnchannels(channels)
        out.setsampwidth(width)
        out.setframerate(rate)
        for p in music_files:
            out.writeframes(silence if p is None else slice_wav(p, fmt, seconds_per_day, slice_from_second))
        frames = out.getnframes()
    return len(music_files), sum(1 for p in music_files if p is not None), frames / rate


def encode_mp3(wav_path, mp3_path):
    ffmpeg = find_ffmpeg()
    if ffmpeg is None:
        raise AudioError("ffmpeg not found, install it with: brew install ffmpeg")
    res = subprocess.run(
        [ffmpeg, "-y", "-loglevel", "error", "-i", str(wav_path), "-b:a", MP3_BITRATE, str(mp3_path)],
        capture_output=True, text=True, timeout=600,
    )
    if res.returncode != 0:
        last = (res.stderr.strip().splitlines() or ["no message"])[-1]
        raise AudioError(f"ffmpeg failed: {last}")


def build_year_audio(year_dir, days, seconds_per_day, slice_from_second, music_by_date):
    """Write <year_dir>/year.mp3.

    days is the list of day entries of data.json, in order. music_by_date maps a date to the
    path of its WAV; a day missing there, or whose file is not on disk, is silence of the
    same length. Returns {"slices", "with_music", "seconds"}.
    """
    files = []
    for d in days:
        p = music_by_date.get(d["date"])
        files.append(Path(p) if p is not None and Path(p).is_file() else None)
    with tempfile.TemporaryDirectory(prefix="current_state_viz_") as tmp:
        wav = Path(tmp) / "year.wav"
        slices, with_music, seconds = build_wav(wav, files, seconds_per_day, slice_from_second)
        encode_mp3(wav, Path(year_dir) / "year.mp3")
    return {"slices": slices, "with_music": with_music, "seconds": seconds}

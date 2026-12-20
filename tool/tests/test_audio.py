import array
import tempfile
import unittest
import wave
from pathlib import Path

from tool import audio

RATE = 8000
CHANNELS = 2
FILE_SECONDS = 3
SECONDS_PER_DAY = 0.5
SLICE_FROM = 1.0


def make_wav(path, value=10000):
    a = array.array("h", [value] * (RATE * FILE_SECONDS * CHANNELS))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(CHANNELS)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(a.tobytes())


def read_all(path):
    with wave.open(str(path), "rb") as w:
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
        return a, w.getnframes()


class YearAudioTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.first = self.dir / "a.wav"
        self.last = self.dir / "c.wav"
        make_wav(self.first)
        make_wav(self.last)
        self.out = self.dir / "joined.wav"
        self.files = [self.first, None, self.last]

    def tearDown(self):
        self.tmp.cleanup()

    def test_joined_length_silence_and_fades(self):
        slices, with_music, seconds = audio.build_wav(self.out, self.files, SECONDS_PER_DAY, SLICE_FROM)
        self.assertEqual((slices, with_music), (3, 2))
        self.assertAlmostEqual(seconds, 3 * SECONDS_PER_DAY)
        a, frames = read_all(self.out)
        day = round(SECONDS_PER_DAY * RATE)
        self.assertEqual(frames, 3 * day)
        # middle day is silent
        self.assertTrue(all(v == 0 for v in a[day * CHANNELS:2 * day * CHANNELS]))
        # first slice ramps up and down over 30 ms, the body is untouched
        fade = round(audio.FADE_SECONDS * RATE)
        first = a[:day * CHANNELS]
        self.assertEqual(first[0], 0)
        self.assertEqual(first[-1], 0)
        self.assertLess(first[2], first[2 * fade])
        self.assertEqual(first[2 * fade], 10000)
        self.assertEqual(first[day * CHANNELS // 2], 10000)
        ramp = [first[i * CHANNELS] for i in range(fade)]
        self.assertEqual(ramp, sorted(ramp))
        tail = [first[(day - 1 - i) * CHANNELS] for i in range(fade)]
        self.assertEqual(tail, sorted(tail))
        # last slice ramps the same way
        last = a[2 * day * CHANNELS:]
        self.assertEqual(last[0], 0)
        self.assertEqual(last[-1], 0)

    def test_other_format_is_refused(self):
        other = self.dir / "b.wav"
        with wave.open(str(other), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(bytes(RATE * FILE_SECONDS * 2))
        with self.assertRaises(audio.AudioError):
            audio.build_wav(self.out, [self.first, other], SECONDS_PER_DAY, SLICE_FROM)

    def test_slice_past_the_end_is_refused(self):
        with self.assertRaises(audio.AudioError):
            audio.build_wav(self.out, self.files, SECONDS_PER_DAY, FILE_SECONDS)

    def test_year_mp3(self):
        if audio.find_ffmpeg() is None:
            self.skipTest("ffmpeg is missing")
        days = [{"date": "2026-01-01"}, {"date": "2026-01-02"}, {"date": "2026-01-03"}]
        by_date = {"2026-01-01": self.first, "2026-01-03": self.last}
        result = audio.build_year_audio(self.dir, days, SECONDS_PER_DAY, SLICE_FROM, by_date)
        self.assertEqual(result["slices"], 3)
        self.assertEqual(result["with_music"], 2)
        self.assertTrue((self.dir / "year.mp3").is_file())


if __name__ == "__main__":
    unittest.main()

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import build


class BuildTest(unittest.TestCase):
    def test_subtitle_clock(self): self.assertEqual(build.clock(3725.0416), '01:02:05,042')

    def test_subtitles_in_three_forms(self):
        t = dict(shots=[dict(lines=[dict(caps=[dict(start=1., end=2.5, en='Hail.', zh='冰雹。')])])])
        self.assertEqual(build.subtitles(t)['en-zh'], '1\n00:00:01,000 --> 00:00:02,500\nHail.\n冰雹。\n')
        self.assertEqual(build.subtitles(t)['zh'], '1\n00:00:01,000 --> 00:00:02,500\n冰雹。\n')

    def test_cleaning_keeps_data_and_speech(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d); keep = ['stories.json', 'regions.json', 'script.py', 'build/voice/a.wav', 'build/voice.wav', 'build/timeline.json', 'out/notes.txt']; go = ['out/Film.mp4', 'out/subtitles/Film.en.srt', 'out/cover.jpg', 'out/cover-vertical.jpg', 'out/cover-4x3.jpg', 'out/cover-3x4.jpg', 'build/parts/a.mkv', 'build/check/a.jpg', 'build/picture.mkv', 'build/mix.wav']
            for f in keep + go: (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text('x')
            build.clean(d, 'Film')
            self.assertEqual([f for f in keep if not (d / f).exists()], [])
            self.assertEqual([f for f in go if (d / f).exists()], [])


if __name__ == '__main__':
    unittest.main()

import math
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from map import Map, glyph_runs, relief
from weather import Peak


def peak(x, z, points):
    return Peak('1', 'A story', 'science', x, z, math.sqrt(points / 4000), .5, 'breeze')


class MapTest(unittest.TestCase):
    def test_empty_region_is_flat_land(self):
        h = relief([])
        self.assertTrue(np.isfinite(h).all())
        self.assertLess(h.max(), .1)

    def test_higher_score_is_higher_ground(self):
        h = relief([peak(-4, 0, points=4000), peak(4, 0, points=400)])
        self.assertGreater(h[:, :512].max(), h[:, 512:].max())

    def test_headline_letters_all_have_a_face(self):
        text = 'Alpöge GPT‑6.2 Slack Emoji ÷ √Headcount 天气 🙂'
        self.assertEqual(''.join(p for _, p in glyph_runs(text)), text)
        self.assertNotIn(None, [f for f, _ in glyph_runs(text)])

    def test_a_letter_no_face_has_is_named(self):
        with self.assertRaisesRegex(ValueError, '안'): glyph_runs('Hello 안')

    def test_a_record_story_keeps_its_summit(self):
        """9,000 points stand half as high again as 4,000; the summit must be drawn where its label points."""
        m = Map([peak(0, 0, points=9000)], passes=2, size=1024); p = m.top('1'); im = m.draw(0., (0, p[1] + 1.5, 9), (0, p[1] - .4, 0), weather=0.).astype(int)
        x, y, _ = m.project(p); cap = im[int(y) + 4, int(x)]
        self.assertLess(cap.max() - cap.min(), 15, 'blue sea where the white summit should be')


if __name__ == '__main__':
    unittest.main()

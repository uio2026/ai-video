import math
import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from map import glyph_runs, relief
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


if __name__ == '__main__':
    unittest.main()

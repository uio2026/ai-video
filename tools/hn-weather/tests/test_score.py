import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import score


class ScoreTest(unittest.TestCase):
    def setUp(self): score.EV.clear(); score.DRIFT.clear()

    def test_neighbouring_shots_in_one_mood_share_one_tune(self):
        got = score.segments([('a', 0., 10.), ('b', 10., 20.), ('c', 20., 30.)], dict(a=[(0., 'sun', 0)], b=[(0., 'sun', 0), (4., 'storm', 0)], c=[(0., 'storm', 2)]))
        self.assertEqual(got, [(0., 14., 'sun', 0), (14., 20., 'storm', 0), (20., 30., 'storm', 2)])

    def test_a_shot_without_a_mood_is_an_error(self):
        self.assertRaises(KeyError, score.segments, [('a', 0., 10.)], {})

    def test_every_tune_fills_whole_bars(self):
        for name, (tune, chords) in score.TUNES.items():
            for bar in tune.split('|'): self.assertAlmostEqual(sum(d for _, d in score.parse(bar)), 4., msg=(name, bar))
            self.assertEqual(len(tune.split('|')), len(chords.split()), name)

    def test_no_note_leaves_its_segment(self):
        for mood in score.MOODS: score.play_mood(mood, 5., 21., 0)
        self.assertGreater(len(score.EV), 100)
        self.assertGreaterEqual(min(e[0] for e in score.EV), 5. - 1e-6)
        self.assertLess(max(e[0] for e in score.EV), 21.)

    def test_only_storms_push_the_band_off_course(self):
        score.play_mood('sun', 0., 10., 0); self.assertEqual(score.DRIFT, [])
        score.play_mood('storm', 10., 20., 0); self.assertEqual(score.DRIFT, [(10., 20.)])
        self.assertEqual(score.sway(5.), 0.); self.assertEqual(score.sway(10.), 0.); self.assertGreater(max(abs(score.sway(10 + i / 10)) for i in range(100)), .5)


if __name__ == '__main__':
    unittest.main()

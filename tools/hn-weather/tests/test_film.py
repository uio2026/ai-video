import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from film import Shot, pose


def shot(prev=None, start=0., **look):
    s = Shot(dict(id='a', start=start, end=start + 10., lines=[dict(start=start + 1., end=start + 3., words=[('Two,', start + 1., start + 2.), ('two', start + 2., start + 3.)], caps=[])]), prev)
    s.look = dict(cam=[(0, (0, 0, 0, 10, 40, 0))], **look)
    return s


class FilmTest(unittest.TestCase):
    def test_cue_finds_repeated_words(self):
        self.assertEqual([shot().cue('two'), shot().cue('two', 1)], [1., 2.])

    def test_unknown_cue_is_an_error(self):
        self.assertRaises(KeyError, shot().cue, 'three')

    def test_camera_and_weather_continue_from_the_shot_before(self):
        a = shot(weather=1.)
        b = shot(a, 10., weather=0.)
        b.look['cam'] = [(0, (8, 0, 0, 10, 40, 0))]
        first, last = pose(b, 0.), pose(b, 9.)
        self.assertAlmostEqual(first['target'][0], pose(a, 10.)['target'][0], places=3)
        self.assertAlmostEqual(first['weather'], 1.)
        self.assertAlmostEqual(last['weather'], 0.)
        self.assertAlmostEqual(last['target'][0], 8, delta=.6)

    def test_the_opening_in_the_clouds_does_not_jump_between_shots(self):
        a = shot(hole=('m', 1.2)); b = shot(a, 10., hole=('m', .8)); c = shot(b, 20., hole=('n', 1.)); d = shot(c, 30.)
        self.assertEqual(pose(b, 0.)['hole'], pose(a, 10.)['hole'])
        self.assertAlmostEqual(pose(b, 9.)['hole'][1], .8)
        self.assertEqual(pose(c, 0.)['hole'][0], 'm')
        self.assertAlmostEqual(pose(c, 0.)['hole'][1], .8)
        self.assertEqual(pose(c, 9.)['hole'], ('n', 1.))
        self.assertEqual(pose(d, 0.)['hole'], ('n', 1.))
        self.assertIsNone(pose(d, 9.)['hole'])


if __name__ == '__main__':
    unittest.main()

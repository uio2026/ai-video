import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from voice import layout, spoken


class VoiceTest(unittest.TestCase):
    def test_pronunciation_of_accented_names_and_numbers(self):
        say = {'Alpöge': '[Alpöge](/x/)', '97.17': '[97.17](/y/)'}
        self.assertEqual(spoken('Levent Alpöge, at 97.17.', say), 'Levent [Alpöge](/x/), at [97.17](/y/).')

    def test_captions_follow_each_other_and_carry_both_languages(self):
        clip = dict(starts=[0., 1.], words=[('One', 0., .5), ('two', 1., 1.5)], dur=2.)
        t, at = layout([('a', 1., [('One | two', '一 | 二', .5, [])], .5)], {'One | two': clip})
        caps = t['shots'][0]['lines'][0]['caps']
        self.assertEqual([c['zh'] for c in caps], ['一', '二'])
        self.assertLessEqual(caps[0]['end'], caps[1]['start'])
        self.assertEqual((t['duration'], at[0][0]), (4., 1.))


if __name__ == '__main__':
    unittest.main()

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from check_script import check

FACTS = [dict(id='f1', claim='c', source='https://example.com', read_on='2026-12-22', status='confirmed')]


def problems(*line):
    return ' '.join(check([('a', 0, [line], 0)], FACTS))


class ScriptTest(unittest.TestCase):
    def test_good_line(self):
        self.assertEqual(problems('One | two', '一 | 二', .3, ['f1']), '')

    def test_caption_breaks_must_match(self):
        self.assertIn('breaks', problems('One | two', '一二', .3, ['f1']))

    def test_unknown_fact(self):
        self.assertIn('f9', problems('One', '一', .3, ['f9']))

    def test_number_needs_a_fact(self):
        self.assertIn('fact', problems('It got 4,060 points.', '它得了4060分。', .3, []))

    def test_shot_ids_are_unique(self):
        self.assertIn('twice', ' '.join(check([('a', 0, [], 0), ('a', 0, [], 0)], FACTS)))

    def test_a_caption_too_long_to_read_is_found(self):
        self.assertIn('long', problems('One ' * 24, '一', .3, ['f1']))
        self.assertIn('long', problems('One', '一' * 40, .3, ['f1']))


if __name__ == '__main__':
    unittest.main()

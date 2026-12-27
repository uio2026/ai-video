import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from new_edition import new_edition
from steps import month_names, need, script


class StepsTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.folder = new_edition('2026-12', pathlib.Path(t.name))

    def test_a_missing_file_names_the_next_step(self):
        with self.assertRaisesRegex(SystemExit, r'stories\.json.*fetch\.py 2026-12'): need(self.folder, 'stories.json')
        with self.assertRaisesRegex(SystemExit, r'timeline\.json.*voice'): need(self.folder, 'build/timeline.json')
        need(self.folder, 'script.py')
        month = self.folder.parent / '2027-01'; month.mkdir(); inside = self.folder.rename(month / self.folder.name)
        with self.assertRaisesRegex(SystemExit, 'fetch.py 2026-12 2027-01/hn-2026-12-video'): need(inside, 'stories.json')

    def test_an_empty_script_says_so(self):
        with self.assertRaisesRegex(SystemExit, 'SHOTS'): script(self.folder)

    def test_a_build_step_ends_with_that_line_alone(self):
        build = pathlib.Path(__file__).resolve().parents[1] / 'build.py'
        r = subprocess.run([sys.executable, str(build), str(self.folder), 'voice'], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn('SHOTS', r.stderr); self.assertNotIn('Traceback', r.stderr)

    def test_month_names(self):
        self.assertEqual(month_names('2026-12'), dict(page='DECEMBER', page_zh='12月', sign='DEC 2026'))

    def test_the_starter_has_a_place_for_everything(self):
        self.assertEqual([f for f in ('sound.py', 'covers.py', 'scenes.py', 'script.py') if not (self.folder / f).exists()], [])


if __name__ == '__main__':
    unittest.main()

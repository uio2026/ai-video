import datetime
import pathlib
import runpy
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import new_edition as starter
from new_edition import new_edition
from steps import COVERS


class NewEditionTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root = pathlib.Path(t.name)

    def test_new_edition(self):
        folder = new_edition('2026-12', self.root)
        self.assertEqual(folder.name, 'hn-2026-12-video')
        self.assertTrue((folder / 'build.ps1').exists())
        self.assertFalse((folder / 'stories.json').exists())   # each month fetches its own data
        with self.assertRaises(FileExistsError): new_edition('2026-12', self.root)

    def test_it_goes_in_the_folder_of_the_month_we_are_in(self):
        old, starter.ROOT = starter.ROOT, self.root; self.addCleanup(setattr, starter, 'ROOT', old)
        self.assertEqual(new_edition('2026-12'), self.root / f'{datetime.date.today():%Y-%m}' / 'hn-2026-12-video')

    def test_the_starter_names_all_four_covers(self):
        covers = runpy.run_path(str(new_edition('2026-12', self.root) / 'covers.py'))
        self.assertEqual([c[2] for c in COVERS if c[2] not in covers], []); self.assertEqual(len(COVERS), 4)

    def test_a_month_must_look_like_a_month(self):
        for m in ('2026-13', '2026', 'December', '../2026-12'): self.assertRaises(ValueError, new_edition, m, self.root)

    def test_every_file_of_the_new_edition_can_be_read(self):
        folder = new_edition('2027-01', self.root)
        for f in ('script.py', 'edition.py', 'sound.py', 'covers.py'): runpy.run_path(str(folder / f))
        self.assertIn('January', runpy.run_path(str(folder / 'edition.py'))['TITLE'])


if __name__ == '__main__':
    unittest.main()

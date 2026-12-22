import json, math, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from weather import REGIONS, kind, load, summarise


class Weather(unittest.TestCase):
    def edition(self, stories, regions):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup); d = Path(d.name)
        rows = [dict(id=i, title='t', url=None, points=p, comments=60, created='2026-11-01T00:00:00Z') for i, p in stories]
        (d / 'stories.json').write_text(json.dumps(dict(month='2026-11', counted_on='2026-12-22', stories=rows)), 'utf8')
        (d / 'regions.json').write_text(json.dumps(regions), 'utf8'); return d

    def test_real_examples(self):
        self.assertEqual(kind(400, 32), 'calm')          # PostgreSQL 19
        self.assertEqual(kind(1148, 2344), 'hurricane')  # Anthropic's Nasdaq debut

    def test_limits_belong_to_the_stronger_weather(self):
        self.assertEqual([kind(100, c) for c in (29, 30, 75, 100, 150)], ['calm', 'breeze', 'wind', 'storm', 'hurricane'])

    def test_missing_region_is_named(self):
        with self.assertRaisesRegex(ValueError, '42'): load(self.edition([('42', 250)], {}))

    def test_unknown_region_is_named(self):
        with self.assertRaisesRegex(ValueError, 'atlantis'): load(self.edition([('42', 250)], {'42': 'atlantis'}))

    def test_small_stories_need_no_region(self):
        self.assertEqual(load(self.edition([('42', 199)], {})), [])

    def test_layout_is_stable_and_inside(self):
        e = self.edition([(str(i), 200 + i) for i in range(80)], {str(i): 'chips' for i in range(80)})
        a, b = load(e), load(e); (cx, cz), r = REGIONS['chips']['centre'], REGIONS['chips']['radius']
        self.assertEqual(a, b); self.assertEqual(len(a), 80)
        self.assertTrue(all(math.hypot(p.x - cx, p.z - cz) <= r for p in a))

    def test_regions_do_not_overlap(self):
        R = list(REGIONS.values())
        for i, a in enumerate(R):
            for b in R[i + 1:]: self.assertGreater(math.dist(a['centre'], b['centre']), a['radius'] + b['radius'])

    def test_summary_lists_every_region(self):
        e = self.edition([('1', 300), ('2', 200)], {'1': 'chips', '2': 'chips'}); s = summarise(e)
        self.assertEqual(set(s), set(REGIONS)); self.assertEqual(s['chips'], dict(stories=2, points=500, comments=120))
        self.assertEqual(s['open']['stories'], 0); self.assertEqual(json.loads((e / 'summary.json').read_text('utf8'))['regions'], s)


if __name__ == '__main__': unittest.main()

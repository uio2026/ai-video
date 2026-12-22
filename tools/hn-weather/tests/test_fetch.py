import sys, unittest
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fetch import check_ready, fetch_day, month_range


def hit(i): return dict(objectID=str(i), title='t', url=None, points=60, num_comments=None, created_at='2026-11-01T00:00:00Z', author='x')


class Fetch(unittest.TestCase):
    def test_december_ends_in_january(self):
        self.assertEqual(month_range('2026-12'), (1796083200, 1798761600))

    def test_too_early(self):
        with self.assertRaisesRegex(SystemExit, '2027-01-04'):
            check_ready('2026-12', datetime(2027, 1, 2, tzinfo=timezone.utc))
        check_ready('2026-12', datetime(2027, 1, 4, tzinfo=timezone.utc))

    def test_reads_every_page_and_drops_usernames(self):
        pages = [dict(hits=[hit(0)], nbPages=2, nbHits=2), dict(hits=[hit(1)], nbPages=2, nbHits=2)]
        got = fetch_day(0, lambda url: pages[int(url.split('page=')[1].split('&')[0])])
        self.assertEqual([s['id'] for s in got], ['0', '1'])
        self.assertEqual(got[0]['comments'], 0)
        self.assertNotIn('author', got[0])

    def test_part_of_a_day_is_an_error(self):
        with self.assertRaises(RuntimeError):
            fetch_day(0, lambda url: dict(hits=[], nbPages=1, nbHits=3))

    def test_text_post_has_no_link(self):    # Ask HN: the service leaves the field out
        h = hit(0); del h['url'], h['num_comments']
        got = fetch_day(0, lambda url: dict(hits=[h], nbPages=1, nbHits=1))
        self.assertEqual((got[0]['url'], got[0]['comments']), (None, 0))


    def test_a_story_read_twice_does_not_hide_a_lost_one(self):    # a new story can shift the pages while they are read
        pages = [dict(hits=[hit(0), hit(1)], nbPages=2, nbHits=3), dict(hits=[hit(1)], nbPages=2, nbHits=3)]
        with self.assertRaises(RuntimeError):
            fetch_day(0, lambda url: pages[int(url.split('page=')[1].split('&')[0])])


if __name__ == '__main__': unittest.main()

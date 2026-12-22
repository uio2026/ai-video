"""Download one month of Hacker News stories and freeze it: python fetch.py 2026-11 <edition folder> [--again]

Stories created in the month (UTC) with 50 points or more, from the public search API. Usernames are not kept.
"""
import json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
API, DAY, SETTLE = 'https://hn.algolia.com/api/v1/search_by_date?', 86400, 3    # SETTLE: days until votes are steady


def month_range(month):
    y, m = map(int, month.split('-')); first = lambda y, m: int(datetime(y, m, 1, tzinfo=timezone.utc).timestamp())
    return first(y, m), first(y + m // 12, m % 12 + 1)


def check_ready(month, now):
    ready = datetime.fromtimestamp(month_range(month)[1], timezone.utc) + timedelta(days=SETTLE)
    if now < ready: raise SystemExit(f'{month} can be fetched from {ready:%Y-%m-%d} (UTC), when its votes have settled')


def get(url):
    for wait in (2, 5, None):
        try: return json.load(urllib.request.urlopen(url, timeout=30))
        except OSError:
            if wait is None: raise
            time.sleep(wait)


def fetch_day(start, get=get):
    out, page, pages = [], 0, 1
    while page < pages:
        q = urllib.parse.urlencode(dict(tags='story', numericFilters=f'created_at_i>={start},created_at_i<{start + DAY},points>=50', hitsPerPage=100, page=page))
        r = get(API + q); pages = r['nbPages']; page += 1
        out += [dict(id=h['objectID'], title=h['title'], url=h.get('url'), points=h['points'], comments=h.get('num_comments') or 0, created=h['created_at']) for h in r['hits']]
    n = len({s['id'] for s in out})
    if n != r['nbHits']: raise RuntimeError(f'day {start}: {n} of {r["nbHits"]} stories; try again')
    return out


def main(month, folder, *flags):
    f = Path(folder) / 'stories.json'; now = datetime.now(timezone.utc); check_ready(month, now)
    if f.exists() and '--again' not in flags: raise SystemExit(f'{f} is frozen; pass --again to replace it')
    a, b = month_range(month)
    with ThreadPoolExecutor(8) as ex: days = list(ex.map(fetch_day, range(a, b, DAY)))
    S = sorted({s['id']: s for d in days for s in d}.values(), key=lambda s: (-s['points'], s['id']))
    rows = ',\n'.join(json.dumps(s, ensure_ascii=False) for s in S)
    f.write_text(f'{{"month": "{month}", "counted_on": "{now:%Y-%m-%d}", "stories": [\n{rows}\n]}}\n', 'utf8', newline='\n')
    print(len(S), 'stories,', sum(s['points'] for s in S), 'points,', sum(s['comments'] for s in S), 'comments')


if __name__ == '__main__': main(*sys.argv[1:])

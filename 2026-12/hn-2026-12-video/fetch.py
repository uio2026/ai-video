"""python fetch.py : every Hacker News story of December 2026 (UTC) with 50 points or more, frozen in stories.json. Usernames are not kept.

It uses the reader of tools/hn-weather, but does not wait until January: this film says that it counted on 31 December, before the month was over.
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[1] / 'tools/hn-weather'))
from fetch import DAY, fetch_day, month_range

if __name__ == '__main__':
    f = HERE / 'stories.json'; a, b = month_range('2026-12'); now = datetime.now(timezone.utc)
    if f.exists() and '--again' not in sys.argv: raise SystemExit('stories.json is frozen; pass --again to replace it')
    with ThreadPoolExecutor(6) as ex: days = list(ex.map(fetch_day, range(a, b, DAY)))
    S = sorted({s['id']: s for d in days for s in d}.values(), key=lambda s: (-s['points'], s['id']))
    rows = ',\n'.join(json.dumps(s, ensure_ascii=False) for s in S)
    f.write_text(f'{{"month": "2026-12", "counted_at": "{now:%Y-%m-%d %H:%M} UTC", "stories": [\n{rows}\n]}}\n', 'utf8', newline='\n')
    print(len(S), 'stories,', sum(s['points'] for s in S), 'points,', sum(s['comments'] for s in S), 'comments;', sum(s['points'] >= 200 for s in S), 'with 200 or more')

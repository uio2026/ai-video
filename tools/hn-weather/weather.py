"""The weather rules, the same every month: regions of the map, what counts as a storm, where each story stands."""
import json, math, sys
from dataclasses import dataclass
from pathlib import Path
from steps import need
SHOWN = 200                                                                       # points a story needs to be on the map
LIMITS = ((.30, 'calm'), (.75, 'breeze'), (1.0, 'wind'), (1.5, 'storm'))          # comments per point; above: hurricane

# centre is (x, z) in map units: x to the east, z to the south
REGIONS = {
    'anthropic': dict(en='Anthropic', zh='Anthropic', centre=(-3.0, -5.2), radius=2.5),
    'labs':      dict(en='The other labs', zh='其他实验室', centre=(3.4, -5.6), radius=2.5),
    'chips':     dict(en='Nvidia and the chips', zh='英伟达与芯片', centre=(-9.6, -3.6), radius=2.6),
    'open':      dict(en='Open models', zh='开放模型', centre=(9.4, -4.4), radius=2.0),
    'science':   dict(en='Mathematics and science', zh='数学与科学', centre=(0.2, .4), radius=2.8),
    'security':  dict(en='Security and outages', zh='安全与宕机', centre=(-6.6, 2.6), radius=3.0),
    'platforms': dict(en='Your devices', zh='你的设备', centre=(7.0, 1.6), radius=2.9),
    'people':    dict(en='People', zh='人', centre=(12.6, 4.6), radius=2.8),
    'makers':    dict(en='Things people made', zh='人们做的东西', centre=(1.4, 7.0), radius=3.4),
    'elsewhere': dict(en='Elsewhere', zh='其他地区', centre=(-12.6, 6.6), radius=2.0),
}


@dataclass(frozen=True)
class Peak:
    id: str; title: str; region: str; x: float; z: float; height: float; ratio: float; kind: str


def kind(points, comments): return next((k for lim, k in LIMITS if comments / points < lim), 'hurricane')


def read(edition):
    need(edition, 'stories.json', 'regions.json'); e = Path(edition); S = [s for s in json.loads((e / 'stories.json').read_text('utf8'))['stories'] if s['points'] >= SHOWN]
    where = json.loads((e / 'regions.json').read_text('utf8'))
    lost = [s['id'] for s in S if s['id'] not in where]; odd = sorted({r for r in where.values() if r not in REGIONS})
    if lost: raise ValueError(f'{len(lost)} stories without a region: {" ".join(lost)}')
    if odd: raise ValueError(f'unknown regions: {" ".join(odd)}')
    return [(s, where[s['id']]) for s in S]


def load(edition):
    """Every story on the map. In each region the highest stands in the middle and the rest wind outwards."""
    rows = read(edition); out = []
    for r, g in REGIONS.items():
        mine = sorted((s for s, w in rows if w == r), key=lambda s: (-s['points'], s['id']))
        for i, s in enumerate(mine):
            d = g['radius'] * .94 * math.sqrt(i / max(len(mine), 12)); a = i * math.pi * (3 - math.sqrt(5)); q = s['comments'] / s['points']
            out.append(Peak(s['id'], s['title'], r, g['centre'][0] + d * math.cos(a), g['centre'][1] + d * math.sin(a), math.sqrt(s['points'] / 4000), q, kind(s['points'], s['comments'])))
    return out


def summarise(edition):
    """Totals by region, written to summary.json so that the next month can compare."""
    rows = read(edition); add = lambda r, k: sum(s[k] for s, w in rows if w == r)
    out = {r: dict(stories=sum(w == r for _, w in rows), points=add(r, 'points'), comments=add(r, 'comments')) for r in REGIONS}
    data = json.loads((Path(edition) / 'stories.json').read_text('utf8'))
    whole = dict(stories=len(data['stories']), points=sum(s['points'] for s in data['stories']), comments=sum(s['comments'] for s in data['stories']))
    (Path(edition) / 'summary.json').write_text(json.dumps(dict(month=data['month'], counted_on=data['counted_on'], all=whole, regions=out), indent=1) + '\n', 'utf8', newline='\n')
    return out


if __name__ == '__main__':
    for r, s in summarise(sys.argv[1]).items(): print(f"{r:10}{s['stories']:5}{s['points']:8}{s['comments']:8}  {kind(max(s['points'], 1), s['comments'])}")

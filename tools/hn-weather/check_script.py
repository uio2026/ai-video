"""Check an edition's script: caption breaks, facts behind every number, unique shots.

python tools/hn-weather/check_script.py 2026-12/hn-2026-11-video
"""
import json, re, sys
from pathlib import Path
from steps import need, script

LONG = 75, 36                                             # the widest caption: English letters, Chinese characters
STATUS = ('confirmed', 'alleged', 'open')


def wide(text): return sum(1 if ord(c) > 0x2E7F else .5 for c in text)            # in Chinese characters; a Latin letter is half of one


def check(shots, facts):
    """Return the problems found, an empty list when the script is good."""
    out, seen, known = [], set(), {f['id'] for f in facts}
    for f in facts:
        if f['status'] not in STATUS: out.append(f"fact {f['id']}: unknown status {f['status']}")
        if not f['source'].startswith('http'): out.append(f"fact {f['id']}: no source")
    for shot, _, lines, _ in shots:
        if shot in seen: out.append(f'shot {shot} appears twice')
        seen.add(shot)
        for en, zh, _, ids in lines:
            where = f'{shot}: "{en[:40]}"'
            if en.count(' | ') != zh.count(' | '): out.append(f'{where}: caption breaks differ')
            out += [f'{where}: unknown fact {i}' for i in ids if i not in known]
            out += [f'{where}: caption too long: {p}' for text, size, lim in ((en, len, LONG[0]), (zh, wide, LONG[1])) for p in text.split(' | ') if size(p) > lim]
            if re.search(r'\d', en) and not ids: out.append(f'{where}: a number needs a fact')
    return out


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    need(folder, 'facts.json'); shots = script(folder)['SHOTS']
    facts = json.loads((folder / 'facts.json').read_text(encoding='utf8'))
    found = check(shots, facts)
    lines = [l for s in shots for l in s[2]]
    unused = {f['id'] for f in facts} - {i for l in lines for i in l[3]}
    if unused: found.append(f'facts never used: {sorted(unused)}')
    print('\n'.join(found))
    print(f"{len(found)} problems; {len(lines)} lines, {sum(len(l[0].replace('|', ' ').split()) for l in lines)} English words, "
          f"longest caption {max(len(p) for l in lines for p in l[0].split(' | '))} letters")
    sys.exit(bool(found))

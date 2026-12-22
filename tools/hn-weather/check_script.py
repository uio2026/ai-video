"""Check an edition's script: caption breaks, facts behind every number, unique shots.

python tools/hn-weather/check_script.py hn-2026-11-video
"""
import json, re, runpy, sys
from pathlib import Path

STATUS = ('confirmed', 'alleged', 'open')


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
            if re.search(r'\d', en) and not ids: out.append(f'{where}: a number needs a fact')
    return out


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    script = runpy.run_path(str(folder / 'script.py'))
    facts = json.loads((folder / 'facts.json').read_text(encoding='utf8'))
    found = check(script['SHOTS'], facts)
    lines = [l for s in script['SHOTS'] for l in s[2]]
    unused = {f['id'] for f in facts} - {i for l in lines for i in l[3]}
    if unused: found.append(f'facts never used: {sorted(unused)}')
    print('\n'.join(found))
    print(f"{len(found)} problems; {len(lines)} lines, {sum(len(l[0].replace('|', ' ').split()) for l in lines)} English words, "
          f"longest caption {max(len(p) for l in lines for p in l[0].split(' | '))} letters")
    sys.exit(bool(found))

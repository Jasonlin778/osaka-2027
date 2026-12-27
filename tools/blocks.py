"""List every plan block that shows 2+ shop cards (grouped the way index.html's rich() groups them), with coordinates,
to check that shops in one block are in walking order.

  python tools/blocks.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fs import list_docs

P = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'places.json'), encoding='utf-8'))
plan = [{'id': k, **f} for k, (f, _) in list_docs('plan').items()]
byKey = sorted([(k.lower(), p) for p in P['places'] for k in (p.get('k') or [p['n']])], key=lambda x: -len(x[0]))
SENT = re.compile(r'[，。→；：]|約 ?\d|\d ?分')
def placeAt(t):
    l = t.lstrip().lower(); return next((p for k, p in byKey if l.startswith(k)), None)
def splitTop(t):
    out, dd = [''], 0
    for c in t:
        if c in '（(': dd += 1
        if c in '）)': dd -= 1
        if c == '、' and dd <= 0: out.append('')
        else: out[-1] += c
    return [x.strip() for x in out if x.strip()]
def asPlace(t):
    p = placeAt(t)
    if not p: return None
    m = re.match(r'^(.+?)\s*[（(](.*)[）)]\s*$', t)
    return None if SENT.search(m.group(1) if m else t) else p
def groups(note):
    G = []
    for raw in str(note or '').split('\n'):
        line = re.sub(r'^\s*[-•・]\s*', '', raw).strip()
        if not line: continue
        m = re.match(r'^([^：（(]{1,16})：\s*(.+)$', line)
        segs = splitTop(m.group(2) if m else line); ps = [asPlace(s) for s in segs]
        if ps and all(ps): G.append((m.group(1) if m else '', ps))
    return G
plan.sort(key=lambda b: (int(b.get('day', 9)), b.get('time', ''), bool(b.get('rain'))))
for b in plan:
    G = groups(b.get('note'))
    if len([p for lab, ps in G if '跳過' not in lab for p in ps]) < 2: continue
    print(f"== {b['id']} day{b.get('day')} {b.get('time')} {b.get('title')} {'RAIN' if b.get('rain') else ''}")
    for lab, ps in G:
        for p in ps: print(f"   [{lab or '-'}] {p['id']} {p['n']} {p.get('ll')}")

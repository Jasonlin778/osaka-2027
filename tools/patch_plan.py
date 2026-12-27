"""Edit the live itinerary (Firestore plan collection) from a JSON spec. Dry run by default; add --write to apply.

  python tools/patch_plan.py spec.json [--write]

spec.json: {"set": {"p304": {"time": "13:30", "note": "..."}},   change only the named fields
            "new": {"p316": {"day": 3, "time": "12:00", "title": "...", "note": "..."}},   ids must not exist yet
            "del": ["p999"]}
Existing documents are written only if nobody changed them since this script read them (updateTime precondition),
so an edit made on a phone in the meantime is never overwritten. Plan changes need no deploy: both phones update live."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fs import list_docs, call

spec = json.load(open(sys.argv[1], encoding='utf-8')); write = '--write' in sys.argv
L = list_docs('plan'); S, N, X = spec.get('set', {}), spec.get('new', {}), spec.get('del', [])
bad = [k for k in S if k not in L] + [k for k in N if k in L] + [k for k in X if k not in L]
if bad: sys.exit('ids do not match the live plan: %s' % bad)
for k, v in S.items(): print('SET', k, L[k][0].get('title'), {f: (L[k][0].get(f), x) for f, x in v.items()})
for k, v in N.items(): print('NEW', k, v.get('day'), v.get('time'), v.get('title'))
for k in X: print('DEL', k, L[k][0].get('title'))
if not write: sys.exit(0)
for k, v in S.items(): call('PATCH', 'plan/' + k, v, ('currentDocument.updateTime', L[k][1]))
for k, v in N.items(): call('PATCH', 'plan/' + k, v, ('currentDocument.exists', 'false'))
for k in X: call('DELETE', 'plan/' + k, None, ('currentDocument.updateTime', L[k][1]))
L2 = list_docs('plan')
miss = [k for k, v in S.items() if any(L2[k][0].get(f) != x for f, x in v.items())] + [k for k in N if k not in L2] + [k for k in X if k in L2]
print('done; docs', len(L2), 'mismatch:', miss)

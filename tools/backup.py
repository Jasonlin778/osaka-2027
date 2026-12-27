"""Save every collection of the trip to backup/<date-time>/<collection>.json (backup/ is git-ignored: the repo is public,
and notes or expenses should not be published). Costs one read per document."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fs import COLLECTIONS, list_docs, get, ROOT, KEY

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backup', datetime.datetime.now().strftime('%Y%m%d-%H%M'))
os.makedirs(out, exist_ok=True)
for col in COLLECTIONS:
    docs = {k: f for k, (f, _) in list_docs(col).items()}
    json.dump(docs, open(os.path.join(out, col + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(col, len(docs))
try:
    from _fs import un
    fx = get(ROOT + 'settings/fx?key=' + KEY)
    json.dump({k: un(v) for k, v in fx.get('fields', {}).items()}, open(os.path.join(out, 'settings-fx.json'), 'w', encoding='utf-8'))
except Exception as e: print('settings/fx', e)
print('saved to', out)

"""Print the live itinerary for some days, in time order. Day index: 0 = 1/15 (Fri) ... 6 = 1/21 (Thu).

  python tools/dump_day.py 3        one day
  python tools/dump_day.py 0,1,2    several days
  python tools/dump_day.py all"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fs import list_docs

docs = [(k, f) for k, (f, _) in list_docs('plan').items()]
days = range(7) if sys.argv[1] == 'all' else [int(a) for a in sys.argv[1].split(',')]
for i, f in sorted(docs, key=lambda t: (int(t[1].get('day', 0)), t[1].get('time', ''), bool(t[1].get('rain')), t[0])):
    if int(f.get('day', -1)) not in days: continue
    flags = ' '.join(x for x in [('rain' if f.get('rain') else ''), ('alt=' + f['alt'] if f.get('alt') else ''),
                                 ('todo=' + f['todo'] + (' done' if f.get('done') else '') + (' by ' + f['doneBy'] if f.get('doneBy') else '') if f.get('todo') else ''),
                                 ('wait=' + f['wait'] if f.get('wait') else ''), ('doneAs=' + f['doneAs'] if f.get('doneAs') else '')] if x)
    print('==', i, 'day', f.get('day'), f.get('time'), f.get('title'), flags)
    print(f.get('note', ''))

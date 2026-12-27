"""Shared Firestore REST helpers for the tools. The trip lives under trips/<TRIP>/osaka/2027/ in project balitrip-76a21.
The API key and path are already public in index.html; the database has no login (see AGENTS.md, 安全性)."""
import json, sys, time, urllib.error, urllib.parse, urllib.request

KEY = 'AIzaSyBKJhVGKgG-Ez1tJWHhWQyrhZ-g0xrNPQI'
ROOT = 'https://firestore.googleapis.com/v1/projects/balitrip-76a21/databases/(default)/documents/trips/cGl2p9kEOPclhXLuosuXEFb5/osaka/2027/'
COLLECTIONS = ['plan', 'ideas', 'notes', 'expenses', 'packing']

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

def un(v):
    """Firestore typed value -> Python value."""
    k, x = next(iter(v.items()))
    if k == 'integerValue': return int(x)
    if k == 'doubleValue': return float(x)
    if k == 'nullValue': return None
    if k == 'mapValue': return {a: un(b) for a, b in x.get('fields', {}).items()}
    if k == 'arrayValue': return [un(b) for b in x.get('values', [])]
    return x

def enc(v):
    """Python value -> Firestore typed value (bool, int, float, str, list, dict, None)."""
    if v is None: return {'nullValue': None}
    if isinstance(v, bool): return {'booleanValue': v}
    if isinstance(v, int): return {'integerValue': str(v)}
    if isinstance(v, float): return {'doubleValue': v}
    if isinstance(v, list): return {'arrayValue': {'values': [enc(x) for x in v]}}
    if isinstance(v, dict): return {'mapValue': {'fields': {a: enc(b) for a, b in v.items()}}}
    return {'stringValue': v}

def get(url):
    try: return json.load(urllib.request.urlopen(url))
    except urllib.error.HTTPError as e:
        if e.code == 429: sys.exit('Firestore 今天的免費讀取額度用完了（429 Quota exceeded），台灣時間 16:00 左右重置後再試')
        raise

def list_docs(col):
    """Every document in one collection: {id: (fields, updateTime)}. One read per document, so keep calls few:
    the free plan allows 50,000 reads a day for the whole app."""
    out, token = {}, ''
    while True:
        d = get(ROOT + col + '?pageSize=300&key=' + KEY + ('&pageToken=' + urllib.parse.quote(token) if token else ''))
        for x in d.get('documents', []):
            out[x['name'].rsplit('/', 1)[1]] = ({k: un(v) for k, v in x.get('fields', {}).items()}, x['updateTime'])
        token = d.get('nextPageToken')
        if not token: return out

def call(method, path, fields=None, pre=None):
    """PATCH (with an update mask of the given fields) or DELETE one document, with an optional precondition pair."""
    q = [('key', KEY)] + ([pre] if pre else []) + ([('updateMask.fieldPaths', f) for f in fields] if fields is not None else [])
    body = json.dumps({'fields': {a: enc(b) for a, b in fields.items()}}).encode() if fields is not None else None
    req = urllib.request.Request(ROOT + path + '?' + urllib.parse.urlencode(q), data=body, method=method, headers={'Content-Type': 'application/json'})
    urllib.request.urlopen(req).read(); time.sleep(.12)

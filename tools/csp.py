"""index.html carries a Content-Security-Policy whose script-src lists the sha256 of each inline <script>.
Any edit inside an inline script (even the ?v= version bump) changes its hash; a stale hash blocks that script and the app goes blank.

  python tools/csp.py          rewrite the meta tag with fresh hashes
  python tools/csp.py --check  exit 1 if the hashes are stale

Hashes are over LF text, which is what git stores and GitHub Pages serves (see .gitattributes)."""
import base64, hashlib, os, re, sys

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html')
POLICY = ("default-src 'self' https: data: blob: wss:; script-src 'self' {hashes} https://www.gstatic.com https://cdnjs.cloudflare.com; "
          "object-src 'none'; base-uri 'none'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; img-src 'self' data: blob: https:")
TAG = re.compile(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">')

def build(s):
    bodies = re.findall(r'<script>(.*?)</script>', s, re.S)
    hs = ' '.join("'sha256-%s'" % base64.b64encode(hashlib.sha256(b.encode('utf-8')).digest()).decode() for b in bodies)
    return len(bodies), '<meta http-equiv="Content-Security-Policy" content="%s">' % POLICY.format(hashes=hs)

def main():
    s = open(F, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    n, tag = build(s); m = TAG.search(s)
    if '--check' in sys.argv:
        ok = bool(m) and m.group(0) == tag
        print('CSP hashes', 'OK' if ok else 'STALE: run python tools/csp.py'); sys.exit(0 if ok else 1)
    s = TAG.sub(lambda _: tag, s, count=1) if m else s.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + tag, 1)
    open(F, 'w', encoding='utf-8', newline='\n').write(s)
    print(n, 'inline scripts hashed')

if __name__ == '__main__': main()

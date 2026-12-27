"""Wait until GitHub Pages serves the given version (usually 30 s to 2 min after a push).

  python tools/wait_live.py 20261228-2"""
import re, sys, time, urllib.request
want = sys.argv[1]
for i in range(40):
    try:
        s = urllib.request.urlopen('https://jasonlin778.github.io/osaka-2027/sw.js?t=%d' % time.time(), timeout=20).read().decode()
        v = re.search(r"osaka-(\d{8}-\d+)", s).group(1)
        if v == want: print('live', v); sys.exit(0)
    except Exception as e: v = str(e)
    time.sleep(15)
print('still not live after 10 min; last seen', v); sys.exit(1)

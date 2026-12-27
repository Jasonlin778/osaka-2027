"""Prepare a deploy of index.html / sw.js / places.json changes: bump the version, refresh the CSP hashes, run checks.

  python tools/release.py

The version string is YYYYMMDD-N: `const V = 'osaka-…'` in sw.js (the offline cache name; a new one makes phones
fetch the new files) and `?v=…` four times in index.html. After this: git add, commit, push to main, then
python tools/wait_live.py <version> and open the live site to check it."""
import datetime, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX, SW = os.path.join(ROOT, 'index.html'), os.path.join(ROOT, 'sw.js')
read = lambda f: open(f, encoding='utf-8', newline='').read().replace('\r\n', '\n')
write = lambda f, s: open(f, 'w', encoding='utf-8', newline='\n').write(s)

sw, idx = read(SW), read(IDX)
old = re.search(r"const V = 'osaka-(\d{8}-\d+)'", sw).group(1)
today = datetime.date.today().strftime('%Y%m%d'); d, n = old.split('-')
new = f"{today}-{int(n) + 1 if d == today else 1}"
assert idx.count(old) == 4, f'expected the old version {old} 4 times in index.html, found {idx.count(old)}'
write(SW, sw.replace(f"osaka-{old}'", f"osaka-{new}'")); write(IDX, idx.replace(f'v={old}', f'v={new}'))
csp.main()
problems = []
if read(IDX).count('v=' + new) != 4: problems.append('index.html does not have ?v=%s four times' % new)
if subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'csp.py'), '--check'], capture_output=True).returncode: problems.append('CSP hashes stale')
node = shutil.which('node')
if node:
    js = "const s=require('fs').readFileSync(process.argv[1],'utf8');let m,i=0,bad=0;const re=/<script>([\\s\\S]*?)<\\/script>/g;while((m=re.exec(s))){i++;try{new Function(m[1])}catch(e){bad=1;console.log('script '+i+': '+e.message)}}process.exit(bad)"
    r = subprocess.run([node, '-e', js, IDX], capture_output=True, text=True)
    if r.returncode: problems.append('inline script syntax error: ' + r.stdout.strip())
else: print('(node not found: skipped the inline-script syntax check)')
try: import json; json.load(open(os.path.join(ROOT, 'places.json'), encoding='utf-8'))
except Exception as e: problems.append('places.json is not valid JSON: %s' % e)
if problems: print('NOT READY:\n  ' + '\n  '.join(problems)); sys.exit(1)
print(f'version {old} -> {new}; checks passed. Next: commit, push, then python tools/wait_live.py {new}')

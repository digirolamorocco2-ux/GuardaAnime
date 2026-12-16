"""Static checks for Play92 (run after install.py on the same release root)."""
from pathlib import Path
import re, subprocess, sys, tomllib

root = Path(sys.argv[1]); pub = root / 'public'
old = pub / 'spazio27/front-4925fe19d308d1.js'
assert old.is_file(), 'old immutable bundle must remain for cached pages'
new = [p for p in (pub / 'spazio27').glob('front-*.js') if p.name != old.name and 'schedule92' in p.read_text()]
assert len(new) == 1, new
n = new[0].read_text()
assert 'requestAnimationFrame(()=>{bounds92=0;bounds()})' in n and n.count('new MutationObserver(schedule92)') == 1
assert n.replace(' ', '').count('bounds();') >= 1, 'initial bounds() call kept'
html = [p for p in pub.rglob('*.html') if 'front-4925fe19d308d1.js' in p.read_text()]
assert not html, f'stale references: {html[:3]}'
assert f'/spazio27/{new[0].name}\n  Cache-Control: public, max-age=31536000, immutable' in (pub / '_headers').read_text()
e = (root / 'play73-entry.mjs').read_text()
assert 'export { FilmRoom };' in e and e.count('export default') == 1 and 'cache92(editorial(' in e
for cmd in (['node', '--check', str(new[0])], ['node', '--check', str(root / 'play73-entry.mjs')]):
    subprocess.run(cmd, check=True)
c = tomllib.loads((root / 'wrangler.toml').read_text())
assert c['main'] == 'play73-entry.mjs' and c['migrations'] == [{'tag': 'ga-film-room-1', 'new_sqlite_classes': ['FilmRoom']}]
print('PASS Play92 static: new hashed bundle referenced, old kept, entry exports intact, config and Durable Object unchanged')

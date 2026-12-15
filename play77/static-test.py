from pathlib import Path
import json,re,sys
root=Path(sys.argv[1]);local=root/'local-video'
manifest=json.loads((local/'manifest.json').read_text())
players=0;tracks=0;tracked=0
for d in manifest:
 p=local/(('index' if d['slug']=='morevna-3' else d['slug'])+'.html')
 s=p.read_text()
 assert s.count('data-play77-player="true"')==1 and s.count('/play77/player.js')==1,p
 assert s.count('/play77/player.css')==1 and './controls.js?v=77' in s,p
 video=re.search(r'<video[^>]+>',s).group()
 assert 'controls' in video and 'playsinline' in video and d['slug'] in video,p
 assert 'id="crediti-play"' in s
 n=len(re.findall(r'<track\b',s));tracks+=n;tracked+=bool(n);players+=1
assert players==21 and tracked==6 and tracks==31,(players,tracked,tracks)
control=(local/'controls.js').read_text()
assert "document.addEventListener('keydown'" not in control
assert control.count('play77 scoped shortcuts')==2
for p in (root/'index.html',root/'anime/index.html',local/'catalogo.html'):
 assert '/play77/player.js' not in p.read_text(),p
print(f'PASS M77 static: {players} local players, {tracks} existing tracks in {tracked} titles; native controls and credits intact')

"""Use a supplied Commons original for offline integrity and cinema checks.
Run python tests/film_fabbri.py /path/to/Les_Forgerons.webm [/path/to/chromium].
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'rc27'))
import films

source = Path(sys.argv[1])
data = source.read_bytes()
digest = hashlib.sha256(data).hexdigest()
catalog = json.loads((root / 'film/catalog.json').read_text())
movie = next(f for f in catalog if f['title'] == 'I fabbri')
assert digest == movie['sha256'] and len(data) == movie['bytes']
assert films.APPROVED[digest] == movie['file']
assert movie['revision'] == 1000682471
probe = json.loads(subprocess.check_output([
    'ffprobe', '-v', 'error', '-of', 'json', '-show_entries',
    'stream=codec_type,width,height:format=duration', str(source)]))
assert probe['streams'] == [dict(codec_type='video', width=1440, height=1080)]
duration = float(probe['format']['duration'])
assert round(duration) == movie['sec']
last = 3.8
for start, stop, label in movie['scenes']:
    assert last <= start < stop < duration and label.strip()
    last = stop
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(source),'-f','null','-'],check=True)

def build(payload):
    def offline(cmd, **kwargs):
        assert cmd[-1] == movie['video']
        return subprocess.CompletedProcess(cmd, 0, stdout=payload)
    with tempfile.TemporaryDirectory() as work:
        src = Path(work) / 'source'
        src.mkdir()
        (src / 'catalog.json').write_text(json.dumps([movie]))
        target = Path(work) / 'public'
        with patch.object(films.subprocess,'run',offline):
            films.install(src,target)
        rows = json.loads((target/'film/catalog.json').read_text())
        if payload == data:
            assert (target / rows[0]['local'][1:]).read_bytes() == data
        else:
            assert 'local' not in rows[0] and not list(target.rglob('*.webm'))
        return rows[0]
build(data[:-1] + bytes([data[-1]^1]))
record = build(data)
def serve(route):
    url = urlparse(route.request.url)
    assert url.hostname == 'test.invalid'
    if url.path == '/film/catalog.json':
        route.fulfill(json=[record])
    elif url.path == record['local']:
        route.fulfill(body=data,content_type='video/webm')
    elif url.path == '/film/':
        route.fulfill(path=root/'film/index.html',content_type='text/html; charset=utf-8')
    elif url.path in ['/film/'+f for f in ('film.css','film.js','guida.js','sala.js','regia.js')]:
        route.fulfill(path=root/url.path[1:])
    else:
        route.fulfill(status=204)
with sync_playwright() as pw:
    b = pw.chromium.launch(**({'executable_path':sys.argv[2]} if len(sys.argv)>2 else {}))
    for w,h in [(320,640),(393,851),(851,393),(1366,800)]:
        p = b.new_page(viewport=dict(width=w,height=h),is_mobile=w<950,has_touch=w<950)
        errors = []
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(7000)
        p.route('**/*',serve)
        p.goto('https://test.invalid/film/')
        p.wait_for_selector('#grid .card')
        assert p.locator('#archivio[open]').count()==0
        for term in ['fabbri 1895','Lumiere fabbri','vapore','Forgerons']:
            p.fill('#query',term)
            assert p.locator('#grid .card').count()==1
        p.click('#grid .card')
        p.wait_for_function('document.querySelector("video").currentTime>0')
        p.click('#drCC')
        p.wait_for_function("document.querySelector('video').textTracks[0].mode==='showing'")
        assert p.evaluate("""() => {
          const v=document.querySelector('video'),cues=[...v.textTracks[0].cues];
          return v.controls && cues.length===7 && cues.every(c=>c.line===14 && !c.snapToLines)
            && document.documentElement.scrollWidth<=innerWidth &&
            v.getBoundingClientRect().right<=innerWidth;
        }""")
        p.click('#drForward')
        p.wait_for_function("document.querySelector('video').currentTime>=10")
        p.evaluate("document.querySelector('video').currentTime=47.5")
        p.get_by_role('button',name='Vapore',exact=True).click()
        assert '1 su 1' in p.inner_text('.challenge') and not errors, errors
        print(w,h,'OK')
        p.close()
    b.close()

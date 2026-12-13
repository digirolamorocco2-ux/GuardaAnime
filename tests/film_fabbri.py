"""Use a supplied Commons original for offline integrity and cinema checks.
Run with Lancement d’un navire, the verified 480p Cologne VP9, Repas_en_famille.webm, Les_Forgerons.webm or Barque_sortant_du_port.webm as argv[1], then the Chromium path and optionally a single viewport width.
"""
import hashlib
import threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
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
movie = next(f for f in catalog if f['sha256']==digest)
cases = {
    'Il varo di una nave': (1002979532,(472,360),'Vita%20quotidiana','varo',['varo nave','Seyne','impalcature','navire'],'La Seyne-sur-Mer','Le impalcature del cantiere'),
    'Colonia vista dal Reno': (1129980799,(640,480),'Viaggi','Colonia',['Colonia Reno','Girel','increspa','Cologne'],'Colonia','Un lungo ponte'),
    'Pranzo in famiglia': (1112895300,(472,360),'Famiglia','Pranzo',['Koehler Lione','tovaglia','bicchiere','Repas'],'Lione','Una tovaglia chiara'),
    'La barca esce dal porto': (1081155777,(476,360),'Viaggi','barca',['barca porto','Ciotat Lumiere','onde','Barque'],'La Ciotat','Dal molo'),
    'I fabbri': (1000682471,(1440,1080),'Vita%20quotidiana','fabbri',['fabbri 1895','Lumiere fabbri','vapore'],None,'Vapore'),
}
revision,(width,height),genre,term,terms,place,answer = cases[movie['title']]
assert len(data)==movie.get('playbackBytes',movie['bytes'])
assert films.APPROVED[digest]==movie['file']
assert movie['revision']==revision
probe = json.loads(subprocess.check_output([
    'ffprobe', '-v', 'error', '-of', 'json', '-show_entries',
    'stream=codec_type,width,height:format=duration', str(source)]))
assert probe['streams'] == [dict(codec_type='video', width=width, height=height)]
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
# Keep the fixture, including media seeking, entirely on loopback.
html=(root/'film/index.html').read_text().replace('</head>', '<script defer src="/film/accesso.js"></script><link rel="stylesheet" href="/film/accesso.css"></head>')
files={
    '/film/': ('text/html; charset=utf-8',html.encode()),
    '/film/catalog.json': ('application/json',json.dumps([record]).encode()),
    record['local']: ('video/webm',data),
}
for name in ('film.css','film.js','guida.js','sala.js','regia.js','accesso.js','accesso.css'):
    files['/film/'+name]=('text/css' if name.endswith('.css') else 'text/javascript',(root/'film'/name).read_bytes())

class Media(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        path=urlparse(self.path).path
        if path not in files:
            self.send_error(404)
            return
        kind,body=files[path]
        self.send_response(200)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Content-Security-Policy',"connect-src 'self'; script-src 'self'; script-src-attr 'none'")
        self.end_headers()
        try:self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError):pass

httpd=ThreadingHTTPServer(('127.0.0.1',0),Media)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(httpd.server_port)

def wait_until(page,expression):
    import time
    end=time.monotonic()+25
    while time.monotonic()<end:
        if page.evaluate(expression):return
        time.sleep(0.06)
    raise AssertionError(expression)

with sync_playwright() as pw:
    sizes=[(320,640),(393,851),(851,393),(1366,800)]
    if len(sys.argv)>3:
        sizes=[size for size in sizes if size[0]==int(sys.argv[3])]
        assert sizes, 'Unknown viewport width'
    for w,h in sizes:
        # Isolate media pipelines between viewport tests.
        b = pw.chromium.launch(args=['--disable-gpu','--disable-dev-shm-usage','--num-raster-threads=1','--disable-gpu-compositing','--disable-software-rasterizer'],**({'executable_path':sys.argv[2]} if len(sys.argv)>2 else {}))
        p = b.new_page(viewport=dict(width=w,height=h),is_mobile=w<950,has_touch=w<950)
        errors = []
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.set_default_timeout(25000)
        params=f'genere={genre}&titolo={term}'
        p.goto(origin+'/film/?'+params+'&ordine=recenti#count')
        p.wait_for_selector('#grid .card')
        assert p.locator('#archivio[open]').count()==0
        p.click('#reset')
        assert p.url==origin+'/film/#count'
        for question,expected in [('0:30',movie['sec']<=30),('1:30',True),('un minuto e mezzo',True),('0 minuti e 25 secondi',False)]:
            p.fill('#askGuide',question)
            p.click('#askForm button')
            assert p.is_visible('#guideResults button')==expected,question
        p.click('.drTerms')
        assert p.is_visible('#drRights')
        p.click('.drDismiss')
        p.click('.drOpen')
        p.check('#drResume')
        p.click('.drSave')
        p.click('.drDismiss')
        p.click('#sceneFilter')
        assert p.get_attribute('#sceneFilter','aria-pressed')=='true'
        for term in terms:
            p.fill('#query',term)
            assert p.locator('#grid .card').count()==1
        p.click('#grid .card')
        wait_until(p,'document.querySelector("video").currentTime>0')
        p.click('#drKeys summary')
        assert p.is_visible('#drKeys kbd')
        up=p.get_by_role('button',name='Più così')
        up.click()
        assert up.get_attribute('aria-pressed')=='true'
        up.click()
        assert up.get_attribute('aria-pressed')=='false'
        p.keyboard.press('c')
        wait_until(p,"document.querySelector('video').textTracks[0].mode==='showing'")
        p.keyboard.press('c')
        p.click('#drCC')
        wait_until(p,"document.querySelector('video').textTracks[0].mode==='showing'")
        assert p.evaluate("""() => {
          const v=document.querySelector('video'),cues=[...v.textTracks[0].cues];
          return v.controls && cues.length===7 && cues.every(c=>c.line===14 && !c.snapToLines)
            && document.documentElement.scrollWidth<=innerWidth &&
            v.getBoundingClientRect().right<=innerWidth;
        }""")
        p.click('#drForward')
        wait_until(p,"document.querySelector('video').currentTime>=10")
        wait_until(p,"document.querySelector('#continueFilm').textContent.includes('0:1')")
        p.click('#close')
        p.reload()
        p.click('#continueFilm')
        wait_until(p,"document.querySelector('video').currentTime>=10")
        p.click('#close')
        p.click('.drOpen')
        p.click('.drOff')
        p.click('.drDismiss')
        p.reload()
        p.wait_for_selector('#grid .card')
        assert not p.is_visible('#continueFilm')
        if place:
            p.click('#world summary')
            p.click('#cities button')
            p.click('.discover summary')
            assert p.locator('.discover a').count()==3
            assert place in p.inner_text('.discover')
        else:
            p.click('#grid .card')
        wait_until(p,'document.querySelector("video").currentTime>0')
        p.evaluate("document.querySelector('video').pause()")
        p.click('#sceneIndex summary')
        assert p.locator('#sceneIndex button').count()==len(movie['scenes'])
        p.locator('#sceneIndex button').nth(2).click()
        p.wait_for_selector('#sceneIndex button[aria-current=true]')
        assert p.evaluate("v=>Math.abs(document.querySelector('video').currentTime-v)<0.2 && document.querySelector('video').paused",movie['scenes'][2][0])
        assert not p.locator('#detail input[type=range]:visible').count()
        p.evaluate("document.querySelector('video').play()")
        p.evaluate("v=>document.querySelector('video').drSeek(v)",duration-0.6)
        p.get_by_role('button',name=answer,exact=True).click()
        assert '1 su 1' in p.inner_text('.challenge') and not errors, errors
        print(w,h,'OK')
        p.close()
        b.close()

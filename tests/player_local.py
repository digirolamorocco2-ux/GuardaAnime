"""Offline smoke test of generated Spring markup, WebVTT and simulated TV pickers."""
import io, json, subprocess, sys, tempfile, wave
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'rc27'))
from player import improve

with tempfile.TemporaryDirectory() as tmp:
    local=Path(tmp)/'local-video'
    local.mkdir()
    (Path(tmp)/'index.html').touch()
    (local/'manifest.json').write_text(json.dumps([{'slug':'spring','title':'Spring','poster':'spring.webp','info':'7:44'}]+[{'slug':str(i)} for i in range(20)]))
    page=local/'spring.html'
    page.write_text('''<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="/studio20/studio.css" rel="stylesheet"></head><body class="local18">
    <main><h1 class="local-title">Spring</h1><p>Fantasy</p>
    <video data-slug="spring" controls src="/sample.wav" style="width:100%"></video>
    <p id="player-message" hidden></p><h2>Altri</h2><div class="rail19"><a aria-current="true">Spring</a></div>
    </main></body></html>''')
    subprocess.run([sys.executable,root/'rc21/apply.py',tmp],check=True)
    page.write_text(page.read_text().replace('cinema21.js"', 'cinema21.js?v=27"'))
    (local/'controls.js').write_text((root/'rc19/controls.js').read_text())
    improve(Path(tmp))
    html=page.read_text()
    assert 'cinema21.js?v=380' in html and 'video.js?v=380' in html
    html=html.split('<script')[0]+'</body></html>'
    controls=(local/'controls.js').read_text()
audio=io.BytesIO()
with wave.open(audio,'wb') as sound:
    sound.setparams((1,1,8000,0,'NONE','none'))
    sound.writeframes(bytes([128])*(464*8000))

def serve(route):
    path=route.request.url.split('test.invalid')[-1]
    if path=='/spring.html':route.fulfill(body=html,content_type='text/html; charset=utf-8')
    elif path=='/spring-it.vtt?v=381':route.fulfill(path=root/'rc21/tracks/spring-it.vtt',content_type='text/vtt')
    elif path=='/sample.wav':route.fulfill(body=audio.getvalue(),content_type='audio/wav')
    else:route.fulfill(body='',content_type='text/css')

with sync_playwright() as pw:
    browser=pw.chromium.launch(**({'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}))
    for w,h,kind in [(320,640,'remote'),(393,851,'airplay'),(851,393,'none'),(1366,800,'remote')]:
        p=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<950,has_touch=w<950)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.route('**/*',serve)
        p.set_default_timeout(4500)
        p.goto('https://test.invalid/spring.html')
        for path in ['rc19/style19.css','rc27/profile.css','film/accesso.css']:
            p.add_style_tag(path=root/path)
        p.evaluate("""kind=>{
          window.session27={valid:()=>true};window.calls=0;
          const v=document.querySelector('video');
          const remote=Object.assign(new EventTarget(),{state:'disconnected',prompt:async()=>{
            calls++;if(window.fail)throw new DOMException('',fail);
            remote.state='connected';remote.dispatchEvent(new Event('connect'))
          }});
          Object.defineProperty(v,'remote',{value:kind==='remote'?remote:null});
          if(kind==='airplay')v.webkitShowPlaybackTargetPicker=()=>calls++;
        }""",kind)
        p.add_script_tag(content=controls)
        p.add_script_tag(path=root/'rc21/cinema21.js')
        p.add_script_tag(path=root/'rc27/video.js')
        p.wait_for_function("document.querySelector('video').textTracks[0].cues?.length===15")
        assert p.evaluate('''() => Array.from(document.querySelector('video').textTracks[0].cues)
            .every(c => c.line===14 && !c.snapToLines && c.endTime>c.startTime)''')
        assert p.locator('video[controls]').count()==1
        assert p.locator('.timeTrack27,.seek19:visible,input[type=range]:visible').count()==0
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),w
        assert p.locator('.chapters21 button').count()==6
        p.select_option('#lang21','off')
        assert p.is_disabled('#size21')
        p.select_option('#lang21','it')
        p.select_option('#size21','xl')
        assert p.locator('video').get_attribute('data-text')=='xl'
        assert p.evaluate("document.querySelector('video').textTracks[0].mode")=='showing'
        assert p.evaluate('calls')==0
        cast=p.locator('.cast38')
        if kind=='remote':
            for name in ['NotAllowedError','NotFoundError']:
                p.evaluate('name=>window.fail=name',name)
                cast.click()
                assert cast.is_enabled()
                assert bool(p.inner_text('.cast38+output'))==(name=='NotFoundError')
            p.evaluate('window.fail=null')
            cast.click()
            assert cast.inner_text()=='Gestisci TV'
            p.evaluate("""()=>{const r=document.querySelector('video').remote;r.state='disconnected';r.dispatchEvent(new Event('disconnect'))}""")
            assert cast.inner_text()=='Trasmetti'
            p.evaluate("document.querySelector('video').src=URL.createObjectURL(new Blob())")
            cast.click()
            assert 'memoria' in p.inner_text('.cast38+output') and p.evaluate('calls')==3
        elif kind=='airplay':
            cast.click()
            assert p.evaluate('calls')==1
        else:assert not cast.count()
        assert not errors,errors
        print(w,h,kind,'OK')
        p.close()
    browser.close()

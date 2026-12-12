import os,subprocess,tempfile
fixture=tempfile.TemporaryDirectory()
clip=fixture.name+'/sample.webm'
subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=160x90:d=3','-c:v','libvpx-vp9',clip],check=True)
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import json,urllib.parse
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
s=ThreadingHTTPServer(('127.0.0.1',0),H)
Thread(target=s.serve_forever,daemon=True).start()
films=json.load(open('film/catalog.json'))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for n,w in [(4,360),(5,390),(12,1280)]:
  p=b.new_page(viewport={'width':w,'height':800})
  p.set_default_timeout(3000)
  p.on('pageerror',lambda e:print(e))
  data=[dict(title='File:'+f['file'],imageinfo=[dict(timestamp=(f['date'] if i<n else '2020-01-01T00:00')+':00Z',mime='video/webm',size=int(f['mb']*1048576),url='https://upload.wikimedia.org/wikipedia/commons/a/ab/'+urllib.parse.quote(f['file'].replace(' ','_')))]) for i,f in enumerate(films)]
  p.route('https://commons.wikimedia.org/**',lambda r:r.fulfill(json={'query':{'pages':data}}))
  p.route('https://upload.wikimedia.org/**',lambda r:r.fulfill(path=clip,content_type='video/webm'))
  p.goto('http://127.0.0.1:%s/film/'%s.server_port)
  p.wait_for_selector('.card')
  assert p.locator('.card').count()==12 and p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.fill('#query','melies')
  assert p.locator('.card').count()==1
  p.fill('#query','')
  p.click('#activate')
  p.wait_for_function("document.querySelector('#info').innerText.startsWith('"+str(n)+" copie')")
  p.locator('.card').first.click()
  p.wait_for_function("document.querySelector('video').currentTime>0")
  assert p.locator('#outside').is_visible()==(n>=5)
  p.keyboard.press('Escape')
  if n<12:
   p.locator('.card').last.click()
   p.click('#verify')
   p.wait_for_function("document.querySelector('#status').innerText.includes('bloccata')")
   assert not p.locator('video').is_visible()
  print(w,n,'OK')
  p.close()
 b.close()

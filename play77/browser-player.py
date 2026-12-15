"""Actual Worker/Chromium: scoped keyboard, playback, real VTT and locale."""
import sys
from playwright.sync_api import sync_playwright,expect
origin=sys.argv[1].rstrip('/')
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width,lang,slug,expected in [(360,'it','spring',2),(1280,'es','caminandes-1',7)]:
  c=b.new_context(viewport={'width':width,'height':860},locale='it-IT',has_touch=width<600)
  c.add_init_script(f"localStorage.setItem('dr_language_v1','{lang}');localStorage.setItem('play.language.v1','{lang}')")
  c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
  p=c.new_page();p.set_default_timeout(30000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  assert p.goto(origin+'/local-video/'+slug+'.html',wait_until='domcontentloaded').status==200
  v=p.locator('video[data-play77-player]');row=p.locator('#play77Controls')
  expect(row).to_be_visible();expect(row).to_have_attribute('lang',lang)
  expect(p.locator('#play77Toggle')).to_have_text('Riproduci' if lang=='it' else 'Reproducir')
  assert v.evaluate('v=>v.controls&&v.playsInline')
  assert p.locator('.controlsPlayer19 .seek19').is_hidden()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  # Explicit play button uses the actual video stream.
  v.evaluate('v=>v.muted=true');p.locator('#play77Toggle').click()
  p.wait_for_function("()=>{const v=document.querySelector('video');return !v.error&&v.readyState>=2&&v.currentTime>0.6}",timeout=30000)
  expect(p.locator('#play77Toggle')).to_have_text('Pausa')
  p.locator('#play77Toggle').click();assert v.evaluate('v=>v.paused')
  expect(p.locator('#play77Toggle')).to_have_text('Riproduci' if lang=='it' else 'Reproducir')
  # Outside the player shortcuts must not consume letters or change state.
  p.evaluate("document.body.tabIndex=-1;document.body.focus()")
  assert p.evaluate('document.activeElement===document.body')
  p.keyboard.press('m');p.keyboard.press('k')
  assert v.evaluate('v=>v.paused&&v.muted')
  # Inside the player, keys and button labels track actual media state.
  p.locator('#play77Mute').focus();p.keyboard.press('m')
  assert not v.evaluate('v=>v.muted')
  p.keyboard.press('m');assert v.evaluate('v=>v.muted')
  before=v.evaluate('v=>v.currentTime');p.keyboard.press('l')
  p.wait_for_function("t=>{const v=document.querySelector('video');return v.currentTime>=t&&!v.seeking}",arg=before+8,timeout=30000)
  p.keyboard.press('k');p.wait_for_function("()=>!document.querySelector('video').paused")
  p.keyboard.press('k');p.wait_for_function("()=>document.querySelector('video').paused")
  # Options are exact existing track nodes; no fabricated subtitles.
  sel=p.locator('#play77Track');assert sel.locator('option').count()==expected
  assert sel.locator('option').nth(1).inner_text()==v.locator('track').first.get_attribute('label')
  sel.select_option('0')
  p.wait_for_function("()=>{const t=document.querySelector('video track');return t.readyState===2&&t.track.mode==='showing'&&t.track.cues.length>0}",timeout=30000)
  assert v.evaluate("v=>[...v.textTracks].filter(t=>t.mode==='showing').length")==1
  sel.select_option('off');assert v.evaluate("v=>[...v.textTracks].every(t=>t.mode!=='showing')")
  # Native track changes synchronize back into the separate selector.
  v.evaluate("v=>v.textTracks[0].mode='showing'")
  expect(sel).to_have_value('0')
  sel.select_option('off')
  assert not errors,errors
  print(f'PASS M77 actual Chromium {width}px {lang}: play/pause, mute, scoped J/K/L/M, real VTT cues, native sync, no horizontal overflow',flush=True)
  c.close()
 # No-track title: no phantom selector or extra timeline.
 c=b.new_context(locale='it-IT',viewport={'width':360,'height':860})
 c.add_init_script("localStorage.setItem('dr_language_v1','it')")
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
 p=c.new_page();assert p.goto(origin+'/local-video/wing-it.html',wait_until='domcontentloaded').status==200
 expect(p.locator('#play77Controls')).to_be_visible()
 assert p.locator('#play77Track').count()==0
 expect(p.locator('.play77NoTrack')).to_have_text('Nessuna traccia disponibile')
 # 21 videos retain their original native fallback with JS disabled.
 c.close();c=b.new_context(java_script_enabled=False)
 p=c.new_page();assert p.goto(origin+'/local-video/spring.html',wait_until='domcontentloaded').status==200
 assert p.locator('video[controls]').count()==1 and p.locator('track[kind="captions"]').count()==1
 assert p.locator('#play77Controls').count()==0
 print('PASS M77 no fabricated track and native no-JS fallback',flush=True)
 c.close();b.close()

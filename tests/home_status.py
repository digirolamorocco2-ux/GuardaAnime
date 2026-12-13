"""Simulate the home page's independent network and database status updates."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**({'executable_path':sys.argv[1]} if len(sys.argv)>1 else {}))
 for width in [320,393,851,1366]:
  p=b.new_page(viewport={'width':width,'height':750},is_mobile=width<950,has_touch=width<950)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><main id="ga17home"><div>Catalogo</div></main><section id="drHome"><a class="drTitle" href="/film/">Cinema storico →</a><span>21 corti sul sito</span><div class="drGenres"><a href="/film/?genere=Viaggi#count">Viaggi</a></div></section><input id="q"><div id="status">Attendi</div><p id="dbStatus">Selezione della home pronta.</p>')
  p.add_style_tag(path=root/'film/accesso.css')
  p.add_script_tag(path=root/'film/accesso.js')
  assert p.locator('#ga17home > .short33 + #drHome').count()==1
  assert p.locator('#ga17home a[href="/film/"]').count()==1
  assert p.locator('.drSearch:visible').count()==0
  p.evaluate("""()=>{const btn=document.createElement('button');btn.textContent='Riprova catalogo';btn.onclick=()=>btn.textContent='OK';document.querySelector('#status').replaceChildren('Catalogo online non raggiungibile. Indice locale parziale: 75 titoli.',btn)}""")
  assert p.locator('.drSearch:visible').count()==2
  assert 'Apri la ricerca' in p.inner_text('#status')
  p.fill('#q','Ken il Guerriero')
  assert p.locator('.drSearch').last.get_attribute('href')=='/scopri/#cerca=Ken%20il%20Guerriero'
  assert p.locator('.drSearch').first.get_attribute('href')=='/anime'
  for state,expect in [('Caricamento catalogo…','Caricamento del catalogo locale'),('41.546 schede ricercabili · salvato nel browser','41.546 schede'),('errore','75 titoli'),('41.546 schede ricercabili','41.546 schede')]:
   p.evaluate("state=>document.querySelector('#dbStatus').textContent=state",state)
   assert expect in p.inner_text('#status'),p.inner_text('#status')
  p.click('#status button')
  assert p.inner_text('#status button')=='OK'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.evaluate("document.querySelector('#status').textContent='15 schede trovate'")
  assert p.locator('.drSearch:visible').count()==0 and not errors,errors
  p.evaluate("document.querySelector('#status').textContent='Nessuna scheda trovata.'")
  assert p.locator('.drSearch:visible').count()==1
  assert 'Ken il Guerriero' in p.inner_text('.drSearch:visible')
  p.fill('#q','A'*100)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.fill('#q','')
  assert p.locator('.drSearch:visible').count()==0
  print(width,'OK')
  p.close()
 b.close()

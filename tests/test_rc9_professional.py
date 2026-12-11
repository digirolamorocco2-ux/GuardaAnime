
from playwright.sync_api import sync_playwright
from pathlib import Path
import os
html=Path("/mnt/data/GuardaAnime_RC8_work/public/index.html").read_text()
import re, gzip, json, base64
fixture={"data":[
 {"title":"Dragon Ball","type":"TV","episodes":153,"animeSeason":{"year":1986},"picture":"https://cdn.myanimelist.net/images/anime/1887/92364.jpg","synonyms":["Dragon Ball","Dragonball"],"sources":["https://myanimelist.net/anime/223"]},
 {"title":"Dragon Ball Z","type":"TV","episodes":291,"animeSeason":{"year":1989},"picture":"https://cdn.myanimelist.net/images/anime/1277/142022.jpg","synonyms":["Dragon Ball Z","DBZ"],"sources":["https://myanimelist.net/anime/813"]},
 {"title":"Dragon Ball Super","type":"TV","episodes":131,"animeSeason":{"year":2015},"picture":"https://cdn.myanimelist.net/images/anime/7/74606.jpg","synonyms":["Dragon Ball Super"],"sources":["https://myanimelist.net/anime/28907"]},
 {"title":"Dragon Ball Super: Broly","type":"MOVIE","episodes":1,"animeSeason":{"year":2018},"picture":"https://cdn.myanimelist.net/images/anime/1575/93498.jpg","synonyms":["Dragon Ball Super Broly"],"sources":["https://myanimelist.net/anime/36946"]}
]}
b64=base64.b64encode(gzip.compress(json.dumps(fixture).encode())).decode()
html=html.replace("<script>",f'<script id="bundledCatalog" type="text/plain">{b64}</script><script>',1)
errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,executable_path="/usr/bin/chromium",args=["--no-sandbox","--disable-dev-shm-usage"])
 page=b.new_page(viewport={"width":390,"height":844})
 page.on("pageerror",lambda e: errors.append(str(e)))
 page.set_content(html,wait_until="domcontentloaded")
 page.wait_for_function("document.querySelector('#dbStatus').textContent.includes('schede ricercabili')",timeout=20000)
 page.locator("#q").fill("Dragon Ball")
 page.wait_for_timeout(900)
 suggestions=page.locator("#suggest button").count()
 assert suggestions>=1, f"No suggestions: {page.locator('#dbStatus').text_content()}"
 page.get_by_role("button", name="Cerca", exact=True).click()
 page.wait_for_timeout(100)
 count=page.locator("#grid .card").count()
 assert count>=4, f"Search returned {count}"
 page.locator("#grid .open").first.click()
 page.wait_for_timeout(300)
 assert page.locator("#detailPage").is_visible()
 assert not page.locator("#modal").is_visible() if page.locator("#modal").count() else True
 assert page.locator("#detail .detail").count()==1
 page.locator("#detailBack").click()
 page.locator("#theme").click()
 assert not errors, errors
 print({"suggestions":suggestions,"search_cards":count,"detail_view":"full page (not modal)","errors":errors})
 b.close()

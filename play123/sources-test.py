#!/usr/bin/env python3
"""Prova le sette destinazioni Play113 e il suggerimento Fire Force su Chromium.

CHROME=/path/to/chromium python3 play123/sources-test.py BUILD/public report.json
Il server è locale. L'iframe resta bloccato dalla CSP di laboratorio anche dopo
l'azione dell'utente. Il test copre l'intenzione di caricamento e la geometria,
senza chiamate a YouTube o conclusioni sulla riproducibilità in Italia.
"""
import argparse
import asyncio
import hashlib
import json
import os
import threading
from functools import partial
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import async_playwright
from matrix import Local, Lab

HERE = Path(__file__).resolve().parent
PROBE = """node => {
    const button = node.querySelector('.play113Play');
    const card = node.getBoundingClientRect(), b = button.getBoundingClientRect();
    const cx=b.x+b.width/2, cy=b.y+b.height/2;
    const point = document.elementFromPoint(cx,cy);
    return {
        scrollY, top: card.top, bottom: card.bottom, left: card.left,
        right: card.right, buttonTop: b.top, buttonBottom: b.bottom,
        inside: card.left>=-1 && card.right<=innerWidth+1 &&
                card.top>=-1 && card.bottom<=innerHeight+1,
        clickable: b.width>0 && b.height>0 && b.top>=0 && b.bottom<=innerHeight &&
                   point!==null && button.contains(point),
        id: button.dataset.id, kind: button.dataset.kind,
        direct: node.querySelector('a.play113Open').getAttribute('href'),
        outline: getComputedStyle(node).outlineStyle,
        playersBefore: document.querySelectorAll('.play113Stage iframe').length
    };
}"""
MEDIA = r"""() => ({
    loadedFrames:[...document.querySelectorAll('iframe')].filter(n=>n.srcdoc ||
        n.getAttribute('src') && n.getAttribute('src')!=='about:blank').length,
    playing:[...document.querySelectorAll('audio,video')].filter(n=>n.autoplay || !n.paused).length,
    youtubeRequests:performance.getEntriesByType('resource').filter(
        e=>/youtube(?:-nocookie)?\.com|ytimg\.com|googlevideo\.com/i.test(e.name)).length
})"""


def require(value, message):
    if not value:
        raise ValueError(message)


async def exercise(ctx, base, item, keyboard, data):
    page = await ctx.new_page()
    page.set_default_timeout(5000)
    page.set_default_navigation_timeout(12500)
    errors = data['pageErrors'] = []
    page.on('pageerror', lambda e: errors.append(str(e)[:250]))
    try:
        await page.goto(base + '/', wait_until='load')
        links = page.locator('#p123sources a[data-p123-id]')
        require(await links.count() == 7, 'unexpected number of sources')
        link = page.locator(f'#p123sources a[data-p123-id="{item["id"]}"]')
        require(await link.count()==1 and await link.is_visible(), 'missing source link')
        require(await link.get_attribute('href') == item['href'], 'source fragment mismatch')
        data['home'] = await page.evaluate(MEDIA)
        require(not any(data['home'].values()), 'premature Home media')
        if keyboard:
            field = page.locator('#p120q')
            await field.fill('fire')
            await field.press('ArrowDown')
            opt = page.locator('#p123hints [role=option][aria-selected=true]')
            require(await opt.count()==1 and await opt.is_visible(), 'no selected suggestion')
            require(await field.get_attribute('aria-activedescendant')==await opt.get_attribute('id'),
                    'combobox focus mismatch')
            data['suggestion'] = await opt.inner_text()
            require(data['suggestion']=='Fire Force' and await opt.get_attribute('href')==item['href'],
                    'Fire Force suggestion has wrong label or target')
            await field.press('Enter')
        else:
            await link.click()
        await page.wait_for_url(base + item['href'], wait_until='load')
        # Measure the actual jump after late Play122 filters and scroll anchoring.
        # Never scroll the target into view using automation before measuring it.
        await page.wait_for_timeout(1200)
        target = page.locator('#sources113 article.play113Card:target')
        require(await target.count()==1, 'no unique :target article')
        data['catalogue'] = await page.evaluate(MEDIA)
        pos = data['anchor'] = await target.evaluate(PROBE)
        require(pos['id']==item['id'] and pos['kind']==item['kind'], 'wrong player')
        require(pos['direct']==item['external'], 'wrong direct link')
        require(not any(data['catalogue'].values()) and not pos['playersBefore'], 'premature catalogue media')
        require(pos['scrollY']>0 and pos['inside'] and pos['clickable'], 'jump misses player')
        require(pos['outline']!='none', 'missing target highlight')
        # First and only request to load the player is an explicit user gesture.
        button = target.locator('button.play113Play')
        await button.click()
        expected = 'https://www.youtube-nocookie.com/embed/' + (
            'videoseries?list=' if item['kind']=='playlist' else '') + item['id']
        frame = target.locator('.play113Stage iframe')
        data['intent'] = await frame.get_attribute('src')
        require(data['intent']==expected, 'wrong iframe destination')
        require(await page.locator('.play113Stage iframe').count()==1, 'more than one player')
        require(await frame.is_visible() and await button.is_hidden(), 'facade was not replaced')
        require(not errors,'JavaScript error')
    finally:
        await page.close()


async def run(root, output):
    root=root.resolve()
    files=['index.html','local-video/catalogo.html','play113/sources113.js']
    hashes={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in files}
    items=json.loads((HERE/'home-sources.json').read_text(encoding='utf-8'))['items']
    require(len(items)==7 and len({i['id'] for i in items})==7, 'manifest count')
    fire=next(i for i in items if i['title']=='Fire Force')
    http=Lab(('127.0.0.1',0),partial(Local,directory=str(root)))
    threading.Thread(target=http.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{http.server_port}'
    rows=[]
    blocked=[]
    async def offline(route):
        if route.request.url.startswith(base+'/'):
            await route.continue_()
        else:
            blocked.append(urlparse(route.request.url).hostname)
            await route.abort()
    async def viewport(br,w,h,locale):
        ctx=await br.new_context(viewport={'width':w,'height':h}, locale=locale,
            service_workers='block',has_touch=w==393,is_mobile=w==393)
        await ctx.route('**/*',offline)
        try:
            for n,item in enumerate(items+[fire]):
                keyboard=n==len(items)
                row={'width':w,'height':h,'locale':locale,'id':item['id'],
                     'input':'fire + ArrowDown + Enter' if keyboard else 'link'}
                try:
                    await exercise(ctx,base,item,keyboard,row)
                    row['pass']=True
                except Exception as exc:
                    row.update({'pass':False,'error':str(exc)[:700]})
                rows.append(row)
                print(w,row['input'],item['title'],row.get('error','PASS'),flush=True)
        finally:
            await ctx.close()
    try:
        async with async_playwright() as pw:
            br=await pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,
                args=['--no-proxy-server','--disable-background-networking',
                      '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
            version=br.version
            try:
                await asyncio.gather(viewport(br,393,844,'it-IT'),viewport(br,1366,900,'en-US'))
            finally:
                await br.close()
    finally:
        http.shutdown()
        http.server_close()
    summary={'pass':sum(r['pass'] for r in rows),'total':len(rows),
             'blockedExternalAttempts':sorted(set(str(x) for x in blocked))}
    report={'browser':version,'sha256':hashes,'summary':summary,
            'method':'Local server and loopback-only browser requests. CSP blocks external frames. '
                     'Intent verified in DOM after click. External playback and availability untested. '
                     'Coordinates measured load+1200ms before any click on the catalogue page.',
            'runs':sorted(rows,key=lambda x:x['width'])}
    output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(summary))
    return 0 if summary['pass']==summary['total']==16 and not blocked else 1


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    raise SystemExit(asyncio.run(run(args.root,args.output)))

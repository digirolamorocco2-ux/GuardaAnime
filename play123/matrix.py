#!/usr/bin/env python3
"""Home Play · prova locale con Chromium e Playwright, senza dipendenze esterne a runtime.

python matrix.py LAB/public risultato.json [--base] [--small]
LAB/public deve contenere index.html e play93/r.css (play120/lab.py build).
CHROME può indicare il binario Chromium. JOBS=3 controlla i contesti paralleli.
--base registra anche i difetti della baseline. --small esegue solo due aperture.
"""
import argparse
import asyncio
import hashlib
import itertools
import json
import os
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright


class Local(SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.headers.get('X-Delay-Front') == 'yes' and self.path.startswith('/spazio27/front-'):
            time.sleep(.45)
        super().do_GET()

    def end_headers(self):
        # Caching still works on reload, unlike using Playwright's route interception.
        self.send_header('Cache-Control', 'no-store' if self.path == '/' else 'private,max-age=600')
        self.send_header('Content-Security-Policy', "default-src 'self' data: blob:; "
                         "script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; "
                         "style-src 'self' 'unsafe-inline'; frame-src 'self'; connect-src 'self'")
        super().end_headers()


class Lab(ThreadingHTTPServer):
    request_queue_size = 100


PROBE = r"""params => {
  if (self !== top || location.protocol !== 'http:') return;
  if (params.pref) localStorage.setItem('dr_language_v1', params.pref);
  const selector = params.base ? '.mast18 .bar18, .mast18>nav' : '#p123bar';
  const visible = n => !!n && n.getClientRects().length > 0 &&
    n.checkVisibility({checkOpacity:true,checkVisibilityCSS:true});
  const now=()=>Math.round(performance.now());
  const rect=n=>{
    const r=n.getBoundingClientRect();
    return [r.x,r.y,r.width,r.height].map(Math.round);
  };
  const mutationLog=[], milestones={}, shifts=[], frames=[];
  let lcp=null, nFrames=0, dirty=0, switchCount=0, bar=null;
  const observe=(type,fn)=>{
    const ob=new PerformanceObserver(l=>l.getEntries().forEach(fn));
    ob.observe({type,buffered:true});
  };
  observe('largest-contentful-paint',e=>lcp=Math.round(e.startTime));
  observe('layout-shift',e=>{
    if(e.hadRecentInput)return;
    const sources=e.sources||[];
    const nav=sources.some(s=>s.node?.closest?.(selector));
    shifts.push({t:Math.round(e.startTime),v:e.value,nav,
        src:sources.map(s=>(s.node?.id||s.node?.className||s.node?.nodeName||'?').toString().slice(0,40))});
  });
  const mut=new MutationObserver(records=>{
    for(const r of records){
      if(r.target===document.documentElement && r.type==='attributes' &&
        ['lang','data-dr-theme'].includes(r.attributeName)){
        if(mutationLog.length<100)mutationLog.push([now(),r.attributeName,r.oldValue,r.target.getAttribute(r.attributeName)]);
      }else if(bar?.contains(r.target))dirty++;
    }
  });
  mut.observe(document,{subtree:true,attributes:true,attributeOldValue:true,
    attributeFilter:['lang','data-dr-theme','class','hidden','style'],characterData:true,childList:true});
  function sample() {
    bar=document.querySelector(selector);
    if(!visible(bar)) {
      if(frames.length && !frames.at(-1).hidden)frames.push({t:now(),hidden:true});
      return;
    }
    const nav=params.base ? bar : document.querySelector('#p123nav');
    const root=document.documentElement;
    const keys=[...bar.querySelectorAll('a,button,input,summary,select')].filter(visible);
    const signature={lang:root.lang,theme:root.dataset.drTheme||'',
      box:rect(bar),nav:visible(nav)?rect(nav):null,
      text:bar.innerText.replace(/\s+/g,' ').trim().slice(0,550),
      controls:keys.map(n=>[n.tagName,n.innerText.trim()||n.placeholder||'',...rect(n)])};
    nFrames++;
    const prior=frames.at(-1);
    if(!prior||JSON.stringify(signature)!==JSON.stringify(prior.data)) {
      if(frames.length<100)frames.push({t:now(),data:signature});
      else switchCount++;
    }
  }
  let raf;
  function tick(){sample();raf=requestAnimationFrame(tick)}
  raf=requestAnimationFrame(tick);
  document.addEventListener('DOMContentLoaded',()=>milestones.dcl=now(),{once:true});
  addEventListener('load',()=>milestones.load=now(),{once:true});
  window.__matrix123=()=>{
    cancelAnimationFrame(raf); mut.disconnect(); sample();
    const fcp=performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? null;
    const cuts=frames.filter(x=>fcp!==null && x.t<=fcp);
    // rAF precedes presentation. Keep the latest frame before FCP and each later
    // change, never count a transient HTML attribute alone as a visible flash.
    const shown=frames.slice(Math.max(0,cuts.length-1));
    const states=shown.filter(x=>x.data).map(x=>x.data);
    const diff=k=>new Set(states.map(x=>JSON.stringify(x[k]))).size>1;
    const signals=['lang','theme','box','nav','text','controls'].filter(diff);
    if(shown.some(x=>x.hidden))signals.push('bar-hidden');
    if(switchCount)signals.push('too-many-frames');
    const sum=items=>{
      let max=0,score=0,first=-1,last=-1;
      for(const e of items){
        if(first<0 || e.t-last>=1000 || e.t-first>=5000) {score=0;first=e.t}
        score+=e.v;last=e.t;max=Math.max(max,score);
      }
      return Math.round(max*1e6)/1e6;
    };
    const headings=[...document.querySelectorAll('h1')].filter(visible);
    const src=document.getElementById('p123sources');
    const local=document.querySelector('#ga17home .ga17');
    const off=visible(src)?Math.round(src.getBoundingClientRect().top):null;
    const lp=visible(local)?Math.round(local.getBoundingClientRect().top):null;
    const resources=performance.getEntriesByType('resource').filter(x=>x.name.startsWith(location.origin+'/'));
    return {fcp,lcp,...milestones,end:now(),nFrames,firstFrame:Math.max(0,cuts.length-1),
      frames,signals,dirty,mutationLog,lang:document.documentElement.lang,
      theme:document.documentElement.dataset.drTheme||'',cls:sum(shifts),
      navCLS:sum(shifts.filter(e=>e.nav)),shifts:shifts.slice(0,25),
      overflow:document.documentElement.scrollWidth-document.documentElement.clientWidth,
      h1:headings.length,bar:visible(bar),navCount:document.querySelectorAll('#p123nav').length,
      sourcesTop:off,localTop:lp, iframes:[...document.querySelectorAll('iframe')].filter(e=>e.hasAttribute('srcdoc') ||
          (e.hasAttribute('src') && !['','about:blank'].includes(e.getAttribute('src')))).length,
      emptyFrames:document.querySelectorAll('iframe:not([src]):not([srcdoc])').length,
      localResources:resources.length,cachedResources:resources.filter(e=>!e.transferSize && e.decodedBodySize>0).length,
      delayedFrontMs:resources.find(e=>e.name.includes('/spazio27/front-'))?.duration??null};
  };
}"""


def issues(r, base):
    errors=[]
    for flag, problem in (
        (not r['bar'] or r['nFrames']<2, 'missing nav samples'),
        (r['fcp'] is None, 'missing FCP'),
        (r['lang']!=r['expected'], 'wrong language'),
        (r['theme']!=('dark' if r['scheme']=='dark' else 'classic'), 'wrong theme'),
        (r['overflow']>0, 'overflow'),
        (r['h1']!=1,'H1'),
        (r['cls']>.1,'CLS > 0.1'),
        (r['navCLS']>0,'nav CLS'),
        (r['errors'],'JS exception'),
        (r['assetErrors'],'missing CSS/JS'),
        (r['iframes'],'loaded iframe without interaction'),
        (not base and r['navCount']!=1,'nav count'),
        (not base and (r['sourcesTop'] is None or r['localTop'] is None or
                       r['sourcesTop']>=r['localTop']), 'source order')
    ):
        if flag: errors.append(problem)
    return errors+r['signals']


async def run(args):
    root=args.root.resolve()
    for rel in ('index.html','play93/r.css'):
        if not (root/rel).is_file():
            raise SystemExit('Manca '+str(root/rel))
    widths=(360,393,720,768,800,1280,1366,1920)
    langs=('it','en','es')
    jobs=[(w,t,l,None,0,False) for w,t,l in itertools.product(widths,('light','dark'),langs)]
    # Persisted preference deliberately opposes the browser. The first navigation
    # is cold, followed by five real page.reload() calls in the same context.
    jobs.extend([(393,'dark','en','it',5,True),(1366,'light','it','es',5,True),
                 (768,'light','es','en',0,True),(1280,'light','de',None,0,True)])
    if args.small: jobs=[(393,'dark','en',None,0,True),(1366,'light','it','es',0,True)]
    server=Lab(('127.0.0.1',0),partial(Local,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url='http://127.0.0.1:%s/'%server.server_port
    gate=asyncio.Semaphore(max(1,int(os.environ.get('JOBS',3))))
    results=[]
    async def case(browser,job):
        w,scheme,lang,pref,reloads,slow=job
        expected=pref or (lang if lang in langs else 'it')
        locale={'it':'it-IT','en':'en-US','es':'es-ES','de':'de-DE'}[lang]
        async with gate:
            ctx=await browser.new_context(viewport={'width':w,'height':844 if w<500 else 900},
                locale=locale,color_scheme=scheme,service_workers='block',
                extra_http_headers={'X-Delay-Front':'yes' if slow else 'no'})
            try:
                payload=json.dumps({'pref':pref,'base':args.base})
                await ctx.add_init_script('('+PROBE+')('+payload+');')
                page=await ctx.new_page()
                errors=[]; broken=[]
                page.on('pageerror',lambda e: errors.append(str(e)[:250]))
                page.on('response', lambda r: broken.append(urlparse(r.url).path)
                    if r.status>=400 and r.request.resource_type in ('script','stylesheet') else None)
                for n in range(reloads+1):
                    errors.clear(); broken.clear()
                    if n: await page.reload(wait_until='load')
                    else: await page.goto(url,wait_until='load')
                    await page.wait_for_timeout(2000)
                    r=await page.evaluate('() => __matrix123()')
                    r.update(width=w,scheme=scheme,browserLang=lang,preference=pref,
                             expected=expected,reload=n,delayRequested=slow,
                             errors=errors.copy(),assetErrors=broken.copy())
                    r['issues']=issues(r,args.base)
                    results.append(r)
                    print(w,scheme,lang,pref or 'auto',n,'CLS',r['cls'],'nav',r['navCLS'],
                          r['issues'] or 'OK',flush=True)
            finally:
                await ctx.close()
    try:
        async with async_playwright() as pw:
            browser=await pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,
                args=['--no-proxy-server','--disable-background-networking',
                      '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
            version=browser.version
            try: await asyncio.gather(*(case(browser,job) for job in jobs))
            finally: await browser.close()
    finally:
        server.shutdown(); server.server_close()
    results.sort(key=lambda r:(r['width'],r['scheme'],r['browserLang'],r['preference'] or '',r['reload']))
    summary={'total':len(results),'pass':sum(not r['issues'] for r in results),
             'maxCLS':max(r['cls'] for r in results),'maxNavCLS':max(r['navCLS'] for r in results),
             'navChanges':sum(bool(r['signals']) for r in results),
             'issues':{k:sum(k in r['issues'] for r in results) for k in sorted({i for r in results for i in r['issues']})}}
    data={'base':args.base,'browser':version,'summary':summary,
          'indexSHA256':hashlib.sha256((root/'index.html').read_bytes()).hexdigest(),
          'method':'Local HTTP. Remote assets denied via lab CSP. rAF proxy for visible navigation from FCP through load+2s. CLS maximum session window, navCLS only entries with a bar node among reported shift sources. 450ms delay for uncached front-* in targeted contexts.',
          'runs':results}
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary))
    return 0 if args.base or summary['pass']==len(results) else 1


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--base',action='store_true')
    parser.add_argument('--small',action='store_true')
    raise SystemExit(asyncio.run(run(parser.parse_args())))

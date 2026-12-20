"""Verifica degli artefatti Play123 prima del passaggio CSP99."""
import json,re,subprocess,sys
from pathlib import Path
from install import module_sha,sha

def check(ok,why):
    if not ok: raise ValueError('Play123 — '+why)

root=Path(sys.argv[1])
pub=root/'public'
record=json.loads((root/'.play123-local.json').read_text())
check(module_sha()==record['module'],'origine del modulo')
home=(pub/'index.html').read_text()
catalog=(pub/'local-video/catalogo.html').read_text()
for n,digest in record['out'].items():
    check(sha((pub/n).read_bytes())==digest,n)
    if n.endswith(('.js','.css','.svg')):
        check(digest[:14] in n and '/'+n in (home+catalog),n+' versione o collegamento')
    if n.endswith('.js'):subprocess.run(['node','--check',str(pub/n)],check=True)
boot=re.findall('<script data-p123-boot>(.*?)</script>',home,re.S)
check(len(boot)==1 and home.index('data-p123-boot')<home.index('</head>') and home.split('<script',1)[1].startswith(' data-p123-boot>'),'precedenza lingua')
subprocess.run(['node','--check','-'],input=boot[0].encode(),check=True)
check('setItem(' not in boot[0] and 'root.lang=' in boot[0] and 'applyTheme(initial)' in boot[0],'bootstrap')
for name in 'p123nav p123sources p123title p123mode p123catalog nav19 playPrefsOpen p120q search q p123more watch18 credits76 play83-content'.split():
    check(home.count('id="'+name+'"')==1,name)
check(home.count('class="play83Skip"')==1, 'salta al contenuto')
check(home.count('<h1 ')==1 and '<h2 id="name18"' in home, 'gerarchia')
check('src="/play91/nav.js"' not in home and 'class="play120Band"' not in home,'layout doppio')
check(home.index('id="p123sources"')<home.index('id="ga17home"'),'priorità ufficiali')
check('href="https://digirolamorocco.com/"' in home and 'action="/local-video/catalogo.html" method="get"' in home,'portale/ricerca')
items=json.loads(Path(__file__).with_name('home-sources.json').read_text())['items']
for i in items:
    check(home.count('href="'+i['href']+'"')==1 and catalog.count('id="p123-'+i['id']+'"')==1,i['id'])
check(len(items)==7 and '<iframe' not in home.split('id="p123sources"')[1].split('id="ga17home"')[0],'player prematuro')
print('PASS Play123 statico — hash asset, sintassi JS, bootstrap, menu, H1, ricerca, 7 ancore')

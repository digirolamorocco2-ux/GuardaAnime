"""Play123 • lingua e tema della sola Home, prima del primo paint.

Trasforma in memoria gli asset generati da Play122. Mantiene i file originali
per tutte le altre route. Eseguire csp99 dopo aver scritto index.html.
"""
from pathlib import Path
import hashlib
import re


def _once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Play123: punto di innesto ambiguo o assente {old[:64]!r}')
    return source.replace(old, new, 1)


def _between(source, first, last, new):
    if source.count(first) != 1:
        raise ValueError(f'Play123: intestazione inattesa {first!r}')
    start = source.index(first)
    end = source.index(last, start)
    return source[:start] + new + source[end:]


def _contract(source):
    # Source of truth = real preferences58 after Play103 and Play112.
    # An unavailable cookie jar should not prevent language detection.
    source = _between(source, '  const cookie = (k) =>', '  function save(k,v)', """  const cookie = k => {
    try {return document.cookie.split(';').map(s=>s.trim()).find(s=>s.startsWith(k+'='))?.slice(k.length+1)}
    catch {return undefined}
  };
""")
    source = _once(source, 'const value=cookie(k)||local.get(k);',
                   'const preferred=cookie(k), value=allowed.includes(preferred)?preferred:local.get(k);')
    source = _once(source, "const auto=(navigator.language||'en').slice(0,2).toLowerCase();",
                   "const auto=(navigator.language||'it').slice(0,2).toLowerCase();")
    source = _once(source, "langs.includes(auto)?auto:'en'", "langs.includes(auto)?auto:'it'")
    # Generate only the pure part from the same resolver used by the dialog.
    # No settings writes in this inline phase. The normal on-change handlers stay deferred.
    policies = source[source.index('  const themes ='):source.index('  function selectTheme(v)')]
    policies = _between(policies, '  function save(k,v)', '  function choose(', '')
    policies = _between(policies, '    set(k,v) {', '  };', '')
    policies = policies[:policies.index("    if(s.theme==='auto'){")] + '  }\n'
    boot = ("(()=>{'use strict';\n  const root=document.documentElement, play=true;\n"
            + policies + "  const initial=state();\n  root.lang=actualLanguage(initial.language);\n"
            + "  applyTheme(initial);\n})();")
    if '</script' in boot.lower() or 'setItem(' in boot or 'local.set(' in boot:
        raise ValueError('Play123: bootstrap non conforme')
    # A default derived from the OS is not an explicit user choice.
    source = _once(source, "if(s.theme==='auto'){", "if(s.theme==='auto'&&choose('dr_theme_mode_v1',['auto'],'')==='auto'){")
    return source, boot


def build(public: Path, html: str) -> tuple[str, dict[str, bytes]]:
    """Ritorna (nuovo HTML Home, asset relativi a public). Non effettua scritture."""
    public = Path(public)
    assets = {}
    if 'data-p123-boot' in html:
        raise ValueError('Play123: bootstrap già presente. Ripartire da Play122.')
    if '<meta name="dr-play" content="true">' not in html:
        raise ValueError('Play123: manca meta dr-play')
    head = html.split('</head>', 1)[0]
    boot = None
    specs = (
        ('prefs', r'preferences58\.js'),
        ('search', r'play75/search\.js'),
        ('controls', r'play55\.js'),
        ('ui', r'play94/ui-[0-9a-f]{14}\.js'),
        ('brand', r'play97/brand97-[0-9a-f]{14}\.js'),
    )
    for name, pattern in specs:
        matches = re.findall(r'<script\b[^>]*\bsrc="/(' + pattern + r')"', head)
        if len(matches) != 1:
            raise ValueError(f'Play123: manca script univoco nella Home {name}')
        ref = matches[0]
        data = (public / ref).read_bytes()
        if name in ('ui', 'brand') and not ref.endswith('-' + hashlib.sha256(data).hexdigest()[:14] + '.js'):
            raise ValueError(f'Play123: hash asset incoerente {ref}')
        source = data.decode('utf-8')
        if name == 'prefs':
            source, boot = _contract(source)
        elif name == 'search':
            source = _once(source,
                "function current(){return language(root.document?.cookie||'',k=>root.localStorage.getItem(k),root.navigator?.language)}",
                "function current(){return root.document?.documentElement?.lang||'it'}")
        elif name == 'controls':
            source = _between(source, "let lang='it';", 'const t=(i,e,s)=>',
                              "const lang=document.documentElement.lang||'it';\n")
        elif name == 'ui':
            source = _between(source, "const langs=['auto','it','en','es'];", "if(lang==='it')return;",
                              "const lang=document.documentElement.lang||'it';\n")
        elif name == 'brand':
            source = _between(source, "const L=['auto','it','en','es'];", 'const NAMES=',
                              "const lang=document.documentElement.lang||'it';\n ")
        payload = source.encode('utf-8')
        key = f'play123/{name}-{hashlib.sha256(payload).hexdigest()[:14]}.js'
        assets[key] = payload
        html = _once(html, f'src="/{ref}"', f'src="/{key}"')
    # First head script, after CSS discovery. No extra round trip and no body hiding.
    at = html.index('<script')
    if not boot or at >= html.index('</head>') or html.find('<style', 0, at) < 0:
        raise ValueError('Play123: ordine del head inatteso')
    html = html[:at] + '<script data-p123-boot>' + boot + '</script>' + html[at:]
    return html, assets

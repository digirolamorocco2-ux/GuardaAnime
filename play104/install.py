"""Play104 staging installer. Run after Play103, before CSP99. No deployment."""
from pathlib import Path
import hashlib, re, sys
root=Path(sys.argv[1]); pub=root/"public"; here=Path(__file__).parent
css=(here/"play104-mobile.css").read_text(encoding="utf-8")
h=hashlib.sha256(css.encode()).hexdigest()[:14]
out=pub/"play104";out.mkdir(exist_ok=True)
(out/f"mobile-{h}.css").write_text(css,encoding="utf-8")
entry=root/"play73-entry.mjs"; s=entry.read_text()
m=re.search(r"const DESIGN93=\[([^\]]*)\];",s)
assert m and "castle103" in m.group(1), "Play103 CSS missing"
current=f'"/play104/mobile-{h}.css"'
if current not in m.group(1):
    parts=re.sub(r',"/play104/mobile-[0-9a-f]+\.css"','',m.group(1))
    s=s.replace(m.group(0),f'const DESIGN93=[{parts},{current}];',1)
    v=re.search(r"const V93='([0-9a-f]+)';",s)
    assert v, "bundle version missing"
    s=s.replace(v.group(0),f"const V93='{hashlib.sha256((v.group(1)+h).encode()).hexdigest()[:14]}';",1)
    entry.write_text(s)
# Static home link: no JS dependency, no fake authentication.
index=pub/"index.html"; t=index.read_text(encoding="utf-8")
link='<a class="play104-portal-link" href="https://digirolamorocco.com/" aria-label="Torna alla Home Digirolamo Rocco">Home Digirolamo Rocco</a>'
if 'play104-portal-link' not in t:
    head=re.search(r'<header\b[^>]*>',t,re.I)
    assert head, "header missing: stop rather than guessing insertion"
    t=t[:head.end()]+link+t[head.end():]
    index.write_text(t,encoding="utf-8")
print("PASS Play104 staged CSS bundle and portal Home link; auth remains unmodified")

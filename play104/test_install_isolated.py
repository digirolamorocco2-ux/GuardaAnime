"""Play104 isolated installer regression: no Cloudflare, no network, no production."""
from pathlib import Path
import tempfile, subprocess, sys, re
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    root=Path(d); pub=root/"public";pub.mkdir()
    (pub/"index.html").write_text('<!doctype html><html><head></head><body><header class="mast18"><nav></nav></header><main></main></body></html>')
    (root/"play73-entry.mjs").write_text('const DESIGN93=["/play102/castle102-abc.css","/play103/castle103-def.css"];\nconst V93=\'123456789abcde\';\n')
    subprocess.run([sys.executable,str(here/"install.py"),str(root)],check=True)
    s=(root/"play73-entry.mjs").read_text(); t=(pub/"index.html").read_text()
    assert len(list((pub/"play104").glob("mobile-*.css")))==1
    assert len(re.findall(r'"/play104/mobile-[0-9a-f]+\.css"',s))==1
    assert t.count('class="play104-portal-link"')==1
    assert 'href="https://digirolamorocco.com/"' in t
    first_entry=s
    subprocess.run([sys.executable,str(here/"install.py"),str(root)],check=True)
    assert (root/"play73-entry.mjs").read_text()==first_entry, "repeat install changed bundle version"
    assert (pub/"index.html").read_text().count('class="play104-portal-link"')==1
    assert len(re.findall(r'"/play104/mobile-[0-9a-f]+\.css"',(root/"play73-entry.mjs").read_text()))==1
    assert "play103" in (root/"play73-entry.mjs").read_text()
print("PASS isolated installer, static portal link and idempotence; browser/login QA pending")

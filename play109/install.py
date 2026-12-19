"""Play109: avoid layout shift on home top view.
The home top view renders the local catalog first and then replaces it with
online Jikan results, causing a large CLS. Keep the local catalog on top view
(no online fetch, no replacement) so the grid stays stable.
Idempotent.
Usage: python3 play109/install.py <release_root>
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
target = root / "public" / "index.html"
text = target.read_text(encoding="utf-8")
OLD = "if(view==='top')render(localCatalog.slice(0,75));"
NEW = "if(view==='top'){render(localCatalog.slice(0,75));$('status').textContent='Catalogo locale: '+localCatalog.length+' titoli.';$('page').textContent='';return;}"
if NEW in text:
    print("PASS Play109: already applied")
    sys.exit(0)
assert text.count(OLD) == 1, f"anchor count {text.count(OLD)}"
text = text.replace(OLD, NEW, 1)
target.write_text(text, encoding="utf-8")
print("PASS Play109: home top view uses local catalog only (no CLS from online replacement)")

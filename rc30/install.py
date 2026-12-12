from pathlib import Path
import re,sys,shutil
d=Path(sys.argv[1]).resolve()
for name in ['signals.mjs','rooms.mjs']:
 shutil.copy2(Path(__file__).parent/name,d/name)
cfg=d/'wrangler.toml'
s=cfg.read_text()
s,n=re.subn(r'(?m)^main\s*=\s*[^\n]+','main = "rooms.mjs"',s,count=1)
assert n==1
s+="""
[[durable_objects.bindings]]
name = "GA_ROOM"
class_name = "FilmRoom"

[[migrations]]
tag = "ga-film-room-1"
new_sqlite_classes = ["FilmRoom"]
"""
cfg.write_text(s)

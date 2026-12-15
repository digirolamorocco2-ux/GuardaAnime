"""Fail closed unless the reconstructed release targets the existing Play Worker."""
import pathlib
import sys
import tomllib

p = pathlib.Path(sys.argv[1]).resolve()
c = tomllib.loads((p / "wrangler.toml").read_text())
assert c["name"] == "guardaanime" and c["main"] == "play73-entry.mjs"
assert c["assets"]["binding"] == "ASSETS" and c["assets"]["directory"] == "./public"
assert c["durable_objects"]["bindings"] == [{"name": "GA_ROOM", "class_name": "FilmRoom"}]
assert c["migrations"] == [{"tag": "ga-film-room-1", "new_sqlite_classes": ["FilmRoom"]}]
assert c.get("workers_dev") is True and c.get("preview_urls") is False
assert not any(k in c for k in ("routes", "route", "env", "account_id", "services", "d1_databases", "kv_namespaces", "r2_buckets"))
assert (p / "public/index.html").is_file() and (p / "public/catalog-2026-27.json.gz").stat().st_size > 0
assert (p / "play73-entry.mjs").is_file()
print("PASS exact existing Worker, assets, unchanged Durable Object migration and no route/account overrides")

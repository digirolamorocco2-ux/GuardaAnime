#!/usr/bin/env python3
"""C40: read-only guard for a proposed isolated staging configuration.
Usage: python3 play106/check_staging_c40.py wrangler-staging.toml
Never calls Cloudflare or Wrangler.
"""
import pathlib,sys,tomllib
def fail(message):sys.exit("FAIL: "+message)
if len(sys.argv)!=2:fail("provide staging config")
p=pathlib.Path(sys.argv[1])
if not p.is_file():fail("config missing")
with p.open("rb") as f:cfg=tomllib.load(f)
if cfg.get("name")!="guardaanime-staging":fail("must use isolated staging name")
if cfg.get("main")!="worker.mjs":fail("unexpected entrypoint")
if cfg.get("preview_urls") is not False:fail("preview URLs must be explicitly disabled pending approval")
if cfg.get("workers_dev") is not False:fail("workers.dev must be disabled until approved")
if cfg.get("routes") or cfg.get("route"):fail("routes forbidden in staging draft")
if any(k in cfg.get("assets",{}) for k in ("route","routes")):fail("routes forbidden in assets block")
assets=cfg.get("assets",{})
if assets.get("directory")!="./public" or assets.get("binding")!="ASSETS":fail("unexpected assets configuration")
if cfg.get("vars") or cfg.get("kv_namespaces") or cfg.get("d1_databases") or cfg.get("r2_buckets"):fail("unreviewed data bindings")
if cfg.get("durable_objects",{}).get("bindings"):fail("GA_ROOM or other DO binding not approved")
if cfg.get("migrations"):fail("DO migrations must be reviewed separately")
print("PASS: isolated non-deployable staging draft, no routes or production data bindings")

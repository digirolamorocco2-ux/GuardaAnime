#!/usr/bin/env python3
"""Offline safety check for a proposed, non-deployable staging DO config."""
import sys,tomllib,pathlib
def fail(s): raise SystemExit('FAIL: '+s)
if len(sys.argv)!=2: fail('expected config path')
p=pathlib.Path(sys.argv[1])
with p.open('rb') as f: c=tomllib.load(f)
if c.get('name')!='guardaanime-staging' or c.get('main')!='worker.mjs':fail('identity')
if c.get('workers_dev') is not False or c.get('preview_urls') is not False:fail('network exposure')
if any(x in c for x in ('route','routes','vars','kv_namespaces','d1_databases','r2_buckets','services','env')):fail('unreviewed route or binding')
if c.get('assets',{}).get('directory')!='./public' or c.get('assets',{}).get('binding')!='ASSETS':fail('assets')
if set(c.get('assets',{}))!={'directory','binding'}:fail('extra assets settings')
if c.get('durable_objects',{}).get('bindings')!=[{'name':'GA_ROOM','class_name':'FilmRoom'}]:fail('DO binding')
if c.get('migrations')!=[{'tag':'ga-film-room-staging-1','new_sqlite_classes':['FilmRoom']}]:fail('DO migration')
if set(c)!={'name','main','compatibility_date','workers_dev','preview_urls','assets','durable_objects','migrations'}:fail('unexpected config keys')
print('PASS: staging DO configuration structurally isolated; NOT a deployment validation')

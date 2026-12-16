#!/usr/bin/env python3
"""Offline regression checks for the NEW recovery patch; no real release built."""
import subprocess,sys,tempfile
from pathlib import Path
script=Path(__file__).with_name("brand.py")
old="<title>Catalogo video | Play</title>"
new="<title>Film e Serie TV | Castle House Play</title>"
with tempfile.TemporaryDirectory() as d:
    root=Path(d)/"public"
    p=root/"local-video"/"catalogo.html"
    p.parent.mkdir(parents=True)
    original="<html lang='it'><head>"+old+"</head><body><main>Catalogo</main></body></html>"
    p.write_text(original)
    first=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True)
    assert first.returncode==0,first.stderr
    assert p.read_text()==original.replace(old,new)
    second=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True)
    assert second.returncode==0 and p.read_text()==original.replace(old,new)
    p.write_text(original.replace(old,"<title>Unrelated</title>"))
    third=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True)
    assert third.returncode!=0 and "Unrelated" in p.read_text()
    p.unlink()
    fourth=subprocess.run([sys.executable,str(script),str(root)],capture_output=True,text=True)
    assert fourth.returncode!=0 and not p.exists()
print("PASS 4 offline fixture checks: exact replacement, idempotence, fail-closed mismatch, missing file")

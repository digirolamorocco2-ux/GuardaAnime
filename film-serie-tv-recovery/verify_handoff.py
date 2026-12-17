#!/usr/bin/env python3
"""Read-only cross-agent handoff validator. Standard library only."""
import json, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
errors = []
def check(condition, message):
    if not condition: errors.append(message)
handoff = json.loads((root / "film-serie-tv-recovery/HANDOFF.json").read_text(encoding="utf-8"))
agents = (root / "AGENTS.md").read_text(encoding="utf-8")
check(handoff.get("repository") == "digirolamorocco2-ux/GuardaAnime", "repository mismatch")
check(handoff.get("branch") == "staging/film-serie-tv-play92-play97-recovery", "branch mismatch")
check("Movies & TV Series" in agents and "Películas y Series" in agents, "D19 labels mismatch")
check((root / "play91/install.py").is_file(), "missing verified Play91 installer")
check((root / "scripts/deploy-release.sh").is_file(), "missing deploy script")
check((root / "film-serie-tv-recovery/test_brand.py").is_file(), "missing branding test")
try:
    branch = subprocess.check_output(["git","-C",str(root),"branch","--show-current"], text=True).strip()
    head = subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"], text=True).strip()
    check(branch == handoff["branch"], "wrong checkout branch: " + branch)
    print("HEAD:", head)
except (OSError, subprocess.CalledProcessError):
    errors.append("git checkout unavailable")
if errors:
    for e in errors: print("FAIL:",e)
    sys.exit(1)
print("PASS: handoff structure and branch; no deployment attempted")

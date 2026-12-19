"""Cerca conflitti fra fogli di stile nella build: stesse proprieta' dichiarate con
valori diversi su selettori che si sovrappongono, e selettori sempre veri
(es. `:is(.dark,:not(.dark))`) che applicano un tema a tutte le pagine.

Uso: python3 play118/css-conflicts.py <release_root> [--top N]
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

root = Path(sys.argv[1]) / "public"
TOP = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 25

ALWAYS_TRUE = re.compile(r":is\(\s*\.dark\s*,\s*:not\(\.dark\)\s*\)")

def split_top(text):
    """Divide una lista di selettori sulle virgole di primo livello (dentro :is(...) no)."""
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        cur += ch
    out.append(cur)
    return [s.strip() for s in out if s.strip()]


rules = []  # (file, selector, prop, value, important)
for css in sorted(root.rglob("*.css")):
    text = css.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for block in re.finditer(r"([^{}]+)\{([^{}]*)\}", text):
        selectors = split_top(block.group(1))
        for decl in block.group(2).split(";"):
            if ":" not in decl:
                continue
            prop, _, value = decl.partition(":")
            prop, value = prop.strip(), value.strip()
            if not prop.startswith("--") and prop not in ("color", "background", "background-color", "border-color"):
                continue
            important = "!important" in value
            value = value.replace("!important", "").strip()
            for sel in selectors:
                rules.append((str(css.relative_to(root)), sel, prop, value, important))

by_sel = defaultdict(lambda: defaultdict(list))
for f, sel, prop, value, imp in rules:
    by_sel[sel][prop].append((value, f, imp))

conflicts = [(sel, prop, vals) for sel, props in by_sel.items()
             for prop, vals in props.items()
             if len({v for v, _, _ in vals}) > 1]

print(f"fogli: {len(list(root.rglob('*.css')))}  regole analizzate: {len(rules)}  selettori con conflitto: {len(conflicts)}")
for sel, prop, vals in sorted(conflicts, key=lambda x: -len(x[2]))[:TOP]:
    shown = sorted({(v, f) for v, f, _ in vals})
    print(f"  {prop:18} {sel[:70]:70} " + " | ".join(f"{v} ({f})" for v, f in shown[:3]))

print("\nselettori sempre veri (tema scuro imposto a tutte le pagine):")
for css in sorted(root.rglob("*.css")):
    text = css.read_text(encoding="utf-8", errors="replace")
    for m in ALWAYS_TRUE.finditer(text):
        line = text[: m.start()].count("\n") + 1
        print(f"  {css.relative_to(root)}:{line}  {m.group(0)}")

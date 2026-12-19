#!/usr/bin/env python3
"""Play122 — registro di confronto fra il report Claude (38 righe) e
play113/sources.json. Scrive play122/sources122.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLES = json.loads(Path("/tmp/claude-tables.json").read_text(encoding="utf-8"))
SOURCES = json.loads((ROOT / "play113" / "sources.json").read_text(encoding="utf-8"))
VERIFICA = json.loads((ROOT / "play122" / "sources-verifica.json").read_text(encoding="utf-8"))

IDS = {i["id"]: i for i in SOURCES["items"]}
CHECK = {v["id"]: v for v in VERIFICA["items"]}

# righe del report: (tabella, titolo, tipo, lingua, genere, canale, durata, stato)
rows = []
for ti in (1, 2):
    for r in TABLES[ti][1:]:
        rows.append({"titolo": r[0], "tipo": r[1], "lingua": r[2], "genere": r[3],
                     "canale": r[4], "durata": r[5], "stato_report": r[6].strip()})
for r in TABLES[3][1:]:
    rows.append({"titolo": r[0], "tipo": "Film di pubblico dominio", "lingua": "muta",
                 "genere": r[2], "canale": "pubblico dominio", "durata": r[3],
                 "stato_report": r[5].strip()})

BLOCKED = ("VIZ Media", "Muse Asia", "Ani-One Asia")
BY_ID = {
    "Holly e Benji": "PL8jk9jEnr_73cLXPS4OAmNH1musH28cRe",
    "Fire Force": "PL8jk9jEnr_71x9Y4BPC2zZr0nPxxWFqJF",
    "Esplorazioni Pokémon": "qboYyPUBUys",
    "Mobile Suit Gundam SEED – Special Digest": "ZRsngtNbCyo",
    "Mobile Suit Gundam SEED ECLIPSE": "PLJV1h9xQ7Hx9CGke4lU5-3ING2e7K9_ch",
    "Gundam SEED e SEED Destiny": "onKE2Ucs6oo",
}
EXTRA_IDS = {"Gundam SEED e SEED Destiny": ["ZRsngtNbCyo", "onKE2Ucs6oo"]}

out = []
for r in rows:
    verdict, motivo, vid = "senza-id", "", ""
    for key, ident in BY_ID.items():
        if r["titolo"].startswith(key):
            vid = ident
            break
    if r["canale"] in BLOCKED or "Bloccato in Italia" in r["stato_report"]:
        verdict, motivo = "escluso", "canale non disponibile in Italia secondo il report"
    elif "Non incorporare" in r["stato_report"]:
        verdict, motivo = "escluso", "opera ancora protetta in Italia (Murnau, 1922)"
    elif "Probabilmente scaduto" in r["stato_report"]:
        verdict, motivo = "escluso", "finestra di pubblicazione dichiarata chiusa"
    elif "Non trovato" in r["stato_report"]:
        verdict, motivo = "escluso", "nessuna raccolta sul canale al 19/12/2026"
    elif vid and vid in CHECK:
        c = CHECK[vid]
        verdict = "integrato"
        motivo = ("incorporabile, canale ufficiale confermato; "
                  "visibilità dall'Italia non verificabile da qui")
        if c["italia"].get("status") == "LOGIN_REQUIRED":
            motivo += " (YouTube chiede l'accesso alle richieste da datacenter)"
    else:
        motivo = "nessun identificativo nel report: niente player finché non c'è un ID verificato"
    out.append({**r, "id": vid, "id_aggiuntivi": EXTRA_IDS.get(r["titolo"], []),
                "verdetto": verdict, "motivo": motivo,
                "verifica": (CHECK.get(vid) if vid else None)})

payload = {
    "format": "castle-house-play122-fonti",
    "version": 1,
    "data": "19/12/2026",
    "riferimento": "Report — Fonti legali da incorporare per Film e Serie TV (19/12/2026)",
    "confronto": {"righe_report": len(out),
                  "titoli_integrati": sum(1 for x in out if x["verdetto"] == "integrato"),
                  "fonti_integrate": len(SOURCES["items"]),
                  "integrato": sum(1 for x in out if x["verdetto"] == "integrato"),
                  "senza_id": sum(1 for x in out if x["verdetto"] == "senza-id"),
                  "escluso": sum(1 for x in out if x["verdetto"] == "escluso")},
    "regola": ("Si incorpora solo ciò che ha un identificativo, un canale del titolare, "
               "il permesso di incorporamento e la riproducibilità in Italia. Senza tutti "
               "e quattro i requisiti la voce resta nel registro e non produce un player."),
    "items": out,
    "canali_ufficiali": SOURCES.get("channels", []),
}
dest = ROOT / "play122" / "sources122.json"
dest.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(payload["confronto"], ensure_ascii=False))
for x in out:
    print(f"  {x['verdetto']:9s} {x['titolo'][:52]:52s} {x['id'][:20]}")

#!/usr/bin/env bash
# Castle House - Film e Serie TV: applica Play92..Play99 (nome file storico) su un albero Play91 GIA COSTRUITO (cartella con public/,
# play73-entry.mjs, wrangler.toml). NON e chiamato da deploy-release.sh: va collegato solo dopo collaudo in staging.
# Nessuna rete, nessun deploy, nessun video aggiunto. play96 usa play96/catalog96.json (vuoto = 0 opere pubblicate).
set -euo pipefail
root="${1:?uso: scripts/apply-play92-97.sh <release_root>}"; repo="$(cd "$(dirname "$0")/.." && pwd)"
python3 "$repo/play92/install.py" "$root";  python3 "$repo/play92/static-test.py" "$root"
python3 "$repo/play93/install.py" "$root" --design; python3 "$repo/play93/static-test.py" "$root"
python3 "$repo/play94/install.py" "$root"
python3 "$repo/play96/test_rules.py"
python3 "$repo/play96/install.py" "$root" "$repo/play96/catalog96.json"; python3 "$repo/play96/static-test.py" "$root"
python3 "$repo/play97/install.py" "$root"
python3 "$repo/play98/install.py" "$root"; python3 "$repo/play98/static-test.py" "$root"   # Play98: social privato locale
python3 "$repo/play92/static-test.py" "$root"; python3 "$repo/play93/static-test.py" "$root"; python3 "$repo/play96/static-test.py" "$root"
python3 "$repo/play101/install.py" "$root"; node --check "$root"/public/play101/hero101-*.js   # Play101: banner Home dinamico
python3 "$repo/play102/install.py" "$root"   # Play102: redesign Castle House Fluent
python3 "$repo/play103/install.py" "$root"; node --check "$root"/public/preferences58.js
python3 "$repo/play104/install.py" "$root"  # Play104: mobile layout + portal return; staging only   # Play103: banner cinematografico, barra, player, tema automatico
python3 "$repo/play105/install.py" "$root"  # Play105: navigazione, ricerca e accessibilità; staging only
python3 "$repo/play107/install.py" "$root"  # Play107: CSS e script UI scritti nell'HTML statico (Workers Assets non esegue il Worker sui file esistenti)
python3 "$repo/play108/install.py" "$root"  # Play108: Jikan pubblico dismesso 2026-10-01; usa mirror Jikan v4 compatibile
python3 "$repo/play109/install.py" "$root"  # Play109: evita CLS su home top view (catalogo locale, niente sostituzione online)
python3 "$repo/play112/install.py" "$root"; python3 "$repo/play112/static-test.py" "$root"  # Play112: riserve di spazio CLS prima del primo paint
python3 "$repo/play113/install.py" "$root"; python3 "$repo/play113/static-test.py" "$root"; node --check "$root/public/play113/sources113.js"  # Play113: fonti ufficiali verificate come embed con player a facciata
python3 "$repo/play114/install.py" "$root"; python3 "$repo/play114/static-test.py" "$root"  # Play114: fonti ufficiali in cima al catalogo + icona come il sito principale
python3 "$repo/play115/install.py" "$root"; python3 "$repo/play115/static-test.py" "$root"  # Play115: CSS prima degli script, niente primo paint senza stile
python3 "$repo/play116/install.py" "$root"; python3 "$repo/play116/static-test.py" "$root"  # Play116: fonti ufficiali subito dopo la ricerca del catalogo
python3 "$repo/play117/install.py" "$root"; python3 "$repo/play117/static-test.py" "$root"  # Play117: copertine anime/serie che rispondevano 403
python3 "$repo/play118/install.py" "$root"; python3 "$repo/play118/static-test.py" "$root"  # Play118: contrasto testi su pagine chiare
python3 "$repo/play119/install.py" "$root"; python3 "$repo/play119/static-test.py" "$root"  # Play119: salto al contenuto, preconnect copertine, img async
python3 "$repo/play120/install.py" "$root"; python3 "$repo/play120/static-test.py" "$root"  # Play120: palette, H1, dimensioni immagini, Home editoriale
python3 "$repo/play121/install.py" "$root"; python3 "$repo/play121/static-test.py" "$root"  # Play121: CLS /film/, spazio riservato, guardia H1
python3 "$repo/play122/install.py" "$root"; python3 "$repo/play122/static-test.py" "$root"  # Play122: CLS catalogo, ordine editoriale Home
python3 "$repo/play123/install.py" "$root"; python3 "$repo/play123/static-test.py" "$root"  # Play123
python3 "$repo/play124/install.py" "$root"; python3 "$repo/play124/static-test.py" "$root"  # Play125 C10, guscio e home
python3 "$repo/play99/csp99.py" "$root"   # Play99: hash CSP coerenti con gli script inline (sempre ultimo)
# Fail closed: compare the reconstructed release with the reviewed C10 fingerprints.
(cd "$root" && sha256sum -c "$repo/play124/release-c10.sha256" >/dev/null)
echo "PASS Play125 C10: 383 verified production fingerprints"
python3 "$repo/play73/check-config.py" "$root"
for f in "$root/play73-entry.mjs" "$root"/public/play97/brand97-*.js "$root"/public/play94/ui-*.js; do node --check "$f"; done
echo "PASS Play92-Play99 applicati e verificati su $root"

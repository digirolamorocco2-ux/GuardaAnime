#!/bin/bash
Q=/tmp/qa32/finale; rm -rf $Q; mkdir -p $Q/gpt; F='agent-proxy|connect_rejected|If a host|Allowed domains|Use the Read|^- '; cd /tmp
python3 /tmp/cls5.py http://127.0.0.1:8787/ 3 2>&1 | grep -vE "$F" > $Q/cls_home_claude.txt
python3 -I /tmp/c25/C25_CLS_DIAGNOSTICA.py --out $Q/gpt http://127.0.0.1:8787/ 2>&1 | grep -vE "$F" > $Q/cls_home_GPT_C25.txt; rm -f $Q/gpt/*.png
for path in /anime/ /cinema/ /serie-tv/ /novita/ /calendario/ /prossimamente/ /preferiti/ /profilo/; do row="$path"; for S in "360 800" "393 851" "720 900" "768 1024" "800 1024" "1280 800" "1920 1080"; do n=2; [ ${S%% *} = 1920 ] && n=4; v=$(python3 /tmp/qa28/cls_pagina.py http://127.0.0.1:8787 $path $S $n 2>&1 | grep -oE '^/[^ ]+ [0-9]+ CLS [0-9.]+' | awk '{print $4}' | tr '\n' '/'); row="$row ${S%% *}:$v"; done; echo "$row"; done > $Q/cls_pagine_secondarie.txt
for path in /anime/ /novita/ /profilo/ /; do for W in "360 800" "393 851"; do python3 /tmp/qa31/freddo.py http://127.0.0.1:8787 $path $W 900 2>&1 | grep -oE '^/[^ ]* [0-9]+ ritardo 900 CLS [0-9.]+'; done; done > $Q/cls_freddo_mobile.txt
for S in "393 851" "1280 800"; do timeout 400 python3 -I /tmp/qa28/auth_reale.py http://127.0.0.1:8787 /usr/bin/google-chrome $S 2>&1 | grep -vE "$F" > $Q/auth_${S%% *}.txt; done
timeout 450 python3 /tmp/qa28/nav_a11y.py http://127.0.0.1:8787/ $Q/nav_a11y.json > /dev/null 2>&1
python3 /tmp/qa30/nojs.py http://127.0.0.1:8787 2>&1 | grep '^/' > $Q/senza_js.txt
for P in / /profilo/ /cinema/; do for W in "393 851" "1280 800"; do python3 /tmp/qa28/scroll_cover.py http://127.0.0.1:8787 $P $W 2>&1 | grep '^/'; done; done > $Q/copertura.txt
QA_OUT=$Q/mobile_qa CHROMIUM_BIN=/usr/bin/google-chrome timeout 200 python3 /tmp/wt104/play106/mobile_qa.py http://127.0.0.1:8787 > $Q/mobile_qa.txt 2>&1
timeout 300 python3 /tmp/wt104/tests/profile_recovery.py /tmp/p32/public /usr/bin/google-chrome > $Q/profile_recovery.txt 2>&1; echo "exit $?" >> $Q/profile_recovery.txt
timeout 600 python3 /home/claude/tools/contrast.py http://127.0.0.1:8787 c31fst $Q/contrasto.json dark,classic > $Q/contrasto.txt 2>&1
timeout 300 python3 /home/claude/guardaanime/play101/browser-test.py http://127.0.0.1:8787 2>/dev/null > $Q/play101.txt
echo FINE > $Q/FINE

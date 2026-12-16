"""Test delle regole Play96: attese + parita Python/JavaScript sugli stessi casi."""
import json, subprocess, sys
from pathlib import Path
here = Path(__file__).parent; sys.path.insert(0, str(here))
import rules
C = json.loads((here / 'cases.json').read_text()); opts = {'year': C['year']}
js = subprocess.run(['node', '-e', """
const R=require(process.argv[1]),C=require(process.argv[2]),o={year:C.year};
console.log(JSON.stringify({e:C.evaluate.map(c=>R.evaluate(c.r,o)),t:C.transitions.map(c=>R.canTransition(c.r,c.to,c.who,o))}))""",
    str(here / 'rules.js'), str(here / 'cases.json')], capture_output=True, text=True, check=True)
J = json.loads(js.stdout); fails = 0
for c, j in zip(C['evaluate'], J['e']):
    p = rules.evaluate(c['r'], opts)
    ok = p['mode'] == c['expect'] and p == j
    fails += not ok
    print(('PASS' if ok else 'FAIL'), c['id'], '->', p['mode'], '' if p == j else f"| JS diverso: {j['mode']}")
for c, j in zip(C['transitions'], J['t']):
    p = rules.can_transition(c['r'], c['to'], c['who'], opts)
    ok = p['ok'] == c['ok'] and p == j
    fails += not ok
    print(('PASS' if ok else 'FAIL'), c['id'], '->', 'consentito' if p['ok'] else 'negato: ' + p['errors'][0][:70])
print(f"{'PASS' if not fails else 'FAIL'} regole Play96: {len(C['evaluate'])} casi di valutazione + {len(C['transitions'])} di stato, parita Python/JS, errori={fails}")
sys.exit(1 if fails else 0)

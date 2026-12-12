"""Run with python -m tests.film_install or PYTHONPATH=. python tests/film_install.py."""
from rc27 import films
from pathlib import Path
import tempfile,json,hashlib
from unittest.mock import patch
from types import SimpleNamespace
with tempfile.TemporaryDirectory() as t:
 root=Path(t)
 with patch('subprocess.run',return_value=SimpleNamespace(stdout=b'wrong')) as run:
  films.install(Path('film'),root)
  rows=json.loads((root/'film/catalog.json').read_text())
  assert run.call_count==11
  assert sum(r['reviewed'] for r in rows)==11
  assert not any('local' in r for r in rows)
  assert all(k not in rows[2] for k in ('local','video','poster'))
  assert not list(root.rglob('*.webm'))
  print('11 screened, one hold, mismatches refused')

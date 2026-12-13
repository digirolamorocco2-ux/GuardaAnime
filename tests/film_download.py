"""Offline recovery checks for the cinema build. No connections or video files needed."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'rc27'))
import films

payload=b'complete test response'
digest=hashlib.sha256(payload).hexdigest()
url='https://upload.wikimedia.org/example.webm'
row=dict(sha256=digest,file='example.webm',video=url,bytes=len(payload))
failure=subprocess.CalledProcessError(18,['curl'],output=b'partial')
timeout=subprocess.TimeoutExpired(['curl'],35)
success=subprocess.CompletedProcess(['curl'],0,stdout=payload)
changed=subprocess.CompletedProcess(['curl'],0,stdout=payload[:-1]+b'!')

def check(replies,installed,reuse=False):
    with tempfile.TemporaryDirectory() as work:
        source=Path(work)/'source'
        source.mkdir()
        (source/'catalog.json').write_text(json.dumps([row,dict(row,file='excluded.webm')]))
        target=Path(work)/'result'
        with patch.dict(films.APPROVED,{digest:row['file']}), patch.object(films.time,'sleep'), \
             patch.object(films.subprocess,'run',side_effect=replies) as run:
            films.install(source,target,reuse=reuse)
            assert run.call_count==len(replies)
            urls=[call.args[0][-1] for call in run.call_args_list]
            if reuse:
                assert urls.pop(0)=='https://guardaanime.digirolamorocco.workers.dev/film/'+digest[:20]+'.webm'
            assert urls==[url]*len(urls)
        actual,excluded=json.loads((target/'film/catalog.json').read_text())
        assert 'video' not in excluded and 'local' not in excluded and not excluded['reviewed']
        if installed:
            assert (target/actual['local'][1:]).read_bytes()==payload
        else:
            assert 'local' not in actual and not list(target.rglob('*.webm'))

check([success],True)
check([success],True,reuse=True)
check([changed,success],True,reuse=True)
check([failure,timeout,success],True,reuse=True)
check([changed,changed],False,reuse=True)
check([failure,timeout,success],True)
check([timeout,timeout,timeout],False)
check([changed],False)
check([failure,changed],False)
url='https://upload.wikimedia.org/wikipedia/commons/transcoded/sample.webm'
row.update(video=url,bytes=100000000)
check([success],True)
check([changed],False)
print('Recovery and integrity OK')

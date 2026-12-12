from tempfile import TemporaryDirectory
from pathlib import Path
from import_episodes import refresh
import json
with TemporaryDirectory() as d:
    p=Path(d)
    f=p/'21.json'
    page=lambda n:([dict(mal_id=n,title=str(n))],n<2)
    assert refresh(p,21,lambda a,n:page(1))==(1,False)
    assert refresh(p,21,lambda a,n:page(n))==(1,True)
    prior=f.read_bytes()
    assert refresh(p,21,lambda a,n:None)==(0,False)
    assert f.read_bytes()==prior
    assert refresh(p,21,lambda a,n:page(1) if n==1 else None)==(0,False)
    assert f.read_bytes()==prior
    assert refresh(p,21,lambda a,n:page(n))==(0,True)
    print('pagination, repeated page, offline, interrupted refresh and dedup PASS')

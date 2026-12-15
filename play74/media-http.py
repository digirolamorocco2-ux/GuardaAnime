"""Small bounded HEAD/range checks: never download an entire film."""
import argparse, concurrent.futures, pathlib, re, sys, time, urllib.error, urllib.request

parser=argparse.ArgumentParser()
parser.add_argument("origin")
parser.add_argument("--public", type=pathlib.Path, help="Compare returned bytes against the exact local public tree")
parser.add_argument("--files",nargs="+",help="Optional bounded WebM routes (defaults to previous regression set)")
parser.add_argument("--diagnostic", action="store_true", help="Report a previous LIVE baseline without gating the new candidate")
args=parser.parse_args()
files=tuple(args.files or ("spring.webm","caminandes-1.webm","namakura-gatana.webm"))
assert all(re.fullmatch(r"[a-z0-9-]+\.webm",f) for f in files)

def request(path, method="GET", range_=None, limit=0):
    headers={"Accept-Encoding":"identity","User-Agent":"Play-Media-Check/74"}
    if range_: headers["Range"]=range_
    req=urllib.request.Request(args.origin.rstrip("/")+"/local-video/"+path, method=method, headers=headers)
    start=time.monotonic()
    try:
        r=urllib.request.urlopen(req,timeout=20)
    except urllib.error.HTTPError as error:
        r=error
    with r:
        # Only read the expected partial representation: never the full asset
        # on an origin that ignores Range or responds with an error.
        result=(r.status,dict((k.lower(),v) for k,v in r.headers.items()),
                r.read(limit+1) if r.status==206 and limit else b"",
                round(time.monotonic()-start,3))
    return result

def one(path):
    head,h,_,elapsed=request(path,"HEAD")
    assert head==200,(path,"HEAD",head)
    assert h.get("content-type","").split(";")[0] in ("video/webm","application/octet-stream"),(path,"HEAD type",h.get("content-type"))
    code,hdr,first,rt=request(path,range_="bytes=0-4095",limit=4096)
    assert code==206,(path,"first range",code,hdr.get("content-type"))
    m=re.fullmatch(r"bytes 0-4095/(\d+)",hdr.get("content-range",""))
    assert m,(path,"first Content-Range",hdr.get("content-range"))
    total=int(m.group(1));assert total>4096,(path,total)
    assert len(first)==4096 and first[:4]==bytes.fromhex("1a45dfa3"),(path,"WebM EBML header",len(first))
    assert int(hdr.get("content-length",4096))==4096
    if "content-length" in h: assert int(h["content-length"])==total,(path,"HEAD length",h["content-length"],total)
    st,sh,suffix,srt=request(path,range_="bytes=-64",limit=64)
    assert st==206 and sh.get("content-range")==f"bytes {total-64}-{total-1}/{total}" and len(suffix)==64,(path,"suffix",st,sh.get("content-range"),len(suffix))
    st,sh,part,prt=request(path,range_="bytes=123-234",limit=112)
    assert st==206 and sh.get("content-range")==f"bytes 123-234/{total}" and part==first[123:235],(path,"nonzero range",st,sh.get("content-range"))
    bad,bh,_,_=request(path,range_=f"bytes={total}-",limit=0)
    assert bad==416 and bh.get("content-range")==f"bytes */{total}",(path,"unsatisfiable",bad,bh.get("content-range"))
    if args.public:
        with (args.public/"local-video"/path).open("rb") as f:
            assert f.read(4096)==first,(path,"first bytes")
            f.seek(-64,2);assert f.read()==suffix,(path,"suffix bytes")
    return f"PASS {path}: HEAD 200, first/nonzero/suffix 206, invalid 416, {total} bytes, first={rt}s; partial data verified"

failed=False
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    for name,future in zip(files,[pool.submit(one,f) for f in files]):
        try: print(future.result(),flush=True)
        except Exception as e:
            failed=True;print(f"FAIL {name}: {type(e).__name__}: {e}",flush=True)
if failed:
    if args.diagnostic:
        print("Previous LIVE media baseline has unverified/failed cases; candidate tests remain mandatory",flush=True)
    else:sys.exit(1)
else: print(f"PASS all {len(files)} authorized WebM routes (bounded HTTP range checks)",flush=True)

"""Install only pre-reviewed, byte-identical silent WebMs, with no runtime downloads on a cache hit."""
import concurrent.futures, hashlib, json, shutil, subprocess
from pathlib import Path
from urllib.parse import urlparse

# Match the exact reviewed copy and source name. Unlisted titles stay on hold.
APPROVED = {
    "5e33bde394cb8a2023a635a5f391ce2e8de68aac4b0992643c74b6cea31080e0": "Partie d’écarté - Film 1896.webm",
    "8455ee33c70569b3b54dce45b035e8534c9301534baba9f415394cf2a0d8dce4": "L'Homme orchestre (1900) par Georges Méliès.webm",
    "fda04b7cccb3f100507868d8349254efd284dff87e9c094057c80a68e907a3a3": "Venise Panorama du Grand Canal 1896.webm",
    "d7c658e97b1da390440fcfbba762351bee321933b9adb4bed54fb017492586d1": "Danse serpentine (Lumière, 1897).webm",
    "a09a51ec408962413f1d999051e0139d39d4e161b5003b5648bf52b892ffab75": "Les Pyramides, 1897.webm",
    "5960b8f0b7ee4001edb9c15a2a387fb308066969f992fad329466447dcdf1bca": "Course En Sacs (1896).webm",
    "87dc4b7f12fd5722cf88dd881b1fe2b1aaecf3675b7feb7f8d73ca3a7c4f11ff": "New York, Broadway - Film 1896.webm",
    "2d963f3efe8b3aa16e8f6c66469bfb43791e81ff6c7b743a1cd5998d6f21ee1f": "Pêche aux poissons rouges - Court métrage 1895.webm",
    "fad1bef5741af65bcddcb176ef3d147bbb8883f10ff2e82ff1d6938d1c4f77ae": "Baignade en mer (1895).webm",
    "1bd2ceca05867120bb1d85dc16c860be2b86dae59417622bb2f0483c7f68e6bd": "Débarquement du congrès de photographie à Lyon (1895).webm",
    "3c1c1812a41c97ea49b05067e2485d50b4f3448c602d730e0c206b7fa8a3f0b3": "Repas de bébé (1895).webm",
    "c9e4e171f159b48733fac8a3c0d53fbc434f65b4c725f633a8a19d0f765052d5": "Place des Cordeliers (1895).webm"
}

def install(source,root):
    dest=root/'film'
    shutil.copytree(source,dest,dirs_exist_ok=True)
    records=json.loads((dest/'catalog.json').read_text())
    for old in dest.glob('*.webm'):
        old.unlink()
    def get(f):
        f.pop('local',None)
        f['reviewed']=APPROVED.get(f['sha256'])==f['file']
        if not f['reviewed']:
            for field in ('poster','video'):
                f.pop(field,None)
            return
        assert urlparse(f['video']).hostname=='upload.wikimedia.org' and f['video'].startswith('https://')
        name=f['sha256'][:20]+'.webm'
        try:
            result=subprocess.run(['curl','-fsS','--retry','2','--retry-delay','1','--retry-max-time','38','--max-time','30','--max-filesize','15000000',f['video']],stdout=subprocess.PIPE,timeout=55,check=True)
            if hashlib.sha256(result.stdout).hexdigest()==f['sha256']:
                (dest/name).write_bytes(result.stdout)
                f['local']='/film/'+name
        except (OSError,subprocess.SubprocessError):
            pass
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(get,records))
    print('Film dal vero, copie locali:',sum('local' in r for r in records))
    (dest/'catalog.json').write_text(json.dumps(records,ensure_ascii=False))

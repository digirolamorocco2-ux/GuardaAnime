"""Install only pre-reviewed, byte-identical silent WebMs, with no runtime downloads on a cache hit."""
import concurrent.futures, hashlib, json, shutil, subprocess, time
from pathlib import Path
from urllib.parse import urlparse

# Match the exact reviewed copy and source name. Unlisted titles stay on hold.
APPROVED = {
    "bbaa55c51bdc849d17d44db04cf37ef7ef289b8aeaad058481dcc5027e7dce65": "Lancement d'un navire.webm",
    "47596849e3a00ed47043724419c80eb6d935b7ae67b37fd4631e51ca2069e522": "Cologne. Panorama pris d'un bateau (1896, opérateur Constant Girel, Lumière catalogue 227).webm",
    "0853e64fc8324be0539baddc998ae3b7f191478831ecb734ea2e271fdcee7901": "Repas en famille.webm",
    "08daedee04812688335c4c5004878f71283cb10383fbda54a6cf3efde151fc2a": "Barque sortant du port.webm",
    "ecd6640d57a18eac09661b9156e29a0522cbcced8e663855e4329820b09c4e5d": "Les Forgerons- Film 1895.webm",
    "553fcff70a9a10632e5dbd5d3ed26b2647f8b2530b354646b7fe2db91409bb31": "La Sortie de l'Usine Lumière à Lyon (le Premier Film) (1895).webm",
    "75a840c8bd20d4e996bd8b28ffb46a98e77e1e0b17a646a425076ea28ea6263b": "Caravane de chameaux - Film 1897.webm",
    "f2d5ad813816cfb3a3ecf78d9473aaeda6bcc3bbadef0f4a6e66d276fac7bf51": "Déchargement d’un navire - Film 1896.webm",
    "57e86e82a2bd94d74d97cf2a0f7f53cf31e80311013c124cb0e978c4120152ab": "Écriture à l’envers - Film 1896.webm",
    "9f1d59245f42a14e0597937db8947eba53db72a6645488b601c1b4d753a9a3c3": "Départ en voiture - Film 1896.webm",
    "20589cdd6f069252cd8f7064d9eac114b32fedfca5ee4e5641bfb7296b0dddfa": "Partie de tric-trac - Film 1896.webm",
    "d0427554219d05a6865e56e1e4b17ce7e79e95d085b9f8e2e8c1347e31269ba2": "Rentrée à l’étable - Film 1896.webm",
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

def install(source,root,*,reuse=False):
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
        original='/transcoded/' not in urlparse(f['video']).path
        def verified(data):
            # Source bytes describe the original, not smaller Commons transcodes.
            return (not original or len(data)==f['bytes']) and hashlib.sha256(data).hexdigest()==f['sha256']
        def fetch(url):
            return subprocess.run(['curl','-fsS','--connect-timeout','10','--max-time','35',
                                   '--max-filesize','24000000',url],
                                  stdout=subprocess.PIPE,timeout=40,check=True).stdout
        data=None
        if reuse and attempt==0:
            # Only the public, fixed-origin URL derived from the approved digest.
            try:
                cached=fetch('https://guardaanime.digirolamorocco.workers.dev/film/'+name)
                if verified(cached):
                    data=cached
            except subprocess.SubprocessError:
                pass
        if data is None:
            try:
                data=fetch(f['video'])
            except subprocess.CalledProcessError as error:
                print('Download non riuscito',name,'curl',error.returncode)
                return f if error.returncode in (5,6,7,16,18,22,28,35,52,55,56,92) else None
            except subprocess.TimeoutExpired:
                print('Tempo scaduto',name)
                return f
            if not verified(data):
                print('Copia esclusa per integrità',name)
                return
        (dest/name).write_bytes(data)
        f['local']='/film/'+name
    pending=records
    for attempt,workers in enumerate((4,2,2)):
        if not pending:
            break
        if attempt:
            time.sleep(2**attempt)
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            pending=[f for f in pool.map(get,pending) if f is not None]
    print('Film dal vero, copie locali:',sum('local' in r for r in records))
    (dest/'catalog.json').write_text(json.dumps(records,ensure_ascii=False))

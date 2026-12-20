"""Play125 — rimuove il guscio e riporta il rilascio all'impronta Play123."""
import re, shutil, subprocess, sys
from pathlib import Path

def strip(stage):
    stage = Path(stage).resolve(); pub = stage / 'public'
    backup = stage / '.play125-backup'
    if backup.is_dir():
        restored = 0
        for keep in sorted(backup.rglob('*.html')):
            target = pub / keep.relative_to(backup)
            shutil.copy2(keep, target); restored += 1
        shutil.rmtree(backup, ignore_errors=True)
        print(f'ROLLBACK Play125 — {restored} pagine riportate al byte')
    subprocess.run([sys.executable, str(Path(__file__).with_name('install.py')), str(stage), '--undo'],
                   check=True, capture_output=True)
    removed = 0
    for path in sorted(pub.rglob('*.html')):
        rel = path.relative_to(pub).as_posix()
        if rel.startswith('play124/'):
            continue
        html = path.read_text(encoding='utf-8')
        before = html
        html = re.sub(r'<header id="p124shell".*?</header>\n?', '', html, flags=re.S)
        html = re.sub(r'<link rel="stylesheet" href="/play124/shell-[^"]*">', '', html)
        html = re.sub(r'<script defer src="/play124/shell-[^"]*"></script>', '', html)
        html = re.sub(r'<span><span class="p123sr">Home </span><span class="p124title">.*?</span></span>',
                      '<span><span class="p123sr">Home </span>Digirolamo Rocco</span>', html, flags=re.S)
        if html != before:
            path.write_text(html, encoding='utf-8'); removed += 1
    shutil.rmtree(pub / 'play124', ignore_errors=True)
    shutil.rmtree(stage / '.play124-backup', ignore_errors=True)
    for marker in ('.play124-local.json', '.play124.json'):
        (stage / marker).unlink(missing_ok=True)
    print(f'ROLLBACK Play125 — {removed} pagine ripulite, rifinitura editoriale annullata')

if __name__ == '__main__':
    strip(sys.argv[1] if len(sys.argv) > 1 else '.')

from pathlib import Path
css=Path(__file__).with_name('play104-mobile.css').read_text()
assert '@media (max-width:600px)' in css
assert 'var(--pe-action' in css and 'var(--pe-ink' in css
assert '#cover18' in css and '#name18' in css
assert 'prefers-reduced-motion' in css
assert 'contain:layout paint' in css
assert 'form[role=search]' in css
assert 'box-sizing:border-box' in css
assert 'video{' not in css.replace(' :is(img,video){','')
print('PASS: structural checks; actual production DOM/browser QA not performed')
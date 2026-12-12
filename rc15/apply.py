from pathlib import Path
import sys
p=Path(sys.argv[1])
script='<script id="rc15-panel">'+Path(__file__).with_name('panel.js').read_text()+'</script>'
css="""<style>
.rc15-episodes{padding:clamp(14px,3vw,30px);background:var(--panel);color:var(--ink);border:1px solid #9385ba66;border-radius:20px;margin:20px 0}
.rc15-episodes article{display:grid;grid-template-columns:104px 1fr;gap:12px;padding:16px 0;border-top:1px solid #9385ba55;overflow-wrap:anywhere}
.rc15-episodes a{display:block;color:inherit;font-weight:650;padding:12px 0;min-height:44px}
.rc15-episodes button{background:#5621ad;color:white;padding:13px;border-radius:10px}
.rc14-page{background:linear-gradient(110deg,#261841,#11101c);color:white;border-radius:16px;margin:12px 3%;padding:16px 4%}
body>header:has(.hero){background:radial-gradient(ellipse at 82% 90%,#94405688,transparent 43%),radial-gradient(ellipse at 68% 0%,#513d9d,transparent 58%),linear-gradient(110deg,#0e0b20,#251846)}
.hero-feature{background:linear-gradient(125deg,#140f2bee,#2a1741bb);box-shadow:0 16px 40px #09031755;border-left:3px solid #ffcf37}
@media(max-width:520px){.rc15-episodes article{grid-template-columns:1fr;gap:5px}.hero h1{font-size:clamp(30px,8vw,40px)}}
.rc15-episodes input,.rc15-episodes select{box-sizing:border-box;width:100%;padding:12px 14px;margin:6px 0;border:1px solid #9385ba88;border-radius:10px;background:var(--panel);color:var(--ink);font:inherit}
.rc15-episodes article{background:#9385ba0c;border:1px solid #9385ba33;border-radius:12px;padding:14px;margin:10px 0}
.rc15-episodes :focus-visible{outline:3px solid #b68aff;outline-offset:3px}
.hero-feature{border-radius:24px;padding:clamp(18px,4vw,48px)}
@media(max-width:520px){.rc15-episodes input,.rc15-episodes select{font-size:16px}.rc15-episodes article{padding:12px}}
/* RC16 Home: preserve original palette, improve density and hierarchy */
html[data-ga-home] .rc14-page{display:none}
html[data-ga-home] .hero{padding-block:clamp(22px,4vw,48px);min-height:0;gap:clamp(18px,3vw,40px)}
html[data-ga-home] .hero h1{font-size:clamp(32px,4.2vw,58px);line-height:1.08;letter-spacing:-.035em}
html[data-ga-home] .hero-feature{padding:clamp(20px,3vw,36px);border:1px solid #e8bb5755;border-left:3px solid #e8bb57;background:linear-gradient(145deg,#241a3e,#12101e);box-shadow:0 12px 36px #08061155}
html[data-ga-home] nav{gap:6px;align-items:center}
html[data-ga-home] nav a{white-space:nowrap;padding-inline:clamp(8px,1vw,14px)}
html[data-ga-home] .hero input{min-width:0}
@media(min-width:1050px){html[data-ga-home] nav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin}}
@media(max-width:700px){html[data-ga-home] .hero{grid-template-columns:1fr;padding-block:20px}html[data-ga-home] nav{overflow-x:auto;flex-wrap:nowrap}}
</style>"""
for f in [p,*[p.parent/x/'index.html' for x in ('anime','novita','prossimamente','calendario','preferiti','cinema','serie-tv','profilo')]]:
    if not f.exists():continue
    s=f.read_text()
    if 'id="rc15-panel"' in s:continue
    f.write_text(s.replace('</body>',script+'</body>').replace('</head>',css+'<script>if(location.pathname===\"/\")document.documentElement.dataset.gaHome=\"\";</script></head>'))

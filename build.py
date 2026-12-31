from pathlib import Path
import shutil, json, html, re
root=Path(__file__).parent
out=root/'dist'
if out.exists(): shutil.rmtree(out)
out.mkdir()
for name in ['assets','admin']:
    shutil.copytree(root/name,out/name)
shutil.copy2(root/'calendario.html',out/'calendario.html')
e=html.escape
cards=[]
for f in sorted((root/'gallerie').glob('*.json'), reverse=True):
    g=json.loads(f.read_text()); title=e(g['title']); loc=e(g['location']); date=e(g['date']); cover=e(g['cover']); slug=f.stem
    cards.append(f'<a class="shot" href="evento-{slug}.html"><img loading="lazy" src="{cover}" alt="{title}"><span>{date} · {loc}<br>{title}</span></a>')
    photos=''.join(f'<figure><a href="{e(x["image"])}"><img loading="lazy" src="{e(x["image"])}" alt="{e(x.get("caption", "") or g["title"])}"></a><figcaption>{e(x.get("caption", ""))}</figcaption></figure>' for x in g['photos'])
    (out/f'evento-{slug}.html').write_text(f'''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>body{{background:#101113;color:white;font:16px system-ui;margin:5%}}a{{color:white}}h1{{font-size:clamp(32px,6vw,72px)}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:16px}}figure{{margin:0}}img{{width:100%;height:auto}}header img{{width:180px}}figcaption{{padding:8px}}</style><header><a href="index.html#events"><img src="assets/logo.webp" alt="Antonio Guarniero Foto"></a><p><a href="index.html#events">← Gallerie / Galleries</a></p></header><h1>{title}</h1><p>{date} · {loc}</p><p>{e(g.get('description',''))}</p><p>{e(g.get('description_en',''))}</p><main>{photos}</main></html>''')
s=(root/'index.html').read_text()
if cards: s=re.sub(r'<!--EVENTS_START-->.*?<!--EVENTS_END-->',lambda m:'<div class="grid">'+''.join(cards)+'</div>',s,flags=re.S)
(out/'index.html').write_text(s)

"""Refresh the spatial index from public JSON, with optional local previews."""
import json, re, argparse
from pathlib import Path
p=Path(__file__).resolve().parent
home=p.parent
def read(path): return json.loads(path.read_text(encoding="utf-8"))
def pack(obj): return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def save(path,body):
    if args.check:
        assert path.read_text(encoding='utf-8')==body, path
    else: path.write_text(body,encoding='utf-8')
args=argparse.ArgumentParser()
args.add_argument('--check',action='store_true')
args.add_argument('--offline',type=Path,help='Private HTML output outside the repository')
args.add_argument('--images',type=Path,help='Private image map with local data URLs')
args=args.parse_args()
cat=read(home/'catalog.json')
diary=read(p/'daily.json')
arch=read(p/'framework.json')
refs=read(p/'precedents.json')
accents=arch['visual_checks']
topics=arch['topics']
cases={x['episode']:x for x in cat['cases']}
assert set(cases)=={c['episode'] for c in diary['cases']} and len(cases)==len(diary['cases'])
assert [t['id'] for t in topics]==[t['id'] for t in cat['categories']]
assert len(accents)==7 and len(topics)==8
indices={a['id'] for a in refs['views']}
assert len(indices)==len(refs['views'])
assert all(t['source'].startswith('https://') for t in refs['views'])
for r in refs['profiles']:assert sum(i.startswith(r['id']+'-') for i in indices)==20
for d in diary['cases']:
    c=cases[d['episode']]
    for k in ('slug','date','question','title'):assert c[k]==d[k],(c['slug'],k)
    c.update(d)
    panels=c['applications']
    assert c['related'] in indices and 1<=c['key']<=len(panels)
    assert set(c['visual'])=={l['code'] for l in accents}
    for n,a in enumerate(panels,1):
        assert a['panel']==n and a['alt'] and a['panel_path'].startswith('stories/'+c['slug']+'/panels/')
        assert all(t in [x['id'] for x in topics] for t in a['principles'])
    for v in c['visual'].values():
        assert v['detail'] and v['test'] and all(1<=a<=len(panels) for a in v.get('panels',[v['panel']]))
for t in topics:
    assert all(r in indices for r in t['refs'])
    for key in t['pair']:
        n,i=key.split(':')
        assert t['id'] in cases[n]['applications'][int(i)-1]['principles']
data=dict(date=diary['reviewed'],topics=topics,cases=list(cases.values()),guide=arch['process'],lenses=accents,profiles=refs['profiles'],refs=refs['views'])
index=home/'index.html'
html=index.read_text(encoding='utf-8')
def replace_data(s,key,value):
    prefix='<script id="'+key+'" type="application/json">'
    return s.split(prefix)[0]+prefix+pack(value)+'</script>'+s.split(prefix)[1].split('</script>',1)[1]
html=replace_data(html,'data',data)
import datetime
updated=datetime.date.fromisoformat(diary['reviewed'])
html=re.sub(r'Room for Coffee &nbsp; / &nbsp; [0-9]+ [A-Za-z]+ [0-9]{4}',f"Room for Coffee &nbsp; / &nbsp; {updated.day} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[updated.month-1]} {updated.year}",html)
html=re.sub('Daily studies <small>[0-9]+',f'Daily studies <small>{len(cases):02d}',html)
assert 'data:image/' not in html and str(Path.home()) not in html
save(index,html)
if args.offline:
    assert args.images and home.parent.resolve() not in args.offline.resolve().parents
    images=read(args.images)
    assert all(x in images for x in indices)
    assert all(a['panel_path'] in images for c in cases.values() for a in c['applications'])
    private=replace_data(html,'photos',images).replace('Architecture / 3D','Private study · Offline')
    save(args.offline,private)
steps=['# How to study a place over coffee','[The spatial index](../README.md) · [Eight principles](../principles.md) · [Daily studies](daily.md)','## A walk through Caffè Florian','Start with a choice a person can make. Keep the evidence, the drawing and the proposed test distinct.']
for i,(title,method,case) in enumerate(arch['process'],1):
    steps.extend([f'### {i} · {title}',method,'*In Venice* · '+case])
steps.extend(['## Eight spatial questions','Each pair links to the original panel. The suggested portfolio views offer comparisons. A connection made later is labelled separately from an influence recorded during design.'])
for t in topics:
    pair=[]
    for k in t['pair']:
        n,i=k.split(':')
        c=cases[n]
        pair.append(f"[{c['city']} · panel {int(i):02d}](../../{c['applications'][int(i)-1]['panel_path']})")
    steps.extend([f"### {t['ask']}",t['principle']+' '+t['exercise'],' · '.join(pair)+' · [Topic guide](../principles.md#'+t['id']+')'])
steps.extend(['## Seven ways to check the graphic','Use the [visual brief](../visual-brief.md) before drawing. The controls in the reader let you compare the same decision across the places in the archive.'])
for v in accents:steps.append(f"**{v['code']} · {v['name']}** &nbsp; {v['question']} {v['test']}")
save(p/'framework.md','\n\n'.join(steps)+'\n')
days=['# Daily studies','[Spatial index](../README.md) · [Framework](framework.md) · [Precedents](precedents.md)','Dates indicate episode production. Each example points to a finished panel. The visual readings for earlier episodes were written after production. Tests are proposals.']
for c in reversed(list(cases.values())):
    slug=c['slug']
    k=c['applications'][c['key']-1]
    days.extend([f"## {c['episode']} · {c['city']}",f"**{c['date']} · {c['place']}**",c['question'],c['deck'],f"[Case and sources](../cases/{slug}.md) · [All panels and rights](../../stories/{slug}/README.md) · [Related archive view](precedents.md#{c['related'].lower()})",f"""<img src="../../{k['panel_path']}" width="360" alt="{k['title'].replace(chr(34),'')}">""",k['check']+' '+k['limit'],f"**{c['review_type']} · {c['reviewed']}**"])
    table=['| Visual category | Panels | What to notice | Next test |','|---|---|---|---|']
    for l in accents:
        v=c['visual'][l['code']]
        links=' · '.join("[{:02d}](../../{})".format(n,c['applications'][n-1]['panel_path']) for n in v.get('panels',[v['panel']]))
        table.append(f"| {l['name']} | {links} | {v['detail']} | {v['test']} |")
    days.append('\n'.join(table))
save(p/'daily.md','\n\n'.join(days)+'\n')
lines=['# Pritzker portfolios · 1997–2026','[The spatial index](../README.md) · [Framework](framework.md) · [Daily studies](daily.md)','Twenty source views per prize year, including joint laureates. The year names the prize. Projects may predate or follow it. The selection includes drawings, models and photographs. Follow the original gallery for full credits and usage terms.',' · '.join(f"[{q['year']}](#year-{q['year']})" for q in refs['profiles'])]
for q in refs['profiles']:
    lines.extend([f"""<a name="year-{q['year']}"></a>\n## {q['year']} · [{q['name']}]({q['source']})""",q['idea'],re.sub(r'; ([a-z])',lambda m:'. '+m[1].upper(),q['drawing'])])
    table=['| Reference | Source and view | Medium |','|---|---|---|']
    for v in refs['views']:
        if not v['id'].startswith(q['id']+'-'):continue
        name=v['view'].replace('|','·').replace('[','(').replace(']',')')
        table.append(f"""| <a name="{v['id'].lower()}"></a>{v['id']} | [{name}]({v['source']}) | {v['type']} |""")
    lines.append('\n'.join(table))
save(p/'precedents.md','\n\n'.join(lines)+'\n')
print(len(cases),'studies,',sum(len(c['applications']) for c in cases.values()),'panels,',len(indices),'references')


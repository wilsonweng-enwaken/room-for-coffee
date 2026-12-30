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
# The case record, rather than a proposed slot, determines who has been studied.
from collections import Counter,defaultdict
prof={a['id']:a for a in refs['profiles']}
counts=Counter(k.split('-')[0] for k in indices)
assert set(counts)<=set(prof) and len(prof)==len(refs['profiles'])
used=defaultdict(list)
for day in diary['cases']:
    e=day['episode']
    authors={day['related'].split('-')[0], *re.findall(r'(P\d{4}[A-Z]?)-\d{2}',cases[e]['precedent']['reference'])}
    for person in sorted(authors):
        assert person in prof
        used[person].append(e)
people=[n for q in prof.values() for n in q['people']]
assert len(set(people))==len(people)
years=set(q['year'] for q in prof.values())
assert years==set(range(1979,max(years)+1))
assert {'P1988B','P1988N'}<=set(prof)
order=sorted(prof.values(),key=lambda q:(-q['year'],q['id']))
target=20
next_number=max(map(int,cases))
queue=[]
for profile in order:
    key=profile['id']
    a=profile['study']
    assert a['view'] in indices and a['view'].split('-')[0]==key
    if not used[key]: next_number+=1
    entry=dict(id=key,used=used[key],episode='' if used[key] else f'{next_number:03d}',count=counts[key],gap=max(0,target-counts[key]))
    queue.append(entry)
plan=dict(updated=max(diary['reviewed'],refs['updated']),target=target,years=len(years),people=len(people),left=sum(not q['used'] for q in queue),missing=sum(q['gap'] for q in queue),entries=queue)
save(p/'rotation.json',json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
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
data=dict(rotation=plan,date=plan['updated'],topics=topics,cases=list(cases.values()),guide=arch['process'],lenses=accents,profiles=refs['profiles'],refs=refs['views'])
index=home/'index.html'
html=index.read_text(encoding='utf-8')
def replace_data(s,key,value):
    prefix='<script id="'+key+'" type="application/json">'
    return s.split(prefix)[0]+prefix+pack(value)+'</script>'+s.split(prefix)[1].split('</script>',1)[1]
html=replace_data(html,'data',data)
import datetime
updated=datetime.date.fromisoformat(plan['updated'])
html=re.sub(r'Room for Coffee &nbsp; / &nbsp; [0-9]+ [A-Za-z]+ [0-9]{4}',f"Room for Coffee &nbsp; / &nbsp; {updated.day} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[updated.month-1]} {updated.year}",html)
html=re.sub('Daily studies <small>[0-9]+',f'Daily studies <small>{len(cases):02d}',html)
html=re.sub('Precedents <small>[0-9]+',f'Precedents <small>{len(indices)}',html)
html=re.sub('Laureate rotation <small>[0-9]+',f'Laureate rotation <small>{len(queue)}',html)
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
def anchor(q):return 'year-'+q['id'][1:].lower()
def stamp(q):return str(q['year'])+(' · '+q['name'].split()[-1] if q['year']==1988 else '')
count=len(indices)
dates=f"{min(years)}–{max(years)}"
lines=['# Pritzker portfolios · '+dates,'[The spatial index](../README.md) · [Laureate rotation](rotation.md) · [Framework](framework.md) · [Daily studies](daily.md)',f"{count:,} source views across {len(years)} award years. A joint award shares one portfolio. The two 1988 recipients have separate portfolios. The year names the prize. The views include photographs, models and drawings from the architects’ wider work. Visit the original gallery for full credits and usage terms.",' · '.join(f"[{stamp(q)}](#{anchor(q)})" for q in order)]
guide=['# Room for Coffee · From a building to a seat','[Spatial index](../README.md) · [Portfolio views](precedents.md) · [Official laureate list](https://www.pritzkerprize.com/laureates) · [Design brief](../visual-brief.md)',
f"**{dates}**  ·  {len(years)} years  ·  {len(people)} laureates  ·  {len(order)} profiles  ·  {plan['left']} to study  ·  {count:,} source views",
'## How to choose the next room',
'Work down the prize list from the newest unused profile. Keep joint winners together. In 1988, [Gordon Bunshaft](https://www.pritzkerprize.com/laureates/1988-bunshaft) and [Oscar Niemeyer](https://www.pritzkerprize.com/laureates/1988-niemeyer) received separate recognition. Lisbon drew on two profiles. Tokyo and Paris share one.',
'Pick one detail from a specific building. Ask what it changes for somebody having coffee. Find a real place where photographs and a drawing can answer that question. A comparison across buildings gives no grounds to credit the laureate with the café. Name the actual designer separately.',
'Choose one graphic lesson from the design archive before laying out the story. Return a dated reference, image credit, drawing, test and lesson to the archive. Add the exact study ID in the daily record and any additional credited view IDs in the case record. Refresh the index after archiving the episode. A plan leaves the lead in the queue.',
f"**Research target**  ·  {plan['missing']} more views needed to reach {target} per profile. Count distinct source views, including details of one project. A photograph and a measured drawing answer different questions. Verify the original before use.",
'## Next studies',
'The order is provisional. Named café leads have links. All other descriptions are places to look for. Before production, verify the site, designer, seating and photography.',
'[Read the opening London study](london-2014.md)']
history=['## Earlier credits','Each link goes to the original case. The portfolio entry can be a related view. The case identifies the material used in the design.']
for q,r in zip(order,queue):
    v=q['study']
    label=f"[{q['name']}]({q['source']})"
    choice=f"[{v['project']} · {v['view']}](precedents.md#{v['view'].lower()})"
    countline=f"[{r['count']} views](precedents.md#{anchor(q)})"+(f" · {r['gap']} to find" if r['gap'] else '')
    if r['used']:
        history.append(f"**{q['year']} · {label}**  ·  "+' · '.join(f"[{e} {cases[e]['city']}](../cases/{cases[e]['slug']}.md)" for e in r['used'])+'  ·  '+countline)
    else:
        place=f"[{v['pairing']}]({v['pairing_url']})" if v.get('pairing_url') else v['pairing']
        guide.extend([f"### {r['episode']} · {label} · {q['year']}",f"**{v['question']}**",f"{choice}  ·  {v['idea']}",f"**Coffee space**  ·  {place}",f"**Drawing**  ·  {v['drawing']}",countline])
    lines.extend([f"""<a name="{anchor(q)}"></a>\n## {q['year']} · [{q['name']}]({q['source']})""",q['idea'],re.sub(r'; ([a-z])',lambda m:'. '+m[1].upper(),q['drawing'])])
    table=['| Reference | Source and view | Medium |','|---|---|---|']
    for v in refs['views']:
        if not v['id'].startswith(q['id']+'-'):continue
        name=v['view'].replace('|','·').replace('[','(').replace(']',')')
        table.append(f"""| <a name="{v['id'].lower()}"></a>{v['id']} | [{name}]({v['source']}) | {v['type']} |""")
    lines.append('\n'.join(table))
save(p/'rotation.md','\n\n'.join(guide+history)+'\n')
save(p/'precedents.md','\n\n'.join(lines)+'\n')
print(len(cases),'studies,',sum(len(c['applications']) for c in cases.values()),'panels,',len(indices),'references,',plan['left'],'open')

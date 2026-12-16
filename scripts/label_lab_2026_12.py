import json,random,re,unicodedata,hashlib
from urllib.parse import urlparse
random.seed(20261216)
D=json.load(open('/mnt/user-data/uploads/GitBackups/EchoWine/content-release/label-lab/label-lab-questions.json'))
c=json.load(open('echowine-content/curriculum-2026121601.json'))
origins={'Bordeaux':'Pauillac|Pessac-Léognan|Pomerol|Margaux|Saint-Julien|Saint-Estèphe|Saint-Émilion|Sauternes|Barsac',
'Champagne':'Champagne|Franciacorta|Crémant de Bourgogne|Cava|Trentodoc',
'Burgundy':'Gevrey-Chambertin|Morey-Saint-Denis|Chambolle-Musigny|Vougeot|Vosne-Romanée|Beaune|Pommard|Volnay',
'Alsace':'Alsace|Mosel|Rheingau|Nahe|Kamptal|Wachau',
'Rhône & Provence':'Côte-Rôtie|Hermitage|Cornas|Crozes-Hermitage|Saint-Joseph|Bandol|Châteauneuf-du-Pape',
'Loire & Jura':'Vouvray|Chinon|Sancerre|Jura|Saumur-Champigny|Savennières area',
'Italy':'Barolo|Barbaresco|Gattinara|Roero|Ghemme',
'Spain':'Rioja|Ribera del Duero|Priorat|Toro|Jerez|Bierzo',
'Portugal':'Douro|Madeira|Dão|Bairrada|Setúbal',
'Germany':'Mosel|Nahe|Rheingau|Pfalz|Rheinhessen|Baden',
'Austria & Central Europe':'Wachau|Kamptal|Kremstal|Tokaj|Santorini|Burgenland',
'Lebanon':'Bekaa Valley|Galilee|Judean Hills|Kakheti',
'California':'Napa Valley|Alexander Valley|Santa Cruz Mountains|Paso Robles|Sonoma Coast',
'Pacific Northwest & Canada':'Willamette Valley|Okanagan Valley|Columbia Valley|Niagara Peninsula|Rogue Valley',
'Australia & New Zealand':'Margaret River|Hunter Valley|Eden Valley|Marlborough|Central Otago|Auckland',
'South Africa':'Swartland|Constantia|Stellenbosch|Paarl|Elgin',
'South America':'Mendoza|Maipo Valley|Aconcagua Valley|Colchagua Valley|Salta|Casablanca Valley'}
def locations(d):
    p=d['p'];x=origins[d['g']]
    if p in ['Meursault','Puligny-Montrachet','Chablis']:x='Chablis|Meursault|Puligny-Montrachet|Chassagne-Montrachet|Saint-Aubin'
    if p=='Morgon':x='Fleurie|Morgon|Chiroubles|Moulin-à-Vent'
    if p=='Château-Grillet':x='Condrieu|Château-Grillet|Hermitage|Saint-Joseph'
    if p=='Loire Valley':x='Loire Valley|Bordeaux|Alsace|Southwest France'
    if d['g']=='Italy' and p not in ['Barolo','Barbaresco']:
        x='Montalcino|Valpolicella|Etna|Franciacorta|Chianti Classico|Soave' if p in ['Bolgheri','Bolgheri Sassicaia','Montalcino','Valpolicella','Etna','Franciacorta'] else 'Tuscany|Lombardy|Campania|Trentino|Veneto|Sicily'
    if p=='South Australia':x='New South Wales|South Australia|Victoria|Western Australia'
    if p=='Dundee Hills':x='Dundee Hills|Yamhill-Carlton|Ribbon Ridge|Eola-Amity Hills'
    if p=='Walla Walla Valley':x='Walla Walla Valley|Yakima Valley|Willamette Valley|Rogue Valley'
    return [v for v in x.split('|') if v!=p and not (p=='Barsac' and v=='Sauternes')]
def country(d):
    g,p=d['g'],d['p']
    if g in ['Bordeaux','Champagne','Burgundy','Alsace','Rhône & Provence','Loire & Jura']:return 'France'
    if g=='California':return 'USA'
    if g=='Pacific Northwest & Canada':return 'Canada' if p=='Niagara Peninsula' else 'USA'
    if g=='Australia & New Zealand':return 'New Zealand' if p in ['Marlborough','Central Otago','Auckland'] else 'Australia'
    if g=='South America':return 'Argentina' if p=='Mendoza' else 'Chile'
    if g=='Austria & Central Europe':return {'Tokaj':'Hungary','Santorini':'Greece'}.get(p,'Austria')
    return g
def norm(t):return unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()
existing=c['questions']
def dup(name,ans):
    keys=[k for k in re.split(r'\s*·\s*',name)]
    key=norm(keys[-1] if len(keys)>1 else keys[0]).replace('chateau ','').strip()
    a=norm(ans)
    for q in existing:
        if key in norm(q['question']) and norm(q['options'][q['answer']]).startswith(a[:12]):return q['id']
    return None
FIX={'21':'Each Édition is a different multi-year blend; its number tells you which one.'}
new=[];skipped=[];S=c['sources']
for d in D:
    sid='lab-'+d['id'];dom=urlparse(d['r']).netloc.replace('www.','')
    S[sid]={'title':f"{dom} · reference for {d['n']}",'url':d['r']}
    base=dict(level='Advanced',topic='Producers',section='theory',reviewed='2026-12-16',difficulty_note='Editorial practice level; not an official examination item',region=d['p'],country=country(d),tier='detail',source=sid)
    expl=FIX.get(d['id'],d['e'])
    hit=dup(d['n'],d['a'][0])
    if hit:skipped.append((d['n'],d['q'],hit))
    else:
        opts=d['a'][:];ans=opts[0];random.shuffle(opts)
        new.append(dict(id='lab-t-'+d['id'],question=f"{d['n']}: {d['q']}",options=opts,answer=opts.index(ans),explanation=expl,recap=expl,**base))
    loc=locations(d);random.shuffle(loc);opts=[d['p']]+loc[:3];random.shuffle(opts)
    oq=f"Which origin matches {d['n']}?"
    hit2=None
    for q in existing:
        if norm(re.split(r'\s*·\s*',d['n'])[-1]) in norm(q['question']) and norm(q['options'][q['answer']])==norm(d['p']) and ('where' in q['question'].lower() or 'region' in q['question'].lower() or 'based' in q['question'].lower()):hit2=q['id'];break
    if hit2:skipped.append((d['n'],'origin',hit2))
    else:new.append(dict(id='lab-o-'+d['id'],question=oq,options=opts,answer=opts.index(d['p']),explanation=f"{d['n']} comes from {d['p']}.",recap=f"{d['n']} → {d['p']}",**base))
ids={q['id'] for q in existing}
assert not ids & {q['id'] for q in new}
for q in new: assert len(set(q['options']))==4,q
c['questions']+=new
c['contentVersion']=2026121602
data=json.dumps(c,ensure_ascii=False).encode()
open('echowine-content/curriculum-2026121602.json','wb').write(data)
m=json.load(open('echowine-content/manifest.json'))
m.update(version=2026121602,curriculum='curriculum-2026121602.json',sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),
 notes=f"Label Lab pack: {len(new)} Advanced producer questions (theory and origin) for 143 benchmark wines, text only.")
json.dump(m,open('echowine-content/manifest.json','w'),ensure_ascii=False,indent=1)
print('new',len(new),'skipped',len(skipped),'total',len(c['questions']))
for s in skipped:print(' dup:',s)

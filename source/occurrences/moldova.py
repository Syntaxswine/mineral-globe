"""Locality register by Expert-Grup, Moldova. One symbol per source ID.
Compare the national map with the individually published section cards.
"""
from collections import Counter,defaultdict
from pathlib import Path
from lxml import html
import json,re,hashlib
D=Path('portal83')
BASE='https://www.resurseminerale.md'
WORK='se exploatează'
FLAGS={WORK:'Reported working','exploatare de rezervă':'Reserve','pregătit pentru exploatare':'Prepared',
       'nu se prevede pentru valorificare':'No development planned','explotare neautorizată':'Flagged by map'}
MINERALS={'nisip':'Sand','argilă nisipoasă':'Sandy clay','argilă':'Clay','calcar':'Limestone','roci de nisip și prundiș':'Sand and gravel',
    'nisip degresant':'Tempering sand','tripoli':'Tripoli','petrol':'Oil','gaz':'Gas','gresie':'Sandstone','argilit':'Argillite',
    'calcar silicios':'Siliceous limestone','ghips':'Gypsum','nisip cuartos':'Quartz sand','granit':'Granite','argilă bentonitică':'Bentonitic clay',
    'diatomit':'Diatomite','lut':'Clay','piatră':'Stone','pietriş':'Gravel','prundiş':'Gravel'}
def clean(s):return ' '.join(s.split())
def text(n):return clean(n.text_content())
def sha(b):return hashlib.sha256(b).hexdigest()
def array(name='map',part='locations'):
    return json.JSONDecoder().raw_decode((D/(name+'.html')).read_text('utf8').split('window.'+part+' = ',1)[1])[0]
def describe(t):
    n=html.fragment_fromstring(t[0],create_parent='div')
    url=n.xpath('.//a/@href')[0]
    k=int(url.split('/quarry_details/')[1].split('/')[0])
    name=text(n.xpath('.//h3')[0])
    stat=n.xpath('.//i[@title]/@title')[0]
    use,ore=re.search('Materie primă: (.*?)Substanță: (.*?)Statut:',text(n)).groups()
    return k,name,use,ore,stat,url

def details(k):
    m=html.fromstring((D/f'q{k}.html').read_text('utf8'))
    [pt]=m.xpath('//*[@id="singleListingMap"]')
    rows=m.xpath('//table[@class="basic-table"]/tr')[1:]
    out=[]
    for n,(r,v) in enumerate(zip(rows[::2],rows[1::2],strict=True),1):
        _,site,offset,flag=map(text,r.xpath('td'))
        p=v.xpath('./td/div/div[1]/p')
        who=text(p[0]).split(':',1)[-1].strip() if 'Compania:' in text(p[0]) else ''
        labels=[text(z)for z in p]
        use=labels[labels.index('Materie primă')+1]
        ore=labels[labels.index('Substanțe Minerale')+1]
        values=[[text(x) for x in z.xpath('td')]for z in v.xpath('.//tbody/tr')]
        out.append(dict(id=k,row=n,site=site,offset=offset,flag=flag,material=use,ore=ore,operator=who,values=values))
    return (pt.get('data-longitude'),pt.get('data-latitude')),out
def group():
    groups=defaultdict(list)
    for t in array():
        k,name,use,ore,stat,url=describe(t)
        assert t[3]==k and url.startswith(BASE+'/ro/quarry_details/'+str(k)+'/')
        groups[k].append(dict(id=k,name=name,material=use,ore=ore,flag=stat,url=url,lon=t[2],lat=t[1]))
    assert len(groups)==711 and sum(map(len,groups.values()))==811
    return groups
def key(t):return (t['material'],t['ore'],t['flag'])
def working():
    return {k:a for k,a in group().items()if any(t['flag']==WORK for t in a)}

# National map positions can mark the locality rather than a pit.
# Keep homonyms with a conflicting district and the Criva border case in the
# documentary layer pending a site plan. No substitution of a nearby place.
HELD={200:'Country polygon conflict',284:'Mereni district conflict',714:'Valea Perjei district conflict'}
def register(put,links):
    links[(D/'map.html').as_posix()]=BASE+'/ro/resources-map'
    inventory=working()
    assert len(inventory)==157 and sum(t['flag']==WORK for a in inventory.values()for t in a)==189
    for k,a in inventory.items():
        t=a[0]
        pt,detail=details(k)
        assert tuple(map(float,pt))==(float(t['lon']),float(t['lat']))
        assert Counter(map(key,a))==Counter(map(key,detail)),k
        if k in HELD:continue
        active=[r for r in detail if r['flag']==WORK]
        [title]={r['site']for r in active}
        src=(D/f'q{k}.html').as_posix()
        links[src]=t['url']
        loc=', '.join(str(r['row'])for r in active)
        prod=', '.join(dict.fromkeys(MINERALS[r['ore']] for r in active))
        raw=', '.join(dict.fromkeys(r['ore']for r in active))
        put('MDQ-'+str(k),'MDQ',float(t['lon']),float(t['lat']),'Moldova',t['name'].split(',')[-1].strip(),
            title+' · locality reference','Reported working in source snapshot',prod,'','Locality reference',
            t['url'],raw,file=src,locator=f'Expert-Grup · excavation {k} · section rows '+loc,
            position='Map locality only. Several sections may share this marker. See source offsets.')

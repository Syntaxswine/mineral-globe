"""Armenian RGF. Map only passing passport and extraction checks. Run in source/occurrences."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,csv,io,json,math,re
from lxml import html
D=Path('portal82')
ROOT=Path('../..')
BASE='https://www.geo-fund.am'
LIST=BASE+'/en/passports_of_mines_and_ore_occurrences?page='
EITI='https://eiti.org/sites/default/files/EITI_final%20report_2023-2024%20-%20ENG%20revised.pdf'
LANG={'rgf':'en','rus':'ru','hy':'hy'}
def sha(b):return hashlib.sha256(b).hexdigest()
def clean(t):return ' '.join(t.split())
def doc(f):return html.fromstring((D/(f+'.html')).read_text('utf8'))
def markers(file):
    out={}
    for x in doc(file).xpath('//*[@data-lat]'):
        t=x.xpath('.//*[@data-url]')[0]
        key=int(t.get('data-url').split('/')[-1])
        assert key not in out
        out[key]=(x.get('data-lng'),x.get('data-lat'),clean(t.xpath('h2')[0].text_content()),
                  clean(t.xpath('p')[0].text_content()),clean(x.xpath('.//span')[0].text_content()))
    assert len(out)==1465
    return out
def catalogue():
    entries=defaultdict(list)
    for i in range(1,95):
        a=doc('pas'+str(i)).xpath('//tr')[1:]
        assert len(a)==(6 if i==94 else 15)
        for j,r in enumerate(a,1):
            name,typ,reg=[clean(t.text_content())for t in r.xpath('td')[:3]]
            url=BASE+r.xpath('.//a/@href')[0]
            assert url.startswith(BASE+'/files/mineral_potential_files/') and url.endswith(('.pdf','.djvu'))
            entries[name].append((i,j,typ,reg,url))
    return entries

# Numeric keys come from the map popups. Metal references use 2024
# site/operator names in 4.2.1 with nonzero extraction in 4.2.2.
# For stone and aggregate the working field on the passport cover controls.
PINS={
 27:('Sotk · central reference','Gold',5,6),
 31:('Meghradzor','Gold, Silver',4,8),
 43:('Karaberd · central reference','Gold',7,9),
 45:('Teghut','Copper, Molybdenum',2,2),
 60:('Shahumyan · polymetallic','Gold, Silver, Copper, Zinc, Lead',5,7),
 76:('Parakar · building stone','Basalt',3,1983),
 81:('Spitakasar','Tuff',3,1983),
 82:('Jrarat','Gravel, Sand',3,1984),
 95:('Parakar · gypsum-bearing rock','Gypsum-bearing rock',3,1991),
 99:('Yeghegnut','Gravel, Sand',3,1999),
 108:('Shenik','Tuff',3,2006),
 109:('Koghbavan','Tuff',3,2006)}
def register(put,links):
    m=markers('rgf')
    a=catalogue()
    links[str((D/'rgf.html').as_posix())]=BASE+'/en'
    links[(D/'eiti.pdf').as_posix()]=EITI
    for k,(name,product,page,work)in PINS.items():
        lon,lat,title,status,_=m[k]
        [(i,j,typ,region,url)]=a[title]
        assert status=='Category mine'
        src=(D/f'p{k}.pdf').as_posix()
        links[(D/f'pas{i}.html').as_posix()]=LIST+str(i)
        links[src]=url
        phrase='2024 · operator reported extraction'if work<100 else str(work)+' passport · worked'
        ref='EITI 4.2.2 row '+str(work) if work<100 else 'Cover · industrial status'
        put('HAY-'+str(k),'HAY',float(lon),float(lat),'Armenia',region,name,phrase,product,'',
            'Deposit reference',url+'#page='+str(page),product,file=src,
            locator=f'RGF {k} · PDF {page}, field 009 · '+ref,position='National map · coarse reference only, not a portal or pit edge')

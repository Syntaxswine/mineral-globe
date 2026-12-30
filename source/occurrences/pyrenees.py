"""Andorran survey tables and the French Salau mine yard. Work in source/occurrences."""
import hashlib,zipfile
from pathlib import Path
import pypdfium2 as pdf
from pyproj import Transformer
D=Path('portal79')
def sha(b):return hashlib.sha256(b).hexdigest()
def url(name):
    # Initial acquisition saves the URL next to the source. Public replays
    # use the previous release's pinned register when that note is absent.
    note=D/(name+'.url')
    if note.exists():return note.read_text(encoding='utf8').strip()
    import csv
    with Path('../../Vugg-regional-sources.csv').open(encoding='utf-8-sig',newline='')as f:
        return next(r['input_or_query']for r in csv.DictReader(f)if r['file']==(D/name).as_posix())
def pages(file,numbers):
    with pdf.PdfDocument(str(D/file))as doc:
        return {i:' '.join(doc[i-1].get_textpage().get_text_range().split())for i in numbers}

# Transcribed from the page images. The OCR joins digits and changes names.
# Each line preserves the printed coordinates, including both ends of ranges.
data="""25|1|Mas d’Alins|527200|16130|-
25|2|Fontaneda|528050|17430|Domestic and construction use at survey date
25|3|Arduix|526500|16500|Domestic use
25|4|Bixessarri|527530|20830|Domestic use
25|5|Escàs|531700|28090|-
25|6|Erts|530170|20700|-
25|7|Mas de Ribafeta|530150|30300|-
25|8|Arinsal|529450|30450|Construction use
25|9|Sornàs|533680|29950|Construction use
25|10|Ansalonga|533090-533150|30360-30513|-
25|11|La Cortinada|533100-532870|30530-31050|Construction use until 1985
25|12|Els Cortals|539500|26510|-
25|13|Canillo|539350|30250|-
27|1|Casa Cotet|528000|15450|Small extraction · text distinguishes old and new workings
27|2|Cal Tolse|529700|17150|Closed 1974
27|3|Rocafort|529840|18900|-
27|4|Bixessarri|528050|20250|Until the 1970s
27|5|Canòlich|527300|19850|-
27|6|Ordino|533010|27900|Gone by 1993
27|7|Vila|536350|25850|Local use
27|8|Lloset Encamp|538800|26850|Extraction described in paragraph below table
29|1|Rocafort|529500|17000|Prospect
29|2|Llumeneres|532000|19600|Prospect
29|3|Oratori d’Aixovall|530420|19990|Prospect
29|4|Corts d’en Rossell|530100|19600|Prospect
29|5|Catolla de la Guineu|528350|19000|Worked
29|6|Roc de Sonders|533800|22650|Prospect
29|7|Llorts|533950|33650|Worked
29|8|Sedornet superior|532800|32570|Worked
29|9|Sedornet inferior|532800|32570|Worked
29|10|Orri Vell|542950|26700|Prospect
29|11|Mener Vell|540400|35720|Worked
29|12|Collada dels Meners|540020|36030|Worked
29|13|Mener nou|539850|36070|Worked
29|A|Camp de Claror|535500|18800|Gossan
29|B|Pic Negre|536300|17400|Gossan
29|C|Basses Roges|535850|19250|Discontinuous
29|D|Torrents de la font Roja|536050|19000|Discontinuous
29|E|Obaga d’Andorra|533500|21800|Discontinuous
29|F|Font ferro del canal Mener|539500|22870|Possible working
29|G|Bosc Negre|532830|21500|Discontinuous
29|H|Canal de torrent pregó|530230|21850|Possible working
29|I|Canal del coll de l’obac|529230|21200|Possible working
29|J|Rocs Negres|540880|26900|Discontinuous
29|K|Roca Negra|538350|32600|Discontinuous
29|L|Coll d’Arenes|537500|33000|Gossan
29|LL|Plana del Grau|532250|31800|Prospect
29|M|Pala Estreta|548260|27820|Discontinuous
29|N|Estanys dels Meners|540350|36330|Prospect
29|O|Coma de Ransol|541550|36380|Discontinuous
29|P|Font de ferro de Ransol|542660|31700|Discontinuous
29|Q|Pala de Sorteny|539600|36070|Prospect"""

def control():
    import shapely as sh,pyogrio as pg
    f=Path('ws-AD.osm.pbf')
    assert sha(f.read_bytes())=='dab3167c7c583dc9efb06a80479b08bbfa322ce56ba18ba0f8ca47e47ca35c0a'
    crs=Transformer.from_crs(4326,32631,always_xy=True).transform
    def proj(b):return sh.transform(sh.from_wkb(b),crs,interleaved=False)
    _,_,g,a=pg.raw.read(str(f),layer='multipolygons',columns=['osm_id'])
    border=proj(g[list(a[0]).index('9407')])
    _,_,g,a=pg.raw.read(str(f),layer='points',columns=['osm_id'])
    museum=proj(g[list(a[0]).index('6657240115')])
    _,_,g,a=pg.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    coarse=proj(g[list(a[0]).index('AD')])
    def test(lon,lat,name):
        if lon=='':return '','','',''
        pos=sh.Point(*crs(lon,lat))
        return border.contains(pos),round(pos.distance(border.boundary),1),coarse.contains(pos),round(pos.distance(museum),1) if name=='Llorts' else ''
    return test
def read_andorra():
    file='and.pdf'
    assert sha((D/file).read_bytes())=='e8813bf7e21e3eb8c1418aced989523a9dc5307a8a3c7697d99ea99e72ab86d1'
    raw=pages(file,[25,27,28,29])
    assert '13 explotacions' in raw[28] and '18 mineralitzacions' in raw[28]
    assert 'zona III' in pages('andgeo.pdf',[33])[33]
    # Turu & Bertran identify the earlier stone inventory's Lambert III grid.
    # The metal table uses comparable numbers but the CRS is inferred there.
    assert sha((D/'stone.pdf').read_bytes())=='16428254d6ed13001f8c675ec00726dc112dc5a5333b8136fa99b7536bfbc173'
    stone=pages('stone.pdf',[3,4,7,8])
    assert 'Lamben III' in stone[3] and '1979' in stone[7]
    xy=Transformer.from_crs(27563,4326,always_xy=True)
    test=control()
    for line in data.splitlines():
        pg,k,name,x,y,reason=line.split('|')
        p=int(pg)
        kind='Tufa' if p==25 else 'Slate' if p==27 else 'Iron, Copper, Lead' if k=='10' else 'Iron, Copper' if k in ('11','12','13')else 'Iron'
        ore={'Iron':'Ferro','Iron, Copper':'Fe-Cu','Iron, Copper, Lead':'Fe-Cu-Pb','Tufa':'Tosca','Slate':'Llosa'}[kind]
        work='Quarry' if p!=29 else 'Open' if k=='10' or k.isalpha()else 'Galleries' if k in ('7','9')else 'Gallery'
        issue='Mineralisation table only' if k.isalpha()else 'Range · no single reference' if '-'in x else 'Use or extraction not specified' if reason=='-' else ''
        lon=lat=''
        if '-'not in x:lon,lat=(round(v,6)for v in xy.transform(int(x),int(y)))
        inside,distance,world,llorts=test(lon,lat,name)
        # Preserve blank use cells as printed. Resolve them against the actual
        # field descriptions and the paragraph below the summary table.
        note=''
        if p==25 and k=='4':
            issue='Village coordinate only'
            note='Oral report · extraction locality uncertain'
        if p==25 and k=='3':
            issue='Spanish locality · domestic suitability only'
        if p==25 and k=='11':note='Two positions · no individual identification of the 1985 working'
        if p==27 and k=='1':
            issue='Spanish pair · mapped separately from 1995'
            note='CTE-1 and CTE-2 · summary coordinate is the new quarry'
        if p==27 and k in ('3','5'):
            issue=''
            note='Rocafort · cable haulage, closed' if k=='3' else 'Two slate workings · one reference'
        if p==27 and k=='7':note='Local recovery from dumps only in 1995'
        if p==27 and k=='6':note='Road widening in 1993 · near destruction in 1995 account'
        if p==25 and k=='8':note='Oral account of destruction during road construction'
        if not issue and not inside:issue='Outside detailed border · original grid retained'
        site='' if issue else 'ADR-'+pg+k.zfill(2)
        first=(3 if int(k)<=4 else 4) if p==25 else (7 if int(k)<=3 else 8) if p==27 else None
        for v in [*x.split('-'),*y.split('-')]:
            assert v in raw[p].replace(' ','')
            if first:assert v in stone[first].replace(' ','')
        yield dict(site=site,page=p,label=k,name=name,x=x,y=y,material=ore,commodity=kind,form=work,
                   statement=reason,held=issue,followup=note,grid='Lambert III · EPSG:27563' if first else 'Inferred EPSG:27563',lon=lon,lat=lat,
                   inside_AD_9407=inside,border_m=distance,inside_AD_world=world,museum_m=llorts,
                   page_sha256=sha(raw[p].encode()),url=url(file)+'#page='+pg,earlier=url('stone.pdf')+'#page='+str(first) if first else '')

def cotet():
    import shapely as sh,spain_review
    with zipfile.ZipFile('es-ign.zip')as f:
        code,name,area=next(v for v in spain_review.units(f,'4th')if v[0]=='34092525239')
    assert name=='les Valls de Valira'
    test=control()
    proj=Transformer.from_crs(27563,4326,always_xy=True)
    for key,work,x,y in [('CTE-1','vell',527750,15400),('CTE-2','nou',528000,15450),('','Arduix',526500,16500)]:
        lon,lat=(round(v,6)for v in proj.transform(x,y))
        assert area.contains(sh.Point(lon,lat))
        inside,distance,world,_=test(lon,lat,work)
        assert not inside and world
        pg=7 if key else 3
        raw=pages('stone.pdf',[pg])[pg]
        assert str(x)+'-'+str(y) in raw.replace(' ','')
        yield dict(site=key,name='Cal Cotet · lloser '+work if key else work,printed_x=x,printed_y=y,
                   crs='EPSG:27563',longitude=lon,latitude=lat,inside_IGN=code,municipality=name,
                   outside_AD_m=distance,world_AD=world,decision='Slate quarry'if key else 'Held · domestic use alone',
                   pdf_page=pg,url=url('stone.pdf')+'#page='+str(pg),page_sha256=sha(raw.encode()))

def register(put,links,table):
    items=list(read_andorra())
    assert len(items)==52 and sum(bool(r['site']) for r in items)==23
    assert [r['site']for r in items if r['site']and not r['inside_AD_world']]==['ADR-2911','ADR-2912','ADR-2913']
    table('Vugg-Pyrenees-Andorra.csv',items)
    for file in ['and.pdf','andgeo.pdf','stone.pdf','iem.pdf','couflens.pdf','llorts.pdf','llorts.html','ransol.html','cabana.html','auction20.html','bukauct.html','w21.html']:
        links[(D/file).as_posix()]=url(file)
    for r in items:
        if not r['site']:continue
        label=r['label']
        status='Historical prospect · production unproven' if r['statement']=='Prospect' else 'Historical working' if r['page']==29 else 'Historical stone use'
        shared=' Both Sedornet levels have this same printed point.' if r['site'] in ('ADR-2908','ADR-2909')else ''
        put(r['site'],'ADR',r['lon'],r['lat'],'Andorra','',r['name'],status,r['commodity'],'',r['form'],r['url'],r['material'],
            file='portal79/and.pdf',locator=f"Andorra · p. {r['page']} · row {label}",
            position='Approximate survey point · '+r['grid']+'.'+shared,
            pyr=[r['x'],r['y'],r['followup'] or r['statement'],r['inside_AD_world'],r['earlier']])
    border=list(cotet())
    table('Vugg-Pyrenees-border.csv',border)
    for r in border[:2]:
        put(r['site'],'CTE',r['longitude'],r['latitude'],'Spain','Alt Urgell',r['name'],'Historical slate quarry',
            'Slate','','Quarry',r['url'],'Llosa',file='portal79/stone.pdf',locator='Turu & Bertran · §4.2 · no. 1 · PDF 7',
            position='Lambert III · EPSG:27563 · inside Spanish IGN municipality 34092525239.',
            pyr=[str(r['printed_x']),str(r['printed_y']),r['outside_AD_m']])
    s=pages('iem.pdf',[22])[22]
    assert 'Coordonnées Lambert II étendu (carreau 1230) : X : 506 867 Y : 1 749 349' in s
    assert 'Mine de Salau / Ancienne Mine d’Anglade' in s
    a,b=Transformer.from_crs(27572,4326,always_xy=True).transform(506867,1749349)
    put('SLA-1','SLA',round(a,6),round(b,6),'France','Ariège','Salau · Anglade, carreau 1230','Former mine · surface yard',
        'Tungsten','','Mine yard',url('iem.pdf')+'#page=22','Scheelite · MPY1449',file='portal79/iem.pdf',
        locator='BRGM/RP-60674-FR · §2.3.1 · printed 21 · PDF 22',position='Lambert II étendu · EPSG:27572. Surface reference, no underground sample position.',
        pyr=['506867','1749349','Survey yard · compare the two USGS coordinates'])

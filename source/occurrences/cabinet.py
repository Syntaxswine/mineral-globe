"""Build the public type-specimen and field sheets. Run from source/occurrences.
The workbook stays immutable. A catalogue row is a reference to material, not an
operation, and a paper about host rock cannot establish the chemistry of a fluid.
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import re, csv, hashlib, json, subprocess
import openpyxl
from pyproj import Transformer
from lux_sites import D, url, collect
import yearbook
root=Path('../..')

def reference(name,n):
    return url(name+'.pdf')+'#page='+str(n)

@lru_cache(None)
def pages(name):
    raw=subprocess.check_output(['pdftotext','-layout',str(D/(name+'.pdf')),'-'])
    return raw.decode().replace('\r','').split('\f')

def sources():
    papers={'admin.zip':'ACT Luxembourg · national and commune boundaries in LUREF · CC0',
        'border.json':'ACT Luxembourg · Limites administratives · metadata',
        'p.json':'Géoportail · Quarries in Activity · CC0 metadata',
        'q.json':'Géoportail · Surface of Active Quarries · CC0 metadata',
        'm.json':'Géoportail · Metallic Minerals · CC0 metadata',
        'ct.json':'Simon Philippo · Catalogue of Type Mineral Specimens · CC0 metadata',
        'p.gml':'Quarries in Activity · INSPIRE · mine and occurrence pairs',
        'q.gml':'Surface of Active Quarries · INSPIRE · outlines',
        'm.gml':'Metallic Minerals · INSPIRE · mine and occurrence pairs',
        'ct.xlsx':'CTMS 21b · Sheet1 and deposit letter · CC0',
        'ct.pdf':'CTMS · companion PDF edition · CC0',
        'biv.pdf':'Philippo et al. (2020) · Eur. J. Mineral. 32, 449–455 · 10.5194/ejm-32-449-2020 · CC BY 4.0',
        'ima93.pdf':'Bosi et al. · CNMNC Newsletter 93 · 10.5194/ejm-38-629-2026 · CC BY 4.0',
        'ima84.pdf':'Bosi et al. · CNMNC Newsletter 84 · 10.5194/ejm-37-249-2025 · CC BY 4.0',
        'ard.pdf':'Darimont · Ann. Soc. Géol. Belgique 109 (1986), 587–601 · May 1987 printing · page images',
        'n49.pdf':'Philippo (ed.) · Ferrantia 49 (2007) · Stolzembourg and Goesdorf',
        'eis.pdf':'Dejonghe · Ferrantia 94 · geology of Éislek, §§9.3–9.5'}
    return [dict(file=f,credit=t,source=url(f),bytes=(D/f).stat().st_size,
                 sha256=hashlib.sha256((D/f).read_bytes()).hexdigest(),retrieved_utc=(D/(f+'.time')).read_text().strip())
            for f,t in papers.items()]

# Use the explicit compass letters. Discard multi-point and incomplete strings.
# Some superscript prime characters in the source resemble additional digits.
angle=r"(\d{1,3}(?:\.\d+)?)\s*°(?:\s*(\d{1,2}(?:\.\d+)?)\s*'(?:\s*(\d{1,2}(?:\.\d+)?)\s*'')?)?"
before=re.compile(r'(?<![A-Za-z])([NSEW])\s*'+angle+r'(?![\d.°\']|\s*[\d\'])')
after=re.compile(r'(?<![\d.])'+angle+r'\s*([NSEW])(?![A-Za-z])')

def interpret(raw):
    s=raw.translate(str.maketrans({'′':"'",'″':"''",'’':"'",'”':"''",'"':"''",'º':'°'}))
    if '°' not in s:return None,'No degree sign'
    if s.count('°')!=2:return None,'Incomplete or multiple degrees'
    parts=before.findall(s)
    if len(parts)!=2:
        parts=[(h,d,m,z)for d,m,z,h in after.findall(s)]
    if len(parts)!=2:return None,'Incomplete or ambiguous notation'
    values={}
    for hemisphere,d,m,z in parts:
        if (m and '.' in d)or(z and '.' in m)or float(m or 0)>=60 or float(z or 0)>=60:
            return None,'Invalid DMS'
        val=float(d)+float(m or 0)/60+float(z or 0)/3600
        axis='y' if hemisphere in 'NS' else 'x'
        if val>(90 if axis=='y' else 180)or axis in values:return None,'Invalid axes'
        values[axis]=round(-val if hemisphere in 'SW' else val,7)
    return (values['x'],values['y']),''

def newsletter():
    # Names and row-level locators independently read from the journal, not generated from IMA numbers.
    a=[
     (6950,1,'Proxicosahedrite','2023-077c','IT','Mt Gariglione · micrometeorite','39 07 55 N 16 40 12 E','Bari 19/nm','Micrometeorite, no working.'),
     (9157,2,'Wusiheite','2025-083a','CN','Wusihe lead–zinc deposit','29 16 27 N 102 53 23 E','GMCTM2026004','Sheet1 drops the suffix a. Deposit letter and article agree.'),
     (1142,2,'Bromammoniac','2025-103a','US','Hope Ranch · burning shale vent','34 24 35.2 N 119 45 59.1 W','77410, 77411','Natural vent, no mine inferred.'),
     (8715,2,'Usagreite','2026-018','ES','Mariquita mine · 20 m level','38 21 23 N 6 11 03 W','CM35010, CM35011','Level reported. No underground geometry inferred.'),
     (200,2,'Aluminomacfallite','2026-019','JP','Kokuriki mine','43 99 62 N 143 94 27 E','NSM-M54121','Minutes and seconds out of range. Do not reinterpret as decimal degrees.'),
     (4903,3,'Lincioite','2026-020','IT','Lagoscuro mine','44 28 35 N 8 51 35 E','20085, MO486, P1P 15/2026','Three repositories listed in the paper.'),
     (9130,3,'Wolfgangpauliite','2026-023','FR','Bois Noirs-Limouzat mine','45 57 49 N 3 43 25 E','MGL111261','The workbook lists additional cotypes. This notice only confirms 111261.'),
     (None,3,'Sainzbarandaite','2026-024','CN','Qinglong mine','25 40 24 N 105 10 24 E','MSM39517, 77447','No matching name or IMA number in this Sheet1 edition.'),
     (7335,3,'Rozhdestvenskayaite-(Fe)','2026-025','CN','Bianjiadayuan deposit','43 31 24 N 118 03 45 E','GMCTM2026005','Deposit reference. Material details continue on p. 632.'),
     (1391,4,'Carolinaite','2026-001','US','Redmond mine','35 40 55 N 83 00 56 W','77407, 77408, 77409, CM35013','Two collections. No portal inferred.'),
     (8753,4,'Vallettaite','2026-026','IT','Valletta mine','44 23 54 N 7 05 37 E','MCMGPG-H2026-001','Catalogue punctuation differs.'),
     (3837,4,'Hydroxylpaulkerrite','2026-028','DE','Hühnerkobel pegmatite mine','49 03 06 N 13 10 10 E','MSM39518, 77448','The paper lists a second collection.'),
     (3036,4,'Gambatesaite','2026-029','IT','Gambatesa mine','44 21 34 N 9 26 59 E','77450, 77451, 77452','Sheet1 duplicates Aluminomacfallite’s number. See also p. 633 for the catalogue numbers.')]
    out=[]
    for row,n,name,ima,iso,place,coord,ids,note in a:
        words=coord.split()
        d,m,s,u,e,t,b,v=words
        raw=f"{u}{d}°{m}'{s}'', {v}{e}°{t}'{b}''"
        xy,reason=interpret(raw)
        assert bool(xy)==(row!=200)
        out.append(dict(sheet_row=row,name=name,ima=ima,code=iso,locality=place,coordinates=coord,inside='',
            longitude=xy[0] if xy else None,latitude=xy[1] if xy else None,hold=reason,
            catalogue=ids,note=note,printed=n+628,source=reference('ima93',n)))
    return out

def table(name):
    with (root/f'Vugg-{name}.csv').open(encoding='utf-8-sig',newline='') as src:
        return list(csv.DictReader(src))

def catalogue(news):
    meta=json.loads((D/'ct.json').read_bytes())
    assert meta['license']=='cc-zero'
    for f in ['ct.xlsx','ct.pdf']:
        assert any(item['url']==url(f) and item['filesize']==(D/f).stat().st_size for item in meta['resources'])
    book=openpyxl.load_workbook(D/'ct.xlsx',read_only=True,data_only=True)
    assert book.sheetnames==['Sheet1','deposit letter']
    # Match by the complete shared record except for IMA n°. Sheet order differs.
    letters={}
    holds=[]
    for i,t in enumerate(book.worksheets[1].iter_rows(min_row=4,values_only=True),4):
        if not any(t):continue
        if not t[2]:
            assert i==9471
            holds.append(dict(sheet='deposit letter',row=i,reason='No mineral name',content=json.dumps(t,ensure_ascii=False)))
            continue
        k=(t[0],t[2],*t[4:])
        assert k not in letters
        letters[k]=(i,t[1])
    rows=[]
    countries=table('country-coverage')
    labels={r[c].casefold():r['code']for c in ('name','source_label')for r in countries if r[c]}
    labels.update({'usa':'US','great britain':'GB','republic of the congo':'CG','democratic republic of the congo':'CD',
                   'palestine':'PS','antarctica (east)':'AQ','east antarctica':'AQ',
                   'kyrgystan':'KG','kyrghyzstan':'KG','kirgizia':'KG','tadjikistan':'TJ',
                   'tadzhikistan':'TJ','republic of tajikistan':'TJ','kazahkstan':'KZ',
                   'slovaquia':'SK','north korea':'KP','republic of korea (south)':'KR','saint helena':'SH',
                   'republic of fiji':'FJ','burma (myanmar)':'MM','malagasy republic':'MG',
                   'bosnia and hercegovina':'BA','zambia (northern rhodesia)':'ZM','ukraina':'UA'})
    # A country lead is always taken from the type locality, never the depository.
    leads={}
    for i,t in enumerate(book.worksheets[0].iter_rows(min_row=3,values_only=True),3):
        if not any(t):continue
        if not t[2] or t[2]=='Name':
            assert i in (5862,9468)
            holds.append(dict(sheet='Sheet1',row=i,reason='Repeated header' if t[2] else 'No mineral name',content=json.dumps(t,ensure_ascii=False)))
            continue
        no,ima,name,year,authors,publication,locality,institution,where,letter,role,accession,remark=t
        j,second=letters.pop((no,name,*t[7:]))
        lead=None
        if locality:
            if locality not in leads:
                place=re.split(r'\s*[-,–—]\s*',locality.strip(),1)[0].casefold()
                # E.g., a country with a hyphenated name must be matched in full.
                whole=re.split(r'\s+[-–—]\s+',locality.strip(),1)[0].casefold()
                code=labels.get(whole,labels.get(place,''))
                words=re.findall(r'\b(?:mines?|quarr(?:y|ies)|adit|shaft|pit|colliery)\b',locality,re.I)
                xy,reason=interpret(locality)
                leads[locality]=dict(key=i,locality=locality,code=code,working=','.join(sorted({v.lower() for v in words})),
                    longitude=xy[0] if xy else None,latitude=xy[1] if xy else None,inside='',hold=reason,review='')
            lead=leads[locality]['key']
        rows.append(dict(row=i,number=no,ima=ima,name=name,year=year,authors=authors,publication=publication,place=lead,
            institution=institution,institution_country=where,deposit=letter,kind=role,accession=accession,comments=remark,
            letter_row=j,letter_ima=second,conflict=ima!=second))
    book.close()
    assert not letters and len(rows)==9462 and [a['row'] for a in rows if a['conflict']]==[3036,7779,9157]
    empty={r['row']:r['name'].casefold() for r in rows if not r['place']}
    assert set(empty)=={r['sheet_row']for r in news if r['sheet_row']}|{2800}
    assert all(empty[r['sheet_row']]==r['name'].casefold() if r['sheet_row']else not any(
        a['name'].casefold()==r['name'].casefold()or a['ima']==r['ima']for a in rows)for r in news)
    geo=[t for t in [*leads.values(),*news] if t['latitude'] is not None]
    probes=[[a['longitude'],a['latitude'],'','',None,None,None,str(i)]for i,a in enumerate(geo)]
    _,_,audit=yearbook.spatial(probes,countries)
    for check in audit:
        a=geo[int(check['id'])]
        a['inside']=check['point_code']
        if not a['inside']:a['hold']=check['reason']
        elif not a['code']:a['hold']='No unique country label'
        elif a['inside']!=a['code']:a['hold']='Different label'
    assert len(geo)==len(audit)
    bivels=next(p for p in leads.values() if p['key']==5048)
    assert bivels['inside']=='DE' and bivels['code']=='LU' and 'Bivels' in bivels['locality']
    assert (bivels['longitude'],bivels['latitude'])==(6.1780556,49.9522222)
    p=pages('biv')[1]
    assert all(k in p for k in ('FD040','21302','Bivels','tunnel'))
    check=local_checks([(5048,'Bivels',bivels['longitude'],bivels['latitude'],'LU')],{5048:dict(point_code='DE')})[0]
    assert check['national'] and check['commune']
    bivels.update(hold='',review='ACT · '+check['commune']+' · '+str(check['border_m'])+' m inside LU · EJM 32 p. 450')
    bycode=defaultdict(Counter)
    for a in leads.values():
        c=bycode[a['code']]
        c['places']+=1
        c['working']+=bool(a['working'])
        c['mapped']+=not a['hold']
        c['mapped_working']+=bool(a['working'] and not a['hold'])
    lookup={v['key']:v for v in leads.values()}
    for a in rows:bycode[lookup.get(a['place'],{}).get('code','')]['rows']+=1
    counts=[]
    for row in countries+[dict(code='',name='Unassigned',public_records=None)]:
        k=row['code']
        c=bycode[k]
        counts.append(dict(code=k,country=row['name'],mine_records=int(row['public_records'])if k else None,
                           references=c['rows'],descriptions=c['places'],mapped=c['mapped'],working_words=c['working'],
                           mapped_working=c['mapped_working'],unplaced=c['places']-c['mapped']))
    return dict(specimens=rows,places=list(leads.values()),countries=counts,excluded=holds)

def local_checks(points,change):
    import pyogrio,shapely as sh,zipfile,io
    meta=json.loads((D/'border.json').read_bytes())
    assert meta['license']=='cc-zero' and any(t['url']==url('admin.zip') and t['filesize']==(D/'admin.zip').stat().st_size for t in meta['resources'])
    path='/vsizip/'+(D/'admin.zip').resolve().as_posix()+'/LIMADM_'
    a,_,national,_=pyogrio.raw.read(path+'PAYS.shp')
    c,_,communes,values=pyogrio.raw.read(path+'COMMUNES.shp',columns=['COMMUNE'])
    assert a['crs']==c['crs']=='EPSG:2169' and len(national)==1 and len(communes)==100
    country=sh.from_wkb(national[0])
    units=sh.from_wkb(communes)
    assert sh.is_valid(country) and all(sh.is_valid(units))
    ph=Transformer.from_crs(4326,2169,always_xy=True)

    out=[]
    for key,name,x,y,k in points:
        p=sh.Point(*ph.transform(x,y))
        inside=country.contains(p)
        names=[values[0][i]for i in sh.contains(units,p).nonzero()[0]]
        out.append(dict(site=key,name=name,longitude=x,latitude=y,label=k,world=change.get(key,{}).get('point_code',k),
                    national=inside,commune=' | '.join(names),border_m=round(country.boundary.distance(p),1),source=url('admin.zip')))
    return out

def boundary(rows):
    import io,zipfile
    change={t['id']:t for t in table('point-review') if 'LU' in [t['point_code'],t['source_code']]}
    points=[(t['site'],t['name'],t['longitude'],t['latitude'],'LU') for t in rows]
    with zipfile.ZipFile('mrds.zip')as z,io.TextIOWrapper(z.open('mrds.csv'),encoding='utf-8-sig',errors='replace',newline='')as stream:
        for t in csv.DictReader(stream):
            if t['country']=='Luxembourg' and t['dev_stat']in ('Producer','Past Producer'):
                if t['oper_type'] in ('Processing Plant','Well','Geothermal') or t['prod_size']=='N':continue
                points.append((t['dep_id'],t['site_name'],float(t['longitude']),float(t['latitude']),'LU'))
    points.extend((k,t['name'],float(t['longitude']),float(t['latitude']),t['source_code'])for k,t in change.items()if t['point_code']=='LU')
    assert len(points)==28
    return local_checks(points,change)


# Facsimile transcription. Decimal punctuation anglicised. "_" represents a blank.
STATIONS="""QR1 Fumay 63/1-2 173.3 76.2
QR2 Revin 63/1-2 170.2 69.5
QR3 Mairupt France _ _
QR4 Nohan 63/7-8 182.2 64.7
QR5 Charmaie 63/7-8 184.6 65.2
QR6 Rayères 63/7-8 184 66.3
QR7 Ste_Marie 65/1-2 226.5 68.3
QR8 Serpont 65/3-4 220.2 71
QR9 Remagne 65/1-2 229.8 74.5
QR10 Lorette 65/1-2 229.8 75.15
QR11 Moircy 65/1-2 230 77.3
QR12 Bastogne 60/7-8 247.9 78.4
QN13 Poix_St_Hubert 59/7-8 216.2 78.9
QN14 Ortho 60/1-2 238.2 89.1
QN15 Nisramont 60/3-4 242.9 92.9
QN16 Martelange 65/7-8 248.6 59.1
QS17 Regné 55/7-8 252.4 105.2
QS18 Colanhan 55/7-8 253.2 107.2
QS19 Bihain 55/7-8 253.5 103.9
QS20 Ottré 55/7-8 255.2 104.85
QS21A Salm 55/5-6 259.9 107.4
QS21B Salm 55/5-6 259.5 106.1
QS22 Bovigny 55/5-6 261.8 102.9
QS23 Petit_Thier 56/1-2 263 110.5
QS24A Recht 56/1-2 270.5 115
QS24B Recht 56/1-2 269 115.1
QS25 Neidingen 56/3-4 275.2 109
QS26 Lienne 55/3-4 247 _
QS27 Helle 43/7-8 275.5 139.15"""
RAMAN="""QS17 .30,.70,nd,1,Dh .26,.74,nd,1,Bu .26,.74,nd,1,Bu nd,nd,nd,1,Dh nd,nd,nd,2,Bu
QS18 nd,nd,nd,2,Bu
QS19 .4,.6,nd,1,Dh .92,.07,.004,1,Dh nd,nd,nd,1,Dh
QS20 .25,.75,nd,1,Dh .60,.40,nd,1,Dh .80,.20,nd,1,Dh .70,.30,nd,1,Dh .38,.62,nd,1,Dh nd,nd,nd,3,Dh
QS21 .78,.22,nd,1,Dh .78,.22,nd,1,Dh .79,.21,nd,1,Dh .76,.24,nd,1,Dh .76,.24,nd,1,Dh nd,nd,nd,3,Dh
QS23 .58,.42,nd,1,Bu .55,.45,nd,1,Bu
QS24A .58,.42,nd,1,Bu .45,.55,nd,1,Bu .51,.49,nd,1,Bu .57,.43,nd,1,Bu .58,.42,nd,1,Bu nd,nd,nd,1,Bu
QS24B nd,nd,nd,3,Bu
QS26 .69,.31,nd,1,Bu nd,nd,nd,2,Bu
QR1 nd,nd,nd,3,Dh
QR2 nd,nd,nd,3,Dh
QR3 nd,nd,nd,2,Dh
QR4 nd,nd,nd,2,Dh
QR7 .46,.54,nd,1,Dh nd,nd,nd,1,Dh
QR8 nd,nd,nd,4,Dh
QR9 nd,nd,nd,6,Bu
QR12 .71,.26,.03,1,Dh .57,.39,.04,1,Dh .60,.34,.06,1,Bu .03,.96,.01,1,Bu .39,.56,.05,1,Bu .44,.52,.04,1,Bu .05,.93,.02,1,Bu 0,.99,.01,1,Bu .03,.95,.02,1,Bu 0,.99,.01,1,Bu 0,.99,.01,1,Bu
QN13 nd,1,nd,5,Bu .27,.73,nd,1,Bu nd,nd,nd,2,Bu nd,nd,nd,3,Dh
QN14 .21,.76,.03,1,Dh .18,.82,nd,1,Dh .27,.72,.01,1,Dh .17,.76,.07,1,Bu nd,nd,nd,3,Dh
QN15 .16,.82,.02,1,Dh .15,.83,.02,1,Bu nd,nd,nd,4,Dh nd,nd,nd,3,Bu"""
MIXED="""QS17
-61 sub .60 .86 90.0 2.4 1.1 6.5 .14 .66 300 41
-61 -50G .40 .80 85.0 2.2 2.6 10.2 .12 .47 260 50
-60 sub .25 .83 79.9 2.1 3.0 15.0 .09 .32 375 83
-62.5 -62G .60 .85 89.2 2.3 1.3 7.2 .16 .66 210 35
-59 +14L .50 .16 76.7 2.0 17.9 3.4 .61 .81 70 29
-65 -20L .30 .50 54.0 1.4 22.3 22.3 .59 .71 69 41
QS19
-58 +21L .35 .12 67.9 1.4 27.0 3.7 .55 .71 75 35
-58 +9L .50 .11 73.8 1.5 22.0 2.7 .76 .88 54 27
-58 +21L .82 .12 93.2 1.9 4.4 0.6 .55 .92 77 21
-58 +21L .40 .12 72.7 0.8 23.4 3.2 .55 .73 77 33
-58 +21L .30 .12 63.1 1.0 31.6 4.3 .55 .69 77 39
QS20
-58 -8L .90 .088 95.0 1.0 3.7 0.3 .90 .99 46 19
-60.5 sub .15 .85 64.3 6.4 4.4 24.9 .09 .23 320 106
QS21
-59 +7L .50 .15 74.2 1.5 20.7 3.6 .73 .86 55 27
-59 +12G .60 .23 89.3 1.8 6.9 2.0 .31 .72 134 28
-60 +10L .60 .22 82.9 1.7 12.0 3.4 .58 .83 72 26
-58.5 +12.5L .30 .13 58.6 1.2 35.0 5.2 .66 .76 60 35
-61 +12L .33 .28 65.4 1.3 23.9 9.4 .51 .67 80 39
-58.5 +10L .20 .12 43.9 0.9 48.6 6.6 .71 .77 57 40
-59 +10L .40 .15 67.7 1.3 26.2 4.6 .67 .80 60 31
-58.5 +10L .50 .13 74.8 1.5 20.6 3.1 .71 .86 57 27
-59 +10L .60 .15 82.1 1.3 14.1 2.5 .67 .87 60 25
-56.5 +15L 0 0 _ _ 100.0 _ .81 .81 54 54
-61 -45G 0 .76 _ _ 24.0 76.0 .13 .13 250 250
QS23
-60 -12L .15 .18 30.6 0.6 56.4 12.4 .86 .88 46 37
-57 +7L .50 .05 72.7 1.5 24.5 1.3 .84 .92 50 26
-62 -62L .60 .23 73.6 1.5 19.2 5.7 1.06 1.02 37 23
QS24
-59.5 +9G .15 .285 52.8 0.8 33.2 13.2 .31 .41 130 70
-59.5 +4L .15 .175 34.4 0.5 53.7 11.4 .73 .77 55 42
-60.5 +11L .30 .27 63.2 1.0 26.1 9.6 .49 .64 80 40
-60 -5L .85 .19 92.6 1.5 4.8 1.1 .78 .97 52 20
-60.5 +5G .15 .34 48.0 0.7 33.8 17.5 .36 .46 103 61
-60 +6L .15 .21 35.9 0.6 50.2 13.3 .66 .71 61 45
-58 +9L .40 .10 66.0 1.1 29.6 3.3 .76 .86 54 30
-58 +15L .10 .11 27.9 0.4 63.8 7.9 .65 .69 62 50
-60 +15.5L .10 .20 32.0 0.5 54.0 13.5 .50 .55 80 60
-60 +15.5L .30 .20 64.0 1 28.0 7.0 .50 .65 80 50
-61 -20G .15 .58 58.4 0.9 17.1 23.6 .19 .31 180 84
-60 -20G 0 .55 0 0 45.0 55.0 .15 .15 250 250
-60.5 -15G .10 .53 48.2 0.8 24.0 27.0 .19 .27 180 101
-60.5 -15G .40 .53 83.9 1.3 6.9 7.9 .19 .51 180 42
-72 sub .20 .80 31.4 0.5 13.6 54.5 .65 .72 45 36
-59.5 +5L .23 .175 47.8 0.8 42.5 8.9 .71 .78 58 38
-58 +9L .30 .10 55.9 0.9 38.9 4.3 .76 .83 54 34
-60.5 +15L .15 .20 30.3 0.5 55.4 13.8 .50 .58 80 61
-60 +6L .20 .19 40.1 0.7 48.0 11.2 .66 .73 61 43
-61 +10L .20 .25 50.8 0.8 36.3 12.1 .54 .63 80 48
QS25
-57 +23L .85 .05 94.6 0.9 4.3 0.2 .64 .95 70 20
-57 +19L .80 .047 92.3 0.9 6.5 0.3 .70 .94 60 21
-56.6 +23L .85 0 94.2 0.9 4.9 0 .72 .96 65 20
QR12
-59.5 -25G .25 .56 80.5 1.3 8.0 10.2 .12 .34 310 71"""
NITROGEN=[
 ('b',-146,'L',-83.6,'.96','.03','.01'),('c',-150,'L',-80.5,'.93','.06','.01'),
 ('d',-145,'G',None,'.99','0','.01'),('e',-144,'G',None,'.96','.02','.02'),
 ('f',-145.5,'',None,'.99','0','.01'),('g',-145.4,'L',None,'.99','0','.01')]
STOLZ=[(-25,144),(-25,143),(-26,153),(-24,151),(-23,None),(-27,148),(-28,156),
       (-23,None),(-25,152),(-24,154),(-27,148),(-28,150),(-27,148),(-23,None),
       (-24,148),(-26,152),(-25,150),(-23,140)]

def fluids():
    geo=Transformer.from_crs(31370,4326,always_xy=True)
    stations=[]
    for i,line in enumerate(STATIONS.splitlines(),1):
        sample,name,sheet,x,y=line.split()
        lon=lat=None
        if '_' not in (x,y):
            lon,lat=map(lambda n:round(n,5),geo.transform(float(x)*1000,float(y)*1000))
            assert 4<lon<6.5 and 49<lat<51
        stations.append(dict(row=i,sample=sample,locality=name.replace('_',' '),sheet=sheet,
           lambert_x=x.strip('_'),lambert_y=y.strip('_'),trial_lon=lon,trial_lat=lat,
           reference_material=sample in ('QR2','QR3','QR7','QS27'),source=reference('ard',5)))
    raman=[]
    numbers=Counter()
    for line in RAMAN.splitlines():
        sample,*items=line.split()
        side='left' if sample.startswith('QS') else 'right'
        for item in items:
            co,n,ch,t,op=item.split(',')
            numbers[side]+=1
            raman.append(dict(column=side,row=numbers[side],sample=sample,Z_CO2=co,Z_N2=n,Z_CH4=ch,
                trials=int(t),operator=op,source=reference('ard',8)))
    mixed=[]
    for line in MIXED.splitlines():
        if line.startswith('Q'):
            sample=line
            offset=0
            continue
        tf,th,v,z,w,na,co,n,d,D,vb,Vb=[s.strip('_')for s in line.split()]
        xs=[w,na,co,n]
        residual=round(sum(map(float,xs))-100,3) if all(xs) else None
        mixed.append(dict(row=len(mixed)+1,sample=sample,letter=chr(97+offset),
           Tf_CO2_C=tf,Th_CO2_C_phase=th,v_H2O=v,Z_N2=z,X_H2O_pct=w,X_NaCl_pct=na,X_CO2_pct=co,X_N2_pct=n,
           d=d,D=D,vbar_cm3=vb,Vbar_cm3=Vb,X_sum_minus_100=residual,source=reference('ard',9)))
        offset+=1
    nitrogen=[dict(sample='QR12',letter=k,Th_N2_C=th,phase=ph,Tf_CO2_C=tf,Z_N2=n,Z_CO2=co,
                Z_CH4=ch,source=reference('ard',11))for k,th,ph,tf,n,co,ch in NITROGEN]
    stolz=[dict(row=i,host='Ankerite' if i<=14 else 'Quartz',final_melting_C=t,homogenization_C=h,
            source=reference('n49',93))for i,(t,h)in enumerate(STOLZ,1)]
    return dict(stations=stations,raman=raman,mixed=mixed,nitrogen=nitrogen,stolz=stolz)

def growth():
    # Directions belong to the indicated material or model. Do not topologically sort across samples.
    records=[
      ('Fléssen','LUX-2','Quartz','Siderite','Coating','§6.1.3.2',
       'Siderite locally coats palisade quartz on the walls. Massive chalcopyrite between the walls gives no further order.',59),
      ('Riedgerbësch','LUX-3','Pyrite','Chalcopyrite','Nucleation','§7.3.4 · Fig. 7.25',
       'The authors identify pyrite cores in chalcopyrite from photographs and electron microprobe points.',77),
      ('Riedgerbësch','LUX-3','Chalcopyrite','Chalcocite group and covellite','Replacement','§§7.3.3–4 · Fig. 7.25',
       'Enrichment rims and veinlets cut chalcopyrite. Digenite is reported by XRD. No order among the products.',77),
      ('Stolzembourg','LUX-648','Carbonates','Quartz','District interpretation','§9.2',
       'Typical wall sequence in the authors’ model. Individual veins vary, including the Fléssen coating.',94),
      ('Stolzembourg','LUX-648','Quartz','Sulphides','District interpretation','§9.2',
       'Late metal-bearing fluids use remaining openings in the model. No inclusion number is tied to that pulse.',94),
      ('Goesdorf','LUX-631','Fractured pyrite','Stibnite','Cement','Discussion · right column',
       'Stibnite cements fractures in pyrite. Quartz and stibnite also occupy pressure shadows. Their relative order there is open.',145),
      ('Bivels','','Dolomite','Luxembourgite','Substrate','§§2–3 · Fig. 1',
       'Fibres on dolomite in tunnel spoil. Siderite is associated. FD040 and 21302 are parts of the type sample, not two mines.',2)]
    return [dict(place=p,site=k,earlier=a,later=b,basis=c,locator=l,evidence=e,source=reference('biv' if p=='Bivels' else 'n49',n))
            for p,k,a,b,c,l,e,n in records]

def build():
    sites,outlines=collect()
    news=newsletter()
    return dict(sources=sources(),sites=sites,outlines=outlines,boundary=boundary(sites),
                growth=growth(),newsletter=news,**fluids(),**catalogue(news))

def safe(value):
    if isinstance(value,str) and value.lstrip().startswith(('=','+','@','-')):
        if not re.fullmatch(r'[+-]\d+(?:\.\d+)?',value):
            return "'"+value
    return value

def serialized(t):
    compact={name:[list(rows[0]),*[list(row.values()) for row in rows]]for name,rows in t.items()}
    return json.dumps(compact,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')+'\n'

if __name__=='__main__':
    tables=build()
    for name,rows in tables.items():
        with (root/f'Vugg-Cabinet-{name}.csv').open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.writer(fp)
            w.writerow(list(rows[0]))
            for row in rows:
                assert list(row)==list(rows[0])
                w.writerow([safe(v)for v in row.values()])
        print(name,len(rows))
    (root/'Vugg-Cabinet.json').write_bytes(serialized(tables).encode())

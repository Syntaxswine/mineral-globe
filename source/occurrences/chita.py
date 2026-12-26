"""Transbaikalia. Archive references, deposit passports and laboratory evidence.
Read local snapshots only. No deposit coordinates enter the mine inventory.
"""
import re, hashlib, html, csv
from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
from lxml.html import fromstring
from pyproj import Geod
import pdfplumber
import pypdfium2 as pdf

D=Path(__file__).parent/'chita40'
RF='https://reports.geologyscience.ru/kadastr_view_one.php?id='
G=Geod(ellps='WGS84')
def sha(x):
    return hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()

def norm(s):
    return ' '.join(s.split())

@lru_cache(None)
def source(name):
    raw=(D/name).read_bytes()
    return dict(file=name,url=(D/(name+'.url')).read_text('utf8'),bytes=len(raw),sha256=sha(raw))

def tree(name):
    source(name)
    return fromstring((D/name).read_text('utf8'))

@lru_cache(None)
def page(name,i):
    source(name)
    doc=pdf.PdfDocument(str(D/name))
    try:
        p=doc[i-1]
        t=p.get_textpage()
        text=norm(t.get_text_bounded())
        t.close()
        p.close()
    finally:doc.close()
    return text

def evidence(file,p):
    s=source(file)
    return dict(pdf_page=p,url=s['url']+'#page='+str(p),file=file,sha256=s['sha256'],page_sha256=sha(page(file,p)))

def raw_rows(file):
    for i,tr in enumerate(tree(file).xpath('//tr[td]'),1):
        yield i,[norm(x.text_content()) for x in tr.xpath('./td')]

def passports(k,expected):
    result=[]
    for p in range(1,(expected+19)//20+1):
        file=k+('' if p==1 else str(p))+'.html'
        t=tree(file)
        assert t.xpath('//input[@id="npage"]/@value')==[str(p)],file
        total=re.search(r'Выбрано месторождений:\s*(\d+)',norm(t.text_content()))
        assert int(total[1])==expected,(file,total)
        entries=t.xpath('//tr[td/a[contains(@href,"view_one")]]')
        assert len(entries)==min(20,expected-20*(p-1)),file
        for j,tr in enumerate(entries,1):
            cells=tr.xpath('./td')
            a,b,c,d,e=[norm(x.text_content()) for x in cells]
            ids={link.split('id=')[-1] for link in tr.xpath('.//a/@href')}
            assert len(ids)==1 and b.endswith('ссылка'),(file,j,ids,b)
            id=ids.pop()
            assert id.isdigit()
            numbers=[norm(t.text_content()) for t in cells[0].xpath('./a')]
            year=a.split('/')[-1]
            assert len(numbers)==2,(file,j,a,numbers)
            xy,sheet,region=d.split('/',2)
            m=re.fullmatch(r'шир=([.\d-]+),долг=([.\d-]+)',xy)
            assert m,(file,j,xy)
            main,extra=c.split('/',1)
            note='; '.join(tag for tag,reg in [
                ('mine',r'рудник|шахт[аеуы]|прииск'),('quarry',r'карьер'),('working',r'разрабат|отработ|разработ|добы[чв]|эксплуат')]
                if re.search(reg,e,re.I))
            result.append(dict(id=id,local_ref=numbers[0],federal_ref=numbers[1],year=year,
                name=b[:-6].strip(),mineral=main,additional=extra,sheet=sheet,district=region,
                lat=m[1],lon=m[2],note_search=note,page=p,row=j,file=file,
                cells_sha256=sha('|'.join((a,b,c,d,e))),url=RF+id))
    assert len(result)==expected
    return result

def regional():
    rows=passports('rfregion',1606)
    metal=passports('rfw',117)
    index=defaultdict(list)
    for row in metal:index[row['id']].append(row)
    assert {k for k,v in index.items() if len(v)>1}=={'266'}
    # Second projection of the search, printed as interactive map coordinates.
    js=' '.join(tree('rfw.html').xpath('//script/text()'))
    xy={id:(float(y),float(x)) for y,x,id in re.findall(r'Placemark\(\s*\[([\d.-]+),\s*([\d.-]+)\][^}]*?view_one.php\?id=(\d+)',js)}
    assert xy.keys()==index.keys(),(len(xy),set(index)-xy.keys())
    unique={r['id']:r for r in rows}.values()
    pair=Counter((r['lat'],r['lon']) for r in unique)
    counts=Counter(r['federal_ref'] for r in unique if r['federal_ref'])
    for r in rows:
        rid=r['id']
        w=index.get(rid,[])
        if w:
            assert all(t['cells_sha256']==r['cells_sha256'] for t in w) and xy[rid]==(float(r['lat']),float(r['lon'])),rid
        r.update(tungsten_file='|'.join(t['file'] for t in w),tungsten_row='|'.join(str(t['row']) for t in w),
                 at_xy=pair[r['lat'],r['lon']],same_ref=counts[r['federal_ref']] or '')
    assert {r['id'] for r in rows if r['tungsten_file']}==set(index)
    return rows


def fluid_rows(short):
    sh=short=='S'
    f,p=('shakhtama.pdf',34) if sh else ('dar.pdf',17)
    with pdfplumber.open(D/f,pages=[p]) as doc:
        # Page 695 is a sideways table. Convert to reading order before grouping.
        words=doc.pages[0].extract_words()
        data=[(w['x0'],w['top'],w['text'][::-1]) if sh else
              (w['top'],w['x0'],w['text']) for w in words]
    axis=sorted(y for y,x,z in data if (94<y<505 and 540<x<580 if sh else 350<y<679 and 187<x<202))
    assert len(axis)==(21 if sh else 24)
    # Column boundaries in PDF points on the source page. Merged labels read separately.
    bins=[71,132,190,263,321,378,435,492,549,588,635] if sh else [100,170,221,275,328,381,433,486,540]
    values=[['' for _ in bins[1:]] for y in axis]
    for y,x,z in sorted(data,key=lambda t:t[1],reverse=sh):
        if not bins[0]<=x<bins[-1]:continue
        j=min(range(len(axis)),key=lambda i:abs(axis[i]-y))
        if abs(axis[j]-y)>5:continue
        i=next(i for i,b in enumerate(bins[1:]) if x<b)
        values[j][i]+=z
    if sh:
        labels=[(y,z) for y,x,z in data if 94<y<505 and 685<x<722]
    else:
        labels=[(y,z)for y,x,z in data if 351<y<680 and 42<x<98]
        # Sample 284 has a second eutectic entry below its line, with no new n.
        second=[z for y,x,z in data if 621<y<629 and 274<x<328]
        assert second==['–31']
    rows=[]
    for j,(pos,val) in enumerate(zip(axis,values),1):
        if sh:
            sample=sorted((y,z) for y,z in labels if y<=pos+1)[-1][1]
            salt,co2h,co2m,hydrate,solid,ice,eu,th,n,kind=val
            eu,co2h=(x.replace('Неопр.','Не опр.') for x in (eu,co2h))
            assert kind in ('VL1L2*','VLS1','VL','VL1L2S1'),kind
            host='quartz' if j<=18 else 'carbonate'
            stage='II · quartz–molybdenite' if j<=18 else 'III · carbonate–polymetallic'
            basis='gas hydrate' if '*' in kind else 'solid dissolution' if 'S' in kind else 'ice melting'
            pressure=density=''
            provenance='Yurgenson et al. 2023'
            loc='p. 695 · Table 18'
            doi='10.31857/S0016777023070092'
            warning={5:'Th extends to 168 °C. Compare the VL summary ending at 220 °C on p. 694.',4:'CO₂ melt separator as printed.',10:'Eutectic separator as printed.',
              11:'CO₂ melting endpoint has no clear minus sign. Held as printed.',
              14:'Th 403–400 and solid dissolution 420–409 disagree with the prose equating final homogenization to dissolution. Preserve both.'}.get(j,'')
        else:
            kind,n,th,eu,ice,salt,density,pressure=val
            sample=next(z for end,z in [(2,'36–01'),(4,'1146др86'),(20,'76'),(21,'284'),(24,'194 др')] if j<=end)
            host='sphalerite'
            stage='pseudosecondary' if 'П-В' in kind else 'primary' if 'П' in kind else 'secondary'
            basis='reported NaCl equivalent'
            co2h=co2m=hydrate=solid=''
            provenance='Lyubimtseva et al. 2018' if j<=4 else 'Prokofiev & Brusnitsyna 2001' if j<=20 else 'Prokofiev et al. 2010'
            loc='p. 267 · Table 4'
            doi='10.7868/S0016777018030036'
            warning={15:'Gas row. The printed ice value is positive. No sign change or inferred ion concentration.',
                     21:'Second eutectic entry on a continuation line. No new group or count.'}.get(j,'')
        rows.append(dict(id=short+str(j).zfill(2),sample=sample,host=host,stage_or_timing=stage,
            type=kind,n=int(n),Th_C=th,eutectic_C=eu,additional_eutectic_C='–31' if not sh and j==21 else '',
            ice_C=ice,solid_C=solid,hydrate_C=hydrate,CO2_melt_C=co2m,CO2_hom_C=co2h,
            NaCl_eq_wt_pct=salt,basis=basis,density_g_cm3=density,pressure_bar=pressure,
            origin=provenance,caution=warning,locator=loc,body_row=j,
            axis='x from left' if sh else 'y from top',n_position_pt=round(pos,2),doi=doi,**evidence(f,p)))
    return rows


def bulk():
    from decimal import Decimal
    # PDF page 14, six narrow columns of range/mean pairs. A small-font minus
    # is an exponent, a normal-size minus separates the reported endpoints.
    f='dar2010.pdf'
    fields='T P salinity CO2 CH4 Cl HCO Na K Ca Mg Br As B Sr Ba Cu Zn Mn Fe Rb Li Cs Mo Ag Sb Cd Pb Bi Co Ni Te Au Hg Tl Na/K_mass Na/K Br/Cl_mass Br/Cl'.split()
    with pdfplumber.open(D/f,pages=[14]) as doc:
        chars=doc.pages[0].chars
    def cell(i,a,b):
        group=sorted([ch for ch in chars if a<=ch['x0']<b and abs(ch['top']-(129.3+9*i))<3],key=lambda t:t['x0'])
        raw=''.join('⁻' if ch['size']<7 and ch['text']=='−' else ch['text'] for ch in group).replace(' ','')
        return raw.replace('10⁻','e-').replace('−','–')
    rows=[]
    for i,k in enumerate(fields):
        header=cell(i,43,116)
        if 3<=i<35:assert header==k,(header,k)
        for j,(name,count) in enumerate([('Darasun',12),('Teremkyn',8),('Talatui',4)]):
            a=116+156*j
            interval=cell(i,a,a+72)
            mean=cell(i,a+72,a+139)
            pair=interval.split('–')
            assert len(pair) in (1,2) and all(pair),(name,k,pair)
            upper,lower=pair if len(pair)==2 else ('','')
            diagnostic=[]
            if len(pair)==1:diagnostic.append('single value in max–min column')
            else:
                bounds=Decimal(upper),Decimal(lower)
                if bounds[0]<bounds[1]:diagnostic.append('inverted bounds')
                if mean and not min(bounds)<=Decimal(mean)<=max(bounds):diagnostic.append('mean outside printed bounds')
            if k=='HCO':diagnostic.append('printed HCO, compare bicarbonate in text')
            if k=='salinity' and j==0:diagnostic.append('compare early quartz in text p. 406, up to 44.8')
            if not mean:assert i<3
            method=('physical summary','physical summary','salinity summary')[i] if i<3 else (
                'gas chromatography' if k in ('CO2','CH4') else 'ion chromatography' if k=='Cl' else
                'ratio' if '/' in k else 'method not individually assigned' if k in ('HCO','Br') else 'liquid phase · ICP-MS suite')
            unit=['°C','MPa','wt% NaCl equivalent'][i] if i<3 else 'mass ratio (wt % label)' if '_mass' in k else 'molar ratio' if '/' in k else 'mol%'
            rows.append(dict(id='Q'+str(i+1).zfill(2)+'DTL'[j],deposit=name,host='quartz',
                fluid_population='mixed early and main' if j==2 else 'main',sample_count=count,field=k,
                max_min=interval,mean=mean,unit=unit,method=method,review=' | '.join(diagnostic),
                table_row=i+1,columns=['2–3','4–5','6–7'][j],doi='10.2113/gsecongeo.105.2.395',
                **evidence(f,14)))
    return rows


def narratives():
    out=[]
    def add(deposit,category,where,what,limit,file,num,key):
        receipt=evidence(file,num)
        assert key in page(file,num),key
        out.append(dict(id='E%02d'%(len(out)+1),deposit=deposit,category=category,locator=where,
                        observation=what,limit=limit,anchor=key,**receipt))
    add('Bukuka','archive','Guide II p. 211 · Р-1908','The Sherlovogorsk combine inherited Bukuka in a 1959 merger. The guide lists technical projects at Bukuka, Belukha and Antonova Gora, plus geological and mining drawings.','The grouping does not identify a drawing of pit 18.','guide.pdf',211,'проекты рудников Букука')
    add('Bukuka','archive','Guide II p. 213 · Р-153','844 holdings dated 1935–1960. Three inventories, including personnel.','A holding is not a mine.','guide.pdf',213,'844 ед.')
    add('Bukuka','archive','Guide II p. 214 · Р-153','Geological exploration and technical reports. June 1960 liquidation of the mine.','No final extraction day or sample code.','guide.pdf',214,'Ликвидирован в июне 1960')
    add('Bukuka','archive','Guide II p. 217 · Р-2031','17 annual and production report files, 1951–1958. The combine included underground operations at all three mines.','The combine date of 23 February 1960 and the June mine closure concern different scopes.','guide.pdf',217,'Р-2031, 17')
    add('Shakhtama','archive','Guide II p. 216 · Р-1838','Mine administration founded in 1941. 404 holdings span 1918–1969.','Archive coverage does not date ore extraction.','guide.pdf',216,'Р-1838, 404')
    for stage,obs,cut in [
        ('1','Quartz, molybdenite, bismuthinite and wolframite. Pyrite also occurs.','Compatible with the minerals described for Buk-4. No specimen link.'),
        ('2','Quartz, galena and wolframite in the stage name.','The following mineral list omits galena. Buk-3 remains a comparison only.'),
        ('3','Chalcedony and fluorite follow the two tungsten stages.','No pairwise order within an assemblage.')]:
        add('Bukuka','growth','Abramov p. 75 · '+stage,obs,cut,'east.pdf',5,'три стадии минералообразования')
    add('Shakhtama','mine','p. 662 · Introduction','Worked 1941–1993 via two shafts and two adits. Of 140 veins, 47 were on the balance and 32 were exploited.','51°17′ N, 117°53′ E is a deposit reference. No individual portals placed.','shakhtama.pdf',1,'47 жил')
    add('Shakhtama','mine','p. 664 · Geological setting','Only molybdenum was recovered. The authors explicitly distinguish unworked stockworks from the veins.','Gold in the geological description does not establish gold production.','shakhtama.pdf',3,'только Мо')
    for p,anchor,tag,note,limit in [
        (31,'пересечений','I → II','Quartz–molybdenite veins crosscut earlier high-temperature wall-rock alteration.','The alteration represents a stage.'),
        (31,'молибденитом-I','IIa','Early scheelite with molybdenite I precedes pyrite with scarce chalcopyrite.','No order within the early pair.'),
        (31,'просечки в пирите','IIb','Quartz and molybdenite II fill new fractures cutting pyrite.','Minor scheelite recurs.'),
        (32,'пересекают','II → III','Carbonate–polymetallic veins crosscut quartz–molybdenite veins.','Read across pp. 692–693.'),
        (32,'халцедоновыми','IV','Chalcedony and carbonate veinlets cross the combined ore assemblages.','Multiple veinlet compositions.'),
        (32,'аргиллизации','V','Argillic alteration follows vein contacts and late structures.','Final endogenous stage in the authors’ model.')]:
        add('Shakhtama','growth',f'p. {661+p} · {tag}',note,limit,'shakhtama.pdf',p,anchor)
    add('Shakhtama','method','p. 666','Linkam THMSG 600 heating and freezing of doubly polished plates.','Microthermometry constrains phase behaviour, not individual ion assays.','shakhtama.pdf',5,'Linkam THMSG')
    add('Shakhtama','method','p. 694','The four phase classes are described as primary. Methane is inferred as a possible impurity.','The VL summary stops at 220 °C. Sample 444 reaches 168 in Table 18.','shakhtama.pdf',33,'метана')
    add('Shakhtama','method','p. 696','Carbonate inclusions have no detected CO₂ by microthermometry.','A non-detection does not establish zero.','shakhtama.pdf',35,'не обнаружена')
    add('Shakhtama','method','2022 abstract p. 30','Earlier abstract gives 460–220 °C and calls the hosts calcite and quartz.','Keep the 2023 table host carbonate. No sample crosswalk or extra analyses.','thermo.pdf',31,'от 460 до 220')
    add('Darasun','mine','p. 396 · Introduction','The authors separate underground from placer production. They name Darasun, Teremkyn and Talatui as gold mines.','A site name can refer to a field, a mine or an unrelated commodity.','dar2010.pdf',2,'gold mines')
    add('Darasun','growth','p. 398 · Darasun','Propylitic alteration precedes ore deposition. Vein-side sericite–chlorite–quartz–pyrite–carbonate alteration accompanies it.','No sequence inferred from spatial zoning.','dar2010.pdf',4,'alteration predates')
    add('Darasun','growth','p. 398 · Fig. 3 discussion','Early gold predates the main assemblage with most native gold. Quartz–calcite veins follow the ore.','Bulk chemistry for Darasun represents the main stage only.','dar2010.pdf',4,'most native gold')
    add('Teremkyn','growth','p. 399 · Teremkyn','Massive quartz and rare molybdenite predate vein gold.','Authors cite Zorina et al. 1991.','dar2010.pdf',5,'predate gold')
    add('Darasun','method','p. 405 · Analytical methods','Milled quartz aliquots. Gas chromatography for CO₂ and CH₄, ion chromatography for Cl, ICP-MS on the remaining solution.','Specific methods for HCO and Br are not separately stated.','dar2010.pdf',11,'Tsvet-3006')
    add('Darasun','method','p. 406 · first paragraph','Darasun and Teremkyn are main-stage only. Talatui combines early and main-stage material.','The table gives no per-sample anion or cation pairings.','dar2010.pdf',12,'mixed contributions')
    for label,what in [('2','Chalcopyrite replaces material in the sulfosalt–sphalerite–galena aggregate.'),
                       ('3','Heterogeneous second-generation fahlore replaces first-generation fahlore.'),
                       ('4','One fahlore grain partially overgrows another.')]:
        add('Darasun','growth','p. 266 · Table 3 note '+label,what,'Texture type only. Do not assign all sphalerite inclusions to it.','dar.pdf',16,'Тип срастания')
    add('Darasun','method','p. 264 · methods','Linkam THMSG-600 for the two new sphalerite samples.','The other three sample codes are from earlier publications.','dar.pdf',14,'Linkam')
    add('Darasun','method','p. 267 · text and Table 4 note','Eutectics suggest a chloride fluid, possibly with Fe and Mg. Pressures for the two new samples are calculated.','No direct measurement of dissolved Fe or Mg in these individual groups.','dar.pdf',17,'FeCl2')
    return out


CASE={
 (210,1,1772):'Wolframite shipments from Bukuka and Sherlovaya Gora. Quantities cannot be split from this heading.',
 (210,1,1808):'Labour of exiled convicts at the tungsten mine.',
 (210,1,1832):'Mobilization of Buryats and assignment to mine work.',
 (210,1,1879):'Cost estimate for wolframite concentrate. No achieved production stated.',
 (210,1,2130):'Plan of the Bukuka mine. One sheet. Contents and working numbers unseen.',
 (210,1,2131):'Exploration plan of Mount Bukuka. One sheet. Different date and subject.',
 (210,1,2153):'Accident account uses the term priisk. Keep separate from the rudnik file.',
 (210,1,2161):'Accident account uses rudnik. No episode link to 2153 established.',
 (17,2,32):'Mine organization, exploration and wolframite extraction. The catalogue spells it фольфрамита.',
 (17,1,142):'Service at a tungsten working. Check the variant spelling before linking.',
 (17,1,152):'Transfer of property and wages. Check the variant spelling before linking.',
 (19,3,68):'Multiple sites share this file of quarterly cards. No production transfer.',
 (52,3,3551):'Mine control correspondence on the operation of Bukuka.',
 (52,3,3596):'Accident investigations. No match to the 1917 records presumed.',
 (52,3,3598):'Wage records. Labour evidence only.',
 (105,2,74):'A mixed file that also covers employment at the tungsten mine.'
}

def archive():
    hits=[];coverage=[];catalog=[]
    for fond in (210,17,19,52,105):
        name=f'fond{fond}.html'
        src=source(name)
        rows=list(raw_rows(name))
        assert all(len(r)==8 for i,r in rows)
        # Preserve duplicate file references by row number. Never publish personal names.
        for i,r in rows:
            folder,code,inventory,case,letter,title,dates,leaves=r
            key=(fond,int(inventory),int(case)) if inventory.isdigit() and case.isdigit() else None
            flags=[a for a,pat in [('mine','рудник'),('placer','прииск'),('quarry','карьер'),
                   ('shaft','шахт'),('tungsten','вольфрам|фольфрам'),
                   ('extraction','добыч'),('exploration','развед'),('drawing','план |черт[её]ж|карт[ау] ')]
                   if re.search(pat,title,re.I)]
            record=dict(fond=code,inventory=inventory,case=case,suffix=letter,dates=dates,leaves=leaves,
                file=name,row=i,row_sha256=sha('|'.join(r)),url=src['url'])
            if re.search('букук',title,re.I):
                status='variant' if fond==17 and inventory=='1' else 'related' if key in CASE else 'exclude'
                hits.append(dict(**record,status=status,
                    note=CASE.get(key,'Settlement or land-boundary context. No link to the tungsten operation.'),
                    plan_title=title if key in [(210,1,2130),(210,1,2131)] else ''))
            if set(flags)&{'mine','placer','quarry','shaft','tungsten'}:
                catalog.append(dict(**record,terms='|'.join(flags)))
        coverage.append(dict(fond=fond,file=name,entries=len(rows),different_keys=len({tuple(r[:5]) for i,r in rows}),
            title_hits=sum(x['file']==name for x in hits),mining_leads=sum(x['file']==name for x in catalog),
            url=src['url'],sha256=src['sha256']))
    assert len(hits)==25 and sum(s['entries']for s in coverage)==10227
    return hits,coverage,catalog

def compare(rows):
    # Verify the spelling and location in the actual detail pages for selected records.
    seen={r['id']:r for r in rows}
    details=[]
    for rid in '1304 335 13966 37316 258 260 261 605 1402 9898 264 265 266 267 1040 32746 1595 41431 15379 20521'.split():
        file={'258':'buk258','605':'sh605'}.get(rid,'detail'+rid)+'.html'
        s=norm(' '.join(tree(file).xpath('//body//text()[not(ancestor::script)]')))
        r=seen[rid]
        assert 'номер БД: '+rid+' ' in s and source(file)['url']==r['url']
        m=re.search(r'координаты: \(([\d.]+) ([\d.]+)\) \(([^)]+)\)',s)
        assert (float(m[1]),float(m[2]))==(float(r['lat']),float(r['lon']))
        assert m[3]=='прибл. +- 60 минут'
        status=re.search('состояние паспорта: (\\S+)',s)[1]
        assert status in ('замененный','действующий')
        assert all(r[k] in s for k in ('name','local_ref','federal_ref','year'))
        details.append(dict(id=rid,file=file,status='superseded' if status=='замененный' else 'current passport',
            uncertainty=m[3],url=r['url'],text_sha256=sha(s)))
    lookups=[]
    for file in ['rfbuk','nameddar','namedded','namedko','nameddel','namedkal']:
        t=tree(file+'.html')
        for i,tr in enumerate(t.xpath('//tr[td/a[contains(@href,"view_one")]]'),1):
            k=tr.xpath('.//a/@href')[0].split('=')[-1]
            raw=[norm(x.text_content())for x in tr.xpath('./td')]
            assert sha('|'.join(raw))==seen[k]['cells_sha256']
            lookups.append(dict(file=file+'.html',row=i,id=k,cells_sha256=seen[k]['cells_sha256']))
    return details,lookups

def spatial(rows):
    """Compare published coordinates to exact mapped boundaries, never to display sketches."""
    import numpy as np
    import pyogrio,shapely as sh
    from pyproj import Transformer,CRS
    import footprints
    footprints.sources()
    positions={r['id']:r for r in rows}
    xform=Transformer.from_crs(4326,6933,always_xy=True)
    xy=[(float(r['lon']),float(r['lat'])) for r in positions.values()]
    x,y=xform.transform(*zip(*xy))
    points=sh.points(x,y)
    meta,_,wkb,(ids,)=pyogrio.raw.read('tmp/footprints.shp',columns=['OBJECTID'],
        bbox=(min(x)-1,min(y)-1,max(x)+1,max(y)+1))
    assert CRS(meta['crs']).equals(CRS.from_epsg(6933))
    polygons=sh.from_wkb(wkb)
    pairs=sh.STRtree(polygons).query(points,predicate='within')
    refs=list(positions)
    inside=[dict(id=refs[i],footprint='TW-'+str(ids[j]),test='strict interior · EPSG:6933',source=footprints.DOI)
            for i,j in sorted(zip(*pairs))]
    return inside

def bearing(rows):
    # Direction describes the nearby deposit as viewed from Delmachik, except for 35220.
    directions={'30507':('S',180,8),'23317':('S',180,8),'23318':('S',180,14),'30509':('S',180,14),
       '35193':('NW',315,4),'35196':('NE',45,9.6),'35213':('NNE',22.5,8.3),'35220':('NE',45,6.3)}
    pos={r['id']:(float(r['lon']),float(r['lat'])) for r in rows}
    out=[]
    for rid,(way,az,km) in directions.items():
        for k in ('20521','1595','41431','15379'):
            angle,_,dist=G.inv(*pos[k],*pos[rid])
            out.append(dict(candidate=k,neighbour=rid,from_candidate=way,
                sense='reversed SW statement' if rid=='35220' else 'as written',
                stated_km=km,screen_km=round(dist/1000,3),azimuth_deg=round(angle%360,2),
                abs_km_error=round(abs(dist/1000-km),3),abs_angle_error=round(abs((angle-az+180)%360-180),2)))
    return out


def documents():
    rows=[]
    for file,anchor,label,fact in [
        ('r1908','Гора','Р-1908 · Sherlovogorsk combine','Technical projects for the three tungsten mines. A 1959 merger explains why the files can be outside Р-153.'),
        ('i1908','Технические проекты, отчеты','Р-1908 · inventory 2','1929–1961 technical projects and reports. Candidate inventory only.'),
        ('tech','№ описи','Inventory 2 · public holdings','Only column headings. No case number returned.'),
        ('general','№ описи','Inventory 1 · public holdings','Only column headings. No case number returned.'),
        ('wcomm','2 вертикальными шахтами','Shakhtama · regional encyclopedia','Two vertical shafts and two adits. Operations stopped in 1993. Subsequent pilot treatment involved ore from another deposit.'),
        ('dmearlier','Солкокон и Дельмачик','22 Dec 2004 · extraction','400 kg attributed jointly to Solkokon and Delmachik. Never assign all or half to Delmachik.'),
        ('dmoutput','Дельмачик и Богомоловское','16 May 2006 · heap leaching','Delmachik listed among industrial installations in the Chita region.'),
        ('dmchita','начинается с карьера','26 Aug 2026 · company profile','Describes open-pit gold extraction. Promotional context. No survey of the excavation.'),
        ('dmplacer','Золото россыпное','Delmachik River · auction','A distinct placer reference. A mineral right is not evidence of production.'),
        ('delproject','техническом обслуживании','Operator website · unresolved','The project URL redirected to maintenance. No content from search snippets used.')]:
        name=file+'.html'
        doc=fromstring((D/name).read_text('cp1251' if file in ('dmearlier','dmoutput') else 'utf8'))
        s=norm(' '.join(doc.xpath('//body//text()[not(ancestor::script or ancestor::style)]')))
        assert anchor in s,(file,anchor)
        if file in ('tech','general'):assert not doc.xpath('//tr[td]')
        rows.append(dict(label=label,fact=fact,anchor=anchor,body_sha256=sha(s),**source(name)))
    return rows

def links(rows,markers):
    centres={r['id']:(float(r['lon']),float(r['lat'])) for r in rows}
    points={k:v[:2] for k,v in markers.items()}
    points.update(centres)
    points['article']=[117+53/60,51+17/60]
    pairs=[]
    for k,t,reason in [
            ('258','KUK-1','Bukuka · prior area marker'),('260','KUK-3','Antonova Gora · prior area marker'),
            ('261','KUK-2','Belukha · prior area marker'),('605','article','Shakhtama · p. 662'),
            ('605','10085928','Shakhtaminsk · MRDS'),('605','NEU-509','Shakhtaminskoye · enterprise'),
            ('1402','9898','Darasun gold versus sand'),('1402','335','Teremkyn · compare 5 km NW, p. 398'),
            ('1402','1304','Talatui · compare 12 km NW, p. 396'),
            ('1595','41431','Delmachik · 2004 and 2016'),('1595','20521','Delmachik · 2004 versus 1987'),
            ('1595','15379','Delmachik versus river')]:
        az,_,metres=G.inv(*points[k],*points[t])
        pairs.append(dict(passport=k,compare=t,reason=reason,lon_a=points[k][0],lat_a=points[k][1],
                          lon_b=points[t][0],lat_b=points[t][1],metres=round(metres),bearing_deg=round(az%360,2) if metres else ''))
    return pairs

NAMES='passports tungsten details queries interiors bearings distances titles cases inventories chronology readings chemistry documents sources'.split()

def make(markers,table):
    rows=regional()
    details,checks=compare(rows)
    titles,coverage,leads=archive()
    visits=documents()
    events=narratives()
    measurements=fluid_rows('S')+fluid_rows('D')
    fields=bulk()
    hits=spatial(rows)
    repeat=Counter(r['id'] for r in rows)
    # Keep every printed row in the CSV, one lookup per database ID in the interface.
    passport={r['id']:r for r in rows}
    assert len(passport)==len({v['cells_sha256'] for v in rows})==1600
    locations=links(rows,markers)
    bearings=bearing(rows)
    metal=passports('rfw',117)
    files={r['file'] for group in [rows,metal,details,checks,coverage,visits,events,measurements,fields] for r in group}
    sources=[source(f) for f in sorted(files)]
    tables=[rows,metal,details,checks,hits,bearings,locations,titles,leads,coverage,events,measurements,fields,visits,sources]
    for group,records in zip(NAMES,tables,strict=True):
        table('Vugg-Chita-'+group+'.csv',records)
    def thin(items):
        return [{k:v for k,v in r.items()if not k.endswith('sha256')}for r in items]
    summary=[[k,r['name'],r['year'],r['mineral'],r['additional'],r['district'],r['sheet'],r['local_ref'],
        r['federal_ref'],r['lat'],r['lon'],r['note_search'],r['page'],r['row'],repeat[k],r['at_xy'],r['same_ref'],
        bool(r['tungsten_file'])] for k,r in passport.items()]
    return dict(rows=summary,titles=thin(titles),details=thin(details),archive=thin(coverage),
        notes=thin(visits),events=thin(events),fluid=thin(measurements),bulk=thin(fields),
        links=locations,bearings=bearings,inside=[[r['id'],r['footprint']]for r in hits],
        pages={r['file']:r['url'] for r in sources})

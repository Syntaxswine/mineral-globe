"""Versioned mineral titles, production history and Kalguty sample evidence."""
import datetime, re
from collections import Counter
from io import BytesIO
from lxml.html import fromstring
import openpyxl, shapely as sh, pyogrio
from pyproj import Transformer
from shapely.geometry import shape
import waikato as w

NAMES='quarries relations permits inside review output thermal chemistry comparison gas growth history sources'.split()
def cite(f,page=''):
    return dict(file=f,sha256=w.fp(f),url=w.url(f)+(('#page='+str(page))if page else''))
def html(f):return fromstring(w.raw(f).decode('utf-8-sig'))
def clean(x):return ' '.join(x.text_content().split())
def htmlrows(t):return [[clean(c) for c in r.xpath('th|td')] for r in t.xpath('.//tr')]
def strings(rows):return [{k:'' if v is None else str(v)for k,v in r.items()}for r in rows]

# Borovikov et al. 2016, p.652, material and methods. Retain the printed Cyrillic prefix.
SAMPLES={
    'К-149':('I','Surface · West Kalguta · vein 201','Quartz–wolframite',3),
    '8-2014':('I','Adit 19 · vein 101','Quartz–wolframite',0),
    '2-2014':('I','Adit 19 · quartz lens','Barren quartz as described',0),
    'К-197':('I + II','Adit 18 · vein 87 · кв. 1','Chalcopyrite–molybdenite–wolframite with beryl',1),
    'К-299':('II','Adit 20','Pyrite–chalcopyrite–molybdenite',5),
    'К-371':('II','Adit 15 · vein 69–70','Pyrite–chalcopyrite–molybdenite',11),
    '2/1-2014':('II','Quartz lens · working unstated','Pyrite–chalcopyrite–molybdenite with muscovite',0)}
def sample(s):
    stage,working,association,n=SAMPLES[s]
    return dict(sample=s,stage=stage,working=working,association=association,host='Quartz',
        material_locator='p.652 · PDF 6 · samples before Методы',material_url=w.url('bor.pdf')+'#page=6')
def thermal():
    for i,(s,line)in enumerate(zip(SAMPLES,[
        '–22…–23 190—187 –3…–2.4 5.0—4.0 —',
        '–21…–25 160—140 –3.5…–3.2 5.8—5.3 —',
        '–21…–22 185—180 –6.5…–6.3 9.8—9.5 —',
        '–22…–23 170—160 –3.4…–3.6 5.5—5.9 —',
        '–22…–23 210—205 –6.1…–5.5 9.3—8.6 30.8—28.1',
        '–22…–23 220—218 –4.1…–3.9 6.6—6.3 30.1—29.0',
        '–21…–22 255—246 –4.9…–4.5 7.8—7.2 30.1—29.2'],strict=True),1):
        te,th,ice,nacl,co=line.split()
        yield dict(**sample(s),eutectic_c=te,th_c=th,ice_c=ice,salinity_wt_pct_nacl_eq=nacl,co2_th_c=co,
            method='Cryometry and thermometry · IGM SB RAS',locator=f'p.653 · Table 1 · data row {i}',**cite('bor.pdf',7))

TWO="""NaCl 3.6—1.2/1.6 3.6 5.8—1.8/3.5 7.3—3.2/5.1
KCl 1.5—0.1/0.8 0.2 2.7—0.8/1.0 1.0—0.2/0.6
CaCl2 1.5—0.3/0.9 0.3 4.6—0.04/1.9 4.1—0/1.9
CsCl 1.6—1.1/1.3 1.6 0.1—0.003/0.1 2.4—0.7/1.4
Na 0.7—0.5/0.6 1.4 2.3—1.0/1.4 2.9—1.2/1.7
K 0.8—0.03/0.41 0.1 1.3—0.02/0.4 0.5—0.1/0.3
Ca 0.5—0.1/0.3 0.1 1.4—0.03/0.9 1.3—0/0.8
Cs 1.2—0.9/1.0 1.3 0.2—0.005/0.06 1.9—0.6/0.6
B 0.2—0.08/0.15 0.3 — 0.4—0.06/0.2
S <6.2 70 — 80—40/58
Mn 40—0/20 610 380—10/150 4560—0/2230
Fe 90—80/85 20 1020—20/260 310—40/210
Cu <36.6 60 370—10/140 640—40/430
Rb 740—400/570 540 740—10/130 3300—1430/2210
Sr 12—10/11 60 40—0/12 30—0/7
Mo <9.2 320 70—10/27 930—330/500
Sn 120—80/100 <1.7 120—0/23 170—0/37
Sb 640—180/410 140 90—0/30 100—0/30
W 310—170/240 1160 150—0/47 550—80/240
Pb <0.7 40 450—0/52 150—0/48
Bi <0.2 <0.2 40—0/8 470—0/110"""
def chemistry():
    for i,line in enumerate(TWO.splitlines(),1):
        name,*cells=line.split()
        for col,(s,cell)in enumerate(zip(('К-149','К-197','К-371','К-299'),cells,strict=True),1):
            interval,_,value=cell.rpartition('/')
            state='Not determined' if value=='—' else 'Upper limit' if value.startswith('<') else 'Range and mean' if interval else 'Single'
            yield dict(**sample(s),n=SAMPLES[s][-1],component=name,unit='wt%'if i<=9 else'g/t',
                method='Calculated chloride'if i<=4 else'LA-ICP-MS',kind=state,interval=interval,
                result=value,locator=f'p.656 · Table 2 · row {i} · sample column {col}',**cite('bor.pdf',10))

VEINS=['Quartz–wolframite','Complex Mo–W','Chalcopyrite–molybdenite']
def later():
    # A sign-in table precedes the numbered article tables. Bind to the actual caption.
    panel,=html('ru1.html').xpath('//div[h5[starts-with(normalize-space(.),"Таблица 1.")]]')
    assert 'флюидных включений в кварце рудных жил Калгутинского месторождения' in clean(panel)
    t,=panel.xpath('.//table')
    return htmlrows(t)
def comparison():
    a=later()
    for i,s in enumerate(('К-149','К-197','К-299'),1):
        for r in chemistry():
            if r['sample']!=s:continue
            k=r['component']
            (idx,line),=[(n,v)for n,v in enumerate(a)if v[0]==k]
            v=line[i]
            if r['kind']=='Upper limit':change='Limit beside zero' if v=='0'else 'Limit beside symbol'
            else:
                assert float(r['result'])==float(v)
                change='Same number'
            yield dict(sample=s,vein=VEINS[i-1],component=k,primary=r['result'],later=v,unit='g/t ↔ ppm'if r['unit']=='g/t'else 'wt%',
                 finding=change,scope='Pattern comparison only · no sample ID in 2020',
                 primary_locator=r['locator'],primary_url=r['url'],primary_sha256=r['sha256'],
                 locator=f'2020 · Table 1 · HTML tr {idx+1} · vein column {i}',**cite('ru1.html'))
def gas():
    a=later()
    for i,vein in enumerate(VEINS,1):
        for n in (3,5,32,33,34,35,37):
            comp,unit,method={
                3:('Th','°C','Table heading'),
                5:('Total salts','wt% NaCl eq','Table heading'),
                37:('Dissolved species','presence','Raman')
            }.get(n,(a[n][0],'mol% gas','Raman'))
            note='P20 uses this interval for S isotope formation temperature. Exclude from Th comparisons.' if n==3 and i==3 else ''
            yield dict(vein=vein,component=comp,result=a[n][i],unit=unit,method=method,caution=note,
                locator=f'2020 · Table 1 · HTML tr {n+1} · vein column {i}',**cite('ru1.html'))

def growth():
    for i,(early,late,reason,loc)in enumerate([
        ('Wolframite','Chalcopyrite + molybdenite + muscovite','Vein 87 · fractures in a wolframite crystal. Relative to host only. No thin-section link to К-197.','Fig. 3 and caption'),
        ('Coarse quartz','Fine quartz','Fracture fill · stage III renewal','Stage III'),
        ('Fractured beryl','Fluorite–topaz greisen','Cement · stage III renewal','Stage III'),
        ('Early quartz veins','Fluorite–carbonate–quartz veinlets','Crosscutting · stage IV','Stage IV'),
        ('Quartz lens mineralization','Fluorite–carbonate–quartz veinlets','Crosscutting · stage IV','Stage IV'),
        ('Quartz–tourmaline with wolframite','Quartz–wolframite','General sequence · 1 → 2','P19'),
        ('Quartz–wolframite','Chalcopyrite–molybdenite','General sequence · 2 → 3','P19'),
        ('Chalcopyrite–molybdenite','Fluorite–carbonate–quartz + sulfosalts','General sequence · 3 → 4','P19'),
        ('Mo stock molybdenite','Molybdenite overprint on quartz–wolframite veins','Two proposed pulses · Re–Os 220 ± 1 and 213 ± [missing] Ma','P19')
    ],1):
        page=5 if i<=3 else 6 if i<=5 else None
        yield dict(id='KG'+str(i),earlier=early,later=late,basis=reason,
           scope='Texture'if page else'Authors’ synthesis',locator=f'2016 · p.{646+page} · {loc}'if page else'2020 · '+loc,
           **cite('bor.pdf',page)if page else cite('ru1.html'))
def history():
    for year,event,limit in [
        ('1937','Discovery by V. A. Zhurkin’s party','Deposit history'),
        ('1938','Baklakov’s party reports first-year wolframite extraction from quartz veins','No vein number'),
        ('1938–1940','Detailed exploration by trenches and open cuts','No surveyed outlines'),
        ('1941','Kalgutstroy established · road building','Industrial opening described only as later')]:
        yield dict(date=year,event=event,limit=limit,locator='2018 archive proceedings · p.67 · follow p.68 ref.18 to Sementsov 2004',**cite('arch.pdf',67))
    yield dict(date='',event='State cadastre entry 19682',limit='Flank record only · no working assigned',
               locator='Vernadsky State Geological Museum · location description',**cite('kp.html'))

MINING={'Coal Mining Licence','Mining Permit','Special Purpose Mining Permit','Mining Licence'}
BATCH=[f'set{x}.json'for x in range(0,1093,80)]
def permits():
    ids=w.j('actids')['objectIds']
    current={d['attributes']['Permit_Number']:d['attributes']for d in w.j('all')['features']}
    assert len(current)==len(ids)==1093 and {v['OBJECTID']for v in current.values()}==set(ids)
    geom={}
    for file in BATCH:
        chunk=w.j(file[:-5])
        assert chunk['spatialReference']['wkid']==2193
        for d in chunk['features']:
            num=d['attributes']['Permit_Number']
            assert num not in geom
            # Rings may be disjoint or nested holes. Use parity, retain the source.
            rings=d['geometry']['rings']
            p=sh.symmetric_difference_all([sh.make_valid(sh.Polygon(r)) for r in rings])
            assert p.is_valid and p.area>0
            geom[num]=(p,file)
    assert geom.keys()==current.keys()
    mirror=w.j('historical')
    assert mirror['crs']['properties']['name']=='EPSG:2193'
    other={d['properties']['PERMIT_NUM']:d for d in mirror['features']}
    assert len(other)==len(mirror['features'])==830
    for edition,group,src in [('NZP&M',current,'all.json'),('Mirror',other,'historical.json')]:
        for num,v in sorted(group.items()):
            if edition=='NZP&M':
                geom_poly,f=geom[num]
                a=v
                names='OBJECTID Permit_Type_Code Operation_Name Permit_Location Permit_Mineral_Group Minerals Permit_Area Permit_Area_Unit Permit_Grant_Date Permit_Expiry_Date Operator'
            else:
                a=v['properties']
                geom_poly=sh.make_valid(shape(v['geometry']))
                f=src
                names='FID PERMIT_TYP PERMIT_OPE PERMIT_LOC PERMIT_MIN MINERALS PERMIT_ARE PERMIT_A_1 PERMIT_GRA PERMIT_EXP OPERATOR'
            oid,kind,op,loc,groupname,stuff,area,unit,start,end,org=[a[k]for k in names.split()]
            def fmt(ms):return datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).date().isoformat() if ms else ''
            yield (dict(edition=edition,number=num,objectid=oid,both='Yes' if num in other and num in current else '',
                kind=kind,stage='Mining' if kind in MINING else'Context',operation=(op or '').strip(),location=loc,
                commodity=groupname,minerals=stuff,area=area,unit=unit,grant=fmt(start),expiry=fmt(end),
                operator=org if num in ('52591','52661','41808','52738') else '',
                geometry_file=f,geometry_sha256=w.fp(f),**cite(src)),geom_poly)
def inside(nz,parcels):
    sites=sorted(nz)
    pts=[sh.Point(w.TM.transform(*nz[k]))for k in sites]
    tree=sh.STRtree(pts)
    for r,p in parcels:
        if r['stage']!='Mining':continue
        for i in sorted(tree.query(p,predicate='covers')):
            yield dict(site=sites[i],lon=nz[sites[i]][0],lat=nz[sites[i]][1],edition=r['edition'],
              number=r['number'],objectid=r['objectid'],kind=r['kind'],operation=r['operation'],minerals=r['minerals'],
              relation='Inside' if p.contains(pts[i]) else 'Boundary',edge_m=round(p.boundary.distance(pts[i]),2),
              file=r['geometry_file'],sha256=r['geometry_sha256'],url=r['url'])
def review(nz,parcels):
    us={d['site']:d for d in w.tab('Baksan-sites') if d['iso']=='NZ' and d['site']}
    geo={r['number']:p for r,p in parcels if r['edition']=='NZP&M'}
    project=Transformer.from_crs(6933,2193,always_xy=True)
    meta,_,a,(ids,)=pyogrio.raw.read("tmp/footprints.shp",fids=[50619,43108],columns=['OBJECTID'])
    polygons={int(i):sh.transform(g,project.transform,interleaved=False) for i,g in zip(ids,sh.from_wkb(a))}
    def edge(p,x):
        pt=sh.Point(w.TM.transform(*x))
        return round(p.boundary.distance(pt)*(1 if p.contains(pt)else -1),2)
    for fid,k,target,tw,title,note in [
        ('','032','IPP968 cited map',50620,'','Three positions inside one mapped footprint. Exact extraction point and licence open.'),
        ('','032','GIO-100000129355',50620,'','Independent position in the same footprint. Keep both source points.'),
        ('','041','',43109,'52661','Rockies Mining Ltd operator and coal agree. Keep separate from Stockton.'),
        ('NZL0019','016','',0,'52738','Macraes · OceanaGold · operation only. No allocation to constituent workings.'),
        ('NZL0022','026','',0,'41808','Martha underground · Waihi · OceanaGold. Title named Favona also covers separate workings. No transfer to NZL0021.'),
        ('NZL0026','006','NZA-1-1999',0,'52591','Mahimahi · Imerys · kaolin and clay. Operation reference only. Imerys clay title 52591 is over 15 km away.'),
        ('NZL0027','008','NZA-1-1998',0,'52591','Matauri Bay · Imerys · kaolin and clay. Operation reference only. Imerys clay title 52591 is over 15 km away.')]:
        site='IPP-NZL'+k
        d=us[site];x=nz[site]
        y=(174.733635,-37.351784)if target=='IPP968 cited map'else nz.get(target)
        if fid:assert w.PLACE[fid]==site
        source= cite('wnh.pdf',4) if k=='032'else cite('stock.pdf',10) if k=='041'else dict(file='',sha256='',url=d['url'])
        yield dict(site=site,facility=fid,name=d['name'],operator=d['operator'],lon=x[0],lat=x[1],target=target,
            target_lon=y[0]if y else'',target_lat=y[1]if y else'',separation_m=round(w.G.inv(*x,*y)[2],2)if y else'',
            footprint='TW-'+str(tw)if tw else'',permit=title,edge_m=edge(polygons[tw] if tw else geo[title],x),
            target_edge_m=edge(polygons[tw]if tw else geo[title],y)if y else'',
            permit_edge_m=edge(geo[title],x)if title else'',scope=note,entries=d['entries'],position_url=d['url'],
            locator={'032':'Evidence ¶10 · PDF 4','041':'Stockton §4.2.2 · RC10055 · PDF 10'}.get(k,'USGS facility and Yearbook IDs'),**source)
COAL={y:'coal'+(str(y)if y!=2025 else'')+'.html'for y in range(2018,2026)}
GOLD='gold-production-1993-2025.xlsx'
IRON='ironsands-production-2000-2025.xlsx'
def output():
    links={'Berlins Creek':'033','Echo':'035','Giles Creek':'037','New Creek':'038','Rajah':'040','Stockton':'042','Strongman':'043'}
    for y,file in COAL.items():
        d=html(file);t=htmlrows(d)
        notes={x[0]:x[1:].strip() for x in map(clean,d.xpath('//p')) if x and x[0]in '*$#^'}
        assert str(y) in t[0][-1]
        for i,line in enumerate(t[1:],2):
            if len(line)==1:region=line[0];continue
            district,name,op,rank,kind,q=line
            note=notes[name[-1]] if name[-1]in '*$#^'else''
            yield dict(year=y,commodity='Coal',operation=name,region=region,field=district,operator=op,rank=rank,kind=kind,
                quantity=q,unit='tonnes',note=note,site='IPP-NZL'+links[name]if name in links else'',
                locator=f'HTML table tr {i} · column 6',**cite(file))
    for file in (GOLD,IRON):
        book=openpyxl.load_workbook(BytesIO(w.raw(file)),read_only=True,data_only=True)
        sheet=book.worksheets[0]
        for i,row in enumerate(list(sheet.values)[4:36 if file==GOLD else 30],5):
            for col in ('BC' if file==GOLD else 'C'):
                yr=str(row[0 if file==GOLD else 1]);value=row[ord(col)-65]
                if file==GOLD:
                    name='Macraes'if col=='B' else'Waihi'
                    note='Includes open and underground from '+('2008'if col=='B'else'2006')+' · see rows 37–38'
                else:
                    name='National';note='Withheld from 2017 · see row 31' if value is None else'National only'
                yield dict(year=yr,commodity='Gold'if file==GOLD else'Ironsand',operation=name,region='',field='',operator='',rank='',kind='',
                    quantity=value,unit='kg'if file==GOLD else'tonnes',note=note,site='IPP-NZL016'if name=='Macraes'else'',
                    locator=f'{sheet.title} · {col}{i}',**cite(file))
        book.close()
def datasets(rows):
    nz={r[7]:r[:2]for r in rows if r[3]=='New Zealand'}
    parcels=list(permits())
    files=[*w.files(),*COAL.values(),*BATCH,GOLD,IRON,*'all.json historical.json fs.json act.json actids.json mirror.json nzstat.html spatial.html privacy.html wnh.pdf stock.pdf bor.pdf ru1.html kp.html arch.pdf'.split()]
    d=dict(permits=[r for r,p in parcels],inside=inside(nz,parcels),review=review(nz,parcels),output=output(),
        thermal=thermal(),chemistry=chemistry(),comparison=comparison(),gas=gas(),growth=growth(),history=history(),sources=w.sources(files))
    return {k:strings(v)for k,v in d.items()}
def public(d):
    return {k:[{f:v for f,v in r.items()if v and not f.endswith('sha256') and f not in ('file','geometry_file')
                and not (f=='url' and k in ('quarries','inside','permits'))}for r in a] for k,a in d.items()if k!='sources'}
def build(table,rows):
    d=datasets(rows)
    for k in NAMES[2:]:table('Vugg-Waikato-'+k+'.csv',d[k])
    return public({**{k:w.tab('Waikato-'+k)for k in NAMES[:2]},**d})

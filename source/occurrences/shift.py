"""Trace public ICMM versions, test the positions and reopen two regional surveys.
Run from source/occurrences. Vugg-Shift.md specifies inputs and licences.
"""
import csv,io,sys,re,json,zipfile,math,collections
from pathlib import Path
from disc import root,ref,sha
from pyproj import Geod,Transformer

cache=Path('atlas36/clay63')
read=lambda k:ref('Shift-'+k)
keyed=lambda k:{t['key']:t for t in read(k)}
norm=lambda t:' '.join(t.split())
g=Geod(ellps='WGS84')
editions={'1':8508,'15':7104,'2':7270}
def put(s,b):
    f=root/('Vugg-Shift'+s)
    if '--write'in sys.argv:f.write_bytes(b)
    assert f.read_bytes()==b,f
def table(k,rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())

pages={'bar':[173,174,175],'zun':[21],'ed2':[2,3,4,5,14,15,16,17],'duo':range(1,12),'east':[1,32,63,80,85,86,170,171],'vat':[1,2]}
def originals():
    import fitz
    import footprints
    sources=[]
    cuts=[]
    txt={}
    for k in ['ic.html','ic1.xlsx','ic15.xlsx','ic2.xlsx','mine.html','hlj.html','reg.html','end.html','zijin.html',*(f+'.pdf' for f in pages),'ne-units.zip','portal70/world.gpkg']:
        f=Path(k) if k in ['ne-units.zip','portal70/world.gpkg']else cache/k
        url=next(t['url']for t in ref('Cove-sources')if t['key']==k)if k=='ne-units.zip'else Path(str(f)+'.url').read_text('utf8').strip()
        sources.append(dict(key=k,url=url,bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
        if k.endswith('.pdf'):
            with fitz.open(f)as doc:
                for i in pages[f.stem]:
                    t=norm(doc[i-1].get_text())
                    txt[f.stem,i]=t
                    cuts.append(dict(file=k,page=i,sha256=sha(t.encode())))
    for s in ref('footprint-sources'):
        assert sha(Path(s['file']).read_bytes())==s['sha256']
        sources.append(dict(key=s['file'],url=s['url'],bytes=s['bytes'],sha256=s['sha256']))
    assert '11,672 7,270' in txt['ed2',14] and '15,188 8,508' in txt['ed2',14]
    assert 'cave di argilla' in txt['vat',1]
    table('sources',sources)
    table('pages',cuts)
    return txt

def sheet(k):
    # Decode the worksheet independently of openpyxl. Keep the printable XML decimals and text.
    from xml.etree import ElementTree as et
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with zipfile.ZipFile(cache/('ic'+k+'.xlsx'))as z:
        strings=[''.join(t.text or ''for t in row.iter(ns+'t'))for row in et.fromstring(z.read('xl/sharedStrings.xml'))]
        for _,a in et.iterparse(z.open('xl/worksheets/sheet2.xml')):
            if a.tag!=ns+'row':continue
            cells=['']*{'1':11,'15':13,'2':12}[k]
            for cell in a.iter(ns+'c'):
                i=ord(cell.get('r')[0])-65
                v=cell.findtext(ns+'v','')
                if not v:continue
                assert cell.find(ns+'f')is None and cell.get('t')in ('s','n',None)
                cells[i]=strings[int(v)]if cell.get('t')=='s'else v
            yield int(a.get('r')),cells
            a.clear()

def extract():
    import openpyxl
    out=[]
    cols=['key','rating','name','group','lat','lon','kind','country','region','primary','secondary','other','contains']
    for k,n in editions.items():
        book=openpyxl.load_workbook(cache/('ic'+k+'.xlsx'),read_only=True,data_only=True)
        w=book.worksheets[1]
        assert w.title=={'1':'External','15':'Global Mining Dataset v1.5','2':'Dataset Version 2'}[k]
        ids=set()
        for i,((j,a),b)in enumerate(zip(sheet(k),w.values,strict=True),1):
            assert i==j
            assert all(v is None for v in b[len(a):])
            for s,v in zip(a,b):
                if isinstance(v,(int,float)):assert float(s)==v
                else:assert s==(v or ''),(k,j,s,v)
            if i==1:
                assert a[0]=='ICMMID' and a[4+(k=='15')]=='Latitude' and a[-1]=='Other Commodities'
                continue
            assert a[0]not in ids and re.fullmatch('ICMM[0-9]{5}',a[0])
            ids.add(a[0])
            if k=='1':a.insert(8,'')
            a.append(a.pop(2)if k=='15'else '')
            assert not any(re.match('^[=+@]',v)for v in a)
            out.append(dict(edition=k,row=i,**dict(zip(cols,a,strict=True))))
        assert len(ids)==n
        book.close()
    table('entries',out)

def xy(t):
    lat=t['lat']
    if t['key']=='ICMM07721':
        assert lat in ('−23.8901','âˆ’23.8901')
        lat='-23.8901'
    return float(t['lon']),float(lat)

def dist(a,b):return g.inv(*a,*b)[2]
def editions_by_id():
    files={k:{}for k in editions}
    for t in read('entries'):
        d=files[t['edition']]
        assert int(t['row'])==2+len(d)and t['key']not in d
        x,y=xy(t)
        assert 0<abs(x)<=180 and 0<abs(y)<=90
        d[t['key']]=t
    assert {k:len(d)for k,d in files.items()}==editions
    return list(files.values())

def spatial(files):
    import shapely as sh,numpy as np,maus,footprints,pyogrio
    coords=sorted({xy(t)for d in files for t in d.values()})
    points=sh.points(coords)
    mv,ids=maus.lookup()
    poly,_,areas=footprints.geometry()
    valid=np.flatnonzero(sh.is_valid(poly)&(areas>=100))
    tw=sh.STRtree(poly[valid])
    proj=Transformer.from_crs(4326,6933,always_xy=True)
    projected=sh.points(*proj.transform(*np.array(coords).T))
    meta,_,geom,(iso,)=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326'
    def classify(tree,pts,codes,prefix=''):
        out=collections.defaultdict(list)
        for i,j in zip(*tree.query(pts,predicate='within')):
            out[coords[i]].append(prefix+str(codes[j]))
        return {k:' '.join(sorted(v))for k,v in out.items()}
    coast=classify(sh.STRtree(sh.from_wkb(geom)),points,iso)
    M=classify(mv,points,ids,'MV-')
    T=classify(tw,projected,valid+1,'TW-')
    table('land',[dict(edition=k,key=t['key'],interior=coast.get(xy(t),''),maus=M.get(xy(t),''),tang=T.get(xy(t),'')) for k,d in zip(editions,files)for t in d.values()])

def investigate(rows,current):
    import numpy as np
    from scipy.spatial import cKDTree
    def unit(coords):
        x,y=np.radians(np.array(coords,dtype=float).T)
        return np.column_stack((np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)))
    tree=cKDTree(unit([t[:2]for t in rows]))
    # A 10 km chord using a lower radius bound, then an ellipsoid check for each hit.
    groups=tree.query_ball_point(unit([xy(t)for t in current.values()]),10001/6300000)
    near=[]
    for t,idx in zip(current.values(),groups):
        close=sorted((dist(xy(t),rows[i][:2]),rows[i][7])for i in idx)
        close=[r for r in close if r[0]<=10000]
        near.append(dict(key=t['key'],within_km=sum(m<=1000 for m,k in close),within_10km=len(close),
                         closest=close[0][1]if close else '',metres=f'{close[0][0]:.3f}'if close else ''))
    table('near',near)
    selected={'ICMM05062':'10107448 NSM-A04-009 MCN-909 OAM-13768','ICMM06893':'10304189 CNP-CHN0499 COM00357.00','ICMM01683':'LAC-481 LAC-504 CLM-420400003 COM00747.00 10279943'}
    needed=set(' '.join(selected.values()).split())
    look={t[7]:t for t in rows if t[7]in needed}
    assert set(look)==needed
    table('references',[dict(key=k,record=v,name=r[2],commodity=r[4],lon=r[0],lat=r[1])for k,s in selected.items()for v in s.split()for r in [look[v]]])

def coverage(files):
    a,b,c=files
    codes={t['name']:t['key']for t in ref('Nile-countries')}
    codes.update({'Bolivia (Plurinational State of)':'BO',"Democratic People's Republic of Korea":'KP','Democratic Republic of the Congo':'CD','Iran (Islamic Republic of)':'IR','Republic of Korea':'KR','Turkey':'TR','United Kingdom of Great Britain and Northern Ireland':'GB','United Republic of Tanzania':'TZ','United States of America':'US','Venezuela (Bolivarian Republic of)':'VE'})
    land={(v['edition'],v['key']):v for v in read('land')}
    near=keyed('near')
    assert set(near)==set(c) and len(land)==sum(editions.values())
    for k,d in zip(editions,files):
        assert {i for e,i in land if e==k}==set(d)
    steps=[]
    summary=[]
    flags=set()
    for x,y,i,j in [(a,b,'1','15'),(b,c,'15','2'),(a,c,'1','2')]:
        counts=collections.Counter()
        for k in sorted(x.keys()&y.keys()):
            f,t=x[k],y[k]
            m=dist(xy(f),xy(t))
            az=g.inv(*xy(f),*xy(t))[0]%360
            moved=round(m)>1000
            def level(e):
                return sum(bool(land[e,k][v])for v in ('maus','tang'))
            delta=level(j)-level(i)
            def labels(t,l):
                return sorted({norm(v).lower()for col in l for v in t[col].split(';')if v.strip()})
            goods=labels(f,['primary','secondary','other'])!=labels(t,['primary','secondary','other'])
            kind=labels(f,['kind'])!=labels(t,['kind'])
            change=f['rating']!=t['rating']
            counts.update(dict(moved=moved,long=round(m)>10000,lost=moved and delta==-2,gained=moved and delta==2,
                               goods=goods,kind=kind,rating=change))
            steps.append(dict(key=k,earlier=i,later=j,earlier_row=f['row'],later_row=t['row'],distance_m=f'{m:.6f}',raw_over=int(m>1000),
                bearing=f'{az:.6f}'if m else '',direction=str(round(az/45)%8*45)if moved and abs(az-round(az/45)*45)<.01 else '',
                ten_m=int(moved and abs(m-round(m/10)*10)<.01),
                over_km=int(moved),land_before=level(i),land_after=level(j),goods=int(goods),kind=int(kind),rating=int(change)))
            if j=='2'and i=='15'and moved and delta==-2:flags.add(k)
        summary.append(dict(earlier=i,later=j,shared=len(x.keys()&y.keys()),absent=len(x.keys()-y.keys()),appeared=len(y.keys()-x.keys()),**counts))
    table('changes',steps)
    table('pairs',summary)
    out=[]
    for k in sorted(a.keys()|b.keys()|c.keys()):
        r=c.get(k)
        last=r or b.get(k)or a[k]
        history=' '.join(i for i,w in zip(editions,files)if k in w)
        code=codes[r['country']]if r else ''
        hold=[]
        if r:
            overlay=land['2',k]['interior']
            if code not in overlay.split():hold.append('Country screen'if overlay else 'No land match')
            if k in flags:hold.append('Shift beyond both outlines')
        out.append(dict(key=k,name=last['name'],versions=history,code=code,site='NIL-'+k if r and not hold else '',
            hold=' / '.join(hold),mine=int(bool(r and 'Mine'in r['kind'].split(';'))),added=int(bool(r and k not in b)),
            moved=int(bool(r and k in b and round(dist(xy(r),xy(b[k])))>1000))))
    table('index',out)
    countries=[]
    for t in ref('Nile-countries'):
        rows=[v for v in out if v['code']==t['key']]
        w=[v for v in rows if v['site']]
        mines=[v for v in w if v['mine']]
        def dual(v):
            f=land['2',v['key']]
            return bool(f['maus']and f['tang'])
        countries.append(dict(key=t['key'],name=t['name'],core=t['existing'],yearbook_unplaced=t['unplaced'],
              entries=len(rows),held=len(rows)-len(w),mine=sum(v['mine']for v in rows),mapped=len(w),mine_mapped=len(mines),
              beyond=sum(near[v['key']]['within_km']=='0'for v in mines),both=sum(dual(v)for v in mines),
              moved=sum(v['moved']for v in rows),added=sum(v['added']for v in rows)))
    assert sum(t['entries']for t in countries)==len(c)
    assert len(flags)==8 and len(out)==9135 and summary[1]['moved']==448
    table('countries',countries)
    print('Public catalogue',len(out),'IDs.',{col:sum(t[col]for t in countries)for col in list(countries[0])[4:]})
    print('Holds',collections.Counter(t['hold']for t in out if t['hold']))

def surveys(txt):
    from lxml import html
    def body(f):
        doc=html.fromstring((cache/(f+'.html')).read_bytes().decode('utf8'))
        for el in doc.xpath('//script|//style'):el.drop_tree()
        return norm(doc.text_content())
    assert all(v in body('mine')for v in ('5 км к западу от Зун-Холбинского','1961','апреле 2001','2003 году'))
    assert 'штольне №6 и отвалах штольни №8'in txt['bar',173]
    assert all(v in txt['bar',174]for v in ('320–600','2.46','13.83','0.00–0.82','200 ± 25','400 мкм'))
    z=txt['zun',21].replace('‐','-').replace('−','-')
    for r in ref('Sayan-fluids'):
        assert r['sha256']==sha((cache/'zun.pdf').read_bytes())
        fields=[r['number'],r['sample']]+[str(float(r[k])).removesuffix('.0') for k in ('eutectic_C','ice_C','homogenization_C','NaCl_eq_wt_pct','calculated_kbar') if r[k]]
        assert ' '.join(fields)in z,fields
    assert 'CC BY 4.0'in body('ic')
    assert '13.830000'in body('hlj')
    permits=[]
    for f in ('end','reg'):
        for row in html.fromstring((cache/(f+'.html')).read_bytes().decode('utf8')).xpath('//tr'):
            v=norm(' '.join(row.itertext()))
            if 'T2300002011053010044367'not in v:continue
            seq=v.split()
            assert '多宝山铜矿外围' in v
            permits.append(dict(file=f+'.html',row=seq[0],number=next(t for t in seq if 'T2300'in t),
                                issued=seq[-3]if f=='reg'else '',start=seq[-2],end=seq[-1],text_sha256=sha(v.encode())))
    assert [t['row']for t in permits]==['7','3','9']
    table('rights',permits)
    assert '50' in body('hlj')and 'T2300002011053010044367'in body('hlj')
    assert all(x in body('zijin')for x in ('铜11.20万吨','钼2628吨','金2.88吨','银38.87吨'))
    rows=re.findall(r"""(\d+) (125°\d+'[.\d]+") (50°\d+'[.\d]+")""",body('hlj'))
    assert len(rows)==16 and '17 0 0'in body('hlj')
    table('vertices',[dict(key='B'+i,raw_lon=x,raw_lat=y)for i,x,y in rows])
    assert 'NAD83/Zone 20'in txt['east',80]and'ceased in early 1992'in txt['east',63]
    t=txt['east',85]
    assert 'E (NAD83) N (NAD83)' in t
    collars=re.findall(r'((?:EK|DP)AV-15-\d{3}) (\d{7}) (\d{6}) (\d+) (-?\d+) (\d+) (\S+) (\S+) (\S+) (\S+) (\S+)',t)
    assert len(collars)==22
    table('drills',[dict(zip('key printed_E printed_N elevation_m dip azimuth start finish planned_m EOH_m cumulative_m'.split(),v))for v in collars])
    t=txt['duo',7]
    fields=re.findall(r'Stage ([ⅢⅠ]) (DBS\w+) (\d+) (\d+\.\d) (-\d+\.\d) (\d+\.\d)',t)
    assert len(fields)==10
    table('isotopes',[dict(key=k,row=i,stage='I'if a=='Ⅰ'else 'III',T_C=x,quartz_O18=o,water_D=h,calc_water_O18=y)for i,(a,k,x,o,h,y)in enumerate(fields,1)])
    assert 'Table 2'in txt['duo',5]and sum(txt['duo',j].count('Table 2')for j in pages['duo'])==1
    assert '555'in txt['duo',5]and'RM-1000'in txt['duo',6]
    assert all(k in t for k in ('DBS039','DBS033','DBS066','1065','1386','1282','3400'))
    raman=[
        ('A','DBS039','L-V','Vapour','H2O','3400'),
        ('B','DBS033','L-V','Liquid','H2O','3400'),
        ('C','DBS066','CO2-H2O','Carbonic','H2O, CO2','3400, 1386, 1282'),
        ('D','DBS039','LCO2','Carbonic','CO2','1386, 1282')]
    table('raman',[dict(key='R'+k,panel=k,sample=s,kind=f,phase=p,labels=l,cm_inverse=v)for k,s,f,p,l,v in raman])

def sayan(files):
    table('barun',[
        dict(key='B1',stage='Early',association='Native Au I in quartz with pyrite I',evidence='Disseminated grains up to 30 µm in altered granite gneiss.',constraint='No fluid analysis reported'),
        dict(key='B2',stage='Hotter sulphides',association='Pyrite II, pyrrhotite, chalcopyrite I and argentite',evidence='Fractured pyrite II contains sulphide intergrowths.',constraint='320–600 °C suggested by mineral association'),
        dict(key='B3',stage='Intermediate',association='Pyrite III with sphalerite I',evidence='Sphalerite I contains 2.46–13.83 wt% Fe.',constraint='Solid composition only'),
        dict(key='B4',stage='Late gold',association='Galena, sphalerite II, chalcopyrite II, sulfosalts, acanthite and Au II',evidence='0.00–0.82 wt% Fe in sphalerite II. Gold grains reach 400 µm.',constraint='Upper bound of 200 ± 25 °C from mineral thermometry')])
    gold=files[-1]['ICMM13353']
    assert 'Barun Kholba'in gold['group']
    tests={}
    for q in ref('Sayan-positions'):
        for i,n in [('1','first'),('2','second')]:
            site=float(q['lon'+i]),float(q['lat'+i])
            az,_,m=g.inv(*xy(gold),*site)
            tests[q[n]]=dict(reference=q[n],lon=site[0],lat=site[1],distance_m=f'{m:.2f}',bearing=f'{az%360:.1f}',url=q[n+'_url'])
    assert len(tests)==3
    table('sayan',list(tests.values()))

def field(files):
    sayan(files)
    proj=Transformer.from_crs(26920,4326,always_xy=True)
    collars=[]
    total=0
    for r in read('drills'):
        total+=float(r['EOH_m'])
        assert total==float(r['cumulative_m'].replace(',',''))
        x,y=int(r['printed_N']),int(r['printed_E'])
        assert 282000<x<286500 and 4886000<y<4888000
        lon,lat=proj.transform(x,y)
        collars.append(dict(key=r['key'],east=x,north=y,lon=f'{lon:.8f}',lat=f'{lat:.8f}'))
    assert len(collars)==22 and total==4513.5
    table('collars',collars)
    values=[]
    for r in read('isotopes'):
        a=3.306e6/(float(r['T_C'])+273.15)**2-2.71
        q=float(r['quartz_O18'])
        approx=q-a
        exact=(1000+q)*math.exp(-a/1000)-1000
        assert abs(approx-float(r['calc_water_O18']))<.05
        values.append(dict(key=r['key'],fractionation=f'{a:.5f}',linear=f'{approx:.5f}',ratio=f'{exact:.5f}'))
    table('oxygen',values)
    def dms(s):
        a,b,c=map(float,re.findall(r'[\d.]+',s))
        return a+b/60+c/3600
    points=[(dms(r['raw_lon']),dms(r['raw_lat']))for r in read('vertices')]
    area=abs(Geod(ellps='GRS80').polygon_area_perimeter(*zip(*points))[0])/1e6
    x,y=Transformer.from_crs(4490,'+proj=laea +ellps=GRS80 +lat_0=50.2 +lon_0=125.8',always_xy=True).transform(*zip(*points))
    projected=abs(sum(x[i]*y[i-1]-x[i-1]*y[i]for i in range(len(x))))/2e6
    assert len(points)==16 and 32.10<area<32.11 and abs(projected-area)<.0001
    table('area',[dict(printed_km2='13.830000',outside_ring_km2=f'{area:.6f}',equal_area_km2=f'{projected:.6f}')])
    checks=[]
    for k,w in zip(editions,files):
        for t in read('references'):
            r=w[t['key']]
            checks.append(dict(key=t['key'],edition=k,ref=t['record'],metres=f'{dist(xy(r),xy(t)):.2f}'))
        for t in collars:
            key='ICMM05062'
            checks.append(dict(key=key,edition=k,ref=t['key'],metres=f'{dist(xy(w[key]),xy(t)):.2f}'))
    table('controls',checks)
    assert len(checks)==102

def fluids():
    # PDF 6, section 4.2. The publication does not pair individual temperatures with salinities.
    bands=[
        ('I','All','245-400','1.7-11.7','0.5-0.9','Range in section 4.2. The abstract and conclusion give 6–10, the narrower carbonic interval.'),
        ('I','CO2-H2O','360-380','6-10','0.6-0.9','Concentration of total homogenization values. Partial CO₂ homogenization −7.5 to +30 °C.'),
        ('II','L-V','135-175 / 260-300','1-6 / 12-23','0.7-1.1','Authors associate the lower peak with later activity. The two salinity modes have no stated one-to-one pairing with the peaks.'),
        ('II','CO2-H2O','280-300','2-6','0.3-0.7','Approximate totals. Partial CO₂ temperatures 28.2 to 32.4 °C as reported.'),
        ('II','L-V-S','265-310','35-39','','Rare daughter-bearing inclusions. Dissolution can precede or follow liquid–vapour homogenization.'),
        ('III','L-V','130-165 / 200-280','0.1-24.8','0.5-1.0','Authors relate much of the lower interval to later fluids. They favour the upper interval as minimum ore temperatures.'),
        ('III','CO2-H2O','260-280','6-10','0.6-0.7','Partial CO₂ temperatures 26.4 to 29.6 °C.'),
        ('IV','L-V','125-170','0.5-12.8','0.8-0.9','Mostly 4–10 wt% equivalent. Barren quartz and calcite.')]
    table('fluids',[dict(key='D'+str(i),stage=s,kind=f,Th_C=t,salinity_wt_NaCl_eq=v,density_g_cm3=d,note=n)for i,(s,f,t,v,d,n)in enumerate(bands,1)])
    stages=[
      ('I','K-feldspar and quartz','375-650','110-160','Early potassic alteration. Weak copper is reported here too.','64 Fig. 2A and text'),
      ('II','Quartz and molybdenite','310-350','58-80','Most Mo follows stage I. Veins fill earlier K-feldspar–quartz or epidote–quartz. Later chalcopyrite-bearing veins cut Mo veins.','64 Figs. 2B–C and text'),
      ('III','Chalcopyrite, pyrite, bornite and quartz','210-290','8-17','Veinlets cut I and II. The authors distinguish copper before foliation from finer copper along later foliated joints.','64–65 Figs. 2D–E and 3D and text'),
      ('IV','Calcite and quartz','','','Barren calcite–quartz cuts epidote veins and chalcopyrite–quartz. This does not order the two earlier veins relative to each other.','64 Fig. 2F and 65 §3.2')]
    table('stages',[dict(stage=a,assemblage=b,estimated_C=c,estimated_MPa=d,observation=e,at=f)for a,b,c,d,e,f in stages])

def second_pass():
    import subprocess
    def pop(k,i):
        return norm(subprocess.check_output(['pdftotext','-f',str(i),'-l',str(i),'-layout','-enc','UTF-8',str(cache/(k+'.pdf')),'-']).decode('utf8'))
    t=pop('bar',174)
    assert all(v in t for v in ('320–600','13.83','0.00–0.82','400'))
    t=pop('east',85)
    for r in read('drills'):assert ' '.join(r.values())in t,r
    t=pop('duo',7)
    for r in read('isotopes'):
        assert ' '.join(list(r.values())[3:])in t.split(r['key'])[-1][:35],r
    t=re.sub(r'\s+|%','',pop('duo',6))
    for r in read('fluids'):
        for v in ('Th_C','salinity_wt_NaCl_eq','density_g_cm3'):
            for s in r[v].split(' / '):assert s in t or s.replace('-','to') in t,s
    for k in ('196','600','555','Bodnar'):assert k in pop('duo',5)
    assert '7,270'in pop('ed2',14)
    # Independent inverse with Vincenty's short-line ellipsoid iteration for the version comparisons.
    from math import atan,tan,sin,cos,sqrt,radians,degrees,atan2
    def inverse(a,b):
        f=1/298.257223563
        r=6378137*(1-f)
        u,v=(atan((1-f)*tan(radians(y)))for x,y in (a,b))
        w=l=radians(b[0]-a[0])
        for _ in range(30):
            east=cos(v)*sin(w)
            north=cos(u)*sin(v)-sin(u)*cos(v)*cos(w)
            s=sqrt(east**2+north**2)
            c=sin(u)*sin(v)+cos(u)*cos(v)*cos(w)
            sig=atan2(s,c)
            h=cos(u)*east/s
            z=1-h*h
            j=c-2*sin(u)*sin(v)/z if z else 0
            t=f/16*z*(4+f*(4-3*z))
            new=l+(1-t)*f*h*(sig+t*s*(j+t*c*(2*j*j-1)))
            if abs(new-w)<1e-15:break
            w=new
        else:raise ValueError('No convergence')
        u2=z*((6378137/r)**2-1)
        A=1+u2/16384*(4096+u2*(-768+u2*(320-175*u2)))
        B=u2/1024*(256+u2*(-128+u2*(74-47*u2)))
        ds=B*s*(j+B/4*(c*(-1+2*j*j)-B/6*j*(-3+4*s*s)*(-3+4*j*j)))
        return degrees(atan2(east,north))%360,r*A*(sig-ds)
    _,b,c=editions_by_id()
    checked=[]
    for v in read('changes'):
        if v['earlier']!='15' or float(v['distance_m'])<.1:continue
        k=v['key']
        az,m=inverse(xy(b[k]),xy(c[k]))
        assert abs(m-float(v['distance_m']))<.001,k
        if round(m)>1000:
            assert abs((az-float(v['bearing'])+180)%360-180)<.00001,k
            assert bool(v['direction'])==(abs(az-45*round(az/45))<.01)
            checked.append(v)
    assert len(checked)==448 and sum(bool(t['direction'])for t in checked)==391
    print('Independent PDF extraction and Vincenty check passed')

def build(original=False,rows=None):
    if original:
        txt=originals()
        extract()
        surveys(txt)
    files=editions_by_id()
    if original:
        spatial(files)
        if rows is None:
            import kian
            rows=kian.core()
        investigate(rows,files[-1])
    coverage(files)
    field(files)
    fluids()
    obj={k:read(k)for k in 'sources pages barun sayan pairs countries drills collars controls area rights references fluids stages raman isotopes oxygen'.split()}
    for k in ('entries','land','near','index'):
        data=read(k)
        obj[k]=[list(data[0])]+[list(t.values())for t in data]
    obj['moves']=[r for r in read('changes')if r['earlier']=='15' and r['later']=='2' and float(r['distance_m'])>0]
    put('.json',(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())

def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['shift_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Shift*')if p.suffix in ('.csv','.json')}
    valid={'TW-'+str(p[0])for p in data['foot']}|{'MV-'+str(p[0])for p in data['maus']}
    for t in read('land'):
        assert set((t['maus']+' '+t['tang']).split())<=valid
    # Independent candidate selection on WGS84 geocentric chords. Each chord
    # is at most the surface distance, even at the antimeridian and poles.
    from scipy.spatial import cKDTree
    import numpy as np
    ecef=Transformer.from_crs(4979,4978,always_xy=True)
    def xyz(a):
        x,y=np.array(a,dtype=float).T
        return np.stack(ecef.transform(x,y,np.zeros(len(a))),axis=1)
    positions=data['rows']
    tree=cKDTree(xyz([p[:2]for p in positions]))
    current=editions_by_id()[2]
    checks=keyed('near')
    ids=list(current)
    groups=tree.query_ball_point(xyz([xy(t)for t in current.values()]),10000.01)
    for k,group in zip(ids,groups,strict=True):
        r=checks[k]
        p=xy(current[k])
        candidates=[(dist(p,positions[i][:2]),positions[i][7])for i in group]
        found=[v for v in candidates if v[0]<=10000]
        assert int(r['within_10km'])==len(found)and int(r['within_km'])==sum(m<=1000 for m,id in found)
        if found:
            m,closest=min(found)
            assert r['closest']==closest and r['metres']==f'{m:.3f}'
        else:assert not r['metres']and not r['closest']
    for t in read('references'):
        p=rows[t['record']]
        assert (p[2],p[4],tuple(p[:2]))==(t['name'],t['commodity'],xy(t))

if __name__=='__main__':
    assert '--write' not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second_pass()

"""Thai workings, published operating counts and Huai Kham On vein evidence.
Run from source/occurrences. --sources for local source replay, --write to regenerate.
"""
import csv, datetime, hashlib, io, json, math, re, sys
from collections import defaultdict,Counter
from pathlib import Path
from disc import ref, root, sha, dist
d=Path('atlas36/th48')
pack=lambda t:json.dumps(t,ensure_ascii=False,separators=(',',':'))
norm=lambda s:' '.join(s.split())
th=next(t for t in ref('country-coverage')if t['code']=='TH')
year=[t for t in ref('Yearbook')if t['code']=='TH']
get=lambda f:json.loads((d/(f+'.json')).read_bytes())
read=lambda k:ref('Lampang-'+k)

def extract():
    import pyogrio
    from community_quarries import timestamp
    f=d/'th.osm.pbf'
    assert hashlib.md5(f.read_bytes()).hexdigest()==(d/'th.osm.pbf.md5').read_text().split()[0]
    print(timestamp(f),flush=True)
    m,_,w,r=pyogrio.raw.read(f,layer='multipolygons',where="""landuse='quarry' OR other_tags LIKE '%"industrial"=>"mine"%'""")
    assert m['crs']=='EPSG:4326'
    out=[]
    for b,a in zip(w,zip(*r)):
        t=dict(zip(m['fields'],a))
        k=('W'+t['osm_way_id'] if t['osm_way_id'] else 'R'+t['osm_id'])
        tags=dict(re.findall(r'"([^"]+)"=>"([^"]*)"',t['other_tags']or''))
        assert t['landuse']=='quarry'or tags.get('industrial')=='mine'
        out.append([k,t['landuse'],t['name']or'',{v:tags[v]for v in 'industrial name:th name:en product resource quarry disused abandoned operator start_date end_date'.split() if v in tags},b.hex()])
    assert len(set(z[0]for z in out))==len(out)
    (d/'raw.json').write_text(pack(sorted(out)),encoding='utf8')
    print(len(out),'OSM objects')
def put(t,raw):
    f=root/('Vugg-Lampang'+t)
    if '--write'in sys.argv:f.write_bytes(raw)
    assert f.read_bytes()==raw,f

def table(k,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())

def hashes():
    return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Lampang*'))if p.suffix in ('.csv','.json')}

def overlay(data):
    import pyogrio,shapely as sh,yearbook
    from pyproj import Geod
    path='/vsizip/'+(d/'th.zip').resolve().as_posix()+'/tha_admin_boundaries.gdb'
    assert (d/'th.zip').stat().st_size==get('hdx')['result']['resources'][0]['size']
    raw=get('raw')
    geo=sh.from_wkb([bytes.fromhex(t[-1])for t in raw])
    assert len(raw)==368 and all(sh.is_valid(geo))
    pt=sh.point_on_surface(geo)
    assert all(sh.contains(geo,pt))
    core={r[7]:r for r in data['rows']if r[3]=='Thailand'}
    assert len(core)==200
    # Strict containment of the published primary positions, before sketch simplification.
    # The nine pairs in the field guide are leads only. Never merge or reassign a point.
    inside=defaultdict(list)
    polygons=sh.STRtree(geo)
    for k,t in core.items():
        for i in polygons.query(sh.Point(*t[:2]),predicate='within'):
            inside[raw[i][0]].append(k)
    assert {k:sorted(v) for k,v in inside.items()}=={
        'W106997571':['GIO-100000128618','GIO-100000128635'],
        'W238454732':['ASI-1400','GCO-0953','SWA-THA042'],
        'W314943640':['SWA-THA059'],'W497337508':['SWA-THA073'],
        'W764532326':['SWA-THA074'],'W971520174':['SWA-THA119']}
    pts=[[float(q.x),float(q.y),r[0],'TH','','','',r[0]]for q,r in zip(pt,raw)]
    _,changes,issues=yearbook.spatial(pts,[dict(code='TH',source_label='TH')])
    assert len(changes)==len(issues)==7
    holds={q['id']:(q['units']or q['reason']) for q in issues}
    # Compare a polygon interior AND the complete footprint at each admin level.
    rows=defaultdict(dict)
    names={}; coreprov={}
    fields=[]
    for level,number in [(1,77),(2,928),(3,7425)]:
        fields+=['adm'+str(level)+'_'+v for v in ('pcode','name','name1')]
        m,_,w,a=pyogrio.raw.read(path,layer='tha_admin'+str(level),columns=fields)
        p=sh.from_wkb(w)
        assert m['crs']=='EPSG:4326'and len(p)==number and all(sh.is_valid(p))
        labels=list(zip(*(a[list(m['fields']).index(k)]for k in fields)))
        for row in labels:
            names[row[-3]]=row
        tree=sh.STRtree(p)
        hits=defaultdict(list)
        overlap=defaultdict(list)
        for i,j in tree.query(pt,predicate='within').T:hits[int(i)].append(labels[j][-3])
        for i,j in tree.query(geo,predicate='intersects').T:
            if sh.intersection(geo[i],p[j]).area>0:overlap[int(i)].append(labels[j][-3])
        key=['','province','district','subdistrict'][level]
        for i,t in enumerate(raw):
            assert len(hits[i])<=1
            item=rows[t[0]]
            item[key]=' '.join(hits[i])
            item[key+'_all']=' '.join(sorted(overlap[i]))
            if hits[i]:assert hits[i][0]in overlap[i]
        if level==1:
            for k,t in core.items():
                coreprov[k]=[labels[j][-3] for j in tree.query(sh.Point(*t[:2]),predicate='within')]
    geod=Geod(ellps='WGS84')
    out=[]
    for i,(k,kind,n,t,b)in enumerate(raw):
        q=pt[i]
        r=rows[k];p=r['province'];a=r['district'];v=r['subdistrict']
        assert (v and v.startswith(a+'.')and a.startswith(p+'.'))or not(p or a or v)
        loc=names.get(v,['']*9)
        hold=[]
        if k in holds:hold.append('Natural Earth · '+holds[k])
        if not v:hold.append('No Thai survey unit')
        x,y=round(q.x,7),round(q.y,7)
        assert geo[i].contains(sh.Point(x,y))
        rings=[[[[round(x1,7),round(y1,7)]for x1,y1 in r.coords]for r in [part.exterior,*part.interiors]]
               for part in sh.get_parts(geo[i].simplify(.000035,preserve_topology=True))]
        out.append(dict(key=k,site=''if hold else 'LPT-'+k,hold=' · '.join(hold),name=n,english=t.get('name:en',''),landuse=kind,
            industrial=t.get('industrial',''),operator=t.get('operator',''),resource=t.get('resource',''),product=t.get('product',''),
            lon=x,lat=y,**r,prov=loc[1],amphoe=loc[4],tambon=loc[7],thai=loc[8],
            area_m2=round(sum(abs(geod.geometry_area_perimeter(sh.orient_polygons(g))[0])for g in geo[i].geoms)),
            wkb_sha256=sha(bytes.fromhex(b)),sketch=pack(rings)))
    (d/'overlay.json').write_text(pack([out,names,coreprov]),encoding='utf8')

# DPIM upper south, printed pp. 37–44. Keyed visually in page and province order.
# One row stays one row, even where several localities and products are pooled.
localities="""kp 068.012.008 คลองปราบ
kn 068.015.005 เขานิพันธ์
la 068.012.004 ลำพูน
tu 068.002.011 ท่าอุแท
tt 068.012.010 ทุ่งเตาใหม่
pp 068.012.002 พรุพี
bs 068.015.002 บ้านส้อง
cs 068.002.006 ช้างซ้าย
bt 068.008.008 บ้านทำเนียบ
pa 068.003.004 ปากแพรก
ts 068.017.002 ท่าสะท้อน
kr 068.002.005 กรูด
pw 068.002.007 พลายวาส
ds 068.003.001 ดอนสัก
bw 068.016.003 บางสวรรค์
pr 068.002.008 ป่าร่อน
th 068.002.002 ท่าทอง
ka 068.002.003 กะแดะ
tr 068.002.012 ทุ่งรัง
td 066.001.005 ตากแดด
be 066.001.004 บางเตย
ly 066.004.005 หล่อยูง
tl 066.007.004 ถ้ำทองหลาง
nk 070.002.004 นากระตาม
kh 070.001.013 ขุนกระทิง
sp 070.003.003 สะพลี
ry 070.007.003 ทุ่งระยะ
da 070.007.006 ด่านสวี
ta 070.008.003 ตะโก
du 065.007.002 ดินอุดม
tp 065.001.006 ทับปริก
na 065.002.005 หน้าเขา
kt 065.006.003 เขาต่อ
ao 065.005.005 อ่าวลึกน้อย
hs 069.001.007 หาดส้มแป้น
tn 067.001.002 ตลาดเหนือ
mo 066.003.003 เหมาะ
ph 070.006.003 ปังหวาน"""
blocks="""M 31 1 kp:g kp:ga kp,kn:ga la,kn,tu:gad tt:ga tt:ga pp,bs:ga pp:ga bs:g kn:ga kn:ga cs:ga cs:ga cs,bt:gald
M 32 15 cs:ga tu:ld pa:ld ts,kr:l bt,kr:l bt:l pw:l bt:ld ds:d tu:d bw:l tt:ga pr:g bs:ga
M 33 29 pp:ga bt:ld tt:ga cs:ga bw:l bs:ga
M 34 1 td:s be:l ly:r tl:d
M 34 1 nk:l kh:l sp:l ry:l da:v ta:v
M 35 1 du:c du:l tp:l tp:l na:l kt:d ao:ld
M 35 1 hs:k hs:k hs:k
C 36 1 bt:l:1/2523 bt:ld:1/2537 kr:l:2/2537 pw:l:2/2539 ts:l:2/2541 bw:l:2/2559 tu:ld:1/2550 kr:l:1/2554
C 36 1 td:s:1/2552 be:l:1/2539 tl:d:1/2541 ly:r:1/2546
C 36 1 tp:l:1/2541 na:l:2/2542 du:l:3/2541 tp:l:1/2545 tp:l:1/2550 tp:l:1/2552
C 36 1 kh:l:2/2522 sp:l:2/2526 nk:l:1/2536 ry:l:1/2538
D 37 1 tn:t:1/2551
D 37 1 mo:t:1/2541 tl:d:1/2551
D 37 1 hs:k:1/2546 hs:k:1/2558
D 37 1 la:ga:4/2548 bt:d:2/2551 pa:d:3/2551 pp:g:1/2554 th:d:1/2556 ka:d:1/2559 cs:ga:3/2556 cs:g:4/2556 bs:g:1/2561 bt:d:3/2557 tr:ga:3/2558 pp:g:2/2559 tu:l:2/2560 tu:d:2/2561 cs:g:4/2561
D 38 1 nk:v:1/2556 ph:x:1/2561 ta:v:1/2562"""
goods=dict(g='gypsum',a='anhydrite',l='limestone',d='dolomite',s='sandstone',r='granite',v='glass sand',c='cement clay',k='kaolin',t='tin + associated minerals',x='tin and tantalum')
leads={
 'M068-3':('THA0064','Vanich Gypsum · Khlong Prap is one of two localities.'),
 'M068-8':('THA0049','General Mining and Trading · Phru Phi differs from Khlong Prap.'),
 'M068-13':('THA0050','Gypsum Wealth · compare district spellings. Subdistrict identity unconfirmed.'),
 'M068-14':('THA0048','Chokephana (2512) · neither listed district is Phunphin.'),
 'M068-31':('THA0057','P.O.S. Mining · Ban Na San differs from Kanchandit.'),
 'D068-8':('THA0048','Chokephana (2512) · Chang Sai processing licence, no proof of extraction at Phunphin.'),
 'D068-11':('THA0057','P.O.S. Mining · compare the Kanchanadit dressing site with the different district of holder 31.'),
 'D068-10':('THA0167','Thaksin Dolomite · dressing licence alone cannot establish a quarry.'),
 **{k:('THA0175','ศิลาชัยสุราษฎร์ · Silachai name and locality lead. See ONEP renewal application.')
    for k in ('M068-30','C068-2','D068-2')}}
def directory(names):
    codes={}
    for row in localities.splitlines():
        k,v,local=row.split()
        codes[k]='THA.'+v
        assert names[codes[k]][8]==local,(local,names[codes[k]])
    out=[]
    for line in blocks.splitlines():
        kind,page,start,*rows=line.split()
        for no,entry in enumerate(rows,int(start)):
            places,items,*licence=entry.split(':')
            ids=[codes[k]for k in places.split(',')]
            loc=[names[k]for k in ids]
            p=loc[0][0]
            assert all(t[0]==p for t in loc)and bool(licence)==(kind!='M')
            key=kind+p[-3:]+'-'+str(no)
            facility,note=leads.get(key,('',''))
            out.append(dict(key=key,role=dict(M='Holder / contractor',C='Crushing',D='Dressing')[kind],
                pdf=page,printed=str(int(page)+6),ordinal=str(no),licence=''.join(licence),province=p,prov=loc[0][1],
                subdistricts=' '.join(ids),places=' | '.join(t[7]+' · '+t[8]+' / '+t[4] for t in loc),
                materials=', '.join(('construction 'if kind=='M'and g in 'lsr'else '')+goods[g] for g in items),
                candidate=facility,note=note))
    assert len(set(t['key'] for t in out))==99 and Counter(t['key'][0] for t in out)==dict(M=54,C=22,D=23)
    return out

def operating(names):
    aliases={'Prachup Khiri Khan':'Prachuap Khiri Khan','Nong Bua Lumphu':'Nong Bua Lam Phu',
             'Cha Choeng Sao':'Chachoengsao','Sara Buri':'Saraburi'}
    by={v[1]:k for k,v in names.items()if len(v)==3}
    out=[]
    for i,t in enumerate(csv.DictReader((d/'sector.csv').read_text('utf-8-sig').splitlines()),2):
        v=t['province'].strip()
        out.append(dict(key='S'+str(i),province=by[aliases.get(v,v)],source_label=v,kind=t['kind'],count=t['number_operating']))
    return out

files="""th.osm.pbf th.osm.pbf.md5 th.zip hdx.json sector.csv mining-concession-report.json sil.pdf eia.pdf usgs.pdf kings.pdf lease.pdf mine.html hk.pdf final.json""".split()
pages={'sil':[1]+list(range(31,39)),'eia':[3],'usgs':[9],'kings':[15],'lease':[16],
       'hk':[1,3,37,38,44,54,55,73,74,86,87,103,105,107,108]}
def sources():
    import fitz
    out=[]
    for f in files:
        b=(d/f).read_bytes()
        out.append(dict(key=f,file=f,url=(d/(f+'.url')).read_text('utf8').strip(),size=len(b),sha256=sha(b)))
    for f,url,h in [('asia22.zip','input_or_query',next(t for t in ref('regional-sources') if t['file']=='asia22.zip')),
                    ('ne-units.zip','url',next(t for t in ref('Disc-sources') if t['source']=='ne-units.zip'))]:
        b=Path(f).read_bytes()
        assert sha(b)==h['sha256']
        out.append(dict(key=f,file=f,url=h[url],size=len(b),sha256=sha(b)))
    assert '240° to 280°'in get('final')['message']['abstract']
    assert any('2564'in t['name']and t['id']in out[4]['url'] for t in get('mining-concession-report')['result']['resources'])
    assert out[2]['url']==get('hdx')['result']['resources'][0]['url']
    table('sources',out)
    out=[]
    for k,ns in pages.items():
        with fitz.open(d/(k+'.pdf'))as pdf:
            for n in ns:
                pix=pdf[n-1].get_pixmap(colorspace=fitz.csRGB,alpha=False)
                out.append(dict(file=k+'.pdf',pdf=n,width=pix.width,height=pix.height,rgb_sha256=sha(pix.samples),pymupdf=fitz.VersionBind))
    table('pages',out)

def poppler():
    import subprocess
    for k,n,anchors in [
        ('kings',15,['Phichit','Petchabun']),('lease',16,['16MiningLeases','8WasteDumpLeases','11.85']),
        ('usgs',9,['Silachai']),('hk',3,['260°to280°']),('hk',54,['crosscutting','fivestages']),('hk',55,['aftertheformationofquartz','10002L']),
        ('hk',86,['quartzfractures']),('hk',87,['190°to304','119°to197','149°to337','7.7to13.3','1.9to7.7','3.8to5.9','-6.7','-1.8','-59.0'])]:
        s=subprocess.check_output(['pdftotext',*(['-layout']if n==87 else []),'-q','-f',str(n),'-l',str(n),'-enc','UTF-8',str(d/(k+'.pdf')),'-']).decode()
        for a in anchors:assert a in re.sub(r'\s','',s),(k,n,a)
    print('Poppler matched names, tenure, growth, methods, fracture context and temperature/salt anchors')

def positions(data,names,coreprov):
    import pyogrio
    m,_,_,a=pyogrio.raw.read('/vsizip/'+Path('asia22.zip').resolve().as_posix(),read_geometry=False)
    keys='POSITION YEAR COUNTRY COMMODITY LOCATION FAC_NAME FAC_TYPE DMSLAT DMSLONG DDLAT DDLONG PRECISION'.split()
    assert list(m['fields'][:12])==keys
    out=[]
    for t in data['rows']:
        k=t[7]
        if t[3]!='Thailand'or not k.startswith(('ASI-','SWA-')):continue
        p,=coreprov[k]
        prov=names[p][1]
        loc=t[9];yy=precision=dmx=dmy=gap=''
        if k.startswith('ASI'):
            i=int(k[4:])-1
            r=dict(zip(keys,(v[i]for v in a)))
            assert r['POSITION']==i+1 and r['COUNTRY']=='Thailand'and list(t[:2])==[r['DDLONG'],r['DDLAT']]
            loc=r['LOCATION'];yy=int(r['YEAR']);precision=r['PRECISION']
            dmx,dmy=r['DMSLONG'],r['DMSLAT']
            def deg(z):
                h,v=re.findall(r'\d+',z)
                return int(h)+int(v)/60
            gap=dist(t[0],t[1],deg(dmx),deg(dmy))
        match=prov.replace(' ','').lower()in loc.replace(' ','').lower()
        decision='Consistent'if match else 'Multi-province project'if k=='SWA-THA022'else 'Disputed'
        out.append(dict(key=k,name=t[2],commodity=t[4],source_year=yy,location=loc,province=p,prov=prov,
            lon=t[0],lat=t[1],precision=precision,dms_lon=dmx,dms_lat=dmy,dms_offset_km=gap,decision=decision))
    table('positions',sorted(out,key=lambda t:t['key']))

def coverage(a):
    prov=read('provinces')
    work=a['osm'];book=a['directory'];sector=a['operating']
    assert len(prov)==77 and len({t['province'] for t in sector})==58
    assert len(sector)==len({(t['province'],t['kind'])for t in sector})==147 and sum(int(t['count'])for t in sector)==492
    assert len({t['kind']for t in sector})==39 and len({t['facility']for t in year})==58
    assert len(work)==368 and Counter(t['landuse']for t in work if t['site'])=={'quarry':358,'industrial':2}
    assert sum(bool(t['resource'])for t in work if t['site'])==15
    assert sum(' 'in t['province_all']for t in work if t['site'])==5
    assert sum(' 'in t['subdistrict_all']for t in work if t['site'])==47
    assert all(t['candidate']in {q['facility']for q in year}for t in book if t['candidate'])
    ledger=[]
    for r in prov:
        p=r['province']
        ys=[t for t in year if t['division']==r['name']]
        ids={t['facility']for t in ys}
        q=[t for t in sector if t['province']==p]
        seen=[t for t in work if t['site'] and t['province']==p]
        touched=[t for t in work if t['site']and p in t['province_all'].split()]
        listings=Counter(t['key'][0]for t in book if t['province']==p)
        ledger.append(dict(key=p.replace('.','-'),**r,yearbook=len(ids),unplaced=len({t['facility']for t in ys if not t['site']}),
            reported=sum(int(t['count'])for t in q)if q else '',materials=len(q),holders=listings['M'],
            crushing=listings['C'],dressing=listings['D'],interiors=len(seen),touching=len(touched),resources=sum(bool(t['resource'])for t in seen)))
    assert sum(t['yearbook']for t in ledger)==58 and sum(t['unplaced']for t in ledger)==56
    table('ledger',ledger)
    table('facilities',[dict(key=k,province=next(r['province']for r in prov if r['name']==v[0]['division']),
        name=v[0]['name'],operator=v[0]['operator'],place=v[0]['place'],status=v[0]['status'],as_of=v[0]['currentness'],
        goods=' | '.join(t['commodity']+(' · '+t['form']if t['form']else '')for t in v),
        records=' '.join(t['record']for t in v),site=v[0]['site'],source=v[0]['source'])
        for k in sorted({t['facility']for t in year})for v in [[t for t in year if t['facility']==k]]])

def bars(npage):
    # PDF 107, Figure 6. Nominal grid calibrated against integer ticks in each panel.
    import fitz,numpy as np
    with fitz.open(d/'hk.pdf')as doc:
        scale,box=(2.5,(58,97,527,490))if npage==107 else (2.435,(73,70.6,553,482))
        px=doc[npage-1].get_pixmap(colorspace=fitz.csGRAY,matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(*box))
    im=np.frombuffer(px.samples,dtype='uint8').reshape(px.height,px.width)
    for panel,x,y,dx,dy,n,h in [
        ('A',112,267,24.1,24.5,25,9),('B',106,611,24,23.8,25,9),('C',109,934,24.1,24,25,9),
        ('D',787,280,25.1,25,15,9),('E',786,685,25,25,15,13),('F',783,942,25,25,15,7)]:
        counts=[]
        for i in range(n):
            a=round(x+dx*i)
            rows=0
            for k in range(1,h+1):
                b=round(y-dy*k)
                darkness=(255-im[b-4:b+5,a-7:a+7]).mean(axis=1).max()
                if darkness<55:break
                rows+=1
            counts.append(rows)
        yield panel,counts

# Visually counted first. Independently check the cell boundaries in both report copies.
counts={
    'A':[0]*9+[1,2,0,2,0,5,7,4,5,4,1,3]+[0]*4,
    'B':[0]*4+[1,1,2,1,1,2,0,0,2,2,5,0,0,1,6,0,1,0,1,0,0],
    'C':[0,1,1,2,3,4,2,0,1]+[0]*16,
    'D':[0]*6+[1,1,8,6,6,3,7,1,0],
    'E':[0]*3+[1,13,12]+[0]*9,
    'F':[0,1,3,4,1,2,1,2]+[0]*7}
def histogram():
    assert [sum(z)for z in counts.values()]==[34,26,14,33,26,14]
    table('bins',[dict(key=k+str(i),population=('IA','II','IB')[j%3],panel=k,
        axis='Total Th °C'if j<3 else 'wt% NaCl equivalent',bin_from=start+i*step,bin_to=start+(i+1)*step,count=v)
        for j,(k,series)in enumerate(counts.items()) for start,step in ([(100,10)]if j<3 else [(0,1)])
        for i,v in enumerate(series)])

# Table 1 (PDF 37). Population intervals are NOT pairs of individual measurements.
def science():
    from suyoc import melt
    rows=[]
    for i,(k,phase,stages,th_lo,th_hi,mode,s_lo,s_hi,te,ice,clath,co2,partial,te2,ice2,co22)in enumerate([
        ('IA','Liquid-rich · two phases','I–III',190,304,260,7.7,13.3,'-31.1 -26.7','-10.8 -6.1','','','','-31.1 -27.9','-10.8 -6.7',''),
        ('II','Aqueous + liquid and vapour CO₂','I–III',149,337,280,3.8,5.9,'','','6.9 8.1','-58.3 -54.0','26.9 30.3','','','-59.0 -54.0'),
        ('IB','Liquid-rich · quartz fractures','III',119,197,'',1.9,7.7,'-29.1 -27.4','-6.1 -1.5','','','','-29.1 -27.4','-6.1 -1.8',''),
        ('III','Mainly CO₂ vapour','Unassigned','','','','','','','','','','','','','')],1):
        def alt(pair):
            return ' '.join('%.3f'%melt(x)for x in reversed(pair.split()))
        rows.append(dict(key=k,phase=phase,stage=stages,table_row=i if i<4 else '',total_Th_low_C=th_lo,total_Th_high_C=th_hi,
            mode_C=mode,salt_low_wt_pct_NaCl_equiv=s_lo,salt_high_wt_pct_NaCl_equiv=s_hi,
            first_ice_C=te,final_ice_C=ice,clathrate_C=clath,CO2_melt_C=co2,CO2_Th_C=partial,
            prose_first_ice_C=te2,prose_final_ice_C=ice2,prose_CO2_melt_C=co22,
            binary_from_table_wt_pct=alt(ice),binary_from_prose_wt_pct=alt(ice2)))
    table('fluids',rows)
    stages=[
      ('I','132–134','Milky microcrystalline quartz, calcite, pyrite and galena. Minor native gold, chalcopyrite, sphalerite and illite.',
       'Figure 4 shows fewer calcite and galena than the description suggests.'),
      ('II','134–136','Milky quartz dominates. Calcite, pyrite and galena with trace illite, sphalerite, chalcopyrite and native gold.',
       'Native gold is a trace constituent in the text. The chart draws a moderate bar.'),
      ('III','136–140','Microcrystalline quartz with dolomite, calcite, pyrite, electrum and trace chalcopyrite.',
       'The text also spans native gold across I–III. Electrum has no separate bar. Type IB occupies quartz fractures.'),
      ('IV','140–143','Quartz crystals precede calcite and dolomite. Chlorite and illite also occur.',
       'Only the text establishes the within-stage sequence here. Relative order between carbonates is open.'),
      ('V','144–145','Dolomite dominates, with minor quartz and calcite.',
       'Figure 4 omits a V quartz bar. The journal abstract counts four quartz stages.')]
    table('growth',[dict(key=k,lines=n,description=x,limit=y)for k,n,x,y in stages])
    out=[]
    for i,row in enumerate(['KN13-1 I 13.1','20-148 I 13.4','20-149 I 13.4','12-46. II 13.3','18-121A II 13.4',
        'KN12-4 III 12.9','15-8 III 13.2','14-38 IV 13.4','15-17 IV 13.3','14-41 - 9.8','KN12-6 - 11.0'],1):
        sample,stage,o=row.split()
        out.append(dict(key='Q'+str(i),table=2,row=i,sample=sample,stage=stage,phase='Quartz'if stage!='-'else 'Altered andesite lava',
            d13C_PDB_permil='',d18O_SMOW_permil=o))
    for i,row in enumerate(['15-8. III -6.3 14.0 -7.5 12.2','14-38 IV -6.5 10.0','15-17 IV -8.1 12.9 -8.3 11.8','17-100 V -4.1 6.3 -4.1 5.2'],1):
        sample,stage,*v=row.split()
        for j,(c,o)in enumerate(zip(v[::2],v[1::2])):
            out.append(dict(key='CD'[j]+str(i),table=3,row=i,sample=sample,stage=stage,phase=['Calcite','Dolomite'][j],
                d13C_PDB_permil=c,d18O_SMOW_permil=o))
    assert len(out)==18
    table('isotopes',out)

def build(data,original=False):
    if original:
        sources()
        assert dict(bars(44))==counts==dict(bars(107))
        extract()
        overlay(data)
        osm,names,coreprov=get('overlay')
        table('osm',osm)
        table('provinces',[dict(province=k,name=v[1],thai=v[2])for k,v in sorted(names.items())if len(v)==3])
        table('operating',operating(names))
        positions(data,names,coreprov)
        table('directory',directory(names))
    core={t[7]:t for t in data['rows']if t[3]=='Thailand'}
    assert len(core)==int(th['public_records'])
    a={k:read(k)for k in 'sources directory positions operating osm'.split()}
    assert len(read('pages'))==sum(map(len,pages.values()))
    assert {t['key']for t in a['positions']}=={k for k in core if k.startswith(('ASI-','SWA-'))}
    for t in a['positions']:
        v=core[t['key']]
        assert [float(t['lon']),float(t['lat'])]==v[:2] and t['name']==v[2]
    assert [t['key']for t in a['positions']if t['decision']=='Disputed']==['ASI-'+k for k in '1403 1408 1414 1425 1458'.split()]
    assert [t['key']for t in a['positions']if t['decision']=='Multi-province project']==['SWA-THA022']
    coverage(a)
    science()
    histogram()
    a.update({k:read(k)for k in 'ledger facilities growth fluids bins isotopes'.split()})
    a.update(country=th,chatree_km=dist(*core['ASI-1408'][:2],*core['SWA-THA022'][:2]))
    put('.json',(pack(a)+'\n').encode())
    print('Thailand · 360 areas, 8 holds, 77 provinces, 99 directory rows, 5 position disputes, 3 quantitative inclusion groups')

def verify(data,records,manifest,original):
    build(data,original)
    assert hashes()==manifest['lampang_audits']
    assert all(t['key']in records for t in read('positions'))

if __name__=='__main__':
    from disc import public_data
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build(public_data(),'--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()

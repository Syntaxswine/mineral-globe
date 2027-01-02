"""Indonesia permit leads, Wetar jurisdiction review, drilling and barite.
See Vugg-Wetar.md for source inputs, permissions and replay levels.
"""
import csv,io,sys,json,collections,re,math,datetime as dt
from pathlib import Path
from disc import root,ref,sha
from pyproj import Geod,Transformer

cache=Path('atlas36/strait64')
read=lambda k:ref('Wetar-'+k)
norm=lambda s:' '.join(s.split())
g=Geod(ellps='WGS84')
def put(s,b):
    f=root/('Vugg-Wetar'+s)
    if '--write' in sys.argv:f.write_bytes(b)
    assert f.read_bytes()==b,f
def table(k,rows):
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())
def get(k):return json.loads((cache/(k+'.json')).read_bytes())
def xy(t):return float(t['lon']),float(t['lat'])
def iso(n):return dt.datetime.fromtimestamp(n/1000,dt.timezone.utc).isoformat().replace('+00:00','Z')if n!=None else ''
def original():
    import fitz
    from lxml import html
    sources=[]
    pages=[]
    docs={}
    for f in ['service.json','leg.json','ids.json','count.json']+['big%d.json'%i for i in range(0,4608,500)]+['drill.pdf','d26.pdf','prod.html','soton.html','holders.json','shi.html']:
        file=cache/f
        b=file.read_bytes()
        sources.append(dict(key=f,url=(cache/(f+'.url')).read_text().strip(),size=len(b),sha256=sha(b)))
        if f.endswith('.pdf'):
            with fitz.open(file)as doc:
                for i,page in enumerate(doc,1):
                    s=norm(page.get_text())
                    docs[f,i]=s
                    pages.append(dict(source=f,page=i,normalized_sha256=sha(s.encode())))
        if f.endswith('.html'):docs[f]=norm(html.fromstring(b.decode()).text_content())
    assert 'Southwest Maluku Regency, Maluku Province' in docs['prod.html']
    assert 'Scotney' in docs['soton.html'] and '2002' in docs['soton.html']
    assert all(s in docs['shi.html']for s in ('Batu Shi Cai','2363015332020003','1870/1/IUP/PMDN/2021','5,66','20 Maret 2027'))
    assert any(t['layerId']==4 and t['layerName']=='Peta Wilayah Izin Usaha Pertambangan'for t in get('leg')['layers'])
    assert 'Satupeta'in get('service')['copyrightText']
    table('sources',sources)
    table('pages',pages)
    return docs

reports=[('drill.pdf','Lerokis',12,18,25,'0.5'),('d26.pdf','Kali Kuning',9,10,17,'0.4')]
axes='east north elev az dip eoh_m'.split()
fields='from_m to_m length_m Cu_pct Au_gt Ag_gt Zn_pct Pb_pct Fe_pct S_total_pct S_sulphide_pct'.split()
def extract(docs):
    holes={}
    samples=[]
    for f,name,a,b,grid,cut in reports:
        assert 'WGS-84, Zone 52S' in docs[f,grid]and cut+'% Cu cut-off'in docs[f,1]
        assert 'Wetar Island, Indonesia' in docs[f,1] and 'Table 2:'in docs[f,a]
        prior=''
        for i in range(a,b+1):
            for j,s in enumerate(docs[f,i].split(name+' ')[1:],1):
                w=s.split()
                printed=w.pop(0)if re.fullmatch('[A-Z]{4}[0-9]{4}',w[0])else ''
                key=printed or prior
                if len(w[0])==6 and w[0].isdigit():
                    assert printed and key not in holes
                    hole=dict(key=key,deposit=name,source=f,page=i,row=j,cut_pct=cut,**dict(zip(axes,w[:6],strict=True)))
                    w=w[6:]
                    holes[key]=hole
                    hole['result']='intercepts'if w else 'unlisted'
                    if w==['Assay','not','available']:
                        hole['result']='unavailable'
                        w=[]
                else:
                    assert key==prior and holes[key]['result']=='intercepts'
                    assert printed or (key,i,j)==('KWDE0010',10,9)
                if w:
                    if len(w)==10:
                        assert i==16 and key in ('LKDR0228','LKDR0232','LKDR0233','LKDR0243')
                        w.append('')
                    samples.append(dict(key=key,source=f,page=i,row=j,label=printed,**dict(zip(fields,w,strict=True))))
                prior=key
    table('collars',list(holes.values()))
    table('assays',samples)
def confirm():
    import subprocess
    for f,name,a,b,grid,cut in reports:
        for i in range(a,b+1):
            s=subprocess.check_output(['pdftotext','-f',str(i),'-l',str(i),'-layout','-enc','UTF-8',str(cache/f),'-']).decode()
            # Audit row order and every printed field including carry-over lines.
            flat=norm(s).split("PT Merdeka Copper")[0]
            # Collars can be centred vertically between their interval rows.
            for t in read('collars'):
                if t['source']!=f or int(t['page'])!=i:continue
                coord=' '.join(t[j]for j in axes)
                pos=flat.index(t['key'])
                assert coord in flat[pos:pos+250],(t['key'],coord)
                flat=flat[:pos]+flat[pos:].replace(coord,'',1)
            if f=='d26.pdf' and i==10:
                # This lone merged HoleID cell prints between its two rows.
                flat=re.sub(r'Kali Kuning (40\.00 .*?) KWDE0010\s+Kali Kuning 72\.90',r'Kali Kuning KWDE0010 \1 Kali Kuning 72.90',flat)
            lines=[name+' '+v for v in norm(flat).split(name+' ')[1:]]
            expected={}
            for k,keys in [('collars',axes),('assays',fields)]:
                for r in read(k):
                    if r['source']!=f or int(r['page'])!=i:continue
                    v=expected.setdefault(int(r['row']),[name,r.get('label',r['key'])])
                    if k=='assays':v.extend(r[j]for j in keys)
                    if r.get('result')=='unavailable':v.append('Assay not available')
            assert len(lines)==len(expected),(i,lines[:1])
            for j,t in enumerate(lines,1):
                x=norm(' '.join(expected[j]))
                assert x==norm(t),(i,j,x,t)
    print('Poppler independently matched both tables')
def independent():
    # WGS84 transverse Mercator series at Wetar and even-odd ring crossings.
    from math import radians,cos,sin,tan,sqrt
    s=6378137
    e2=1-(1-1/298.257223563)**2
    def forward(lon,lat):
        b=radians(lat);L=radians(lon-129)
        a=L*cos(b);T=tan(b)**2;C=e2*cos(b)**2/(1-e2)
        N=s/sqrt(1-e2*sin(b)**2)
        M=s*((1-e2/4-3*e2**2/64-5*e2**3/256)*b-(3*e2/8+3*e2**2/32+45*e2**3/1024)*sin(2*b)+(15*e2**2/256+45*e2**3/1024)*sin(4*b)-35*e2**3/3072*sin(6*b))
        return (500000+.9996*N*(a+(1-T+C)*a**3/6+(5-18*T+T*T+72*C-58*e2/(1-e2))*a**5/120),
        1e7+.9996*(M+N*tan(b)*(a*a/2+(5-T+9*C+4*C*C)*a**4/24+(61-58*T+T*T+600*C-330*e2/(1-e2))*a**6/720)))
    def inside(rings,x,y):
        odd=False
        for ring in rings:
            for (u,v),(p,q)in zip(ring,ring[1:]):
                if (v>y)!=(q>y) and x<(p-u)*(y-v)/(q-v)+u:odd=not odd
        return odd
    perms=read('permits');issues=[]
    for i in range(0,4608,500):
        for f in get('big'+str(i))['features']:
            a=f['attributes'];p=perms[a['objectid']-1];r=f['geometry']['rings']
            if not inside(r,*xy(p)):issues.append(p['key'])
            if p['key']=='P709':wet=r
            assert (p['material'],p['district'],p['block'])==(a['commdt'],a['kab'],'ID-'+a['idblok'])
    assert not issues and inside(wet,*xy(wetar()))
    err=[]
    for t,v in zip(read('collars'),read('positions'),strict=True):
        assert t['key']==v['key'] and inside(wet,*xy(v))
        err.append(math.dist(forward(*xy(v)),(int(t['east']),int(t['north']))))
    print('Independent crossing-number check passed',len(perms),len(err)+1,'UTM 52S series max residual',max(err))
    assert max(err)<.01

def wetar():
    e=[r for r in ref('Shift-entries')if r['key']=='ICMM08937']
    assert [r['country']for r in e]==['Indonesia','Indonesia','Timor-Leste']and len(set(map(xy,e)))==1
    t=e[-1]
    return dict(key='Wetar',site='NIL-WETAR',name='Wetar',code='ID',commodity='Copper',lon=t['lon'],lat=t['lat'],record=t['key'])
def locate():
    wetar_ref=wetar()
    to=Transformer.from_crs(32752,4326,always_xy=True)
    back=Transformer.from_crs(4326,32752,always_xy=True)
    out=[]
    for h in read('collars'):
        east,north=int(h['east']),int(h['north'])
        x,y=to.transform(east,north)
        record=dict(key=h['key'],site='NIL-WD'+h['key'],lon=f'{x:.7f}',lat=f'{y:.7f}',distance_m=f'{g.inv(x,y,*xy(wetar_ref))[2]:.1f}')
        assert math.dist((east,north),back.transform(*xy(record)))<0.01
        out.append(record)
    table('positions',out)

def spatial(rows=None):
    import shapely as sh,numpy as np,maus,footprints
    if rows is None:
        import kian
        rows=kian.core()
    assert len(rows)==781907
    n=get('count')['count']
    ids=get('ids')['objectIds']
    assert n==len(ids)==len(set(ids))==4608
    layers=[get('big%d'%i)for i in range(0,n,500)]
    assert all(t['spatialReference']['wkid']==4326 for t in layers)
    features=[t for a in layers for t in a['features']]
    attrs=[t['attributes']for t in features]
    assert [t['objectid']for t in attrs]==sorted(ids)==list(range(1,4609))
    def geom(rings):
        shells=[sh.Polygon(s)for s in rings if not sh.LinearRing(s).is_ccw]
        holes=[sh.Polygon(s)for s in rings if sh.LinearRing(s).is_ccw]
        for h in holes:assert sum(p.covers(h)for p in shells)==1
        return sh.MultiPolygon([sh.Polygon(p.exterior.coords,[h.exterior.coords for h in holes if p.covers(h)])for p in shells])
    outlines=np.array([geom(t['geometry']['rings'])for t in features])
    assert all(sh.is_valid(outlines))and not any(sh.is_empty(outlines))
    to=Transformer.from_crs(4326,6933,always_xy=True)
    back=Transformer.from_crs(6933,4326,always_xy=True)
    projected=sh.transform(outlines,to.transform,interleaved=False)
    assert all(sh.is_valid(projected))
    permits=[]
    for i,(p,t)in enumerate(zip(projected,attrs,strict=True)):
        part=max(p.geoms,key=lambda part:part.area)
        point=part.representative_point()
        lon,lat=back.transform(point.x,point.y)
        key='P'+str(t['objectid'])
        marker=dict(key=key,site='NIL-W'+key,lon=f'{lon:.6f}',lat=f'{lat:.6f}',source='big%d.json'%(i//500*500),row=i%500+1,
            block='ID-'+t['idblok'],prov=t['prov'],district=t['kab'],kind=t['tiptmb'],status=t['status'],class_code=t['clascmd'],material=t['commdt'],
            start=iso(t['datstr']),end=iso(t['datend']),created=iso(t['datcrte']),lublok=t['lublok'],area_ha=f'{p.area/10000:.3f}',
            parts=len(p.geoms),holes=sum(len(q.interiors)for q in p.geoms),
            geometry_sha256=sha(json.dumps(features[i]['geometry']['rings'],separators=(',',':')).encode()))
        assert outlines[i].contains(sh.Point(xy(marker)))and part.contains(sh.Point(*to.transform(*xy(marker))))
        permits.append(marker)
    table('permits',permits)
    def grouped(pairs,keys,prefix=''):
        a=[[]for p in permits]
        for i,j in pairs:a[i].append(prefix+str(keys[j]))
        return [' '.join(sorted(t))for t in a]
    def points(pos,keys):
        i,j=sh.STRtree(outlines).query(sh.points(pos),predicate='within')
        return grouped(zip(j,i),keys)
    def overlap(polys,tree,ids,ns):
        i,j=tree.query(polys,predicate='intersects')
        # Only interior/interior intersection of valid polygons. Ignore shared boundaries.
        ok=sh.relate_pattern(polys[i],tree.geometries[j],'2********')
        return grouped(zip(i[ok],j[ok]),ids,ns)
    core=points([p[:2]for p in rows],[p[7]for p in rows])
    icmm=[t for t in ref('Shift-entries')if t['edition']=='2']
    ic=points(list(map(xy,icmm)),[p['key']for p in icmm])
    holes=read('positions')
    links=points(list(map(xy,holes)),[p['key']for p in holes])
    mv,idx=maus.lookup()
    m=overlap(outlines,mv,idx,'MV-')
    poly,_,areas=footprints.geometry()
    valid=np.flatnonzero(sh.is_valid(poly)&(areas>=100))
    tw=sh.STRtree(poly[valid])
    tw_ids=valid+1
    t=overlap(projected,tw,tw_ids,'TW-')
    land=[dict(key=r['key'],core=core[i],november=ic[i],collars=links[i],maus=m[i],tang=t[i])for i,r in enumerate(permits)]
    table('land',land)
    # Clip in each inventory's native plane, union within that edition, then
    # compare the two clipped results in the same equal-area projection.
    # Re-select with bounding boxes only and check positive area independently.
    def clipped(i,tree,keys,prefix,p,convert):
        geometries=[]
        labels=[]
        for j in sorted(tree.query(p)):
            part=p.intersection(tree.geometries[j])
            if part.area>0:
                labels.append(prefix+str(keys[j]))
                if convert:part=sh.transform(part,to.transform,interleaved=False)
                geometries.append(part.intersection(projected[i]))
        return sh.union_all(geometries),sorted(labels)
    shares=[]
    for i,r in enumerate(land):
        m1,km=clipped(i,mv,idx,'MV-',outlines[i],True)
        t1,kt=clipped(i,tw,tw_ids,'TW-',projected[i],False)
        assert km==r['maus'].split()and kt==r['tang'].split()
        if not(km or kt):continue
        common=m1.intersection(t1).area
        area=projected[i].area
        assert 0<=common<=min(m1.area,t1.area)+0.01 and max(m1.area,t1.area)<=area+0.01
        shares.append(dict(key=r['key'],lead=int(bool(km and kt and not(r['core']or r['november']))),
            area_m2=f'{area:.2f}',maus_m2=f'{m1.area:.2f}',tang_m2=f'{t1.area:.2f}',
            shared_m2=f'{common:.2f}',shared_pct=f'{100*common/area:.4f}'))
        assert common==0 or common>1
        assert abs(100*common/area-50)>.001
    table('overlap',shares)
    pin=sh.Point(xy(wetar()))
    assert outlines[708].contains(pin)
    utm=Transformer.from_crs(4326,32752,always_xy=True)
    edge=sh.transform(outlines[708],utm.transform,interleaved=False).boundary
    distance=edge.distance(sh.Point(*utm.transform(*xy(wetar()))))
    table('review',[dict(key='Wetar',facility='ICMM08937',permit='P709',screen='TL',review='ID',
                         latitude=wetar()['lat'],longitude=wetar()['lon'],interior='yes',
                         edge_utm_m=f"{distance:.2f}")])
    for k in ('core','november','collars','maus','tang'):
        print(k,sum(bool(t[k])for t in land),len({v for t in land for v in t[k].split()}))
    print('Wetar',land[708]['core'],land[708]['november'],len(land[708]['collars'].split()))

# Numeric cells in table order, Scotney (2002) 6.1, then 8.2 matched by ID.
# Indexed text only. Keep the inconsistent values and missing fields visible.
numeric="""097106|217-302 255 249 24.4 24|-20-21.8 -20.7 0.74 5|-1.8-3.1 -2.1 0.5 17|2.5-5.1 3.6|0.708065|8
096948|197-309 240 256 28.8 20|— -23 — 1|-0.9-2.4 -1.6 0.5 16|1.6-4.1 2.9|0.708012|8
097122|186-314 269 278 27.5 20|-22.1-22.5 -22.4 0.17 4|-1.9-2.8 -2.2 0.2 19|3.2-4.1 3.6|0.708356|7
111943|196-262 235 245 19.8 16|-22.1-22.8 -22.5 0.3 4|-1.4-2.3 -1.9 0.3 15|2.5-3.8 3|0.707638|7
097024|210-288 245 237 26.6 18|— — — —|-1.6-2.4 -2.1 0.3 11|2.8-4.1 3.7|0.708727|7
097084|187-286 230 238 23 22|— -21.4 — 1|-1-2.1 -1.8 0.3 16|1.7-3.6 3.2|0.708542|8
096879|209-289 242 232 22.7 21|-21-22.5 -21.9 0.9 2|-1-1.9 -1.6 0.2 17|1.7-3.2 3|0.707732|7
099938|144-212 194 200 19.3 15|-22-24.4 -22.7 0.7 11|-1.4-2.7 -2.2 0.5 22|2.5-4.5 4.2|0.707862|8
099917|183-237 220 228 18.6 15|-20.4-21.8 -21.1 0.7 3|-1.6-2.6 -2.2 0.3 12|2.8-4.3 4.2|0.70829|7
111931|189-267 228 237 59.8 17|— -21.1 — 1|-1.1-2.1 -1.6 0.3 6|1.9-3.6|0.707741|8
099939|199-269 233 238 18.5 18|— -22.6 — 1|-1.2-1.8 -1.6 0.2 17|2.1-3 3|0.708356|8"""
notes={
'097106':('Stockwork','Lerokis 5 · 210 m','LKD 043 · 210 m','Pyrite and brecciated altered volcanics accompany barite. Secondary trails dominate. A primary origin is only proposed for a few inclusions.'),
'096948':('Cemented structure','Lerokis 4 · site 129','Lerokis 4 · site 129','Barite occurs with iron oxides. No growth order follows from this association.'),
'097122':('Sulphide intergrowth','Lerokis 5 · 49.5 m','LKD 044 · 49.5 m','Barite intergrows with high-sulphidation minerals. This does not establish their individual order.'),
'111943':('Cavity fill','Kali Kuning · site 63','Kai Kuning · site 215','Barite fills space in banded chalcopyrite and pyrite. Locality numbers disagree. Keep the isotope assignment open.'),
'097024':('Cavity fill','Lerokis 5 · 59.8 m','LKD 042 · 59.8 m','Barite grew in a cavity in massive pyrite. A heating test detected leakage.'),
'097084':('Stockwork','Lerokis 5 · 88.5 m','LKD 043 · 88.5 m','Altered volcanic host. Necking and rupture compromise interpretation.'),
'096879':('Cemented ore','Kali Kuning · site 84','Kai Kuning · site 84','Oxides and arsenates cement the barite crystals.'),
'099938':('Late vein','Distal to Lerokis 5 · site 112','Lerokis 5 · site 112','The author assigns this vein in chloritized rock to a post-ore event. Some inclusions contain only liquid.'),
'099917':('Outer coating','Lerokis 5 · site 15','Lerokis 5 · site 15','Barite coats massive pyrite. Some inclusions show necking or rupture.'),
'111931':('Cemented ore','Lerokis 4 · site 217','Lerokis 4 · site 217','Oxides and arsenates cement barite. The indexed Th standard deviation exceeds the mathematical limit for these extrema.'),
'099939':('Cemented ore','Lerokis 5 · site 46','Lerokis 5 · site 46','Oxides and arsenates cement the barite crystals.')}
def fluids():
    a=[]
    for i,s in enumerate(numeric.splitlines(),1):
        k,th,fm,ice,salt,sr,se=s.split('|')
        group,place,loc,evidence=notes[k]
        rng,mean,mode,sd,n=th.split()
        lo,hi=map(int,rng.split('-'))
        fr,fa,fs,fn=[v if v!='—'else ''for v in fm.split()]
        ir,ia,isd,num=ice.split()
        amin,amax=map(float,ir[1:].split('-'))
        sal,_,sm=salt.partition(' ')
        limits=list(map(float,sal.split('-')))
        eq=lambda x:1.78*x-0.0442*x*x+0.000557*x**3
        cal=list(map(eq,[amin,amax]))
        # Allow half a last place on the temperature and on the salinity.
        mismatch=any(not(eq(x-.05)-.05<=y<=eq(x+.05)+.05)for x,y in zip((amin,amax),limits))
        assert lo<=int(mean)<=hi and lo<=int(mode)<=hi and amin<=-float(ia)<=amax
        bad=float(sd)>(hi-lo)/2*math.sqrt(int(n)/(int(n)-1))
        a.append(dict(key=k,row=i,setting=group,place=place,evidence=evidence,Th_low=lo,Th_high=hi,Th_mean=mean,Th_mode=mode,Th_sd=sd,Th_n=n,
          first_range=fr,first_mean=fa,first_sd=fs,first_n=fn,ice_near=-amin,ice_far=-amax,ice_mean=ia,ice_sd=isd,ice_n=num,
          reported=sal,mode=sm,eq_low=f'{cal[0]:.2f}',eq_high=f'{cal[1]:.2f}',salt_check=int(mismatch),sd_check=int(bad),
          Sr87_Sr86=sr,printed_2SE=se,locator_8_2=loc,locator_conflict=int(k=='111943'),audit='indexed only'))
    assert [sum(int(t[k]or 0)for t in a)for k in ('Th_n','first_n','ice_n')]==[206,33,168]
    assert [t['key']for t in a if t['sd_check']]==['111931']
    table('barite',a)
    table('heating',[dict(key='097024',cycle=i,Th_C=v,fill=0.7,reason='leakage test',locator='ch. 6, discussion of Fig. 6.5',audit='indexed only')for i,v in enumerate([239,247,251,288],1)])

def holders(originals):
    p={v['key']:v for v in read('permits')}
    q={k for k,t in p.items()if 'QUARRY'in t['material']}
    half={t['key']for t in read('overlap')if t['lead']=='1'and float(t['shared_pct'])>=50}
    wanted=q|half|{'P709','P3954','P4123'}
    assert len(wanted)==129
    if originals:
        audit=[]
        url=(cache/'holders.json.url').read_text().strip()
        assert {'P'+s for s in url.split('objectIds=')[1].split('&')[0].split(',')}==wanted
        for i,f in enumerate(get('holders')['features'],1):
            t=f['attributes']
            key='P'+str(t['objectid'])
            a=p[key]
            assert key in wanted and t['tipopr']in ('PT','CV','KOPERASI')
            assert (a['block'],a['material'],a['district'])==('ID-'+t['idblok'],t['commdt'],t['kab'])
            assert (a['start'],a['end'],float(a['lublok']))==(iso(t['datstr']),iso(t['datend']),t['lublok'])
            audit.append(dict(key=key,row=i,form=t['tipopr'],holder=t['nmoprt'].strip(),decision=t['skblok'].strip()))
        table('holders',audit)
    names={t['key']:t for t in read('holders')}
    assert len(names)==101 and names.keys()<=wanted
    assert len(q&names.keys())==66 and len(half&names.keys())==32
    assert names['P3161']['holder']=='BATU SHI CAI' and names['P3161']['decision']=='1870/1/IUP/PMDN/2021'
    assert {names[k]['holder']for k in ['P709','P3954','P4123']}=={'BATUTUA KHARISMA PERMAI'}

def compile_profiles():
    p=read('permits')
    l=read('land')
    assert len(p)==len(l)==4608 and len({t['block']for t in p})==4607
    assert [t['key']for t in p if t['block']=='ID-1233025192021001']==['P3970','P4022']
    for i,(r,v)in enumerate(zip(p,l,strict=True),1):
        assert r['key']==v['key']=='P'+str(i)and r['site']=='NIL-WP'+str(i)
        assert r['source']=='big%d.json'%((i-1)//500*500)and int(r['row'])==(i-1)%500+1
        assert (not r['end']or r['start']<=r['end'])and 95<float(r['lon'])<141 and -11<float(r['lat'])<6
        assert re.fullmatch('[0-9a-f]{64}',r['geometry_sha256'])
    overlap={t['key']:t for t in read('overlap')}
    assert set(overlap)=={t['key']for t in l if t['maus']or t['tang']}
    for t in l:
        a=overlap.get(t['key'])
        if not a:continue
        common=float(a['shared_m2'])
        assert 0<=common<=min(float(a['maus_m2']),float(a['tang_m2']))
        assert abs(100*common/float(a['area_m2'])-float(a['shared_pct']))<.005
        assert bool(t['maus'])==(float(a['maus_m2'])>0)and bool(t['tang'])==(float(a['tang_m2'])>0)
        assert (a['lead']=='1')==bool(t['maus']and t['tang']and not(t['core']or t['november']))
    def profile(idx,k):
        z=[(t,r)for t,r in zip(p,l)if t['prov']==k or not k]
        def subset(test):return [t['key']for t,r in z if test(t,r)]
        both=subset(lambda t,r:r['maus']and r['tang'])
        leads=subset(lambda t,r:r['maus']and r['tang']and not(r['core']or r['november']))
        leads.sort(key=lambda k:-float(overlap[k]['shared_pct']))
        q=subset(lambda t,r:'QUARRY'in t['material'])
        return dict(key='I'+str(idx),place=k or 'Indonesia',permits=len(z),core=sum(bool(r['core'])for t,r in z),
            icmm=sum(bool(r['november'])for t,r in z),either=sum(bool(r['maus']or r['tang'])for t,r in z),
            both=len(both),leads=len(leads),quarry=len(q),
            common=sum(float(overlap[k]['shared_m2'])>0 for k in leads),half=sum(float(overlap[k]['shared_pct'])>=50 for k in leads),
            first=z[0][0]['key'],examples=' '.join(leads[:4]),example_q=' '.join(q[:3]))
    result=[profile(i,k)for i,k in enumerate(['']+sorted({t['prov']for t in p}))]
    assert len(result)==42 and sum(t['permits']for t in result[1:])==4608
    assert list(result[0].values())[2:9]==[4608,298,242,860,495,293,89]
    assert result[0]['common']==289 and result[0]['half']==37
    table('regions',result)
    assert l[708]['november']=='ICMM08937'and p[708]['material']=='TEMBAGA'
    assert p[708]['block']=='ID-3681082072014024' and p[708]['district']=='MALUKU BARAT DAYA'
    assert 'MV-3726'in l[708]['maus'].split()and 'TW-52566'in l[708]['tang'].split()
    assert set(l[708]['collars'].split())=={r['key']for r in read('positions')} and all(not t['collars']for t in l if t!=l[708])
    r=read('review')[0]
    assert (float(r['longitude']),float(r['latitude']))==xy(wetar())and r['permit']=='P709'and float(r['edge_utm_m'])>700
def checks():
    a=read('assays')
    h=read('collars')
    assert len(h)==len(set(t['key']for t in h))==184 and len(a)==120
    assert len({xy(t)for t in read('positions')})==176
    assert sum(not r['S_sulphide_pct']for r in a)==7
    assert sum(not r['label']for r in a)==1
    assert set(t['key']for t in h if t['result']=='intercepts')=={t['key']for t in a}
    assert sum(t['result']=='unavailable'for t in h)==28
    for f,num,length,hits in [('drill.pdf',148,10604.25,69),('d26.pdf',36,2769.7,18)]:
        s=[t for t in h if t['source']==f]
        assert len(s)==num and abs(sum(float(t['eoh_m'])for t in s)-length)<1e-6
        assert sum(t['result']=='intercepts'for t in s)==hits
        for t in s:
            end=0
            for v in (r for r in a if r['key']==t['key']):
                start,stop=float(v['from_m']),float(v['to_m'])
                assert end<=start<stop<=float(t['eoh_m']) and v['source']==f
                assert abs(stop-start-float(v['length_m']))<1e-6 and stop-start>=1.9999
                assert float(v['Cu_pct'])>=float(t['cut_pct'])and float(v['S_sulphide_pct']or 0)<=float(v['S_total_pct'])
                end=stop

def build(originals=False,rows=None):
    if originals:extract(original())
    locate()
    if originals:spatial(rows)
    compile_profiles()
    holders(originals)
    fluids()
    checks()
    obj={k:read(k)for k in 'sources regions review collars positions assays barite heating overlap holders'.split()}
    obj['wetar']=[wetar()]
    for k in ('permits','land'):
        a=read(k)
        keys=[s for s in a[0]if s not in ('geometry_sha256','created','lublok','collars')]
        obj[k]=[keys]+[[r[s]for s in keys]for r in a]
    put('.json',(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n').encode())

def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['wetar_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Wetar*')if p.suffix in ('.csv','.json')}
    valid={'TW-'+str(p[0])for p in data['foot']}|{'MV-'+str(p[0])for p in data['maus']}
    ids={t['key']for t in ref('Shift-entries')if t['edition']=='2'}
    for t in read('land'):
        assert set((t['maus']+' '+t['tang']).split())<=valid
        assert set(t['core'].split())<=rows.keys()and set(t['november'].split())<=ids

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:
        confirm()
        independent()

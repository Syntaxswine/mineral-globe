"""Cambodia. Keep field localities, tenure, mine symbols and evidence populations separate."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, io, json, math, re, sys, zipfile
from disc import ref, root, sha
from lampang import pack
d=Path('atlas36/th49')
read=lambda k:ref('Mekong-'+k)
def put(s,raw):
    p=root/('Vugg-Mekong'+s)
    if '--write'in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p
def table(k,rows):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',out.getvalue().encode())
def sources():
    import fitz
    src=[]
    pages=[]
    for s,ns in dict(land51=[1,2,7,8],j1=[1],j3=[54,55],j5=[119,120,121,122,123,129,130],escap=[48],
                     okreport=[9,10,15],okvau=[14],zircon=[30,33,34,36,37,38,39],halo=[5]).items():
        with fitz.open(d/(s+'.pdf'))as doc:
            assert not doc.is_repaired
            for n in ns:
                raw=' '.join(doc[n-1].get_text().split())
                pages.append(dict(key=s+'.pdf',pdf_page=n,text_sha256=sha(raw.encode()),pymupdf=fitz.VersionBind))
    table('pages',pages)
    for f in dict.fromkeys([t['key']for t in pages]+['odc.html','kh.html','khhdx.json','khm.zip','kyumeta.json','kyu.html']+['od%d.sqlite'%i for i in range(10)]):
        raw=(d/f).read_bytes()
        src.append(dict(key=f,url=(d/(f+'.url')).read_text(encoding='utf8').strip(),bytes=len(raw),sha256=sha(raw)))
    src.append(dict(key='eng2887.pdf',url='https://catalog.lib.kyushu-u.ac.jp/opac_download_md/2534418/eng2887.pdf',bytes='',sha256=''))
    table('sources',src)
def data():
 import fitz
 with fitz.open(d/'j5.pdf')as doc:
    last=''
    for n in range(119,124):
        words=doc[n-1].get_text('words')
        for x,y,_,_,key,*_ in words:
            if not (260<x<285 and re.fullmatch(r'D-?\d{3}|13[5-8]',key)):continue
            row=sorted((a,t)for a,b,_,_,t,*_ in words if abs(b-y)<2)
            bounds=[60,160,255,299,337,415,476,550]
            raw=[' '.join(t for a,t in row if l<=a<h)for l,h in zip(bounds,bounds[1:])]
            m,name,num,cl,pr,lo,la=raw
            last=m or last
            yield n,last,name,num,cl,pr,lo,la

def norm(s):
    k=''.join(s.lower().split()).replace('kompong','kampong')
    return dict(rattanakiri='ratanakkiri',kampongsom='preahsihanouk',odarmeanchey='oddarmeanchey',stungtraeng='stungtreng').get(k,k)

def locations():
    import sqlite3, pyogrio, pyproj, shapely as sh, fitz
    from lxml import html
    from urllib.parse import urljoin
    z=zipfile.ZipFile(d/'khm.zip')
    def admin(n):
        return {s['properties']['adm%d_pcode'%n]:(s['properties']['adm%d_name'%n],sh.from_geojson(json.dumps(s['geometry']))) for s in json.loads(z.read('khm_admin%d.geojson'%n))['features']}
    prov=admin(1)
    for name,g in prov.values():sh.prepare(g)
    def where(x,y):
        pt=sh.Point(x,y)
        return [k for k,(_,g)in prov.items()if g.covers(pt)]
    def locate(r,x,y,hold,site):
        codes=where(x,y)if x else []
        r['inside']=' / '.join(prov[k][0] for k in codes)
        if not hold:
            if len(codes)!=1:hold='Outside or ambiguous at ADM1'
            elif norm(r['inside'])not in map(norm,r['province'].split(';')):hold='Province mismatch'
        r.update(hold=hold,site=''if hold else site,lon=''if hold else f'{x:.6f}',lat=''if hold else f'{y:.6f}')
    deposits=[]
    for n,m,name,num,cl,pr,lo,la in data():
        key=num[-3:]
        def dm(s,h):
            a,b=s[1:].split()
            assert s.startswith(h)and 0<=float(b)<60
            return int(a)+float(b)/60
        hold='Missing coordinates'if lo=='N/A'else 'Longitude as printed'if key in ('051','125')else ''
        r=dict(key=key,pdf=n,number=num,material=m,name=name,unifc=cl,province=pr,east=lo,north=la)
        x,y=(None,None)if hold else(dm(lo,'E'),dm(la,'N'))
        locate(r,x,y,hold,'KHD-'+key)
        r['utm']=''if hold else pack([round(z)for z in pyproj.Transformer.from_crs(4326,32648,always_xy=True).transform(x,y)])
        deposits.append(r)
    for r in deposits:
        r['same_position']=' '.join(t['key'] for t in deposits if r!=t and r['east']!='N/A'and (r['east'],r['north'])==(t['east'],t['north']))
    table('deposits',deposits)
    def odb(i):
        p=d/('od%d.sqlite'%i)
        db=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
        layer=db.execute('select f_table_name from geometry_columns').fetchone()[0]
        db.close()
        a,_,wkb,col=pyogrio.raw.read(p,layer=layer)
        assert a['crs']=='EPSG:32648'
        rows={str(t['map_id']):(t,sh.from_wkb(g)) for t,g in zip((dict(zip(a['fields'],r))for r in zip(*col)),wkb)}
        assert len(rows)==len(wkb)
        return rows
    layers=list(map(odb,range(10)))
    en,kh=layers[:2]
    assert set(kh)==set(en)
    for i in (2,3):
        assert Counter(k for a in layers[i::2]for k in a)==Counter(en.keys())
    tr=html.fromstring((d/'kh.html').read_text('utf8')).xpath('//table//tr[td]')
    profiles={s.xpath('./td')[0].text_content().strip():s for s in tr}
    assert set(profiles)==set(en) and len(tr)==len(en)
    wgs=pyproj.Transformer.from_crs(32648,4326,always_xy=True).transform
    areas=[]
    for key in sorted(en,key=int):
        t,g=en[key]
        b=kh[key][0]
        layer=next(i for i in range(2,10,2)if key in layers[i])
        assert all(g.equals(layers[i][key][1])for i in (1,layer,layer+1))and g.is_valid
        circle=sh.get_num_coordinates(g)==542
        assert circle==(4*math.pi*g.area/g.length**2>.99998 and abs(math.sqrt(g.area/math.pi)-2000)<1)
        same=' '.join(k for k,(_,v)in en.items()if k!=key and v.equals(g))
        hold='Probable locality symbol'if circle else 'Repeated geometry'if same else ''
        # A public profile is a second representation of the same source, not independent corroboration.
        def basic(v):return re.sub(r'[\s;.,\u200b]+','',v or '').lower()
        cells=profiles[key].xpath('./td')
        for index,field in [(1,'min_name'),(2,'province'),(6,'area_name'),(8,'commodity'),(17,'imp_status')]:
            a1,b1=basic(cells[index].text_content()),basic(t[field])
            assert a1==b1 or (key=='415'and field=='commodity'and a1=='unknown'and b1==''),(key,field)
        urls=[urljoin('https://opendevelopmentcambodia.net',s)for s in profiles[key].xpath('./td[last()]//a/@href')]
        assert all(x.startswith('https://opendevelopmentcambodia.net/dataset/') for x in urls)
        # Publish selected fields only. Do not copy personal contacts, addresses or directors.
        r=dict(key=key,english_layer=layer,khmer_layer=layer+1,**{k:t[k] for k in
            'area_name province district commodity data_class con_date con_size_h min_status imp_status last_updat'.split()},
            area_kh=b['area_name'],commodity_kh=b['commodity'],province_kh=b['province'],district_kh=b['district'],
            profile_links=' '.join(urls),shape_sha256=sha(sh.to_wkb(sh.normalize(g),byte_order=1)),same_shape=same,
            geometry_ha=''if circle else round(g.area/10000,2))
        locate(r,*wgs(*g.representative_point().coords[0]),hold,'KHC-'+key)
        r['outline']=''if circle else pack([[[[round(x),round(y)]for x,y in ring.coords]for ring in [p.exterior,*p.interiors]]for p in sh.get_parts(g)])
        areas.append(r)
    table('areas',areas)
    ledger=[]
    for code,(name,g) in sorted(prov.items()):
        r=dict(key=code.replace('.','-'),name=name)
        for label,rows in [('areas',areas),('deposits',deposits)]:
            a=[t for t in rows if norm(name)in map(norm,t['province'].split(';'))]
            r[label+'_mentions']=len(a)
            r[label+'_points']=sum(t['inside']==name and bool(t['site']) for t in a)
        ledger.append(r)
    assert sum(t['deposits_mentions']for t in ledger)==137
    assert sum(t['areas_mentions']for t in ledger)==sum(len(t['province'].split(';'))for t in areas)
    table('provinces',ledger)
    # Fig 12. Use separate axes because the printed map is stretched vertically/horizontally.
    doc=fitz.open(d/'okreport.pdf')
    im=next(i for i in doc[14].get_image_info(xrefs=True)if i['width']==777 and i['height']==440)
    pix=fitz.Pixmap(doc,im['xref'])
    assert pix.pixel(457,289)[0]>pix.pixel(457,289)[1]+50
    grid=[]
    dist=admin(2)
    for crs in (32648,3148):
        f=pyproj.Transformer.from_crs(crs,4326,always_xy=True)
        back=pyproj.Transformer.from_crs(4326,32648,always_xy=True)
        for dx,dy in [(0,0),(-6,-6),(6,-6),(6,6),(-6,6)]:
            x=680000+25000*(457+dx-64)/(763-64)
            y=1405000-10000*(289+dy-108)/(337-108)
            lon,lat=f.transform(x,y)
            q=sh.Point(lon,lat)
            district=[k for k,(s,g)in dist.items()if g.covers(q)]
            assert len(district)==1
            grid.append(dict(key=str(crs)+'-'+str(len(grid)%5),epsg=crs,px=457+dx,py=289+dy,east=round(x),north=round(y),
                longitude=round(lon,6),latitude=round(lat,6),district=dist[district[0]][0],code=district[0],
                inside_265=en['265'][1].covers(sh.Point(*back.transform(lon,lat))),operation=f.get_last_used_operation().description))
    table('okvau',grid)
    print('Replayed all ten geometry layers, 307 profiles and 10 symbol tests.')

    # Illustrative rounding window. No datum correction or retargeting a deposit to the nearest grant.
    links=[]
    for t in deposits:
        if t['hold']:continue
        x,y=dm(t['east'],'E'),dm(t['north'],'N')
        a,b=[.5/60/(10**len(s.partition('.')[2]))for s in (t['east'],t['north'])]
        pt=sh.Point(*back.transform(x,y))
        box=sh.Polygon([back.transform(x+i*a,y+j*b) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
        for r in areas:
            if not r['geometry_ha']:continue
            g=en[r['key']][1]
            same=t['name'].lower()==(r['area_name'] or '').strip().lower()
            if box.intersects(g) or same:
                links.append(dict(key=t['key']+'-'+r['key'],deposit=t['key'],area=r['key'],name_match=int(same),
                    distance_m=round(g.distance(pt)),centre_inside=int(g.covers(pt)),box_pct=round(100*g.intersection(box).area/box.area,2)))
    assert '100,405'in doc[8].get_text() and '509,600'in doc[8].get_text()
    doc.close()
    return links

def comparisons(links):
    """Reconstruct the *printed* Kampot parcel lists, including their disagreements."""
    import fitz, shapely as sh, statistics
    with fitz.open(d/'land51.pdf')as doc:
        raw=' '.join((doc[6].get_text()+' '+doc[7].get_text()).split())
    entries=[
        ('27','15','Phnom Loang','ABCDEF'),
        ('29a','16','Touk Meas West 1','ABJIHEFG'),
        ('29b','17','Touk Meas West 2','KLMN'),
        ('30','18','Phnom Totung','ABCDEFGH'),
        ('31','19','Bos Dambang','ABCDEFGHIJ'),
        ('32','20','Touk Meas East','ABCHIJ'),
        ('33a','21','Phnom Damrei','ABCD'),
        ('33b','32','Phnom Sor','ABCD'),
        ('33c','22','Phnom Bak','ABCD'),
        ('33d','23','Phnom Prasat Rognieng','ABCD')]
    areas={t['key']:t for t in read('areas')}
    pairs=[]
    for item,key,name,order in entries:
        n=int(item[:2])
        segment=raw.split(str(n)+'- ',1)[1].split(str(n+1)+'- ',1)[0]
        if n==29:segment=segment.split('2nd AREA:')[int(item[-1]=='b')]
        if n==33:segment=segment.split(name+':')[1].split('Phnom')[0]
        found=re.findall(r'\b([A-N]) (4 \d{4}) (11 \d{4})\b',segment)
        assert len(found)==len(order)and set(x[0]for x in found)==set(order),(item,found)
        # Last two raised digits are read as the last two digits, in units of 10 m.
        pts={k:(int(x.replace(' ',''))*10,int(y.replace(' ',''))*10)for k,x,y in found}
        p=[pts[k]for k in order]
        assert sh.Polygon(p).is_valid
        v=json.loads(areas[key]['outline'])[0][0][:-1]
        assert len(v)==len(p)
        # Try every starting point and both walks, first comparing offsets about each walk's median.
        def offsets(q):return [(a-x,b-y)for (a,b),(x,y) in zip(q,p)]
        def med(deltas):return tuple(statistics.median(col) for col in zip(*deltas))
        def cost(q):
            delta=offsets(q)
            centre=med(delta)
            return sum(math.dist(v,centre)for v in delta)
        walk=min((w[i:]+w[:i]for w in (v,v[::-1])for i in range(len(v))),key=cost)
        pairs.append((key,item,name,order,p,walk,offsets(walk)))
    dx,dy=med([delta for *_,deltas in pairs for delta in deltas])
    assert (dx,dy)==(-408,316)
    for omitted in pairs:
        assert med([delta for pair in pairs if pair is not omitted for delta in pair[-1]])==(dx,dy)
    checks=[]
    corners=[]
    for key,item,name,order,p,walk,deltas in pairs:
        shape=sh.Polygon([(x+dx,y+dy)for x,y in p])
        odd=[]
        for letter,(x,y),(a,b),(u,v)in zip(order,p,walk,deltas):
            if (u,v)!=(dx,dy):odd.append(letter)
            corners.append(dict(key=key+'-'+letter,area=key,item=item,point=letter,x=x,y=y,odc_e=a,odc_n=b,
                residual_e=int(u-dx),residual_n=int(v-dy)))
        checks.append(dict(key=key,item=item,name=name,pdf=7 if int(item[:2])<=30 else 8,sequence=order,
            ha=shape.area/10000,differences=' '.join(odd),outline=pack([[[[int(x),int(y)]for x,y in shape.exterior.coords]]])))
    deposits={t['key']:t for t in read('deposits')}
    for t in links:
        shape=next((sh.Polygon(json.loads(r['outline'])[0][0]) for r in checks if r['key']==t['area']),None)
        pt=sh.Point(*json.loads(deposits[t['deposit']]['utm']))
        t['ministry_m_rounded']=''if shape is None else round(shape.distance(pt))
    assert {t['key'] for t in links if t['ministry_m_rounded']==201}=={'090-19','099-19'}
    # Same rounded minute can straddle both outlines. These are fractions of area, not odds.
    import pyproj
    f=pyproj.Transformer.from_crs(4326,32648,always_xy=True).transform
    rect=sh.Polygon([f(104+16/60+i/120,10+39/60+j/120)for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]])
    def polygon(rows,k):return sh.Polygon(json.loads(next(t for t in rows if t['key']==k)['outline'])[0][0])
    assert round(100*rect.intersection(polygon(checks,'19')).area/rect.area,2)==32.77
    assert polygon(checks,'22').intersection(polygon(areas.values(),'22')).area==0
    table('windows',links)
    table('corners',corners)
    table('quarries',checks)

def gem_check():
    """Out-of-area control. Compare the Bokeo reference to the three gemstone entries on PDF 2."""
    import fitz, shapely as sh
    with fitz.open(d/'land51.pdf')as doc:
        raw=' '.join(doc[1].get_text().split())
    areas={t['key']:t for t in read('areas')}
    loc=[t['utm']for t in read('deposits')if t['key']in ('016','123')]
    assert len(loc)==2 and loc[0]==loc[1]
    pt=sh.Point(*json.loads(loc[0]))
    for item,key in [(1,'71'),(2,'192'),(3,'33')]:
        block=raw.split(str(item)+'-',1)[1].split(str(item+1)+'-',1)[0]
        pts=re.findall(r'\b([A-P]) 7 (\d{4}) 15 (\d{4})\b',block)
        p=[(700000+10*int(x),1500000+10*int(y))for _,x,y in pts]
        v=json.loads(areas[key]['outline'])[0][0][:-1]
        assert len(p)==len(v)and sh.Polygon(p).is_valid
        walk=min((w[i:]+w[:i]for w in (v,v[::-1])for i in range(len(v))),key=lambda q:sum(math.dist(a,b) for a,b in zip(p,q)))
        dx=[a-x for (x,y),(a,b) in zip(p,walk)]
        dy=[b-y for (x,y),(a,b) in zip(p,walk)]
        result=(len(v),min(dx),max(dx),min(dy),max(dy),round(sh.Polygon(v).distance(pt)))
        assert result=={'71':(16,-12,4,-8,12,5889),'192':(6,0,0,0,0,2603),'33':(6,-410,-410,314,314,12139)}[key]
    print('Three Ratanakiri gemstone controls confirmed. No uniform shift across provinces.')

def facilities():
    notes={
        '0007':('42','Lead','Similar operator and Rovieng district. No ore named on the concession.'),
        '0008':('407','Lead','Operator and province fit. Sochet is more specific than the facility, with no commodity on the notice.'),
        '0009':('265','Named operation','Okvau, Renaissance, gold and district align. Check the mine symbol separately from the much larger area.'),
        '0010':('133','Lead','Xing Yuan, Sambor / Sambour and gold agree. A locality circle cannot locate Kbal Damrei.'),
        '0011':('428','Lead','Xinshan, gold and Rovieng agree. A locality circle cannot identify the excavation.'),
        '0028':('111','Lead','Rong Cheng and district agree. No named Chong Plas or commodity on this locality symbol.'),
        '0029':('204','Lead','MESCO and gold in Ratanakiri. The area record lacks the district.'),
        '0033':('312','Conflict','K88 lead reports copper in Kratie and Kampong Thom, against gold in Preah Vihear.'),
        '0023':('19','Lead','Chakrey Ting, Kampot and limestone align. D-090 falls inside ODC 19 but outside the translated ministry outline. Check the district name and quarry plan.'),
        '0024':('426','Conflict','Chip Mong Insee and limestone, but Battambang versus Kampot. Do not use the circle for Tuk Meas.'),
        '0025':('425','Lead','Conch, district and limestone fit. Phum Sdao remains unresolved within the district.'),
        '0026':('18','Conflict','Kampot Cement and limestone fit. Banteay Meas versus Dang Tong requires another source.'),
        '0027':('15','Lead','Thai Boon Roong, limestone and Dang Tong fit. The similar Phnom Loang name hides a large offset from D-104.'),
        '0034':('432','Conflict','Vantage and Prey Lang, but Kratie limestone versus Preah Vihear marble.')}
    seen=set()
    rows=[]
    yearbook=ref('Yearbook')
    for t in yearbook:
        if t['code']!='KH' or t['facility']in seen:continue
        seen.add(t['facility'])
        key=t['facility'][3:]
        k,status,note=notes.get(key,('', 'Core ID'if t['site']else 'Open','No specific area selected.'))
        rows.append(dict(key=key,facility=t['facility'],record=' '.join(r['record']for r in yearbook if r['facility']==t['facility']),entry=' '.join(r['entry']for r in yearbook if r['facility']==t['facility']),name=t['name'],place=t['place'],
            material=' · '.join(filter(None,[t['commodity'],t['form']])),operator=t['operator'],site=t['site'],yearbook_status=t['status'],
            area=k,assessment=status,review=note))
    table('facilities',rows)

def science():
    # Manual transcription follows Table 5.3. Cross-check counts and quartz hosts with Table 5.1.
    veins={
        'D1-120.0':('I','Potassic','Quartz, magnetite, chalcopyrite, pyrite',114,'HD1 at 120 m. Prose swaps III and V temperature ranges and uses Th for salinity where the table note uses Td.'),
        'S8.1':('II','Phyllic','Quartz, molybdenite',115,'Outcrop. Prose adds pyrite and mentions 0.8 and 9.8 wt% after saying ice data were unavailable for III and V. Both table fields stay empty.'),
        'S9-1':('III','Phyllic','Quartz, pyrite, chalcopyrite, sphalerite, galena',115,'Prose S9.1 omits galena, gives a lower bound of 0.53 wt% and reports 223 °C for type V.'),
        'D2-53.0':('III','Phyllic','Quartz, pyrite, chalcopyrite, sphalerite, galena',116,'Both tables say D2. Prose and figures indicate D1-53 in HD1, with 0.35–2 wt% in prose. D1-53.2 in Table 4.5 has similar minerals. Hole unresolved.'),
        'Hal17.A':('III','Phyllic','Quartz, pyrite, chalcopyrite',116,'Outcrop. Prose names quartz and pyrite only.'),
        'S9-3':('VI','Silicic','Quartz',117,'§5.3.4 calls S9.3 stage VI. Page 111 mentions IV for silicic quartz, page 127 gives unknown stage. Type III prose ends at 366 °C and mentions incomplete heating. Keep the table censoring and hold the sequence.')}
    fluids=[]
    sizes="""10–40 5–10
55–60 8–10
10–20 6–10
10–20 8–13
8–30 6–20
60–95 6–9
10–30 8–12
12–45 5–20
55–80 5–11
15 12
8–50 5–12
15–50 5–12
15–45 8–30
55–90 5–15
10–25 8–20
5–35 6–20
8–22 8–20""".splitlines()
    for row in """D1-120.0 II 15 12 203–309 - 1.2–8.4
D1-120.0 III 5 2 340–450 - -
D1-120.0 V 7 7 215–364 - 10.0–17.0
D1-120.0 VI 10 10 280–460 425–485 36.0–55.0
S8.1 II 21 21 174–264 - 4.0–14.0
S8.1 III 4 4 214–350 - -
S8.1 V 5 5 205–280 - -
S9-1 II 33 33 201–357 - 0.5–14.0
S9-1 III 2 2 327–357 - 3.6–5.0
S9-1 V 1 1 223.7 - -
D2-53.0 II 27 27 174–306 - 0.3–2.0
Hal17.A II 15 15 201–358 - 1.5–14.0
S9-3 II 34 34 201–330 - 0.5–17.0
S9-3 III 10 10 290–>366 - -
S9-3 IV 9 9 200–370 - 6.0–16.0
S9-3 V 16 16 162–286 - 7.0–21.0
S9-3 VI 15 15 182–320 256–>500 31.0–44.0""".splitlines():
        sample,phase,p,n,th,td,salt=row.split()
        stage,alt,vein,page,note=veins[sample]
        vapor,size=sizes[len(fluids)].split()
        fluids.append(dict(key='H%02d'%(1+len(fluids)),sample=sample,host='Quartz',stage_table=stage,alteration=alt,vein=vein,
            phase=phase,vapor_vol_pct=vapor,size_um=size,petrographic_n=p,measured_n=n,Th_C=th,Td_C=''if td=='-'else td,wt_pct_NaCl_eq=''if salt=='-'else salt,
            source='eng2887.pdf',table='5.3 p126 / 5.1 p113',discussion=page,review=note))
    table('inclusions',fluids)
    table('growth',[dict(key=k,pdf=n,locator=s,earlier=a,later=b,review=r)for k,n,s,a,b,r in [
        ('G1',133,'Table 4.6 · D3-94','Quartz + molybdenite','Quartz + pyrite + sphalerite','Phyllic. Later vein cuts the first.'),
        ('G2',133,'Table 4.6 · D3-189.7','Quartz + molybdenite + pyrite','Gypsum','Propylitic. Both veins recorded within diorite.'),
        ('G3',133,'Table 4.6 · D3-261','Calcite veinlet with epidote','Quartz + magnetite + chalcopyrite + pyrite','Check PDF 118 panel b for the host contact. The table supplies the calcite relation.'),
        ('G4',129,'Fig. 4.13f caption','Stage III quartz + molybdenite + pyrite + chalcopyrite','Stage IV gypsum','Caption explicitly describes cutting. The adjacent anhydrite panel is a separate observation.'),
        ('G5',116,'Potassic granodiorite caption · panel d','Quartz + pyrite + chalcopyrite + molybdenite','Pyrite veinlet','Pyrite appears on both sides of this contact.'),
        ('G6',118,'Diorite caption · panel c, 284 m','Quartz + molybdenite','Calcite veinlet','Hold order. Caption gives this direction but D3-284 on PDF 133 can be read in reverse. Check the plate and drill log.')]])
    table('zircon',[dict(key=k,locator='Fig. 7'+f,host='Unheated Ratanakiri zircon',method='Raman and microscopy',observation=o,limit=l,
        source='zircon.pdf',pdf='38–39')for k,f,o,l in [
        ('Z1','c','Liquid dominated by H₂O, broad Raman band at 3200–3500 cm⁻¹.','Fine fissures around inclusions may have partly healed. No concentration or secure growth age.'),
        ('Z2','e','Occasional gas bubble with CO₂ doublet at 1285 and 1388 cm⁻¹.','The bubble does not establish the bulk carbon content of the fluid.'),
        ('Z3','d','Water-rich halo with Raman-identified hematite flakes.','The dark inclusion itself remains unidentified. Keep the halo distinct from the trapped fluid.')]])

def poppler():
    import subprocess
    def pop(f,n):
        return subprocess.check_output(['pdftotext','-q','-layout','-f',str(n),'-l',str(n),'-enc','UTF-8',str(d/(f+'.pdf')),'-']).decode()
    def strip(s):return re.sub(r'\s','',s)
    pages={str(n):set(strip(s)for s in pop('j5',n).splitlines())for n in range(119,124)}
    bad=[]
    for t in read('deposits'):
        val=strip(''.join(t[k]for k in ['name','number','unifc','province','east','north']))
        if not any(r.endswith(val)for r in pages[t['pdf']]):bad.append((val,[r for r in pages[t['pdf']]if t['number']in r][:1]))
    assert not bad,bad[:4]
    for f,n,a in [('okreport',10,['22,035','25,030','26,269','27,072','100,405']),('okreport',9,['509,600','98,110']),('j3',55,['ex-quarry','Dissemination','molybdenite']),('j5',129,['workingquarry']),('zircon',38,['1,285','1,388','3,500','hematite']),('escap',48,['PhnomDen','molybdenite','chalcopyrite'])]:
        s=strip(pop(f,n))
        assert all(v in s for v in a),(f,n)
    text=subprocess.check_output(['pdftotext','-q','-raw','-f','7','-l','8','-enc','UTF-8',str(d/'land51.pdf'),'-']).decode()
    raw=' '.join(text.split())
    # Recount each agreement independently of the ring traversal and starting corner.
    for item in (27,29,30,31,32,33):
        block=raw.split(str(item)+'- ',1)[1].split(str(item+1)+'- ',1)[0]
        points=Counter((letter,int(x),int(y))for letter,x,y in re.findall(r'\b([A-N]) 4 (\d{4}) 11 (\d{4})\b',block))
        assert points==Counter((t['point'],int(t['x'])//10-40000,int(t['y'])//10-110000)
            for t in read('corners')if int(t['item'][:2])==item),item
    print('Poppler confirmed 137 deposit rows, 58 corners and field, production and Raman anchors.')

def build(original=False):
    if original:
        sources()
        comparisons(locations())
        gem_check()
    facilities()
    science()
    out={k:read(k) for k in 'sources provinces areas quarries deposits windows facilities okvau growth inclusions zircon'.split()}
    for key,rows in out.items():
        assert len(rows)==len({t['key']for t in rows}),key
    a=out['areas'];v=out['deposits'];w=out['windows'];f=out['inclusions']
    assert len(a)==307 and len(v)==137 and len(out['provinces'])==25
    assert Counter(i['hold']for i in a)=={'':164,'Probable locality symbol':124,'Province mismatch':12,'Outside or ambiguous at ADM1':7}
    assert sum(bool(i['same_shape'])for i in a)==14 and all(i['hold']for i in a if i['same_shape'])
    assert len(set(u for i in a for u in i['profile_links'].split()))==185
    assert sum(bool(t['profile_links'])for t in a)==303
    assert Counter(t['unifc']for t in v)=={'111':4,'211':7,'332':1,'333':34,'334':91}
    assert sum(bool(t['site'])for t in v)==116
    assert len({t['site']for t in a+v if t['site']})==280
    assert all(bool(t['hold'])!=bool(t['site'])==bool(t['lon'])==bool(t['lat'])for t in a+v)
    assert len(w)==78 and sum(int(t['centre_inside'])for t in w)==56
    assert {t['key']:t['distance_m']for t in w if t['key']in ('090-19','104-15')}=={'090-19':'0','104-15':'18886'}
    assert len(out['facilities'])==23 and sum(bool(t['area'])for t in out['facilities'])==14
    assert len(out['okvau'])==10 and all(t['district']=='Kaev Seima' and t['inside_265']=='True'for t in out['okvau'])
    assert len(f)==17 and sum(int(t['measured_n'])for t in f)==223 and sum(int(t['petrographic_n'])for t in f)==229
    assert sum(bool(t['wt_pct_NaCl_eq'])for t in f)==12 and len(out['growth'])==6
    assert len(out['sources'])==26 and len(read('pages'))==27
    corners=read('corners')
    assert len(corners)==58 and sum(t['residual_e']==t['residual_n']=='0'for t in corners)==52
    assert {t['key']:t['differences']for t in out['quarries']if t['differences']}=={'19':'I J','22':'A B C D'}
    put('.json',(pack(out)+'\n').encode())
    print('Cambodia · 307 concession records, 137 deposits, 23 facilities, 78 comparisons, 17 quartz populations and 3 zircon observations')

def verify(data,records,manifest,original):
    build(original)
    assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Mekong*')if p.suffix in ('.csv','.json')}==manifest['mekong_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()

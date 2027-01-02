"""Report 1383 (Kilij and Ishpushta–Barfak), Afghan gazetteer and Kamar Safid."""
from pathlib import Path
from collections import Counter,defaultdict
import json,io,math,zipfile,sys,csv,re
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/north54')
read=lambda s:ref('Ish-'+s)
norm=lambda s:' '.join(s.split())
def put(s,raw):
    p=root/('Vugg-Ish'+s)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p
def table(k,rows):
    io1=io.StringIO()
    w=csv.DictWriter(io1,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+k+'.csv',io1.getvalue().encode())
def members(folder):
    # Offsets in the last megabyte are relative to that segment under ZipFile.
    import zlib,struct
    with zipfile.ZipFile(folder/'tail')as z:
        for code,start,length in [('gul',573741125,2953876),('kil',614060039,1289962)]:
            data=(folder/(code+'.part')).read_bytes()
            assert len(data)==length
            for v in z.infolist():
                pos=v.header_offset+891287676-start
                if not (0<=pos<len(data)-30 and v.file_size):continue
                assert data[pos:pos+4]==b'PK\x03\x04'
                n,k=struct.unpack_from('<HH',data,pos+26)
                assert data[pos+30:pos+30+n].decode('cp437')==v.filename
                offset=pos+30+n+k
                if offset+v.compress_size>len(data):continue
                payload=data[offset:offset+v.compress_size]
                assert v.compress_type in (0,8)
                blob=zlib.decompress(payload,-15)if v.compress_type else payload
                assert zlib.crc32(blob)==v.CRC and len(blob)==v.file_size
                yield code,v.filename,blob,v.CRC,pos+start

def sources():
    import fitz,hashlib
    from aynak import d as prior
    inputs=[];pages=[];index=[]
    files='book.pdf book.md5 p4.jpg p5.jpg p6.jpg p7.jpg p8.jpg p9.jpg p10.jpg leg4.pdf leg6.pdf saf.xml saf.pdf gaz.zip gaz.txt codes.txt'.split()
    for f in files+['adm.zip','of.pdf','oft.xls','tail','gul.part','kil.part']:
        cache=prior if f in ('adm.zip','of.pdf','oft.xls')else d
        span={'gul.part':'573741125-576695000','kil.part':'614060039-615350000','tail':'891287676-892287675'}.get(f,'')
        url='https://pubs.usgs.gov/ds/317/COAL_GIS_MAPS/GIS_FOLDER.ZIP'if span else(cache/(f+'.url')).read_text('utf8').strip()
        raw=(cache/f).read_bytes()
        if span:
            a,b=map(int,span.split('-'));assert len(raw)==b-a+1
        if cache==prior:assert sha(raw)==next(t['sha256']for t in ref('Aynak-sources')if t['key']==f)
        inputs.append(dict(key=f,url=url,byte_range=span,bytes=len(raw),sha256=sha(raw)))
        if f.endswith('.pdf'):
            with fitz.open(cache/f)as doc:
                for p in doc:
                    if f=='of.pdf'and p.number+1 not in (32,33,70,74):continue
                    scan=f=='book.pdf'
                    data=p.get_pixmap(colorspace=fitz.csGRAY).samples if scan else norm(p.get_text()).encode()
                    pages.append(dict(file=f,pdf=p.number+1,method='gray-72dpi'if scan else 'text',pymupdf=fitz.VersionBind,sha256=sha(data)))
    assert hashlib.md5((d/'book.pdf').read_bytes()).hexdigest()==(d/'book.md5').read_text().strip()
    for code,path,blob,crc,start in members(d):
        if '/SHAPEFILE/'not in path or Path(path).suffix not in ('.dbf','.shp','.prj','.shx','.xml'):continue
        assert blob==(d/code/Path(path).name).read_bytes()
        index.append(dict(part=code+'.part',path=path,header_offset=start,bytes=len(blob),crc32=f'{crc:08x}',sha256=sha(blob)))
    assert len(index)==55
    table('members',index);table('sources',inputs);table('pages',pages)

def area(areas,lon,lat):
    import shapely as sh
    p=sh.Point(lon,lat)
    found=[(k,p1,p2)for k,(p1,p2,g)in areas.items()if g.covers(p)]
    assert len(found)<=1
    code,province,district=found[0]if found else ('','','')
    return dict(province=province,district=district,adm2=code)
def maps(areas):
    import shapely as sh,pyogrio,pyproj
    def records(code,layer):
        f,=[f for f in (d/code).glob('*.shp')if layer in f.name.lower()]
        a,fids,w,c=pyogrio.raw.read(f,return_fids=True)
        assert pyproj.CRS(a['crs']).to_epsg()==32642
        for i,r,b in zip(fids,zip(*c),w):
            g=sh.from_wkb(b)
            t=dict(zip(a['fields'],r))
            if 'SHAPE_Leng'in t:assert math.isclose(t['SHAPE_Leng'],g.length,abs_tol=.01)
            yield dict(sheet=code,layer=f.name,fid=int(i),wkb_sha256=sha(b)),t,g
    rev=pyproj.Transformer.from_crs(32642,4326,always_xy=True).transform
    def shape(g):
        return pack([[round(p[0],2),round(p[1],2)]for p in g.coords])
    openings=[];seams=[];units=[];dips=[];original={}
    for code,s,plate in [('kil','K',4),('gul','G',6)]:
        def layer(v):return records(code,v)
        for meta,t,g in layer('coal_seam'):
            key=s+'S%02d'%(1+meta['fid'])
            inferred=int('inferred'in t['LITHOLOGY_'])
            assert g.geom_type=='LineString'
            seams.append(dict(key=key,**meta,legend=t['LITHOLOGY_'],inferred=inferred,length_m=round(g.length,3),shape=shape(g)))
            original[key]=g
        for meta,t,g in layer('geology'):
            key=s+'U%02d'%(1+meta['fid'])
            original[key]=g
            units.append(dict(key=key,**meta,unit=t['UNIT'],description=t['UNIT_DESC'].strip()))
        for meta,t,g in layer('bed_dip'):
            key=s+'D%02d'%(1+meta['fid'])
            original[key]=g
            dips.append(dict(key=key,**meta,legend=t['LITHOLOGY_'],bed=int(t['BED_ANGLE']),dip=int(t['DIP_ANGLE']),shape=shape(g)))
        for kind,tag in [('opening_lines','L'),('opening_points','P')]:
            for meta,t,g in layer(kind):
                key=s+tag+'%02d'%(1+meta['fid'])
                original[key]=g
                c=t['MINE_OPENI'];num=int(t['MINE_OPE_1'])
                typ={'WT':'Adit','K':'Trench','W':'Test pit','CKB':'Borehole','nn':'Unresolved symbol','P':'Clearing'}[c]
                point=g if tag=='P'else g.interpolate(.5,normalized=True)
                lon,lat=rev(point.x,point.y)
                total,clean=map(float,(t['SUM_TOTAL_'],t['USEFUL_THI']))
                def nearest(items):
                    q=sorted((g.distance(original[v['key']]),v['key'])for v in items if v['sheet']==code)
                    return(q[0][1],round(q[0][0],3))if q else('','')
                seam,gap=nearest(v for v in seams if not v['inferred'])
                infer,igap=nearest(v for v in seams if v['inferred'])
                dip,dgap=nearest(dips)
                within=' '.join(a['key']for a in units if a['sheet']==code and original[a['key']].intersects(g))
                if key=='GL32':typ='Section reference'
                openings.append(dict(key=key,site='ISH-'+key if key!='GL32'else'',**meta,plate=plate,
                    symbol=c,number=num,kind=typ,total_m=total,useful_m=clean,shape=shape(g),length_m=round(g.length,3),
                    easting=round(point.x,3),northing=round(point.y,3),lon=f'{lon:.7f}',lat=f'{lat:.7f}',**area(areas,lon,lat),
                    seam=seam,seam_m=gap,inferred=infer,inferred_m=igap,units=within,dip=dip,dip_m=dgap))
    for a in openings:
        same=[b for b in openings if b['key']!=a['key']and all(b[k]==a[k]for k in ('sheet','symbol','number'))]
        a['shared_label']=' '.join(b['key']for b in same)
        a['nearest_repeat_m']=round(min(original[a['key']].distance(original[b['key']])for b in same),2)if same else''
    table('openings',openings);table('seams',seams);table('units',units);table('dips',dips)


def sections():
    # Manual column-by-column reading, pp 45–47 and 53–54. Measurements in cm here
    # for exact arithmetic. The Russian tables print metres. Page = printed page.
    grid="""45 1 K159 340 300 2 KL19
45 1 K160 100 100 1 KL29
45 1 K161 85 85 1 -
45 1 K162 125 125 1 KL28
45 1 K163 195 170 2 - Plate 8 shows 1.95 / 1.10 below a column whose coal intervals read 0.15 and 1.55. The table agrees with their sum.
46 1 K165 245 210 2 -
46 1 K184 295 260 3 -
46 1 K185 180 155 2 KL26
46 1 W4 545 430 10 KP05
46 1 W5 593 486 11 KP04
46 1 W12 150 150 1 KP01
46 2 K167 185 125 2 KL21 Plate 8 shows 1.85 / 1.25. The map data give 1.95 / 1.25.
46 2 K168 105 105 1 KL20 The other K168 line has zero fields. Only this line matches both measurements.
46 2 K174a 155 110 3 KL03 Plate 4 prints the suffix above 174 and 1.55 / 1.00. Plate 8 agrees with the report table.
46 2 K174 147 125 2 KL10 Plate 4 shows K174 and the impossible 1.47 / 2.25. The GIS also changes its label to K175. Plate 8 confirms 0.50 + 0.75 m of coal and 0.22 m of interburden.
46 2 K175 80 60 2 KL11 The only one of three GIS K175 lines with this pair.
46 2 K178 298 238 6 KL02
46 2 K179 355 251 7 KL12
46 2 K180 172 118 6 KL14 The other K180 line has zero fields.
46 2 K181 232 165 5 KL16
46 2 P1 85 75 2 KL22
46 2 P2 75 75 1 KL23
46 2 P3 75 75 1 KL30
47 2 W10 420 300 7 KP07 Plate 8 and the map assign 4.20 / 3.00 to pit 11. The same plate separately shows pit 10 at 3.49 / 2.44. Table label unresolved.
47 2 WT1 215 180 2 KP12
47 2 CKB1 780 690 5 KP13 Plate 10 shows seam 2 in borehole 1 and a core gap. Do not assign the separate nn symbols to the hole.
47 3 K157 144 108 3 KL04 Plate 4 appears to say K15. Plate 8 identifies K157 with this pair.
47 3 K177 168 93 3 KL05 Plate 4 and GIS have K117 and 1.68 / 0.99. The section and table have K177 and 1.68 / 0.93. Candidate only.
47 3 W1 170 130 3 KP08 Plate 8 agrees with the table. The GIS pair repeats the adit WT1 value instead.
47 3 W6 275 215 4 KP03 Eastern pit. Plate 4 and GIS repeat 7. Plate 5 identifies Ш-6 and plate 8 labels this thickness pair Ш-6.
47 3 W7 295 230 5 KP02 Western pit. Plates 4, 5 and 8 agree on Ш-7. Plate 5 prints the useful thickness of 2.30.
47 3 WT3 90 85 2 KP10 Plate 4 and GIS have 0.80 useful. Plate 8 shows 0.10 + 0.75 m of coal.
47 3 WT4 95 90 2 KP11
47 4 K169 165 105 2 KL24
53 G WTmain 181 164 6 GP02 Main adit, 23 m from its mouth. Plate 6 marks Шт. кап. and the GIS uses WT0. Plate 9 names the main adit.
53 G WTmain 270 250 5 GL32 At 195 m inside the same adit. Plate 6 has a dashed extension. The GIS line K0 is near the mouth. No separate entrance or trench inferred.
53 G WT1 135 115 4 GP04 At 21 m. Plate 6 and GIS place these figures at 3. Plate 9 and the table say 1. Do not assign to either portal.
53 G WT3 143 125 4 GP05 At 6 m. Plate 6 and GIS place these figures at 2. Plate 9 and the table say 3. Portal identity unresolved.
53 G K78a 165 155 2 GL15 GIS loses the suffix. Only one of the two K78 lines has this pair.
53 G K64 305 195 7 GL35
54 G K54 105 90 3 GL16 Map and GIS give 1.02 / 0.88. Plate 9 gives 1.05 / 0.95. All three pairs differ.
54 G W61 335 260 9 GP07"""
    m={t['key']:t for t in read('openings')}
    rows=[];by_page=Counter()
    for line in grid.splitlines():
        pg,seam,sym,tot,cl,count,k,*notes=line.split()
        by_page[pg]+=1
        key=pg+'-%02d'%by_page[pg]
        a=m.get(k);tot=int(tot);cl=int(cl)
        label=a['symbol']+a['number']if a else''
        exact=bool(a and tot==round(float(a['total_m'])*100)and cl==round(float(a['useful_m'])*100))
        match='no link'if not a else 'both'if exact and sym==label else 'pair only'if exact else 'label only'if sym==label else 'neither'
        assert match in ('both','no link')or notes,line
        dist={'53-01':23,'53-02':195,'53-03':21,'53-04':6}.get(key,'')
        rows.append(dict(key=key,page=pg,pdf=int(pg)+1,row=by_page[pg],seam=seam,working=sym,from_mouth_m=dist,
            total_m=f'{tot/100:.2f}',coal_m=f'{cl/100:.2f}',beds=count,open_ref=k if a else'',map_label=label,
            agreement=match,note=' '.join(notes)))
    table('sections',rows)
    groups=[]
    for k,n,x,y in [('1',11,2853,2471),('2',15,3379,2692),('3',7,1237,1151),('4',1,None,None),('G',8,1639,1354)]:
        l=[t for t in rows if t['seam']==k];assert len(l)==n
        groups.append(dict(key=k,readings=n,printed_total_m=x/100 if x else'',printed_coal_m=y/100 if y else'',
            sum_total_m=round(sum(float(t['total_m'])for t in l),2),sum_coal_m=round(sum(float(t['coal_m'])for t in l),2)))
    table('sums',groups)
    # Thickness reconstruction, alternating coal and parting, starting with coal.
    profiles=[]
    for k,plate,samples,values in [
        ('47-03',10,'2–6',[250,15,25,45,115,15,100,15,200]),
        ('46-10',8,'653',[50,22,75]),('47-02',8,'603–605',[50,35,130]),
        ('47-09',8,'601',[10,5,75]),('47-10',8,'602',[15,5,75]),('47-11',8,'637',[80,60,25]),
        ('53-02',9,'126–128',[35,5,55,5,65,5,60,5,35]),('53-03',9,'101–102',[5,5,20,10,30,5,60])]:
        t=next(t for t in rows if t['key']==k)
        assert sum(values)==round(float(t['total_m'])*100)and sum(values[::2])==round(float(t['coal_m'])*100)
        profiles.append(dict(key=k,plate=plate,samples=samples,top_down_cm=pack(values)))
    table('profiles',profiles)


def places(areas):
    import pyproj,fitz,aynak
    geod=pyproj.Geod(ellps='WGS84')
    pos=lambda t:tuple(map(float,[t['lon'],t['lat']]))
    dist=lambda a,b:round(geod.inv(*pos(a),*pos(b))[2],1)
    register={t['row']:dict(t,lon=t['decimal_longitude'],lat=t['decimal_latitude'])for t in ref('Afghanistan')}
    def nearest(a,items):return min((dist(a,t),t['site'],t['name'])for t in items if t['site'])
    with zipfile.ZipFile(d/'gaz.zip')as z:lines=z.read('AF.txt').decode().splitlines()
    classes={s.split('\t')[0]:s.split('\t')[1]for s in (d/'codes.txt').read_text('utf8').splitlines()if s.startswith('S.MN')}
    codes=set('MN MNAU MNC MNCR MNCU MNFE MNN MNQ MNQR'.split())
    assert set(classes)=={'S.'+c for c in codes|{'MNMT'}}and classes['S.MNMT']=='monument'
    gaz=[]
    for i,line in enumerate(lines,1):
        v=line.split('\t')
        if v[6]!='S'or v[7]not in codes:continue
        assert v[8]=='AF'
        rec=dict(key=v[0],site='ISH-N'+v[0],line=i,name=v[1],aliases=v[3],lat=v[4],lon=v[5],code=v[7],
            kind=classes['S.'+v[7]],edited=v[18],sha256=sha(line.encode()))
        gap,site,label=nearest(rec,register.values())
        gaz.append(dict(rec,**area(areas,*pos(rec)),nearest=site,nearest_name=label,distance_m=gap))
    table('gazetteer',gaz)
    with fitz.open(aynak.d/'of.pdf')as doc:
        assert 'Eshpushta Ishpushta Darrah-i-Suf coal district Baghlan 36-19-37N 68-05-29E COA'in norm(doc[31].get_text())
        assert '36.327 68.091'in norm(doc[32].get_text())
    mine=next(a for a in gaz if a['key']=='1142450')
    assert 'Ishpushta'in mine['aliases'].split(',')
    printed=register['248']
    assert printed['latitude']=='36-19-37N' and printed['longitude']=='68-05-29E'
    points=[]
    for k in ['248','test','gaz','243','249','251','751','790']:
        a=dict(printed,lat=float(printed['lat'])-1)if k=='test'else mine if k=='gaz'else register[k]
        focus=k in ('test','gaz')
        name='One degree south · test only'if k=='test'else a['name']
        nearest_adit=min((dist(a,t),t['key'])for t in read('openings')if t['kind']=='Adit'and t['sheet']=='gul')
        points.append(dict(key=k,name=name,lat=a['lat'],lon=a['lon'],code='hypothesis'if k=='test'else 'MN'if k=='gaz'else a['codes'],
            source='calculation'if k=='test'else 'gaz.zip'if k=='gaz'else 'oft.xls',
            pdf=''if focus else 32 if int(k)<300 else 70 if k=='751'else 74,
            mine_m=dist(mine,a),printed_m=dist(printed,a),adit=nearest_adit[1],adit_m=nearest_adit[0],**area(areas,*pos(a))))
    table('positions',points)

def emerald(areas):
    import fitz
    from lxml import etree
    doc=etree.parse(d/'saf.xml',etree.XMLParser(no_network=True,resolve_entities=False))
    assert '10.3390/min16090865'in doc.xpath('//article-id/text()')
    text=lambda v:norm(' '.join(v.itertext()))
    paras=doc.xpath('//body//p')
    with fitz.open(d/'saf.pdf')as q:
        p=[norm(page.get_text())for page in q]
    assert '35°25′00″ N, 69°45′43″ E'in text(paras[7])
    lon=69+45/60+43/3600;lat=35+25/60
    table('kamar',[dict(key='KS',site='ISH-KS',name='Kamar Safid',kind='Emerald mining area',lat=f'{lat:.8f}',lon=f'{lon:.8f}',
                        **area(areas,lon,lat),locator='§2 · PDF 3 · 35°25′00″ N, 69°45′43″ E')])
    observations=[]
    def row(key,event,material,method,specimen,idx,pg,locator,cue,claim,limit,signal='',shift=''):
        src=text(paras[idx]);assert cue in src,(idx,cue)
        if shift:assert shift in p[pg-1]and shift in src
        observations.append(dict(key=key,event=event,material=material,method=method,specimen=specimen,
            xml_body_p=idx+1,sha256=sha(src.encode()),pdf=pg,locator=locator,claim=claim,limit=limit,signal=signal,shift_cm_1=shift))
    def phase(key,material,claim,limit,signal='',shift=''):
        row(key,'Inclusion',material,'Raman · 532 nm','Fig. 8 · sample ID unstated',18,8,'Figs. 7–8 · PDF 9','1285',claim,limit,signal,shift)
    for k,n in enumerate(('1285','1389'),1):
        phase('F'+str(k),'Gas bubble','Gas peak at '+n+' cm⁻¹. The authors assign the two peaks together to CO₂.',
            'One illustrated spectrum. The two peaks share a bubble and supply no concentration.','CO₂',n)
    phase('F3','Large solid','Raman supports carbonate solids. Figure 8 labels siderite. The text also reports ankerite.',
        'No separate ankerite spectrum is assigned to this particular inclusion. Daughter origin is an interpretation.','Siderite')
    phase('F4','Small solids','Halite is a proposed identification. The probe recorded emerald matrix peaks.',
        'No diagnostic halide peak. Salt species and salinity unresolved.')
    phase('F5','Liquid','The caption describes difficulty detecting liquid signals. The liquid trace is dominated by matrix peaks.',
        'No dissolved-ion measurement or freezing curve. Do not infer fresh water.')
    row('G1','Growth','Emerald','Optical microscopy','KS-6',15,5,'Fig. 3 · PDF 6','concentric growth bands',
        'The cross section has concentric growth zones. The rim is darker than the interior.','No tie between these zones and the KS-7 end analyses.')
    row('G2','Association','Termination','Raman','KS-4',16,5,'Figs. 4e, 5 · PDF 6–7','siderite',
        'Siderite sits at the crystal termination.','External association alone supplies no order of deposition or shared fluid.')
    row('G3','Association','Solid inclusions','Raman','Fig. 9',19,8,'Fig. 9 · PDF 10','feldspar-group',
        'The authors identify albite and feldspar intergrowths in emerald.','No dissolved sodium measurement or proven trapping stage.')
    row('G4','Fracture','Secondary fissures','Optical microscopy','Fig. 11',20,11,'Fig. 11a–d','secondary fissures',
        'Gas–liquid inclusions follow fractures and healed fissures in pre-existing emerald.','No evidence ties this population to the CO₂ spectrum or to all growth zones.')
    row('G5','Interpretation','Carbonates','Author interpretation','Discussion',51,21,'Discussion · carbonate daughters','reducing',
        'The authors infer reducing fluid and carbonate precipitation during cooling and decompression.',
        'No measured redox, trapping pressure or temperature. A common source with the external siderite is a hypothesis.')
    table('observations',observations)
    cells=[];rows=doc.xpath('//table-wrap')[1].xpath('.//tr')
    compact=lambda s:re.sub(r'\s+','',s)
    for i,r in enumerate(rows[1:],1):
        el,*values=[text(v)for v in r.xpath('./td|./th')]
        assert len(values)==6
        pg=13 if i<=11 else 14
        assert compact(el+''.join(values))in compact(p[pg-1]),(el,pg)
        for j,(sample,value)in enumerate(zip(['KS-1','KS-2','KS-3','KS-7 light','KS-7 dark','Mean'],values),1):
            x=compact(value).replace(',','').split('–')
            flag='censored'if 'bdl'in x else 'descending'if float(x[0])>float(x[-1])else 'range'if len(x)==2 else 'value'
            cells.append(dict(key=el+'-'+str(j),element=el,column=j+1,row=i,sample=sample,printed_ppm=value,check=flag,pdf=pg))
    table('host',cells)


def build(original=False):
    if original:
        from aynak import districts
        sources()
        areas=districts()
        maps(areas);places(areas);emerald(areas)
    sections()
    out={k:read(k)for k in 'sources openings seams units dips sections profiles sums gazetteer positions kamar observations host'.split()}
    for k,items in out.items():assert len(items)==len({v['key']for v in items}),k
    assert len(out['sources'])==22 and len(read('members'))==55 and len(read('pages'))==96
    m={a['key']:a for a in out['openings']}
    assert len(m)==97 and {t['key']for t in m.values()if not t['site']}=={'GL32'}
    assert Counter(t['kind']for t in m.values())=={'Adit':7,'Borehole':1,'Test pit':13,'Clearing':5,'Trench':68,'Unresolved symbol':2,'Section reference':1}
    assert sum(t['inferred']=='1'for t in out['seams'])==41 and len(out['seams'])==72
    assert len(out['units'])==47 and len(out['dips'])==96
    for a in m.values():
        assert all(any(t['key']==v for t in out['units'])for v in a['units'].split())
        assert a['dip']in {v['key']for v in out['dips']}
        assert a['seam']in {v['key']for v in out['seams']if v['inferred']=='0'}
        assert (a['sheet']=='gul')==(a['inferred']in {v['key']for v in out['seams']if v['inferred']=='1'})
        assert 35.2<float(a['lat'])<35.4 and 67.9<float(a['lon'])<68.2
    assert {t['key']for t in m.values()if float(t['useful_m'])>float(t['total_m'])}=={'KL10'}
    assert m['KP03']['shared_label']=='KP02'and m['KP03']['nearest_repeat_m']=='133.48'
    assert Counter(t['agreement']for t in out['sections'])=={'both':22,'pair only':8,'label only':5,'no link':4,'neither':3}
    assert [a['key']for a in out['sums']if a['printed_coal_m']and a['printed_coal_m']!=a['sum_coal_m']]==['3']
    assert len(out['gazetteer'])==10 and all(t['code']!='MNMT'for t in out['gazetteer'])
    assert [t['mine_m']for t in out['positions'][:2]]==['112197.7','1876.7']
    assert len(out['observations'])==10 and [t['shift_cm_1']for t in out['observations']if t['shift_cm_1']]==['1285','1389']
    assert len(out['host'])==120 and {t['key']for t in out['host']if t['check']=='descending'}=={'Be-1','Ca-5','Ga-3','Rb-4'}
    assert [t['key']for t in m.values()if not t['units']]==['KP13']
    put('.json',(pack(out)+'\n').encode())
    print('Afghanistan · 97 map features, 42 measured sections, 10 gazetteer records and Kamar Safid phases')

def second_reader():
    """Independent geometry/attribute check using ZIP bytes, plus Poppler on the host table."""
    import struct,subprocess
    pieces={(code,Path(n).name):blob for code,n,blob,*_ in members(d)}
    for table_name in ('openings','seams','dips','units'):
        for t in read(table_name):
            f=t['layer'];code=t['sheet'];idx=int(t['fid'])
            def raw(s):return pieces[code,f[:-3]+s]
            db=raw('dbf')
            count,start,width=struct.unpack_from('<IHH',db,4)
            assert 0<=idx<count
            i=start+idx*width
            assert db[i]==32
            i+=1;v={}
            for n in range(32,start-1,32):
                field=db[n:n+11].split(b'\x00')[0].decode()
                size=db[n+16]
                v[field]=db[i:i+size].decode('latin1').strip()
                i+=size
            assert i==start+(idx+1)*width
            shp=raw('shp')
            pos,size=struct.unpack_from('>II',raw('shx'),100+8*idx)
            assert struct.unpack_from('>II',shp,pos*2)==(idx+1,size)
            offset=pos*2+8
            kind,=struct.unpack_from('<I',shp,offset)
            if kind==1:points=[struct.unpack_from('<dd',shp,offset+4)]
            elif kind in (3,5):
                parts,num=struct.unpack_from('<II',shp,offset+36)
                index=offset+44+4*parts
                points=list(struct.iter_unpack('<dd',shp[index:index+num*16]))
                if kind==3:assert parts==1
            else:raise ValueError(kind)
            if table_name=='units':
                assert kind==5 and t['unit']==v['UNIT']and t['description']==v['UNIT_DESC']
                continue
            assert [[round(x,2),round(y,2)]for x,y in points]==json.loads(t['shape'])
            if table_name=='dips':
                assert int(t['bed'])==int(v['BED_ANGLE'])and int(t['dip'])==int(v['DIP_ANGLE'])
            if table_name=='seams':assert t['legend']==v['LITHOLOGY_']
            if table_name=='openings':
                assert t['symbol']==v['MINE_OPENI']and int(t['number'])==int(v['MINE_OPE_1'])
                assert float(t['total_m'])==float(v['SUM_TOTAL_'])and float(t['useful_m'])==float(v['USEFUL_THI'])
                assert abs(float(t['length_m'])-sum(math.dist(a,b)for a,b in zip(points,points[1:])))<.001
    args=['pdftotext','-q','-raw','-enc','UTF-8','-f','13','-l','14',str(d/'saf.pdf'),'-']
    printed=re.sub(r'\s+','',subprocess.check_output(args).decode())
    a=read('host')
    for i in range(0,len(a),6):
        s=a[i]['element']+''.join(t['printed_ppm']for t in a[i:i+6])
        assert re.sub(r'\s+','',s)in printed,s
    print('Independent SHP and DBF read · 312 features, 120 host-table cells in Poppler')

def verify(data,records,manifest,original):
    build(original)
    assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Ish*')if p.suffix in ('.csv','.json')}==manifest['ish_audits']

if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second_reader()

"""USGS deposit lineages, Mozambique census and Ianapera inclusions. Run from source/occurrences."""
import csv,io,math,re,sys,zipfile
from collections import Counter,defaultdict
from functools import lru_cache
import hashlib,json,struct,unicodedata
from pathlib import Path
from disc import root,ref,sha
from lampang import pack
d=Path('atlas36/vohy58')
read=lambda name:ref('Vohy-'+name)
norm=lambda s:' '.join(s.split())
def put(name,b):
    p=root/('Vugg-Vohy'+name)
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,p
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())


local={
 'ofre.pdf':'e23225344ac4d93fe7154ffce74f575c8e7d93d7112027108c4d9320827e84ef',
 'data-asia.zip':'79f0708a1388d87105e40bde6e353539803cb259a50851e2bfb3f345b77faf6d',
 'toulouse.pdf':'ef64e6b700d01f4c0ffb4577ed2d5d9e6655745d28dd3de802f4d2f66d845ace',
 'moz.pdf':'66e987a695e3617351f984512dad1cadd369f3ee151be598b56f455c263d4b98',
 'pebane.pdf':'bd5ac0e14e2c9636eedffe27df831168988ea7102b6a759265ad6515200096fb',
 'pebane.html':'fca611e2817cf71d824a5ee96ddb8107dfe639baadb441d1a8e11cf71fdd2da8',
 'afmap.html':'c22f57747eb03cea54f30b9fbae19eb9694380cc2c0ed6f6971cbc6bdc73e8d5',
 'deposits.json':'5b55d7fab1f1ce0f4c731550ebed0827466501945cac8e82eb7d0225c5b8256e'}
def previous():
    # Publish the relevant rows only. If the larger legacy export is available, require exact agreement.
    p=Path('ianapera.csv')
    if p.exists():put('-2017.csv',p.read_bytes())
    rows=[]
    for label,k in [('review','inclusion-review'),('register','inclusion-chemistry')]:
        if (root/('Vugg-'+k+'.csv')).exists():
            table(label,[v for v in ref(k)if v['source']=='Ianapera'])
        rows.append(read(label))
    review,=rows[0]
    b=(root/'Vugg-Vohy-2017.csv').read_bytes()
    assert review['input_sha256']=='ianapera.csv '+sha(b)
    assert len(rows[1])==100 and all(v['source']=='Ianapera'for v in rows[1])
    return review,b,rows[1]
def sources():
    import fitz
    files=[];docs={};pages=[]
    for k,h in local.items():
        f=(d.parent/'bary57' if k=='toulouse.pdf'else d)/k
        b=f.read_bytes()
        assert sha(b)==h,k
        files.append(dict(key=k,url=f.with_suffix(f.suffix+'.url').read_text('utf8').strip(),bytes=len(b),sha256=h))
    registry={v['file']:v for v in ref('regional-sources')}
    cat=json.loads((d/'catalog.json').read_bytes())
    for k,path in [('Africa_GIS.gdb.zip',Path('Africa_GIS.gdb.zip')),('afdb22.json',d/'catalog.json'),('ne-units.zip',Path('ne-units.zip'))]:
        a=registry[k];b=path.read_bytes()
        assert sha(b)==a['sha256']
        if k=='Africa_GIS.gdb.zip':
            info,=[t for t in cat['files']if t['name']==k]
            assert info['size']==len(b) and info['checksum']['value']==hashlib.md5(b).hexdigest()
        files.append(dict(key=k,url=a['input_or_query'],bytes=len(b),sha256=sha(b)))
    v,b,_=previous()
    files.append(dict(key='ianapera.csv',url=v['input_urls'],bytes=len(b),sha256=sha(b)))
    for k,nums in {'ofre':[1,2,*range(143,215)],'moz':[1,11,15,17,18,77],'pebane':[1,10,24,43,66],
        'toulouse':[1,137,138,140,141,146,147,148,149,185,186,187,188,189,190,191,192,193,194]}.items():
        m=docs[k]=fitz.open((d.parent/'bary57'if k=='toulouse'else d)/(k+'.pdf'))
        for n in nums:
            p=m[n-1]
            pages.append(dict(key=k+'-'+str(n),pdf=k+'.pdf',page=n,text_sha256=sha(norm(p.get_text()).encode()),
                   gray72_sha256=sha(p.get_pixmap(colorspace=fitz.csGRAY,alpha=False).samples)))
    table('sources',files);table('pages',pages)
    return docs
def clean(v):
    return ''if v is None else norm(str(v))
@lru_cache(maxsize=1)
def codebook():
    world=ref('country-coverage')
    labels={v[k]:v['code']for v in world for k in ('name','source_label')if v[k]}
    labels.update({'Côte D’Ivoire':'CI',"Côte d'\x92Ivoire":'CI',"Côte d'Ivoire":'CI','Swaziland':'SZ',
       'The Gambia':'GM','Gambia':'GM','Gambia, The':'GM','Korean Peninsula':'XX','Reunion':'RE','Burma':'MM',
       'Turkey':'TR','Congo (Kinshasa)':'CD','Congo (Brazzaville)':'CG','Western Sahara':'EH'})
    return labels
def record(k,edition,country,name,y,x,commodity):
    return dict(key=k,edition=edition,source_country=country,code=codebook()[country],
                name=clean(name),lat=y,lon=x,commodity=clean(commodity))
def readings(m):
    import fitz
    def words(p):
        return [(round(v.x0,2),round(v.y0,2),w)for x,y,a,b,w,*_ in p.get_text('words')
              for v in [fitz.Rect(x,y,a,b)*p.rotation_matrix] if 94<v.y0<576]
    out=[];evidence=[]
    for n in range(143,179):
        z,w=words(m[n-1]),words(m[n+35])
        anchors=sorted(y for x,y,t in z if 280<x<282 and re.fullmatch(r'-?\d+[.]\d+',t))
        assert len(anchors)==sum(54<x<56 for x,y,t in z)==sum(54<x<56 for x,y,t in w)
        for j,(a,b)in enumerate(zip(anchors,anchors[1:]+[577]),1):
            def get(words,x0,x1):
                return ' '.join(t for x,y,t in words if x0<=x<x1 and a-1<y<b-1)
            c,h,lat,lon,co,ty=[get(z,x,y)for x,y in zip([0,121,279,327,376,469],[121,279,327,376,469,900])]
            assert h==get(w,121,279)and c==get(w,0,121)
            if c.startswith('Central African Republic'):
                h=c.removeprefix('Central African Republic')+' '+h
                c='Central African Republic'
            assert all([c,h,co,ty])and abs(float(lat))<90 and abs(float(lon))<180
            k='E'+str(len(out)+1).zfill(4)
            out.append(record(k,'Table 2',c,h,lat,lon,co))
            cite=get(w,279,900)
            evidence.append(dict(key=k,page=n,row=j,y_pt=a,kind=ty,reference_page=n+36,
                      citation_words=len(cite.split()),citation_sha256=sha(cite.encode())if cite else ''))
    assert len(out)==1084
    table('paper',evidence)
    return out
def traverse():
    import pyogrio,shapely as sh
    z=d/'data-asia.zip'
    prefix='of2005-1294c/of2005-1294c'
    info,ids,wkb,cols=pyogrio.raw.read('/vsizip/'+z.resolve().as_posix()+'/'+prefix+'.shp',return_fids=True)
    assert info['crs']=='EPSG:4326'and len(ids)==467
    with zipfile.ZipFile(z)as archive:
        db,sp,sx=[archive.read(prefix+'.'+ext)for ext in ('dbf','shp','shx')]
    count,head,width=struct.unpack_from('<IHH',db,4)
    assert count==len(ids)
    out=[];proof=[]
    for i,p,fields in zip(ids,sh.from_wkb(wkb),zip(*cols)):
        i=int(i)
        name,c,y,x,co,ty,cite=fields
        k='C'+str(i+1).zfill(3)
        offset,size=struct.unpack_from('>II',sx,100+i*8)
        chunk=sp[2*offset:2*(offset+size)+8]
        assert struct.unpack_from('>II',chunk)==(i+1,size)
        assert struct.unpack_from('<Idd',chunk,8)==(1,x,y)==(1,p.x,p.y)
        raw=db[head+i*width:head+(i+1)*width]
        assert raw[0]==32
        start=1
        for j,v in enumerate(fields):
            length=db[32+j*32+16];unit=raw[start:start+length].decode('latin1').strip();start+=length
            assert (float(unit)==v if j in (2,3) else unit==str(v or '')), (i,j,v,unit)
        assert start==width
        out.append(record(k,'Asia Pacific',c,name,y,x,co))
        proof.append(dict(key=k,row=i+1,kind=ty,citation=clean(cite),dbf_offset=head+i*width,shape_offset=2*offset,
                   row_sha256=sha(raw),point_sha256=sha(chunk)))
    table('asia',proof)
    return out

def africa():
    import pyogrio,shapely as sh,pyproj
    from lxml import etree
    g=pyproj.Geod(ellps='WGS84')
    path='/vsizip/'+Path('Africa_GIS.gdb.zip').resolve().as_posix()+'/Africa_GIS.gdb'
    mirror=json.loads((d/'deposits.json').read_bytes())['features']
    assert len(mirror)==1190
    def layer(name):
        meta,ids,geom,cols=pyogrio.raw.read(path,layer='AFR_'+name,return_fids=True)
        assert meta['crs']=='EPSG:4326'
        for i,p,v in zip(ids,sh.from_wkb(geom),zip(*cols)):
            yield int(i),p,dict(zip(meta['fields'],v))
    areas={v['DsgAttr02']:p for _,p,v in layer('Political_ADM0_Boundaries')}
    assert len(areas)==56
    _,_,_,cols=pyogrio.raw.read(path,sql="select Name, Definition from GDB_Items where Name like 'AFR_Mineral_%'")
    defs=dict(zip(*cols));aliases=[]
    out=[];extra=[]
    for name in ('Mineral_Deposits','Mineral_Exploration'):
        dep=name=='Mineral_Deposits'
        key='AFR_'+name
        tree=etree.fromstring(defs[key].encode())
        for item in tree.iter():
            field=item.findtext('Name')
            if field and item.findtext('AliasName'):
                aliases.append(dict(key=key+'-'+field,layer=key,field=field,label=item.findtext('AliasName')))
        for i,p,r in layer(name):
            k=r['FeatureUID']
            assert re.fullmatch('[A-Z]{2}'+('d'if dep else'x')+r'\d{3}',k)
            x,y=float(r['Longitude']),float(r['Latitude'])
            if dep:
                t=mirror[i-1]
                assert dict(OBJECTID=i,**r)==t['attributes']
                assert [p.x,p.y]==[t['geometry'][q]for q in ['x','y']]
            raw={q:val.item()if hasattr(val,'item')else val for q,val in r.items()}
            point_diff=g.inv(x,y,p.x,p.y)[2]
            matches=' '.join(code for code,shape in areas.items()if shape.contains(p))
            slots=[clean(r[f'DsgAttr{j:02}'])for j in range(1,9)]
            row=record(k,'Deposit'if dep else'Project',r['Country'],r['FeatureNam'],p.y,p.x,' · '.join(v for v in slots if v))
            assert (row['code']!=k[:2])==(k in ('DZd034','CDd046')),k
            out.append(row)
            extra.append(dict(key=k,objectid=i,division=r['ADM1'],alt=clean(r['NameVar']),label=r['Label1'],
                 source=r['InfSource1'],kind=clean(r['DsgAttr09'])if dep else'',id=clean(r['DsgAttr10']if dep else r['DsgAttr12']),
                 status=clean(r.get('LocOpStat')),active=clean(r.get('DsgAttr11')),location=clean(r.get('MemoLoc')),
                 owner=clean(r.get('OwnerName')),role=''if dep else clean(r['DsgAttr09']),share=''if dep else clean(r['DsgAttr10']),
                 field_lat=y,field_lon=x,difference_m=round(point_diff,3),polygon=matches,
                 **{'commodity_'+str(j):s for j,s in enumerate(slots,1)},
                 row_sha256=sha(json.dumps(raw,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())))
    assert len(out)==2283 and any(v['label']=='Project Active' for v in aliases)
    table('fields',aliases);table('africa',extra)
    return out
def distance(x,y):
    from pyproj import Geod
    return earth().inv(float(x['lon']),float(x['lat']),float(y['lon']),float(y['lat']))[2]
@lru_cache(maxsize=1)
def earth():
    from pyproj import Geod
    return Geod(ellps='WGS84')
def crosswalk(a):
    slug=lambda s:re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()))
    data={v['key']:v for v in read('africa')}
    paper=[r for r in a if r['edition']=='Table 2']
    pairs=[]
    for v in a:
        if v['edition']!='Deposit':continue
        meta=data[v['key']]
        n=int(meta['id'] or 0)-2085
        if 'OFR'not in meta['source'] or not 0<=n<len(paper):continue
        candidate=paper[n]
        u,w=slug(candidate['name']),slug(v['name'])
        match='Same'if u==w else'Prefix'if u.startswith(w)or w.startswith(u)else'Different'
        # The offset is empirical. A row comparison never assigns a shared operating identity.
        def f(z):return float(z['lon'])
        flip=dict(candidate,lon=-f(candidate))
        shift=distance(v,candidate)
        pairs.append(dict(key=v['key'],paper=candidate['key'],mrdata=meta['id'],comparison=match,
                     m=f'{shift:.2f}',country_change=int(candidate['code']!=v['code']),
                     longitude_reversal=int(shift>1000 and distance(v,flip)<100)))
    assert len(pairs)==len(set(p['paper']for p in pairs))==943
    table('pairs',pairs)
def locate(sites):
    import yearbook
    world=ref('country-coverage')
    labels={r['code']:r['source_label']for r in world}
    data={v['key']:v for v in read('africa')}
    checks=[[float(v['lon']),float(v['lat']),v['name'],labels.get(v['code'],''),'','','',v['key']]for v in sites]
    _,errors,details=yearbook.spatial(checks,world)
    table('borders',details)
    unlisted={v['id']for v in details if v['reason']=='unlisted unit'}
    for v in sites:
        k=v['key'];t=data.get(k)
        v['hold']=''
        v['warning']=''
        if t:
            if k[:2]!=v['code']:v['warning']='ID prefix disagrees with country. Both polygon checks support the country field.'
            if t['polygon']!=v['code']:v['hold']='Outside the named country in the source boundary layer'
            if float(t['difference_m'])>100:v['hold']='Geometry and decimal fields differ by over 100 m'
        if k in errors:
            v['hold']='No single interior match in Natural Earth'if not errors[k]else 'Point falls in '+errors[k]+' on the comparison map'
        if k in unlisted:v['hold']='Natural Earth map unit lacks a matching country code'
        if v['code']=='XX':v['hold']='Regional label only, no country assigned'
        v['site']='' if v['hold']else 'VOH-'+k
    table('sites',sites)
def proximity(rows):
    from scipy.spatial import cKDTree
    import numpy as np
    def coords(points):
        x,y=np.radians(np.array(points,dtype=float).T)
        return np.stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)],axis=1)
    sites=[v for v in read('sites')if v['site']]
    tree=cKDTree(coords([r[:2]for r in rows]))
    out=[]
    for t,indices in zip(sites,tree.query_ball_point(coords([(v['lon'],v['lat'])for v in sites]),1001/6300000)):
        hits=[]
        for i in indices:
            r=rows[i]
            dist=earth().inv(float(t['lon']),float(t['lat']),r[0],r[1])[2]
            if dist<=1000:hits.append(dict(source=t['key'],record=r[7],name=r[2],m=round(dist,2)))
        out.extend(sorted(hits,key=lambda v:(v['m'],v['record'])))
    table('near',out)
def countries():
    sites=read('sites')
    data={v['key']:v for v in read('africa')}
    hits={v['source']for v in read('near')}
    changes={v['key']for v in read('pairs')if float(v['m'])>1000}
    out=[]
    for t in ref('country-coverage')+[dict(code='XX',name='Korean Peninsula · regional label',public_records='',unplaced_ids='')]:
        k=t['code'];a=[v for v in sites if v['code']==k]
        if not a:continue
        count=Counter(v['edition']for v in a)
        out.append(dict(key=k,name=t['name'],existing=t['public_records'],unplaced=t['unplaced_ids'],
            deposits=count['Deposit'],projects=count['Project'],historical=count['Table 2'],asia=count['Asia Pacific'],
            production=sum(data.get(v['key'],{}).get('status')=='Production' for v in a),
            mapped=sum(bool(v['site'])for v in a),held=sum(bool(v['hold'])for v in a),
            moved=sum(v['key']in changes for v in a),near=sum(v['key']in hits for v in a),
            no_core_near=sum(bool(v['site'])and v['key']not in hits for v in a)))
    assert sum(v['held']+v['mapped']for v in out)==3834
    table('countries',out)
def census(m):
    text=lambda n:norm(m[n-1].get_text())
    assert '583 inactivos'in text(11) and '1 577 585 2 162'in text(17)
    assert 'Argila 18,8 297'in text(17) and '483 147 14 295 382 246 8 1 577'in text(18)
    a,b=text(17),text(18)
    rows=[]
    for j,region in enumerate('Niassa|Cabo Delgado|Nampula|Zambézia|Tete|Manica|Sofala|Inhambane|Gaza|Maputo'.split('|')):
        def nums(section,n):
            match=re.search(re.escape(region)+r' ((?:(?:\d+|-)(?: |$)){'+str(n)+'})',section)
            return match[1].split()
        x=nums(a.split('2 162 Niassa')[-1]if j else a,3)
        y=nums(b.split('1 577 ',1)[-1],8)
        z=nums(b.split('240 243 483 ')[-1],3)if j<7 else ['','','']
        assert sum(int(q)for q in x[:2])==int(x[2])
        assert sum(int(q)for q in y[:-1]if q!='-')==int(x[0])==int(y[7])
        if j<7:assert int(z[0])+int(z[1])==int(z[2])==int(y[0])
        rows.append(dict(key='P'+str(j+1),province=region,active=x[0],inactive=x[1],total=x[2],
            gold=y[0],gems=y[1],tantalite=y[2],clay=y[3],stone=y[4],sand=y[5],coal=y[6],primary=z[0],secondary=z[1]))
    assert [sum(int(t[k])for t in rows if t[k]not in ('-',''))for k in
           'active inactive total gold gems tantalite clay stone sand coal primary secondary'.split()]==[1577,585,2162,483,147,14,297,382,246,8,240,243]
    table('census',rows)
def gas(m):
    words=[(x,y,w) for x,y,_,_,w,*_ in m[192].get_text('words')]
    marks=[(round(y,2),w)for x,y,w in words if 161<x<201 and 87<y<686 and re.fullmatch(r'\d+\*?',w)]
    assert len(marks)==38
    _,b,evidence=previous()
    series=list(csv.DictReader(b.decode('utf-8-sig').splitlines()))
    article={(v['sample'],v['number']):v for v in series}
    labels=['CO2','CH4','N2','H2S']
    for v in series:
        for element in labels:
            cell,=[s for s in evidence if s['locator']=='Table 5 · '+v['spectrum'] and s['analyte']==element]
            assert cell['reported_text']==v[element]
    def canonical(t):
        if t=='non detecte':return 'nd'
        if t=='0,0':return '0'
        return t.replace(',','.')
    out=[];cells=[]
    for j,(y,num)in enumerate(marks):
        def get(lo,hi):
            return ' '.join(w for x,v,w in words if lo<=x<hi and abs(y-v)<2.8)
        sample='EQ9'if j<23 else'S2'
        if j in (0,13,23):assert sample in get(30,150)
        a=article.get((sample,num),{})
        key=sample+'-'+num.rstrip('*')
        out.append(dict(key=key,sample=sample,number=num,face=(1 if j<13 else 2)if sample=='EQ9'else'',
            y_pt=y,spectrum=a.get('spectrum',''),host_note='Quartz in 2009 sample list, emerald in 2017 prose'if sample=='EQ9'else
            'Emerald in 2017. Sample host unlabelled in thesis table.'))
        for elem,lo,hi in zip(labels,[223,300,380,440],[300,380,440,530]):
            val=get(lo,hi);later=a.get(elem,'')
            state='No paired row'if not a else 'Blank in thesis'if not val else 'Agree'if canonical(val)==later else 'Different'
            cells.append(dict(key=key+'-'+elem,reading=key,analyte=elem,unit='mol%',thesis=val,paper=later,comparison=state))
    assert len({v['key']for v in out})==38 and sum(bool(t['spectrum'])for t in out)==22
    table('gas',out);table('cells',cells)
def events():
    return [dict(key='G'+str(j+1),page=p,earlier=a,later=b,texture=c,limit=h)for j,(p,a,b,c,h)in enumerate([
      (146,'Mafic or ultramafic rock','Phlogopite vein','Distal veins cut these rocks.','Contact-hosted pockets alone cannot establish the sequence.'),
      (146,'Tschermakite','Mg-hornblende and phlogopite','Incipient replacement in distal alteration halos.','Mutual order between the two products remains unknown.'),
      (146,'Plagioclase','Scapolite','The same halos show replacement of plagioclase.','SO₄ in scapolite is a solid composition.'),
      (146,'Mafic amphibolite','Quartz-tourmalinite vein','Hydrothermal veins cut the amphibolite.','The field description does not locate each analysed cavity.'),
      (146,'Colourless beryl core','Green emerald rim','Overgrowth on a beryl core in the zoned crystals.','This does not describe every emerald type.'),
      (191,'Phenakite','Quartz overgrowth','Quartz rims some phenakites containing chromite lamellae.','The same paragraph also describes quartz inside phenakite. No single quartz age is implied.')])]

def sissingue(original):
    """Supplemental location check. The model rectangle is not a licence polygon."""
    url='https://perseusmining.com/wp-content/uploads/2021/09/20150925_Sissingue_NI43-101.pdf'
    h='240c8134bf36b6a5b4c89af85d98aa1d270009bdc75d319e7d8f65bfdb968cac'
    t,=[v for v in read('sites')if v['key']=='CIx018']
    assert t['hold']and not t['site']
    if original:
        import fitz,pyproj
        f=d/'siss.pdf'
        assert sha(f.read_bytes())==h
        doc=fitz.open(f)
        def text(n):return norm(doc[n-1].get_text())
        assert '29 May 2015'in text(1) and '1,141,666N and 804,166E'in text(55)
        assert 'WGS84 (Zone 29 North)'in text(93) and 'WGS84 UTM 29N'in text(395)
        assert '1,154,460 mN and 1,154,580 mN'in text(341)
        assert 'Origin 805847 1152819 0 Limit 807547 1155849 400'in text(382)
        x,y=pyproj.Transformer.from_crs(4326,32629,always_xy=True).transform(float(t['lon']),float(t['lat']))
        assert round(x,2)==808424.89 and round(y,2)==1154530.62
    evidence=dict(key=t['key'],url=url,source_sha256=h,reference='1893-000-GEREP-0002 Rev C, 29 May 2015',
        project_pdf=55,grid_pdf='93, 395',infill_pdf=341,model_pdf=382,locator='Draft October 2014, Table 11.1',
        crs='EPSG:32629',source_lat=t['lat'],source_lon=t['lon'],easting_m='808424.89',northing_m='1154530.62',
        west_m=805847,south_m=1152819,east_m=807547,north_m=1155849,
        infill_south_m=1154460,infill_north_m=1154580,east_of_model_m='877.89',
        decision='Hold. Resource block model limits do not define the project or border.')
    assert float(evidence['easting_m'])-evidence['east_m']>0
    assert round(float(evidence['easting_m'])-evidence['east_m'],2)==float(evidence['east_of_model_m'])
    assert evidence['south_m']<evidence['infill_south_m']<float(evidence['northing_m'])<evidence['infill_north_m']<evidence['north_m']
    table('sissingue',[evidence])
def build(original,records=None):
    if original:
        docs=sources()
        s=readings(docs['ofre'])+traverse()+africa()
        crosswalk(s)
        locate(s)
        census(docs['moz'])
        gas(docs['toulouse'])
        import kian
        proximity(kian.core()if records is None else records)
    sissingue(original)
    _,transcription,chemistry=previous()
    assert sha(transcription)==next(t['sha256']for t in read('sources')if t['key']=='ianapera.csv')
    assert all(any(v['locator']=='Table 5 · '+t['spectrum'] and v['analyte']==a and v['reported_text']==t[a]
                   for v in chemistry)for t in read('2017')for a in ['CO2','CH4','N2','H2S'])
    countries()
    table('growth',events())
    out={k:read(k)for k in 'sites near borders paper africa fields asia sources pages pairs countries gas cells census growth'.split()}
    for k,v in out.items():
        if k not in ('near','borders'):assert len({t['key']for t in v})==len(v),k
    sites={r['key']:r for r in out['sites']}
    assert set(sites)=={v['key']for k in ['paper','africa','asia']for v in out[k]}
    assert all(bool(v['hold'])!=bool(v['site']) for v in sites.values())
    assert all(sites[v['source']]['site']and float(v['m'])<=1000 for v in out['near'])
    assert len(sites)==3834 and sum(bool(t['site'])for t in sites.values())==3701
    assert sum(bool(t['warning'])for t in sites.values())==2
    assert len(out['near'])==3054 and len({t['source']for t in out['near']})==1781
    assert len(out['pairs'])==943 and sum(t['status']=='Production'for t in out['africa'])==3
    assert Counter(v['comparison']for v in out['cells'])=={'Agree':83,'Blank in thesis':5,'No paired row':64}
    assert [t['key']for t in out['cells']if not t['thesis']]==[t['key']+'-N2'for t in out['gas']if t['sample']=='S2']
    for v in out.values():
        for t in v:
            for field in list(t):
                if field.endswith('_sha256'):del t[field]
    put('.json',(pack(out)+'\n').encode())
    print({k:len(v)for k,v in out.items()})
def second():
    """Independently check reading order in Poppler's page layouts."""
    import subprocess
    def lines(path,a,b):
        t=subprocess.check_output(['pdftotext','-q','-layout','-f',str(a),'-l',str(b),'-enc','UTF-8',str(path),'-'])
        return [norm(line)for line in t.decode().splitlines()if line.strip()]
    rows=lines(d.parent/'bary57/toulouse.pdf',193,193)[1:39]
    for t,r in zip(read('gas'),rows,strict=True):
        a=norm(' '.join([t['number']]+[v['thesis']for v in read('cells')if v['reading']==t['key']]))
        assert r.endswith(' '+a),(a,r)
    pairs=lines(d/'ofre.pdf',143,178)
    found=re.findall(r'(-?\d+[.]\d+)\s+(-?\d+[.]\d+)','\n'.join(pairs))
    assert found==[(v['lat'],v['lon'])for v in read('sites')if v['edition']=='Table 2'],len(found)
    print('Poppler verified 38 thesis rows and 1,084 printed coordinate pairs')
def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['vohy_audits']=={f.name:sha(f.read_bytes())for f in root.glob('Vugg-Vohy*')if f.suffix in ('.csv','.json')}
    assert all(t['record']in rows for t in read('near'))
if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second()

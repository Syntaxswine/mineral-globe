"""Estonia. Never equate a permit, a reported extraction and a plan sheet."""
from collections import defaultdict, Counter
from pathlib import Path
from hashlib import sha256
import json,re,subprocess,tempfile
import pyproj,pyogrio,shapely as sh
from shapely.geometry import shape,Point
from inventory_inputs import INPUTS

P=Path('literature/eesti')
CREDIT='Eesti Geoloogiateenistus · Aktiivne mäeeraldis · 25 Dec 2026 · CC BY 4.0 · reprojected and linked'
def url(file):
    return INPUTS[(P/file).as_posix()]
def book(year):
    return 'balance%02d.pdf'%(year-2000)
def digest(data):
    return sha256(data).hexdigest()
def debit(r):
    return any(r[t].startswith('-') and r[t]!='-0,0' for t in 'TR')
def material(code):
    return {'01':'Oil shale','02':'Peat','03':'Lake mud','04':'Marine mud','08':'Limestone',
        '09':'Dolostone','11':'Clay','12':'Gravel' if code in ('1205','1206') else 'Sand'}[code[:2]]



def tokens(path):
    obj=defaultdict(list)
    for l in subprocess.check_output(['pdftotext','-tsv',str(path),'-']).decode().splitlines():
        if not l.startswith('5\t'):continue
        f=l.split('\t')
        obj[int(f[1])].append((float(f[6]),float(f[7]),float(f[8]),f[-1]))
    return obj

def accounts(pages,year):
    rows=[]
    for page,items in pages.items():
        page=int(page)
        body=[(x,y,w,t) for x,y,w,t in items if (164 if page==1 else 103)<=y<576]
        def text(y,left,right):
            return ' '.join(t for x,v,_,t in sorted(body) if left<=x<right and abs(v-y)<=2.6)
        anchors=[]
        for x,y,w,t in body:
            if t=='ühik:' or (210<x<218 and t in ('T','R')) or x<38:anchors.append((y,x,t))
        for y,x,t in sorted(anchors):
            if t=='ühik:':
                unit=text(y,220,248)
                continue
            if x<38:
                if 'ühik:' in text(y,190,220):material=text(y,27,190)
                elif x<33:pass
                elif not any(z=='T' and 210<u<218 and abs(v-y)<2 for v,u,z in anchors):
                    rows[-1]['label']+=' '+text(y,30,167)
                continue
            amount=text(y,340,395).replace(' ','')
            assert re.fullmatch(r'-?\d+,\d|',amount)
            if t=='T':
                label=text(y,29,167)
                indent=min([u for u,v,_,_ in body if u<42 and abs(v-y)<2]or[0])
                rows.append(dict(year=year,page=page,top=round(y,1),indent=round(indent,1),label=label,material=material,
                    unit=unit,code=text(y,167,194),T=amount,R=None,card=text(y,740,799) if year<2008 else text(y,709,740),
                    area=text(y,740,799).replace(',','') if year>=2008 else ''))
            else:
                assert rows[-1]['R']==None,(page,y,rows[-1])
                rows[-1].update(R=amount,Rpage=page,Rtop=round(y,1))
    # Keep both T and R, even when they fall on separate pages.
    # Check every printed decimal end at the right edge of kaevandatud.
    ends=Counter((int(p),s) for p,items in pages.items() for x,y,w,s in items
        if ',' in s and 340<x<395 and round(x+w)==(393 if year<=2007 else 388))
    cells=Counter((r['page' if t=='T' else 'Rpage'],r[t]) for r in rows for t in 'TR' if r[t])
    assert sum(ends.values())==sum(cells.values())
    for (page,s),n in cells.items():
        assert sum(v for (p,f),v in ends.items() if p==page and s.endswith(f))>=n
    return rows

def key(x):
    return ''.join(x.lower().split())
def norm(x):
    return ' '.join(x.lower().split())
def match(r,index):
    label=r['label']
    name,org=label.rsplit(' - ',1)
    printed=org.rsplit(', ',1)[-1] if r['year']>2007 else ''
    codes=re.split('[()]',printed)
    candidates={key(c) for c in codes if key(c) in index}
    id=next(iter(candidates)) if len(candidates)==1 else ''
    a=index.get(id)
    status=('No permit column' if not printed else 'Permit absent' if not candidates else
       'Several permits' if not id else 'Different name' if norm(name)!=norm(a['maeeraldise_nimetus']) else
       'Before current start' if r['year']<int(a['loa_algus'][:4]) else 'Linked')
    return name,printed,id,status


def inventory():
    read=lambda file:json.loads((P/file).read_bytes())
    active,wgs=read('active.json'),read('wgs.json')
    for d,epsg in [(active,3301),(wgs,4326)]:
        assert d['crs']['properties']['name'].endswith('::'+str(epsg))
        assert d['numberMatched']==d['numberReturned']==len(d['features'])==915
    assert 'numberMatched="915"' in (P/'count.xml').read_text(encoding='utf8')
    index={i['id']:i for i in wgs['features']}
    grid=pyproj.Transformer.from_crs(4326,3301,always_xy=True)
    shapes={}
    out={}
    for f in active['features']:
        b=index.pop(f['id'])
        a=f['properties']
        assert b['properties']==a and a['staatus']=='kehtiv' and a['maeeraldise_olek']=='aktiivne'
        assert f['id']=='aktiivne_maeeraldis.'+a['maeeraldise_id']
        assert a['eksportimise_aeg'][:10]=='2026-12-25'
        geom=shape(f['geometry'])
        back=sh.transform(shape(b['geometry']),grid.transform,interleaved=False)
        delta=geom.hausdorff_distance(back)
        assert geom.is_valid and delta<.005
        # Keep the display point away from narrow boundaries and holes.
        q=sh.maximum_inscribed_circle(max(geom.geoms,key=lambda t:t.area),tolerance=1).coords[0]
        x,y=map(lambda t:round(t,2),q)
        lon,lat=map(lambda t:round(t,6),grid.transform(x,y,direction='INVERSE'))
        v=Point(grid.transform(lon,lat))
        assert 21<lon<29 and 57<lat<60 and geom.contains(v) and back.contains(v)
        k=key(a['loa_nr'])
        assert k not in out
        id='EGT-'+a['maeeraldise_id']
        shapes[id]=geom
        out[k]=dict(id=id,maeeraldise_nimetus=a['maeeraldise_nimetus'],permit=a['loa_nr'],code=a['maeeraldise_kood'],
            loa_algus=a['loa_algus'][:10],end=a['loa_lopp'][:10],date_conflict='yes' if a['loa_lopp'][:10]<'2026-12-25' else '',
            primary=a['pohimaavara'],other=a['kaasnev_maavara'],sea=a['meres'] or '',underground=a['maaalune'] or '',
            x=x,y=y,lon=lon,lat=lat,margin_m=round(v.distance(geom.boundary),2),parts=len(geom.geoms),
            listed_ha=a['pindala_ha'],computed_ha=round(geom.area/10000,4),check_m=round(delta,6),
            query=url('active.json'),credit=CREDIT)
    assert not index
    return out,shapes,grid

def annual(index):
    entries=[]
    summaries=[]
    for year in range(2006,2025):
        path=P/book(year)
        rows=accounts(tokens(path),year)
        # County and deposit aggregates are not individual extraction records.
        totals={r['material']:r for r in rows if not r['code']}
        assert len(totals)==len({r['material']for r in rows})
        sums=Counter()
        for r in rows:
            if r['indent']!=35.5:continue
            assert r['code'] and ' - ' in r['label']
            name,printed,k,status=match(r,index)
            a=index.get(k)
            if status=='Linked':assert year<=int(a['end'][:4])
            for t in 'TR':sums[r['material'],t]+=int((r[t]or'0').replace(',',''))
            entry=dict(row=len(entries)+1,year=year,name=name,printed_permit=printed,
                register_id=a['id'] if a else '',decision=status,product=material(r['code']),
                category=r['material'],use_code=r['code'],unit=r['unit'],T=r['T'],R=r['R'],
                card=r['card'],area_ha=r['area'],page=r['page'],top_pt=r['top'],Rpage=r['Rpage'],Rtop_pt=r['Rtop'],
                source=url(path.name)+'#page='+str(r['page']))
            entries.append(entry)
        for name,r in totals.items():
            for t in 'TR':
                total=int((r[t] or '0').replace(',',''))
                subtotal=sums[name,t]
                summaries.append(dict(year=year,category=name,series=t,unit=r['unit'],printed=r[t],
                    sum_of_entries=subtotal/10,difference=(subtotal-total)/10,
                    page=r['page' if t=='T' else 'Rpage'],top_pt=r['top' if t=='T' else 'Rtop'],
                    source=url(path.name)))
    return entries,summaries

def historical(index,shapes):
    archive=P/'underground.7z'
    def member(s):
        return subprocess.check_output(['tar','-xOf',str(archive),s])
    scales=[
        ('1000 and 2000','Entire mine in the plan inventory.'),
        ('1000','Two central sheets and eastern coverage missing.'),
        ('2000 and 5000','Western area missing.'),
        ('1000','Entire mine in the plan inventory.'),
        ('1000','Entire mine in the plan inventory.'),
        ('1000','One northern sheet missing. VKG archive, p. 5.'),
        ('1000','Later extraction beyond the plan period missing.'),
        ('1000','Unmined central urban area. Gap in unmined northeast.'),
        ('1000','Five to seven central sheets and subsequent extraction missing.'),
        ('1000 and 500','Full coverage reported. Unmined ground at the former power station.'),
        ('2000','Entire mine in the plan inventory.'),
        ('1000','One southern sheet missing. Two northern gaps and far north uncovered.'),
        ('2000','Entire mine in the plan inventory.')]
    pdf=member('*.pdf')
    pages=subprocess.check_output(['pdftotext','-layout','-','-'],input=pdf).decode().split('\f')
    plans=[]
    for line in pages[8].splitlines():
        r=re.fullmatch(r'\s*(\d+)\s+(.+?)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*',line)
        if not r:continue
        j,name,hi,avg,lo=r.groups()
        assert int(j)==len(plans)+1
        scale,coverage=scales[int(j)-1]
        plans.append(dict(number=j,name=name,scale_denominators=scale,coverage=coverage,max_m=hi,mean_m=avg,min_m=lo,
            locator='TTÜ 2015 · Table 1 pp. 7–8 and Table 3 p. 9',pdf_sha256=digest(pdf),archive=url(archive.name)))
    assert len(plans)==13
    # These are mining influence classes and shafts, without named mine IDs.
    # Keep the geometric comparison on the historical side of the crosswalk.
    evidence=[]
    with tempfile.TemporaryDirectory() as td:
        for layer in ('PK_altkaevandatud','PK_surfid'):
            for ext in ('.dbf','.shp','.shx','.prj','.cpg'):
                (Path(td)/(layer+ext)).write_bytes(member(layer+ext))
            meta,_,geometry,cols=pyogrio.raw.read(Path(td)/(layer+'.shp'))
            assert pyproj.CRS(meta['crs']).to_2d().to_epsg()==3301
            attrs=dict(zip(meta['fields'],cols))
            g=sh.from_wkb(geometry)
            assert len(g)==(4458 if layer.endswith('tud') else 1299)
            tree=sh.STRtree(g)
            for a in index.values():
                if a['primary']!='põlevkivi':continue
                q=shapes[a['id']]
                ix=tree.query(q,predicate='intersects')
                for i in sorted(ix):
                    if layer=='PK_surfid':
                        if not q.contains(g[i]):continue
                        area=''
                    else:
                        common=sh.make_valid(g[i]).intersection(q).area
                        if common<1:continue
                        area=round(common,2)
                    evidence.append(dict(id=a['id'],layer=layer,objectid=int(attrs['OBJECTID'][i]),
                        kind=attrs['Tyyp'][i],overlap_m2=area,source=url(archive.name)))
    return plans,evidence

def kalana(shapes,grid):
    page=(P/'kalana.html').read_text(encoding='utf8')
    assert all(v in page for v in ('Otisaare','Kalana','58.719925','26.031804'))
    pt=Point(grid.transform(26.031804,58.719925))
    assert [k for k,g in shapes.items() if g.contains(pt)]==['EGT-17565']
    thesis='https://dspace.ut.ee/bitstreams/e5fad948-75f3-44c9-8255-c236f6236151/download#page='
    doc='Mikk Gaškov, University of Tartu, 2017 · Kalana · online reading, no local PDF'
    rows=[]
    def add(page,item,host,part,procedure,low,high,unit,limit):
        rows.append(dict(number=len(rows)+1,host=host,population=part,quantity=item,method=procedure,
            low=low,high=high,unit=unit,boundary=limit,pdf_page=page,source=thesis+str(page),
            study=doc,locality=url('kalana.html')))
    calc='KL09 · vein calcite'
    wall='First generation · vein margins'
    core='Central aggregates · second generation'
    pooled='Two-phase inclusions · generations pooled'
    c='Calcite'
    z='Sphalerite'
    add(17,'Homogenization',c,calc,'Heating',183,201,'°C','Few usable inclusions in one sample. Most calcite inclusions were too small, secondary or deformed.')
    add(17,'Eutectic',c,calc,'Freezing',-21.2,-21.2,'°C','Author infers H₂O–NaCl. Not a dissolved Na measurement.')
    add(17,'Last ice melting',c,calc,'Freezing and warming',-2,-1.1,'°C','Sorted endpoints. Individual pairs unavailable.')
    add(17,'Salinity',c,calc,'Ice melting · Bodnar 1993',2,3.5,'wt% NaCl eq','Derived from the phase change. A different basis from CaCl₂ equivalent.')
    for part,lo,hi in [(wall,192,200),(core,60,85),(core,90,120)]:
        add(18,'Homogenization',z,part,'Heating · Fig. 5',lo,hi,'°C','Uncorrected for pressure. The two centre clusters do not establish two ordered episodes.')
    add(19,'Mean first melting',z,pooled,'Sequential heating and freezing',-64.3,-64.3,'°C','Hydrohalite transition not observed. CaCl₂ dominance is inferred.')
    add(19,'Last melting',z,pooled,'Sequential heating and freezing',-37.2,-33.7,'°C','Sorted endpoints. Do not pair with individual temperatures.')
    add(19,'Salinity',z,pooled,'Melting · Oakes et al. 1990',24.3,27.9,'wt% CaCl₂ eq','No clear temperature trend. Cannot allocate this range by generation.')
    add(19,'Salinity',z,pooled,'Raman O–H band · Mernagh and Wilde 1989',13,25,'wt% NaCl eq','Different proxy and reference salt. No conversion or averaging.')
    stages=[
        (15,'Vein wall','Sphalerite I and pyrite','Vein calcite','Wall nucleation before calcite · XRD and elemental maps. See also p. 40.'),
        (40,'Vein','Sphalerite I at the margins','Sphalerite II in the centre','Author assigns generations. The cold clusters are not two new generations.'),
        (19,'Northeastern exposure','Calcite–sphalerite vein','Calcite–barite fill','Crosscutting suggests younger fill. The wording about the latter is ambiguous.'),
        (20,'Cavity','Carbonate wall','Barite I','Nucleation against limestone and dolomite · Fig. 7.'),
        (21,'Cavity','Barite I','Pyrite crust','Frequent encrustation. Not universal.'),
        (21,'Cavity','Crusted aggregates','Columnar calcite','Overgrowth on cave walls.'),
        (21,'Cavity','Columnar calcite','Laminated botryoidal calcite','Gradational change. At least three cycles of laminated growth.'),
        (22,'Local replacement','Partial leaching of early barite','Enclosing botryoidal calcite','Local sequence in some aggregates.'),
        (22,'Cycle boundary','Botryoidal calcite','Barite II or pyrite','Occasional overgrowth on laminated surfaces, also Fig. 7C.')]
    growth=[dict(order=i,setting=place,earlier=a,later=b,evidence=note,source=thesis+str(pg),page=pg,study=doc)
            for i,(pg,place,a,b,note) in enumerate(stages,1)]
    return rows,growth


def municipalities(index,grid):
    """The sea extension and the land mask have different purposes."""
    for name in ('sea.zip','land.zip'):
        meta,_,wkb,cols=pyogrio.raw.read('/vsizip/'+(P/name).resolve().as_posix(),encoding='CP1257')
        assert len(wkb)==78 and meta['crs']=='EPSG:3301'
        attrs=dict(zip(meta['fields'],cols))
        geoms=sh.from_wkb(wkb)
        sh.prepare(geoms)
        for a in index.values():
            x,y=grid.transform(a['lon'],a['lat'])
            ix=sh.contains_xy(geoms,x,y).nonzero()[0]
            if name=='sea.zip':
                assert len(ix)==1
                i=ix[0]
                a.update(municipality=attrs['ONIMI'][i],ehak=attrs['OKOOD'][i],county=attrs['MNIMI'][i],
                    boundary_date=str(attrs['EKSPORT'][i]),extent_m=round(geoms[i].boundary.distance(Point(x,y)),1),
                    extent_query=url(name))
            else:
                assert len(ix)==0 or len(ix)==1 and attrs['OKOOD'][ix[0]]==a['ehak']
                a.update(land='inside' if len(ix) else 'outside',land_query=url(name))
    assert sum(a['land']=='outside'for a in index.values())==8

def register(put,table):
    index,shapes,grid=inventory()
    municipalities(index,grid)
    annuals,comparisons=annual(index)
    plans,overlap=historical(index,shapes)
    inclusions,growth=kalana(shapes,grid)
    codes={}
    byid=defaultdict(list)
    for e in annuals:
        assert e['year']>=2011 or '0,0' not in (e['T'],e['R'])
        codes[e['use_code']]=e['category']
        if e['decision']=='Linked' and (e['T'] or e['R']):
            byid[e['register_id']].append(e)
    balances=[]
    for year in range(2006,2025):
        source=url(book(year))
        page=4 if year<2020 else 5
        basis=''
        if year>=2011:
            name='notes%02d.pdf'%(year-2000)
            t=subprocess.check_output(['pdftotext','-f',str(page),'-l',str(page),str(P/name),'-']).decode()
            assert '0,05' in t and '0,0' in t
            basis=url(name)+'#page='+str(page)
        items=[r for r in annuals if r['year']==year]
        balances.append(dict(year=year,lines=len(items),reported=sum(bool(r['T'] or r['R'])for r in items),
            linked=sum(r['decision']=='Linked' for r in items),zeros=sum('0,0' in (r['T'],r['R']) for r in items),
            source=source,basis=basis))
    for a in index.values():
        id=a['id']
        r=byid.get(id,[])
        yrs=sorted({v['year']for v in r})
        a.update(mapped='yes' if r else 'no',first=min(yrs) if yrs else '',last=max(yrs) if yrs else '',
                 years=len(yrs),entries=len(r),nonzero=sum(map(debit,r)),products=', '.join(sorted({v['product']for v in r})))
        if not r:continue
        method='Underground' if a['underground']=='jah' else 'Marine extraction' if a['sea']=='jah' else 'Mining area'
        put(id,'EGT',a['lon'],a['lat'],'Estonia',a['municipality'],a['maeeraldise_nimetus'],
            'Extraction reported' if a['nonzero'] else 'Extraction below reporting precision',
            a['products'],'',method,r[-1]['source'],a['products'],locator='EGT · '+a['permit']+' · '+str(len(r))+' annual entries with reported extraction',
            file=(P/'active.json').as_posix(),position='Inside current area, largest component · not a historical face',
            aliases='Kalana' if id=='EGT-17565' else '',references=CREDIT,ee=id)
    assert len(byid)==610
    permits=sorted(index.values(),key=lambda a:a['maeeraldise_nimetus'])
    info=dict(permits=permits,balances=balances,plans=plans,fluids=inclusions,growth=growth)
    for name,values in dict(**info,extraction=annuals,totals=comparisons,overlap=overlap).items():
        table('Vugg-Estonia-'+name+'.csv',values)
    info['overlap']=[[r['id'],r['layer'],r['objectid'],r['kind'],r['overlap_m2']]for r in overlap]
    info['codes']=codes
    info['ledger']=[[e[q]for q in ('year','name','printed_permit','register_id','decision','product','use_code',
        'unit','T','R','card','area_ha','page','top_pt','Rtop_pt')]for e in annuals]
    assert all(e['page']==e['Rpage'] for e in annuals)
    return info

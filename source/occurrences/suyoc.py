"""Philippine MGB resource positions, quarry districts and inclusion measurements.
Run from source/occurrences. --sources for original replay. --write only with --sources.
"""
import csv, io, json, math, re, sys
from collections import Counter,defaultdict
from pathlib import Path
from disc import root, sha, ref, dist

d=Path('atlas36/ph45')
norm=lambda s:' '.join(s.split())
get=lambda f:json.loads((d/(f+'.json')).read_bytes())
pack=lambda t:json.dumps(t,ensure_ascii=False,separators=(',',':'))
ph=next(t for t in ref('country-coverage')if t['code']=='PH')
year=[r for r in ref('Yearbook')if r['code']=='PH']
read=lambda k:ref('Suyoc-'+k)
def put(t,raw):
    p=root/('Vugg-Suyoc'+t)
    if '--write' in sys.argv:p.write_bytes(raw)
    assert p.read_bytes()==raw,p

def table(k,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+k+'.csv',f.getvalue().encode())

def hashes():
    return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-Suyoc*')) if p.suffix in ('.csv','.json')}

def directory():
    import fitz
    pdf=fitz.open(d/'reg7.pdf')
    out=[]
    for i,g in enumerate(pdf,1):
        tbl,=g.find_tables().tables
        vs=tbl.extract()
        assert len(vs[0])==18 and vs[0][0]=='Region' and vs[0][16]=='Status'
        for j,row in enumerate(vs[2:],3):
            t={k:norm(row[n]or'') for n,k in enumerate('region mineral province city product company operator official mail tel locality kind permit issued expires ha state tin'.split())if n in [0,1,2,3,4,10,11,12,13,14,15,16]}
            r=tbl.rows[j-1]
            out.append(dict(key='R'+str(len(out)+1),pdf=i,band=j,top=round(r.bbox[1],2),bottom=round(r.bbox[3],2),**t))
    assert len(out)==259 and all(a['region']=='7' for a in out)
    return out

def canon(s):
    return re.sub('[^A-Z0-9]','',re.sub(r'\b(CITY OF|CITY|BRGY|BARANGAY|MUNICIPALITY OF)\b','',s.upper()))

def guess(a,idx):
    # Do not use a second plant or a contact address to place extraction.
    s=norm(a['locality'].split('Other Plant')[0]);v=s.split(',')
    if len(v)<2:return [],'Incomplete locality'
    prov,city=a['province'],canon(a['city'])
    if city!=canon(v[1]):return [],'Municipality or list'
    if len(v)!=3 or re.sub(r'\d{4}$','',canon(v[2])).removeprefix('PROVINCEOF')!=canon(prov):
        return [],'Province or format'
    # Require every separately named barangay to match under the same province and city.
    names=re.split(r'\s+(?:&|and)\s+',v[0],flags=re.I)
    opts=[idx.get((prov,city,canon(name)),[])for name in names]
    if not all(len(x)==1 for x in opts):return [],'Check spelling or subdivision'
    return [x[0]for x in opts],''

def history(a,prov,city,barangay):
    aliases={'Mt. Province':'Mountain Province','Samar, Eastern':'Eastern Samar','Cotabato, South':'South Cotabato',
             'Mindoro Occidental':'Occidental Mindoro'}
    if a==prov:return 'Same province'
    if aliases.get(a)==prov:return 'Equivalent name'
    for orig,modern,towns,act in [
       ('Surigao del Norte','Dinagat Islands',('Loreto','Cagdianao','Basilisa'),9355),
       ('Cotabato, South','Sarangani',('Kiamba',),7228),
       ('Kalinga-Apayao','Kalinga',('Pasil',),7878)]:
        if (a,prov)==(orig,modern)and city in towns:
            assert city.lower() in (d/('ra%d.html'%act)).read_text('latin1').lower()
            return 'Former province · RA '+str(act)
    # RA 7228 prints Maasin. Section 1 of RA 5866 explicitly associates Kablacan and Maasim.
    if (a,prov,city,barangay)==('Cotabato, South','Sarangani','Maasim','Kablacan'):
        text=(d/'ra5866.html').read_text('latin1').lower()
        assert all(k in text for k in ['maasim','kablacan','south cotabato'])
        return 'Former province · RA 5866'
    if a=='Davao' and prov=='Davao de Oro' and city in ('New Bataan','Maragusan'):
        for act,terms in [(6430,['davao del norte','province of davao']),
                         (8470,[city.lower(),'compostela valley','davao del norte']),
                         (11297,['compostela valley','davao de oro'])]:
            text=(d/f'ra{act}.html').read_text('latin1').lower()
            assert all(k in text for k in terms)
        return 'Former province · RA 8470'
    return 'Province unresolved'

def maps(data):
    import pyogrio,shapely as sh,pyproj
    from urllib.parse import parse_qs,urlsplit
    sums={v.split()[1]:v.split()[0]for v in (d/'SHA256SUMS').read_text().splitlines()}
    for s in sums:
        if (d/s).exists():assert sha((d/s).read_bytes())==sums[s]
    load=lambda f:list(csv.DictReader((d/('PH_Adm'+f+'.csv')).open(encoding='utf-8-sig')))
    P={r["adm2_psgc"]:r["adm2_en"]for r in load('2_ProvDists')}
    U={r["adm3_psgc"]:r["adm3_en"]for r in load('3_MuniCities')}
    z=d/'PH_Adm4_BgySubMuns.shp.zip'
    info,_,gs,fs=pyogrio.raw.read(z,columns=['adm4_psgc','adm3_psgc','adm2_psgc','adm4_en'])
    assert info['crs']=='EPSG:32651' and list(info['fields'])==['adm2_psgc','adm3_psgc','adm4_psgc','adm4_en']
    G=sh.from_wkb(gs)
    tree=sh.STRtree(G)
    labels=[];idx=defaultdict(list)
    B={t['adm4_psgc']:t for t in load('4_BgySubMuns')}
    assert len(B)==len(gs)==42026
    for j,(p,c,b,name)in enumerate(zip(*fs)):
        t=B[str(b)]
        assert (str(p),str(c),name)==(t['adm2_psgc'],t['adm3_psgc'],t['adm4_en'])
        city=U.get(str(c),'')
        prov=P.get(str(p),'')
        if city in ('City of Cebu','City of Lapu-Lapu','City of Mandaue'):prov='Cebu'
        labels.append(dict(psgc=str(b).zfill(10),place=name,municipality=city,province=prov,feature=j+1))
        if prov in ('Cebu','Bohol'):idx[prov,canon(city),canon(name)].append(j)
    togrid=pyproj.Transformer.from_crs(4326,32651,always_xy=True)
    back=pyproj.Transformer.from_crs(32651,4326,always_xy=True)
    def place(x,y):
        point=sh.Point(*togrid.transform(x,y))
        found=tree.query(point,predicate='within')
        if len(found)==1 and G[found[0]].is_valid:return labels[found[0]]
        return dict(psgc='',place='',municipality='',province='',feature='')
    allrows=[];work=[]
    for layer,key in [('Metallic','m'),('Nonmetallic','q')]:
        meta=get(key+'meta');src=get(key+'data')
        assert meta['geometryType']=='esriGeometryPoint' and not src.get('exceededTransferLimit')
        ids=[t['attributes']['OBJECTID']for t in src['features']]
        assert ids==sorted(set(get(key+'ic')['objectIds']))
        for n,f in enumerate(src['features'],1):
            t=f['attributes']
            row=dict(key=key.upper()+str(t['OBJECTID']),file=key+'data.json',ordinal=n,layer=layer,oid=t['OBJECTID'],
                     mineral=t['MINERAL'],status=t['STATUS'],listed=t['PROVINCE'])
            allrows.append(row)
            if row['status']in ('Operating','Abandoned/Stopped Operation'):work.append(row.copy())
    table('resources',allrows)
    merc=pyproj.Transformer.from_crs(4326,3857,always_xy=True)
    for j in range(0,len(work),10):
        sub=work[j:j+10]
        xs=[];ys=[]
        def extent(f,where,srid):
            query=parse_qs(urlsplit((d/(f+'.json.url')).read_text()).query)
            assert query['where']==[where]and query['returnExtentOnly']==['true']
            r=get(f)['extent'];s=r['spatialReference']
            assert s.get('latestWkid',s['wkid'])==srid
            return [r[k]for k in ('xmin','ymin','xmax','ymax')]
        for r in sub:
            oid=str(r['oid']);name='extent'+oid
            x,y,x2,y2=extent(name,'OBJECTID='+oid,4326)
            assert (x,y)==(x2,y2)and r['layer']=='Metallic'
            pt=place(x,y)
            reason=history(r['listed'],pt['province'],pt['municipality'],pt['place'])if pt['psgc']else 'No unique boundary'
            site='' if reason in ('Province unresolved','No unique boundary')else 'PHS-'+oid
            r.update(extent=name+'.json',lon=x,lat=y,**pt,review=reason,site=site,batch='box'+str(j)+'.json')
            mx,my=merc.transform(x,y);xs.append(mx);ys.append(my)
        actual=extent('box'+str(j),'OBJECTID IN ('+','.join(str(r['oid'])for r in sub)+')',3857)
        assert max(abs(a-b)for a,b in zip(actual,[min(xs),min(ys),max(xs),max(ys)]))<0.015
    table('working',work)
    # Check all nearby positions, retaining both chromium candidates at Bacungan.
    # Also test the separately named Tagana-an nickel project across the 1 km cutoff.
    (talavera,)=[g for g,r in zip(G,labels) if r['psgc']=='1606725012' and r['place']=='Talavera']
    assert talavera.is_valid
    nearby=[]
    points=[(v[0],v[1],i,1)for i,v in enumerate(data['rows'])if 115<v[0]<129 and 3<v[1]<22]
    assert len(points)==289 and not any(115<x<129 and 3<y<22 for i,x,y in data['extra'])
    def offset(x,y):
        return round(talavera.distance(sh.Point(*togrid.transform(x,y))),2)
    for r in work:
        if not r['site']:continue
        for x,y,i,position in points:
            km=dist(r['lon'],r['lat'],x,y)
            row=data['rows'][i]
            test=r['key']=='M621'
            if km>1 and not (test and row[7]=='ASI-1275'):continue
            b=place(x,y)
            assert b['psgc']==r['psgc'] and b['psgc']
            nearby.append(dict(key=r['key'],core=row[7],position=position,name=row[2],lon=x,lat=y,
                     km=km,psgc=b['psgc'],place=b['place'],municipality=b['municipality'],
                     review='Company locality check'if km>1 else 'Within 1 km',
                     survey_to_Talavera_m=offset(r['lon'],r['lat'])if test else '',
                     core_to_Talavera_m=offset(x,y)if test else ''))
    table('neighbours',sorted(nearby,key=lambda r:(r['key'],r['km'])))
    print('Resource locations',Counter(r['review']for r in work),Counter(r['status']for r in work if r['site']))
    rows=directory();choices=defaultdict(list)
    for r in rows:
        matches,hold=guess(r,idx)
        r.update(matches=' '.join(labels[j]['psgc']for j in matches),review=hold)
        for j in matches:choices[j].append(r)
    territories=[];outlines={}
    def draw(g,pt,tol):
        def rings():
            for a in sh.get_parts(g.simplify(tol)):
                if a.geom_type=='Polygon':
                    for ring in (a.exterior,*a.interiors):
                        yield [[round(x),round(y)] for x,y in ring.coords]
        return dict(rings=list(rings()),point=[round(pt.x),round(pt.y)])
    for j,group in choices.items():
        b=labels[j];g=G[j];hold=''
        eligible=[r for r in group if r['kind']!='MPP']
        if not eligible:hold='Processing only'
        elif g is None or not g.is_valid or g.is_empty:hold='Geometry review'
        x=y=area=site=''
        if not hold:
            area=round(g.area/1e6,5)
            piece=max(sh.get_parts(g),key=lambda t:t.area)
            pt=piece.representative_point()
            x,y=back.transform(pt.x,pt.y)
            assert place(x,y)==b
            site='PHB-'+b['psgc']
            outlines[site]=draw(g,pt,12)
        territories.append(dict(key=b['psgc'],**b,records=' '.join(r['key']for r in group),
                    producing=sum(r['state']=='Producing'for r in eligible),eligible=len(eligible),
                    km2=area,site=site,lon=x,lat=y,hold=hold))
    table('directory',rows);table('localities',territories)
    print('Region VII',Counter(t['review']for t in rows),len(territories),Counter(t['hold']for t in territories))
    # Two independent company documents and an MGB polygon give project-scale positions.
    tag=get('taganito')['features']
    assert len(tag)==1 and tag[0]['attributes']==get('map')['features'][0]['attributes']
    t=tag[0]['attributes']
    assert t['OBJECTID']==507 and '266-2008-XIII' in t['docTenementNum']
    meta,_,wkb,_=pyogrio.raw.read(d/'taganito.json')
    assert meta['crs']=='EPSG:4326'
    poly=sh.transform(sh.from_wkb(wkb[0]),togrid.transform,interleaved=False)
    # Source has a self-touching ring. Both standard interpretations must give the same area and geometry.
    assert sh.is_valid_reason(poly).startswith('Ring Self-intersection')
    a=sh.make_valid(poly,method='linework');b=sh.make_valid(poly,method='structure')
    assert a.equals(b) and a.geom_type=='Polygon' and a.is_valid and abs(a.area-poly.area)<1e-4
    ellipsoid=abs(pyproj.Geod(ellps='WGS84').geometry_area_perimeter(sh.orient_polygons(sh.make_valid(sh.from_wkb(wkb[0]))))[0])/10000
    assert abs(ellipsoid-t['totalAreaHas'])/t['totalAreaHas']<.01
    poly=a
    from datetime import datetime,timezone
    fmt=lambda k:datetime.fromtimestamp(t[k]/1000,timezone.utc).date().isoformat()
    table('agreement',[dict(oid=507,holder=t['tenementName'],number=t['docTenementNum'],municipality=t['docMuniName'],
                            minerals=t['tenementMineral'].strip(),phase=t['miningPhase'],status=t['operationStatus'],
                            approved=fmt('DateApproved'),expiry=fmt('DateExpiration'),area=t['totalAreaHas'],
                            grid_ha=round(poly.area/10000,4),ellipsoid_ha=round(ellipsoid,4))])
    pt=max(sh.get_parts(poly),key=lambda a:a.area).representative_point()
    x,y=back.transform(pt.x,pt.y)
    print('Taganito',len(sh.get_parts(poly)),poly.area/10000,place(x,y))
    outlines['PHX-3']=draw(poly,pt,4)
    projects=[]
    for key,title,lon,lat,kind,source,page,commodity in [
        ('PHX-1','Lepanto · mine site',120+47/60+45/3600,16+50/60+15/3600,'Site reference','mineco.pdf',56,'Copper, gold and silver context'),
        ('PHX-2','Masbate · project',123+24/60,12+28/60,'Project reference','mas.pdf',41,'Gold'),
        ('PHX-3','Taganito · MPSA 266',x,y,'Agreement interior','taganito.json',507,'Nickel laterite · permit list differs')]:
        b=place(lon,lat)
        print(key,b)
        projects.append(dict(key=key,name=title,lon=lon,lat=lat,kind=kind,file=source,locator=page,
                             commodity=commodity,**b))
    table('projects',projects)
    put('-outlines.json',(pack(outlines)+'\n').encode())

veins={'Q':'Quartz','S':'Quartz–sulfide','C':'Quartz–carbonate'}
def melt(ice):
    x=abs(float(ice))
    return 1.78*x-.0442*x*x+.000557*x**3

def chemistry():
    import fitz
    p=fitz.open(d/'suy.pdf')
    rows=defaultdict(list)
    for x,y,r,b,s,*_ in p[59].get_text('words'):
        if y>168:
            assert re.fullmatch(r'-?\d+(\.\d+)?',s)
            rows[round(y,1)].append((x,s))
    out=[]
    for n,(y,cells)in enumerate(sorted(rows.items()),1):
        cells.sort()
        assert cells[0][1]==str(n)
        for k,xlo,xhi in [('Q',105,342),('S',342,555),('C',555,766)]:
            a=[v for v in cells if xlo<=v[0]<xhi]
            if not a:continue
            (x,th),(xi,ice),(xs,salt)=a
            out.append(dict(key=k+str(n),vein=veins[k],row=n,th=th,ice=ice,salt=salt,
                            computed=round(melt(ice),6),pdf=60,top=y,th_x=round(x,1),ice_x=round(xi,1),salt_x=round(xs,1)))
    assert len(rows)==23 and Counter(a['key'][0]for a in out)=={'Q':15,'S':23,'C':18}
    table('thermal',out)
    # Table 3 groups two quartz runs under each single printed inclusion water value.
    iso=[]
    for k,h,lo,hi,calc in [('Q',-65,240,250,[(8.7,-.7,-.2,''),(7.5,-1.9,-1.4,'')]),
                            ('S',-66,230,250,[(5.6,-4.4,-3.4,-1.1),(5.5,-4.4,-3.4,-.1)]),
                            ('C',-63,240,250,[(7.8,-1.6,-1.2,3.9),(7.7,-1.7,-1.2,3.8)])]:
        for j,(oxygen,left,right,sulfur)in enumerate(calc,1):
            iso.append(dict(key=k+str(j),panel=k,vein=veins[k],row=j,fluid_dD=h if j==1 else '',
                            quartz_d18O=oxygen,th_low=lo if j==1 else '',th_high=hi if j==1 else '',
                            water_low=left,water_high=right,pyrite_d34S=sulfur,pdf=61))
    table('isotopes',iso)
    # Local growth relationships and counterexamples. No row-to-crystal joins.
    evidence=[
     ('Suyoc','suy',13,'lines 281–284 · Fig. 6e','Chalcopyrite fills pyrite fractures','Pyrite','Chalcopyrite','Other chalcopyrite lies between crystals.'),
     ('Elizabeth tunnel','suy',13,'lines 286–293 · Fig. 4d','A carbonate-bearing vein cuts a sulfide-bearing one','Quartz–sulfide vein','Quartz–carbonate vein','A local crossing. No three-vein sequence follows.'),
     ('Suyoc','suy',14,'lines 301–306 · Fig. 6d','Fine rhodochrosite lies between quartz and coarse rhodochrosite','','','Spatial order alone. Sulfides reported in the fine layer only.'),
     ('Suyoc','suy',14,'lines 299–301 · Fig. 6h','Pyrite encloses gold-bearing grains','','','Enclosure cannot date later modification of pyrite.'),
     ('Manuit tunnel and surface','suy',14,'lines 307–309 · Fig. 4e–f','Gypsum occurs underground and alongside surface pyrite','','','No common age assigned.'),
     ('Victoria','mineco',63,'Mineralization · printed p. 14','Rhodochrosite follows massive sulfide bands','Sulfide bands','Rhodochrosite','Alternating bands occur elsewhere.'),
     ('Victoria','mineco',63,'Mineralization · printed p. 14','Quartz envelops fragments of rhodochrosite','Rhodochrosite fragments','Enclosing quartz','An earlier fragment need not belong to the same vein pulse.'),
     ('Victoria','mineco',63,'Mineralization · printed p. 14','Sulfides occupy voids in crustiform quartz','Crustiform quartz','Sulfide infill','No particular sulfide specified.'),
     ('Victoria','le',36,'printed p. 24 · preliminary stages','A carbonate stage follows early quartz','Early quartz','Carbonate stage','Order at Victoria. No Suyoc assignment.'),
     ('Victoria','le',36,'printed p. 24 · late quartz','Later quartz replaces carbonate and cuts early quartz with sulfides','Carbonates','Later quartz','The late quartz is usually barren.'),
     ('Victoria','le',36,'printed p. 24 · gypsum','The report places this later quartz before gypsum','Later quartz','Gypsum stage','Interpreted stage order.'),
     ('Victoria','le',37,'printed p. 25 · individual sulfides','Chalcocite replaces earlier sulfides','Earlier sulfide assemblage','Chalcocite','The report describes several early sulfides as contemporaneous.')]
    table('growth',[dict(key='E'+str(i),area=area,file=name+'.pdf',pdf=n,locator=loc,texture=s,earlier=a,later=b,limit=note)
                    for i,(area,name,n,loc,s,a,b,note)in enumerate(evidence,1)])
    pages=[]
    wanted={'suy':[1,10,11,12,13,14,15,16,18,39,46,48,51,60,61,62], 'mineco':[1,56,63],
            'le':[16,17,36,37],'nickel':[1,10,15,16,52,53,69],'mas':[1,41],'sales':[1],'reg7':range(1,15)}
    for f,pgs in wanted.items():
        doc=fitz.open(d/(f+'.pdf'))
        for i in pgs:
            s=norm(doc[i-1].get_text())
            if (f,i)==('nickel',15):assert '246-2007-XII-SMR' in s and '774 hectares' in s
            if (f,i)==('nickel',52):assert '246-2007-XIII' in s and 'Barangay Talavera, Tagana-an' in s
            if (f,i)in [('mineco',63),('le',37)]:assert all(x in s for x in ['180.9','227.8','184.2','218.0','227.5'])
            pages.append(dict(file=f+'.pdf',pdf=i,sha256=sha(s.encode())))
    table('pages',pages)

def corr(x,y):
    a=sum(x)/len(x);b=sum(y)/len(y)
    return sum((j-a)*(k-b) for j,k in zip(x,y))/math.sqrt(sum((j-a)**2 for j in x)*sum((k-b)**2 for k in y))

def contrast():
    data=read('thermal');out=[]
    for k,l,h in [('Q',2.5,3.5),('S',2.,2.5),('C',1.,1.5)]:
        values=[t for t in data if t['key'][0]==k]
        x=[float(t['salt'])for t in values]
        y=[float(t['th'])for t in values]
        leave=[corr(x[:i]+x[i+1:],y[:i]+y[i+1:])for i in range(len(x))]
        ranks=lambda a:[sum(t<j for t in a)+(a.count(j)+1)/2 for j in a]
        out.append(dict(key=k,vein=veins[k],n=len(values),low=min(x),high=max(x),th_min=min(y),th_max=max(y),
                        band_min=l,band_max=h,in_band=sum(l<=v<=h for v in x),
                        pearson=round(corr(x,y),5),spearman=round(corr(ranks(x),ranks(y)),5),
                        drop_min=round(min(leave),5),drop_max=round(max(leave),5),
                        key_min=values[leave.index(min(leave))]['key'],key_max=values[leave.index(max(leave))]['key']))
    table('contrast',out)
    assert len(out)==3

def register():
    required='''reg7.html reg7.pdf car2.html sales.pdf nickel.pdf mineco.pdf le.pdf mas.pdf suy.html suy.pdf
        ra6430.html ra8470.html ra11297.html ra5866.html ra9355.html ra7228.html ra7878.html mmeta.json qmeta.json mic.json qic.json mdata.json qdata.json
        metgeo.json fieldsM.json map.json taganito.json cnt.json psgc.md psgc.json SHA256SUMS
        PH_Adm2_ProvDists.csv PH_Adm3_MuniCities.csv PH_Adm4_BgySubMuns.csv PH_Adm4_BgySubMuns.shp.zip'''.split()
    required+=sorted(set(f[k]for f in read('working')for k in ('batch','extent')))
    assert len(required)==140
    def file(k):
        raw=(d/k).read_bytes()
        return dict(file=k,url=(d/(k+'.url')).read_text().strip(),bytes=len(raw),sha256=sha(raw))
    table('sources',[file(f)for f in required])
    assert all(t['geometry']is None for t in get('metgeo')['features'])
    assert get('cnt')['count']==1
    assert all(t in (d/'car2.html').read_text('utf8') for t in ['210-2005-VII','264-2008-VII'])
    assert sorted(q['properties']['OBJECTID']for q in get('metgeo')['features'])==sorted(get('mic')['objectIds'])

def poppler():
    import subprocess
    from xml.etree import ElementTree as et
    def words(k,start,end):
        x=subprocess.check_output(['pdftotext','-q','-f',str(start),'-l',str(end),'-bbox','-enc','UTF-8',str(d/(k+'.pdf')),'-'])
        for i,p in enumerate(et.fromstring(x).findall('.//{*}page'),start):
            yield i,[(float(w.attrib['xMin']),float(w.attrib['yMin']),float(w.attrib['yMax']),w.text)for w in p if w.tag.endswith('word')]
    pts=dict(words('suy',60,61))
    found=set()
    for t in read('thermal'):
        for k in ('th','ice','salt'):
            (j,)=[j for j,(x,y,z,s)in enumerate(pts[60]) if abs(y-float(t['top']))<4 and abs(x-float(t[k+'_x']))<3 and s==t[k]]
            assert j not in found
            found.add(j)
    assert len(found)==168
    expected=Counter(v[k]for v in read('isotopes')for k in ('fluid_dD','quartz_d18O','th_low','th_high','water_low','water_high','pyrite_d34S')if v[k])
    actual=Counter(s for x,y,z,s in pts[61]if y>180 and re.fullmatch(r'-?\d+(?:\.\d+)?',s))
    assert expected==actual,(expected,actual)
    # Equal counts alone miss transposed values. Check the six baselines and seven columns,
    # including deliberately blank cells in the second row of each group.
    columns={'fluid_dD':264,'quartz_d18O':358,'th_low':437,'th_high':463,
             'water_low':551,'water_high':583,'pyrite_d34S':671}
    for row,yref in zip(read('isotopes'),[184,204,223,243,263,284],strict=True):
        band=[(x,s)for x,y,z,s in pts[61]if abs(y-yref)<3]
        names=[s for x,s in band if x<200]
        assert names==([row['vein'].lower().replace('–','-')]if row['row']=='1'else [])
        for field,xref in columns.items():
            column=[s for x,s in band if abs(x-xref)<3]
            assert column==([row[field]]if row[field]else []),(row['key'],field,column)
    # Verify each directory entry independently by row band and printed tokens.
    import fitz
    directory_pages=dict(words('reg7',1,14))
    doc=fitz.open(d/'reg7.pdf')
    left=doc[0].find_tables().tables[0].rows[2].cells
    count=0
    for a in read('directory'):
        for k,i in [('region',0),('mineral',1),('province',2),('city',3),('product',4),('locality',10),('kind',11),('permit',12),('issued',13),('expires',14),('ha',15),('state',16)]:
            x0,_,x1,_=left[i]
            # Poppler joins the final N to the start date on three clipped amendment labels.
            merged=a['key']in ('R214','R215','R216')
            if merged and i==13:continue
            if merged and i==12:x1=left[13][2]
            cells=[(round(y),x,s)for x,y,z,s in directory_pages[int(a['pdf'])]
                   if float(a['top'])<(y+z)/2<float(a['bottom']) and x0-0.4<=x<x1-0.4]
            tx=''.join(s for y,x,s in sorted(cells))
            check=a[k]+(a['issued']if merged and i==12 else '')
            assert tx==''.join(check.split()),(a['key'],k,tx,check)
            count+=1
    assert count==3105 and sum(actual.values())==31
    print('Poppler check',len(found),sum(actual.values()),count)

def coverage(data):
    # Screen public core positions only. Keep the original 1-based index of alternatives.
    loc=[];seen=Counter()
    def add(i,x,y):
        seen[i]+=1
        if 115<x<129 and 3<y<22:loc.append((x,y,data['rows'][i][7],seen[i]))
    for i,t in enumerate(data['rows']):add(i,t[0],t[1])
    for i,x,y in data['extra']:add(i,x,y)
    rows=read('working')+read('projects')
    contacts=[]
    for t in rows:
        if not t.get('site',t['key']):continue
        km,k,pos=min((dist(t['lon'],t['lat'],x,y),a,n)for x,y,a,n in loc)
        contacts.append(dict(key=t['key'],core=k,position=pos,km=km))
    assert len(contacts)==97
    table('comparison',contacts)
    # Replay the adjacent candidates independently of GIS dependencies.
    rows_by_id={row[7]:row[2]for row in data['rows']}
    check=read('neighbours')
    working_by_key={r['key']:r for r in read('working') if r['site']}
    distances=sorted((r['key'],k,idx,dist(r['lon'],r['lat'],x,y),x,y)for r in working_by_key.values()
                     for x,y,k,idx in loc
                     if dist(r['lon'],r['lat'],x,y)<=1 or (r['key'],k)==('M621','ASI-1275'))
    assert len(check)==len(distances)==7
    assert distances==sorted((t['key'],t['core'],int(t['position']),float(t['km']),float(t['lon']),float(t['lat']))for t in check)
    assert all(rows_by_id[t['core']]==t['name']and working_by_key[t['key']]['psgc']==t['psgc']for t in check)
    print('Core screen',len(loc),Counter(float(t['km'])<=1 for t in contacts[:94]),contacts[-3:])
    by=defaultdict(list)
    for r in year:by[r['facility']].append(r)
    links={'PHL0036':('PHX-1','Mine site','Same operator, Mankayan, Lepanto. No individual vein assigned.'),
           'PHL0050':('PHX-1','Related only','Victoria has its own identity. No separate entrance in this study.'),
           'PHL0033':('PHX-3','Agreement only','Same operator and operation in Claver. Polygon and metal caveats apply.'),
           'PHL0028':('PHX-3','Related only','HPAL operator differs. Do not assign chromium to the nickel parcel.'),
           'PHL0035':('0702251004','Related only','Carmen Copper lists Biga. The named Carmen mining area needs a plan.'),
           'PHL0140':('0702251004','Related only','A shared operator cannot locate Lutopan in the Biga records.'),
           'PHL0044':('PHX-2','Core position','Masbate project reference and the existing mine point have different precision.'),
           'PHL0045':('PHX-2','Related only','A project coordinate cannot identify the processing plant.')}
    for a in read('profiles'):
        facility=a['facility']
        if facility and facility not in links and not by[facility][0]['site']:
            links[facility]=('Q-'+a['key'],{'Agreement':'Agreement only','Lead':'Related only','Operation':'Operation'}[a['scope']],a['note'])
    out=[]
    for k,group in by.items():
        a=group[0]
        target,status,note=links.get(k,('','Core position'if a['site']else 'Open',''))
        out.append(dict(key=k,name=a['name'],operator=a['operator'],place=a['place'],entries=' '.join(t['entry'] for t in group),
                        commodities=' · '.join(t['commodity']for t in group),core=a['site'],target=target,scope=status,note=note))
    table('yearbook',out)

def build(data,original=False):
    import hinatuan
    if original:
        hinatuan.browse()
        hinatuan.evidence()
        maps(data)
        chemistry()
        register()
    contrast()
    coverage(data)
    tables='sources working resources directory localities agreement projects yearbook comparison growth thermal contrast isotopes'.split()
    a={k:read(k)for k in tables}
    a['district']=hinatuan.check(data,original,'--poppler'in sys.argv)
    assert Counter(x['scope'] for x in a['yearbook'])=={'Core position':13,'Mine site':1,'Agreement only':2,'Operation':5,'Related only':12,'Open':51}
    a.update(country=ph,outlines=json.loads((root/'Vugg-Suyoc-outlines.json').read_bytes()))
    assert len(a['resources'])==707
    assert Counter(x['status'] for x in a['resources'])=={'Prospect':321,'Explored':291,'Operating':49,'Abandoned/Stopped Operation':46}
    assert [t['key']for t in a['resources'] if t['status']not in ('Prospect','Explored')]==[t['key']for t in a['working']]
    assert [t['key']for t in a['working'] if not t['site']]==['M479']
    assert len(a['directory'])==259 and sum(bool(t['matches'])for t in a['directory'])==188
    assert sum(t['state']=='Producing'for t in a['directory'])==211
    assert len(a['localities'])==116 and sum(bool(t['site']) for t in a['localities'])==114
    assert {q['site']for q in a['localities']if q['site']}|{'PHX-3'}==set(a['outlines'])
    for q in a['localities']:
        assert q['records'].split()==[t['key']for t in a['directory'] if q['key']in t['matches'].split()]
    assert len(a['yearbook'])==84 and sum(not q['core']for q in a['yearbook'])==71
    assert len(a['thermal'])==56 and all(round(melt(t['ice']),1)==float(t['salt'])for t in a['thermal'])
    assert len(a['growth'])==12 and len(a['isotopes'])==6
    put('.json',(pack(a)+'\n').encode())
    print('Philippine registers and 56 Suyoc salinity calculations checked')

def verify(data,records,manifest,original):
    build(data,original)
    assert hashes()==manifest['suyoc_audits']
    assert all(t['core'] in records for t in read('comparison'))

if __name__=='__main__':
    from disc import public_data
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build(public_data(),'--sources'in sys.argv)
    if '--poppler'in sys.argv:poppler()

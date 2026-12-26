"""Croatian extraction fields and independent DGU administrative checks."""
import csv,json,hashlib,re
from pathlib import Path
from collections import Counter,defaultdict
from lxml import etree as ET
import shapely
from shapely.geometry import Point,Polygon,shape
from pyproj import Transformer
D=Path(__file__).resolve().parent/'adria43'
ROOT=D.parents[2]
def read(file):return (D/file).read_bytes()
def url(file):return read(file+'.url').decode('utf8')
def sha(file):return hashlib.sha256(read(file)).hexdigest()
def tab(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def marker(g):
    part=max(g.geoms,key=lambda t:t.area)
    p=Point(shapely.maximum_inscribed_circle(part,tolerance=.2).coords[0])
    return p,p.distance(g.boundary)

def admin():
    import zipfile,numpy as np
    from shapely.ops import transform
    from shapely.strtree import STRtree
    project=Transformer.from_crs(3765,3035,always_xy=True)
    def coords(ring):
        a=np.fromstring(ring.findtext('.//{*}posList'),sep=' ').reshape((-1,2))
        return a[:,::-1]
    rec=[]
    with zipfile.ZipFile(D/'au.zip')as z, z.open('AdministrativeUnit.gml')as stream:
        for _,u in ET.iterparse(stream,events=('end',),tag='{*}AdministrativeUnit',huge_tree=True):
            level=u.find('{*}nationalLevel').get('{http://www.w3.org/1999/xlink}title')
            if level in ('4thOrder','3rdOrder','2ndOrder'):
                name=u.findtext('.//{*}text')
                code=u.findtext('{*}nationalCode')
                assert u.find('.//{*}MultiSurface').get('srsName').endswith('/3035')
                g=shapely.MultiPolygon([Polygon(coords(t.find('{*}exterior')),[coords(q) for q in t.findall('{*}interior')]) for t in u.findall('.//{*}Polygon')])
                rec.append((code,name,level,g))
            u.clear()
    print(Counter(k for i,n,k,g in rec))
    tree=STRtree([g for i,n,k,g in rec])
    out={}
    for f in json.loads(read('eksploatacijska_polja3765.json'))['features']:
        g=shape(f['geometry'])
        point=transform(project.transform,marker(g)[0])
        poly=transform(project.transform,g)
        hits=[]
        for j in sorted(tree.query(poly,predicate='intersects')):
            code,name,level,area=rec[j]
            if not area.is_valid:area=shapely.make_valid(area)
            hits.append([level[0],code,name,int(area.covers(point)),round(area.intersection(poly).area/poly.area,6)])
        out[f['id']]=hits
    return out

def xml(k):return ET.fromstring(read(k+'.xml'))
def rows(k):
    n=int(xml(k+'-n').get('numberMatched'))
    def features(e):
        f=json.loads(read(k+str(e)+'.json'))
        assert f['numberReturned']==f['numberMatched']==len(f['features'])==n
        assert f['crs']['properties']['name'].endswith(str(e)if e==3765 else 'CRS84') or f['crs']['properties']['name'].endswith('4326')
        return {int(r['id'].split('.')[-1]):r for r in f['features']}
    a,b=features(3765),features(4326)
    assert a.keys()==b.keys() and len(a)==n
    for i,r in a.items():
        assert r['properties']==b[i]['properties'] and r['id']==b[i]['id']
        yield i,(r,b[i])
def attr(r,k):
    return r.find('{*}'+k).get('{http://www.w3.org/1999/xlink}href')
def entries(k):
    seq=xml(k).findall('{*}member')
    assert len(seq)==int(xml(k+'-n').get('numberMatched'))
    out={int(t[0].get('{http://www.opengis.net/gml/3.2}id').split('_')[-1]):t[0]for t in seq}
    assert len(out)==len(seq)
    return out
def inspire(ids):
    mine,occ,act,geo,commod=[entries(k)for k in ['Mine','MineralOccurrence','MiningActivity','MiningFeatureOccurrence','Commodity']]
    assert ids==mine.keys()==occ.keys()==act.keys()==geo.keys()
    out={};used=[]
    for i in ids:
        m=mine[i]
        name=m.findtext('.//{*}mineName//{*}mineName')
        assert attr(m,'relatedActivity').endswith('#M4EU.MA_'+str(i))
        assert attr(act[i],'associatedMine').endswith('#M4EU.MI_'+str(i))
        assert attr(act[i],'deposit').endswith('#M4EU.MO_'+str(i))
        assert attr(geo[i],'specification').endswith('#M4EU.MI_'+str(i))
        keys=[int(x.get('{http://www.w3.org/1999/xlink}href').split('_')[-1]) for x in occ[i].findall('{*}commodityDescription')]
        pairs=[]
        for k in keys:
            used.append(k)
            assert attr(commod[k],'source').endswith('#M4EU.MO_'+str(i))
            pairs.append(str(k)+'='+attr(commod[k],'commodity').split('/')[-1])
        xy=[]
        for t in geo[i].findall('.//{*}posList'):
            pts=list(map(float,t.text.split()))
            xy.extend(zip(pts[1::2],pts[::2]))
        out[i]=(name,attr(m,'status').split('/')[-1],pairs,xy)
    assert sorted(used)==sorted(commod)
    return out
EP,IP,TE,TIP=LAYERS=['eksploatacijska_polja','istrazni_prostori','trazena_eksploatacijska_polja','trazeni_istrazni_prostori']
MAT={1:'Coal',2:'Graphite',3:'Barite',4:'Chalk',5:'Quartz',6:'Silica sand',7:'Bentonite clay',9:'Ceramic and refractory clay',10:'Tuff',11:'Cement raw materials',12:'Industrial carbonate rock',13:'Industrial silicate rock',14:'Sea salt',15:'Construction stone',16:'Construction sand and gravel',17:'Brick clay',18:'Dimension stone (blocks)',19:'Metal ores (unspecified)',20:'Gypsum',22:'Bauxite',25:'Asphalt breccia',27:'Dimension stone (slabs)',28:'Talc',29:'Depleted mineral material'}
PROJ=Transformer.from_crs(3765,4326,always_xy=True)
def arr(p,k):return json.loads(p.get(k)or'[]') or []
def points(r):
    return [(z['x'],z['y'])for z in r['tocke']]
def check(p,g):
    polygons=arr(p,'tocke')
    if not polygons:return 'missing'
    b=shapely.MultiPolygon([Polygon(points(q),[points(z)for z in q['rupe']])for q in polygons])
    if not b.is_valid:return 'invalid'
    return 'same'if b.equals(g)else'different'
def pick(j,i):return ' | '.join(str(v[i]) for v in j)
def pos(s):return str(s).strip() if s is not None else ''
def digest(b):return hashlib.sha256(b).hexdigest()

def scan(areas):
    import numpy as np
    poly={}
    leaves=[];areas_rows=[];records=[]
    standard=dict(rows('MR.Mine'))
    seen=set()
    for k in LAYERS:
        file=k+'3765.json';link=url(file);hashval=sha(file)
        snap=json.loads(read(file))['timeStamp']
        listing=dict(rows(k))
        if k==EP:complex_data=inspire(listing.keys())
        assert not seen & listing.keys()
        seen.update(listing)
        for i,(r,b)in listing.items():
            p=r['properties']
            geom=r['geometry']
            g=shape(geom)
            material=arr(p,'sirovine')
            jls=arr(p,'jls')
            raw=p['sirovina']
            codes=sorted(material,key=lambda a:a['vrsta']!=raw)
            label=', '.join(MAT[t['pk']]for t in codes)
            ft=r['id']
            vals=dict(site='HRE-'+str(i)if k==EP else p['vrsta_registra']+'-'+str(i),feature=ft,name=p['naziv'],
                register=p['vrsta_registra'],reg_status=p['reg_status'],county=pick(jls,'zupanija'),municipality=pick(jls,'opcina'),
                main=raw,raw=pick(codes,'vrsta'),codes=pick(codes,'pk'),product=label,
                start=pos(p.get('rok_vazenja_od')),end=pos(p.get('rok_vazenja_do')),
                reported_ha=pos(p['povrsina']),polygon_ha=round(g.area/1e4,6),valid=int(g.is_valid),
                file=file,stamp=snap,url=link,sha256=hashval)
            status=main=''
            if k in (EP,IP):
                other,geo=standard.pop(i)
                q=other['properties']
                assert q['name']==p['naziv']and q['Area_ha']==p['povrsina']
                assert q['ActiveFrom']==p['rok_vazenja_od'] and q['ExpirationDate']==p['rok_vazenja_do']
                assert g.equals_exact(shape(other['geometry']),0)
                status=q['MineStatusValue'].split('/')[-1]
                main=q['CommodityCodeValue'].split('/')[-1]
            vals.update(mr_status=status,mr_commodity=main)
            if k!=EP:
                leaves.append(vals)
                continue
            assert g.is_valid and len(codes)>0 and codes[0]['vrsta']==raw
            name,mst,pairs,xy=complex_data[i]
            assert name==p['naziv']and mst==status and len(pairs)==len(codes)
            w=shape(b['geometry'])
            native=shapely.get_coordinates(g)
            expected=np.stack(PROJ.transform(*native.T),axis=-1)
            wgs=shapely.get_coordinates(w)
            err=np.max(np.abs(expected-wgs))
            gml_err=np.max(np.abs(wgs-np.array(xy)))
            assert err<.000001 and gml_err<.000001,(i,err,gml_err)
            pin,clearance=marker(g)
            lon,lat=map(lambda x:round(x,7),PROJ.transform(pin.x,pin.y))
            assert g.contains(pin)and w.contains(Point(lon,lat))
            tic=check(p,g)
            diff=abs(float(p['povrsina'])-g.area/1e4)
            changed=diff>max(.01,.02*float(p['povrsina']))
            hits=areas[ft]
            issues=[]
            if raw=='Morska sol':issues.append('sea salt')
            if changed:issues.append('area discrepancy')
            if tic!='same':issues.append('vertex list '+tic)
            for level,tag,reason in [('2','zup_sifra','county'),('3','opc_sifra','municipality')]:
                if not {a[1]for a in hits if a[0]==level and a[3]}&{q[tag]for q in jls}:issues.append(reason+' conflict')
            def units(level):return ' | '.join(a[2]for a in hits if a[0]==level and a[3])
            periods=' | '.join(str(t['datum_od'] or '?')+' – '+str(t['datum_do'] or '?')for t in arr(p,'koncesije'))
            vals.update(inspire=' | '.join(pairs),concessions=periods,jls_codes=' | '.join(q['zup_sifra']+'/'+q['opc_sifra']for q in jls),
                dgu_county=units('2'),dgu_municipality=units('3'),settlement=units('4'),vertex_check=tic,
                area_gap_ha=round(diff,6),n_vertices=len(native),gml_max_deg='%.4g'%gml_err,projection_max_deg='%.4g'%err,
                lon=lon,lat=lat,x=round(pin.x,4),y=round(pin.y,4),clearance_m=round(clearance,3),
                action='hold'if issues else'map',reason=' | '.join(issues))
            records.append(vals)
            poly[i]=g
            def compact(t):return json.dumps(t,separators=(',',':'),ensure_ascii=False)
            areas_rows.append(dict(site=vals['site'],feature=ft,epsg=3765,geometry=compact(geom),tocke=compact([dict(outer=points(u),holes=[points(t)for t in u['rupe']])for u in arr(p,'tocke')])if tic!='same'else'same',dgu_intersections=compact(hits)))
    assert not standard
    return records,leaves,areas_rows,poly

# Explicit links concern operation location only. Do not inherit output, activity or commodity from either side.
FAC="""35 27|GEO-5||Rovinj name, district, company and bauxite agree. Status differs.
36 22|FASSA||Kruševo field and settlement in Zadar, operator and bauxite agree. Inactive in USGS vs operating in MR.
34 31|||Knauf gypsum in Biskupija. Uzdolje and the Kosovo field need a documented link.
14 729|||Ston sea salt ponds outside this extraction scope.
22 355|KAMEN PLANO||Company and Plano suffix fit the Trogir area. Several operators and fields, need a quarry address.
23 46|INTERCAL||Company fits, county and reported product conflict. Ramljani is in Lika-Senj.
24 255|COLAS MINERAL|colas|Operator names Puča and its limestone aggregate. Two USGS entries, one quarry. County fits, field marker in Jasenice.
25 151|HOLCIM|plovanija|Holcim explicitly locates this limestone field in Buje, Istria. DGU agrees. Retain conflicting USGS Varaždin and status.
26 323 298|HOLCIM|ocura|Dolomite in operator description. Očura II is Holcim in Varaždin, not the USGS county of Istria. Also an older Očura field. Need the specific lease.
28 362|LIKA KAMEN||Operator lead only. Kosa Janjačka does not establish the Janjče connection.
49 152|HOLCIM|sumber|Holcim describes two limestone fields. Marker in Šumber, Istria, versus USGS Varaždin. Need the second extent.
50 137|HOLCIM|vranja|Holcim describes road and concrete limestone at Vranja in Istria, opened in 1948 and acquired in 2019. DGU agrees, USGS lists Varaždin.
29 843|KAMENOLOM BOJNA||Company and settlement agree. Both dimension stone entries conflict with the construction stone field. Need product or lease evidence.
30 331|KAMENOLOM MEĐURAČE||Company, named field, settlement, stone and county agree.
38 406|COLAS MINERAL|colas|The company identifies this gravel pit in Varaždin. DGU marker in Čičkovina. USGS stone is less specific than sand and gravel.
17 538|||Name and county, different holder. Need operator history.
18 101 559 139|||Multiple Plano operations. No specific Sprega connection here.
19 101 559 139|||Plano Lithos and operator need a lease reference.
20 160|SENIOR||Vrsine settlement and field, company, county and stone match.
21 76|BRAČKI KAMEN||Company and island only. Need a quarry or field name.
27|||No field assignment from Čavle alone.
31 49 357|KAMEN SIRAČ||Two candidates for this operator at Sirač.
39 118 123|KAMEN D.D.|kamen|Contact point in southern field. Northern field also exists.
40 135 50|KAMEN D.D.||Two Kamen fields at Marčana. No matching point in operator contact list.
41 146 127|KAMEN D.D.|kamen|Contact point inside Valtura-Ližnjan. Valtura alone names another holder.
42 139 101 559|KAMEN D.D.|kamen|Kamen contact point inside Stara Kava. Other Plano sites have different holders.
43 126 264|KAMEN D.D.|kamen|Point just outside Mironja II. DGU Podgora in Dubrovnik-Neretva conflicts with USGS Split-Dalmatia. Do not snap.
44 138|KAMEN D.D.|kamen|Operator point for Korenići in northern Kanfanar. Keep the field and trade names distinct.
45 147 626|KAMEN D.D.|kamen|Contact point in Selina IV. Selina I is separate.
46 119 121 138|KAMEN D.D.|kamen|Contact point in southern Kanfanar. Does not define the extent of all operations.
47|||Trade stone name and island alone insufficient.
48|||Need a Pašarin field-to-operator link."""
def key(a):return 'HRV'+str(a).zfill(4)
def site(i):return 'HRE-'+str(i)
PLACEMENTS={key(i):site(j)for i,j in [(35,27),(36,22),(24,255),(25,151),(50,137),(30,331),(38,406),(20,160),
    (39,118),(41,146),(42,139),(44,138),(45,147),(46,119)]}
def facilities(records,poly):
    from lxml.html import fromstring
    data=defaultdict(list)
    for t in tab('Vugg-Yearbook.csv'):
        if t['code']=='HR':data[t['facility']].append(t)
    reg={t['site']:t for t in records}
    fields=dict(rows(EP))
    contacts={}
    body=' '.join(fromstring(read('kamen.html').decode('utf8')).xpath('string(//body)').split())
    positions=re.findall(r'Quarry (\w+) Quarry .*?Croatia (\d+\.\d+), (\d+\.\d+)',body)
    assert len(positions)==7
    locate=Transformer.from_crs(4326,3765,always_xy=True)
    for ref,(name,lat,lon)in zip([46,45,44,39,43,42,41],positions,strict=True):
        p=Point(locate.transform(float(lon),float(lat)))
        hits=sorted((g.distance(p),i)for i,g in poly.items())
        contacts[key(ref)]=(name,lat,lon,*hits[0],hits[1][0])
    out=[]
    for line in FAC.splitlines():
        opts,company,source,reason=line.split('|')
        ref,*ids=map(int,opts.split())
        fid=key(ref)
        listing=data.pop(fid);f=listing[0]
        placed=PLACEMENTS.get(fid,'')
        company_name=''
        if company:
            company_name=json.loads(fields[ids[0]][0]['properties']['ovlastenik'])['naziv']
            assert company_name.upper().startswith(company)
        if placed:
            assert placed==site(ids[0])and company and reg[placed]['action']=='map'
        file=source+'.html'if source else ''
        contact=lat=lon=dist=second=''
        if source=='kamen':
            contact,lat,lon,d,i,d2=contacts[fid]
            dist=round(d,3);second=round(d2,3)
            assert i==ids[0]and (d==0 and d2>0)==bool(placed)
        out.append(dict(facility=fid,name=f['name'],operator=f['operator'],place=f['place'],status=f['status'],
            entries=' '.join(x['entry']for x in listing),material=' / '.join(' · '.join(filter(None,(x['commodity'],x['form'],x['descriptor'])))for x in listing),
            candidates=' '.join(map(site,ids)),first_holder=company_name,site=placed,reason=reason,
            file=file,locator=contact or source,lat=lat,lon=lon,gap_m=dist,second_m=second,
            operator_url=url(file)if file else '',operator_sha256=sha(file)if file else '',
            source=f['source'],as_of=f['currentness'],sha256=f['sha256']))
    assert not data
    return out

def assemble(refresh=False):
    cache=D/'check-au.json'
    if refresh or not cache.exists():cache.write_bytes(json.dumps(admin(),ensure_ascii=False).encode('utf8'))
    r,l,a,g=scan(json.loads(cache.read_bytes()))
    return dict(sites=r,limits=l,areas=a,facilities=facilities(r,g))
def register(put,links,table):
    data=assemble()
    for name,rows in data.items():table('Vugg-Adria-'+name+'.csv',rows)
    for r in data['sites']:
        if r['action']!='map':continue
        file='adria43/'+r['file']
        links[file]=r['url']
        put(r['site'],'HRE',r['lon'],r['lat'],'Croatia',r['municipality'],r['name'],'MR '+r['mr_status'],r['product'],'',
            'Registered extraction field','https://registri.nipp.hr/izvori/523',r['raw'],file=file,
            locator='JISMS '+r['feature']+' · Ministry of Economy · 2026-12-26',
            position='Inside the largest component. Field may be closed. No production inferred.')
    print('Croatia',Counter(r['action']for r in data['sites']))

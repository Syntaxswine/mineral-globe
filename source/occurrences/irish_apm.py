"""Two GSI inventories. Coordinates are ITM (EPSG:2157), areas are source shapes.
Do not join attributes between records, including those at identical positions.
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,csv,re,hashlib
from pyproj import Transformer
import shapely as sh

D=Path('portal81')
ROOT=Path('../..')
BASE='https://gsi.geodata.gov.ie/server/rest/services/Minerals/IE_GSI_Aggregate_Potential_Mapping_Pit_Quarry_Areas_Locations_IE26_ITM/'
LICENSE='https://data.gov.ie/dataset/aggregate-potential-mapping-ireland-roi-itm'
TO_LL=Transformer.from_crs(2157,4326,always_xy=True)
TO_ITM=Transformer.from_crs(4326,2157,always_xy=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def sig(x):return digest(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
def text(t):return ' '.join((t or '').split())
def read(file):return json.loads((D/file).read_bytes())
def link(lev,k):
    fields=['OBJECTID,ID,EAST,NORTH,MINLOCNO,TYPE,AGE,NOTES','OBJECTID,COUNTY,PORQ,COCOREF,SITENAME,STATUS,MINERAL,PROCESSING,PRODUCTS,DATASET,ACTIVEPER'][lev]
    return BASE+'FeatureServer/'+str(lev)+'/query?objectIds='+str(k)+'&outFields='+fields+'&returnGeometry=true&outSR=2157&f=pjson'

def source_files():
    # The MapServer returned attributes only, even though geometry was requested.
    # Verify against FeatureServer GeoJSON, including the non-contiguous IDs.
    for k in ['license.html','points.json','polys.json','pointids.json','polyids.json']:
        yield k
    for prefix,step,end in [('pt',2000,6175),('area',1000,20352)]:
        for i in range(0,end,step):
            for p in ['', 'g']:yield p+prefix+str(i)+'.json'

def items():
    for lev,prefix,step,num in [(0,'pt',2000,6175),(1,'area',1000,18607)]:
        layer=['point','poly'][lev]
        meta=read(layer+'s.json')
        assert meta['extent']['spatialReference']['wkid']==2157 and meta['copyrightText']=='Geological Survey Ireland'
        ids=read(layer+'ids.json')['objectIds']
        assert len(set(ids))==len(ids)==num
        seen=set()
        for start in range(0,max(ids),step):
            file=prefix+str(start)+'.json'
            a,b=read(file),read('g'+file)
            assert b['crs']['properties']['name']=='EPSG:2157'
            assert not a.get('exceededTransferLimit') and not b.get('exceededTransferLimit')
            expected=sorted(k for k in ids if start<k<=start+step)
            assert [r['attributes']['OBJECTID']for r in a['features']]==[r['id']for r in b['features']]==expected
            for r,f in zip(a['features'],b['features'],strict=True):
                v=r['attributes']
                w=f['properties']
                k=f['id']
                assert v.keys()==w.keys() and k==w['OBJECTID'] and k not in seen
                for name,x in v.items():
                    if name in ('EAST','NORTH'):assert abs(x-w[name])<1e-7
                    else:assert x==w[name]
                seen.add(k)
                q=sh.geometry.shape(f['geometry'])
                assert not q.is_empty
                if lev:assert q.geom_type in ('Polygon','MultiPolygon')
                else:assert q.geom_type=='Point' and q.distance(sh.Point(v['EAST'],v['NORTH']))<1e-7
                yield lev,k,v,q,file,sig(f)
        assert seen==set(ids)

def decision(lev,k,v,q):
    if not q.is_valid:return 'Invalid ring · no geometry repair'
    if lev and q.area<5:return 'Tiny area below 5 m² · review shape'
    if not lev and v['TYPE']=='ND':return 'Type undetermined'
    if lev and '?'in v['PORQ']:return 'Tentative type in source'
    note=' '.join(text(v.get(key))for key in ('STATUS','NOTES','MINERAL','PROCESSING','PRODUCTS'))
    if not lev and v['TYPE']=='Brickfields' or re.search(r'brick\s*field',note,re.I):
        return 'Brickfield · check for a distinct clay excavation'
    if not lev and k in (456,878,1141):return 'Proposal or exposure · extraction unverified'
    if lev and k==15111:return 'Possible slate waste rather than excavation'
    if not lev and k in (4371,4571,5295):return 'Current use or uncertain working only'
    if re.search('no trace|no sign (of (any|old|a |pit|qua)|from road)|not found\\.? *(date|$)',note,re.I):
        return 'Negative field note · retain in review'
    return ''

def material(lev,v):
    s=text(v['MINERAL']if lev else v['NOTES'])
    tag=s.lower().strip(' .')
    if not lev and tag=='osiextragravelpitspoints':return 'Gravel','Map class · OSI extra gravel pits'
    if lev and not s and 'Gravel Pits digitised' in v['DATASET']:return 'Gravel','Map class · OSI gravel pits'
    m=re.fullmatch(r'(?:old )?(sand and gravel|gravel|limestone gravel|sand|marl|clay|granite|limestone|black limestone|shale|sandstone|slate|basalt|marble|dolomite|quartzite|dolomitic limestone|gneiss|chalk|peat|flagstone)(?: (?:pits?|quarr(?:y|ies)))?',tag)
    if m:return m[1].capitalize(),('MINERAL' if lev else 'NOTES')+' · '+s
    return '',''

def register(put,links,table,records):
    assert 'https://creativecommons.org/licenses/by/4.0/' in (D/'license.html').read_text(encoding='utf8')
    urls={r['file']:r['url']for r in csv.DictReader((ROOT/'Vugg-Irish-sources.csv').open(encoding='utf-8-sig'))}if (ROOT/'Vugg-Irish-sources.csv').exists()else{}
    sources=[]
    for key in source_files():
        p=D/key
        cache=D/(key+'.url')
        url=cache.read_text('utf8')if cache.exists()else urls[key]
        assert url==LICENSE or url.startswith(BASE)
        links[p.as_posix()]=url
        sources.append(dict(file=key,sha256=digest(p.read_bytes()),bytes=p.stat().st_size,url=url))
    sites=[]
    allgeom={}
    areas={}
    points={}
    meta={}
    for lev,k,v,q,file,h in items():
        prefix,kind=('IAA',v['PORQ'])if lev else('IAP',v['TYPE'])
        site=prefix+'-'+str(k)
        why=decision(lev,k,v,q)
        title={'Q':'Quarry','P':'Pit'}.get(kind,kind)
        name=text(v.get('SITENAME'))or 'GSI '+title.lower()+' '+str(k)
        region=text(v.get('COUNTY'))
        age=text(v.get('ACTIVEPER')or v.get('AGE'))
        state=text(v.get('STATUS'))
        product,basis=material(lev,v)
        if why:product=basis=''
        pt=q.representative_point()if lev else sh.Point(v['EAST'],v['NORTH'])
        x,y=TO_LL.transform(pt.x,pt.y)
        x,y=round(x,8),round(y,8)
        assert -11<x<-5 and 51<y<56
        if lev and not why:assert q.contains(sh.Point(*TO_ITM.transform(x,y))),site
        reg=''if lev else int(v['ID'])
        minloc=int(v['MINLOCNO']) if v.get('MINLOCNO')is not None else ''
        dataset=text(v.get('DATASET'))
        url=link(lev,k)
        sites.append(dict(site=site,decision=why or 'Mapped',file=file,feature_sha256=h,
            gsi_id=reg,minloc=minloc,type=kind,name=name,county=region,period=age,status=state,dataset=dataset,
            commodity=product,scope=basis,east=round(pt.x,6),north=round(pt.y,6),lon=x,lat=y,
            area_m2=round(q.area,4)if lev and q.is_valid else '',url=url))
        allgeom[site]=q
        if why:continue
        outline=[]
        if lev:
            areas[site]=q
            # Preserve every exterior in decimetres relative to the interior point.
            for part in sh.get_parts(q):
                assert not part.interiors
                outline.append([[round(10*(e-pt.x)),round(10*(n-pt.y))]for e,n in part.exterior.coords])
        else:points[site]=pt
        detail=[age,dataset,reg,minloc,basis,round(pt.x,2),round(pt.y,2),round(q.area,2) if lev else 0,outline,[]]
        meta[site]=detail
        put(site,prefix,x,y,'Ireland',region,name,' · '.join(t for t in ('Survey record',age,state)if t),
            product,'',title,url,product,locator='GSI APM · layer '+str(lev)+' · OBJECTID '+str(k),
            file=(D/('g'+file)).as_posix(),position='ITM · '+('inside survey polygon'if lev else 'survey point'),
            irish=detail)
    assert len(sites)==24782
    directories={}
    with (ROOT/'Vugg-Ireland.csv').open(encoding='utf-8-sig',newline='')as f:
        for r in csv.DictReader(f):
            p=sh.Point(float(r['X_ITM']),float(r['Y_ITM']))
            directories.setdefault(r['site_id'],p)
    assert len(directories)==211
    for site,p in directories.items():
        assert p.distance(sh.Point(*TO_ITM.transform(records[site]['lon'],records[site]['lat'])))<0.02
        records[site]['irish']=meta[site]=['','', '', '', '',p.x,p.y,0,[],[]]
    tree=sh.STRtree(list(areas.values()))
    ids=list(areas)
    output=[]
    def edge(a,b,how,sep=0):
        output.append(dict(left=a,right=b,test=how,metres=round(sep,3)))
        for u,w in [(a,b),(b,a)]:
            meta[u][-1].append([w,how,round(sep,1),records[w]['name']])
    for site,p in (points|directories).items():
        for i in sorted(tree.query(p,predicate='intersects')):
            key=ids[i]
            if areas[key].contains(p):edge(site,key,'Inside',areas[key].boundary.distance(p))
            else:edge(site,key,'On boundary')
    for group in (areas,points):
        same=defaultdict(list)
        for site,geom in group.items():
            for prev in same[geom]:edge(prev,site,'Identical geometry')
            same[geom].append(site)
    pids=list(points)
    pTree=sh.STRtree(list(points.values()))
    for site,p in directories.items():
        for i in sorted(pTree.query(p,predicate='dwithin',distance=100)):
            edge(site,pids[i],'Point within 100 m',points[pids[i]].distance(p))
    table('Vugg-Irish-sources.csv',sources)
    table('Vugg-Irish-register.csv',sites)
    table('Vugg-Irish-links.csv',output)
    table('Vugg-Irish-shapes.csv',[dict(site=k,wkt=sh.to_wkt(q,rounding_precision=4))for k,q in allgeom.items()if k.startswith('IAA-')])
    print('GSI',len(areas),len(points),len(output),Counter(r['decision']for r in sites))

"""Myanmar Yearbook facilities and explicitly cited tanks. No spatial assignment of orphans."""
from sw_asia import b,j,D,fp,url,check
import sw_asia,json,struct,io,zipfile,re
from collections import Counter
import pyogrio,shapely as sh,numpy as np
from pyproj import Geod
G=Geod(ellps="WGS84")
DOI='https://doi.org/10.5066/P1BSFNQ2'
BASE='REELeachTanks_20250912'
HOLD={321,323,324,337,339,341,345,346,349,351,352,353,354,355,356,357,358,360,361,362,363,364,365,367,368,369,370,371,372,373,376,377}
CROSS={'MMR0094':'IPP-MMR068','MMR0098':'IPP-MMR011','MMR0055':'IPP-MMR058'}
REVIEW="""AFG0010 AFG032
AFG0003 AFG039
IND0353 IND202
IND0811 IND218
IND0046 IND230
IND0572 IND267
IND0793 IND275
IND0354 IND381
IDN0084 IDN008
IDN0079 IDN055
IDN0088 IDN062
IDN0085 IDN106
IDN0046 IDN188
IRN0094 IRN002
IRN0139 IRN055
IRN0097 IRN065
IRN0229 IRN083
IRN0014 IRN100
IRN0135 IRN193
IRN0099 IRN214
IRN0230 IRN236
IRN0095 IRN257
IRN0231 IRN273
IRN0182 IRN289
IRN0181 IRN290
PRK0036 PRK003
PRK0042 PRK092
PRK0053 PRK116
LAO0026 LAO003
PAK0007 PAK072"""
SW={a:'SWA-'+z for a,z in (s.split()for s in REVIEW.splitlines())}
PLACE={**CROSS,**SW,**{f'MMR{i:04}':f'KRE-{i}' for i in range(101,379)if i not in HOLD}}
FILES=('sbdl.zip','sbarc.json','mimu.zip','mmgeo.geojson','my24.pdf','geo.json','hdx.json')
def hits(points):
 m,_,regions,adm=pyogrio.raw.read(b('mimu.zip'),layer="mmr_admin3")
 attrs=dict(zip(m['fields'],adm))
 mm={}
 for i,k in zip(*sh.STRtree(sh.from_wkb(regions)).query(points,predicate='within')):
  assert i not in mm
  mm[i]=tuple(attrs[f][k]for f in ('adm1_name','adm2_name','adm3_name','adm3_pcode'))
 gm={}
 for ft in json.loads(b('mmgeo.geojson'))['features']:
  s=ft['properties']['shapeISO']
  for i in np.flatnonzero(sh.within(points,sh.from_geojson(json.dumps(ft['geometry'])))):gm[i]=s
 return mm,gm

def read():
    with zipfile.ZipFile(D/'sbdl.zip')as src:
        f=BASE+'.shp.zip'
        p=src.read(f)
        check('sbarc',f,p)
        xml=BASE+'_metadata.xml'
        check('sbarc',xml,src.read(xml))
    with zipfile.ZipFile(io.BytesIO(p))as z:binary=z.read(BASE+'.shp')
    meta,ids,geo,v=pyogrio.raw.read(p,return_fids=True)
    assert meta['crs']=='EPSG:4326' and list(ids)==list(range(9744))
    pts=sh.from_wkb(geo)
    mm,gm=hits(pts)
    offset=100
    out={}
    for n,(pt,r) in enumerate(zip(pts,zip(*v),strict=True),1):
        record,words=struct.unpack_from('>ii',binary,offset)
        typ,x,y=struct.unpack_from('<idd',binary,offset+8)
        assert (record,words,typ,x,y)==(n,10,1,pt.x,pt.y)
        offset+=8+2*words
        d=dict(zip(meta['fields'],r))
        assert abs(d['Longitude']-x)<5.1e-10 and abs(d['Latitude']-y)<5.1e-10
        a,c,t,pc=mm.get(n-1,('','','',''))
        out[n]=dict(number=n,fid=n-1,country=d['ADM0'],iso=d['ADM0_ISO'],state=d['ADM1'],state_id=d['ADM1_ISO'],
            lon=x,lat=y,dbf_lon=d['Longitude'],dbf_lat=d['Latitude'],confidence=d['Confidence'],imagery=d['Source'],
            observed=str(d['ObsDate']),year=int(d['ObsYear']),mimu_state=a,district=c,township=t,pcode=pc,
            gb_state=gm.get(n-1,''),facility='',reference='',url=DOI,sha256=fp('sbdl.zip'))
    assert offset==len(binary)
    import yearbook
    pts=[[r['lon'],r['lat'],'',r['country'],'','','',i]for i,r in out.items()]
    _,changes,_=yearbook.spatial(pts,[dict(source_label='Burma',code='MM'),dict(source_label='China',code='CN')])
    for i,r in out.items():r['natural_earth']=changes.get(i,{'CHN':'CN','MMR':'MM'}[r['iso']])
    return out
def distances(tanks,nums):
    x,y=np.array([(tanks[n]['lon'],tanks[n]['lat'])for n in nums]).T
    a,c=np.triu_indices(len(nums),1)
    d=np.zeros((len(nums),len(nums)))
    if len(a):d[a,c]=G.inv(x[a].tolist(),y[a].tolist(),x[c].tolist(),y[c].tolist())[2]
    return d+d.T
def clusters(d,m):
    seen=set()
    count=0
    for i in range(len(d)):
        if i in seen:continue
        count+=1
        stack=[i]
        while stack:
            k=stack.pop()
            if k in seen:continue
            seen.add(k)
            stack.extend(j for j in np.flatnonzero(d[k]<=m)if j not in seen)
    return count
RX=r'Active since (\d+)\. Consisted of (\d+) pits? across (\d+) clusters? \(sites ([\d, ]+) based on Padilla and Lederer, 2025\)\.'
def collect():
    import yearbook
    tanks=read()
    page=[(i,n)for i,s in enumerate(j('my24-text'),1)for n in re.findall(r'Site \d+ in (?:Kachin|Shan) State',s)]
    groups=[]
    y=[r for r in yearbook.entries() if 'Padilla'in r['location_footnote']]
    for r,(p,title) in zip(y,page,strict=True):
        f=r['facility']
        assert r['name']==title and r['country']=='Burma' and r['commodity']=='Rare earths'
        since,count,reported,raw=re.match(RX,r['location_footnote']).groups()
        nums=list(map(int,raw.split(', ')))
        for i in nums:
            a=tanks[i]
            assert not a['facility'] and a['state']==r['division'] and a['iso']=='MMR'
            a['facility']=f
        current=[i for i in nums if tanks[i]['year']<=2024]
        assert len(current)==int(count) and min(tanks[i]['year']for i in nums)==int(since)
        d=distances(tanks,current)
        shifted=[n+1 for n in nums]
        conf=Counter(tanks[n]['confidence']for n in current)
        candidates=[(d[k].sum(),i)for k,i in enumerate(current)if tanks[i]['confidence']=='High']
        ref=min(candidates)[1]if candidates else ''
        assert bool(ref)==bool(r['site'])
        if ref:tanks[ref]['reference']=r['site']
        mm=sum(not tanks[i]['mimu_state'].startswith(r['division'])for i in nums)
        gb=sum(tanks[i]['gb_state']!=tanks[i]['state_id']for i in nums)
        if ref:assert not mm and not gb
        groups.append(dict(facility=f,site=r['site'],name=title,state=r['division'],status=r['status'],since=int(since),
            pits=int(count),clusters=int(reported),numbers=raw,cited=len(nums),through_2024=len(current),later=len(nums)-len(current),
            high=conf['High'],medium=conf['Medium'],low=conf['Low'],ref=ref,lon=tanks[ref]['lon']if ref else'',lat=tanks[ref]['lat']if ref else'',
            decision='Tank reference'if ref else 'No high confidence'+(' · boundary conflict'if mm or gb else''),
            single25=clusters(d,25),single250=clusters(d,250),span_m=round(d.max(),2),
            mimu_conflicts=mm,gb_conflicts=gb,ne_conflicts=sum(tanks[i]['natural_earth']!='MM'for i in nums),
            fid_state=int(all(tanks[i]['state']==r['division']for i in shifted)),
            fid_since=min(tanks[i]['year']for i in shifted),fid_span_m=round(distances(tanks,shifted).max(),2),
            entry=r['entry'],record=r['record'],sha256=r['sha256'],yearbook=r['source'],print_page=p,
            pdf=url('my24.pdf')+'#page='+str(p),url=DOI))
    return groups,list(tanks.values())
def register(put,links,table):
    sw_asia.register(put,links,table)
    groups,tanks=collect()
    table('Vugg-Kachin-groups.csv',groups)
    table('Vugg-Kachin-tanks.csv',tanks)
    for f in FILES:links['kachin53/'+f]=url(f)
    for r in groups:
        if not r['site']:continue
        put(r['site'],'KRE',r['lon'],r['lat'],'Burma',r['state'],r['name'],r['status']+' · 2024 yearbook',
            'Rare earths','','Cited tank · reference only',DOI,'Rare earths',file='kachin53/sbdl.zip',
            locator=r['facility']+' · '+BASE+'.shp · record '+str(r['ref']),
            position='High-confidence tank by 2024. Facility reference only.',kre=r['facility'])

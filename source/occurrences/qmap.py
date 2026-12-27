"""Replay both GNS services. Keep the Chatham projection separate from NZTM."""
import json,math
from pathlib import Path
from pyproj import Transformer,Geod
from collections import Counter

ENDPOINTS={
    "main11": "https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/11",
    "isles1009": "https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_CI/FeatureServer/1009",
    "wms11": "https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_WMS/MapServer/11",
    "wms1009": "https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_WMS/MapServer/1009"
}
BASE=Path('lagoon39')
# Conservative search vocabulary. Keep original codes even where we provide a gloss.
WORDS=dict(Agg='Aggregate',Lst='Limestone',Au='Gold',Ag='Silver',As='Arsenic',
           Cr='Chromium',Cu='Copper',Fe='Iron',Hg='Mercury',Mn='Manganese',Pb='Lead',
           Sb='Antimony',Sn='Tin',Ti='Titanium',V='Vanadium',W='Tungsten',Zn='Zinc',
           Zr='Zirconium',SandSi='Silica sand',Pum='Pumice',Lig='Lignite',
           Serp='Serpentine',Rrap='Riprap',Dim='Dimension stone')
CLASSES={'pit','mine','quarry','dredge','dredge/pit'}
def layer(k,epsg,links):
    def read(tail,query):
        p=BASE/(k+tail+'.json')
        links[p.as_posix()]=ENDPOINTS[k]+query
        return json.loads(p.read_bytes())
    meta=read('','?f=pjson')
    ids=read('-ids','/query?where=1%3D1&returnIdsOnly=true&f=json')['objectIds']
    raw=read('-all','/query?where=1%3D1&outFields=*&returnGeometry=true&orderByFields=objectid&f=json')
    assert raw['spatialReference']['wkid']==epsg and not raw.get('exceededTransferLimit')
    rows=[(t['attributes'],t['geometry']) for t in raw['features']]
    assert sorted(set(ids))==[r['objectid'] for r,p in rows] and len(ids)==len(rows)
    assert all(set(p)=={'x','y'} for r,p in rows)
    assert meta['id']==int(''.join(v for v in k if v.isdigit()))
    return rows

def register(put,links,table):
    audit=[]
    for key,other,reg,crs,prefix in [('main11','wms11','Mainland',2193,'M'),('isles1009','wms1009','Chatham Islands',3793,'C')]:
        fs=layer(key,crs,links)
        ms=layer(other,3851,links)
        web={a['featureid']:(a,p) for a,p in ms}
        assert len(web)==len(ms)
        proj=Transformer.from_crs(crs,3851,always_xy=True)
        to_world=Transformer.from_crs(crs,4326,always_xy=True)
        for row,p in fs:
            x,y=p['x'],p['y']
            lon,lat=map(lambda v:round(v,6),to_world.transform(x,y))
            if prefix=='M':assert 165<lon<180 and -48<lat<-34
            else:assert -177.5<lon<-175 and -45<lat<-43
            oid=row['objectid']
            k=prefix+str(oid)
            pair=web.pop(row['featureid'],None)
            gap=''
            if pair:
                attrs,q=pair
                assert attrs==row
                gap=round(math.dist(proj.transform(x,y),(q['x'],q['y'])),8)
                assert gap<.001
            include=row['typeclass'] in CLASSES and row['typename']!='mineral locality'
            url=ENDPOINTS[key]+'/query?objectIds='+str(oid)+'&outFields=*&f=pjson'
            code='NZQ-'+k if include else ''
            assert row['posacc_m']==500
            raw=row['commodity']
            terms=[WORDS.get(v.strip(),v.strip()) for v in raw.split(',')]
            audit.append(dict(ref=k,site=code,region=reg,epsg=crs,east=x,north=y,
                longitude=lon,latitude=lat,decision='mapped working class' if include else 'no qualifying working type',
                check_m=gap,display_service='matched' if pair else 'not returned',search=', '.join(terms),url=url,**row))
            if not include:continue
            assert pair
            kind=row['typename']
            title='QMAP '+k+' · '+kind
            put(code,'NZQ',lon,lat,'New Zealand',reg,title,'Mapped · '+kind,terms[0],', '.join(terms[1:]),
                row['typeclass'],url,raw,file=(BASE/(key+'-all.json')).as_posix(),locator='GNS 2023 · '+reg+' · objectid '+str(oid),
                qmap=[row['featureid'],row['source'],row['gname'],row['gmapsym'],row['captdate'],row['gstratlex']])
        assert not web
    assert len(audit)==len({r['featureid'] for r in audit})==1857
    assert sum(bool(r['site']) for r in audit)==1117
    table('Vugg-QMAP-resources.csv',audit)
    return dict(excluded=dict(Counter(r['typename'] for r in audit if not r['site'])),
                hidden=[r['ref'] for r in audit if r['check_m']==''],max_gap=max(r['check_m'] for r in audit if r['check_m']!=''))

def compare(rows,table):
    nz=[r for r in rows if r[3]=='New Zealand']
    assert len(nz)==7146
    geod=Geod(ellps='WGS84')
    out=[]
    # Only QMAP-to-QMAP and QMAP-to-other pairs enter this register.
    for i,a in enumerate(nz):
        if not a[7].startswith('NZQ-'):continue
        for k,b in enumerate(nz):
            if k<=i and b[7].startswith('NZQ-'):continue
            if abs(a[1]-b[1])>.005:continue
            dist=geod.inv(a[0],a[1],b[0],b[1])[2]
            if dist>500:continue
            x,y=(a,b) if a[7].startswith('NZQ-') else (b,a)
            out.append(dict(site=x[7],candidate=y[7],other_label=y[2],metres=round(dist,2),
                materials=x[4],other_materials=y[4],comparison='within QMAP' if y[7].startswith('NZQ-') else 'another inventory',
                status='proximity only'))
    out.sort(key=lambda r:(r['site'],r['metres'],r['candidate']))
    table('Vugg-QMAP-neighbours.csv',out)
    return out

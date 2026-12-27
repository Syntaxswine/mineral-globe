"""One tracker ID can contain unrelated mines, two phases, or two fields of a mine."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from sary import ROOT,pack,sha,tab
import forge,re
D=Path(__file__).resolve().parent/'taiga50'
def read(f):return (D/f).read_bytes()
@lru_cache(None)
def fp(f):return sha(read(f))
@lru_cache(None)
def url(f):return read(f+'.url').decode().strip()
def clean(s):return ' '.join(s.split())
# GCMT feature ordinal and external source. The parent remains unplaced.
SITES=[
 ('M3324',930,'Severnaya · Urgalugol','Khabarovsk','Two operations','4.0','Underground','Urgalugol','cheg.html','MO-27-12-2021-12',
  'Chegdomyn district. Operating row only. The 0.9 Mt/y proposal at the same point adds no marker.'),
 ('M3324',6871,'Severnaya · Vorkuta','Komi','Two operations','','Underground','Vorkutaugol','vork.html','MO-18-11-2022-8',
  'Severny settlement. Closed in tracker. Waste reclamation is separate from the date of closure. Block 2 remains separate.'),
 ('M0173',533,'Baiyinhua No. 4 · underground phase II','Inner Mongolia','One mine, two phases','8.0','Underground','Inner Mongolia Baiyinhua','bai3.html','Local safety register · 2',
  'Use method and scale. The English tracker name says Surface even on the underground row.'),
 ('M0173',810,'Baiyinhua No. 4 · surface','Inner Mongolia','One mine, two phases','5.0','Surface','Inner Mongolia Baiyinhua','bai3.html','Local safety register · 4',
  'Open pit. Local register lists lignite. The five corner coordinates are masked in the plan.'),
 ('M1188',1196,'Qipanjing · west','Inner Mongolia','One license, two mines','3.0','Underground','Guoneng Mengxi','qip.pdf','§5.3.1 · PDF 57–58',
  'Capacity and western position agree. Start year 2009 in tracker, production in 2008 in report.'),
 ('M1188',2575,'Qipanjing · east','Inner Mongolia','One license, two mines','1.2','Underground','Guoneng Mengxi','qip.pdf','PDF 48–49 · Fig. 5-2',
  'Eastern field, formerly Suhaitu. Its main inclined shaft is on the western industrial site.')]
def sites():
    from pyproj import Geod
    events={int(r['ordinal']):r for r in tab('Forge-events') if r['layer']=='GCMT'}
    geod=Geod(ellps='WGS84')
    for code,n,name,region,kind,cap,method,op,file,where,note in SITES:
        r=events[n]
        assert r['project']==code and r['division']==region and r['capacity']==cap and r['mine_type']==method and op in r['owner']
        iso={'Russia':'RU','China':'CN'}[r['country']]
        assert r['point_iso']==iso and r['status'] in ('operating','closed')
        other,=[i for p,i,*_ in SITES if p==code and i!=n]
        k='GCO-'+code[1:]+'-'
        mate=events[other]
        km=geod.inv(*[float(t[z])for t in (r,mate)for z in ('lon','lat')])[2]/1000
        yield dict(site=k+str(n),project=code,ordinal=n,other=k+str(other),separation_km=round(km,3),
            country=r['country'],iso=iso,division=region,name=name,classification=kind,reported_name=r['name'],
            local_name=r['other'],owner=r['owner'],method=method,capacity=cap,unit=r['capacity_unit'],status=r['status'],
            lon=r['lon'],lat=r['lat'],accuracy='Unspecified in GCMT',scope=note,file=file,locator=where,url=url(file),
            sha256=fp(file),positions=forge.url('gcmt.geojson'),positions_sha256=forge.fp('gcmt.geojson'))
def register(put,links,table):
    data=list(sites())
    table('Vugg-Taiga-sites.csv',data)
    for r in data:
        put(r['site'],'GCO',float(r['lon']),float(r['lat']),r['country'],r['division'],r['name'],r['status'],'Coal','',
            'Global Energy Monitor · GCMT August 2026 · individual feature',r['url'],'Coal',file='forge49/gcmt.geojson',
            locator=r['project']+' · GeoJSON feature '+str(r['ordinal'])+' · '+r['locator'],
            position='Operation reference · precision unspecified. '+r['scope'],project=r['project'])

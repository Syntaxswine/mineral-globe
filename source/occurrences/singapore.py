"""Historical Singapore quarry references. Run in source/occurrences.

A site point is an interior reference to a modern landscape feature. The
current water or meadow is never interpreted as a historical pit boundary.
Keep this ODbL adaptation separable from the independent written evidence.
"""
from pathlib import Path
from hashlib import sha256,md5
import csv,datetime,json,re,zlib
D=Path('portal80')
ROOT=Path('../..')
def sha(p):return sha256(p.read_bytes()).hexdigest()
def url(name):
    p=D/(name+'.url')
    if p.exists():return p.read_text(encoding='utf8').strip()
    with (ROOT/'Vugg-regional-sources.csv').open(encoding='utf-8-sig',newline='')as f:
        for r in csv.DictReader(f):
            if r['file']==(D/name).as_posix():return r['input_or_query']
    # Standalone deposit studies have a separate public source register.
    with (ROOT/'Vugg-Straits-sources.csv').open(encoding='utf-8-sig',newline='')as f:
        return next(r['url'] for r in csv.DictReader(f) if r['file']==name)
def page(name,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/name))as f:
        return ' '.join(f[n-1].get_textpage().get_text_range().split())

# Key, typed OSM ID, expected name, display, district, product, scope, source, locator, outcome.
# The scenic guide's general industry description cannot identify every rock sold.
records=[
(2,'w22733434','Little Guilin','Little Guilin · Gammon','Bukit Batok','Stone','Granite industry context. Gombak Norite exposed.','btmap.pdf','Scenic Quarries · stop 2','Lake'),
(3,'w111346951','Poh Kim Quarry','Poh Kim Quarry','Bukit Batok','Granite','Named as Poh Kim Granite Quarry in the guide.','btmap.pdf','Scenic Quarries · stop 3','Lake'),
(4,'w1117605094','Quarry Wetland','Sin Seng Quarry','Rifle Range','Stone','Granite industry context only.','btmap.pdf','Scenic Quarries · stop 4','Wetland'),
(5,'w43548818','Hindhede Quarry','Hindhede Quarry','Bukit Timah','Granite','Regional granite quarry history.','bukit.pdf','Bukit Timah · pp. 61–62','Rain-filled lake'),
(7,'r17589100','Singapore Quarry','Singapore Quarry','Dairy Farm','Granite','Regional granite quarry history.','bukit.pdf','Bukit Timah · pp. 61–62','Rain-filled lake'),
(8,'w435009957','Dairy Farm Quarry Meadow','Dairy Farm Quarry','Dairy Farm','Granite','Regional granite quarry history.','bukit.pdf','Bukit Timah · pp. 61–62','Filled ground · meadow'),
(11,'w54710580','Pekan Quarry','Pekan Quarry','Pulau Ubin','Granite','Heritage account names the source.','pekan.html','Heritage trail · Uses of Pekan Quarry','Lake'),
(12,'w54710390','Ketam Quarry','Ketam Quarry','Pulau Ubin','Granite','Aik Hwa · island granite account.','ubin.html','NParks · Ketam Quarry','Lake'),
(13,'w54710402','Kekek Quarry','Kekek Quarry','Pulau Ubin','Granite','Island granite industry context.','island.pdf','NParks · northern Kekek label','Lake'),
(14,'w54675465','Ubin Quary','Ubin Quarry','Pulau Ubin','Granite','Island granite industry context.','island.pdf','NParks · south of Kekek','Lake'),
(15,'w54710433','Balai Quarry','Balai Quarry','Pulau Ubin','Granite','Island granite industry context.','island.pdf','NParks · eastern Balai label','Lake'),
(21,'w20250182','Bedok Reservoir','Bedok Reservoir · former sand quarry','Tampines','Sand','Former sand excavation converted to a reservoir.','tamp.pdf','Tampines · pp. 34–36','Reservoir'),
(22,'w34900239','Tampines Quarry','Tampines Quarry','Tampines','Sand','Avenue 10 · reported depth is approximate.','tamp.pdf','Tampines · pp. 34–36','Rain-filled lake'),
(31,'w382887345','Seng Chew Quarry','Seng Chew Quarry','Bukit Batok','','Historical quarry name only. Product unverified.','sg.osm.pbf','Mapped lake and GeoNames 1882550','Lake')]
holds={
 'w54717647':'Petai · separate mapped water. Separate quarry identity needs a field source.',
 'r17085845':'Generic quarry name alone cannot identify Seng Kee.',
 'w252392177':'Generic quarry name alone cannot identify Seng Kee.',
 'w20250876':'Sand stockpile label. Extraction at this location unproven.',
 'w477932713':'Company address alone cannot locate extraction.'}
def geometry():
    import pyogrio as pg,shapely as sh
    from pyproj import Transformer
    path=D/'sg.osm.pbf'
    assert sha(path)=='4ee466c2581ff8fb9680593ac2353250ca2c53a45f3daad371699e79ec68fe69'
    b=path.read_bytes()
    assert md5(b).hexdigest()+' Singapore.osm.pbf'in (D/'sg.sum').read_text()
    # HeaderBlock field 32 in this snapshot is the last field.
    header=zlib.decompress(b[b.index(b'x\x9c',0,80):150])
    t=header.split(b'\x80\x02')[-1]
    assert len(t)==5
    utc=datetime.datetime.fromtimestamp(sum((x&127)<<(7*i)for i,x in enumerate(t)),datetime.timezone.utc).isoformat()
    assert utc=='2026-12-26T00:00:00+00:00'
    proj=Transformer.from_crs(4326,3414,always_xy=True).transform
    wanted={r[1]for r in records}|set(holds)|{'r2243165'}
    _,_,g,a=pg.raw.read(str(path),layer='multipolygons',columns=['osm_id','osm_way_id','name','landuse','natural','other_tags'],bbox=(103.58,1.20,104.11,1.49))
    sg={}
    for i,(r,w)in enumerate(zip(a[0],a[1])):
        key='w'+w if w else 'r'+r
        if key not in wanted:continue
        q=sh.from_wkb(g[i])
        assert q.is_valid and not q.is_empty and key not in sg
        tags=a[5][i]or''
        old=re.search('"old_name"=>"([^"]+)"',tags)
        pt=q.representative_point()
        x,y=round(pt.x,7),round(pt.y,7)
        assert q.contains(sh.Point(x,y))
        sg[key]=dict(osm=key,name=a[2][i]or'',old_name=old[1] if old else '',
            natural=a[4][i]or'',landuse=a[3][i]or'',lon=x,lat=y,
            modern_m2=round(sh.transform(q,proj,interleaved=False).area),utc=utc,
            geometry_sha256=sha256(g[i]).hexdigest(),
            link='https://www.openstreetmap.org/'+('way/'if w else 'relation/')+(w or r)+'/history')
        if key=='r2243165':island=q
    assert set(sg)==wanted
    assert {k for k,v in sg.items()if k!='r2243165' and island.contains(sh.Point(v['lon'],v['lat']))}=={r[1]for r in records if r[4]=='Pulau Ubin'}|{'w54717647'}
    assert sg['w22733434']['old_name']=='Gammon Quarry'and sg['w1117605094']['old_name']=='Sin Seng Quarry'
    del sg['r2243165']
    return sg

def register(put,links,table):
    geom=geometry()
    files=['sg.osm.pbf','sg.sum','btmap.pdf','bukit.pdf','tamp.pdf','island.pdf','roots.pdf','ubin.html','pekan.html','rifle.html','map.html']
    for f in files:links[(D/f).as_posix()]=url(f)
    for f,n,text in [('btmap.pdf',1,'Poh Kim Granite Quarry'),('bukit.pdf',65,'filled with rainwater'),('tamp.pdf',20,'Tampines Avenue 10'),('roots.pdf',2,'Pekan Quarry was opened in 1947')]:
        assert text in page(f,n)
    sites=[]
    out=[]
    for n,key,expected,site,area,product,scope,file,locator,after in records:
        r=geom[key]
        assert r['name']==expected
        ident='SNG-'+str(n)
        pg={'bukit.pdf':65,'tamp.pdf':20,'btmap.pdf':1,'island.pdf':1}.get(file)
        src=url(file)+'#page='+str(pg) if pg else r['link'] if n==31 else url(file)
        sites.append(dict(site=ident,name=site,area=area,commodity=product,scope=scope,landscape=after,source=file,locator=locator,url=src))
        out.append(dict(site=ident,**r,decision='Modern feature reference'))
        put(ident,'SNG',r['lon'],r['lat'],'Singapore',area,site,'Historical reference · '+after,product,'','Quarry',src,scope,
            position='Interior of modern '+after.lower()+'. Historical limit unknown.',
            locator=locator,file=(D/file).as_posix(),sg=[key,after,r['modern_m2'],r['link']])
    for key,message in holds.items():out.append(dict(site='',**geom[key],decision=message))
    assert len(sites)==14 and len(out)==19
    table('Vugg-Straits-quarries.csv',sites)
    table('Vugg-Straits-features.csv',out)

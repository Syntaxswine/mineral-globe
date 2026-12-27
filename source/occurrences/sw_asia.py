"""USGS SWAsia, 2022. Keep the delivered field names and original feature geometry."""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import re,hashlib,subprocess,tempfile,zipfile,json
from sary import tab,sha,ROOT
from forge import clean
import pyogrio,shapely as sh
D=Path(__file__).resolve().parent/'kachin53'
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode().strip()
def j(k):return json.loads(b(k+'.json'))
@lru_cache(None)
def fp(f):return sha(b(f))
SWA='SI_SWAsia_GIS_Data-Level_LayerPackages.zip'
DOI='https://doi.org/10.5066/P9OCRYYO'
LAYER='SWA_Mineral_Facilties'  # sic, within SWA_Mineral_Facilities.lpkx
def check(k,name,data):
    r,=[x for x in j(k)['files']if x['name']==name]
    assert len(data)==r['size'] and r['checksum']=={'type':'MD5','value':hashlib.md5(data).hexdigest()}
def rows():
    check('sw0',SWA,b(SWA))
    with zipfile.ZipFile(D/SWA) as z,tempfile.TemporaryDirectory(dir=D)as tmp:
        f=Path(tmp)/'sw.7z'
        f.write_bytes(z.read('SWA_Mineral_Facilities.lpkx'))
        subprocess.run(['tar','-xf',str(f),'-C',tmp,'p20'],check=True)
        gp,=(Path(tmp)/'p20').glob('*.gdb')
        meta,ids,geo,cols=pyogrio.raw.read(gp,layer=LAYER,return_fids=True)
    assert meta['crs']=='EPSG:4326' and len(ids)==2139
    for fid,pt,values in zip(ids,geo,zip(*cols),strict=True):
        yield int(fid),sh.from_wkb(pt),dict(zip(meta['fields'],values))
def collect():
    import yearbook,kukulbey
    tally=Counter()
    lines=[]
    for fid,p,r in rows():
        typ=r['FeatureTyp']
        tally[typ]+=1
        if 'Mines and Quarries' not in typ.split('; '):continue
        uid=r['FeatureUID']
        assert re.fullmatch('[A-Z]{3}[0-9]+',uid)
        lines.append(dict(entry='SWA'+str(fid),feature=fid,uid=uid,label=r['Label1']or'',country=r['Country'],kind=typ,
            name=clean(r['FeatureNam']),commodity=clean(r['DsgAttr02']),form=clean(r['DsgAttr03']),status=r['LocOpStat'],
            operator=clean(r['OperateNam']),division=clean(r['ADM1']),place=clean(r['MemoLoc']),
            lon=float(r['Longitude']),lat=float(r['Latitude']),x=p.x,y=p.y,accuracy=r['LocConfid'],
            location_ref=clean(r.get('LocSource1')),references=clean(r['InfSource1']),
            file=SWA,sha256=fp(SWA),url=DOI))
    labels={v:key for key,v in kukulbey.aliases.items()}
    world=[dict(source_label=labels.get(v['code'],v['name']),code=v['code'])for v in kukulbey.coverage([])]
    labels={v['source_label']:v['code']for v in world if v['source_label']}
    pts=[[r['lon'],r['lat'],r['name'],r['country'],'','','',r['entry']]for r in lines]
    _,changes,_=yearbook.spatial(pts,world)
    groups=defaultdict(list)
    for r in lines:
        r['iso']=labels[r['country']]
        r['point_iso']=changes.get(r['entry'],r['iso'])
        groups[r['uid']].append(r)
    def join(g,s,sep=' | '):return sep.join(dict.fromkeys(str(r[s])for r in g if r[s]))
    data=[]
    for uid,g in groups.items():
        r=g[0]
        assert len({x['country']for x in g})==1
        points={(x['lon'],x['lat'])for x in g}
        verdict=('Competing positions' if len(points)>1 else 'Attribute conflict' if any(
            max(abs(x['lon']-x['x']),abs(x['lat']-x['y']))>1e-6 for x in g)
            else 'Check country' if r['iso']!=r['point_iso']else 'Map')
        site='SWA-'+uid if verdict=='Map' else ''
        data.append(dict(uid=uid,site=site,country=r['country'],iso=r['iso'],name=join(g,'name'),kind=join(g,'kind'),
            commodity=join(g,'commodity',', '),status=join(g,'status'),operator=join(g,'operator'),division=join(g,'division'),
            place=join(g,'place'),accuracy=join(g,'accuracy'),decision=verdict,rows=len(g),positions=len(points),
            lon=r['lon'] if site else '',lat=r['lat'] if site else '',entries=join(g,'entry'),url=DOI))
    return dict(sites=data,features=lines,screen=[dict(category=t,count=n,scope='Screen'if 'Mines and Quarries'in t else 'Exclude',url=DOI)for t,n in tally.items()])
def register(put,links,table):
    d=collect()
    for k,rows in d.items():table('Vugg-Kachin-'+k+'.csv',rows)
    links['kachin53/'+SWA]=url(SWA)
    for r in d['sites']:
        if not r['site']:continue
        scope='USGS SWAsia · 2022 release · '+('approximate'if 'A'in r['accuracy']else 'source exact')+' · facility reference only'
        put(r['site'],'SWA',r['lon'],r['lat'],r['country'],r['division'],r['name'],r['status'],r['commodity'],'',
            r['kind'],DOI,r['commodity'],file='kachin53/'+SWA,locator=LAYER+' · '+r['uid'],
            position=scope,accuracy=r['accuracy'],locality=r['place'])

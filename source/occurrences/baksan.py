"""USGS China and Indo-Pacific operations. The yearbook has its own ID namespace."""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import re,hashlib,subprocess,tempfile,zipfile
from sary import tab,pack,sha,ROOT
from forge import clean
import json
D=Path(__file__).resolve().parent/'baksan51'
def read(f):return (D/f).read_bytes()
def url(f):return read(f+'.url').decode().strip()
@lru_cache(None)
def fp(f):return sha(read(f))
def files(k):return json.loads(read('cn.json' if k=='CHN' else 'ind.json'))['files']
SRC={'CHN':('CNP','2022-08-15','P9HK2K8I'),'INDOPAC':('IPP','2023-08-31','P13YRCDU')}
def doi(k):return 'https://doi.org/10.5066/'+SRC[k][2]
# Hand-screened name, operating entity, commodity, locality. Require replay of the field agreement.
REVIEWED="""CHN1052 CHN0624
MMR0004 MMR014
MMR0047 MMR024
MMR0002 MMR062
MMR0097 MMR069
MYS0034 MYS016
MYS0032 MYS077
MYS0082 MYS196
MYS0080 MYS220
MYS0079 MYS279
MNG0043 MNG001
MNG0030 MNG005
MNG0028 MNG019
MNG0032 MNG022
MNG0023 MNG024
MNG0020 MNG036
NCL0014 NCL001
NCL0016 NCL007
NCL0011 NCL014
NCL0020 NCL030
NCL0013 NCL033
PHL0044 PHL003
PHL0075 PHL008
PHL0084 PHL026
PHL0068 PHL027
PHL0089 PHL033
PHL0048 PHL040
PHL0092 PHL058
PHL0043 PHL068
PHL0042 PHL074
PHL0072 PHL092
PHL0032 PHL093
PHL0071 PHL095
LKA0049 LKA006
LKA0019 LKA011
LKA0020 LKA017
VNM0114 VNM015
VNM0154 VNM018
VNM0150 VNM086
VNM0101 VNM096
VNM0103 VNM097
VNM0092 VNM101
VNM0208 VNM111
VNM0111 VNM181"""
PACIFIC={f:('CNP-'if u.startswith('CHN')else 'IPP-')+u for f,u in map(str.split,REVIEWED.splitlines())}
LEGACY={'RUS0210':510,'RUS0208':509,'RUS0207':512,'RUS0209':511,'RUS0281':569,'RUS0091':529,'RUS0378':636,'TKM0001':694,'KGZ0020':255,'KAZ0086':233}
PLACEMENTS={**PACIFIC,**{k:'NEU-'+str(n)for k,n in LEGACY.items()}}
def archive_file(k,suffix):
    f,=[x for x in files(k) if x['name'].endswith(suffix)]
    raw=read(f['name'])
    assert len(raw)==f['size'] and hashlib.md5(raw).hexdigest()==f['checksum']['value']
    return f['name']
def source_rows(k):
    import pyogrio.raw,shapely
    archive=archive_file(k,'LayerPackages.zip')
    layer=k+'_Mineral_Facilities'
    with zipfile.ZipFile(D/archive)as z:
        member,=[n for n in z.namelist() if n.endswith('/'+layer+'.lpkx')]
        raw=z.read(member)
    with tempfile.TemporaryDirectory(dir=D)as tmp:
        d=Path(tmp)
        f=d/'layer.7z'
        f.write_bytes(raw)
        subprocess.run(['tar','-xf',str(f),'-C',str(d),'p20'],check=True)
        gp,=(d/'p20').glob('*.gdb')
        meta,ids,geo,values=pyogrio.raw.read(gp,layer=layer,return_fids=True)
    assert meta['crs']=='EPSG:4326'
    for fid,pt,v in zip(ids,geo,zip(*values)):
        r=dict(zip(meta['fields'],v))
        p=shapely.from_wkb(pt)
        assert abs(p.x-r['Longitude'])<1e-6 and abs(p.y-r['Latitude'])<1e-6
        yield int(fid),r
def collect(k):
    import yearbook,kukulbey
    archive=archive_file(k,'LayerPackages.zip')
    code,date,_=SRC[k]
    tally=Counter()
    lines=[]
    for fid,r in source_rows(k):
        tally[r['FeatureTyp']]+=1
        if r['FeatureTyp']!='Mines and Quarries':continue
        uid=r['FeatureUID']
        assert re.fullmatch('[A-Z]{3}[0-9]+',uid)
        lines.append(dict(entry=code+str(fid),inventory=k,feature=fid,uid=uid,label=clean(r['Label']),country=r['Country'],
            name=clean(r['FeatureNam']),commodity=clean(r['DsgAttr01']),form=clean(r['DsgAttr02']),status=r['LocOpStat'],
            operator=clean(r['OperateNam']),division=clean(r['ADM1']),place=clean(r.get('MemoLoc',r.get('DsgAttr10'))),
            lon=float(r['Longitude']),lat=float(r['Latitude']),accuracy=r.get('LocConfid',r.get('LocConf')),snapshot=date,
            location_ref=clean(r.get('LocSource1')),references=' | '.join(clean(r[f]) for f in r if f.startswith('InfSource')and r[f]),
            file=archive,sha256=fp(archive),url=doi(k)))
    labels={v:key for key,v in kukulbey.aliases.items()}
    world=[dict(source_label=labels.get(v['code'],v['name']),code=v['code']) for v in kukulbey.coverage([])]
    labels={v['source_label']:v['code'] for v in world if v['source_label']}
    pts=[[r['lon'],r['lat'],r['name'],r['country'],'','','',r['entry']]for r in lines]
    _,changes,_=yearbook.spatial(pts,world)
    groups=defaultdict(list)
    for r in lines:
        r['iso']=labels[r['country']]
        r['point_iso']=changes.get(r['entry'],r['iso'])
        groups[r['uid']].append(r)
    def join(g,s,sep=' | '):return sep.join(dict.fromkeys(str(r[s])for r in g if r[s]!=''))
    data=[]
    for uid,g in groups.items():
        r=g[0]
        assert len({x['country']for x in g})==1
        points={(x['lon'],x['lat'])for x in g}
        verdict=('Competing positions' if len(points)>1 else 'Check country' if r['iso']!=r['point_iso']else 'Map')
        if uid in ('NZL032','NZL041'):
            # Topo50 and independent operation-scale evidence. Keep the original coast verdict in features.
            assert verdict=='Check country' and r['iso']=='NZ'
            verdict='Map after review'
        site=code+'-'+uid if verdict in ('Map','Map after review') else ''
        data.append(dict(uid=uid,inventory=k,site=site,country=r['country'],iso=r['iso'],name=join(g,'name'),
            commodity=join(g,'commodity',', '),status=join(g,'status'),operator=join(g,'operator'),division=join(g,'division'),
            place=join(g,'place'),accuracy=join(g,'accuracy'),decision=verdict,rows=len(g),positions=len(points),
            lon=r['lon'] if site else '',lat=r['lat'] if site else '',entries=join(g,'entry'),snapshot=date,url=doi(k)))
    return data,lines,[dict(inventory=k,category=t,count=n,scope='Screen' if t=='Mines and Quarries' else 'Exclude',url=doi(k))for t,n in tally.items()]
def datasets():
    return {k:sum(parts,[])for k,parts in zip(('sites','features','screen'),zip(*(collect(k) for k in SRC)))}
def register(put,links,table):
    d=datasets()
    for k,rows in d.items():table('Vugg-Baksan-'+k+'.csv',rows)
    for k,(code,date,_)in SRC.items():
        f=archive_file(k,'LayerPackages.zip')
        links['baksan51/'+f]=url(f)
        for r in d['sites']:
            if r['inventory']!=k or not r['site']:continue
            scope='USGS '+date+' · '+('approximate'if 'A'in r['accuracy']else 'source exact')+' · facility reference only'
            put(r['site'],code,r['lon'],r['lat'],r['country'],r['division'],r['name'],r['status'],r['commodity'],'',
                'USGS · '+k+' · '+date,r['url'],r['commodity'],file='baksan51/'+f,locator=k+'_Mineral_Facilities · '+r['uid'],
                position=scope,accuracy=r['accuracy'],locality=r['place'])

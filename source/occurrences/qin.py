"""USGS Asian mineral project stages, China cross-edition review and Jiangxi evidence."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import csv,hashlib,json,math,re,zipfile
import pyogrio.raw as io
import shapely as sh
import baksan as b
from sary import ROOT,tab,pack,sha
D=Path(__file__).resolve().parent/'qin59'
def raw(k,part):
    name=k+'_Mineral_'+part
    path=b.D/(k+'_GIS.gdb.zip')
    meta,ids,geo,values=io.read('/vsizip/'+path.as_posix(),layer=name,return_fids=True)
    assert meta['crs']=='EPSG:4326'
    for fid,point,v in zip(ids,geo,zip(*values)):
        r={key:(str(x).strip() if x is not None and str(x)!='nan'else '')for key,x in zip(meta['fields'],v)}
        p=sh.from_wkb(point)
        assert abs(p.x-float(r['Longitude']))<1e-7 and abs(p.y-float(r['Latitude']))<1e-7
        yield name,int(fid),r
def clean(s):
    return ' '.join(s.split())
# Some citations in public USGS files embed signed URLs. Never redistribute access parameters.
SENSITIVE=re.compile(r'token|auth|key=|passw|session|jwt|sig(nature)?=|bearer|api[-_]?key|[?&](?:secret|hash|code|ticket|policy|sso|login|access)=|https?://[^/ ]+@',re.I)
def reference(value):
    from urllib.parse import unquote,urlsplit
    s=clean(value)
    if SENSITIVE.search(unquote(unquote(s))):
        # A digest identifies the exact whitespace-normalized field for local replay.
        host=urlsplit(s).hostname if s.startswith(('https://','http://'))else None
        return 'Source field withheld · '+(host or 'see original')+' · SHA256 '+sha(s.encode())
    return s
def projects():
    import yearbook,kukulbey
    alias={v:key for key,v in kukulbey.aliases.items()}
    world=[dict(source_label=alias.get(v['code'],v['name']),code=v['code']) for v in kukulbey.coverage([])]
    labels={r['source_label']:r['code'] for r in world if r['source_label']}
    labels['Brunei']='BN'
    result=[]
    for k,part,last in [('CHN','Exploration',7),('INDOPAC','Development',7),('INDOPAC','Exploration',6)]:
        dev=part=='Development'
        for name,fid,r in raw(k,part):
            cat=r.get('FeatureTyp','')
            title=clean(r['FeatureNam'])
            stage=clean(r['LocOpStat'])
            minerals=', '.join(r[f'DsgAttr{i:02d}']for i in range(1,last+1-int(dev))if r[f'DsgAttr{i:02d}'])
            form=r['DsgAttr07']if dev else ''
            product=', '.join(filter(None,[minerals,form]))
            if dev and cat!='Mines and Quarries':decision='Other category'
            elif not dev and r['DsgAttr01']in ('Natural Gas','Petroleum'):decision='Hydrocarbons'
            elif dev and r['FeatureUID']=='PHd14':decision='Tailings facility'
            elif dev or stage in ('Pre-production','Feasibility Study'):decision='Review map'
            else:decision='Exploration file'
            owners=' | '.join(clean(v)for k1,v in r.items()if k1.startswith('OwnerName')and v)
            links=pack({k1:reference(v)for k1,v in r.items()if k1.startswith('InfSource')and v})
            year=r['DsgAttr09']
            key=r['FeatureUID']
            assert re.fullmatch('[a-zA-Z0-9]+',key)
            result.append(dict(id=key,layer=name,oid=fid,category=cat,name=title,alternate=clean(r['NameVar']),
              status=stage,commodity=product,minerals=minerals,form=form,primary=r['DsgAttr01'],country=r['Country'],iso=labels[r['Country']],
              division=r.get('ADM1',r.get('AMD1')),place=clean(r[f'DsgAttr{last+1:02d}']),description=clean(r['MemoLoc']),
              accuracy=r['LocConf'],year_field=int(float(year))if year else '',lon=round(float(r['Longitude']),7),
              lat=round(float(r['Latitude']),7),operator=clean(r.get('OperateNam','')),owners=owners,
              references=links,memo_source=clean(r.get('MemoSource','')),decision=decision,
              file=k+'_GIS.gdb.zip',source=b.doi(k)))
    assert len(result)==len({r['id']for r in result})==1555
    points=[[r['lon'],r['lat'],r['name'],r['country'],'','','',r['id']]for r in result]
    _,exceptions,_=yearbook.spatial(points,world)
    for r in result:
        pt=r['id']
        r['point_iso']=exceptions.get(pt,r['iso'])
        if r['decision']=='Review map':
            r['decision']='Check country'if pt in exceptions else 'Map project'
        r['site']='QIN-'+pt.upper()if r['decision']=='Map project'else ''
        r['note']=('A development or pre-production reference. No inference of production.'if r['site']else
            'A source coordinate fails the country screen. Check offshore and island projects separately.'if r['decision']=='Check country'else
            'USGS groups this with mines. The name identifies a tailings facility.'if r['decision']=='Tailings facility'else
            'Retained for comparison. No new mine marker.')
    return result
def register(put,links,table):
    for k in b.SRC:
        f=b.archive_file(k,'gdb.zip')
        links['baksan51/'+f]=b.url(f)
    facilities(put)
    for r in projects():
        if not r['site']:continue
        put(r['site'],'QIN',r['lon'],r['lat'],r['country'],r['division'],r['name'],r['status'],r['commodity'],'',
            'USGS · project status at source date',r['source'],r['commodity'],file='baksan51/'+r['file'],
            locator=r['layer']+' · OBJECTID '+str(r['oid'])+' · '+r['id'],accuracy=r['accuracy'],locality=r['place'],
            position='Project reference. '+('Approximate.'if r['accuracy']=='A'else 'USGS exact flag.')+' Production unverified.')
# Explicit, manually reviewed choices. Target IDs belong only to the 2019 GIS.
# The value after the second space is the local evidence and the limit on that choice.
REVIEW="""0034 0698 Lengshuijiang and Twinkling Star. Compare the longer antimony company name.
0046 0311 9X Minerals in Dejiang. The older record names Lijiashan. County scale.
0064 0988 Dashiqiao and its boron operator. The two boundary editions use different levels.
0090 1816 Qusong. The boundary editions use Qushong and Qusum.
0109 0355 Changjiang Li area and Hainan Mining. The older record names Shilu.
0110 0139 Jinchuan district in Jinchang. Compare 0159, a separate product listing.
0111 1386 Zhaoyuan. Both name Shandong Jinling. Company-area reference.
0112 1746 Kalatongke and Fuyun agree. The additional Fukang text remains unexplained.
0158 0848 Dexing complex. Compare 1042 and distinguish Yinshan. Molybdenum absent in the GIS group.
0159 0139 Jinchang. The earlier Jinchuan record includes both platinum-group metals. Compare 0110.
0164 1726 Habahe in Altay. The operating company adds the Xinjiang prefix.
0166 1896 Pulang. The point falls in Shangri-La in ADM3. Deqen County in the GIS description remains a conflict.
0167 0499 Duobaoshan in Nenjiang. The operator adds the ZGC abbreviation. Compare 1074.
0387 0382 Xingtai gypsum operation. The older list specifies Shuangbei, Longyao.
0390 1180 Yanchi County. Both list the same gypsum operator.
0391 0771 Pizhou and Huanyu. Both maps locate the gypsum reference in Pizhou.
0392 1532 Taiyuan gypsum reference. Keep separate from the local iron listing.
0415 0165 Qujiang. Dabaoshan iron line, compare copper and zinc IDs 1060 and 0957.
0428 1788 Akto and Yaxing. The earlier record names Qieliekeqi.
0435 1815 Jiama in Maizhokunggar. One older division string also says Xikang.
0440 0242 Wuxuan in Laibin. Compare the earlier Panlong label.
0445 0131 Hui in Longnan is also labelled Huixian. Compare zinc ID 0961.
0451 1846 Lanping and Jinding. The county and operating company recur.
0503 0855 Ningdu in Ganzhou. The earlier record names Heyuan. County scale.
0504 1647 Tagong and Ganzizhou Rongda. The earlier record names Jiajika. Area scale.
0505 1714 Yelonggou in Jinchuan. Keep separate from Jinchuan in Gansu.
0583 0127 Linze County and Hongxin. The older record names East Xiaokouzi.
0586 0349 Songtao in Tongren. ADM3 supports Songtao, the earlier record names Yangjiawan.
0590 0080 Xiushan and the manganese operator. County scale.
0614 0346 Tongren and Hongling. Do not substitute the other mercury company at Tongren.
0808 1167 Hexigten Banner. The earlier record names Yindu. Area scale.
0881 1660 Yanbian and Longmang. ADM2 says Huili. ADM3 supports the later Yanbian label.
0883 1633 Miyi and Anning. ADM2 says Huili. ADM3 supports the later Miyi label.
0884 1659 Xichang and Xichang Mining. City-level reference only.
0901 0931 Xiushui, Jiujiang. The older record names Xianglushan.
0902 0759 Beihu in Chenzhou. The earlier record names Xintianling.
0903 0928 Chongyi, Ganzhou. The earlier record names Taoxikeng.
0904 0760 Yaogangxian operator. Yizhang supported by ADM3. ADM2 says Zixing.
0906 0846 Dajishan and Quannan County agree.
0908 0865 Pangushan operator and Jingshi in Yudu County.
0909 0867 Piaotang tungsten operator and Dayu County. The other Piaotang entry names tantalum and Yichun.
0910 0929 Tieshanglong in Yudu. Preserve Tieshanlong in the operator field.
0911 0932 Xiaolong operator and Taihe County.
0912 0116 Ninghua and Xingluokeng. The earlier description specifies Hucun.
0914 1850 Malipo in Wenshan. The earlier description adds Nanwenhe.
0939 0845 Chongyi in Jiangxi and the uranium operator. County scale.
0944 1369 Lantian and the corresponding operating company. County scale.
0957 0165 Shaoguan. Dabaoshan zinc line, compare 0415 and 1060.
0961 0131 Huixian in Longnan. Compare lead ID 0445.
1042 0848 Dexing complex is named. Compare 0158. No new mine inferred.
1043 0936 Yinshan in Dexing, silver line. Compare 1062.
1044 0844 Chengmenshan in Jiujiang. Both earlier positions lie in TW-35977. See company report.
1046 0937 Yongping in Yanshan. Silver overlaps. The 2024 company report confirms copper.
1053 0682 Tongshankou and China Daye. Both positions lie in TW-35588.
1059 0006 Dongguashan and Tongling. Compare the Anhui prefix in the operator and the separate Tongdu line.
1060 0165 Qujiang, Shaoguan. Dabaoshan copper line, compare 0415 and 0957.
1062 0936 Yinshan, copper line. Equity owner 1 gives Jiangxi Copper. Compare 1043.
1074 0499 Duobaoshan in Nenjiang. Compare 0167 before counting silver separately."""
CHOICES={'CHN'+i:('CHN'+j,n) for i,j,n in (txt.split(' ',2)for txt in REVIEW.splitlines())}
MULTI={'CHN'+code for code in ('0682','0844','0941','0978','1392','1470')}
def ref(k):
    return 'QIN-'+k if k in MULTI else 'CNP-'+k
PLACE={k:ref(j) for k,(j,n)in CHOICES.items()}
def grouped():
    a=defaultdict(list)
    for r in tab('Baksan-features'):
        if r['inventory']=='CHN':a[r['uid']].append(r)
    return a
def facilities(put):
    for k,v in grouped().items():
        if k not in MULTI:continue
        r=v[0]
        assert len({(x['name'],x['operator'],x['division'])for x in v})==1
        assert all(x['point_iso']=='CN'and x['accuracy']=='E' for x in v)
        pts=list(dict.fromkeys((float(x['lon']),float(x['lat']))for x in v))
        assert len(pts)==2
        terms=', '.join(dict.fromkeys(x['commodity']for x in v))
        status=' | '.join(dict.fromkeys(x['status']for x in v))
        put(ref(k),'QIN',*pts[0],'China',r['division'],r['name'],status,terms,'',
            'USGS · two facility positions',r['url'],terms,file='baksan51/'+r['file'],
            locator='CHN_Mineral_Facilities · '+k+' · '+', '.join(x['feature']for x in v),
            accuracy='E',locality=r['place'],qin_points=pts,
            position='Two reported positions in one mapped mining area. First in source order shown first.')


NAMES='projects positions boundaries facilities evidence output growth analyses cells checks thermal limits galleries archive sources'.split()
def join(vals):return ' | '.join(dict.fromkeys(str(v)for v in vals if v!=''))
def positions():
    from pyproj import Transformer,Geod
    proj=Transformer.from_crs(4326,6933,always_xy=True)
    geo=Geod(ellps='WGS84')
    groups=grouped()
    prior={r['uid']:r for r in tab('Baksan-sites')if r['inventory']=='CHN'}
    records=[]
    for k,rows in groups.items():
        first=rows[0]
        pairs=defaultdict(list)
        for r in rows:pairs[float(r['lon']),float(r['lat'])].append(r)
        for i,((lon,lat),g)in enumerate(pairs.items(),1):
            dist=geo.inv(float(first['lon']),float(first['lat']),lon,lat)[2]
            def merge(key):return join(x[key]for x in g)
            records.append(dict(id=k+'-'+str(i),uid=k,site=ref(k)if k in MULTI else prior[k]['site'],
             ordinal=i,positions=len(pairs),lon=lon,lat=lat,from_first_m=round(dist,1),name=merge('name'),
             operator=merge('operator'),commodity=merge('commodity'),status=merge('status'),division=merge('division'),
             place=merge('place'),accuracy=merge('accuracy'),entries=merge('entry'),point_iso=merge('point_iso'),
             prior=prior[k]['decision'],source=first['url']))
    pts=[sh.Point(*proj.transform(r['lon'],r['lat']))for r in records]
    meta,_,w,(ids,)=io.read('tmp/footprints.shp',columns=['OBJECTID'],bbox=tuple(sh.total_bounds(pts)))
    from pyproj import CRS
    assert CRS(meta['crs']).equals(CRS(6933),ignore_axis_order=True)
    g=sh.from_wkb(w)
    tree=sh.STRtree(g)
    areas=defaultdict(list)
    for r,p in zip(records,pts):
        values={int(ids[i])for i in tree.query(p,predicate='within')if sh.is_valid(g[i])and g[i].area>=100}
        r['footprints']=join(sorted(values))
        areas[r['uid']].append(values)
    for r in records:
        k=r['uid']
        common=set.intersection(*areas[k])if len(areas[k])>1 else set()
        r['common']=join(sorted(common))
        if k in MULTI:assert common
        r['decision']=('One record, retain both coordinates'if k in MULTI else
            'Hold competing positions'if r['positions']>1 else r['prior'])
    return records
def areas(level,pts):
 meta,_,wk,(names,keys)=io.read((D/('c'+str(level)+'.geojson')).resolve(),columns=['shapeName','shapeID'])
 names,keys=dict(zip(meta['fields'],(names,keys)))['shapeName'],dict(zip(meta['fields'],(names,keys)))['shapeID']
 gs=sh.from_wkb(wk)
 tree=sh.STRtree(gs)
 result=defaultdict(list)
 for i,k in enumerate(pts):
    pt=sh.Point(pts[k])
    for v in tree.query(pt,predicate='within'):
        result[k].append([str(names[v]),str(keys[v]),int(v)+1])
 return result

def boundaries(pos,project):
    pts={r['id']:(r['lon'],r['lat'])for r in pos+project if r.get('iso','CN')=='CN' and(r.get('uid')or r['site'])}
    levels={l:areas(l,pts)for l in (1,2,3)}
    for k,p in pts.items():
        row=dict(id=k,lon=p[0],lat=p[1])
        for l,v in levels.items():
            row['adm'+str(l)]=join(t[0]for t in v[k])
            row['hits'+str(l)]=pack(v[k])
        yield dict(**row,note='Independent within tests. geoBoundaries gbOpen CHN ADM1 (2019), ADM2 and ADM3 (2017). © OpenStreetMap contributors, Lee Beryman. ODbL 1.0.',source='https://www.openstreetmap.org/copyright')

def evidence():
    with open('2024MYBv3_Facilities_table.csv',encoding='utf-8-sig',newline='')as f:
        for i,r in enumerate(csv.DictReader(f),2):
            k=r['USGS Facility ID']
            if r['Feature Type']!='Mines and Quarries'or not k.startswith('CHN'):continue
            owners=[(r['Equity Owner '+str(j)],r['Share of Equity Owner '+str(j)])for j in range(1,9)if r['Equity Owner '+str(j)]]
            yield dict(id=r['Global Entry'].replace('_','-'),entry=r['Global Entry'],facility=k,record=i,
             name=r['Facility Name'],commodity=r['Level 2 (Commodity)'],capacity=r['Annual Production Capacity'],
             unit=r['Capacity Unit'],code=r['Capacity Code'],shared=r['Shared Capacity'],notes=clean(r['Capacity Notes']),
             owners=pack(owners),company=clean(r['Company Footnote']),ref1=reference(r['Data Source 1']),ref2=reference(r['Data Source 2']),
             source='https://doi.org/10.5066/P1KEQASH')

HOLDS={
 'CHN0154':('CHN1163','Wunuketushan versus Wunugetushan. Xinjiang versus Inner Mongolia. Check company and concession.'),
 'CHN0414':('CHN1653','Huili versus Wenchuan. Verify the combined name and its operating site.'),
 'CHN0450':('CHN1153','Rongda and company match. The GIS places it in Inner Mongolia and the Yearbook in Yunnan.'),
 'CHN0798':('CHN1790','Wuqia versus the GIS point near Hami. Compare Sareke 1054 and look for the lease.'),
 'CHN1054':('CHN1790','Sareke versus Sarake. Wuqia versus the GIS point near Hami. Compare 0798.'),
 'CHN0907':('CHN0847','Shuangtian and Dayu versus Yudu and Fujian in the GIS description. Obtain working-level map.'),
 'CHN1045':('CHN0930','Good Wushan name and locality. Competing GIS coordinates. The production table cannot select one.')}


import unicodedata
def words(s):return re.findall('[a-z0-9]+',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def wt(s):return {w for w in words(s)if len(w)>3 and w not in "site mines mine mining company ltd group china limited metals nonferrous metal iron underground open zone area plant region copper gold molybdenum silver zinc lead nickel graphite tungsten ore tantalum minefield lithium uranium rare earths rock phosphate".split()}
def norm(s):
 t=' '.join(words(s))
 for a in ['corporation','corp','limited','group','company','inc','private','llc','plc','the','non','of','mining','co','ltd','china','operating','joint','stock','industrial','industry','industries','and','international']:
    t=re.sub(r'\b'+a+r'\b','',t)
 return ''.join(t.split())

def review(e):
    groups=defaultdict(list)
    byid={r['entry']:r for r in e}
    for r in tab('Yearbook'):
        if r['code']=='CN':
            groups[r['facility']].append(r)
            assert int(r['record'])==byid[r['entry']]['record']
    candidates={r['uid']:r for r in tab('Baksan-sites')if r['inventory']=='CHN'}
    tokens={k:(wt(r['name']),{norm(s)for s in r['operator'].split(' | ')}-{''},
         set(r['commodity'].lower().split(', ')))for k,r in candidates.items()}
    assert set(CHOICES)|set(HOLDS)<=groups.keys()
    for k,g in groups.items():
        def merge(key):return join(r[key]for r in g)
        refs=[byid[r['entry']]for r in g]
        owners={norm(o[0])for r in refs for o in json.loads(r['owners'])}-{''}
        names=wt(merge('name'))
        ops={norm(r['operator'])for r in g}-{''}
        commodities={r['commodity'].lower()for r in g}
        hits={}
        for key,(ns,os,cs)in tokens.items():
            shared=names&ns
            signals=[]
            if not cs&commodities:continue
            if shared:signals+=sorted(shared)
            if ops&os:signals.append('operator')
            if owners&os:signals.append('equity')
            if signals:hits[key]=signals
        if k in CHOICES:
            match,note=CHOICES[k]
            verdict='Provisional reference'
        elif k=='CHN1052':
            match,note='CHN0624','Earlier Fengshan comparison. See Baksan links.'
            verdict='Existing reference'
        elif k in HOLDS:
            match,note=HOLDS[k]
            verdict='Hold for conflict'
        elif hits:
            match,note='','Check locality, operator and date. Automated lexical signals only.'
            verdict='Review leads'
        else:
            match,note='','Seek an independent inventory or operator map. Spelling or product changes can suppress matches.'
            verdict='No screen hit'
        if match:hits.setdefault(match,[]).append('manual')
        site=merge('site')
        assert site==(ref(match)if verdict.endswith('reference')else '')
        yield dict(id=k,name=merge('name'),operator=merge('operator'),division=merge('division'),place=merge('place'),
         status=merge('status'),commodity=merge('commodity'),entries=' '.join(r['id']for r in refs),
         decision=verdict,site=site,compare=match,note=note,hits=pack(hits),same_code=candidates.get(k,{}).get('name',''),
         source=g[0]['source'])
def snapshots():
    sources={'legros.pdf':'Legros 2017 · thesis, chapter 4','floors.pdf':'Liu et al. 2021 · Minerals 11, 883 · doi:10.3390/min11080883',
     'jxc.pdf':'Jiangxi Copper 2024 annual report · original company copy','journal.json':'Crossref · later article, lead only',
     'weights.html':'CIAAW · standard atomic weights','abridged.html':'CIAAW · abridged values for sensitivity calculations'}
    for i in '123':
        f='cn'+i+'.json'
        meta=json.loads((D/f).read_bytes())
        g='c'+i+'.geojson'
        assert meta['gjDownloadURL']==(D/(g+'.url')).read_text().strip()
        sources[f]='geoBoundaries · '+meta['boundaryID']+' · '+meta['boundarySource']+' · '+meta['boundaryLicense']
        sources[g]=sources[f]+' · full geometry'
    for k in b.SRC:
        for suffix in ('gdb.zip','LayerPackages.zip','Metadata.zip'):
            sources[b.archive_file(k,suffix)]='USGS · '+b.doi(k)+' · ScienceBase MD5 verified'
    for f,n in sources.items():
        d=b.D if f.endswith('.zip')else D
        p=d/f
        yield dict(file=f,path=p.relative_to(D.parent).as_posix(),accessed=(d/(f+'.time')).read_text().strip(),
            bytes=p.stat().st_size,sha256=sha(p.read_bytes()),source=(d/(f+'.url')).read_text().strip(),note=n)
    for f in ('Vugg-Yearbook.csv','Vugg-Baksan-features.csv','Vugg-Baksan-sites.csv','Vugg-footprint-sources.csv','2024MYBv3_Facilities_table.csv'):
        p=ROOT/f if f.startswith('Vugg')else Path(f)
        yield dict(file=f,path='../../'+f if f.startswith('Vugg')else f,accessed='',bytes=p.stat().st_size,sha256=sha(p.read_bytes()),
            source=f if f.startswith('Vugg')else 'https://doi.org/10.5066/P1KEQASH',note='See linked register for the original inventory')
def datasets():
    import qin_studies as s
    from kalba import stringify
    proj=projects()
    pos=positions()
    e=list(evidence())
    a,c,t=s.table7()
    thermal=list(s.populations())
    return {k:stringify(r)for k,r in dict(projects=proj,positions=pos,boundaries=boundaries(pos,proj),
        facilities=review(e),evidence=e,output=s.output(),growth=s.growth(),analyses=a,cells=c,
        checks=s.ratios(a,c,t),thermal=thermal,limits=s.ranges(a,thermal),galleries=s.galleries(),
        archive=s.archive(),sources=snapshots()).items()}
def compact(d):
    return {k:[{c:x for c,x in r.items()if x and c!='passage_sha256'}for r in rows]for k,rows in d.items()if k!='sources'}
def build(table):
    data=datasets()
    assert list(data)==NAMES
    for k,v in data.items():table('Vugg-Qin-'+k+'.csv',v)
    return compact(data)

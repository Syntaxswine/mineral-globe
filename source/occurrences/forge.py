"""Global Energy Monitor mine references and identity crosswalk. One reference per project."""
import json,csv,hashlib,re
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from sary import tab,pack,sha,ROOT
D=Path(__file__).resolve().parent/'forge49'
def read(f):return (D/f).read_bytes()
@lru_cache(None)
def url(f):return read(f+'.url').decode().strip()
@lru_cache(None)
def fp(f):return sha(read(f))
def clean(s):return ' '.join(str(s if s is not None else '').split())
def source_key(p):
    return ('GIO-'if p['tracker-acro']=='GIOMT'else 'GCO-')+p['project-id'][1:]
ALIAS={"Côte d'Ivoire":"Cote D'Ivoire","Eswatini":"Swaziland","Myanmar":"Burma","North Korea":"Korea, North","North Macedonia":"Macedonia","Republic of the Congo":"Congo (Brazzaville)","South Korea":"Korea, South","Türkiye":"Turkey"}
ORDER=['operating','mothballed','closed','retired','proposed','shelved','cancelled','unknown']
def features():
    for f in ['giomt.geojson','gcmt.geojson']:
        for n,r in enumerate(json.loads(read(f))['features'],1):
            v=r['properties']
            assert re.fullmatch('[PM][0-9]+',v['project-id'])
            yield source_key(v),dict(v,file=f,ordinal=n,geom=r['geometry'])
def index():
    import yearbook
    # Same strict containment test as the public map.
    data=list(features())
    groups=defaultdict(list)
    pts=[]
    for i,(k,p) in enumerate(data):
        groups[k].append(p)
        if p['tracker-acro']=='SMP':continue
        assert p['geom']=={'type':'Point','coordinates':[p['Longitude'],p['Latitude']]}
        pts.append([p['Longitude'],p['Latitude'],p['name'],ALIAS.get(p['country-area1'],p['country-area1']),'','','',str(i)])
    import kukulbey
    labels={v:k for k,v in kukulbey.aliases.items()}
    world=[dict(source_label=labels.get(v['code'],v['name']),code=v['code'])for v in kukulbey.coverage([])]
    _,changes,reviews=yearbook.spatial(pts,world)
    labels={v['source_label']:v['code'] for v in world if v['source_label']}
    for i,(k,p) in enumerate(data):
        label=ALIAS.get(p['country-area1'],p['country-area1'])
        p['country']=label;p['iso']=labels[label]
        p['map_code']=changes.get(str(i),p['iso']) if p['tracker-acro']!='SMP'else ''
    return groups,reviews
def select(group):
    points=[p for p in group if p['tracker-acro']!='SMP']
    assert len(set(p['iso']for p in points))==1
    x=min(points,key=lambda v:ORDER.index(v['status']))
    working=[v for v in points if v['status'] in ORDER[:4]]
    if not working:return x,'No working status'
    if x['project-id']=='M3295':
        assert len(working)==2 and all(round(x[key],4)==working[1][key]for key in ('Longitude','Latitude'))
        return x,'Check country'
    if len({(p['Longitude'],p['Latitude'])for p in working})>1:return x,'Competing positions'
    if any(p['location-accuracy']=='country-level only'for p in working):return x,'Country only'
    if x['map_code']!=x['iso']:return x,'Check country'
    return x,'Map'
# Human-reviewed facility IDs. Suffixes refer to P10000012xxxx in the September edition.
# Names and operators, then jurisdiction and orebody/number where present. No fuzzy auto-placement.
ACCEPTED="""IND 764-8482 765-8505 766-8316 767-8490 768-8951 769-8467 770-8777 771-8972 772-8988 773-8465 774-8877 775-8878 776-8472 777-8476 778-8961 780-8485 781-8291 782-8968 783-8474 785-8919 786-8499 787-8876 788-8459 789-8481 790-8455 791-8471 792-8530 794-8517 796-9405 797-8477 798-8979 799-8899 800-8489 802-8522 904-8983 909-8498 926-8520 928-8478
IND 1017-8963 1018-8469 1019-8506 1020-9272 1024-9402 1025-8922 1026-8993 1030-8928 1032-9410 1036-8999 1039-9014 1051-8926 1052-8997 1055-8992 1062-9403 1072-8938 1076-8982 1081-8998 1082-8908 1083-8909 1084-9411 1087-8518 1089-8874 1091-8976 1092-8512 1093-8873 1094-8528 1095-8875 1100-8977 1101-8910 1105-8936 1115-9256 1116-9270 1117-9257 1122-9010 1129-9011 1131-8966 1134-8914 1143-8491 1151-9009 1163-8962 1164-8480 1166-8495 1167-8525 1179-8934 1185-8943 1186-8925 1188-8521 1205-9255 1211-8900 1214-8973 1215-8516 1216-8971 1217-8483 1218-8117 1221-9253 1225-8533 1228-8942
SWE 15-8627 16-8628 17-8629 18-8630 19-9342
RUS 169-8817 170-8769 171-8812 172-9380 173-9381 174-9382 176-8773 177-8774 180-8789
MNG 31-9321
UKR 63-8369 68-8675 72-8678 73-8672
IRN 201-8563
AUS 183-8045 188-8107 189-9401 190-8112 192-8060 198-8078 199-8778 205-8050
BRA 161-8145 162-8830 174-8136 175-8137 176-8156 178-8209 179-8154
CAN 146-8152 147-8188 148-8193 149-8201 150-8153 151-8196
CHL 110-8211 112-8215 114-8213
KAZ 141-8575 142-8584 143-8574
ZAF 225-8850 228-9368
NOR 28-9357
PER 44-8842
TUR 176-9390
DZA 65-8021 66-8019
AUT 39-8127
KHM 30-8523 12-8185
COL 48-8436
LBR 7-8593
MYS 93-8706 95-9394 39-8734
MRT 5-8712 13-8713 15-8716 16-9343
MEX 113-8010 114-8725 115-8603 116-8742 118-8741
NAM 23-9354
NZL 24-9356 25-9355
PHL 56-8750
KOR 46-8615 47-9309
SLE 7-8843
THA 66-8618 67-8635
TUN 22-8637
VEN 43-8425 44-8424 45-8428 46-8427 47-8426
VNM 108-8621 109-8622 110-8623 112-8625 113-8619
ZWE 98-8867"""
def iron(n):return 'GIO-10000012'+str(n)
def accepted():
    for line in ACCEPTED.splitlines():
        country,*pairs=line.split()
        for pair in pairs:
            n,i=pair.split('-')
            yield country+n.zfill(4),iron(i)
PLACEMENTS=dict(accepted())

BASE=['projects','events','checks']
def valid_link(p):
    return p['url'] if p['url'].startswith('https://www.gem.wiki/') else ''
def ledger():
    import shapely as sh,druk
    groups,reviews=index()
    pts={k:select(group)for k,group in groups.items()}
    # Source-specific coastline checks. Both New Zealand points are rechecked
    # against all 9,133 LINZ objects by qmap_shore in the build and replay.
    better={'GIO-100000129356':'LINZ Topo50 · 9133','GCO-3295':'LINZ Topo50 · 8771. Second pair agrees after rounding to four decimals. Both statuses retained.'}
    ex={k for k,(p,d)in pts.items()if d=='Check country'}
    parts=sh.get_parts(sh.get_parts(sh.from_geojson(read('australia.geojson'))))
    for k,i in [('GIO-100000128060',4326),('GIO-100000128115',4345)]:
        p=pts[k][0]
        assert parts[i].is_valid and parts[i].contains(sh.Point(p['Longitude'],p['Latitude']))
        better[k]='geoBoundaries gbOpen AUS ADM0 · zero-based part '+str(i)
    pt=sh.Point(91.45143986,26.85191894)
    assert sh.geometry.shape(druk.read('bt.json')['features'][0]['geometry']).contains(pt)
    assert [f['properties']['fid']for f in druk.read('districts.json')['features']if sh.geometry.shape(f['geometry']).contains(pt)]==[11]
    assert pts['GCO-1534'][0]['geom']['coordinates']==list(pt.coords[0])
    better['GCO-1534']='Bhutan NSDI district 11 and gbOpen · see BTM-17'
    for k in ['GCO-5629','GCO-5628','GCO-1455']:
        assert pts[k][0]['iso']=='NO' and pts[k][0]['map_code']=='SJ'
        better[k]='Norway label · Svalbard map unit SJ'
    assert set(better)<=ex
    refs={k:v for k,(v,d)in pts.items()if d=='Map'or k in better}
    assert set(PLACEMENTS.values())<=refs.keys(),set(PLACEMENTS.values())-refs.keys()
    identity={v:k for k,v in accepted()}
    shared=defaultdict(list)
    for k,r in refs.items():shared[r['Longitude'],r['Latitude']].append(k)
    events=[];projects=[];checks=[]
    for k,group in groups.items():
        r,d=pts[k]
        code=r['project-id']
        mapped=k in refs
        point_rows=[v for v in group if v['tracker-acro']!='SMP']
        states=' | '.join(sorted({v['status']for v in point_rows},key=ORDER.index))
        near=' | '.join(n for n in shared[r['Longitude'],r['Latitude']]if n!=k)if mapped else ''
        x,y=r['Longitude'],r['Latitude']
        why=better.get(k,'')
        if d=='Competing positions':why='Multiple working positions under this ID. No centroid or arbitrary phase.'
        if d=='Country only':why='Country-level accuracy in source. No regional placement.'
        if d=='No working status':why='Only proposed, cancelled, shelved or unknown rows. No inference of extraction.'
        if d=='Check country' and not why:why='No confirmed interior in reported country. Position held.'
        if k=='GCO-5576':why='Latitude outside range. Swapping axes gives Victoria. Need site-specific confirmation.'
        if k=='GCO-0056':why='Positive latitude conflicts with Australia. No sign change assumed.'
        if k=='GCO-1594':why+=' Capitalization differs between source rows.'
        if near:why+=' Exact pair also assigned to other IDs. Shared location does not identify a working.'
        if len({(v['Latitude'],v['Longitude'])for v in point_rows})>1 and mapped and k!='GCO-3295':
            why+=' A planning row has another position. Only the working reference is mapped.'
        if len(point_rows)>1 and mapped:why+=' Project grouped. See all status and quantity rows separately.'
        f=r['file']
        decision='Map'if mapped else d
        ref=valid_link(r)or url('iron.html' if k.startswith('GIO-')else 'coal.html')
        projects.append(dict(project=code,site=k if mapped else '',facility=identity.get(k,''),name=r['name'],
            iso=r['iso'],country=r['country'],division=r['subnational'],material='Iron ore'if f=='giomt.geojson'else 'Coal',
            status=states,accuracy=r['location-accuracy']or 'Unspecified',point_rows=len(point_rows),shapes=len(group)-len(point_rows),
            chosen_row=r['ordinal']if mapped else '',lon=x if mapped else '',lat=y if mapped else '',
            shared=near,decision=decision,reason=why.strip(),file=f,sha256=fp(f),url=ref))
        for v in group:
            is_shape=v['tracker-acro']=='SMP'
            if is_shape:assert v['geom']['type']=='Polygon'
            num=v['ordinal']
            events.append(dict(project=code,ordinal=num,layer=v['tracker-acro'],name=v['name'],other=v['name-noneng'],
                country=v['country-area1'],division=v['subnational'],owner=v['owner'],parent=v['parent'],status=v['status'],
                accuracy=v['location-accuracy'],lon=v['Longitude'],lat=v['Latitude'],point_iso=v['map_code'],
                capacity=v['capacity'],capacity_unit=v['units-of-m'],output=v.get('prod-coal',''),output_year=v.get('prod-year-coal',''),
                start=v.get('start-year',''),end=v.get('end-year',''),mine_type=v.get('mine-type',''),coalfield=v.get('coal-field',''),
                geometry=v['geom']['type'],geometry_sha256=sha(pack(v['geom']).encode()),link=v['url'],file=f))
            if (not is_shape and (v['map_code']!=v['iso']or d in ('Country only','Competing positions'))) or near:
                checks.append(dict(project=code,file=f,ordinal=num,name=v['name'],iso=v['iso'],point_iso=v['map_code'],
                    lon=v['Longitude'],lat=v['Latitude'],decision=decision,review=why.strip(),shared=near,url=ref))
    assert len(groups)==len(projects)==7894 and len(events)==8416
    return dict(projects=projects,events=events,checks=checks)
def register(put,links,table):
    data=ledger()
    for key,seq in data.items():table('Vugg-Forge-'+key+'.csv',seq)
    for p in data['projects']:
        k=p['site']
        if not k:continue
        f=p['file'];name='forge49/'+f
        links[name]=url(f)
        trace='Global Energy Monitor · '+('GIOMT September 2026 v1'if k.startswith('GIO-')else 'GCMT August 2026')
        put(k,k[:3],p['lon'],p['lat'],p['country'],p['division'],p['name'],p['status'],p['material'],'',
            trace,p['url'],p['material'],file=name,locator=p['project']+' · GeoJSON feature '+str(p['chosen_row']),
            position='Project reference · '+p['accuracy']+'. '+p['reason'],project=p['project'])

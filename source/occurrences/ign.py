"""IGN activity zones. Preserve map labels, never promote them to production."""
import hashlib
import json
from collections import defaultdict, Counter
from functools import lru_cache
from pathlib import Path
import re
import shapely as sh
import pyproj
from inventory_inputs import INPUTS

BASE=Path('literature/ign')
LUC='IGN-97822497'
SAL='IGN-2002871550'
CODES={'971':('GP','Guadeloupe',32620),'972':('MQ','Martinique',32620),
       '973':('GF','French Guiana',32622),'974':('RE','Réunion',32740),
       '975':('PM','Saint Pierre and Miquelon',32621),'976':('YT','Mayotte',32738),
       '978':('MF','Saint Martin (French part)',32620)}
# Sanity checks in longitude/latitude. Territory comes from INSEE, not containment.
BOUNDS={'FR':(-5.3,41,10,51.3),'GP':(-62,15.7,-61,16.6),'GF':(-55,2,-51,6),
        'MQ':(-61.3,14.3,-60.75,15),'PM':(-56.6,46.7,-56,47.2),'YT':(44.9,-13.1,45.4,-12.5),
        'MF':(-63.2,18.05,-63,18.2),'RE':(55.2,-21.5,55.9,-20.8)}
WITHHELD={
    'Waste or other facility, extraction unclear':(1728311,328379115,356844464,357647993,313302884),
    'Slag or spoil heap':(10183082,10183131,47869428,47869437,2100085423,2101933378),
    'Processing or storage structure':(40209905,41768764,297557279,333295484,348161119,
        353479534,356695732,2207440588,2490748024,2490748025),
    'Headframe only':(297557278,2000427163,2007924043,2007924045),
}
HOLD={num:why for why,keys in WITHHELD.items() for num in keys}
MATERIAL={'Gravière':'Gravel','Sablière':'Sand','Ardoisière':'Slate'}
EVIDENCE={
    73939889:('Limestone','SOMAT order §1.2.3.1 · shared parcel A347'),
    97822497:('Antimony, Gold','La Lucette study · historical ore'),
    2002871550:('Gold','Salsigne study · historical ore'),
    356894803:('Silver, Lead','Fournel mining museum · galena ore'),
    2479452107:('Pozzolan','SFC application · matching place and company'),
}
def digest(b):return hashlib.sha256(b).hexdigest()
def canon(f):return digest(json.dumps(f,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def source(n):return INPUTS[(BASE/n).as_posix()]
@lru_cache(None)
def proj(crs):
    return pyproj.Transformer.from_crs(4326,crs,always_xy=True).transform

def outline(g,marker,frame=None):
    # 220 by 150 local diagram. Keep every ring, draw holes with even-odd fill.
    x,y,u,v=(g if frame is None else frame).bounds
    scale=min(204/(u-x),134/(v-y))
    def pt(a,b):return [round(110+(a-(u+x)/2)*scale,1),round(75-(b-(y+v)/2)*scale,1)]
    d=[]
    for poly in sh.get_parts(sh.simplify(g,.32/scale,preserve_topology=True)):
        for ring in (poly.exterior,*poly.interiors):
            d.append('M'+' '.join('%g,%g'%tuple(pt(*t)) for t in list(ring.coords)[:-1])+'Z')
    return dict(shape=''.join(d),pin=pt(marker.x,marker.y),width=round(204/scale,1))

def features():
    last=''
    for i,name in enumerate(['sites.json','sites2.json']):
        file=BASE/name
        obj=json.loads(file.read_bytes())
        assert obj['numberMatched']==5538 and obj['numberReturned']==len(obj['features'])==[5000,538][i]
        for row,f in enumerate(obj['features'],1):
            p=f['properties']
            key=p['cleabs']
            assert key>last and re.fullmatch('SURFACTI[0-9]{16}',key)
            last=key
            n=int(key[8:])
            assert p['nature'] in ('Mine','Carrière')
            insee=p['insee_commune'] or ''
            cc,country,epsg=CODES.get(insee[:3],('FR','France',2154))
            if insee.startswith('97'):assert insee[:3] in CODES
            g=sh.geometry.shape(f['geometry'])
            assert g.is_valid and not g.is_empty and g.geom_type=='MultiPolygon'
            fake=p['fictif']
            assert type(fake) is bool
            geom=sh.transform(g,proj(epsg),interleaved=False) if insee else None
            mark=g.centroid if fake and g.contains(g.centroid) else g.representative_point()
            x,y=round(mark.x,7),round(mark.y,7)
            assert g.contains(sh.Point(x,y))
            if insee:
                west,south,east,north=BOUNDS[cc]
                assert west<x<east and south<y<north,(x,y,insee)
            reason=('No commune code' if not insee else 'Project only' if p['etat_de_l_objet']=='En projet'
                    else HOLD.get(n,''))
            name0=p['toponyme'] or ''
            detail=p['nature_detaillee'] or ''
            title=name0 or (detail or p['nature'])+' · '+(p['commune'] or '—')
            status='Former' if detail.startswith('Ancienne') or re.match('^(?:les )?ancien',title,re.I) else ('Not worked' if p['etat_de_l_objet']=='Non exploité' else 'Status unknown')
            kind='mine' if p['nature']=='Mine' else 'quarry'
            status=(status+' '+kind if status=='Former' else kind.title()+' · '+status)
            material,basis=EVIDENCE.get(n,(MATERIAL.get(detail,''),'IGN subtype' if detail in MATERIAL else ''))
            if reason:material=basis=''
            site='' if reason else 'IGN-'+str(n)
            feature_url=source('spot.json').replace('SURFACTI0000000097822497',key)
            record=dict(site=site,cleabs=key,decision=reason or 'Mapped',code=cc if insee else '',insee=insee,
                 commune=p['commune'] or '',name=name0,display=title,nature=p['nature'],detail=detail,
                 state=p['etat_de_l_objet'],interpretation=status,material=material,basis=basis,
                 longitude=x,latitude=y,fictif=fake,shape_use='Reference only' if fake else 'Mapped extent',
                 position='Centre' if fake and g.contains(g.centroid) else 'Interior point',
                 metric_crs=epsg if insee else '',extent_m2='' if fake else round(geom.area,1),
                 acquisition=p['methode_d_acquisition_planimetrique'],precision_m=p['precision_planimetrique'],
                 modified=p['date_modification'],confirmed=p['date_de_confirmation'] or '',
                 sources=p['sources'] or '',source_ids=p['identifiants_sources'] or '',
                 file=file.as_posix(),feature=row,feature_sha256=canon(f),url=feature_url)
            yield record,country,geom

def register(put,table,existing):
    import lucette
    rows=[]
    rel=[]
    old={k:t for k,t in existing.items() if t['source'] in ('FGE','ICPE','BFC','BRE')}
    ids=list(old)
    pts=[sh.Point(*proj(2154)(v['lon'],v['lat'])) for v in old.values()]
    tree=sh.STRtree(pts)
    icpes={k.split('-')[1].zfill(10):k for k in ids if k.startswith(('FGE-','ICPE-'))}
    assert len(icpes)==len([k for k in ids if k.startswith(('FGE-','ICPE-'))])
    reverse=defaultdict(list)
    for r,country,g in features():
        rows.append(r)
        key=r['site']
        if not key:continue
        x,y=r['longitude'],r['latitude']
        pin=sh.Point(*proj(r['metric_crs'])(x,y))
        assert g.contains(pin)
        if key==TURBIE:
            title_map=cadastral(g,pin,table)
        near=[]
        if r['code']=='FR':
            shape=pin if r['fictif'] else g
            matches=set(tree.query(shape,predicate='dwithin',distance=100).tolist())
            listed=icpes.get(r['source_ids'][5:]) if r['source_ids'].startswith('ICPE:') else None
            if listed:matches.add(ids.index(listed))
            for i in sorted(matches):
                peer=ids[i]
                inside=not r['fictif'] and g.covers(pts[i])
                gap=shape.distance(pts[i])
                kind='Source ID' if peer==listed else 'Inside' if inside else 'Nearby'
                rel.append(dict(site=key,peer=peer,relation=kind,distance_m=round(gap,2),
                     reference='Centre' if r['fictif'] else 'Polygon',inside=inside,
                     longitude=old[peer]['lon'],latitude=old[peer]['lat'],other_name=old[peer]['name'],
                     other_locator=old[peer]['locator'],other_file=old[peer]['file']))
                near.append([peer,kind,round(gap),inside])
                reverse[peer].append([key,kind,round(gap),inside])
        note='Approximate location · no usable boundary' if r['fictif'] else 'Interior of mapped zone'
        meta={k:v for k,v in r.items() if k not in ('site','display','name','longitude','latitude','interpretation','material','file','url','decision')}
        if key==TURBIE:
            r['display']='La Cruelle · SOMAT'
        put(key,'IGN',x,y,country,r['commune'],r['display'],r['interpretation'],r['material'],'','',
            r['url'],r['material'],file=r['file'],locator=r['cleabs']+' · '+r['file'].split('/')[-1]+' · feature '+str(r['feature']),
            position=note,accuracy=str(r['precision_m'])+' m · planimetric field',ign=meta,
            ignMap=None if r['fictif'] else outline(g,pin),ignNear=near)
    for k,vals in reverse.items():existing[k]['ignNear']=vals
    assert len(rows)==5538 and not set(HOLD)-{int(t['cleabs'][8:]) for t in rows}
    table('Vugg-IGN.csv',rows)
    table('Vugg-IGN-links.csv',rel)
    return dict(turbie=title_map,**lucette.export(table))

def review(exceptions,records,table):
    # Replicate the coarse screen exactly and keep a separate detailed check.
    name='communes.json'
    raw=json.loads((BASE/name).read_bytes())
    towns={t['properties']['code_insee']:t for t in raw['features']}
    assert len(towns)==raw['numberMatched']==31
    checks={}
    for t in exceptions:
        site=t['id']
        if not site.startswith('IGN-'):continue
        meta=records[site]['ign']
        code=meta['insee']
        feature=towns[code]
        g=sh.geometry.shape(feature['geometry'])
        pt=sh.Point(t['longitude'],t['latitude'])
        assert g.is_valid and g.contains(pt)
        trans=proj(meta['metric_crs'])
        meters=sh.transform(g,trans,interleaved=False).boundary.distance(sh.Point(*trans(pt.x,pt.y)))
        checks[site]=dict(site=site,code=code,source_code=t['source_code'],map_code=t['point_code'],
            reason=t['reason'],commune=feature['properties']['nom_officiel'],inside=True,
            distance_to_edge_m=round(meters,1),feature=feature['id'],sha256=canon(feature),source=source(name))
    assert len(checks)==40 and checks['IGN-73939889']['map_code']=='MC'
    table('Vugg-IGN-boundaries.csv',list(checks.values()))
    return checks

TURBIE='IGN-73939889'
# SOMAT authorization, PDF 13 §1.2.2. The partial boundaries and uncadastralled
# roads on PDF 72 (Annex 1) cannot be recovered by adding whole lots.
SECTION_A=[191,192,193,194,261,262,263,264,265,295,296,297,298,299,300,
           327,347,348,349,646,647,651,652,653,654,968,972,993,996,1036,1037]

def cadastral(zone,pin,table):
    import csv,gzip
    with Path('../../Vugg-ICPE.csv').open(encoding='utf-8-sig') as fp:
        held=[v for v in csv.DictReader(fp) if v['s3ic']=='0064.01566']
    assert [(v['item'],v['decision']) for v in held]==[('4','insufficient precision'),('5','insufficient precision')]
    assert {(v['x_2154'],v['y_2154']) for v in held}=={('1053500','6304745')}
    legacy=sh.Point(1053500,6304745)
    assert zone.contains(legacy)
    all_lots=json.loads(gzip.decompress((BASE/'lots.json.gz').read_bytes()))['features']
    assert len(all_lots)==4155
    order=source('somat.pdf')
    lots=[]
    polygons=[]
    for i,f in enumerate(all_lots,1):
        p=f['properties']
        if p['section']!='A' or int(p['numero']) not in SECTION_A:continue
        poly=sh.transform(sh.geometry.shape(f['geometry']),proj(2154),interleaved=False)
        assert p['commune']=='06150' and poly.is_valid and not poly.is_empty
        polygons.append(poly)
        lots.append(dict(site=TURBIE,lot=p['id'],section='A',number=p['numero'],feature=i,
            whole_m2=round(poly.area,2),inside_ign_m2=round(poly.intersection(zone).area,2),
            marker=poly.contains(pin),held_icpe=poly.contains(legacy),s3ic=held[0]['s3ic'],
            legacy_x_2154=legacy.x,legacy_y_2154=legacy.y,point_gap_m=round(pin.distance(legacy),2),
            cadastre=source('lots.json.gz'),feature_sha256=canon(f),order=order+'#page=13',plan=order+'#page=72'))
    assert sorted(int(d['number']) for d in lots)==SECTION_A
    assert [r['number'] for r in lots if r['marker'] or r['held_icpe']]==['347']
    table('Vugg-IGN-Turbie.csv',sorted(lots,key=lambda v:int(v['number'])))
    union=sh.union_all(polygons)
    frame=zone.union(union)
    return dict(foot=outline(zone,pin,frame),held=outline(zone,legacy,frame)['pin'],
        lots=[[r['number'],outline(g,pin,frame)['shape']] for r,g in zip(lots,polygons)],
        overlap=round(100*zone.intersection(union).area/zone.area,1),order=order,source=source('lots.json.gz'))

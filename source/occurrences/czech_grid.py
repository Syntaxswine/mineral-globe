"""Compare RÚIAN and ČGS directly in S-JTSK. Keep web-map differences as evidence."""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json
import shapely as sh
from pyproj import Transformer

import czech

DIR = Path('survey38')
SERVICES = dict(geo=czech.SERVICES['cs'], bn=czech.SERVICES['ca'], u=czech.SERVICES['ca'][:-2]+'40')
URLS = {
    "kluk38.pdf": "https://portal.cenia.cz/eiasea/download/RUlBX1NUQzEyMzJfb3puYW1lbmlET0NfMS5wZGY/STC1232_oznameni.pdf",
    "dp38.html": "https://vdp.cuzk.gov.cz/vdp/ruian/uceloveprvky/1003275",
    "info38.json": "https://mapy.geology.cz/arcgis/rest/services/Suroviny/Surovinovy_informacni_system/MapServer/40/iteminfo?f=pjson",
    "bt38.pdf": "https://mdpi-res.com/d_attachment/minerals/minerals-14-00087/article_deploy/minerals-14-00087.pdf",
    "bt38.xml": "https://mdpi-res.com/d_attachment/minerals/minerals-14-00087/article_deploy/minerals-14-00087.xml",
    "d38.pdf": "https://www.zpravypribram.cz/wp-content/uploads/2020/10/OPVIP-ZZR_odval11dodval19-20201008.pdf",
    "kluke38.html": "https://portal.cenia.cz/eiasea/detail/EIA_STC1232"
}
for prefix, size, fields, oid in (('geo',13674,'OBJECTID,CISLO_GF','OBJECTID'),
                                   ('bn',2245,'objectid,cislo_gf','objectid'),('u',2097,'*','objectid')):
    for offset in range(0,size,1000):
        URLS[f'{prefix}38-{offset}.json'] = (SERVICES[prefix]+f'/query?where=1%3D1&outFields={fields}'
            f'&orderByFields={oid}&resultOffset={offset}&resultRecordCount=1000&f=json')
URLS['cmn37.json']=SERVICES['u']+'/query?where=1%3D1&returnIdsOnly=true&f=json'
inverse = Transformer.from_crs(5514,4326,always_xy=True).transform
forward = Transformer.from_crs(4326,5514,always_xy=True).transform


def project(g):
    return sh.transform(g,inverse,interleaved=False)


def layer(p):
    ids=[]
    for f in URLS:
        if not f.startswith(p+'38-'):
            continue
        q=json.loads((DIR/f).read_bytes())
        assert q['spatialReference']['latestWkid']==5514
        for i,o in enumerate(q['features'],1):
            a={k.lower():v for k,v in o['attributes'].items()}
            ids.append(a['objectid'])
            yield a,czech.polygon(o['geometry']),f,i
    js = json.loads((DIR/'cmn37.json').read_bytes()) if p=='u' else czech.read({'geo':'cs','bn':'ca'}[p]+'n37.json')
    assert ids==sorted(set(js['objectIds']))


@lru_cache(maxsize=1)
def inventory():
    current={a['OBJECTID']:a for a,g,f,i in czech.rows('cs')}
    checks={}
    for a,g,f,i in layer('geo'):
        b=current.pop(a['objectid'])
        assert a['cislo_gf']==b['CISLO_GF']
        checks[a['cislo_gf']]=b,g
    assert not current
    receipts={}
    for p in ('bn','u'):
        for a,g,f,i in layer(p):
            gf=a['cislo_gf']
            b,other=checks[gf]
            assert g.equals(other) and gf not in receipts
            if p=='u':
                for k in a.keys()-{'objectid'}:
                    assert a[k]==b[{'nazev_loz':'NAZEV','subregistr':'SUBREGISTR_KOD'}.get(k,k.upper())]
            receipts[gf]=a,g,f,i
    assert len(receipts)==4342
    return checks,receipts


def drawings():
    return inventory()[1]


def review(table):
    native=drawings()
    shift=[]
    for a,g,f,i in czech.rows('ca'):
        b,body,file,row=native[a['cislo_gf']]
        assert a['objectid']==b['objectid']
        old=sh.transform(czech.polygon(g),forward,interleaved=False)
        shift.append(dict(drawing=a['cislo_gf'],deposit=a['cis_loz'],objectid=a['objectid'],web_file=f,web_row=i,
                          native_file=file,native_row=row,hausdorff_m=round(old.hausdorff_distance(body),3),
                          web_back_m2=round(old.area,2),native_m2=round(body.area,2)))
    table('Vugg-Czech-offsets.csv',shift)
    before,prev,oldlinks=czech.controls(False)
    after,curr,newlinks=czech.controls(True)
    def indexed(links):
        return {(r['site'],r['district']):r['overlap_m2'] for r in links if r['district']}
    a,b=indexed(oldlinks),indexed(newlinks)
    diff=[dict(site=k[0],district=k[1],web_back_m2=a.get(k,''),native_m2=b.get(k,''),
               change='native only' if k not in a else 'web only' if k not in b else 'both')
          for k in sorted(a.keys()|b.keys())]
    table('Vugg-Czech-grid.csv',diff)
    return prev,curr,diff


def district_data(previous,current):
    original={n[0]['number'] for n in czech.next_districts(previous) if not n[1]}
    assert len(original)==54
    remaining={d['number'] for d in current if not d['deposits']}
    all_ids=original | remaining | {d['number'] for d in previous if not d['deposits']}
    bodies={}
    for f in czech.read('czperm37.json')['features']:
        n=f['properties']['cislo']
        if n in all_ids:
            bodies[n]=sh.from_geojson(json.dumps(f['geometry']))
    objects=defaultdict(list)
    meta={}
    for gf,(a,poly) in inventory()[0].items():
        key=a['SUBREGISTR_KOD'][0]+a['CIS_LOZ']
        objects[key].append(poly)
        meta[key]=a
    objects={k:sh.union_all(v) for k,v in objects.items()}
    keys=list(objects)
    idx=sh.STRtree(list(objects.values()))
    matches={}
    for n,g in bodies.items():
        ll=[]
        for j in idx.query(g,predicate='intersects'):
            k=keys[j]
            overlap=g.intersection(objects[k]).area
            if overlap>=1:
                ll.append((k,round(overlap,2),round(100*overlap/g.area,4),round(100*overlap/objects[k].area,4)))
        matches[n]=sorted(ll,key=lambda t:(-t[1],t[0]))
    return original,remaining,bodies,matches,objects,meta


# Curated former extraction references for the 54 leads at 4d371d4.
# A country record is a deposit or area reference. Related IDs remain visible.
PICKS = [
 ('5159000','1-0062','Licoměřice–Březinka','Uranium','Combined methods. Boundaries differ from the cancelled resource.'),
 ('3024900','7-0575','Koterov','Construction stone','The former basalt working covers only part of the district.'),
 ('3062801','7-0608','Černovice','Sand and gravel','The large intersection is with I. Tiny contacts with II and III cannot identify additional pits.'),
 ('3164300','7-0966','Stéblová 2','Sand and gravel','One former deposit spans IV and VI. Two districts do not prove separate workings.'),
 ('3051900','7-0343','Držovice','Brick material','Former surface deposit. Clay-bearing materials are listed.'),
 ('3036100','7-0024','Opatovice 19','Construction stone','Both registers indicate greywacke. The suffix is part of the survey name.'),
 ('3137301','7-0763','Šatov','Brick material','Former clay working. The district and deposit largely coincide.'),
 ('3124200','7-1146','Chlum–Škalí','Dimension stone','Granite and granodiorite listed. District describes granodiorite.'),
 ('5223600','1-0029','Zadní Chodov','Uranium','U0741402 also covers much of this ground. Keep one area reference pending shaft records. U5281900 concerns a dump.'),
 ('3159000','6-0083','Trněný Újezd–Holý vrch','Limestone','A small part of the limestone district intersects this former deposit. No district-wide extraction inferred.'),
 ('5213600','1-0033','Bytíz · shaft 19','Uranium, Polymetallic ore','The Příbram deposit extends across Bytíz, Brod and Lešetice. Shaft 19 locates the surface reference. Gold deposit U9118500 is distinct.'),
 ('3009900','7-0858','Ponědrážka','Sand and gravel','Horusice I has a different name. The overlap locates the survey object without establishing the same operation.'),
 ('3057400','7-0646','Chodová Planá','Brick material','The clay deposit includes the district area.'),
 ('3050400','7-0463','Vážany','Brick material','Former surface extraction in clay and marl.'),
 ('3131200','7-0698','Malé Hoštice','Brick material','The district covers additional ground beyond the deposit.'),
 ('3143700','7-0744','Hrachovec–Krhová','Brick material','The compound name belongs to the former deposit.'),
 ('3004000','7-0199','Poděbrady–Kluk','Sand and gravel','One area reference for the 2010 operation. Neither U ID can be assigned to one numbered excavation.'),
 ('3012000','7-0297','Ostrožská Nová Ves','Sand and gravel','Former extraction from water. Additional heavy minerals are listed without evidence for individual recovery.'),
 ('3060900','7-0610','Olšany','Construction stone','Greywacke and conglomerate listed. District describes Culm greywacke.'),
 ('3050800','7-0965','Malenovice','Brick material','Former surface extraction. The additional V designation alone would not establish production.')
]


def references(put,table):
    prev,curr,diff=review(table)
    history,gaps,areas,hits,bodies,attributes=district_data(prev,curr)
    old={r['number']:r for r in prev}
    current={r['number']:r for r in curr}
    cards=[]
    visible={}
    dd,g,_,_=next(t for t in czech.rows('cd') if t[0]['id_dd']==5944)
    assert dd['nazev_dila']=='Jáma č.19' and dd['signatury']=='GF P132716'
    shaft=sh.Point(g['x'],g['y'])
    state=sh.from_geojson(json.dumps(czech.read('czstat37.json')['features'][0]['geometry']))
    for num,n,name,goods,note in PICKS:
        a=attributes['U'+num]
        method=a['TEZBA'].split(' ',1)
        assert n in history and method[0]=='dřívější' and method[1] in czech.MODES
        poly=bodies['U'+num]
        # Do not plot the centroid of an inferred common operation.
        pos=max(sh.get_parts(poly),key=lambda p:p.area).representative_point()
        basis='Former deposit · interior of largest component'
        if n=='1-0033':
            pos=shaft
            basis='DD 5944 · shaft collar · sample position underground unknown'
        if n=='7-0199':
            pos=poly.intersection(areas[n]).representative_point()
            basis='Area reference · U3004000 inside district 7-0199'
        assert state.contains(pos) and poly.contains(pos)
        x,y=(round(v,7) for v in inverse(pos.x,pos.y))
        key='CZU-'+num
        related=[k for k in sorted(history) if any(t[0]=='U'+num for t in hits[k])]
        assert n in related
        source='U'+num
        refs=sorted([(a['cislo_gf'],a['objectid'],f,i) for a,p,f,i in drawings().values()
                     if a.get('cis_loz')==num])
        head=refs[0]
        url=czech.query('ca','objectid',head[1]).replace('/10/query','/40/query')
        locator='ČGS · '+source+' · GF '+', '.join(v[0] for v in refs)
        primary,_,secondary=goods.partition(', ')
        put(key,'CZU',x,y,'Czech Republic','',name,'Former extraction',primary,secondary,czech.MODES[method[1]],
            url,goods,locator=locator,file='survey38/'+head[2],position=basis,czOld=num)
        visible[source]=key
        cards.append(dict(site=key,area=name,district=n,deposit=source,longitude=x,latitude=y,
            commodity=goods,method=czech.MODES[method[1]],point=basis,inside_district=areas[n].contains(pos),
            other_district_tests=' | '.join(related),limit=note,drawings=' | '.join(
                f'{gf} · objectid {oid} · {f} row {i}' for gf,oid,f,i in refs),
            source=url,district_url=current[n]['url']))
    table('Vugg-Czech-former.csv',cards)
    audit=[]
    for n in sorted(areas):
        d=current[n]
        if n in history:
            audit_class='54 previously unmatched'
        else:
            audit_class='Other earlier gap'
        mapped=sorted({visible[k] for k,*_ in hits[n] if k in visible})
        sources=sorted({k[0] for k,*_ in hits[n]})
        for k,m2,pc,share in hits[n] or [('',None,None,None)]:
            evidence=attributes.get(k,{})
            why='No reported intersection'
            if k:
                status=evidence.get('TEZBA') or ''
                if 'z vrtu' in status:why='Borehole'
                elif status=='dosud netěženo':why='Unmined'
                elif k in visible:why='Mapped deposit reference'
                elif k.startswith('U'):why='Other former object · identity open'
                elif k.startswith('B') and status:why='Check native B contact'
                else:why='Other register · context only'
            audit.append(dict(district=n,name=d['name'],resource=d['mineral'],review=audit_class,
                web_B=old[n]['deposits'],native_B=d['deposits'],registers=' '.join(sources),
                linked_refs=' | '.join(mapped),deposit=k,overlap_m2=m2,district_pct=pc,deposit_pct=share,
                decision=why,site=visible.get(k,''),district_url=d['url'],
                reference=(SERVICES['geo']+'/query?where=CIS_LOZ%3D%27'+k[1:]+'%27&outFields=*&returnGeometry=false&f=pjson') if k else ''))
    table('Vugg-Czech-followup.csv',audit)
    # One geometry contains several ponds. The ratios below do not assign pond numbers.
    a,b,g=bodies['U3004000'],bodies['U3004001'],areas['7-0199']
    wet=dict(area=round(g.area,2),first=round(g.intersection(a).area,2),second=round(g.intersection(b).area,2),
             common=round(g.intersection(a).intersection(b).area,2),union=round(g.intersection(a.union(b)).area,2))
    assert abs(wet['first']+wet['second']-wet['common']-wet['union'])<.03
    return dict(cards=cards,audit=audit,wet=wet,urls={k:v for k,v in URLS.items() if not k.endswith('json')})

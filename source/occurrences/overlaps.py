"""Compare the *original* locations. No automatic entity links or edits to either inventory."""
from collections import Counter, defaultdict
import xml.etree.ElementTree as ET
import csv
import base64
from pathlib import Path
import json
import math
import re

from pyproj import Transformer
import pyogrio
import shapely as sh
from inventory_inputs import INPUTS

def ayala(cvc,s,a,save):
    """Two different image grids. Pixel coordinates start at upper left (corner, not centre)."""
    meta,_,geom,cols=pyogrio.raw.read('ay-rural.gml')
    assert meta['crs']=='EPSG:25830' and len(geom)==26
    refs=dict(zip(meta['fields'],cols))['REF_CATASTRAL']
    parcels=list(zip(refs,sh.from_wkb(geom)))
    map_urls=[INPUTS[k] for k in sorted(INPUTS) if k.startswith('ay70-')]
    assert len(map_urls)==4
    photos={k[8:-4]:v for k,v in INPUTS.items() if k.startswith('ay-ORTO_')}
    assert len(photos)==6
    rows=[]
    for label,key,x,y in [('A','ES-0086016',a['X'],a['Y']),('B',s['site_id'],s['longitude'],s['latitude'])]:
        e,n=Transformer.from_crs(4326,25830,always_xy=True).transform(x,y)
        pt=sh.Point(e,n)
        ref,poly=min(parcels,key=lambda t:t[1].distance(pt))
        mx,my=Transformer.from_crs(4326,3857,always_xy=True).transform(x,y)
        origin=math.pi*6378137
        res=2*origin/(2**17*256)
        rows.append(dict(label=label,site_id=key,longitude=x,latitude=y,e_25830=round(e,4),n_25830=round(n,4),
            photo_x=round((e-494900)*2,2),photo_y=round((4766400-n)*2,2),
            map_x=round((mx+origin)/res-64421*256,2),map_y=round((origin-my)/res-48137*256,2),
            nearest_rural=ref,covered=int(poly.covers(pt)),boundary_m=round(poly.boundary.distance(pt),2),
            distance_to_01000051100_m=round(dict(parcels)['01000051100'].distance(pt),2),
            rural_url=INPUTS['ay-rural.gml'],tiles_1970=' | '.join(map_urls),**photos,
            finding='No documented shared footprint or station crosswalk. Keep separate.'))
    assert [(r['nearest_rural'],r['covered']) for r in rows]==[('01000051100',1),('01000051096',0)]
    # Use the published standing-water geometry as one delineation, never as a high-water limit.
    water=ET.parse('ay-water.gml').getroot()
    feature,=water.findall('.//{*}StandingWater')
    fid=feature.attrib['{http://www.opengis.net/gml/3.2}id']
    assert fid.endswith('ES017HYSWTS0000000695661') and feature.find('.//{*}text').text=='Embalse de Maroño'
    coord,=feature.findall('.//{*}posList')
    values=list(map(float,coord.text.split()))
    shore=sh.Polygon(zip(values[::2],values[1::2]))
    assert shore.is_valid and abs(shore.area-87001.668)<1
    from cantabrian import parse
    report=' '.join(parse('marono.pdf')[144].split())
    assert all(item in report for item in ('ES051MAR002700','1990','0,27 km2'))
    import rasterio
    with rasterio.open('ay-mdt5.tif') as dem:
        assert dem.crs.to_epsg()==25830 and tuple(dem.transform)[:6]==(5,0,494900,0,-5,4766400)
        grid=dem.read(1)
    assert '316,25 m' in ' '.join(parse('ay-plan.pdf')[18].split())
    for row in rows:
        pt=sh.Point(row['e_25830'],row['n_25830'])
        i,j=math.floor((4766400-pt.y)/5),math.floor((pt.x-494900)/5)
        elevation=int(grid[i,j])
        local=grid[i-1:i+2,j-1:j+2]
        row.update(grid_row_0=i,grid_col_0=j,terrain_m=elevation,nearby_min_m=int(local.min()),nearby_max_m=int(local.max()),
                   south_profile_m=' '.join(map(str,grid[i:i+11,j])),normal_max_m=316.25,
                   terrain_url=INPUTS['ay-mdt5.tif'],level_url=INPUTS['ay-plan.pdf']+'#page=19')
        row.update(water_feature=fid,distance_to_water_polygon_m=round(pt.distance(shore),2),
                   water_geometry_ha=round(shore.area/10000,4),water_url=INPUTS['ay-water.gml'],
                   plan_id='ES051MAR002700',plan_max_ha=27,dam_year=1990,plan_url=INPUTS['marono.pdf']+'#page=145')
    clipped=shore.intersection(sh.box(494900,4766000,495300,4766400))
    water_shape=[[[round(2*(x-494900),2),round(2*(4766400-y),2)] for x,y in g.exterior.coords]
                 for g in sh.get_parts(clipped)]
    save('Vugg-Ayala.csv',rows)
    # GeoAraba tiles, unmodified. Rural-parcel outlines are clipped to the WMS window.
    tile_images=[base64.b64encode(Path(k).read_bytes()).decode('ascii')
                 for k in sorted(INPUTS) if k.startswith('ay70-')]
    window=sh.box(494900,4766000,495300,4766400)
    outlines=[]
    for ref,poly in parcels:
        for part in sh.get_parts(poly.intersection(window)):
            if part.geom_type!='Polygon' or part.is_empty:continue
            rings=[[[round(2*(u-494900),2),round(2*(4766400-v),2)] for u,v in ring.coords]
                   for ring in [part.exterior,*part.interiors]]
            outlines.append((ref if ref in ('01000051100','01000051096') else '',rings))
    cvc['ayala']=dict(points=rows,photos=photos,tiles=map_urls,images=tile_images,parcels=outlines,water=water_shape)

def field_cards(rows,norm):
    # A card identifies its BDMIN point. The further comparison to CVC is a name test only.
    from cantabrian import parse
    with open('../../Vugg-Castilla-Leon.csv',encoding='utf-8-sig') as fp:
        cards={r['site_id']:r for r in csv.DictReader(fp)}
    documents={}
    counts=Counter()
    for row in rows:
        row.update(card_station='',card_url='',card_name='',card_e='',card_n='',card_name_test='')
        key=row['bdmin']
        if key not in cards:continue
        r=cards[key]
        if r['input'] not in documents:documents[r['input']]=parse(r['input'])
        p=documents[r['input']][int(r['page'])-1]
        assert re.search(r'BDMIN\s+'+key[3:]+r'\b',p)
        assert re.search(r'ED ?50',p,re.I) and re.search(r'Huso\s+30\b',p)
        e,n=[int(x.replace('.','')) for x in re.findall(r'UTM[XY]\s+([0-9.]+)',p)]
        assert (e,n)==(row['bdmin_inverse_e'],row['bdmin_inverse_n'])
        name=re.search(r'Nombre[ \t]*([^\n\r]*)',p)[1].strip()
        # Take the name field immediately after northing and before the numeric use code.
        # Wrapped names are left open. Footnote indices are excluded.
        tail=row['main_line'].split(str(row['cvc_n']),1)[1].strip()
        label=re.split(r'(?:^|\s)(?:\(\d+\)\s+)?\d+(?:-\d+)?(?:\s|$)',tail,maxsplit=1)[0]
        match='same line name' if name and norm(name)==norm(label) else ('card unnamed' if not name else 'check scan')
        counts[match]+=1
        row.update(card_station=r['station'],card_url=r['url'],card_name=name,card_e=e,card_n=n,card_name_test=match)
    print('Printed cards',counts)
    assert sum(counts.values())==41

def register(stations,results,pairs,tree,keys,save,cvc,main,norm,spellings,states):
    lines=defaultdict(list)
    for page,content in enumerate(main,1):
        for line in content.splitlines():
            coords=re.search(r'\b(\d{6})\s+(\d{7})\b',line)
            if coords:lines[coords.groups()].append((page,' '.join(line.split())))
    def tokens(raw):
        return {norm(s) for s in re.split('[,/]',raw) if norm(s)}
    # Include the 265 exact-coordinate stations as competitors on the reverse search.
    eligible={r['site_id']:(int(r['easting']),int(r['northing'])) for r in stations
              if r['decision'] in ('mapped','existing metres')}
    reverse=sh.STRtree([sh.Point(p) for p in eligible.values()])
    codes=list(eligible)
    groups={}
    rows=[]
    for s in stations:
        if s['decision']!='mapped' or s['distance_m']>250:continue
        site=s['site_id']
        pos=eligible[site]
        candidates=sorted((math.dist(pos,pairs[keys[j]]),keys[j]) for j in
                          tree.query(sh.Point(pos),predicate='dwithin',distance=250))
        assert round(candidates[0][0],1)==s['distance_m']
        matches=lines[s['easting'],s['northing']]
        assert matches,site
        matches.sort(key=lambda item:(s['station'] not in item[1].split(),item[0]))
        page,line=matches[0]
        town=s['located_at'].rsplit(' ',1)[0]
        groups[site]=[]
        for d,k in candidates:
            src=results[k]
            a=json.loads(src[-1])
            material=(a['Sustancia'] or '').strip()
            left,right=tokens(s['materials']),tokens(material)
            relation=('unknown' if not left or not right else 'same' if left==right else
                      'partial' if left & right else 'different')
            back=sorted(codes[j] for j in reverse.query_nearest(sh.Point(pairs[k]),all_matches=True))
            nearest=d==candidates[0][0]
            mutual=nearest and back==[site] and ' | ' not in s['nearest_working']
            same_sheet=int(s['sheet'])==int(k[3:7])
            same_town=bool(spellings(town)&spellings(a['Municipio'] or ''))
            same_state=states[s['state']]==a['Estado_Explotacion']
            row=dict(site_id=site,bdmin=k,distance_m=round(d,1),nearest=int(nearest),
                     candidates=len(candidates),reverse_nearest=' | '.join(back),unique_mutual=int(mutual),
                     material_test=relation,town_agrees=int(same_town),sheet_agrees=int(same_sheet),
                     state_agrees=int(same_state),cvc_material=s['materials'],bdmin_material=material,
                     cvc_at=s['located_at'],bdmin_town=a['Municipio'],bdmin_province=a['Provincia'],
                     cvc_state=states[s['state']],bdmin_state=a['Estado_Explotacion'],
                     cvc_e=pos[0],cvc_n=pos[1],bdmin_inverse_e=pairs[k][0],bdmin_inverse_n=pairs[k][1],
                     sheet=s['sheet'],annex_line=s['source_line'],annex_url=s['url'],
                     main_page=page,main_line=line,main_url=INPUTS['cvc-main.pdf']+'#page='+str(page),
                     all_main_pages=' | '.join(str(p) for p,_ in matches),
                     bdmin_input=src[15],bdmin_row=src[16],bdmin_url=src[18],action='keep separate')
            groups[site].append(row)
            rows.append(row)
            if site=='CVC-1115' and k=='ES-0086016':ayala(cvc,s,a,save)
    assert len(groups)==235 and 'ayala' in cvc
    for group in groups.values():
        first=group[0]
        # A mutually closest pair can still have other candidates inside the search radius.
        review=('multiple neighbours' if len(group)>1 else
                'competing station' if not first['unique_mutual'] else
                'material labels' if first['material_test']!='same' else
                'location labels' if not (first['town_agrees'] and first['sheet_agrees']) else
                'state differs' if not first['state_agrees'] else 'concordant labels')
        for row in group:row['review']=review
    field_cards(rows,norm)
    cvc['overlaps']=groups
    save('Vugg-Spain-overlaps.csv',rows)
    print('Overlap pairs',len(rows),Counter(group[0]['review'] for group in groups.values()))

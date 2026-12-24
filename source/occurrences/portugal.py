"""DGEG, mainland Portugal. Each marker indexes a cadastre number, never a count of pits."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import shapely as sh
from pyproj import Transformer
from inventory_inputs import INPUTS

ROCKS=dict(item.split('=') for item in """Granito=Granite
Calcário=Limestone
Areia=Sand
Argila=Clay
Mármore=Marble
Marga=Marl
Xisto=Schist
Saibro=Saibro
Calcário dolomítico=Dolomitic limestone
Basalto=Basalt
Gesso=Gypsum
Ardósia=Slate
Gabro=Gabbro
Dolerito=Dolerite
Quartzito=Quartzite
Gnaisse=Gneiss
Diorito=Diorite
Granodiorito=Granodiorite
Pórfiro=Porphyry
Sienito nefelínico=Nepheline syenite
Grauvaque=Greywacke""".splitlines())

def read(name):
    return json.loads(Path(name).read_bytes())

def register(put,table):
    native=read('pt-areas.json')
    assert native['spatialReference']['wkid']==3763 and not native.get('exceededTransferLimit')
    other=read('pt-wgs.geojson')['features']
    by_oid={f['properties']['objectid']:f for f in other}
    assert len(by_oid)==len(other)==len(native['features'])==read('pt-count.json')['count']==1510
    project=Transformer.from_crs(3763,4326,always_xy=True)
    groups=defaultdict(list)
    rows=[]
    ids=Counter(f['attributes']['inspireid'] for f in native['features'])
    for i,f in enumerate(native['features'],1):
        a=f['attributes']
        oid=a['objectid']
        wgs=by_oid.pop(oid)
        assert a==wgs['properties']
        reg=(a['n_cadastro'] or '').strip()
        mapped=a['situacao']=='Pedreira'
        key='PTQ-'+reg if mapped else ''
        url=INPUTS['pt-wgs.geojson'].replace('1%3D1','objectid%3D'+str(oid))
        row=dict(site_id=key,input='pt-areas.json',feature=i,**a,
                 id_frequency=ids[a['inspireid']],decision='indexed' if mapped else 'excluded status',
                 native_area_ha='',anchor='',easting='',northing='',longitude='',latitude='',url=url)
        rows.append(row)
        if not mapped:continue
        geom=sh.build_area(sh.MultiLineString(f['geometry']['rings']))
        assert reg.isdigit() and geom.is_valid and geom.area>0
        row['native_area_ha']=round(geom.area/10000,6)
        groups[key].append((row,geom,sh.from_geojson(json.dumps(wgs['geometry']))))
    assert not by_oid and len(groups)==851 and sum(map(len,groups.values()))==878
    for key,parts in groups.items():
        records=[row for row,_,_ in parts]
        assert all(len({str(r[k]).strip() for r in records})==1 for k in ('nome','rocha','classe','distrito'))
        row,largest,wgs=max(parts,key=lambda part:part[1].area)
        footprint=sh.union_all([g for _,g,_ in parts])
        pt=largest.representative_point()
        x,y=map(lambda v:round(v,8),project.transform(pt.x,pt.y))
        assert -10<x<-6 and 36.9<y<42.2 and largest.contains(pt) and wgs.contains(sh.Point(x,y))
        row.update(anchor=1,easting=round(pt.x,4),northing=round(pt.y,4),longitude=x,latitude=y)
        raw=row['rocha'] or ''
        goods=', '.join(ROCKS[r.strip()] for r in raw.split(',') if r.strip())
        def joined(field):
            return ', '.join(dict.fromkeys(v.strip() for r in records for v in (r[field] or '').split(',') if v.strip()))
        # Preserve outlines for inspection at card scale, never for legal measurements.
        x0,y0,x1,y1=footprint.bounds
        scale=200/max(x1-x0,y1-y0)
        def pixel(u,v):
            return [round(110+(u-(x0+x1)/2)*scale,2),round(110-(v-(y0+y1)/2)*scale,2)]
        rings=[[pixel(u,v) for u,v in ring.coords] for g in sh.get_parts(footprint.simplify(.2/scale))
               for ring in [g.exterior,*g.interiors]]
        put(key,'PTQ',x,y,'Portugal',row['distrito'],row['nome'].strip(),'Quarry licence',
            goods,'','',row['url'],raw,file='pt-areas.json',sourceRow=row['feature'],
            locator='DGEG · EMM 0 · cadastro '+key[4:]+' · OBJECTID '+str(row['objectid']),
            locality=joined('concelho'),position='Interior point of largest source feature · EPSG:3763',
            ptArea=round(footprint.area/10000,4),ptType=joined('tipo_producao'),ptClass=row['classe'],
            ptFeatures=[[r['objectid'],r['feature'],r['inspireid'],r['id_frequency']] for r in records],
            ptShape=rings,ptPixel=pixel(pt.x,pt.y))
    table('Vugg-Portugal.csv',rows)

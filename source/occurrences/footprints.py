"""Screen Tang & Werner v2 against public mine positions without assigning identities.
Run in source/occurrences. 'python footprints.py --fetch' retrieves the five source components.
"""
import base64
from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import shutil
import sys
from urllib.request import urlopen

import numpy as np
import pyogrio
from pyproj import CRS, Transformer
import shapely as sh

DOI='https://doi.org/10.5281/zenodo.7894216'
PREFIX='https://zenodo.org/records/7894216/files/74548_projected%20polygons.'
FILES={
    'dbf': (22588206, 'd1b9847533ea5fef09e262a015505e0b'),
    'cpg': (5, 'ae3b3df9970b49b6523e608759bc957d'),
    'shp': (296232260, '3555c57dd5b1b041082316ed40959553'),
    'shx': (596484, 'b7d85a78f10dfb2b5d2cc1096c5c2644'),
    'prj': (371, '7cd01c5bcf1db30cf296bf066430b068'),
}
def sources(fetch=False):
    files=[]
    for ext,(size,md5) in FILES.items():
        name='tmp/footprints.'+ext
        path=Path(name)
        url=PREFIX+ext+'?download=1'
        if fetch and not path.exists():
            path.parent.mkdir(exist_ok=True)
            tmp=path.with_suffix('.part')
            with urlopen(url,timeout=150) as src,tmp.open('wb') as dest:
                shutil.copyfileobj(src,dest,2**20)
            assert tmp.stat().st_size==size and hashlib.md5(tmp.read_bytes()).hexdigest()==md5
            tmp.replace(path)
        assert path.stat().st_size==size and hashlib.md5(path.read_bytes()).hexdigest()==md5
        files.append(dict(file=name,url=url,bytes=size,publisher_md5=md5,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                          authors='Liang Tang and Tim T. Werner (2023)',edition='v2',license='CC BY 4.0',doi=DOI))
    return files

def positions(rows,extra):
    points=[]
    for row in rows:
        if not row[7].startswith(('ON-','BC-','NODD-')):
            points.append((row[7],1,*row[:2]))
    seq=Counter()
    for k,x,y in extra:
        key=rows[k][7]
        assert not key.startswith(('ON-','BC-','NODD-'))
        seq[key]+=1
        points.append((key,1+seq[key],x,y))
    return points

def units(coords,world):
    # Assign only a marker to a map interior, never the polygon to a sovereign owner.
    meta,_,wkb,(tags,)=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326' and len(tags)==298
    tree=sh.STRtree(sh.points(coords))
    flags=defaultdict(list)
    for geom,tag in zip(sh.from_wkb(wkb),tags):
        if not geom.is_valid:geom=sh.make_valid(geom)
        for i in tree.query(geom,predicate='contains'):flags[int(i)].append(tag)
    codes={r['code'] for r in world}
    return [v[0] if len(v)==1 and v[0] in codes else '' for i in range(len(coords)) for v in [flags[i]]]

def geometry():
    meta,fids,wkb,(ids,names,length,areas)=pyogrio.raw.read('tmp/footprints.shp',return_fids=True)
    assert list(meta['fields'])==['OBJECTID','Name','Shape_Le_1','Shape_Area']
    assert CRS(meta['crs']).equals(CRS.from_epsg(6933))
    assert np.array_equal(ids,np.arange(1,74549)) and np.array_equal(ids,fids+1)
    poly=sh.from_wkb(wkb)
    assert np.all(sh.get_type_id(poly)==3) and not np.any(sh.get_num_interior_rings(poly))
    assert np.max(abs(sh.area(poly)-areas))<.001 and np.max(abs(sh.length(poly)-length))<.000001
    return poly,names,areas

def sketches(geom,marks):
    # Schematic in source equal-area coordinates. Check topology after quantizing too.
    bounds=sh.bounds(geom)
    origin=bounds[:,:2]
    span=np.max(bounds[:,2:]-origin,axis=1)
    simplified=sh.simplify(geom,span/95,preserve_topology=False)
    ok=(sh.get_type_id(simplified)==3)&~sh.is_empty(simplified)&(sh.get_num_coordinates(simplified)<=180)
    take=np.flatnonzero(ok)
    xy,parent=sh.get_coordinates(simplified[take],return_index=True)
    ix=take[parent]
    quant=np.rint((xy-origin[ix])*255/span[ix,None]).astype('uint8')
    test=sh.polygons(sh.linearrings(quant,indices=parent))
    cursor=np.cumsum(sh.get_num_coordinates(simplified[take]))
    good=sh.is_valid(test)&sh.contains_xy(test,*((marks[take]-origin[take])*255/span[take,None]).T)
    rel=np.rint((marks-origin)*255/span[:,None]).astype(int)
    good &= sh.contains_xy(test,*rel[take].T)
    ans={}
    for j in np.flatnonzero(good):
        i=take[j]
        start=cursor[j-1] if j else 0
        ring=quant[start:cursor[j]-1]
        ans[i]=base64.b64encode(bytes(rel[i].tolist())+ring.tobytes()).decode('ascii')
    return ans

def build(rows,extra,world,table):
    table('Vugg-footprint-sources.csv',sources())
    points=positions(rows,extra)
    poly,names,areas=geometry()
    # Preserve suspect records and reasons, without "fixing" source geometry.
    valid=sh.is_valid(poly)
    keep=valid&(areas>=100)
    selected=np.flatnonzero(keep)
    shapes=poly[keep]
    togeo=Transformer.from_crs(6933,4326,always_xy=True)
    togrid=Transformer.from_crs(4326,6933,always_xy=True)
    xy=sh.get_coordinates(sh.point_on_surface(shapes))
    coords=np.round(np.column_stack(togeo.transform(*xy.T)),7)
    assert np.all(sh.contains_xy(shapes,*togrid.transform(*coords.T)))
    codes=units(coords,world)
    print('footprint screen',len(selected),Counter(codes).most_common(8),flush=True)
    pts=sh.points(*togrid.transform(*np.array([v[2:] for v in points]).T))
    inside=defaultdict(list)
    # No distance tolerance, centroid buffer or spatial identity inference.
    aa,bb=sh.STRtree(pts).query(shapes,predicate='contains')
    for i,j in zip(aa,bb):inside[i].append(points[j])
    diagrams=sketches(shapes,xy)
    print('diagrams',len(diagrams),'pairs',len(aa),'matched',len(inside),flush=True)
    payload=[]
    audit=[]
    matches=[]
    info=defaultdict(Counter)
    for k,shape in enumerate(poly):
        code='TW-'+str(k+1)
        row=dict(id=code,objectid=k+1,original_name=names[k],area_m2=areas[k],decision='',longitude='',latitude='',
                 map_unit='',interior_positions='',sketch='')
        audit.append(row)
        if not keep[k]:
            row['decision']=sh.is_valid_reason(shape) if not valid[k] else 'under 100 m²'
            continue
        i=len(payload)
        assert selected[i]==k
        x,y=coords[i]
        unit=codes[i]
        hits=sorted(inside.get(i,[]))
        row.update(decision='mapped',longitude=x,latitude=y,map_unit=unit,interior_positions=len(hits),
                   sketch='yes' if i in diagrams else 'omitted')
        info[unit]['polygons']+=1
        info[unit]['no_points']+=not hits
        info[unit]['positions']+=len(hits)
        links=[]
        for key,n,lon,lat in hits:
            matches.append(dict(footprint=code,record=key,position=n,longitude=lon,latitude=lat))
            links.append([key,n])
        payload.append([k+1,x,y,unit,round(float(areas[k]),2),links,diagrams.get(i,'')])
    table('Vugg-footprints.csv',audit)
    table('Vugg-footprint-points.csv',matches)
    table('Vugg-footprint-coverage.csv',[dict(code=r['code'],name=r['name'],**{a:info[r['code']][a] for a in ('polygons','no_points','positions')})
        for r in [*world,dict(code='',name='No single listed interior')]])
    return payload

if __name__=='__main__':
    if '--fetch' in sys.argv:
        print(sources(fetch=True))
    else:
        import gzip,json,csv
        def table(name,rows):
            with (Path('../..')/name).open('w',encoding='utf-8-sig',newline='') as fp:
                writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(rows)
        # Standalone audit against an existing public build.
        m=json.load(gzip.open('release/mines.gz'))
        build(m['rows'],m['extra'],m['world'],table)

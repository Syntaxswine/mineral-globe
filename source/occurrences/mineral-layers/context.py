"""Recheck primary lists and sample the regional map layers. No web calls.
Run from occurrences with --source PATH_TO_ORIGINAL_SOURCE_FOLDER [--write].
"""
import csv,io,json,zipfile,hashlib,argparse
from pathlib import Path
from math import floor
from collections import defaultdict
def hashb(b):return hashlib.sha256(b).hexdigest()
def sources(s,want):
    d={}
    def add(src,num,code,fields):
        if (src,str(code)) in want:
            assert (src,str(code)) not in d
            d[src,str(code)]=(num,fields)
    with zipfile.ZipFile(s/'occurrences/mrds.zip')as z,io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')as f:
        for i,r in enumerate(csv.DictReader(f),2):
            add('MRDS',i,r['dep_id'],[r['ore'],r['gangue']])
    with (s/'occurrences/MED_export.csv').open(encoding='utf8')as f:
        next(f)
        for i,line in enumerate(f,2):
            v=line.rstrip('\r\n').split('\t')
            if v[2]=='1' and v[7]=='mindat':add('MED',i,v[0],[v[-1]])
    with (s/'of2009-1034_data/VMS.tab').open(encoding='mac_roman',newline='')as f:
        for i,r in enumerate(csv.reader(f,delimiter='\t'),1):
            if ( 'VMS',str(i))in want:add('VMS',i,i,[r[40]])
    assert set(d)==want
    return d
def main(s,write):
    import shapely as sh
    from pyproj import Transformer
    root=Path(__file__).resolve().parents[3]
    data=list(csv.DictReader((root/'Vugg-Overprint-records.csv').open(encoding='utf8')))
    raw=sources(s,{(r['source'],r['code'])for r in data})
    rocks=s/'glim_wgs84_0point5deg.txt.asc'
    grid=[row.split()for row in rocks.read_text().splitlines()[6:]]
    assert len(grid)==360 and all(len(r)==720 for r in grid)
    faults=s/'faults.geojson'
    lines=[];meta=[]
    for j,f in enumerate(json.loads(faults.read_bytes())['features'],1):
        p=f['properties']
        if p['catalog_name']=='Bird 2003' or p.get('slip_type') in ['Anticline','Syncline','Spreading_Ridge']:continue
        assert f['geometry']['type']=='LineString'
        lines.append(sh.LineString([v[:2]for v in f['geometry']['coordinates']]))
        meta.append((j,p['catalog_name'],p.get('catalog_id') or '',p.get('name') or p.get('fs_name') or ''))
    assert len(lines)==11381
    tree=sh.STRtree(lines)
    cache={}
    def location(x,y):
        if (x,y)in cache:return cache[x,y]
        row=floor(2*(90-y));col=floor(2*(180+x))
        assert abs(y)<65 and abs(x)<165
        # Original trace vertices in a WGS84 azimuthal equidistant plane
        # centred on this record. Search box comfortably encloses 15 km.
        nearby=sorted(tree.query(sh.box(x-.5,y-.25,x+.5,y+.25)))
        hit=['']*5
        if nearby:
            project=Transformer.from_crs('EPSG:4326',f'+proj=aeqd +lat_0={y} +lon_0={x} +ellps=WGS84',always_xy=True).transform
            km,i=min((sh.transform(lines[j],project,interleaved=False).distance(sh.Point(0,0))/1000,j)for j in nearby)
            if km<=15:hit=[round(km,3),*meta[i]]
        cache[x,y]=[row+1,col+1,int(grid[row][col]),*hit]
        return cache[x,y]
    result=io.StringIO()
    out=csv.writer(result,lineterminator='\n')
    out.writerow('candidate,source,code,original_row,remaining_terms,remaining_sha256,grid_row,grid_column,glim,fault_km,gem_feature,gem_catalog,gem_id,gem_name'.split(','))
    for r in data:
        num,fields=raw[r['source'],r['code']]
        assert num==int(r['original_row'])
        target=r['mineral'].casefold()
        classes=[sorted(set(term.strip().casefold() for term in field.split(',')if term.strip()))for field in fields]
        assert any(target in c for c in classes)==(r['evidence']=='listed'),(r,fields)
        rest=[[t for t in group if t!=target]for group in classes]
        sha=hashb(json.dumps(rest,ensure_ascii=False,separators=(',',':')).encode())
        out.writerow([r['candidate'],r['source'],r['code'],num,sum(map(len,rest)),sha,*location(float(r['longitude']),float(r['latitude']))])
    def emit(name,b):
        p=root/name
        if write:p.write_bytes(b)
        else:assert p.read_bytes()==b,name
    emit('Vugg-Overprint-context.csv',result.getvalue().encode())
    keys=['occurrences/mrds.zip','occurrences/MED_export.csv','of2009-1034_data/VMS.tab',rocks.name,faults.name]
    emit('Vugg-Overprint-inputs.csv',('path,sha256\n'+''.join(k+','+hashb((s/k).read_bytes())+'\n'for k in keys)).encode())
    print('Rechecked',len(raw),'source records,',len(cache),'mapped locations,',len(data),'record tests')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',required=True,type=Path)
    parser.add_argument('--write',action='store_true')
    opt=parser.parse_args()
    main(opt.source,opt.write)

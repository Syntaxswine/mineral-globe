"""Store each EGT ring as centimetres relative to its labelled interior point.
Run after mines.py. The web build uses this small local file, never a map server.
"""
from pathlib import Path
from decimal import Decimal
import json,csv

P=Path(__file__).resolve().parent
def compact():
    with (P/'../../Vugg-Estonia-permits.csv').open(encoding='utf-8-sig',newline='')as f:
        keys={r['id']:(Decimal(r['x']),Decimal(r['y']))for r in csv.DictReader(f)}
    data=json.loads((P/'literature/eesti/active.json').read_bytes(),parse_float=Decimal)
    out={}
    for item in data['features']:
        id='EGT-'+item['properties']['maeeraldise_id']
        x,y=keys[id]
        polygons=[]
        for polygon in item['geometry']['coordinates']:
            rings=[]
            for ring in polygon:
                assert ring[0]==ring[-1]
                points=[]
                for u,v in ring[:-1]:
                    a,b=(u-x)*100,(v-y)*100
                    assert int(a)==a and int(b)==b
                    points.extend((int(a),int(b)))
                rings.append(points)
            polygons.append(rings)
        out[id]=polygons
    assert set(keys)==set(out)
    return json.dumps(out,sort_keys=True,separators=(',',':'))+'\n'
if __name__=='__main__':
    data=compact()
    (P/'estonia-areas.json').write_text(data,encoding='ascii',newline='\n')
    print(len(data),'bytes of EGT geometry')

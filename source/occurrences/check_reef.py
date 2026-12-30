"""Check public tables and embedded geometry. --sources also checks the 12 archived inputs."""
from pathlib import Path
import sys,json,csv,hashlib,math,re
from collections import Counter

root=Path('../..')
manifest=json.loads((root/'provenance.json').read_bytes())
encoded=(root/'Vugg-Reef.json').read_bytes()
assert b'const reefData='+encoded.strip()+b';' in (root/'index.html').read_bytes()
assert set(manifest['reef_audits'])=={f.name for f in (root/'Vugg-Reef.json',*root.glob('Vugg-Reef-*.csv')) if f.suffix in ('.json','.csv')}
for name,h in manifest['reef_audits'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
tables={}
for name,(cols,*data) in json.loads(encoded).items():
    with (root/f'Vugg-Reef-{name}.csv').open(encoding='utf-8-sig',newline='')as fp:
        it=csv.reader(fp)
        assert next(it)==cols
        for actual,row in zip(it,data,strict=True):
            for field,v in zip(actual,row,strict=True):
                if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) and not re.fullmatch(r'[+-]\d+(?:\.\d+)?',v):
                    assert field.startswith("'")
                    field=field[1:]
                assert field==('' if v is None else str(v)),(name,field,v)
    tables[name]=[dict(zip(cols,r,strict=True))for r in data]
assert {k:len(t)for k,t in tables.items()}==dict(sources=13,pit=1,collars=31,vertices=32,production=4,
    links=8,distances=7,growth=8,diamond=3,samples=21,steps=90,cells=1104,normalization=168,totals=104)

def read(name):
    with (root/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as fp:
        return list(csv.DictReader(fp))

# Identity, geometry and the separation of multiple positions at the same named site.
links={r['facility']:r for r in tables['links']}
assert {i:v['candidate'] for i,v in links.items() if v['placed']}=={
    'LSO0007':'AFR-LSO006','LSO0008':'AFR-LSO007','LSO0010':'AFR-LSO005','FJI0007':'IPP-FJI006'}
checked=set()
for r in read('Yearbook'):
    if r['facility'] in links:
        t=links[r['facility']]
        assert r['site']==(t['candidate']if t['placed']else '')
        assert all(r[k]==t['new_'+k] for k in ['operator','name','place','status'])
        checked.add(r['facility'])
assert checked==links.keys()
counts={r['code']:r for r in read('country-coverage')}
# The four later MinEx records contribute source points, without extra yearbook links.
lesotho={r['site']for r in read('MinEx-review')if r['code']=='LS'and r['site']}
assert lesotho=={'MXA-55720','MXA-2964','MXA-55721','MXA-48177'}
assert [[int(counts[k][c])for c in ('public_records','placed_ids','unplaced_ids')]for k in ('FJ','LS')]==[[10,2,3],[14+len(lesotho),4,12]]
assert sum(int(t['placed_ids']) for t in counts.values())==1258
site=tables['pit'][0]
xy=[(c['easting']-site['centroid_e'],c['northing']-site['centroid_n'])for c in tables['vertices']]
assert len(set(xy))==31 and xy[0]==xy[-1]
assert round(abs(sum(x*v-u*y for (x,y),(u,v)in zip(xy,xy[1:])))/2)==site['area_m2']==27509
assert site['site']=='FJP-1' and abs(site['scale_m_px']*site['bar_px']-100)<0.1
controls=tables['collars']
assert Counter(c['use'] for c in controls)=={'Fit':17,'Check only':7,'No isolated point used':7}
for r in controls:
    assert r['swapped']==(r['table']>=3)
    assert (r['easting'],r['northing'])==tuple(float(r['printed_'+k])for k in (
        ['northing','easting']if r['swapped']else ['easting','northing']))
assert max(c['residual_m']for c in controls if c['use']=='Fit')<1.22
assert 15.7<max(c['residual_m']or 0 for c in controls)<15.72
assert max(c['omit_m']or 0 for c in controls)<0.24
assert [v['tonnes'] for v in tables['production']]==[32435,5524]*2
assert [v['distance_m']for v in tables['distances'][-3:]]==[3655.3,308.4,58851.0]
assert [r['result'] for r in tables['diamond']]==['Detected','Separate solid','Not detected']
assert sum(r['basis']=='Association' for r in tables['growth'])==1

# Recalculate all formulas using only the workbook's arithmetic subset. Never execute cell text.
import ast,operator
from functools import lru_cache
cells={v['cell']:v for v in tables['cells']}
assert len(cells)==1104
operators={ast.Add:operator.add,ast.Div:operator.truediv,ast.Mult:operator.mul,ast.Pow:operator.pow}
def expr(n):
    if isinstance(n,ast.Name):return calc(n.id)
    if isinstance(n,ast.Constant)and type(n.value)in(int,float):return float(n.value)
    if isinstance(n,ast.UnaryOp)and isinstance(n.op,ast.USub):return -expr(n.operand)
    assert isinstance(n,ast.BinOp)and type(n.op)in operators
    a,b=expr(n.left),expr(n.right)
    if isinstance(n.op,ast.Pow):assert a==10 and abs(b)<20
    return operators[type(n.op)](a,b)

@lru_cache(None)
def calc(cell):
    r=cells[cell]
    if not r['formula']:return r['value']
    form=r['formula']
    match=re.fullmatch(r'=SUM\(([A-Z])(\d+):\1(\d+)\)',form)
    if match:
        col,start,stop=match.groups()
        return math.fsum(calc(col+str(i))for i in range(int(start),int(stop)+1)if col+str(i)in cells)
    assert form.startswith('=')
    return expr(ast.parse(form[1:].replace('^','**'),mode='eval').body)

assert sum(bool(t['formula']) for t in cells.values())==288
for cell,c in cells.items():
    assert math.isclose(calc(cell),c['value'],rel_tol=1e-12),(cell,c['value'],calc(cell))
for row in tables['totals']:
    col=row['cell'][0]
    local=math.fsum(calc(col+str(i))for i in range(row['first'],row['last']+1))
    assert math.isclose(local,row['step_sum'],rel_tol=1e-12)
    assert math.isclose(local,calc(row['cell']),rel_tol=1e-9)==row['agrees']==(row['cell']!='P65')
assert math.isclose(calc('P65'),2*calc('P61')+calc('P63')+calc('P64'),rel_tol=1e-12)
steps={v['row']:v for v in tables['steps']}
assert len(set(v['first']for v in steps.values()))==35
wh=[str(k)for k,v in steps.items()if v['lab']=='Woods Hole'and v['kind']=='Crush']
assert len(wh)==56 and sum(t['kind']=='Crush'for t in steps.values())==64
assert all(('Q'+k in cells)==('S'+k in cells)==(calc('O'+k)>6e-12)for k in wh)
assert sum(calc('O'+k)>6e-12 for k in wh)==43 and sum(calc('O'+k)>1e-10 for k in wh)==4
for t in tables['normalization']:
    ratio=calc(t['amount_cell'])/(calc('G'+str(t['row']))*calc(t['per_g_cell']))
    assert math.isclose(t['amount_over_mass_per_g'],ratio,rel_tol=1e-12)
    assert math.isclose(ratio,1,rel_tol=1e-8)==t['reconciles']
assert Counter(t['isotope']for t in tables['normalization'] if t['reconciles'])=={'⁴He':1,'²⁰Ne':56,'⁴⁰Ar':56}
print('Site controls, links, totals and 288 S2 formulas reproduced. P65 remains flagged.')
if '--sources'in sys.argv:
    import openpyxl,reef
    for r in tables['sources']:
        if not r['sha256']:
            assert 'indexed text' in r['file']
            continue
        raw=(reef.D/r['file']).read_bytes()
        assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
    assert reef.build()==tables
    book=openpyxl.load_workbook(reef.D/'ne5.xlsx')
    cached=openpyxl.load_workbook(reef.D/'ne5.xlsx',data_only=True).active
    assert '6E-12'in cached['Q2'].value and '1E-10'in cached['A146'].value
    expected={v.coordinate:v.value for row in cached.iter_rows(min_row=7,max_row=143,min_col=7)
              for v in row if v.value is not None}
    assert expected=={k:v['value'] for k,v in cells.items()}
    assert {v.coordinate:v.value for row in book.active for v in row if v.data_type=='f'}=={
        k:v['formula']for k,v in cells.items()if v['formula']}
    for k,t in cells.items():
        col=k[0]
        assert [cached[col+str(i)].value for i in range(3,6)]==[t['header'],t['unit'],t['uncertainty']]
    import pyogrio,shapely as sh
    from pyproj import Transformer
    coords=[(v['easting'],v['northing']) for v in tables['vertices']]
    proj=Transformer.from_crs(32760,6933,always_xy=True)
    pit=sh.Polygon([proj.transform(*v) for v in coords])
    meta,fids,wkb,vals=pyogrio.raw.read('tmp/footprints.shp',fids=[49652],return_fids=True)
    assert vals[0][0]==49653
    sat=sh.from_wkb(wkb[0])
    a=pit.intersection(sat).area
    tr=Transformer.from_crs(4326,6933,always_xy=True)
    bag=sh.Point(*tr.transform(179+58/60,-16-10/60))
    pin=sh.Point(*tr.transform(site['longitude'],site['latitude']))
    assert sat.contains(pin) and not sat.contains(bag) and not sat.contains(pit)
    assert (round(a),round(100*a/pit.area,2),round(100*a/sat.area,2))==(26778,97.5,26.27)
    print('Udu and TW-49653',pit.area,sat.area,a,a/pit.area,a/sat.area,sat.contains(bag),sat.contains(pin),sat.contains(pit))
    print('12 archived files, pit fit and workbooks checked. Rice text only.')

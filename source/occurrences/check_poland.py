"""Test Polish deposit joins, Ukrainian brine samples and held Chilean components."""
from collections import Counter,defaultdict
from pathlib import Path
import hashlib
import math
import re
from decimal import Decimal

ROOT=Path(__file__).resolve().parents[2]
def digest(f):
    return hashlib.sha256(Path(f).read_bytes()).hexdigest()

def verify(data,rows,table,manifest):
    for stem in ('Poland-extraction','Poland-fields','Carpathian-fluids','Carpathian-growth','Solotvyno','Chile-access'):
        name='Vugg-'+stem+'.csv'
        assert digest(ROOT/name)==manifest['audits'][name]
    import json
    import solotvyno_archive as archive
    f=archive.FILE
    assert digest(ROOT/f)==manifest['audits'][f]
    history=json.loads((ROOT/f).read_bytes())
    archive.verify(history)
    assert json.loads((ROOT/'index.html').read_bytes().split(b'const solotvynoArchive=',1)[1].split(b';',1)[0])==history
    f='Vugg-Poland-overlap.json'
    assert digest(ROOT/f)==manifest['audits'][f]
    overlap=json.loads((ROOT/f).read_bytes())
    assert len(overlap['notes'])==700 and len(overlap['pairs'])==632
    assert sum(t>.9*min(x,y) for _,_,x,y,t in overlap['pairs'])==85
    assert set(overlap['sketches'])=={n for pair in overlap['pairs'] for n in pair[:2]}
    assert all('PGI-'+n in rows for n in overlap['sketches'])
    assert ['19198','21212',357613.625,337823.88,337800.843] in overlap['pairs']
    assert rows['PGI-19198'][:2]==rows['PGI-21212'][:2]
    assert json.loads((ROOT/'index.html').read_bytes().split(b'const polishShapes=',1)[1].split(b';',1)[0])==overlap
    p=data['poland']
    cells=table('Vugg-Poland-extraction.csv')
    fields=table('Vugg-Poland-fields.csv')
    assert len(cells)==12203 and len(fields)==8578
    assert Counter(r['decision'] for r in cells)==p['decisions']
    assert Counter(r['group'] for r in cells)=={'gravel':11376,'copper':17,'salt':19,'stone':791}
    for group,column,total in [('gravel','output_kt','171318'),('stone','output_kt','82468.72'),
        ('copper','output_kt','30124'),('copper','Cu_kt','450'),('copper','Ag_t','1527'),('salt','output_kt','2729')]:
        assert sum(Decimal(r[column].replace(' ','')) for r in cells
                   if r['group']==group and r[column]!='-')==Decimal(total)
    placed=defaultdict(list)
    shapes=defaultdict(list)
    for r in cells:
        assert bool(r['site'])==(r['decision']=='mapped')
        if not r['site']:continue
        assert r['state'] in ('T','Z','E') or (r['state']=='M' and r['output_kt']!='-')
        assert r['site']=='PGI-'+r['midas']
        placed[r['site']].append(r)
    for r in fields:shapes[r['site']].append(r)
    assert len(placed)==7342 and set(placed)==set(shapes)=={k for k in rows if k.startswith('PGI-')}
    assert sum(len(v)>1 for v in shapes.values())==842
    assert sum(any(a['output_kt']!='-' for a in v) for v in placed.values())==2685
    assert sum(any(a['layer']=='3' for a in v) for v in shapes.values())==119
    for k,r in placed.items():
        poly,=[a for a in shapes[k] if a['selected']=='yes']
        assert float(poly['area_m2'])>=max(float(a['area_m2'])-.1 for a in shapes[k])
        rec=data['regional'][k]
        assert rows[k][:2]==[float(poly['longitude']),float(poly['latitude'])]
        assert rec['file']==poly['file'] and rec['name']==poly['deposit']
        v=rec['pgi']
        assert v['teryt']==poly['teryt'] and v['objectid']==int(poly['objectid']) and v['n']==len(shapes[k])
        assert v['archive']==(poly['layer']=='3') and v['yes']==any(a['output_kt']!='-' for a in r)
        for cell,raw in zip(v['rows'],r,strict=True):
            assert all(raw[col]==str(value) for col,value in cell.items())
    assert {r['group'] for r in placed['PGI-29']}=={'copper'}
    assert [r['output_kt'] for r in placed['PGI-5785']]==['-','83.77']
    assert sum(r['id'] in placed for r in table('Vugg-point-review.csv'))==17
    links=[r for r in table('Vugg-footprint-points.csv') if r['record'] in placed]
    assert len(links)==42 and len({r['footprint'] for r in links})==30
    for k,f in [('sites','Solotvyno'),('fluids','Carpathian-fluids'),('events','Carpathian-growth')]:
        assert [{col:str(v) for col,v in a.items()} for a in p[k]]==table('Vugg-'+f+'.csv')
    assert {k for k in rows if k.startswith('SLT-')}=={'SLT-7','SLT-8','SLT-9'}
    for a in p['sites']:
        if a['site']:assert rows[a['site']][:2]==[a['lon'],a['lat']]
    assert len(p['events'])==10 and len(p['fluids'])==85
    det=[a for a in p['fluids'] if a['category']=='primary determination']
    assert Counter(a['site'] for a in det)=={'SLT-9':29,'Mukachevo 6-T':9}
    assert [a['g_L'] for a in det if a['sample']=='28' and a['ion']=='Mg']==['52.0']
    assert [a['g_L'] for a in p['fluids'] if a['category']=='reclassified secondary']==['22.7','27.1']
    access=table('Vugg-Chile-access.csv')
    assert len(access)==911 and len({r['operation_id'] for r in access})==528
    assert {r['installation_id'] for r in access}=={a['installation_id'] for a in table('Vugg-Chile-installations.csv') if a['decision']=='access or component'}
    assert sum(bool(a['exact_xy_siblings']) for a in access)==20
    by_op=defaultdict(set)
    for k,v in data['regional'].items():
        if 'clm' in v:by_op[v['clm']['op']].add(k)
    for a,r in zip(access,data['chile']['access'],strict=True):
        assert 'CLM-'+a['installation_id'] not in rows
        assert by_op[a['operation_id']]==set(filter(None,a['mapped_ids'].split(' | ')))
        assert list(map(str,r))==[a[k] for k in ('installation_id','operation_id','kind','name','matched_term',
            'review','status','resource','commune','mapped_siblings','nearest_sibling_m','exact_xy_siblings')]
    print('Poland · 12,203 entries, 8,578 fields. Solotvyno · 3 mine areas, 85 ion cells. Chile · 911 components.')

def sources(table):
    import pypdfium2 as pdf
    import pyogrio
    import shapely as sh
    import pyproj
    import numpy as np
    import json
    import poland_overlap
    assert poland_overlap.compare()==json.loads((ROOT/'Vugg-Poland-overlap.json').read_bytes())
    import poland as pl
    import solotvyno as sl
    import chile
    from inventory_inputs import INPUTS
    register=[a for a in table('Vugg-regional-sources.csv') if a['file'].startswith('poland/')]
    assert len(register)==39
    for r in register:
        assert digest(r['file'])==r['sha256'] and r['input_or_query']==INPUTS[r['file']]
    seen=set()
    transform=pyproj.Transformer.from_crs(4326,2180,always_xy=True)
    byfile=defaultdict(dict)
    for a in table('Vugg-Poland-fields.csv'):byfile[a['file']][int(a['objectid'])]=a
    for f,fields in byfile.items():
        meta,_,raw,(idx,number)=pyogrio.raw.read(f,columns=['OBJECTID','NR_ZLOZA'])
        assert meta['crs']=='EPSG:2180'
        for i,no,wkb in zip(idx,number,raw):
            if i not in fields:continue
            a=fields[i]
            poly=sh.from_wkb(wkb)
            assert a['site']=='PGI-'+str(no) and abs(poly.area-float(a['area_m2']))<max(.1,poly.area*1e-5)
            x,y=transform.transform(float(a['longitude']),float(a['latitude']))
            assert math.hypot(x-float(a['east']),y-float(a['north']))<.005 and poly.contains(sh.Point(x,y))
            seen.add((f,i))
    assert len(seen)==8578
    fields=table('Vugg-Poland-fields.csv')
    pl.counties(fields,table('Vugg-Poland-extraction.csv'))
    assert fields==table('Vugg-Poland-fields.csv')
    bypage=defaultdict(list)
    for a in table('Vugg-Poland-extraction.csv'):bypage[a['file'],int(a['page'])].append(a)
    for (f,n),entries in bypage.items():
        with pdf.PdfDocument(f) as doc:
            t=doc[n-1].get_textpage()
            a,b,c,d,e,h=pl.COLS[entries[0]['group']]
            # Whole-column read in original print order, independent of ruling detection.
            entries.sort(key=lambda a:-float(a['top']))
            states=[v.strip() for v in t.get_text_bounded(c+1,float(entries[-1]['bottom']),d-1,float(entries[0]['top'])).splitlines()
                    if re.fullmatch('[EZTMRP]',v.strip())]
            assert states==[v['state'] for v in entries],(f,n,len(states),len(entries))
            for r in entries:
                def cell(x0,x1):
                    return ''.join(t.get_text_bounded(x0+1,float(r['bottom'])+1,
                        x1-1,float(r['top'])-1).split())
                assert cell(a,b)==r['midas'],(f,n,r,cell(a,b))
                assert cell(e,h)==''.join((r['output_kt']+r['Cu_kt']+r['Ag_t']).split()),(f,n,r,cell(e,h))
    with pdf.PdfDocument('poland/bgs20.pdf') as doc:
        page=doc[1]
        image,=page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])
        assert image.get_px_size()==(1496,1432)
        pix=np.asarray(image.get_bitmap().to_pil().convert('L'))
        for x,y in sl.DOTS.values():assert pix[y-2:y+3,x-2:x+3].max()<60
        for x in sl.LONG:assert (pix[32:44,x-2:x+3]<150).sum()>10
        for y in sl.LAT:assert (pix[y-2:y+3,32:44]<150).sum()>10
    def rows(f,values):
        assert [{k:str(v) for k,v in a.items()} for a in values]==table(f)
    sl.study(rows)
    import json, solotvyno_archive as archive
    assert archive.replay()==json.loads((ROOT/archive.FILE).read_bytes())
    assert 'Na+' in sl.page(sl.G,11) and 'Cl' in sl.page(sl.G,11)
    assert '9 rytmów' in sl.page(sl.G,17) and '4 rytmy' in sl.page(sl.G,17)
    assert 'late cracks' in sl.page(sl.L,1)
    chile.components(chile.inspect(),rows)
    print('Verified Polish fields via GDAL, PDF extraction columns, three mapped symbols, Ukrainian chemistry and Chilean parent links.')

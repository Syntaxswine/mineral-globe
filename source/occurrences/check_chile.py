"""Public receipts and an independent inverse/containment pass on Chilean records."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import math

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    for name in ('installations','fluids','growth','pits','plots'):
        f='Vugg-Chile-'+name+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
    b=data['chile']
    audit=table('Vugg-Chile-installations.csv')
    assert len(audit)==len({a['installation_id'] for a in audit})==17098
    assert b['outcomes']==Counter(a['decision'] for a in audit)
    placed={a['site']:a for a in audit if a['site']}
    assert len(placed)==11234 and set(placed)=={k for k in rows if k.startswith('CLM-')}
    assert all(bool(a['site'])==(a['decision']=='mapped') for a in audit)
    assert b['states']==Counter(a['polygon_region'] for a in placed.values()) and len(b['states'])==14
    assert Counter(a['kind'] for a in placed.values())=={
        'MINA SUBTERRANEA':7799,'MINA RAJO ABIERTO':3389,'CANTERA':34,'MINA - LAVADERO':12}
    assert sum(a['status']=='ABANDONADA' and a['operation_flag']=='S' for a in placed.values())==5856
    assert sum(a['status']=='ACTIVA' and a['operation_flag']=='N' for a in placed.values())==5
    counts=Counter(a['operation_id'] for a in audit)
    mapped=Counter(a['operation_id'] for a in placed.values())
    points=Counter(tuple(rows[k][:2]) for k in placed)
    assert (len(counts),len(mapped),len(points),sum(n>1 for n in points.values()))==(11836,8496,10987,221)
    for k,a in placed.items():
        v=data['regional'][k]
        c=v['clm']
        assert k=='CLM-'+a['installation_id'] and c['op']==a['operation_id']
        assert v['file']==a['file'] and v['raw']==a['resource']+' · '+a['detail']
        assert v['dated']==a['gis_date'] and v['status']==a['status']==rows[k][6]
        assert v['area']==a['polygon_commune']+' · '+a['polygon_region']
        assert c['code']==a['DPA_2023'] and c['kind']==a['kind'] and c['flag']==a['operation_flag']
        assert a['installation_id']+'%27&' in v['url']
        assert c['n']==int(a['operation_mapped'])==mapped[c['op']]
        assert c['total']==int(a['operation_candidates'])==counts[c['op']]
        assert rows[k][:2]==[float(a['longitude']),float(a['latitude'])]
        assert c['here']==int(a['mapped_here'])==points[tuple(rows[k][:2])]
        assert c['utm']==[float(a['east']),float(a['north']),a['datum'],int(a['zone_south'])]
        assert c['epsg']==int(a['EPSG'])!=1865 and c['accuracy']==int(a['operation_accuracy_m'])
        assert abs(c['delta']-float(a['replay_delta_m'])*1000)<.00006
    m=[a for a in table('Vugg-footprint-points.csv') if a['record'] in placed]
    assert len(m)==len({a['record'] for a in m})==413 and len({a['footprint'] for a in m})==147
    assert Counter(a['reason'] for a in table('Vugg-point-review.csv') if a['id'] in placed)=={
        'different label':5,'no interior match':5}
    for name,items in [('growth',b['textures']),('fluids',b['material']),('plots',b['figures']),('pits',[b['pits']])]:
        assert [{k:str(v) for k,v in a.items()} for a in items]==table('Vugg-Chile-'+name+'.csv')
    assert b['pits']['metres']==818.1 and 'CLM-2000003045' not in rows and rows['CLM-210100070'][4]=='Copper'
    assert len(b['textures'])==6 and sum(a['ordered']=='yes' for a in b['textures'])==4
    assert len(b['material'])==23 and sum(bool(a['printed']) for a in b['material'])==21
    assert [a['ppm_if_mass_basis'] for a in b['material'] if a['element']=='Mo']==[1700,'','',620,580]
    assert len(b['figures'])==32
    for a in b['figures']:
        for field,offset in [('estimate',0),('minus2px',-2),('plus2px',2)]:
            f=(a['x_px']+offset-a['axis_x0'])/(a['axis_x1']-a['axis_x0'])
            x=(1-f)*a['axis_v0']+f*a['axis_v1']
            assert abs(a[field]-(10**x if a['axis']=='log10' else x))<.000501
    print('Chile · 11,234 installations, 413 footprint links, Escondida growth and fluid panels.')

def pixels():
    import pypdfium2 as pdf
    import numpy as np
    import escondida
    images={}
    with pdf.PdfDocument(escondida.R) as d:
        for i in (1,3):
            page=d[i]
            for obj in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE]):
                w,h=obj.get_px_size()
                images[(w,h)]=np.asarray(obj.get_bitmap().to_pil().convert('RGB'),dtype=int)
    for a in escondida.plots():
        w=a['width_px']
        fig=a['figure']
        im,=[v for (width,h),v in images.items() if width==w and (w!=629 or h==(517 if fig=='3c' else 490))]
        if fig.startswith('3'):
            y=int(im.shape[0]*(0.235 if a['family']=='IF90' else 0.605))
            dy=38
        else:
            y=round(im.shape[0]*(.19+.196*['IF20H','IF35-85A','IF35-85B','IF20'].index(a['family'])))
            dy=14
        x=a['x_px']
        roi=im[y-dy:y+dy,x-2:x+3]
        mask=(roi.max(axis=2)<158) if a['mark']=='black' else (roi[:,:,0]-roi[:,:,1]>9)
        assert mask[:,2].sum()>=1.9*dy,(fig,a['family'],a['mark'],x)

def sources(table):
    import chile
    import escondida
    import pyproj as pp
    import shapely as sh
    from inventory_inputs import INPUTS
    saved=[a for a in table('Vugg-regional-sources.csv') if a['file'].startswith('chile/')]
    assert len(saved)==18
    for a in saved:
        f=a['file']
        assert INPUTS[f]==a['input_or_query']
        assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==a['sha256']
    orig=chile.records()
    boundaries,labels=chile.municipal()
    project=pp.Transformer.from_crs(4326,5360,always_xy=True)
    xy=project.transform([a['x'] for a in orig],[a['y'] for a in orig])
    ix,jx=sh.STRtree(sh.points(*xy)).query(boundaries,predicate='contains')
    hit=defaultdict(list)
    for i,j in zip(ix,jx):hit[j].append(labels[i])
    cache={}
    for i,(r,a) in enumerate(zip(orig,table('Vugg-Chile-installations.csv'),strict=True)):
        assert r['id_instalacion']==a['installation_id'] and r['id_faena']==a['operation_id']
        assert r['file']==a['file'] and r['OBJECTID']==int(a['objectid'])
        assert r['x']==float(a['longitude']) and r['y']==float(a['latitude'])
        assert (r['recurso_principal_instalacion'],r['recurso_minero_instalacion'].strip())==(a['resource'],a['detail'])
        assert (r['estado_instalacion'],r['faena_activa_sistema'])==(a['status'],a['operation_flag'])
        assert (r['utm_este_instalacion'],r['utm_norte_instalacion'])==(float(a['east']),float(a['north']))
        assert (r['datum_instalacion'],r['huso_instalacion'],r['transformacion_gis'])==(a['datum'],int(a['zone_south']),a['operation'])
        key=a['EPSG'],a['datum'],a['zone_south']
        if key not in cache:
            crs=pp.CRS({('PSAD-56','18'):24878,('PSAD-56','19'):24879,
                        ('SAD-69','18'):29188,('SAD-69','19'):29189}[key[1:]])
            cache[key]=(pp.Transformer.from_pipeline('EPSG:'+key[0]),
                        pp.Transformer.from_crs(crs.geodetic_crs,crs,always_xy=True))
        op,utm=cache[key]
        lat,lon=op.transform(r['y'],r['x'],direction='INVERSE')
        e,n=utm.transform(lon,lat)
        assert math.hypot(e-float(a['east']),n-float(a['north']))<.02
        place=hit[i][0] if len(hit[i])==1 else ('','','')
        assert place==(a['DPA_2023'],a['polygon_region'],a['polygon_commune'])
        r['decision']=chile.decision(r,place)
        assert r['decision']==a['decision']
    def compare(name,items):
        assert [{k:str(v) for k,v in a.items()} for a in items]==table(name)
    escondida.study(orig,compare)
    # Land cover alone would accept both points in the main mining footprint.
    import pyogrio
    meta,_,wkb,_=pyogrio.raw.read('tmp/footprints.shp',skip_features=7052,max_features=2)
    assert pp.CRS(meta['crs']).equals(pp.CRS.from_epsg(6933))
    footprints=sh.from_wkb(wkb)
    grid=pp.Transformer.from_crs(4326,6933,always_xy=True)
    tests={chile.MAIN:[False,True],chile.NORTE:[False,True],'210100489':[True,False]}
    for r in orig:
        if r['id_instalacion'] in tests:
            p=sh.Point(*grid.transform(r['x'],r['y']))
            assert sh.contains(footprints,p).tolist()==tests.pop(r['id_instalacion'])
    assert not tests
    pixels()
    print('Chile · 18 inputs, 17,098 inverse grid tests, DPA joins, printed values and 32 raster marks.')

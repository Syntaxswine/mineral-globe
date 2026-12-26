"""Reconcile the public Brazilian cards with field decisions and both lab panels."""
from collections import Counter
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    for stem in ('stations','growth','inclusions'):
        f='Vugg-Brazil-'+stem+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
    audit=table('Vugg-Brazil-stations.csv')
    b=data['brazil']
    assert len(audit)==len({r['occurrence'] for r in audit})==13657
    assert b['decisions']==Counter(a['decision'] for a in audit)
    placed={a['site']:a for a in audit if a['site']}
    assert len(placed)==8596 and set(placed)=={k for k in rows if k.startswith('SGB-')}
    assert Counter(a['uf'] for a in placed.values())==b['states'] and len(b['states'])==26
    assert Counter(a['exposure'] for a in placed.values())=={
        '':4685,'Frente de lavra':1558,'Pedreira':1428,'Mina':893,'Caixa de empréstimo':32}
    assert Counter(a['classification'] for a in placed.values())=={'Mina':5719,'Garimpo':2877}
    assert sum(not a['substances'] for a in placed.values())==5
    shared=Counter(tuple(rows[k][:2]) for k in placed)
    assert len(shared)==8584
    for k,a in placed.items():
        v=data['regional'][k]
        assert rows[k][:2]==[float(a['longitude_WGS84']),float(a['latitude_WGS84'])]
        assert v['br']['shared']==shared[tuple(rows[k][:2])]==int(a['mapped_at_same_xy'])
        assert (v['source'],v['file'],v['raw'],v['position'])==('SGB',a['file'],a['substances'],a['position_method'])
        assert v['br']['ibge']==a['IBGE_2024'] and v['br']['face']==a['exposure']
        assert 'ID_OCORRENCIA%3D'+a['occurrence']+'&' in v['url']
    assert rows['SGB-70835'][4]==rows['SGB-12331'][4]=='Gold'
    assert 'SGB-70782' not in rows and 'SGB-70787' not in rows
    m=[a for a in table('Vugg-footprint-points.csv') if a['record'] in placed]
    assert len(m)==len({a['record'] for a in m})==266 and len({a['footprint'] for a in m})==178
    assert {a['record']:a['footprint'] for a in m if a['record'] in ('SGB-70835','SGB-12331')}=={
        'SGB-70835':'TW-8184','SGB-12331':'TW-8190'}
    assert Counter(a['reason'] for a in table('Vugg-point-review.csv') if a['id'] in placed)=={
        'different label':6,'no interior match':32}
    assert [{k:str(v) for k,v in a.items()} for a in b['growth']]==table('Vugg-Brazil-growth.csv')
    assert len(b['growth'])==9 and sum(a['ordered']=='yes' for a in b['growth'])==7
    cells=table('Vugg-Brazil-inclusions.csv')
    groups={m['key']:(m,v) for m,v in b['groups']}
    assert len(groups)==87 and len(cells)==sum(len(v) for m,v in groups.values())==851
    assert len({(a['key'],a['element']) for a in cells})==851
    assert Counter(a['table'] for a in cells if a['numeric'])=={'T4A':186,'T4B':26,'ESM4':60,'ESM5':432,'T6':51}
    for a in cells:
        m,v=groups[a['key']]
        assert all(str(x)==a[k] for k,x in m.items())
        x=v[a['element']]
        assert x==a['reported'] and a['numeric']==('' if x in ('-','n.d.') else x.replace(',','.'))
        assert (a['unit']=='ppb extract')==(a['table']=='T6')
        assert (a['unit']=='wt%')==(a['table']=='ESM4' and a['element'] in ('Na','K','Fe'))
    assert [v['Au'] for m,v in groups.values() if m['statistic']=='Median']==['12','7','29']
    print('Brazil · 8,596 stations, 266 footprint links, 9 textures and relations, 851 chemical cells.')

def raster(table):
    """Read all 480 right-hand cells of ESM 5 from the embedded image.
    Match each character to first-row examples at three horizontal offsets.
    This checks transcription only. Spanning labels are a visual reading.
    """
    import numpy as np
    import pypdfium2 as pdf
    with pdf.PdfDocument('brazil/kressephd.pdf') as d:
        page=d[52]
        image,=page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_IMAGE])
        pixels=np.array(image.get_bitmap().to_pil().convert('L'))<135
    assert pixels.shape==(820,1202)
    ys=[68+18*i+(i>=20) for i in range(32)]+[648,669,691,712,733,755,776,797]
    xs=[536,595,653,711,769,828,886,945,1004,1062,1120,1179]
    def glyphs(i,j):
        x,y=xs[j],ys[i]
        im=pixels[y:y+10,x-21:x+22]
        cols=np.where(im.any(axis=0))[0]
        return [im[:,g[0]:g[-1]+1] for g in np.split(cols,np.where(np.diff(cols)>1)[0]+1)]
    templates={}
    for j,t in enumerate('16100 5480 8440 535 34 670 669 - 75 17 25 173'.split()):
        for g,s in zip(glyphs(0,j),t,strict=True):
            templates.setdefault(s,[]).append(g)
    def decode(g):
        def loss(t):
            w=max(t.shape[1],g.shape[1])+2
            ref=np.pad(t,((0,0),(1,w-1-t.shape[1])))
            return min(np.sum(ref!=np.pad(g,((0,0),(k,w-k-g.shape[1])))) for k in range(3))
        best,second,*_=sorted((min(loss(t) for t in ts),s) for s,ts in templates.items())
        assert best[0]<=12 and best[0]<second[0],(best,second)
        return best[1]
    cache={}
    cells={(int(a['row_or_col']),a['element']):a['reported'] for a in table('Vugg-Brazil-inclusions.csv') if a['table']=='ESM5'}
    for i in range(40):
        for j,element in enumerate('Na Mg K Ca Mn Fe Cu Zn Sr Ag Ba Pb'.split()):
            token=''
            for g in glyphs(i,j):
                key=g.tobytes()
                if key not in cache:cache[key]=decode(g)
                token+=cache[key]
            assert token==cells.pop((i+1,element)),(i+1,element,token)
    assert not cells and len(cache)==72

def sources(table):
    import brazil
    import brazil_fluids
    import pyogrio
    import shapely as sh
    src=[r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('brazil/')]
    assert len(src)==17
    for r in src:
        assert hashlib.sha256(Path(r['file']).read_bytes()).hexdigest()==r['sha256']
    audit={int(a['objectid']):a for a in table('Vugg-Brazil-stations.csv')}
    selected=[]
    for a in brazil.inventory():
        if a['STATUS_ECONOMICO'] in ('Mina','Garimpo') or a['TIPO_AFLORAMENTO'] in brazil.FACES:
            r=audit.pop(a['OBJECTID'])
            assert (r['occurrence'],r['classification'],r['exposure'],r['substances'])==(
                str(a['ID_OCORRENCIA']),a['STATUS_ECONOMICO'],a['TIPO_AFLORAMENTO'] or '',a['SUBSTANCIAS'] or '')
            assert (float(r['longitude_WGS84']),float(r['latitude_WGS84']))==(a['X'],a['Y'])
            assert brazil.decision(a,(r['IBGE_2024'],r['polygon_name'],r['polygon_uf']))==r['decision']
            if r['site']:selected.append(r)
    assert not audit and len(selected)==8596
    # Reverse the index. The SIRGAS 2000 / WGS 84 operation here has zero offsets.
    info,_,geom,cols=pyogrio.raw.read('brazil/BR_Municipios_2024.zip',columns=['CD_MUN'])
    assert info['crs']=='EPSG:4674'
    pts=sh.points([(float(r['longitude_WGS84']),float(r['latitude_WGS84'])) for r in selected])
    poly,point=sh.STRtree(pts).query(sh.from_wkb(geom),predicate='contains')
    assert len(point)==len(set(point))==len(selected)
    assert all(cols[0][p]==selected[j]['IBGE_2024'] for p,j in zip(poly,point))
    def check(file,rows):
        assert [{k:str(x) for k,x in r.items()} for r in rows]==table(file)
    brazil_fluids.studies(check)
    raster(table)
    print('Reconciled Brazil inputs, reverse IBGE tests and all 480 ESM 5 element cells.')

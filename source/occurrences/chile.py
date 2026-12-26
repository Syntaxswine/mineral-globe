"""Chile · working installations, six recorded datum transforms and DPA 2023."""
import datetime
import json
import re
import subprocess
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pyogrio
import pyproj
import shapely as sh

D=Path('chile')
ARC='https://arcgisawa.sernageomin.cl/server/rest/services/Instalaciones_WGS84/FeatureServer/2'
ARCHIVE=D/'Limite_DPA_03082023.rar'
TYPES={'MINA - LAVADERO':'Placer working','MINA SUBTERRANEA':'Underground mine',
       'CANTERA':'Quarry','MINA RAJO ABIERTO':'Open pit','BOCA MINA':'Mine entrance','LAVADERO':'Washing site'}
SPANS={'PSAD_1956_To_WGS_1984_15':6971,'PSAD_1956_To_WGS_1984_16':6972,
       'PSAD_1956_To_WGS_1984_17':6973,'SAD_1969_To_WGS_1984_19':6976,
       'SAD_1969_To_WGS_1984_20':6977,'SAD_1969_To_WGS_1984_2':1865}
HELD={'ELIMINADO':'deleted entry','PROYECTADA':'proposed','EN REVISIÓN DE PROYECTO':'project review',
      'EXPLORACIÓN FINALIZADA':'exploration only','IRREGULAR':'activity unclear'}
GEOD=pyproj.Geod(ellps='WGS84')
MAIN='210100070'
NORTE='2000003045'

def read(f):
    return json.loads((D/f).read_bytes())

def records():
    ids=set(read('cl-ids.json')['objectIds'])
    subset=read('cl-mineids.json')['objectIds']
    assert len(ids)==read('cl-count.json')['count']==37635
    assert set(subset)<ids and len(set(subset))==len(subset)==read('cl-minecount.json')['count']==17098
    assert read('cl-layer.json')['extent']['spatialReference']['wkid']==4326
    items=[]
    for i in range(0,len(subset),1900):
        f=f'cl-{i:05}.json'
        group=read(f)
        assert not group.get('exceededTransferLimit') and group['spatialReference']['wkid']==4326
        for r in group['features']:
            a=r['attributes']
            assert a['tipo_instalacion'] in TYPES and a['vigente_gis']==1
            assert a['calidad_geodesica']=='VALIDADA_ARCGIS'
            assert a['lote_sincronizacion']=='20260720_174202'
            assert a['id_instalacion'].isdigit() and a['id_faena'].isdigit()
            items.append(dict(a,x=r['geometry']['x'],y=r['geometry']['y'],file=(D/f).as_posix()))
    assert [r['OBJECTID'] for r in items]==sorted(subset)
    assert len(set(r['id_instalacion'] for r in items))==len(items)
    assert len(set(r['id_faena'] for r in items))==11836
    return items

def municipal():
    # Read only the five shape components in the government RAR5 archive.
    # libarchive bsdtar can read them without a non-standard Python package.
    stem='DPA_2023/COMUNAS/COMUNAS_v1'
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run(['tar','-xf',str(ARCHIVE),'-C',directory,
                        *(stem+'.'+ext for ext in ('shp','shx','dbf','cpg','prj'))],check=True)
        meta,_,wkb,fields=pyogrio.raw.read(str(Path(directory)/(stem+'.shp')),
            columns=['CUT_COM','REGION','COMUNA'])
    assert meta['crs']=='EPSG:5360' and list(meta['fields'])==['CUT_COM','REGION','COMUNA']
    polygons=sh.from_wkb(wkb)
    assert len(polygons)==345 and all(sh.is_valid(polygons))
    return polygons,list(zip(*fields))

def norm(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',s.casefold()))

def transform(installations):
    # The ESRI suffix is a regional transformation variant. Force that operation
    # explicitly, including for points south of the default SAD69 UTM extent.
    operators={}
    for a in installations:
        datum=a['datum_instalacion']
        zone=a['huso_instalacion']
        name=a['transformacion_gis']
        assert datum in ('PSAD-56','SAD-69') and zone in (18,19)
        assert a['tabla_origen']==datum.replace('-','')+'_'+str(zone)
        assert name.startswith(datum.split('-')[0]+'_')
        key=datum,zone,name
        if key not in operators:
            crs=pyproj.CRS((24860 if datum=='PSAD-56' else 29170)+zone)
            utm=pyproj.Transformer.from_crs(crs,crs.geodetic_crs,always_xy=True)
            step=pyproj.Transformer.from_pipeline('EPSG:'+str(SPANS[name]))
            operators[key]=utm,step
        utm,step=operators[key]
        lon,lat=utm.transform(a['utm_este_instalacion'],a['utm_norte_instalacion'])
        lat,lon=step.transform(lat,lon)
        a['residual']=GEOD.inv(a['x'],a['y'],lon,lat)[2]
        a['accuracy']=int(step.accuracy)
        assert a['residual']<0.001

def decision(a,place):
    if a['id_instalacion']==NORTE:return 'Norte direction conflicts with Williams 2003'
    state=a['estado_instalacion']
    if state in HELD:return HELD[state]
    if a['tipo_instalacion'] in ('BOCA MINA','LAVADERO'):return 'entrance or washing site only'
    if a['recurso_principal_instalacion']=='SALMUERA':return 'brine extraction method unresolved'
    text=unicodedata.normalize('NFD',a['nombre_instalacion'].lower()).encode('ascii','ignore').decode()
    if re.search(r'\b(?:portal|chimenea|tunel|acceso|ventilac|boca ?mina|boca |entrada|salida|ingreso|rampa|camino|transporte|pozo|piques?)',text):
        return 'access or component'
    if re.search('explora|sondaje|proyecto|botadero|relave|deposito de|planta|prospeccion|escoria|desmonte|acopio|molino|taller|tranque|bodega|pruebas|polvorin|chancado|canchon|muestrera|carguio|lavadero de oro',text):
        return 'installation name needs review'
    if a['transformacion_gis'].endswith('_2'):return 'Argentina datum operation on Chilean entry'
    if not place[0]:return 'no unique commune'
    if norm(a['region_instalacion'])!=norm(place[1]):return 'region mismatch'
    name=norm(a['comuna_instalacion'])
    if name=='llayllay' and place[0]=='05703':name='llaillay'
    if name!=norm(place[2]):return 'commune mismatch'
    return 'mapped'

def inspect():
    items=records()
    transform(items)
    polygons,labels=municipal()
    tr=pyproj.Transformer.from_crs(4326,5360,always_xy=True)
    xs,ys=tr.transform([a['x'] for a in items],[a['y'] for a in items])
    p,q=sh.STRtree(polygons).query(sh.points(xs,ys),predicate='within')
    matches=defaultdict(list)
    for i,j in zip(p,q):matches[i].append(j)
    for i,a in enumerate(items):
        a['place']=labels[matches[i][0]] if len(matches[i])==1 else ('','','')
        a['decision']=decision(a,a['place'])
    return items

if __name__=='__main__':
    rows=inspect()
    print(Counter(a['decision'] for a in rows))
    ok=[a for a in rows if a['decision']=='mapped']
    print(len(ok),len({a['id_faena'] for a in ok}),len({(a['x'],a['y']) for a in ok}))
    for k in ['tipo_instalacion','region_instalacion','estado_instalacion','recurso_principal_instalacion']:
        print(k,Counter(a[k] for a in ok))
    print(sum(a['faena_activa_sistema']=='N' and a['estado_instalacion']=='ACTIVA' for a in ok))
    print(sum(a['faena_activa_sistema']=='S' and a['estado_instalacion']=='ABANDONADA' for a in ok))
    print('coincident',sum(n>1 for n in Counter((a['x'],a['y']) for a in ok).values()))
    print('max',max(a['residual'] for a in rows))

TERMS=dict(i.split('=') for i in """COBRE=Copper|ORO=Gold|CARBÓN=Coal|CARBONATOS DE CALCIO=Calcium carbonate|HIERRO=Iron|SILICEOS=Siliceous material|POLIMETALICO=Polymetallic|ARCILLAS=Clay|CALICHE=Caliche|ROCAS ORNAMENTALES=Dimension stone|YESO=Gypsum|MOLIBDENO=Molybdenum|MANGANESO=Manganese|PLATA=Silver|DIATOMITA=Diatomite|PUMICITA=Pumice|PLOMO=Lead|BARITINA=Barite|TALCO=Talc|ROCAS FOSFORICAS=Phosphate rock|CINC=Zinc|FELDESPATOS=Feldspar|TURBA=Peat|COMPUESTOS DE SODIO=Sodium compounds|TURQUESA=Turquoise|DOLOMITA=Dolomite|ULEXITA=Ulexite|ANHIDRITA=Anhydrite|OXIDOS DE HIERRO=Iron oxides|ZEOLITAS=Zeolite|WOLFRAMIO=Tungsten|TIERRAS RARAS=Rare earths|PIROFILITA=Pyrophyllite|COMPUESTOS DE BORO=Boron compounds|YODO=Iodine|SODALITA=Sodalite|SULFATO DE COBRE=Copper sulfate|FLUORITA=Fluorite|PERLITA=Perlite|CALIZA=Limestone|CALCITA=Calcite|CUARZO=Quartz|MAGNETITA=Magnetite|HEMATITA=Hematite|LIMONITA=Limonite|CUARZO AURÍFERO=Gold-bearing quartz|ORO METÁLICO O NATIVO=Native gold|OXIDOS DE COBRE=Copper oxides|SULFUROS Y ÓXIDOS DE COBRE=Copper sulfides and oxides|SULFUROS DE COBRE=Copper sulfides|SULFURO AURÍFERO=Gold-bearing sulfide|WOLFRAMITA=Wolframite|MOLIBDENITA=Molybdenite|FELDESPATO POTASICO=Potassium feldspar|FELDESPATO SODICO=Sodium feldspar|ARENA SILICEA=Silica sand""".split('|'))
QUERY=ARC+"/query?where=id_instalacion%3D%27"
DETAIL='%27&outFields=OBJECTID,id_faena,nombre_faena,faena_activa_sistema,id_instalacion,nombre_instalacion,tipo_instalacion,estado_instalacion,comuna_instalacion,region_instalacion,utm_este_instalacion,utm_norte_instalacion,datum_instalacion,huso_instalacion,transformacion_gis,recurso_minero_instalacion,recurso_principal_instalacion&f=html'

def register(put,table):
    items=inspect()
    kept=[a for a in items if a['decision']=='mapped']
    operations=Counter(a['id_faena'] for a in kept)
    points=Counter((a['x'],a['y']) for a in kept)
    assert (len(kept),len(operations),len(points))==(11234,8496,10987)
    candidates=Counter(a['id_faena'] for a in items)
    audit=[]
    for a in items:
        ident=a['id_instalacion']
        op=a['id_faena']
        parent=a['nombre_faena'].strip()
        label=a['nombre_instalacion'].strip()
        kind=a['tipo_instalacion']
        region=a['region_instalacion']
        town=a['comuna_instalacion']
        status=a['estado_instalacion']
        mineral=a['recurso_minero_instalacion']
        cls=a['recurso_principal_instalacion']
        x,y=a['x'],a['y']
        code,reg,com=a['place']
        method=a['transformacion_gis']
        zone=a['huso_instalacion']
        datum=a['datum_instalacion']
        east,north=a['utm_este_instalacion'],a['utm_norte_instalacion']
        k='CLM-'+ident if a['decision']=='mapped' else ''
        date=datetime.datetime.fromtimestamp(a['fecha_actualizacion_gis']/1000,datetime.timezone.utc).date().isoformat()
        audit.append(dict(site=k,decision=a['decision'],installation_id=ident,operation_id=op,kind=kind,
            status=status,operation_flag=a['faena_activa_sistema'],resource=cls,detail=mineral.strip(),
            region=region,commune=town,DPA_2023=code,polygon_region=reg,polygon_commune=com,east=east,north=north,
            zone_south=zone,datum=datum,operation=method,EPSG=SPANS[method],operation_accuracy_m=a['accuracy'],
            longitude=x,latitude=y,replay_delta_m=f"{a['residual']:.8f}",
            mapped_here=points[x,y],operation_mapped=operations[op],operation_candidates=candidates[op],
            gis_date=date,objectid=a['OBJECTID'],file=a['file']))
        if not k:continue
        name=parent if label==parent else parent+' · '+label
        main=TERMS[cls]
        detail=', '.join(TERMS.get(t.strip(),t.strip()) for t in mineral.strip().split('-') if TERMS.get(t.strip(),t.strip())!=main)
        position=f'{datum} · UTM {zone}S · {east:.15g} E, {north:.15g} N'
        put(k,'CLM',x,y,'Chile',com+' · '+reg,name,status,main,detail,TYPES[kind],QUERY+ident+DETAIL,
            cls+' · '+mineral.strip(),locator=f'SERNAGEOMIN · faena {op} · instalación {ident}',file=a['file'],
            dated=date,position=position,clm=dict(op=op,name=parent,kind=kind,flag=a['faena_activa_sistema'],
            n=operations[op],total=candidates[op],here=points[x,y],code=code,epsg=SPANS[method],
            accuracy=a['accuracy'],utm=[east,north,datum,zone],delta=round(a['residual']*1000,4)))
    table('Vugg-Chile-installations.csv',audit)
    import escondida
    return dict(access=components(items,table),states=Counter(a['place'][1] for a in kept),
                outcomes=Counter(a['decision'] for a in items),**escondida.study(items,table))

def components(items,table):
    # A faena ID is explicit parentage only. It never identifies a particular pit.
    parents=defaultdict(list)
    for a in items:
        if a['decision']=='mapped':parents[a['id_faena']].append(a)
    result=[]
    for a in items:
        if a['decision']!='access or component':continue
        name=a['nombre_instalacion'].strip()
        text=unicodedata.normalize('NFD',name.lower()).encode('ascii','ignore').decode()
        term=re.search(r'\b(?:portal|chimenea|tunel|acceso|ventilac|boca ?mina|boca |entrada|salida|ingreso|rampa|camino|transporte|pozo|piques?)',text)[0].strip()
        op=a['id_faena']
        site=a['id_instalacion']
        group=parents[op]
        kind=a['tipo_instalacion']
        same=[p for p in group if a['x']==p['x'] and a['y']==p['y']]
        cue='open working with possible place name' if kind!='MINA SUBTERRANEA' and term in ('pozo','portal') else 'review component'
        result.append(dict(installation_id=site,operation_id=op,kind=kind,name=name,matched_term=term,review=cue,
            status=a['estado_instalacion'],resource=a['recurso_principal_instalacion'],commune=a['comuna_instalacion'],
            polygon_commune=a['place'][2],mapped_siblings=len(group),
            mapped_ids=' | '.join('CLM-'+p['id_instalacion'] for p in group),
            exact_xy_siblings=' | '.join('CLM-'+p['id_instalacion'] for p in same),
            nearest_sibling_m=round(min(GEOD.inv(a['x'],a['y'],p['x'],p['y'])[2] for p in group),1) if group else '',
            file=a['file'],objectid=a['OBJECTID'],url=QUERY+site+DETAIL))
    assert len(result)==911
    table('Vugg-Chile-access.csv',result)
    return [[a[k] for k in ('installation_id','operation_id','kind','name','matched_term','review','status','resource',
        'commune','mapped_siblings','nearest_sibling_m','exact_xy_siblings')] for a in result]

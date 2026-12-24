"""Public mine and quarry extracts for Spain, Québec and Grand Est. Run via mines.py.
Source keys, retrieval URLs and hashes are registered by regional.finish.
"""
import csv
import json
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import quote
import spain_review
from inventory_inputs import INPUTS

import pyogrio
import shapely as sh
from pyproj import Transformer

ES = 'https://mapas.igme.es/gis/rest/services/BasesDatos/IGME_BDMIN_Explotaciones/MapServer/0'
PAGE = 'https://mapas.igme.es/gis/rest/services/BasesDatos/IGME_BDMIN_Explotaciones/MapServer/0/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&orderByFields=Codigo_roca&resultRecordCount=1000&f=json&resultOffset='
QC = 'https://www.donneesquebec.ca/recherche/api/3/action/package_show?id=indices-gites-et-gisements'
QC_WEB = 'https://www.donneesquebec.ca/recherche/dataset/indices-gites-et-gisements'
FR = 'https://www.data.gouv.fr/api/1/datasets/carrieres-en-activite-dans-le-grand-est/'
NE = 'https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_1_states_provinces.zip'
ARCHIVES = ('sigeom-stone.csv', 'sigeom-nonmetal.csv', 'sigeom-metal.csv')
COUNTS = dict(ES=16789, QCQ=1169, QCN=431, QCM=346, FGE=349)
# These labels are for searching commodity lists. They do not assign a mineral to a specimen.
SPANISH = dict(line.split('=', 1) for line in """Alabastro=Alabaster
Aluminio=Aluminum
Alunita=Alunite
Andalucita=Andalusite
Andesita=Andesite
Anfibolita=Amphibolite
Anhidrita=Anhydrite
Antimonio=Antimony
Aplita=Aplite
Arcilla=Clay
Arcilla magnésica=Magnesian clay
Arena=Sand
Arena Feldespática=Feldspathic sand
Arena Silícea=Silica sand
Arenisca=Sandstone
Asbesto=Asbestos
Asfalto=Asphalt
Azabache=Jet
Azufre=Sulfur
Bario/Baritina=Barium / barite
Basalto=Basalt
Bauxita=Bauxite
Bentonita / Montmorillonita=Bentonite / montmorillonite
Calcita=Calcite
Caliza=Limestone
Caolín (grupo)=Kaolin group
Conglomerado=Conglomerate
Cuarcita=Quartzite
Cuarzo=Quartz
Diabasa / Ofita=Diabase / ophite
Diatomita=Diatomite
Dolomía=Dolostone
Esquisto=Schist
Estroncio=Strontium
Falsa Ágata=Falsa Ágata
Feldespatoides (grupo)=Feldspathoid group
Feldespatos (grupo)=Feldspar group
Flúor / Fluorita=Fluorine / fluorite
Fonolita=Phonolite
Gabro=Gabbro
Glauberita=Glauberite
Gneis=Gneiss
Grafito=Graphite
Granate=Garnet
Granito / Granitoide=Granite / granitoid
Grava=Gravel
Halita, sal gema=Halite (rock salt)
Hierro=Iron
Litio=Lithium
Magnesita=Magnesite
Marga=Marl
Micas (grupo)=Mica group
Migmatita=Migmatite
Mármol=Marble
Ocres=Ochres
Palygorskita/Attapulgita=Palygorskite / attapulgite
Pegmatita=Pegmatite
Peridotita=Peridotite
Perlita=Perlite
Piroclasto=Pyroclast
Pizarra=Slate
Pumita=Pumice
Puzzolana=Pozzolan
Pórfido=Porphyry
Riolita=Rhyolite
Sepiolita=Sepiolite
Serpentinita=Serpentinite
Sienita=Syenite
Silicatos cálcicos=Calcium silicates
Talco/Pirofilita=Talc / pyrophyllite
Traquita=Trachyte
Travertino=Travertine
Trípoli=Tripoli
Turba=Peat
Wollastonita=Wollastonite
Yeso=Gypsum
Zeolitas (grupo)=Zeolite group
Zirconio=Zirconium""".splitlines())
STONE = dict(line.split('=') for line in """Calcaire=Limestone
Grès=Sandstone
Intrusive felsi=Felsic intrusive rock
Gneiss=Gneiss
Mudrock=Mudrock
Intrusive inter=Intermediate intrusive rock
Intrusive mafiq=Mafic intrusive rock
Dolomie=Dolostone
Marbre calcaire=Calcitic marble
Volcanique maf.=Mafic volcanic rock
Conglomérat=Conglomerate
Quartzite=Quartzite
Volcaniq. felsi=Felsic volcanic rock
Argile=Clay
Roche volcaniq.=Volcanic rock
Calco-silicaté=Calc-silicate rock
Bloc=Block
Schiste=Schist
Cornéenne=Hornfels
Ultrama./ultrab=Ultramafic / ultrabasic rock
Roche intrusive=Intrusive rock
Amphibolite=Amphibolite
Volcaniq. inter=Intermediate volcanic rock
Sable=Sand""".splitlines())
NONMETAL = dict(line.split('=') for line in """MI=Mica
AP=Apatite
FP=Feldspar
QZ=Quartz
CC=Calcite
CS=Chrysotile
TC=Talc
GP=Graphite
OC=Ochre
TL=Tourmaline
FL=Fluorite
TS=Soapstone
GR=Garnet
DM=Dolomite
ST=Serpentine
BL=Beryl
SN=Sphene / titanite
MA=Clay minerals
ZC=Zircon
MN=Magnesite
MF=Mafic minerals
FK=Potassium feldspar
BC=Brucite
WL=Wollastonite
PG=Plagioclase
BO=Biotite
PH=Phlogopite
KL=Kaolinite
DP=Diopside
SC=Scapolite
AH=Amethyst
SM=Sillimanite
BR=Barite
PX=Pyroxene
DD=Diamond
MZ=Monazite
TZ=Topaz
HL=Halite
KC=Sylvite
OV=Olivine
AI=Amazonite
HB=Hornblende
Ti=Ti
JP=Jasper
TM=Tremolite
ZL=Zeolite
GE=Gypsum""".splitlines())
ELEMENTS = dict(t.split('=') for t in (
    'Au=Gold Ag=Silver Cu=Copper Zn=Zinc Pb=Lead Fe=Iron Cr=Chromium Ni=Nickel Mo=Molybdenum As=Arsenic '
    'Ti=Titanium Bi=Bismuth Co=Cobalt Mn=Manganese Pd=Palladium Cd=Cadmium Pt=Platinum Te=Tellurium '
    'V=Vanadium W=Tungsten P=Phosphorus Cs=Caesium Nb=Niobium S=Sulfur Be=Beryllium Sb=Antimony Ba=Barium '
    'Li=Lithium Hg=Mercury Ga=Gallium Rb=Rubidium Al=Aluminum Ca=Calcium Mg=Magnesium Si=Silicon '
    'U=Uranium Zr=Zirconium Ce=Cerium La=Lanthanum Nd=Neodymium Sn=Tin Ta=Tantalum Ir=Iridium '
    'Os=Osmium Ru=Ruthenium In=Indium').split())
ELEMENTS.update(EGP='Platinum group elements', ETR='Rare earth elements')

def clean(s):
    return (s or '').strip()

def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c)).upper()

def read(name):
    return json.loads(Path(name).read_bytes())

def features(path, suffix='', **kwargs):
    meta, _, geom, a = pyogrio.raw.read('/vsizip/' + Path(path).resolve().as_posix()+suffix, **kwargs)
    return meta, sh.from_wkb(geom), dict(zip(meta['fields'], a))

def boundaries(links):
    links['ne-admin1.zip'] = NE
    meta, shapes, d = features('ne-admin1.zip', columns=['iso_3166_2', 'name_es'])
    assert meta['crs'] == 'EPSG:4326'
    keys = d['iso_3166_2']
    geo = dict(zip(keys, shapes))
    es = {fold(n):k for k,n in zip(keys, d['name_es']) if k.startswith('ES-')}
    assert len(es) == 52
    geo['ES'] = sh.union_all([geo[k] for k in es.values()])
    es.update(CORUNA='ES-C', BALEARES='ES-PM')
    return geo, es

def spain(emit, links, provinces):
    links.update({'bdmin-service.json':ES[:-2]+'?f=json', 'bdmin-layer.json':ES+'?f=json',
                  'bdmin-count.json':ES+'/query?where=1%3D1&returnCountOnly=true&f=json'})
    assert read('bdmin-layer.json')['extent']['spatialReference']['wkid'] == 4326
    n = read('bdmin-count.json')['count']
    assert n == 18829
    seen = []
    statuses = Counter()
    for start in range(0,n,1000):
        path = f'bdmin-{start}.json'
        links[path] = PAGE + str(start)
        page = read(path)
        assert len(page['features']) == min(n-start, 1000) and page['spatialReference']['wkid'] == 4326
        for j, feature in enumerate(page['features'], 1):
            a = feature['attributes']
            code = a['Codigo_roca']
            assert len(code) == 7 and code.isdigit()
            seen.append(code)
            x,y = a['X'],a['Y']
            assert max(abs(x-feature['geometry']['x']), abs(y-feature['geometry']['y'])) < 1e-8
            status = clean(a['Estado_Explotacion'])
            statuses[status] += 1
            if status not in ('Activa continua','Activa intermitente','Abandonada'):
                continue
            province, town = clean(a['Provincia']), clean(a['Municipio'])
            boundary = provinces[fold(province)] if province else 'ES'
            raw = clean(a['Sustancia'])
            labels = [raw] if raw in SPANISH else [s.strip() for s in raw.split(',') if s.strip()]
            goods = ', '.join(SPANISH[t] for t in labels)
            url = ES+'/query?where=Codigo_roca%3D%27'+code+'%27&outFields=*&outSR=4326&f=pjson'
            # This layer has no working name. Do not manufacture one from a commodity.
            name = (town or 'BDMIN') + ' · ' + code
            emit('ES-'+code, boundary, path, j, a, x,y,'Spain',province,name,status,goods,'',
                 clean(a['Forma_Explotacion']),url,raw,locator='BDMIN 0 · Codigo_roca '+code,
                 uses=clean(a['Usos']), geode=clean(a['Zona_Geode']), unit=clean(a['Unidad_Geotectonica']),
                 ageLow=clean(a['Edad_inferior']), ageHigh=clean(a['Edad_superior']))
    assert seen == sorted(set(seen)) and len(seen) == n
    assert statuses == {'Abandonada':11032,'Activa continua':3882,'Activa intermitente':1947,'Indicio':642,'':1326}

def quebec(emit, links):
    links['sigeom.json'] = QC
    meta = read('sigeom.json')['result']
    assert meta['license_title'] == 'Attribution (CC-BY 4.0)'
    files = {r['url'].split('/')[-1]:r for r in meta['resources'] if r['format']=='CSV'}
    transforms = {i:Transformer.from_crs(26900+i,4326,always_xy=True) for i in range(17,22)}
    for src,path,filename,n in zip(('QCQ','QCN','QCM'),ARCHIVES,
            ('Materiau construction et pierre industrielle','Indice ou gite non metallique','Substances metalliques'),
            (1577,1445,9351)):
        file = files[quote(filename+'.csv')]
        links[path] = file['url']
        assert file['last_modified'].startswith('2026-11-23')
        with open(path,encoding='cp1252',newline='') as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == n
        for j,r in enumerate(rows,1):
            assert None not in r and None not in r.values()
            metal = src=='QCM'
            state = r['CODE_ETAT'] if metal else r['ETAT_GISM'].split()[0]
            if state not in (('CA','CF','CI') if src=='QCQ' else ('MA','MF')):
                continue
            x,y = float(r['Coord_X']),float(r['Coord_Y'])
            lon,lat = transforms[int(r['FUS_UTM'])].transform(float(r['ESTN']),float(r['NORD']))
            assert max(abs(x-lon),abs(y-lat)) < 1e-6
            key = 'NUMR_CORPS' if metal else 'NUMR_GISM'
            uid = r[key]
            code = src+'-'+uid
            status = r['ETAT_CORPS' if metal else 'ETAT_GISM']
            name = r['NOM_CORPS' if metal else 'NOM_GISM']
            locator = f'{key} {uid} · {r["NUMR_SNRC"]}'
            keep = 'NUMR_SNRC FUS_UTM ESTN NORD Coord_X Coord_Y'.split()
            info = {}
            secondary = ''
            url = QC_WEB
            if metal:
                cols = ['SUBST_PRIN'] + [f'SUBST_P{i}' for i in range(2,13)]
                other = ['SUBST_SECN'] + [f'SUBST_S{i}' for i in range(2,13)]
                mins = [f'MINR{i}' for i in range(1,26)]
                keep += 'NUMR_GITE NOM_GITE NUMR_CORPS NOM_CORPS CODE_ETAT ETAT_CORPS TYPL LIEN_FICHE'.split()+cols+other+mins
                primary = ', '.join(ELEMENTS[r[k]] for k in cols if r[k])
                secondary = ', '.join(ELEMENTS[r[k]] for k in other if r[k])
                raw = ' · '.join(k+' '+r[k] for k in cols+other if r[k])
                info.update(project=r['NOM_GITE'], deposit=r['TYPL'], body=r['NUMR_GITE'],
                            mineralCodes=', '.join(r[k] for k in mins if r[k]))
                if r['LIEN_FICHE']:
                    url = r['LIEN_FICHE']
                    assert url.startswith('https://sigeom.mines.gouv.qc.ca/') and url.endswith('valr_crit='+uid)
            else:
                cols = (['SUBST1','SUBST2','SUBST3'] if src=='QCQ' else [f'MINR{i}' for i in range(1,6)])
                keep += 'NUMR_GISM NOM_GISM N_COGITE ETAT_GISM REFR_LOCL DOCM01 DOCM02 DOCM03'.split()+cols
                values = [r[k] for k in cols if r[k]]
                raw = ' · '.join(values)
                if src=='QCQ':
                    keep += ['POINT_LOCL','NOM_COMR']
                    primary = ', '.join(STONE[v] for v in values)
                    info['aliases'] = r['NOM_COMR']
                else:
                    primary = ', '.join(NONMETAL[v.split()[0]] for v in values)
                if r['N_COGITE']:
                    locator += ' · '+r['N_COGITE']
                info.update(position=' · '.join(filter(None,(r.get('POINT_LOCL'),r['REFR_LOCL']))),
                            references=', '.join(r[k] for k in ['DOCM01','DOCM02','DOCM03'] if r[k]))
            emit(code,'CA-QC',path,j,{k:r[k] for k in keep if r[k]},x,y,'Canada','Québec',
                 name,status,primary,secondary,'',url,raw,locator=locator,dated='SIGÉOM · CSV 2026-11-23',**info)

def grand_est(emit, links):
    links['grand-est.json'] = FR
    catalog = read('grand-est.json')
    assert catalog['license']=='lov2' and catalog['organization']['name']=='DREAL Grand Est'
    archive = 'https://atom.geo-ide.developpement-durable.gouv.fr/atomArchive/GetResource?id=acf4be34-7537-484b-bbaf-37619ee8ecdb&dataType=dataset'
    assert any(r['url']==archive for r in catalog['resources'])
    path = 'grand-est.zip'
    links[path] = archive
    meta, polygons, cols = features(path, '/dataset/carr_s_r44.shp')
    assert meta['crs']=='EPSG:2154' and len(polygons)==349 and all(sh.is_valid(polygons))
    tr = Transformer.from_crs(2154,4326,always_xy=True)
    for j,(polygon,point) in enumerate(zip(polygons,sh.point_on_surface(polygons)),1):
        assert polygon.contains(point)
        x,y = tr.transform(point.x,point.y)
        a = {k:cols[k][j-1] for k in 'Cd_AIOT Dptmt INSEE_Com Comm NomCarr Typ TypMatExtr Ress_10RPr Cat'.split()}
        uid = a['Cd_AIOT']
        rock = a['Ress_10RPr']
        text = fold(rock)
        # Keep the broad French classes intact. Do not split on commas inside parentheses.
        if 'CALCAIRE' in text and 'ARGILE' not in text: goods = 'Limestone'
        elif 'GRES' in text: goods = 'Detrital sedimentary rock'
        elif 'ALLUVION' in text: goods = 'Alluvial sand and gravel'
        elif 'MAGMATIQUES' in text: goods = 'Igneous and metamorphic rock'
        elif 'MARNE' in text: goods = 'Clay and marl'
        elif 'SILICEUX' in text: goods = 'Silica sand'
        else:
            goods = {'Gypse et/ou anhydrite':'Gypsum and/or anhydrite',
                     'Minéraux spécifiques (hors gypse et anhydrite)':'Specific minerals (excluding gypsum and anhydrite)',
                     'meuble':'Unconsolidated material','matériaux granitiques':'Granitic material',
                     "Roche d'altération":'Altered rock','argile et calcaires':'Clay and limestone',
                     'Roches sédimentaires carbonatées (craie)':'Chalk'}[rock]
        emit('FGE-'+uid,'FR-'+a['Dptmt'],path,j,a,round(x,7),round(y,7),'France','Grand Est · '+a['Dptmt'],
             ' '.join(a['NomCarr'].split()),'Active quarry',goods,'',a['Typ'],FR.replace('/api/1',''),rock,
             locator='carr_s_r44 · Cd_AIOT '+uid+' · INSEE '+a['INSEE_Com'],locality=a['Comm'],
             position='Interior point of published footprint · Lambert-93 to WGS84',
             dated='DREAL Grand Est · catalogue '+catalog['last_update'][:10],material=a['TypMatExtr'],category=a['Cat'])

def register(put,links):
    global review_rows,zone_rows,survey_rows,card_rows,cvc_rows
    pending = {}
    links.update(INPUTS)
    geo,provinces = boundaries(links)
    results = {}
    hits = Counter()
    def emit(code,boundary,path,j,original,x,y,country,area,name,status,primary,secondary,method,url,raw,**info):
        assert code not in results and name and status and -180<x<180 and -90<y<90
        src = code.split('-')[0]
        gap = geo[boundary].distance(sh.Point(x,y))
        mapped = gap <= 0.05
        reason = 'mapped' if mapped else 'held · boundary gap > 0.05°'
        check = 'Inside' if gap==0 else 'Near' if mapped else 'Outside'
        if boundary=='ES':check += ' country only · no province label'
        results[code] = [code,reason,src,name,country,area,x,y,status,primary,secondary,method,raw,
                         boundary,round(gap,7),path,j,info['locator'],url,
                         json.dumps(original,ensure_ascii=False,separators=(',',':'))]
        if mapped:
            hits[src] += 1
            put(code,src,x,y,country,area,name,status,primary,secondary,method,url,raw,file=path,
                screen=check+' · '+boundary, sourceRow=j, **{k:v for k,v in info.items() if v})
        else:
            assert src=='ES'
            pending[code] = ((code,src,x,y,country,area,name,status,primary,secondary,method,url,raw),
                             dict(file=path,sourceRow=j,**{k:v for k,v in info.items() if v}))
    spain(emit,links,provinces)
    review_rows,zone_rows,survey_rows,card_rows,cvc_rows = spain_review.review(results,pending,put,hits)
    quebec(emit,links)
    grand_est(emit,links)
    assert hits == COUNTS and len(results) == sum(hits.values())+72
    header = ('site_id decision source name country area longitude latitude status primary_labels secondary_labels '
              'method source_materials boundary_id boundary_gap_degrees input data_row locator source_url source_fields_json').split()
    for filename, mapped in [('Vugg-workings.csv',True),('Vugg-workings-review.csv',False)]:
        with (Path('../..')/filename).open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(header)
            w.writerows(row for row in results.values() if (row[1]=='mapped')==mapped)

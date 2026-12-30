"""SGU ore history and two French quarry surveys. See inventory_inputs.py for frozen URLs."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import json
import sqlite3
import sarig,nova,canada,portugal,kukulbey,yearbook
import xml.etree.ElementTree as ET
import zipfile

import pyogrio
import shapely as sh
from pyproj import Transformer

from inventory_inputs import INPUTS
from workings import ELEMENTS, features, read

OUT = Path('../..')
METALS = dict(ELEMENTS,REE='Rare earth elements',PGE='Platinum group elements',Th='Thorium',
              andalusite='Andalusite',graphite='Graphite')
COUNTS = {'SGU':707,'BFC':274,'BRE':211,'SA':5411,'NSM':186,'CAN':176,'CVC':1434,'PTQ':851,'KUK':3,'GL':11,'LUX':20,'ADR':23,'CTE':2,'SLA':1,'SNG':14,'IAA':18547,'IAP':6007,'HAY':12,'MDQ':154,'CYD':97,'DDP':7,'MXA':922,'TSP':88,'TDF':2,'DIA':416,'RFD':19,'KDM':1,'FJP':1,'LV':14,'CAF':360,'COD':3468,'ICPE':2078,'YTQ':3,'PH':229,'ISL':36,'NEA':326,'GAZ':43,'TTM':51,'TLM':7,'MUS':1,'NPI':27,'QRY':2,'IGN':5507,'SB':1,'PAC':11,'CX':2,'SHQ':5,'INEA':6,'BKO':2,'CLQ':22,'SKN':11,'MSA':1,'DGGM':24,'GW':2,'EGT':610,'GTK':214,'AXH':3,'DMQ':14,'AQP':11,'AWM':23,'WQC':539,'FOQ':31,'NSW':9177,'CHQ':1609,'AFG':91}

def labels(value):
    return ', '.join(METALS[k] for k in (value or '').replace(',',' ').split())

def table(filename,rows):
    with (OUT/filename).open('w',encoding='utf-8-sig',newline='') as fp:
        w = csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def api(file):
    response = read(file)
    assert response['numberMatched']==len(response['features'])
    return {int(f['id'].split('.')[1]):f for f in response['features']}

def sweden(put,geo):
    # SGU's public GeoPackage and its OGC feature service describe the same survey.
    with zipfile.ZipFile('sgu.zip') as z:
        package = z.read('malmer_anrikningsverk.gpkg')
    db = sqlite3.connect(':memory:')
    try:
        db.deserialize(package)
        db.row_factory = sqlite3.Row
        def rows(sql):return [dict(a) for a in db.execute(sql)]
        records = rows('select * from malmer order by objectid')
        refs = rows('select * from referenser order by objectid')
        plants = {a['code_conc'] for a in rows('select code_conc from anrikningsverk')}
    finally:
        db.close()
    feed = api('sgu-data.json')
    citations = api('sgu-refs.json')
    assert len(feed)==len(records)==961 and len(refs)==len(citations)==3016
    assert Counter(a['status'] for a in records)=={None:254,'Historic':420,'Closed mine':273,'Active mine':14}
    selected = {a['code_ore_area'] for a in records if a['status']}
    assert len(selected)==707 and not (plants & selected)
    by_code = defaultdict(list)
    bibliography = []
    for r in refs:
        if r['code'] not in selected:continue
        oid = r['objectid']
        assert all(citations[oid]['properties'][k]==v for k,v in r.items() if k!='objectid')
        bibliography.append(dict(site_id='SGU-'+str(r['code']),**r))
        by_code[r['code']].append([oid,r['ref_short'],r['reference'] or r['title'],r['year']])
    assert len(bibliography)==2012 and len(by_code)==692
    table('Vugg-Sweden-sources.csv',bibliography)
    tr = Transformer.from_crs(3006,4326,always_xy=True)
    country = sh.union_all([p for k,p in geo.items() if k.startswith('SE-')])
    export = []
    for a in records:
        code,oid = a['code_ore_area'],a['objectid']
        if code not in selected: continue
        f = feed[oid]
        assert all(f['properties'][k]==v for k,v in a.items() if k not in ('geom','date_of_update','objectid'))
        assert a['date_of_update'][:10]==f['properties']['date_of_update'][:10]=='2026-12-15'
        raw = sh.Point(a['e_sweref'],a['n_sweref'])
        geom = a['geom']
        assert geom[:4]==b'GP\x00\x03' and int.from_bytes(geom[4:8],'little')==3006
        multi = sh.from_wkb(geom[40:])  # header plus XY envelope
        assert len(multi.geoms)==1 and multi.geoms[0].equals(raw)
        x,y = tr.transform(raw.x,raw.y)
        assert max(abs(i-j) for i,j in zip((x,y),f['geometry']['coordinates']))<2e-7
        gap = country.distance(sh.Point(x,y))
        area = ''
        if gap>0.05:
            # Coarse coastal outlines omit islands. Require an actual SCB polygon hit.
            reg = read(f'regso-{code}.json')
            assert reg['crs']['properties']['name'].endswith('::3006')
            r, = [t['properties'] for t in reg['features'] if sh.geometry.shape(t['geometry']).contains(raw)]
            assert int(r['kommunkod'])==code//10000 and r['version']=='2025_v2'
            area = r['regsokod']+' · '+r['regsonamn']
        key = 'SGU-'+str(code)
        url = INPUTS['sgu-data.json'].split('?')[0]+'/'+f['id']+'?f=json'
        values = {k:v for k,v in a.items() if k.endswith(('_ppm','_pc')) and v is not None}
        export.append(dict(site_id=key,longitude=round(x,8),latitude=round(y,8),gap_degrees=round(gap,7),
                           scb_regso=area,record_url=url,**{k:v for k,v in a.items() if k!='geom'}))
        metals = ' | '.join(filter(None,(a['main_metals'],a['other_metals'])))
        put(key,'SGU',round(x,8),round(y,8),'Sweden',a['geological_district'] or '',a['name_ore_area'],
            a['status'],labels(a['main_metals']),labels(a['other_metals']),a['mining_method'] or '',url,metals,
            file='sgu.zip',locator=f'malmer · code_ore_area {code} · objectid {oid}',dated='SGU · 2026-12-15',
            position='SWEREF 99 TM'+(' · SCB RegSO 2025 '+area if area else ''),
            aliases=a['includes'],years=a['when_mined'],deposit=a['genetic_type_of_deposit'],
            oreProduction=a['production_mt'],waste=a['waste_rock_mt'],grades=values,hostAge=a['age_of_hostrock'],
            mineralAge=a['age_of_mineralisation'],metamorphism=a['regional_metamorphic_grade'],
            oreForm=a['ore_mineral_distribution'],district=a['metallogenic_district'],sguRefs=by_code[code])
    assert sum(bool(a['scb_regso']) for a in export)==3
    table('Vugg-Sweden.csv',export)

FRENCH = dict(s.split('=') for s in """CALCAIRE=Limestone
MATERIAUX ALLUVIONAIRES=Alluvial material
ARGILE=Clay
PORPHYRE=Porphyry
GRANITE=Granite
RHYOLITE=Rhyolite
ARÈNE=Weathered sand
MARNES=Marl
EURITE=Eurite
CRAIE=Chalk
TUF ANDÉSITIQUE=Andesitic tuff
GRES=Sandstone
SCHISTES=Schist
Roche Minéraux industriels=Industrial rock / minerals
Roche plutonique=Plutonic rock
Granite, granodiorite, etc=Granite / granodiorite group
Roche métamorphique=Metamorphic rock
Roche ardoisière=Slate-bearing rock
Schiste=Schist
Granite=Granite
Roche meuble=Unconsolidated material
Alluvion=Alluvium
Gneiss=Gneiss
Grès=Sandstone
Roche siliceuse=Siliceous rock
Cornéenne=Hornfels
Sable, graviers=Sand and gravel
Arène granitique=Granitic sand
Kaolinite=Kaolinite
Argiles=Clay
Quartzite=Quartzite
Roche volcanique=Volcanic rock
Sable=Sand
Ardoise=Slate
Diorite=Diorite
Mylonite=Mylonite
Dolérite, diabase=Dolerite / diabase
Amphibolite=Amphibolite
Sable, graviers, galets=Sand / gravel / pebbles
Mylonites=Mylonite
Andalousite=Andalusite
Aplite=Aplite
Gabbro=Gabbro
Sable siliceux=Silica sand
Basalte=Basalt
Cornéennes=Hornfels
Mica=Mica
Graviers, galets=Gravel and pebbles""".splitlines())

def text(s):
    return ' '.join(str(s or '').split())

def france(put,geo):
    audit = []
    def keep(key,src,x,y,dept,place,name,substances,goods,locator,url,path,j,raw,**extra):
        gap = geo['FR-'+str(dept)].distance(sh.Point(x,y))
        flag = 'held' if gap>0.05 else 'linked' if src=='BRE' and j==184 else 'mapped'
        audit.append(dict(site_id=key,decision=flag,input=path,data_row=j,longitude=x,latitude=y,
                          dept=dept,commune=place,name=name,materials=substances,search_labels=goods,
                          gap_degrees=round(gap,7),locator=locator,url=url,
                          source_fields_json=json.dumps(raw,ensure_ascii=False,separators=(',',':'))))
        if flag=='mapped':
            put(key,src,x,y,'France',('Brittany' if src=='BRE' else 'Bourgogne-Franche-Comté')+' · '+str(dept),
                name,'Active quarry',goods,'','',url,substances,file=path,locator=locator,locality=place,**extra)
    assert read('bourgogne.json')['license']==read('bretagne.json')['license']=='lov2'
    meta,points,cols = features('bourgogne.zip','/N_CARRIERE_P_R27.shp')
    assert meta['crs']=='EPSG:2154' and len(points)==len(set(cols['CODE_AIOT']))==275
    tr = Transformer.from_crs(2154,4326,always_xy=True)
    keys = 'CODE_AIOT INSEE_DEP NOM_COMM INSEE_COMM DATE_AUTOR TMOY_2026 TMAX_2026 M3MOY_2026 M3MAX_2026 SUBSTANCE MATERIAU USAGE URL_FICHE LAMB_X LAMB_Y'.split()
    for j,p in enumerate(points,1):
        a = {k:str(cols[k][j-1]) if cols[k][j-1] is not None else None for k in keys}
        assert p.x==int(a['LAMB_X']) and p.y==int(a['LAMB_Y'])
        x,y = tr.transform(p.x,p.y)
        code = a['CODE_AIOT']
        url = a['URL_FICHE']
        assert url.startswith('https://www.georisques.gouv.fr/') and int(url.split('/')[-1])==int(code)
        loc = 'CODE_AIOT '+code+' · INSEE '+a['INSEE_COMM']
        keep('BFC-'+code,'BFC',round(x,8),round(y,8),a['INSEE_DEP'],a['NOM_COMM'],a['NOM_COMM']+' · '+code,
             a['SUBSTANCE'],FRENCH[a['SUBSTANCE']],loc,url,'bourgogne.zip',j,a,dated='DREAL · 2026-02-02',
             position='Lambert-93 to WGS84',useCode=a['USAGE'],authorisedUntil=a['DATE_AUTOR'],
             limits=[text(a[k]) for k in ('TMOY_2026','TMAX_2026','M3MOY_2026','M3MAX_2026')])
    assert [r['site_id'] for r in audit if r['decision']=='held']==['BFC-5901749']

    page = read('bretagne.geojson')
    count = ET.parse('bretagne-count.xml').getroot().attrib['numberMatched']
    assert len(page['features'])==page['numberReturned']==page['numberMatched']==int(count)==212
    pair = [page['features'][i-1]['properties'] for i in (136,184)]
    assert {k for k in pair[0] if pair[0][k]!=pair[1][k]}=={'EXPLOITANT','FIN_EXPL','PRODMAUTO'}
    assert pair[0]['ID_EXPLOIT']==71517
    for j,f in enumerate(page['features'],1):
        assert f['id']=='SRCBRE_carrieres_actives.'+str(j)
        a = {k:v for k,v in f['properties'].items() if k not in ('EXPLOITANT','NOTA_HARMO','DESCR_HARM','REAMENAGE')}
        assert a['ACTIVE']==1
        x,y = a['X'],a['Y']
        assert max(abs(i-k) for i,k in zip([x,y],f['geometry']['coordinates']))<0.000051
        terms = []
        for s in a['SUBSTANCES'].split(';'):
            if s.startswith('DT - Domaine'):terms.append('Variscan context only')
            elif s.startswith('Massif granitique'):terms.append('Questembert granite context')
            elif s:terms.append(FRENCH[s])
        # IDs of zero are placeholders. The snapshot feature number also disambiguates them.
        code = 'BRE-'+str(136 if j==184 else j)
        locator = f['id']+' · ID_EXPLOIT '+str(a['ID_EXPLOIT'])
        if j==136:locator += ' · also feature 184'
        keep(code,'BRE',x,y,a['DPT'],a['COMMUNE'],a['NOM_EXPLOI'],a['SUBSTANCES'],
             ', '.join(dict.fromkeys(terms)),locator,INPUTS['bretagne.json'].replace('/api/1',''),
             'bretagne.geojson',j,a,dated='BRGM · 2017 survey',position='Published X/Y fields',
             products=a['PRODUITS'],bss=a['BSS'])
    assert Counter(r['decision'] for r in audit)=={'mapped':485,'held':1,'linked':1}
    table('Vugg-France.csv',audit)

def register(put):
    _,geom,attrs = features('ne-admin1.zip',columns=['iso_3166_2'])
    geo = dict(zip(attrs['iso_3166_2'],geom))
    sarig.register(put,geo['AU-SA'],table)
    sweden(put,geo)
    france(put,geo)
    canada.register(put,table)
    portugal.register(put,table)
    kukulbey.register(put,table)
    yearbook.register(put,table)
    nova.register(put,geo["CA-NS"],table)

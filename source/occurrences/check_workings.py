"""Reconcile the public HTML and working registers with Python 3.10+.
Use --sources for a second pass against the local survey files and original polygons.
"""
import argparse
import check_surveys
import base64
import csv
import gzip
import hashlib
import re
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent
COUNTS = {'ES':16789,'QCQ':1169,'QCN':431,'QCM':346,'FGE':349}
QC = {'QCQ':'sigeom-stone.csv','QCN':'sigeom-nonmetal.csv','QCM':'sigeom-metal.csv'}

def table(name):
    with (ROOT/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def verify_public(original=False):
    manifest = json.loads((ROOT/'provenance.json').read_bytes())
    for name in ['Vugg-workings.csv','Vugg-workings-review.csv','Vugg-regional-sources.csv']:
        assert sha((ROOT/name).read_bytes()) == manifest['audits'][name]
    html = (ROOT/'index.html').read_bytes()
    assert sha(html)==manifest['archive_sha256']
    entries = json.loads(html.split(b'const mineParts=',1)[1].split(b';',1)[0])
    assert entries == manifest['mine_parts'] and len(entries)>1
    pieces = []
    for i,spec in enumerate(entries,1):
        assert spec['file']==f'Vugg-index-{i:03d}.js'
        data=(ROOT/spec['file']).read_bytes()
        assert len(data)==spec['bytes'] and sha(data)==spec['sha256']
        prefix=b'document.currentScript.mineBlock="'
        assert data.startswith(prefix) and data.endswith(b'";\n')
        pieces.append(data[len(prefix):-3])
    blob=base64.b64decode(b''.join(pieces),validate=True)
    assert html.count(b'const mineInline=null;')==1
    standalone=html.replace(b'const mineInline=null;',b'const mineInline="'+base64.b64encode(blob)+b'";')
    assert len(standalone)==manifest['offline_bytes'] and sha(standalone)==manifest['offline_sha256']
    assert sha((ROOT/'offline.html').read_bytes())==manifest['download_page_sha256']
    del html,standalone,pieces
    assert sha(blob)==manifest['payload_sha256']['mines.gz']
    import mine_columns
    data = json.loads(gzip.decompress(blob))
    assert data['storage']==manifest['mine_encoding']==mine_columns.VERSION
    mine_columns.decode(data)
    assert len(data['regional'])==manifest['regional_records']
    assert mine_columns.logical_digest(data)==manifest['logical_mines_sha256']
    del blob
    rows = {r[7]:r for r in data['rows']}
    assert len(rows)==len(data['rows'])==manifest['mine_records']==781907
    assert len(rows)+len(data['extra'])==manifest['positions']==782457
    assert sum(r[3] not in ('United States','') for r in rows.values())==manifest['non_US']==600748
    assert 'LAC-288' not in rows and 'QCN-6504' in rows
    # Exercise the actual shipped route against every published core ID.
    route = (BASE/'mines.js').read_text(encoding='utf-8').split('const id=/^#mine',1)[1].split('/.exec',1)[0]
    assert ('const id=/^#mine'+route+'/.exec').encode() in (ROOT/'index.html').read_bytes()
    match = re.compile('^#mine'+route).fullmatch
    for key in rows:
        result = match('#mine/'+key)
        assert result and result[1]==key,key
    import check_minex, check_butte
    check_minex.verify(data,rows,manifest,original)
    check_butte.verify(original)
    import check_pyrenees
    check_pyrenees.verify(data,rows,manifest,original)
    import langdon
    langdon.verify(data,rows,manifest,original)
    import austrian
    austrian.verify(data,rows,manifest,original)
    import scarp
    scarp.verify(data,rows,manifest,original)
    import terrace
    terrace.verify(data,rows,manifest,original)
    import pamir
    pamir.verify(data,rows,manifest,original)
    import ghat
    ghat.verify(data,rows,manifest,original)
    import rift
    rift.verify(data,rows,manifest,original)
    import grove
    grove.verify(data,rows,manifest,original)
    import pine
    pine.verify(data,rows,manifest,original)
    import sud
    sud.verify(data,rows,manifest,original)
    import lode
    lode.verify(data,rows,manifest,original)
    import facet
    facet.verify(data,rows,manifest,original)
    import disc
    disc.verify(data,rows,manifest,original)
    import bellevue
    bellevue.verify(data,rows,manifest,original)
    import suyoc
    suyoc.verify(data,rows,manifest,original)
    import jilau
    jilau.verify(data,rows,manifest,original)
    import lampang
    lampang.verify(data,rows,manifest,original)
    import aynak
    aynak.verify(data,rows,manifest,original)
    import ish
    ish.verify(data,rows,manifest,original)
    import qadisha
    qadisha.verify(data,rows,manifest,original)
    import kian
    kian.verify(data,rows,manifest,original)
    import bary
    bary.verify(data,rows,manifest,original)
    import vohy
    vohy.verify(data,rows,manifest,original)
    import nile
    nile.verify(data,rows,manifest,original)
    import wetar
    wetar.verify(data,rows,manifest,original)
    import shift
    shift.verify(data,rows,manifest,original)
    import cove
    cove.verify(data,rows,manifest,original)
    import shield
    shield.verify(data,rows,manifest,original)
    import kwekwe
    kwekwe.verify(data,rows,manifest,original)
    import tagu
    tagu.verify(data,rows,manifest,original)
    import mekong
    mekong.verify(data,rows,manifest,original)
    import ranong
    ranong.verify(data,rows,manifest,original)
    import faces
    faces.verify(data,rows,manifest,original)
    import artigas
    artigas.verify(data,rows,manifest,original)
    import koryak
    koryak.verify(data,rows,manifest,original)
    import creeks
    creeks.verify(data,rows,manifest,original)
    import far
    far.verify(rows,manifest,original)
    import taimyr
    taimyr.verify(rows,manifest,original)
    import hijaz
    hijaz.verify(data,rows,manifest,original)
    import drin
    drin.verify(data,rows,manifest,original)
    import lake
    lake.verify(data,rows,manifest,original)
    import temir
    temir.verify(data,rows,manifest,original)
    import cairn
    cairn.verify(data,rows,manifest,original)
    import parana
    parana.verify(data,rows,manifest,original)
    import marble
    marble.verify(data,rows,manifest,original)
    import jetty
    jetty.verify(data,rows,manifest,original)
    import harbour
    harbour.verify(data,rows,manifest,original)
    import landing
    landing.verify(data,rows,manifest,original)
    import manto
    manto.verify(data,rows,manifest,original)
    import orebody
    orebody.verify(data,rows,manifest,original)
    import lavra
    lavra.verify(data,rows,manifest,original)
    import tarn
    tarn.verify(data,rows,manifest,original)
    import rutile
    rutile.verify(data,rows,manifest,original)
    import karoo
    karoo.verify(data,rows,manifest,original)
    import emirates
    emirates.verify(data,rows,manifest,original)
    import suomi
    suomi.verify(data,rows,manifest,original)
    import agder
    agder.verify(data,rows,manifest,original)
    import knipan
    knipan.verify(data,rows,manifest,original)
    import craie
    craie.verify(data,rows,manifest,original)
    import attica
    attica.verify(data,rows,manifest,original)
    import wit
    wit.verify(data,rows,manifest,original)
    import tanami
    tanami.verify(data,rows,manifest,original)
    import matra
    matra.verify(data,rows,manifest,original)
    import berg
    berg.verify(data,rows,manifest,original)
    import ngu
    ngu.verify(data,rows,manifest,original)
    import gemma
    gemma.verify(data,rows,manifest,original)
    import orphan
    orphan.verify(data,rows,manifest,original)
    import yukon
    yukon.verify(data,rows,manifest,original)
    import fells_study
    fells_study.verify(data,rows,manifest,original)
    import check_pripyat
    check_pripyat.verify(data,rows,manifest,original)
    import check_cyprus
    check_cyprus.verify(data,rows,manifest,original)
    import check_moldova
    check_moldova.verify(data,rows,manifest,original)
    import check_armenia
    check_armenia.verify(data,rows,manifest,original)
    import check_irish
    check_irish.verify(data,rows,manifest,original)
    import check_straits
    check_straits.verify(data,rows,manifest,original)
    import check_pipes
    check_pipes.verify_map(rows)
    import check_tanzania
    check_tanzania.verify_map(rows)
    import check_afghanistan
    check_afghanistan.verify(data,rows,table,manifest)
    import check_swiss
    check_swiss.verify(data,rows,table,manifest)
    import check_island_licences
    check_island_licences.verify(data,rows,table,manifest)
    import check_gaps
    check_gaps.verify(data,rows,table,manifest)
    import check_gsnsw
    check_gsnsw.verify(data,rows,table,manifest)
    import check_pacific
    check_pacific.verify(data,rows,table,manifest)
    import check_community
    check_community.verify(data,rows,table,manifest)
    import check_faroes
    check_faroes.verify(data,rows,table,manifest)
    import check_aruba
    check_aruba.verify(data,rows,table,manifest)
    import check_polar
    check_polar.verify(data,rows,table,manifest)
    import check_island_field
    check_island_field.verify(data,rows,table,manifest)
    import check_brazil
    check_brazil.verify(data,rows,table,manifest)
    import check_frontiers
    check_frontiers.verify(data,rows,table,manifest)
    import check_areas
    check_areas.verify(data,rows,table,manifest)
    import check_nemunas
    check_nemunas.verify(data,rows,table,manifest,original)
    import check_plata
    check_plata.verify(data,rows,table,manifest,original)
    import check_water
    check_water.verify(original)
    import check_maus
    check_maus.verify(data,rows,table,manifest,original)
    import check_cananea
    check_cananea.verify(data,rows,table,manifest,original)
    import check_belgium
    check_belgium.verify(data,rows,table,manifest,original)
    import check_namur
    check_namur.verify(data,rows,table,manifest,original)
    import check_gravel
    check_gravel.verify(data,rows,table,manifest,original)
    import check_naito
    check_naito.verify(data,rows,table,manifest,original)
    import check_eruu
    check_eruu.verify(data,rows,table,manifest,original)
    import check_anas
    check_anas.verify(data,rows,table,manifest,original)
    import check_paro
    check_paro.verify(data,rows,table,manifest,original)
    import check_qin
    check_qin.verify(data,rows,table,manifest,original)
    import check_kalba
    check_kalba.verify(data,rows,table,manifest,original)
    import check_azzer
    check_azzer.verify(data,rows,table,manifest,original)
    import check_kafubu
    check_kafubu.verify(data,rows,table,manifest,original)
    import check_erz
    check_erz.verify(data,rows,table,manifest,original)
    import check_fjord
    check_fjord.verify(data,rows,table,manifest,original)
    import check_kachin
    check_kachin.verify(data,rows,table,manifest,original)
    import check_waikato
    check_waikato.verify(data,rows,table,manifest,original)
    import check_baksan
    check_baksan.verify(data,rows,table,manifest,original)
    import check_taiga
    check_taiga.verify(data,rows,table,manifest,original)
    import check_forge
    check_forge.verify(data,rows,table,manifest,original)
    import check_veld
    check_veld.verify(data,rows,table,manifest,original)
    import check_turgai
    check_turgai.verify(data,rows,table,manifest,original)
    import check_sary
    check_sary.verify(data,rows,table,manifest,original)
    import check_carpath
    check_carpath.verify(data,rows,table,manifest,original)
    import check_tatry
    check_tatry.verify(data,rows,table,manifest,original)
    import check_adria
    check_adria.verify(data,rows,table,manifest,original)
    import check_sava
    check_sava.verify(data,rows,table,manifest,original)
    import check_druk
    check_druk.verify(data,rows,table,manifest,original)
    import check_chita
    check_chita.verify(data,rows,table,manifest,original)
    import check_lagoon
    check_lagoon.verify(data,rows,table,manifest,original)
    import check_bytiz
    check_bytiz.verify(data,rows,table,manifest,original)
    import check_czech
    check_czech.verify(data,rows,table,manifest,original)
    import check_sayan
    check_sayan.verify(data,rows,table,manifest,original)
    import check_lombardy
    check_lombardy.verify(data,rows,table,manifest,original)
    import check_baltic
    check_baltic.verify(data,rows,table,manifest,original)
    import check_littoral
    check_littoral.public(data,rows,table,manifest,original)
    import check_brunei
    check_brunei.public(data,rows,table,manifest)
    import check_hebron
    check_hebron.verify(data,rows,table,manifest)
    import check_bahrain
    check_bahrain.verify(data,rows,table,manifest)
    import check_britpits
    check_britpits.verify(data,rows,table,manifest)
    import check_coasts
    check_coasts.verify(data,rows,table,manifest)
    import check_registers
    check_registers.verify(data,rows,table,manifest)
    import check_poland
    check_poland.verify(data,rows,table,manifest)
    import check_chile
    check_chile.verify(data,rows,table,manifest)
    import check_quarry_field
    check_quarry_field.verify(data,rows,table,manifest)
    import check_caribbean
    check_caribbean.verify(data,rows,table,manifest)
    import check_gulf
    check_gulf.verify(data,rows,table,manifest)
    import check_sthelena
    check_sthelena.verify(data,rows,table,manifest)
    import check_bissau
    check_bissau.verify(data,rows,table,manifest)
    import check_christmas
    check_christmas.verify(data,rows,table,manifest)
    import check_estonia
    check_estonia.verify(data,rows,table,manifest)
    import check_finland
    check_finland.verify(data,rows,table,manifest)
    import check_antilles
    check_antilles.verify(data,rows,table,manifest)
    import check_coal
    check_coal.verify(data,rows,table,manifest)
    import check_footprints
    check_footprints.verify(data,rows,table,manifest)
    import check_ign
    check_ign.verify(data,rows,table,manifest)
    import check_nea
    check_nea.verify(data,rows,table)
    import check_islands
    check_islands.verify(data,rows,table)
    import check_phosphate
    check_phosphate.verify(data,rows,table)
    import check_field_registers
    check_field_registers.verify(data,rows,table)
    import check_yearbook
    check_yearbook.verify(data,rows,table)
    import check_kukulbey
    check_kukulbey.verify(data,rows,table)
    check_surveys.verify_public(data,rows,manifest)
    regional = data['regional']
    assert not any(r['source'] in {'ON','BC','NODD'} for r in regional.values())
    mapped = table('Vugg-workings.csv')
    held = table('Vugg-workings-review.csv')
    assert Counter(r['source'] for r in mapped)==COUNTS
    corrected = {a["site_id"]:a for a in table("Vugg-Spain-UTM.csv") if a["pair_match"]=="yes"}
    matched = {k:s for k,s in data['survey86'].items() if s['accepted_ine']}
    assert len(held)==72 and all(r['source']=='ES' for r in held)
    assert {r['site_id'] for r in mapped}=={k for k,v in regional.items() if v['source'] in COUNTS}
    assert len({r['site_id'] for r in mapped+held})==len(mapped)+len(held)
    deposits = set()
    for a in mapped+held:
        code,source = a['site_id'],a['source']
        fields = json.loads(a['source_fields_json'])
        is_map = a['decision']=='mapped'
        assert is_map==(float(a['boundary_gap_degrees'])<=0.05 or code in corrected or code in matched or code in ('ES-0134025','ES-0134026'))==(code in rows)==(code in regional)
        x,y = float(a['longitude']),float(a['latitude'])
        if source=='ES':
            assert code=='ES-'+fields['Codigo_roca']
            if code in matched:
                s = matched[code]
                target = (s['station_lon'],s['station_lat']) if s['action']=='use station metres' else (fields['X'],fields['Y'])
                assert (x,y)==target and a['name']==s['municipality']+' · '+code[3:]
            elif code in corrected:
                u = corrected[code]
                assert (x,y)==(float(u['printed_lon']),float(u['printed_lat']))
                assert (fields['X'],fields['Y'])==(float(u['published_lon']),float(u['published_lat']))
            else:
                assert (x,y)==(fields['X'],fields['Y'])
            assert a['status']==fields['Estado_Explotacion'] in ('Activa continua','Activa intermitente','Abandonada')
            assert a['source_materials']==(fields['Sustancia'] or '').strip()
            assert 'Codigo_roca%3D%27'+fields['Codigo_roca']+'%27' in a['source_url']
        elif source in QC:
            assert code==source+'-'+fields['NUMR_CORPS' if source=='QCM' else 'NUMR_GISM']
            assert (x,y)==(float(fields['Coord_X']),float(fields['Coord_Y']))
            if source=='QCM':
                deposits.add(fields['NUMR_GITE'])
                assert fields['CODE_ETAT'] in ('MA','MF')
            else:
                assert fields['ETAT_GISM'].split()[0] in ('CA','CF','CI','MA','MF')
        else:
            assert code=='FGE-'+fields['Cd_AIOT']
            assert a['source_materials']==fields['Ress_10RPr']
        if not is_map:
            continue
        v = regional[code]
        assert rows[code][:10]==[x,y,a['name'],a['country'],a['primary_labels'],a['secondary_labels'],
                                a['status'],code,a['method'],a['area']],code
        assert [v[k] for k in ('source','file','sourceRow','locator','raw','url')]==[
            source,a['input'],int(a['data_row']),a['locator'],a['source_materials'],a['source_url']],code
        assert not v.get('history') and not v.get('fields') and code not in data['details']
        if source=='ES':
            for src,key in [('Usos','uses'),('Zona_Geode','geode'),('Unidad_Geotectonica','unit'),
                            ('Edad_inferior','ageLow'),('Edad_superior','ageHigh')]:
                assert (fields[src] or '').strip()==v.get(key,'')
        if source=='QCM':
            assert v['body']==fields['NUMR_GITE']
            assert v.get('mineralCodes','')==', '.join(fields[k] for k in fields if k.startswith('MINR'))
    assert len(deposits)==318
    print('Public HTML and both tables agree. 19,084 mapped, 72 held, 318 metallic parent deposits.')
    return mapped+held

def verify_sources(audit):
    import pyogrio
    import shapely as sh
    from pyproj import Transformer
    register = {a['file']:a for a in table('Vugg-regional-sources.csv')}
    files = {name for name in register if name.startswith(('bdmin-','sigeom','grand-est','ne-admin1'))}
    assert len(files)==29
    for name in files:
        content = (BASE/name).read_bytes()
        assert sha(content)==register[name]['sha256'] and len(content)==int(register[name]['bytes']),name
    # Re-select source rows independently, including those held by the boundary rule.
    source = {}
    for path in files:
        if path.startswith('bdmin-') and path[6].isdigit():
            for j,f in enumerate(json.loads((BASE/path).read_bytes())['features'],1):
                a = f['attributes']
                if a['Estado_Explotacion'] in ('Activa continua','Activa intermitente','Abandonada'):
                    source[path,j] = a
    for src,path in QC.items():
        with (BASE/path).open(encoding='cp1252',newline='') as f:
            for j,a in enumerate(csv.DictReader(f),1):
                if a.get('ETAT_CORPS') in ('Mine active','Mine fermée') or a.get('ETAT_GISM') in (
                        'MA Mine active','MF Mine fermée','CA Carrière activ','CI Carrière inter','CF Fermée'):
                    source[path,j] = a
    def shapes(name,subpath=''):
        return pyogrio.raw.read('/vsizip/'+(BASE/name).as_posix()+subpath)
    meta,_,polygons,cols = shapes('grand-est.zip','/dataset/carr_s_r44.shp')
    for j,attrs in enumerate(zip(*cols),1):
        source['grand-est.zip',j] = dict(zip(meta['fields'],attrs))
    to_lambert = Transformer.from_crs(4326,2154,always_xy=True)
    meta,_,wkb,cols = shapes('ne-admin1.zip')
    outlines = dict(zip(cols[list(meta['fields']).index('iso_3166_2')],sh.from_wkb(wkb)))
    outlines['ES'] = sh.union_all([p for k,p in outlines.items() if k.startswith('ES-')])
    corrected = {r['site_id'] for r in table('Vugg-Spain-UTM.csv') if r['pair_match']=='yes'}
    matched = {r['site_id'] for r in table('Vugg-Spain-surveys.csv') if r['accepted_ine']}
    for row in audit:
        j = int(row['data_row'])
        a = source.pop((row['input'],j))
        original = json.loads(row['source_fields_json'])
        assert all(a[k]==v for k,v in original.items()),row['site_id']
        point = sh.Point(float(row['longitude']),float(row['latitude']))
        if row['source']=='FGE':
            x,y = to_lambert.transform(point.x,point.y)
            assert sh.from_wkb(polygons[j-1]).contains(sh.Point(x,y))
        if row['site_id'] in corrected:
            assert outlines[row['boundary_id']].distance(point)<0.05
        if row['site_id'] in corrected|matched:
            point = sh.Point(a['X'],a['Y'])
        gap = outlines[row['boundary_id']].distance(point)
        assert abs(gap-float(row['boundary_gap_degrees']))<1e-6
        assert (gap<=0.05 or row['site_id'] in corrected|matched or row['site_id'] in ('ES-0134025','ES-0134026'))==(row['decision']=='mapped')
    assert not source
    print('All 29 input fingerprints and 19,156 source rows reconciled. Checked 349 points inside the original footprints.')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources',action='store_true')
    args = parser.parse_args()
    audit = verify_public(args.sources)
    if args.sources:
        verify_sources(audit)
        check_surveys.verify_sources()
        import check_afghanistan
        check_afghanistan.sources(table)
        import check_swiss
        check_swiss.sources(table)
        import check_gaps
        check_gaps.sources(table)
        import check_island_licences
        check_island_licences.sources(table)
        import check_pacific
        check_pacific.sources(table)
        import check_community
        check_community.sources(table)
        import check_faroes
        check_faroes.sources(table)
        import check_aruba
        check_aruba.sources(table)
        import check_caribbean
        check_caribbean.sources(table)
        import check_island_field
        check_island_field.sources(table)
        import check_brazil
        check_brazil.sources(table)
        import check_frontiers
        check_frontiers.sources(table)
        import check_areas
        check_areas.sources(table)
        import check_brunei
        check_brunei.sources()
        import check_hebron
        check_hebron.sources(table)
        import check_bahrain
        check_bahrain.sources(table)
        import check_britpits
        check_britpits.sources(table)
        import check_coasts
        check_coasts.sources(table)
        import check_registers
        check_registers.sources(table)
        import check_poland
        check_poland.sources(table)
        import check_chile
        check_chile.sources(table)
        import check_quarry_field
        check_quarry_field.sources(table)
        import check_gulf
        check_gulf.sources(table)
        import check_polar
        check_polar.sources(table)
        import check_estonia
        check_estonia.sources(table)
        import check_finland
        check_finland.sources(table)
        import check_antilles
        check_antilles.sources(table)
        import check_coal
        check_coal.sources(table)

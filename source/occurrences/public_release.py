"""Make the public globe from the verified local build. Exclude three bulk inventories."""
from pathlib import Path
import csv,hashlib,json,gzip,subprocess,itertools
from collections import Counter
read=lambda f:json.loads(gzip.decompress(Path(f).read_bytes()))
out=Path('release')
out.mkdir(exist_ok=True)
def store(f,data):
    (out/f).write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),ensure_ascii=False).encode(),compresslevel=6,mtime=0))
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()

# Count the inherited default once, independently of the explicitly authored broth settings.
def csv_rows(name):
    with (Path('../..')/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
authored={r['scenario']:r for r in csv_rows('Vugg-broth-audit.csv') if r['initial_field']=='salinity'}
salt=csv_rows('Vugg-salinity-audit.csv')
assert len(salt)==41 and len(authored)==40
assert {s['scenario'] for s in salt}==set(authored)|{'pulse'}
for s in salt:
    if s['scenario']=='pulse':
        assert s['input_type']=='inherited' and float(s['engine_per_mille'])==5
        continue
    a=authored[s['scenario']]
    assert s['input_type']=='explicit' and a['revision']==s['revision']
    assert float(a['model_value'])==float(s['engine_per_mille'])
    assert float(a['activity_proxy_wt_pct'])==float(s['activity_proxy_wt_pct'])

skip={'BC','ON','NODD'}
m=read('mines.gz')
removed={k for k,v in m['regional'].items() if v['source'] in skip}
assert len(removed)==4472
m['regional']={k:v for k,v in m['regional'].items() if k not in removed}
extra_ids=[m['rows'][p[0]][7] for p in m['extra']]
m['rows']=[r for r in m['rows'] if r[7] not in removed]
positions={r[7]:i for i,r in enumerate(m['rows'])}
import qin
qin_pairs={qin.ref(k)for k in qin.MULTI}
for key,p in zip(extra_ids,m['extra']):
    assert key in m['details'] or key in ('PAC-6','INEA-2','SKN-10','KYQ-1','KYQ-3','KYQ-4','KYQ-5','BMQ-1') or key.startswith('NSM-') or key in qin_pairs
    p[0]=positions[key]
assert not any(r[7].startswith(('BC-','ON-','NODD-')) for r in m['rows'])
import kukulbey
original=kukulbey.coverage(m['rows'])
assert [{k:r[k] for k in original[0]} for r in m['world']]==original
assert m['world'][-1]['code']=='XK' and sum(r['yearbook_rows'] for r in m['world'])==7964
assert len(m['rows'])==781907
assert sum(r[3] not in ('United States','') for r in m['rows'])==600748
# Supplemental municipal names and shares for the featured quarry polygon only.
municipal=csv_rows('Vugg-Lombardy-municipal.csv')
assert len(municipal)==3234 and {r['site'] for r in municipal}=={k for k in m['regional'] if k.startswith('LOM-')}
for r in municipal:
    v=m['regional'][r['site']]
    assert v['url'].endswith('objectIds='+r['objectid']+'&outFields=*&f=pjson')
    v['place35']=[r['name'],r['municipalities'],r['edge_m'],r['world']]
import czech, mine_surveys
if 'districts' not in m['czech']:czech.augment(m,mine_surveys.table)
import bytiz
if 'archive' not in m['former']:m['former']['archive']=bytiz.archive(mine_surveys.table)
import hauraki, qmap_shore
m['nz']['study']=hauraki.read(mine_surveys.table)
m['nz']['shore']=qmap_shore.compare(m['rows'],m['pointChanges'],mine_surveys.table)
m['qin']=qin.build(mine_surveys.table)
import kalba
m['kalba']=kalba.build(mine_surveys.table)
import azzer
m['azzer']=azzer.build(mine_surveys.table)
import kafubu_studies
m['kafubu']=kafubu_studies.build(mine_surveys.table)
import erz_studies
m['erz']=erz_studies.build(mine_surveys.table)
import fjord_studies
m['fjord']=fjord_studies.build(mine_surveys.table)
import kachin_studies
m['kachin']=kachin_studies.build(mine_surveys.table)
import waikato_studies
m['waikato']=waikato_studies.build(mine_surveys.table,m['rows'])
import baksan_studies
m['baksan']=baksan_studies.build(mine_surveys.table)
import taiga_studies
m['taiga']=taiga_studies.build(mine_surveys.table)
import forge_studies
m['forge']=forge_studies.build(mine_surveys.table)
import veld_studies
m['veld']=veld_studies.build(mine_surveys.table)
import turgai_studies
m['turgai']=turgai_studies.build(mine_surveys.table)
import sary_studies
m['sary']=sary_studies.build(mine_surveys.table)
import carpath_studies
m['carpath']=carpath_studies.build(mine_surveys.table)
import tatry_studies
m['tatry']=tatry_studies.build(m['pointChanges'],mine_surveys.table)
import adria_studies
m['adria']=adria_studies.build(m['pointChanges'],mine_surveys.table)
import sava_studies
m['sava']=sava_studies.build(m['pointChanges'],mine_surveys.table)
import druk_studies
m['druk']=druk_studies.build(m['pointChanges'],mine_surveys.table)
import anas
m['anas']=anas.build(mine_surveys.table)
import eruu
m['eruu']=eruu.build(mine_surveys.table)
import naito
m['naito']=naito.build(mine_surveys.table)
import gravel
m['gravel']=gravel.build(mine_surveys.table)
import namur
m['namur']=namur.build(mine_surveys.table)
import belgium
m['belgium']=belgium.build(mine_surveys.table)
import cananea
m['cananea']=cananea.build(mine_surveys.table)
import pilares
m['pilares']=pilares.build(mine_surveys.table)
import plata
m['plata']=plata.build(mine_surveys.table)
import nemunas
m['nemunas']=nemunas.build(mine_surveys.table)
import paro
m['paro']=paro.build(mine_surveys.table)
# Always append the two rebuilt directories in the same order. A local cache
# may already contain either key, in which case assignment preserves its old slot.
for directory in ('chita','cairn'):
    m.pop(directory,None)
import chita
m['chita']=chita.make({k:m['rows'][positions[k]] for k in ('KUK-1','KUK-2','KUK-3','10085928','NEU-509')},mine_surveys.table)
import mine_columns
import cairn
m['cairn']=cairn.pack()
logical=mine_columns.logical_digest(m)
store('prepack.gz',{'rows':m['rows'],'regional':m['regional']})
store('mines.gz',mine_columns.encode(m))
base=json.loads(Path('catalog.json').read_bytes())['sites']
n=read('network.gz')
def project():
    records=[];extra=[];terms=[];lookup={};growth={};leads={};roles=Counter();multi=Counter()
    for i,mine,ids in n['records']:
        row=base[i] if i<len(base) else n['extra'][i-len(base)]
        source=row[4];e=n['growth'].get(str(i),[])
        links=n['leads'].get(str(i),[])
        tags=[n['terms'][k] for k in ids]
        if source in skip:
            if not e:continue
            # Publish original research notes and reference positions only.
            # Reconstruct terms solely from reviewed claims, omitting inventory roles.
            keys=sorted({v[a]for v in e for a in ('a','b')})
            tags=[[k,k.replace('_',' ').title(),'Growth review','',row[5]]for k in keys]
            links=[v for v in links if v[0] in keys]
            for v in links:v[3]='Check Table XII and the cited geology report. The inclusion sample has no resolved pulse.'
            mine=0
            row=[round(row[0],2),round(row[1],2),*row[2:7],'Approximate locality · interpreted growth evidence only']
        j=i
        if i>=len(base):
            j=len(base)+len(extra)
            extra.append(row)
        if e:growth[j]=e
        if links:leads[j]=links
        outids=[]
        for t in tags:
            if tuple(t) not in lookup:
                lookup[tuple(t)]=len(terms);terms.append(t)
            outids.append(lookup[tuple(t)])
        records.append([j,mine,outids])
        roles[source]+=1
        if len(tags)>1:multi[source]+=1
    pairs=set();votes=0;strict=set()
    for _,_,ids in records:
        for a,b in itertools.combinations(ids,2):
            pair=tuple(sorted([terms[a][0],terms[b][0]]))
            pairs.add(pair);votes+=1
            if not terms[a][3] and not terms[b][3]:strict.add(pair)
    stats=dict(n['stats'],records=len(records),members=sum(len(r[2]) for r in records),
        membership_records=roles,multi_by_source=multi,multi=sum(multi.values()),mine_multi=sum(1 for _,m,ids in records if m and len(ids)>1),
        pairs=len(pairs),strict_pairs=len(strict),sources=len(roles),votes=votes,connected=len({x for p in pairs for x in p}),
        study_sites=len(leads),study_links=sum(r[2]for v in leads.values()for r in v),
        unique_study_rows=len({(src,loc) for v in leads.values() for _,src,_,_,allowed in v for loc in allowed}))
    assert sum(len(v) for v in growth.values())==stats['growth']['claims']==280
    assert all(row[4]!='NODD' for row in extra)
    assert not any(mine and i>=len(base) and extra[i-len(base)][4] in skip for i,mine,ids in records)
    return dict(terms=terms,records=records,extra=extra,growth=growth,leads=leads,checks=n['checks'],stats=stats)
public=project()
store('network.gz',public)
subprocess.run(['node','build.cjs','--public'],check=True)
manifest=dict(**json.loads((out/'parts.json').read_bytes()),mine_encoding=mine_columns.VERSION,logical_mines_sha256=logical,
    regional_records=len(m['regional']),footprints=len(m['foot']),maus_areas=len(m['maus']),maus_pairs=sum(len(t[5])for t in m['maus']),footprint_pairs=sum(len(v[5]) for v in m['foot']),separate_openings=len(m['openings']),mine_records=len(m['rows']),positions=len(m['rows'])+len(m['extra']),non_US=sum(r[3] not in ('United States','') for r in m['rows']),excluded_inventories=sorted(skip),
    audits={name:sha(Path('../..')/name) for name in ('Vugg-Paro-index.csv',*(f'Vugg-Nishiyama-{key}.csv' for key in namur.JAPAN),*(f'Vugg-Nemunas-{key}.csv' for key in nemunas.NAMES),*(f'Vugg-Plata-{key}.csv' for key in plata.NAMES),*(f'Vugg-Maus-{k}.csv'for k in ('areas','overlap','points','coverage','original')),*(f'Vugg-Pilares-{k}.csv'for k in pilares.NAMES),*(f'Vugg-Cananea-{key}.csv' for key in cananea.NAMES),*(f'Vugg-Belgium-{key}.csv' for key in belgium.NAMES),*(f'Vugg-Namur-{key}.csv' for key in namur.NAMES),*(f'Vugg-Gravel-{key}.csv' for key in gravel.NAMES),*(f'Vugg-Naito-{key}.csv' for key in naito.NAMES),*(f'Vugg-Eruu-{key}.csv' for key in eruu.NAMES),*(f'Vugg-Anas-{key}.csv' for key in anas.NAMES),*(f'Vugg-Paro-{key}.csv' for key in paro.NAMES),*(f'Vugg-Qin-{key}.csv' for key in qin.NAMES),*(f'Vugg-Kalba-{key}.csv' for key in kalba.NAMES),*(f'Vugg-Azzer-{key}.csv' for key in azzer.NAMES),*(f'Vugg-Kafubu-{key}.csv' for key in kafubu_studies.NAMES),*(f'Vugg-Erz-{key}.csv' for key in erz_studies.NAMES),*(f'Vugg-Fjord-{key}.csv' for key in fjord_studies.NAMES),*(f'Vugg-Kachin-{key}.csv' for key in kachin_studies.NAMES),*(f'Vugg-Waikato-{key}.csv' for key in waikato_studies.NAMES),*(f'Vugg-Baksan-{key}.csv' for key in baksan_studies.NAMES),*(f'Vugg-Taiga-{key}.csv' for key in taiga_studies.NAMES),*(f'Vugg-Forge-{key}.csv' for key in forge_studies.NAMES),*(f'Vugg-Veld-{key}.csv' for key in veld_studies.NAMES),*(f'Vugg-Turgai-{key}.csv' for key in turgai_studies.NAMES),*(f'Vugg-Sary-{key}.csv' for key in sary_studies.NAMES),*(f'Vugg-Carpath-{key}.csv' for key in carpath_studies.NAMES),*(f'Vugg-Tatry-{key}.csv' for key in tatry_studies.NAMES),*(f'Vugg-Adria-{key}.csv' for key in adria_studies.NAMES),*(f'Vugg-Sava-{key}.csv' for key in sava_studies.NAMES),*(f'Vugg-Druk-{key}.csv' for key in druk_studies.NAMES),*(f'Vugg-Chita-{key}.csv' for key in chita.NAMES),'Vugg-Matapu-controls.csv','Vugg-Matapu-zones.csv','Vugg-Matapu-headlands.csv','Vugg-Matapu-events.csv','Vugg-QMAP-resources.csv','Vugg-QMAP-neighbours.csv','Vugg-QMAP-shore-sources.csv','Vugg-QMAP-shore.csv','Vugg-Hauraki-fluids.csv','Vugg-Hauraki-growth.csv','Vugg-Czech-offsets.csv','Vugg-Czech-grid.csv','Vugg-Czech-former.csv','Vugg-Czech-followup.csv','Vugg-Bytiz-table3.csv','Vugg-Bytiz-table4.csv','Vugg-Bytiz-table5.csv','Vugg-Bytiz-table6.csv','Vugg-Bytiz-archive.csv','Vugg-Bytiz-Raman.csv','Vugg-Bytiz-growth.csv','Vugg-Czech-districts.csv','Vugg-Czech-intersections.csv','Vugg-Czech-controls.csv','Vugg-Czech-deposits.csv','Vugg-Czech-observations.csv','Vugg-Trebic-inclusions.csv','Vugg-Trebic-evidence.csv','Vugg-Diego-Garcia.csv','Vugg-Island-workings.csv','Vugg-Sayan-positions.csv','Vugg-Sayan-fluids.csv','Vugg-Sayan-bars.csv','Vugg-Sayan-Kultuma.csv','Vugg-Lombardy-municipal.csv','Vugg-Lombardy-features.csv','Vugg-Lombardy-quarries.csv','Vugg-Cocos-controls.csv','Vugg-Cocos-reserves.csv','Vugg-Gorno-values.csv','Vugg-Gorno-bands.csv','Vugg-Gorno-stages.csv','Vugg-Vysokogorskoe-cells.csv','Vugg-Vysokogorskoe-growth.csv','Vugg-Baltic-review.csv','Vugg-Baltic-areas.csv','Vugg-Baltic-study.json','Vugg-Baltic-bins.csv','Vugg-Baltic-groups.csv','Vugg-Baltic-growth.csv','Vugg-Baltic-accounts.csv','Vugg-Baltic-cells.csv','Vugg-Baltic-deposits.csv','Vugg-Baltic-totals.csv','Vugg-Kola.json','Vugg-Kola-cells.csv','Vugg-Kola-growth.csv','Vugg-Kola-tuva.csv','Vugg-Kola-checks.csv','Vugg-Kola-sources.csv','Vugg-Littoral.md','Vugg-Littoral-sites.csv','Vugg-Littoral-grid.csv','Vugg-Littoral-stations.csv','Vugg-Brunei.md','Vugg-Brunei.csv','Vugg-Brunei-inputs.csv','Vugg-Brunei-area.csv','Vugg-Brunei-sources.csv','Vugg-Brunei-trade.csv',
               'Vugg-Malaysia-Raman.csv','Vugg-Malaysia-spectra.csv','Vugg-Malaysia-thermal.csv','Vugg-Malaysia-growth.csv','Vugg-Malaysia-study.json',
               'Vugg-Hebron.md','Vugg-Hebron-marks.csv','Vugg-Hebron-plans.csv','Vugg-Hebron-quarries.csv','Vugg-Hebron-fit.csv',
               'Vugg-Halite-laser.csv','Vugg-Halite-cells.csv','Vugg-Halite-inputs.csv','Vugg-Halite-growth.csv','Vugg-Halite-core.csv','Vugg-Halite-study.json',
               'Vugg-Bahrain-controls.csv','Vugg-Bahrain-history.csv','Vugg-Bahrain-labels.csv','Vugg-Oman-bins.csv','Vugg-Oman-chemistry.csv','Vugg-Oman-growth.csv','Vugg-Oman-stages.csv','Vugg-Oman-study.json','Vugg-Oman-thermal.csv','Vugg-Mediation.json','Mediation.md','Vugg-Selenite.json','Selenite-handoff.md','Vugg-Tsumeb.json','Vugg-Tsumeb-water.csv','Tsumeb-handoff.md','Vugg-salinity-replays.json','Vugg-salinity-followup.json','Vugg-salinity-audit.csv','Vugg-salinity-events.csv','Vugg-Grimsel-salinity.json','Vugg-Grimsel-elements.csv','Vugg-Grimsel-path.csv','Vugg-Grimsel-ratios.csv','Vugg-Machow.csv','Vugg-broth-ratios.csv','Vugg-anchor-chemistry.csv','Vugg-Naica-water.csv','Vugg-Pennines.csv','Vugg-broth-audit.csv','Vugg-Australia.csv','Vugg-workings.csv','Vugg-workings-review.csv','Vugg-France.csv','Vugg-Sweden.csv','Vugg-Sweden-sources.csv','Vugg-Spain-review.csv','Vugg-Spain-surveys.csv','Vugg-Castilla-Leon.csv','Vugg-Cantabrian.csv','Vugg-Spain-leads.csv','Vugg-Ayala.csv','Vugg-Spain-overlaps.csv','Vugg-Kukulbey-mines.csv','Vugg-Bukuka-trace.csv','Vugg-Kukulbey.csv','Vugg-country-coverage.csv','Vugg-Greenland.csv','Vugg-Latvia.csv','Vugg-IPIS-sites.csv','Vugg-IPIS-visits.csv','Vugg-ICPE.csv','Vugg-Mayotte.csv','Vugg-islands.csv','Vugg-IGN-boundaries.csv','Vugg-IGN-Turbie.csv','Vugg-footprints.csv','Vugg-footprint-coverage.csv','Vugg-footprint-points.csv','Vugg-footprint-sources.csv','Vugg-footprint-studies.csv','Vugg-Bukuka-lakes.csv','Vugg-Batu-Hijau.csv','Vugg-NSW.csv','Vugg-NSW-commodities.csv','Vugg-Broken-Hill.csv','Vugg-Trinidad-notices.csv','Vugg-Timor-areas.csv','Vugg-St-Julien.csv','Vugg-Island-review.csv','Vugg-Faroes.geojson','Vugg-Faroes.csv','Vugg-Frontier.csv','Vugg-Frontier-samples.csv','Vugg-NC-sites.csv','Vugg-NC-titles.csv','Vugg-NC-titles.geojson','Vugg-Dzhida-extracts.csv','Vugg-Dzhida-thermal.csv','Vugg-Cagou-Dzhida-growth.csv','Vugg-BritPits.csv.gz','Vugg-British-yearbook.csv','Vugg-Pennine-fluids.csv','Vugg-Pennine-growth.csv','Vugg-Pennine-ratios.csv','Vugg-Pennine-study.json','Vugg-Titano.csv','Vugg-Wallis-review.csv','Vugg-MSHA.csv','Vugg-MSHA-longitudes.csv','Vugg-MSHA-years.csv.gz','Vugg-Kyrgyzstan.csv','Vugg-Tien-Shan.json','Vugg-Area-surveys.csv','Vugg-Urals.json','Vugg-Zbudza.json','Vugg-Solotvyno-archive.json','Vugg-Poland-overlap.json','Vugg-Poland-extraction.csv','Vugg-Poland-fields.csv','Vugg-Carpathian-fluids.csv','Vugg-Carpathian-growth.csv','Vugg-Solotvyno.csv','Vugg-Chile-access.csv','Vugg-Chile-installations.csv','Vugg-Chile-fluids.csv','Vugg-Chile-growth.csv','Vugg-Chile-plots.csv','Vugg-Chile-pits.csv','Vugg-Brazil-stations.csv','Vugg-Brazil-inclusions.csv','Vugg-Brazil-growth.csv','Vugg-Shore-alignment.csv','Vugg-Shore-profiles.csv','Vugg-Shore-district.csv','Vugg-Shore-cores.csv','Vugg-Shore-controls.csv','Vugg-Shore-walls.csv','Vugg-Shore-sections.csv','Vugg-Shore-readings.csv','Vugg-Shore-means.csv','Vugg-Caribbean-sites.csv','Vugg-Caribbean-patches.csv','Vugg-Caribbean-shore.csv','Vugg-Caribbean-symbols.csv','Vugg-Caribbean-evidence.csv','Vugg-Caribbean-supply.csv','Vugg-Caribbean-populations.csv','Vugg-Caribbean-chemistry.csv','Vugg-Gulf-markers.csv','Vugg-Gulf-controls.csv','Vugg-Gulf-stations.csv','Vugg-Gulf-concessions.csv','Vugg-Gulf-evidence.csv','Vugg-Gulf-phases.csv','Vugg-Gulf-helium.csv','Vugg-Gulf-raman.csv','Vugg-Gulf-thermal.csv','Vugg-Atlantic-sites.csv','Vugg-Atlantic-heritage.csv','Vugg-Atlantic-records.csv','Vugg-Atlantic-inclusions.csv','Vugg-Atlantic-notes.csv','Vugg-Bissau-sites.csv','Vugg-Bissau-controls.csv','Vugg-Bissau-points.csv','Vugg-Bissau-comparison.csv','Vugg-Bissau-production.csv','Vugg-Bissau-totals.csv','Vugg-Bissau-output.csv','Vugg-Bissau-water.csv','Vugg-Bissau-notes.csv','Vugg-Bissau-growth.csv','Vugg-Christmas-identity.csv','Vugg-Christmas-sites.csv','Vugg-Christmas-tenures.csv','Vugg-Christmas-comparisons.csv','Vugg-Christmas-controls.csv','Vugg-Christmas-notes.csv','Vugg-Christmas-growth.csv','Vugg-Christmas-assay.csv','Vugg-Kukulbey-prose.csv','Vugg-Kukulbey-panels.csv','Vugg-Estonia-permits.csv','Vugg-Estonia-balances.csv','Vugg-Estonia-plans.csv','Vugg-Estonia-fluids.csv','Vugg-Estonia-growth.csv','Vugg-Estonia-extraction.csv','Vugg-Estonia-totals.csv','Vugg-Estonia-overlap.csv','Vugg-Finland-boundaries.csv','Vugg-Finland-mines.csv','Vugg-Finland-deposits.csv','Vugg-Finland-areas.csv','Vugg-Finland-leads.csv','Vugg-Finland-pampalo.csv','Vugg-Finland-groups.csv','Vugg-Finland-lapland.csv','Vugg-Finland-history.csv','Vugg-Finland-magnetite.csv','Vugg-Finland-nearby.csv','Vugg-Antilles-sites.csv','Vugg-Antilles-maps.csv','Vugg-Antilles-approvals.csv','Vugg-Antilles-leads.csv','Vugg-Antilles-samples.csv','Vugg-Antilles-groups.csv','Vugg-Antilles-gases.csv','Vugg-Antilles-chlorite.csv','Vugg-Antilles-history.csv','Vugg-Polar-sites.csv','Vugg-Polar-controls.csv','Vugg-Polar-pending.csv','Vugg-Polar-fluids.csv','Vugg-Polar-bins.csv','Vugg-Polar-growth.csv','Vugg-Aruba-marks.csv','Vugg-Aruba-controls.csv','Vugg-Aruba-survey.csv','Vugg-Aruba-lots.csv','Vugg-Aruba-shipments.csv','Vugg-Coal-samples.csv','Vugg-Coal-archive.csv','Vugg-Coal-Svalbard.csv','Vugg-Donbas-cells.csv','Vugg-Donbas-growth.csv','Vugg-Faroes-OSM.csv','Vugg-Faroes-sites.csv','Vugg-Faroes-depths.csv','Vugg-Faroes-tests.csv','Vugg-Faroes-growth.csv','Vugg-Lopra-fluids.csv','Vugg-Lopra-figure.csv','Vugg-Upolu.csv','Vugg-OSM-quarries.geojson','Vugg-OSM-extracts.csv','Vugg-OSM-review.csv','Vugg-Arctic.csv','Vugg-Arctic-history.csv','Vugg-Quarry-samples.csv','Vugg-Trepca.csv','Vugg-Trepca-growth.csv','Vugg-Swiss.csv','Vugg-Swiss-perimeters.csv','Vugg-Lengenbach.csv','Vugg-Afghanistan.csv','Vugg-Afghanistan-grid.csv','Afghanistan-grid.zip','Vugg-Nilaw.csv','Vugg-Kulam-Nilaw.csv','NSW-survey.zip','Vugg-Pacific-locations.csv','Vugg-Pacific-register.csv','Vugg-Tuvatu-inclusions.csv','Vugg-Tuvatu-stages.csv','Vugg-IGN.csv','Vugg-IGN-links.csv','Vugg-IGN-studies.csv','Vugg-IGN-Raman.csv','Vugg-IGN-thermal.csv','Vugg-IGN-bulk.csv','Vugg-NE-Asia.csv','Vugg-gazetteer.csv','Vugg-gazetteer-coverage.csv','Vugg-Wunugetushan.csv','Vugg-NE-Asia-studies.csv','Vugg-Manx-fluids.csv','Vugg-Manx-growth.csv','Vugg-phosphate.csv','Vugg-phosphate-studies.csv','Vugg-phosphate-links.csv','Vugg-Bukuka-catalogue.csv','Vugg-Latvia-areas.csv','Vugg-Yearbook.csv','Vugg-point-review.csv','Vugg-Ivigtut.csv','Vugg-Portugal.csv','Vugg-CVC-workings.csv','Vugg-Canada-900A.csv','Vugg-Nova-Scotia.csv','Vugg-Nova-openings.csv','Vugg-Spain-UTM.csv','Vugg-South-Australia.csv','Vugg-copper-audit.csv','Vugg-Corrida.csv','Vugg-noble-gases.csv','Vugg-90-search.csv','Vugg-screen-inputs.csv','Vugg-screen-hits.csv','Vugg-Ireland.csv','Vugg-fluid-audit.csv','Vugg-vent-review.csv','Vugg-vent-held.csv','Vugg-water-check.csv','Vugg-regional-check.csv','Vugg-Victoria.csv','Vugg-growth-chemistry.csv','Vugg-paragenesis.csv','Vugg-facilities.csv','Vugg-regional-sources.csv','Vugg-sources.csv','Vugg-study-localities.csv')},
    overprint_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Overprint-*.csv'))},
    langdon_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Langdon*'))if f.suffix in ('.json','.csv')},
    iris_audits={f.name:sha(f)for f in sorted((Path('../../Vugg-Iris.json'),*Path('../..').glob('Vugg-Iris-*.csv')))},
    scarp_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Scarp*'))if f.suffix in ('.json','.csv')},
    terrace_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Terrace*'))if f.suffix in ('.json','.csv')},
    pamir_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Pamir*'))if f.suffix in ('.json','.csv')},
    ghat_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Ghat*'))if f.suffix in ('.json','.csv')},
    rift_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Rift*'))if f.suffix in ('.json','.csv')},
    grove_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Grove*'))if f.suffix in ('.json','.csv')},
    pine_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Pine*'))if f.suffix in ('.json','.csv')},
    sud_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Sud*'))if f.suffix in ('.json','.csv')},
    lode_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Lode*'))if f.suffix in ('.json','.csv')},
    facet_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Facet*'))if f.suffix in ('.json','.csv')},
    bellevue_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Bellevue*'))if f.suffix in ('.json','.csv')},
    suyoc_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Suyoc*'))if f.suffix in ('.json','.csv')},
    jilau_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Jilau*'))if f.suffix in ('.json','.csv')},
    lampang_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Lampang*'))if f.suffix in ('.json','.csv')},
    aynak_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Aynak*'))if f.suffix in ('.json','.csv')},
    ish_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Ish*'))if f.suffix in ('.json','.csv')},
    qadisha_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Qadisha*'))if f.suffix in ('.json','.csv')},
    kian_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Kian*'))if f.suffix in ('.json','.csv')},
    bary_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Bary*'))if f.suffix in ('.json','.csv')},
    vohy_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Vohy*'))if f.suffix in ('.json','.csv')},
    kwekwe_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Kwekwe*'))if f.suffix in ('.json','.csv')},
    shield_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Shield*'))if f.suffix in ('.json','.csv')},
    wetar_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Wetar*'))if f.suffix in ('.json','.csv')},
    shift_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Shift*'))if f.suffix in ('.json','.csv')},
    cove_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Cove*'))if f.name=='Vugg-Cove.json' or (f.name.startswith('Vugg-Cove-') and f.suffix=='.csv')},
    nile_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Nile*'))if f.suffix in ('.json','.csv')},
    tagu_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Tagu*'))if f.suffix in ('.json','.csv')},
    mekong_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Mekong*'))if f.suffix in ('.json','.csv')},
    ranong_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Ranong*'))if f.suffix in ('.json','.csv')},
    faces_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Faces*'))if f.suffix in ('.json','.csv')},
    artigas_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Artigas*'))if f.suffix in ('.json','.csv')},
    koryak_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Koryak*'))if f.suffix in ('.json','.csv')},
    creeks_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Creeks*'))if f.suffix in ('.json','.csv')},
    far_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-FarEast*'))if f.suffix in ('.json','.csv')},
    taimyr_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Taimyr*'))if f.suffix in ('.json','.csv')},
    disc_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Disc*'))if f.suffix in ('.json','.csv') and (f.name=='Vugg-Disc.json'or f.name.startswith('Vugg-Disc-'))},
    hijaz_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Hijaz*'))if f.suffix in ('.json','.csv')},
    drin_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Drin*'))if f.suffix in ('.json','.csv')},
    lake_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Lake*'))if f.suffix in ('.json','.csv')},
    temir_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Temir*'))if f.suffix in ('.json','.csv')},
    cairn_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Cairn*'))if f.suffix in ('.json','.csv')},
    parana_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Parana*'))if f.suffix in ('.json','.csv')},
    marble_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Marble*'))if f.suffix in ('.json','.csv')},
    jetty_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Jetty*'))if f.suffix in ('.json','.csv')},
    harbour_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Harbour*'))if f.suffix in ('.json','.csv')},
    landing_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Landing*'))if f.suffix in ('.json','.csv')},
    manto_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Manto*'))if f.suffix in ('.json','.csv')},
    orebody_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Orebody*'))if f.suffix in ('.json','.csv')},
    lavra_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Lavra*'))if f.suffix in ('.json','.csv')},
    tarn_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Tarn*'))if f.suffix in ('.json','.csv')},
    rutile_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Rutile*'))if f.suffix in ('.json','.csv')},
    karoo_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Karoo*'))if f.suffix in ('.json','.csv')},
    emirates_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Emirates*'))if f.suffix in ('.json','.csv')},
    suomi_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Suomi*'))if f.suffix in ('.json','.csv')},
    agder_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Agder*'))if f.suffix in ('.json','.csv')},
    knipan_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Knipan*'))if f.suffix in ('.json','.csv')},
    craie_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Craie*'))if f.suffix in ('.json','.csv')},
    attica_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Attica*'))if f.suffix in ('.json','.csv')},
    reefmap_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-ReefMap*'))if f.suffix in ('.json','.csv')},
    tanami_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Tanami*'))if f.suffix in ('.json','.csv')},
    matra_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Matra*'))if f.suffix in ('.json','.csv')},
    berg_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Berg*'))if f.suffix in ('.json','.csv')},
    ngu_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-NGU*'))if f.suffix in ('.json','.csv')},
    gemma_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-GeMMA*'))if f.suffix in ('.json','.csv')},
    oam_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-OAM*'))if f.suffix in ('.json','.csv')},
    yukon_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Yukon*'))if f.suffix in ('.json','.csv')},
    fells_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Fells*'))if f.suffix in ('.json','.csv')},
    pripyat_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Pripyat*'))if f.suffix in ('.json','.csv')},
    cyprus_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Cyprus*'))if f.suffix in ('.json','.csv')},
    moldova_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Moldova*'))if f.suffix in ('.json','.csv')},
    armenia_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Armenia*'))if f.suffix in ('.json','.csv')},
    irish_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Irish*'))if f.suffix in ('.json','.csv')},
    straits_audits={f.name:sha(f)for f in sorted(Path('../..').glob('Vugg-Straits*'))if f.suffix in ('.json','.csv')},
    pyrenees_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Pyrenees*')) if f.suffix in ('.csv','.json')},
    minex_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-MinEx-*.csv'))},
    butte_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Butte*')) if f.suffix in ('.csv','.json')},
    tanzania_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Tanzania*')) if f.suffix in ('.csv','.json')},
    pipe_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Pipes*')) if f.suffix in ('.csv','.json')},
    reef_audits={f.name:sha(f) for f in sorted((Path('../../Vugg-Reef.json'),*Path('../..').glob('Vugg-Reef-*.csv'))) if f.suffix in ('.csv','.json')},
    cabinet_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Cabinet*')) if f.suffix in ('.csv','.json')},
    arctic_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Arctic*')) if f.suffix in ('.csv','.json') and f.name not in ('Vugg-Arctic.csv','Vugg-Arctic-history.csv')},
    water_audits={f.name:sha(f) for f in sorted(Path('../..').glob('Vugg-Water-*')) if f.name.startswith('Vugg-Water-') and f.suffix in ('.json','.csv')},
    network=public['stats'],archive_sha256=sha('../../index.html'),
    payload_sha256={k:sha((out if k in ('network.gz','mines.gz') else Path('.'))/k)for k in ['mines.gz','network.gz','catalog.gz','supplement.gz']})
Path('../../provenance.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
print(manifest['mine_records'],manifest['network']['pairs'],manifest['archive_sha256'])

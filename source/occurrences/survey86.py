"""Second survey pass. Identity and map admission are separate decisions."""
from collections import defaultdict
import csv
import math
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import zipfile
import pyproj
import cantabrian
import shapely as sh
from inventory_inputs import INPUTS

def save(name,rows):
    with (Path('../..')/name).open('w',encoding='utf-8-sig',newline='') as fp:
        w = csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def index_cards(results):
    cards = {}
    for filename in sorted(k for k in INPUTS if k.startswith('cylmap-')):
        pages = subprocess.check_output(['pdftotext','-enc','UTF-8','-layout',filename,'-']).decode().split('\f')
        for page,p in enumerate(pages,1):
            if not p.strip():continue
            code = 'ES-'+re.search(r'BDMIN\s+(\d+)',p)[1].zfill(7)
            station = int(re.search(r'Nº Explotación\s+(\d+)',p)[1])
            assert station==len(cards)+1 and code not in cards
            cards[code] = dict(site_id=code,station=station,input=filename,page=page,
                               in_working_selection=code in results,url=INPUTS[filename]+'#page='+str(page))
    assert len(cards)==2460 and len(cards.keys() & results.keys())==2455
    save('Vugg-Castilla-Leon.csv',list(cards.values()))
    return cards

def index_annex(results,pending,tr):
    """Annex 1, in map order. Match rounded metres only. No proximity joins."""
    pages = subprocess.check_output(['pdftotext','-layout','-enc','UTF-8','cvc.pdf','-']).decode().split('\f')
    inverse = {}
    at = defaultdict(list)
    for code,row in results.items():
        try:
            xy = tr.transform(*row[6:8],direction='INVERSE',errcheck=True)
        except pyproj.exceptions.ProjError:
            continue  # Outside the mainland transformation grid
        pair = tuple(map(round,xy))
        at[pair].append(code)
        inverse[code] = pair
    stations = []
    links = defaultdict(list)
    for page in range(9,45):
        for line in pages[page-1].splitlines():
            m = re.match(r'\s*(\d+)\s+(.+?)\s+(\d{1,3})\s+(\d{6})\s+(\d{7})\s+(E[ABI]|IN)\s+',line)
            if not m:continue
            num,material,sheet,e,n,state = m.groups()
            assert int(num)==len(stations)+1
            codes = at[int(e),int(n)]
            url = INPUTS['cvc.pdf']+'#page='+str(page)
            stations.append(dict(station=num,input='cvc.pdf',page=page,sheet=sheet,material_line=material,
                easting=int(e),northing=int(n),state=state,bdmin_same_metres=' | '.join(codes),url=url))
            for key in codes:links[key].append([num,page,url])
    assert len(stations)==2076
    save('Vugg-Cantabrian.csv',stations)
    leads = {}
    for key in pending:
        if key not in inverse:continue
        distance,i = min((math.dist(inverse[key],(a['easting'],a['northing'])),i) for i,a in enumerate(stations))
        if 0<distance<=4000:
            a = stations[i]
            leads[key] = dict(near_cvc=a['station'],near_cvc_m=round(distance,1),near_cvc_url=a['url'],
                              other_codes=a['bdmin_same_metres'])
    assert links['ES-0110060'][0][:2]==['1266',30]
    return dict(links=links,leads=leads)

def reconcile(results,pending,zone,located,sheets,put,on_sheet,norm,spellings):
    cards = index_cards(results)
    with open('survey_stations.csv',encoding='utf8',newline='') as fp:
        stations = list(csv.DictReader(fp))
    assert len(stations)==len({s['site_id'] for s in stations})==27
    receipts = {}
    with TemporaryDirectory(dir='.') as tmp, zipfile.ZipFile('penr2009.zip') as arc:
        grid = Path(tmp,'PENR2009.gsb')
        grid.write_bytes(arc.read(grid.name))
        tr = {z:pyproj.Transformer.from_pipeline(
            f'+proj=pipeline +step +inv +proj=utm +zone={z} +ellps=intl '
            f'+step +proj=hgridshift +grids=./{grid.absolute().relative_to(Path.cwd()).as_posix()} +step +proj=unitconvert +xy_in=rad +xy_out=deg')
            for z in (29,30,31)}
        cvc = index_annex(results,pending,tr[30])
        for s in stations:
            code = s['site_id']
            card = cards.get(code)
            path = s['report']+'.pdf'
            if card:
                assert (path,int(s['page']),int(s['station']))==(card['input'],card['page'],card['station'])
            assert code in pending and code not in zone
            x,y = results[code][6:8]
            e,n,z = (int(s[k]) for k in ('easting','northing','zone'))
            inverse_zone = z if code in ('ES-0101003','ES-0521013','ES-0071021','ES-0358008') else 30
            raw = tr[inverse_zone].transform(x,y,direction='INVERSE',errcheck=True)
            a,b = map(round,raw)
            if card:assert (a,b)==(e,n) and z==30
            lon,lat = tr[z].transform(e,n,errcheck=True)
            pt = sh.Point(lon,lat)
            at = located(pt)
            maps = [k for k,features in sheets.items() if any(poly.contains(pt) for _,_,poly in features)]
            ine = s['accepted_ine']
            action = 'hold'
            if ine:
                assert at.endswith(' '+ine) and ' | ' not in at,(code,at)
                assert a==e or b==n
                if card:
                    assert int(code[3:7]) in maps or code=='ES-0370021'
                else:
                    assert int(s['printed_sheet']) in maps,(code,maps)
                action = 'retain coordinates' if z==inverse_zone and (e,n)==(a,b) else 'use station metres'
                if action=='retain coordinates':assert located(sh.Point(x,y))==at
            receipts[code] = dict(s,linkage='BDMIN code' if card else 'interpreted station',
                basis='printed ED50 and zone' if card else 'inferred ED50 and zone',
                report_url=INPUTS[path]+'#page='+s['page'],inverse_zone=inverse_zone,
                recovered_e=a,recovered_n=b,delta_e=e-a,delta_n=n-b,station_lon=round(lon,8),
                station_lat=round(lat,8),station_at=at,station_sheets=' | '.join(map(str,maps)),action=action)
        cantabrian.register(cvc,results,pending,put,located,on_sheet,tr[30],save,norm,spellings)
        del tr
    assert len(cards.keys() & pending.keys())==7
    return cards,receipts,cvc

def export(audit,receipts,zone,cvc):
    rows = {}
    template = dict.fromkeys(next(iter(receipts.values())),'')
    for r in audit:
        key = r['site_id']
        if r['decision'] in ('reprojected','restored'):continue
        u = zone.get(key)
        record = dict(template,site_id=key,action='hold',note='No station securely linked in the reviewed sources. Seek the original field sheet or a BDMIN crosswalk.')
        if u:
            record.update(report=u['report'],page=u['page'],station=u['station'],report_url=u['report_url'],
                          note='Printed metres conflict with BDMIN. See the zone audit for both pairs.')
        record.update(receipts.get(key,{}))
        record.update(near_cvc='',near_cvc_m='',near_cvc_url='',other_codes='')
        if key in cvc['leads']:
            record.update(cvc['leads'][key])
            if key not in receipts and not u:
                record['note']=cvc['reviews'][key]['assessment']
        record.update({k:r[k] for k in ('decision','town','province','substance','longitude','latitude','raw_at','input','data_row','source_url')})
        rows[key] = record
    assert len(rows)==86 and receipts.keys()<=rows.keys()
    save('Vugg-Spain-surveys.csv',list(rows.values()))

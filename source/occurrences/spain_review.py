"""Adjudicate the original 135 BDMIN holds. Never edit an observation in place."""
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import utm
import survey86

import numpy as np
import shapely as sh

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.upper()) if c.isalnum())

def spellings(n):
    return {norm(s) for term in [n]+n.split('/') for s in [term,' '.join(term.split(', ')[::-1])]}

def units(archive,level):
    filename=f'au_AdministrativeUnit_{level}Order0.gml'
    with archive.open(filename) as f:
        for _,el in ET.iterparse(f):
            if not el.tag.endswith('}AdministrativeUnit'): continue
            polygons=[]
            for p in el.findall('.//{*}Polygon'):
                rings=[]
                for ring in p.findall('.//{*}posList'):
                    coords=np.fromstring(ring.text,sep=' ').reshape(-1,2)[:,::-1]
                    rings.append(coords)
                polygons.append(sh.Polygon(rings[0],rings[1:]))
            geom=sh.MultiPolygon(polygons)
            assert not geom.is_empty and geom.bounds[1]>27 and geom.bounds[3]<44
            code=el.findtext('{*}nationalCode')
            name=el.findtext('{*}name//{*}text')
            yield code,name,geom
            el.clear()

def review(results, pending, put, hits):
    with zipfile.ZipFile('es-ign.zip') as archive:
        provinces = list(units(archive,'3rd'))
        towns = list(units(archive,'4th'))
    assert (len(provinces),len(towns)) == (53,8220)
    prov = {s:(c,n,v) for c,n,v in provinces for s in spellings(n)}
    prov.update({k:prov[norm(v)] for k,v in [('LERIDA','Lleida'),('CORUNA','A Coruña'),('VIZCAYA','Bizkaia')]})
    mun = defaultdict(set)
    for i,(code,name,_) in enumerate(towns):
        for term in spellings(name):
            mun[code[4:6],term].add(i)
    tree = sh.STRtree([v for _,_,v in towns])
    def located(pt):
        return ' | '.join(sorted(towns[i][1]+' '+towns[i][0][-5:] for i in tree.query(pt,predicate='within')))
    sheets = defaultdict(list)
    ids = set()
    for path in ('hojas0.json','hojas1.json'):
        page = json.loads(Path(path).read_bytes())
        assert page['spatialReference']['wkid']==4326 and not page.get('exceededTransferLimit')
        for f in page['features']:
            a = f['attributes']
            assert a['FID'] not in ids
            ids.add(a['FID'])
            ring, = f['geometry']['rings']
            sheets[a['NUM']].append((a['FID'],a['NOMBRE'],sh.Polygon(ring)))
    assert len(ids)==json.loads(Path('hojas-count.json').read_bytes())['count']==1114
    def on_sheet(pt,number):
        return any(s.contains(pt) for _,_,s in sheets[number])
    # Validate the sheet-prefix heuristic against the previous unflagged cohort.
    controls = Counter()
    for code,row in results.items():
        if code not in pending:
            x,y = row[6:8]
            n = int(code[3:7])
            controls['tested'] += 1
            controls['raw'] += on_sheet(sh.Point(x,y),n)
            controls['east'] += on_sheet(sh.Point(x+6,y),n)
    assert controls=={'tested':16726,'raw':15979,'east':0}
    audit = []
    zone = utm.reconcile(results)
    cards,receipts,cvc = survey86.reconcile(results,pending,zone,located,sheets,put,on_sheet,norm,spellings)
    for code,(args,kw) in pending.items():
        row = results[code]
        a = json.loads(row[-1])
        x,y = row[6:8]
        n = int(a['Codigo_roca'][:4])
        province,_,border = prov[norm(a['Provincia'])]
        idx = set().union(*(mun[province[4:6],s] for s in spellings(a['Municipio'])))
        assert len(idx)<=1
        mid,name,town = towns[next(iter(idx))] if idx else ('','',None)
        assert town is None or town.is_valid
        def flags(z,lat=y):
            p = sh.Point(z,lat)
            return (int(border.contains(p)),int(town.contains(p)) if town is not None else '?',int(on_sheet(p,n)))
        original,east,west,mirror = [flags(z) for z in (x,x+6,x-6,-x)]
        assert (1,1,1) not in (west,mirror)
        decision = ('restored' if original==(1,1,1) else 'east candidate' if east==(1,1,1)
                    else 'sheet only' if original[2] else 'conflict')
        u = zone.get(code)
        assert bool(u)==(decision=='east candidate')
        if u:
            px,py = u['printed_lon'],u['printed_lat']
            u.update(published_lon=x,published_lat=y,bdmin_url=row[18],bdmin_material=row[12],
                     printed_checks=''.join(map(str,flags(px,py))),printed_at=located(sh.Point(px,py)))
            if u['pair_match']=='yes':
                assert u['printed_checks']=='111', (code,u)
                decision = 'reprojected'
                # Keep the original X/Y in source_fields_json and the first-pass boundary gap.
                row[1] = 'mapped'
                row[6:8] = px,py
                row[17] += ' · '+u['report']+'.pdf p. '+u['page']+' station '+u['station']+' · inferred ED50 / 31N'
                kw['locator'] = row[17]
                put(*args[:2],px,py,*args[4:],**kw,screen='UTM reconstruction · IGN '+mid[-5:]+' · sheet '+str(n))
                hits['ES'] += 1
            else:
                decision = 'UTM conflict'
                row[1] = 'held · '+decision
        elif decision=='restored':
            row[1] = 'mapped'
            put(*args,**kw,screen='IGN municipality '+mid[-5:]+' and IGME sheet '+str(n)+' · original point restored')
            hits['ES'] += 1
        elif code in receipts and receipts[code]['accepted_ine']:
            s = receipts[code]
            decision = 'survey match'
            px,py = (x,y) if s['action']=='retain coordinates' else (s['station_lon'],s['station_lat'])
            area = {'09':'BURGOS','47':'VALLADOLID','43':'TARRAGONA'}.get(s['accepted_ine'][:2],row[5])
            row[1],row[3],row[5] = 'mapped',s['municipality']+' · '+code[3:],area
            row[6:8] = px,py
            row[17] += ' · '+s['report']+'.pdf p. '+s['page']+' station '+s['station']
            kw['locator'] = row[17]
            put(code,'ES',px,py,'Spain',area,row[3],*args[7:],**kw,
                screen=s['action']+' · IGN '+s['accepted_ine']+' · '+s['linkage'])
            hits['ES'] += 1
        else:
            row[1] = 'held · '+decision
        def mask(values):
            return ''.join(map(str,values))
        audit.append(dict(site_id=code,decision=decision,province=a['Provincia'],town=a['Municipio'],
            substance=row[12],longitude=x,latitude=y,raw_at=located(sh.Point(x,y)),
            province_code=province,town_code=mid,town_name=name,sheet=n,
            sheet_features=' | '.join(str(fid)+' '+title for fid,title,_ in sheets[n]),
            original=mask(original),plus6=mask(east),minus6=mask(west),reverse_sign=mask(mirror),
            candidate_lon=round(x+6,8) if u else '',
            original_gap_deg=row[14],input=row[15],data_row=row[16],source_url=row[18]))
    assert Counter(t['decision'] for t in audit)=={'restored':2,'reprojected':47,'UTM conflict':2,'sheet only':17,'conflict':53,'survey match':14}
    survey86.export(audit,receipts,zone,cvc)
    with Path('../../Vugg-Spain-review.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=list(audit[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(audit)
    with Path('../../Vugg-Spain-UTM.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer = csv.DictWriter(fp,fieldnames=list(next(iter(zone.values()))),lineterminator='\n')
        writer.writeheader()
        writer.writerows(zone.values())
    return audit,zone,receipts,cards,cvc

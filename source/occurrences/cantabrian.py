"""Read Annex 1 in map order. Keep proximity out of identity decisions."""
import csv
import json
import math
from pathlib import Path
import re
import subprocess
import shapely as sh
import overlaps
from inventory_inputs import INPUTS

STATES={'EA':'Activa continua','EI':'Activa intermitente','EB':'Abandonada'}
LABELS=dict(s.split('=') for s in """Caliza=Limestone
Arenisca=Sandstone
Grava=Gravel
Arena silícea=Silica sand
Arcilla=Clay
Marga=Marl
Mármol=Marble
Marmol=Marble
Yeso=Gypsum
Ofita=Ophite
Arena=Sand
Basalto=Basalt
Barita=Barite
Dolomía=Dolomite
Turba=Peat
Fluorita=Fluorite
Óxido de hierro=Iron oxide
Halita=Halite
Calcita=Calcite
Conglomerado=Conglomerate
Grupo de las micas=Mica group
Caolín=Kaolin
Trípoli=Tripoli
Travertino=Travertine
Cuarzo=Quartz
Pizarra=Slate
Magnesita=Magnesite
Sales potásicas=Potash salts
Traquita=Trachyte
Asfalto=Asphalt""".splitlines())
PROV={'01':'Álava','09':'Burgos','20':'Guipúzcoa','26':'La Rioja','31':'Navarra','33':'Asturias',
      '34':'Palencia','39':'Cantabria','48':'Vizcaya'}

def parse(file):
    return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',file,'-']).decode().split('\f')

def register(cvc,results,pending,put,located,on_sheet,tr,save,norm,spellings):
    pages=parse('cvc.pdf')
    main=parse('cvc-main.pdf')
    stations=[]
    with Path('lead_notes.csv').open(encoding='utf8') as fp:
        notes=list(csv.DictReader(fp))
    assert len(notes)==len({n['site_id'] for n in notes})==15
    # Use all original BDMIN working points, including those withheld from the globe.
    pairs={}
    for key,row in results.items():
        a=json.loads(row[-1])
        e,n=tr.transform(a['X'],a['Y'],direction='INVERSE')
        if math.isfinite(e+n):pairs[key]=round(e),round(n)
    keys=list(pairs)
    tree=sh.STRtree([sh.Point(pairs[k]) for k in keys])
    for num,links in cvc['links'].items():
        assert num in pairs
    with open('../../Vugg-Cantabrian.csv',encoding='utf-8-sig') as f:
        for s in csv.DictReader(f):
            i=s['station']
            page=pages[int(s['page'])-1]
            line,=[l for l in page.splitlines() if re.match(r'\s*'+i+r'\s',l) and
                   s['easting'] in l and s['northing'] in l]
            raw=' '.join(line.split())
            pair=int(s['easting']),int(s['northing'])
            lon,lat=tr.transform(*pair,errcheck=True)
            pt=sh.Point(lon,lat)
            at=located(pt)
            town,_,ine=at.rpartition(' ')
            area=PROV.get(ine[:2],'')
            tail=norm(raw.split(s['northing'],1)[1][3:])
            prefix=any(len(u)>=3 and tail.startswith(u) for u in spellings(town))
            place=bool(area and ' | ' not in at and prefix and norm(area) in tail)
            sheet=on_sheet(pt,int(s['sheet']))
            idx=tree.query_nearest(sh.Point(pair),all_matches=True)
            nearest=sorted(keys[j] for j in idx)
            dist=math.dist(pairs[nearest[0]],pair)
            assert bool(s['bdmin_same_metres'])==(dist==0)
            material=s['material_line'].strip()
            if i=='619':
                assert 'Conglomerado/' in page and 'Arenisca' in page
                material='Conglomerado/ Arenisca'
            decision=('indication' if s['state']=='IN' else 'existing metres' if dist==0 else
                      'sheet conflict' if not sheet else 'check municipality' if not place else 'mapped')
            site='CVC-'+i
            s.update(site_id=site,decision=decision,source_line=raw,materials=material,longitude=round(lon,8),
                     latitude=round(lat,8),located_at=at,town_check=int(place),sheet_check=int(sheet),
                     nearest_working=' | '.join(nearest),distance_m=round(dist,1))
            stations.append(s)
            if decision!='mapped':continue
            goods=', '.join(LABELS[v.strip()] for v in material.split('/'))
            put(site,'CVC',s['longitude'],s['latitude'],'Spain',area,town+' · '+i,STATES[s['state']],
                goods,'','',s['url'],material,file='cvc.pdf',locator='IGME 2009 · Annex 1 · PDF p. '+s['page']+' · station '+i,
                dated='December 2009 survey',position='ED50 / 30N inferred · PENR2009 · IGN '+ine,
                cvcPoint=[*pair,s['sheet'],s['state'],s['nearest_working'],s['distance_m']])
    save('Vugg-CVC-workings.csv',stations)
    overlaps.register(stations,results,pairs,tree,keys,save,cvc,main,norm,spellings,STATES)
    reviews={}
    for note in notes:
        key=note['site_id']
        s=stations[int(note['station'])-1]
        lead=cvc['leads'][key]
        assert key in pending and lead['near_cvc']==s['station']==note['station']
        e,n=pairs[key]
        de,dn=int(s['easting'])-e,int(s['northing'])-n
        assert round(math.hypot(de,dn),1)==lead['near_cvc_m']
        body=main[int(note['main_page'])-1]
        line,=[l for l in body.splitlines() if s['easting'] in l and s['northing'] in l]
        a=json.loads(results[key][-1])
        nearby=sorted((round(math.dist(pairs[k],(int(s['easting']),int(s['northing']))),1),k)
                      for k in keys if k!=key and math.dist(pairs[k],(int(s['easting']),int(s['northing'])))<=500)
        review=dict(note,station_line=s['source_line'],report_line=' '.join(line.split()),
            report_url=INPUTS['cvc-main.pdf']+'#page='+note['main_page'],annex_url=s['url'],
            station_decision=s['decision'],station_at=s['located_at'],original_e=e,original_n=n,
            delta_e=de,delta_n=dn,distance_m=lead['near_cvc_m'],
            others_500m=' | '.join(k+' ('+str(d)+' m)' for d,k in nearby),
            town=a['Municipio'],substance=(a['Sustancia'] or '').strip(),state=a['Estado_Explotacion'],
            uses=(a['Usos'] or '').strip(),source_url=results[key][18],action='hold')
        reviews[key]=review
    cvc['reviews']=reviews
    save('Vugg-Spain-leads.csv',list(reviews.values()))

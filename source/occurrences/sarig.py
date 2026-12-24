"""South Australia, SARIG MinDep. One deposit number can have multiple WFS rows."""
from collections import Counter, defaultdict
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import shapely as sh
from pyproj import Transformer

TYPES = {'mines':('UG','Mine',2323),'quarry':('OQ','Quarry',2006),
         'pit_cut':('PC','Pit / cut',816),'diggings':('DG','Diggings',403)}
STATES = {'Abandoned','Active Mine','Seasonal','Rehabilitated','Care/ Maintenance','Ceased'}
RECORD = 'https://minerals.sarig.sa.gov.au/MineralDepositDetails.aspx?DEPOSIT_NO='
KEYS = ('mineral_deposit_no deposit_name deposit_commodities deposit_commodity_codes major_commodity_code '
        'status_type_value operation_type mindep_class_code discovery_year deposit_synonyms geological_province '
        'ore_lithology ore_strat_name host_lithology host_strat_name geochem_association '
        'db_production db_resource_reserve main_reference source_map_title svy_method_horiz horiz_accuracy '
        'zone easting northing longitude latitude').split()

def register(put,outline,table):
    audit, groups = [],defaultdict(list)
    tr = {n:Transformer.from_crs(7800+n,7844,always_xy=True) for n in (52,53,54)}
    for kind,(op,label,total) in TYPES.items():
        file = 'sarig-'+kind+'.json'
        page = json.loads(Path(file).read_bytes())
        assert int(ET.parse(file[:-4]+'xml').getroot().attrib['numberOfFeatures'])==total
        assert page['numberMatched']==page['numberReturned']==len(page['features'])==total
        assert page['crs']['properties']['name'].endswith('::4326')
        for j,f in enumerate(page['features'],1):
            a = f['properties']
            assert f['id'].startswith('all_'+kind+'.') and a['operation_type']==op
            x,y = f['geometry']['coordinates']
            assert max(abs(a['longitude']-x),abs(a['latitude']-y))<1e-7
            xx,yy = tr[a['zone']].transform(a['easting'],a['northing'])
            assert max(abs(x-xx),abs(y-yy))<2e-7
            gap = outline.distance(sh.Point(x,y))
            code = str(a['mineral_deposit_no'])
            site = 'SA-'+code
            status = a['status_type_value']
            state = ('excluded status' if status not in STATES else 'outside screen' if gap>0.05
                     else 'linked' if site in groups else 'mapped')
            audit.append(dict(site_id=site,decision=state,input=file,data_row=j,feature=f['id'],
                layer=label,map_lon=x,map_lat=y,gap_deg=round(gap,7),url=RECORD+code,
                **{k:' '.join(a[k].split()) if isinstance(a[k],str) else a[k] for k in KEYS}))
            groups[site].append(audit[-1])
    assert len(audit)==5548 and len(groups)==5532
    assert Counter(r['decision'] for r in audit)=={'mapped':5411,'linked':16,'outside screen':10,'excluded status':111}
    for site,group in groups.items():
        r = group[0]
        assert all(len({a[k] for a in group})==1 for k in (
            'map_lon','map_lat','deposit_name','layer','status_type_value','deposit_commodities','db_production'))
        if r['decision']!='mapped':continue
        def distinct(key):
            return ' | '.join(dict.fromkeys(a[key] for a in group if a[key]))
        # Retain each lithology/stratigraphy pairing in the register.
        locator = 'MinDep '+str(r['mineral_deposit_no'])+' · '+', '.join(a['feature'] for a in group)
        put(site,'SA',r['map_lon'],r['map_lat'],'Australia','South Australia',r['deposit_name'],
            r['status_type_value'],r['deposit_commodities'],'',r['layer'],r['url'],r['deposit_commodity_codes'],
            file=r['input'],locator=locator,dated='SARIG · 2026-12-24 UTC',aliases=r['deposit_synonyms'],
            saClass=r['mindep_class_code'],saMajor=distinct('major_commodity_code'),saProd=r['db_production'],
            saGrid=[r['zone'],r['easting'],r['northing']],saMap=r['source_map_title'],saSurvey=r['svy_method_horiz'],
            saOre=distinct('ore_lithology'),saHost=distinct('host_lithology'),saGeochem=distinct('geochem_association'),
            saDistrict=r['geological_province'],accuracy=r['horiz_accuracy'],references=r['main_reference'],
            saRows=len(group))
    table('Vugg-South-Australia.csv',audit)

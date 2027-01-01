"""Offline mine overlay. From this directory run python mines.py then node build.cjs."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, gzip, hashlib, io, json, sqlite3, struct, zipfile
import sys
sys.path.insert(0,'../deps')
import pyogrio, shapely as sh
import regional

out=Path('../..')
wu='open_database_mine_production.zip'
doi='https://doi.org/10.5281/zenodo.7369478'
mrds='https://mrdata.usgs.gov/mrds/'
sha=lambda name:hashlib.sha256(Path(name).read_bytes()).hexdigest()
assert sha('mrds.zip')=='31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
assert hashlib.md5(Path(wu).read_bytes()).hexdigest()=='b1a6e97a264b7ef02527ff1985450254'
reasons=Counter()
places=defaultdict(Counter)
rows,details,coords=[],{},[]
country_alias={'Domincan Republic':'Dominican Republic','Eswatini':'Swaziland','Republic of Korea':'Korea, South',
    'North Korea':'Korea, North','U.A.E.':'United Arab Emirates',"Côte d'Ivoire":"Cote D'Ivoire",'United States of America':'United States','Russian Federation':'Russia',
    'DR Congo':'Congo (Kinshasa)','Fiji Islands':'Fiji','Bahamas, the':'Bahamas, The',
    "Cote d'Ivoire":"Cote D'Ivoire"}
def read(z,f):
    return csv.DictReader(io.TextIOWrapper(z.open(f),encoding='utf-8-sig',newline=''))

# A generous angular buffer catches swapped signs and remote mismatches without
# pretending to validate historical boundaries or exact portal locations.
countries='../countries.zip'
meta,_,raw,attrs=pyogrio.raw.read('/vsizip/'+Path(countries).resolve().as_posix(),columns=['ADMIN','SOVEREIGNT'])
geo=dict(zip(meta['fields'],attrs))
labels=geo['ADMIN']
regions=dict(zip(labels,sh.from_wkb(raw)))
names={'Macao':['Macao S.A.R'],'Brunei Darussalam':['Brunei'],'Palestine, State of':['Palestine'],'Sao Tome and Principe':['São Tomé and Principe'],'Saint Helena, Ascension and Tristan da Cunha':['Saint Helena'],'United States':['United States of America','Puerto Rico','United States Virgin Islands','Guam','American Samoa','Northern Mariana Islands'],
    'Russia, Kazakhstan':['Russia','Kazakhstan'],'Korea, North':['North Korea'],'Korea, South':['South Korea'],
    'Congo (Kinshasa)':['Democratic Republic of the Congo'],'Congo (Brazzaville)':['Republic of the Congo'],
    'Macedonia':['North Macedonia'],'Czech Republic':['Czechia'],'Tanzania':['United Republic of Tanzania'],
    'Serbia':['Republic of Serbia'], "Cote D\'Ivoire":['Ivory Coast'],'Swaziland':['eSwatini'],
    'Burma':['Myanmar'],'Bahamas, The':['The Bahamas'],'Somalia':['Somalia','Somaliland']}
checks={}
held=[]
def plausible(country,pts):
    if not country:return True
    if country=='Mayotte':
        # This island is in the map-units layer but lacks an ADMIN row.
        import field_registers
        if country not in checks:checks[country]=[field_registers.regions()['YT']]
    if country not in checks:
        allowed=set(names.get(country,[country]))
        allowed.update(label for label,s in zip(labels,geo['SOVEREIGNT']) if s==country)
        polygons=[sh.buffer(sh.simplify(regions[label],0.01),0.5) for label in sorted(allowed)]
        for poly in polygons:sh.prepare(poly)
        checks[country]=polygons
    return all(any(sh.intersects_xy(poly,x,y) for poly in checks[country]) for x,y in pts)

def points(blob):
    # Frozen GeoPackage schema, EPSG:4326 little endian MultiPoint, XY envelope when nonempty.
    assert blob[:3]==b'GP\x00' and struct.unpack_from('<i',blob,4)[0]==4326
    offset=8 if blob[3]==17 else 40
    assert blob[3] in (3,17) and blob[offset:offset+5]==b'\x01\x04\x00\x00\x00'
    n=struct.unpack_from('<I',blob,offset+5)[0]
    assert len(blob)==offset+9+n*21
    pts=[]
    for i in range(n):
        j=offset+9+21*i
        assert blob[j:j+5]==b'\x01\x01\x00\x00\x00'
        pts.append(struct.unpack_from('<dd',blob,j+5))
    return pts

with zipfile.ZipFile(wu) as z:
    def table(k):return list(read(z,'data/'+k+'.csv'))
    db=sqlite3.connect(':memory:')
    db.deserialize(z.read('data/facilities.gpkg'))
    db.row_factory=sqlite3.Row
    fac=list(db.execute("select * from facilities order by facility_id"))
    db.close()
    materials={r['material_id']:r['material_name'] for r in table('material_ids')}
    refs={r['source_id']:[r['sources'],r['source_urls']] for r in table('source_ids')}
    mineral={r['id']:r for r in table('minerals')}
    annual=defaultdict(list)
    for src in ['coal','minerals','commodities']:
        for r in table(src):
            typ=r.get('type','Commodity')
            if typ not in ('Coal mined','Ore mined','NM mineral','Commodity'):continue
            if float(r['value_tonnes'] or 0)<=0:continue
            stream=''
            if r.get('id_minerals'):
                related=mineral[r['id_minerals']]
                assert all(related[k]==r[k] for k in ('facility_id','year','material'))
                stream=related['type']
            assert r['source_id'] in refs
            annual[r['facility_id']].append([int(r['year']),typ,materials.get(r['material'],''),materials.get(r.get('commodity'),''),r['value_tonnes'],r['source_id'],r['id'],r['reporting_period'],r['comment'],stream,r.get('id_minerals','')])

import gravel
fields='source id name country_as_published area longitude latitude mapped_points status_or_evidence method_or_equipment primary_commodity secondary_or_facility_products tertiary_nonrecoverable ore gangue first_production last_production source_url reference_or_source_id'.split()
with (out/'Vugg-mines.csv').open('w',encoding='utf-8-sig',newline='') as f, (out/'Vugg-mine-production.csv').open('w',encoding='utf-8-sig',newline='') as pf:
    w=csv.writer(f);w.writerow(fields+['regional_listed_commodities','significant','associated','alteration'])
    prod=csv.writer(pf)
    prod.writerow('facility_id name year stream material commodity tonnes source_id table row_id reporting_period comment related_stream minerals_id reference source_urls'.split())
    def add(src,code,name,country,area,pts,status,method,primary,secondary,tertiary,ore,gangue,start,end,url,ref,local=None):
        x,y=pts[0]
        alias=country_alias.get(country,country)
        if code in gravel.REJECT:
            assert src=='ASI' and country=='Japan'
            held.append([src,code,name,country,json.dumps(pts),url,'Locality conflict · '+gravel.REJECT[code]+' · Vugg-Gravel-positions.csv'])
            reasons['ASI locality conflict']+=1
            return False
        if code=='10062303':
            assert src=='USGS MRDS' and name=='Arawak Cement' and area=='Saint Lucy' and (x,y)==(-59.61988,13.12117)
            held.append([src,code,name,country,json.dumps(pts),url,'Saint Lucy label but point in Saint Michael. No reassignment to plant or nearby quarry. See Vugg-Landing-checks.csv'])
            reasons['MRDS parish conflict']+=1
            return False
        if code=='NEU-258':
            assert name=='Kumtor deposit' and (x,y)==(76.68,42.78)
            held.append([src,code,name,country,json.dumps(pts),url,'Locality conflict · 151 km outside Kumtor concession. See KTR-1 and Centerra Table 4.1.'])
            reasons['NEU locality conflict']+=1
            return False
        if code=='LAC-288':
            assert 'Jeffrey' in name and abs(x+75.97)<.01 and abs(y-47.87)<.01
            held.append([src,code,name,country,json.dumps(pts),url,'Locality conflict · Asbestos, Québec · compare MRDS 10230083 and https://www.mindat.org/loc-581.html · original position withheld'])
            reasons['LAC locality conflict']+=1
            return False
        if src=='PH':
            # A small number of these territories have no separate ADMIN.
            # Independently mapped landmarks may miss generalized islands.
            import phosphate
            n=int(code[3:])
            assert (x,y)==phosphate.LANDMARKS[n][:2] if n in phosphate.LANDMARKS else phosphate.inside(alias,x,y)
        elif src in ('PEL','PEH','PEU','PEJ','PEM','PEN'):
            assert code.startswith(src+'-') and len(pts)==1 and -83<x<-67 and -19<y<0
        elif src in ('COT','CEB'):
            assert code.startswith(src+'-') and len(pts)==1 and -82<x<-66 and -5<y<14
        elif src=='ANB':
            assert code.startswith('ANB-') and len(pts)==1 and -75<x<-28 and -35<y<6
        elif src in ('RMP','BAQ'):
            assert code.startswith(src+'-') and len(pts)==1 and 28<x<32 and -5<y<0
        elif src=='NMA':
            assert code.startswith('NMA-') and len(pts)==1 and 11<x<26 and -30<y<-16
        elif src=='ZBG':
            assert code.startswith('ZBG-') and len(pts)==1 and 16<x<33 and -35<y<-22
        elif src=='MCN':
            assert code.startswith(src+'-') and len(pts)==1 and -145<x<-51 and 41<y<84
        elif src in ('OAG','MTO'):
            assert code.startswith(src+'-') and len(pts)==1 and -96<x<-74 and 41<y<57
        elif src=='ITQ':
            assert code.startswith('ITQ-') and len(pts)==1 and 6<x<19 and 35<y<48
        elif src in ('TPQ','BPL'):
            assert code.startswith(src+'-') and len(pts)==1
            assert 9<x<13 and 42<y<45 if src=='TPQ' else 151<x<152 and -30<y<-29
        elif src in ('MCQ','HIL','OBG'):
            assert code.startswith(src+'-') and len(pts)==1
            assert (-14<x<-1 and 27<y<37) if src=='MCQ' else (34<x<36 and 29<y<32) if src=='HIL' else (8<x<9 and 5<y<6)
        elif src in ('HKM','CVS','HAR'):
            assert code.startswith(src+'-') and len(pts)==1
            assert (113<x<115 and 21<y<23) if src=='HKM' else (-26<x<-22 and 14<y<18) if src=='CVS' else (36<x<39 and 14<y<17)
        elif src in ('KQM','KQF','GHM'):
            assert code.startswith(src+'-') and len(pts)==1 and 73<x<80 and 7<y<14
        elif src in ('KYA','TSR'):
            assert code.startswith(src+'-') and len(pts)==1 and 45<x<90 and 35<y<56
        elif src in ('AIM','AIQ','SGA'):
            assert code.startswith(src+'-') and len(pts)==1 and -75<x<-52 and -56<y<-20
        elif src=='EMD':
            assert code.startswith('EMD-') and len(pts)==1 and -32<x<27 and 28<y<63
        elif src=='AEQ':
            assert code.startswith('AEQ-') and len(pts)==1 and 54<x<57 and 23<y<27
        elif src=='SYK':
            # National grid, coordinate fields and municipal polygon checked in suomi.py.
            assert code.startswith('SYK-') and len(pts)==1
        elif src=='RAK':
            # Municipality or Svalbard code and inside-polygon replay in agder.py.
            assert code.startswith('RAK-') and len(pts)==1
        elif src=='KNO':
            # Check the official municipality at native precision before display rounding.
            assert code.startswith('KNO-') and len(pts)==1
        elif src=='IGN':
            # Check overseas codes and local geometry in ign.features.
            assert code.startswith('IGN-') and len(pts)==1
        elif src in ('LMF','BAY','SAX','LBG','KRN','DMF','SWA','KRE','NZA','NZG','CNP','IPP','GIO','GCO','ZAC','ZAD','KML','GSJ','JGR','VGN','BEW','BEF','LTQ','LTP','MXN','MXD','MXB','XMI','XBA','XSA','XDR','MNF','MCA','BMA','MCL','KBA','KTG','KQS','ROM','SKG','SKP','HRE','SIR','SIQ','SIM','SIC','BTM','BTQ','WFM','IOR','TKS','TFA','CKI','BGP','NCM','NCQ','NCR','SMR','KTR','MSH','ARE','GMS','FKQ','ISP','NEA','GAZ','NPI','QRY','TTM','TLM','MUS','FOQ','WQC','AWM','AQP','DMQ','GTK','AXH','EGT','CX'):
            # Individual imports apply finer map-unit tests and labelled island checks.
            assert code.startswith(src+'-') and len(pts)==1
        elif src=='QIN':
            assert code.startswith('QIN-') and len(pts)==(2 if local.get('qin_points')else 1)
        elif src=='PAC':
            # pacific.register checks every reference against its own map unit.
            assert code.startswith('PAC-') and len(pts)==(2 if code=='PAC-6' else 1)
        elif src=='ISL':
            # islands.register independently checks the finer map units.
            assert code.startswith('ISL-') and len(pts)==1
        elif not plausible(alias,pts):
            held.append([src,code,name,country,json.dumps(pts),url,'Country check over 0.5 degrees'])
            reasons[(src if local else 'MRDS' if src=='USGS MRDS' else 'WU')+' country check']+=1
            details.pop(code,None)
            return False
        region=places[alias]
        region[src if local else status]+=1
        if local and local.get('history'):region['BC annual']+=1
        region['positions']+=len(pts)
        if not (primary or secondary):region['unlisted']+=1
        for a,b in pts:
            assert -180<=a<=180 and -90<=b<=90 and (a or b)
        if len(pts)>1:coords.extend([len(rows),a,b] for a,b in pts[1:])
        rows.append([x,y,name,alias,primary,secondary,status,code,method,area,ore,gangue,start,end,tertiary])
        extra=['','','','']
        if local:
            if src not in ('NODD','ON','QLD','PE','TAS','WLS','AFR','MEA','LAC','ASI','EUR','NEU','VIC','IEQ','PL'):extra[0],primary=primary,''
            for j,role in enumerate(('Significant','Associated','Alteration'),1):
                extra[j]=', '.join(s for field,s,pos in local.get('fields',[]) if field==role)
        w.writerow([src,code,name,country,area,x,y,len(pts),status,method,primary,secondary,tertiary,ore,gangue,start,end,url,ref,*extra])
        return True
    for a in fac:
        key=a['facility_id']
        if not key.endswith('.00') or 'Mine' not in a['facility_type'].split(', '):continue
        pts=points(a['geom'])
        if not annual[key]:
            reasons['WU no selected positive stream']+=1
            continue
        if not pts:
            reasons['WU no position']+=1
            continue
        history=sorted(annual[key],key=lambda v:(-v[0],v[1]=='Commodity',v[2],v[3]))
        status='Mined tonnes' if any(v[1] in ('Coal mined','Ore mined') for v in history) else 'Other annual data'
        assert a['source_id'] in refs
        details[key]=dict(history=history,points=pts,source=a['source_id'],kind=a['facility_type'],
                          aliases=a['facility_other_names'],note=a['comment'],country=a['country'])
        if not add('Jasansky et al.',key,a['facility_name'],a['country'],'',pts,status,a['facility_equipment'] or '',
            a['primary_commodity'] or '',a['commodities_products'] or '','','','',a['production_start'] or '',
            a['production_end'] or '',doi,a['source_id']):continue
        for v in history:
            src={'Coal mined':'coal','Commodity':'commodities'}.get(v[1],'minerals')
            prod.writerow([key,a['facility_name'],*v[:6],src+'.csv',*v[6:],*refs[v[5]]])
    accepted={}
    for code,local in regional.generate().items():
        minerals=', '.join(s for field,s,pos in local.get('fields',[]) if field=='Ore')
        positions = [(x,y) for x,y,_ in local['nsPoints']] if 'nsPoints' in local else [(local['lon'],local['lat'])]
        if local.get('qin_points'):positions=local['qin_points']
        if local.get('shore_points'):positions=local['shore_points']
        if local.get('skn_pair'):positions=local['skn_pair']
        if local.get('inea_pair'):positions=local['inea_pair']
        if local.get('pac'):positions=[(p['lon'],p['lat']) for p in local['pac']]
        if add(local['source'],code,local['name'],local['country'],local['area'],positions,
               local['status'],local['method'],local['primary'],local['secondary'],'',minerals,
               ', '.join(s for field,s,pos in local.get('fields',[]) if field=='Gangue'),'','',
               local['url'],local['locator'],local):accepted[code]=local
    regional.finish(accepted)
    with zipfile.ZipFile('mrds.zip') as z:
        for r in read(z,'mrds.csv'):
            if r['dev_stat'] not in ('Producer','Past Producer'):continue
            if r['oper_type'] in ('Processing Plant','Well','Geothermal'):
                reasons['MRDS plant, well or geothermal']+=1
                continue
            if r['prod_size']=='N':
                reasons['MRDS production conflict']+=1
                continue
            if not r['latitude'] or not r['longitude']:
                reasons['MRDS missing position']+=1
                continue
            assert r['url']==mrds+'show-mrds.php?dep_id='+r['dep_id']
            add('USGS MRDS',r['dep_id'],r['site_name'],r['country'],', '.join(filter(None,[r['county'],r['state']])),
                [(float(r['longitude']),float(r['latitude']))],r['dev_stat'],r['oper_type'],r['commod1'],r['commod2'],r['commod3'],
                r['ore'],r['gangue'],r['yfp_ba']+r['yr_fst_prd'] if r['yr_fst_prd'] else '',
                r['ylp_ba']+r['yr_lst_prd'] if r['yr_lst_prd'] else '',r['url'],r['ref'])
assert len(rows)==len(set(r[7] for r in rows))
assert all((r[7] in details)==(i<len(details)) for i,r in enumerate(rows))
counts=sum(places.values(),Counter())
assert len(rows)-len(details)-len(accepted)+sum(v for k,v in reasons.items() if k.startswith('MRDS'))==171702
assert len(details)+sum(v for k,v in reasons.items() if k.startswith('WU'))==1171
assert counts['positions']==len(rows)+len(coords)
assert any(r[2]=='Escondida' and r[3]=='Chile' and 'Copper' in r[5] for r in rows)
assert any(r[2]=='Tronoh Mine' and r[4]=='Tin' for r in rows)
with (out/'Vugg-mine-coverage.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('region_label MRDS_producer_at_entry MRDS_past_producer WU_annual_mined_tonnes WU_other_annual mapped_positions no_commodity BC NODD WA BC_with_annual_subset ON QLD PE TAS WLS AFR MEA LAC ASI EUR NEU VIC IEQ IAA IAP HAY MDQ CYD DDP GA PL ES QCQ QCN QCM FGE SGU BFC BRE SA NSM CAN CVC PTQ KUK GL LV CAF COD ICPE YTQ PH ISL NEA GAZ IGN SB PAC NSW AFG CHQ NPI QRY TTM TLM MUS FOQ WQC AWM AQP DMQ GTK AXH EGT CX DGGM GW SHQ INEA BKO CLQ SKN MSA KYQ BMQ ASQ SGB CLM PGI SLT BGP HEM NPM YGD YAU YAT YPM OAM GMA NGP NGM SWR SDR BHR HUP HUG NTG ATI ATQ SZU SZP ZAP PLY TPX FQC KNO RAK SYK AEQ EMD AIM AIQ SGA KYA TSR KQM KQF GHM HKM CVS HAR MCQ HIL OBG TPQ BPL ITQ BBQ JMQ JML JOQ FQY BHQ MAQ HAP PYC PEL PEH PEU PEJ PEM PEN COT CEB ANB RMP BAQ NMA ZBG MCN OAG MTO HBQ MOQ MVR BNC LVB LOM CKI TKS TFA CZB IOR CZU WFM NZQ BTM BTQ GIO GCO ZAC ZAD KML GSJ JGR VGN BEW BEF LTQ LTP MXN MXD MXB XMI XBA XSA XDR MNF MCA BMA MCL QIN KBA KTG KQS ROM SKG SKP HRE SIR SIQ SIM SIC'.split())
    for region,c in sorted(places.items()):
        w.writerow([region or 'Unspecified',*[c[k] for k in ('Producer','Past Producer','Mined tonnes','Other annual data','positions','unlisted','BC','NODD','WA','BC annual','ON','QLD','PE','TAS','WLS','AFR','MEA','LAC','ASI','EUR','NEU','VIC','IEQ','IAA','IAP','HAY','MDQ','CYD','DDP','GA','PL','ES','QCQ','QCN','QCM','FGE','SGU','BFC','BRE','SA','NSM','CAN','CVC','PTQ','KUK','GL','LV','CAF','COD','ICPE','YTQ','PH','ISL','NEA','GAZ','IGN','SB','PAC','NSW','AFG','CHQ','NPI','QRY','TTM','TLM','MUS','FOQ','WQC','AWM','AQP','DMQ','GTK','AXH','EGT','CX','DGGM','GW','SHQ','INEA','BKO','CLQ','SKN','MSA','KYQ','BMQ','ASQ','SGB','CLM','PGI','SLT','BGP','HEM','NPM','YGD','YAU','YAT','YPM','OAM','GMA','NGP','NGM','SWR','SDR','BHR','HUP','HUG','NTG','ATI','ATQ','SZU','SZP','ZAP','PLY','TPX','FQC','KNO','RAK','SYK','AEQ','EMD','AIM','AIQ','SGA','KYA','TSR','KQM','KQF','GHM','HKM','CVS','HAR','MCQ','HIL','OBG','TPQ','BPL','ITQ','BBQ','JMQ','JML','JOQ','FQY','BHQ','MAQ','HAP','PYC','PEL','PEH','PEU','PEJ','PEM','PEN','COT','CEB','ANB','RMP','BAQ','NMA','ZBG','MCN','OAG','MTO','HBQ','MOQ','MVR','BNC','LVB','LOM','CKI','TKS','TFA','CZB','IOR','CZU','WFM','NZQ','BTM','BTQ','GIO','GCO','ZAC','ZAD','KML','GSJ','JGR','VGN','BEW','BEF','LTQ','LTP','MXN','MXD','MXB','XMI','XBA','XSA','XDR','MNF','MCA','BMA','MCL','QIN','KBA','KTG','KQS','ROM','SKG','SKP','HRE','SIR','SIQ','SIM','SIC')]])
with (out/'Vugg-mine-review.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('source id name country points_lon_lat source_url reason'.split())
    w.writerows(held)
assert any(r[1]=='10400137' for r in held)
sources={name:sha(name) for name in ('mrds.zip',wu,countries,'regional.json',*regional.links)}
history=[v for d in details.values() for v in d['history']]
used={v[5] for v in history}|{d['source'] for d in details.values()}
import kukulbey
kuk_prose,kuk_panels=kukulbey.interpretation()
regional.mine_surveys.table('Vugg-Kukulbey-prose.csv',kuk_prose)
regional.mine_surveys.table('Vugg-Kukulbey-panels.csv',kuk_panels)
import yearbook, phosphate
phLinks=phosphate.crosswalk({r[7] for r in rows if r[7].isdigit()},regional.mine_surveys.table)
comparisons=yearbook.build(rows,regional.mine_surveys.table)
import ign
regional.french_studies["boundaries"]=ign.review(comparisons.pop("ignExceptions"),accepted,regional.mine_surveys.table)
import footprints, footprint_cases
foot=footprints.build(rows,coords,comparisons['world'],regional.mine_surveys.table)
import christmas
christmas.compare(rows,foot,regional.mine_surveys.table,regional.christmas_data)
footnotes=footprint_cases.context()
batu=footprint_cases.batu()
lakes=footprint_cases.lakes()
regional.mine_surveys.table('Vugg-footprint-studies.csv',footnotes)
regional.mine_surveys.table('Vugg-Batu-Hijau.csv',batu)
regional.mine_surveys.table('Vugg-Bukuka-lakes.csv',lakes)
import finland
finland.nearest(rows,regional.finnish,regional.mine_surveys.table)
import community_quarries
osm=community_quarries.build(regional.mine_surveys.table)
manifest=dict(source_sha256=sources,urls=[mrds,doi],records=len(rows),sites_with_annual_data=len(details),
              exclusions=reasons,counts=counts,annual_fields=Counter(v[1] for v in history),
              US=places['United States'],unknown=places[''],annual_countries=len(set(d['country'] for d in details.values())),
              years=[min(v[0] for v in history),max(v[0] for v in history)],annual_rows=len(history),
              export_sha256={p.name:sha(p) for mask in ['Vugg-Irish-*.csv','Vugg-Straits-quarries.csv','Vugg-Straits-features.csv','Vugg-Pyrenees-Andorra.csv','Vugg-Pyrenees-border.csv','Vugg-MinEx-*.csv','Vugg-Czech-offsets.csv','Vugg-Czech-grid.csv','Vugg-Czech-former.csv','Vugg-Czech-followup.csv','Vugg-Bytiz-table3.csv','Vugg-Bytiz-table4.csv','Vugg-Bytiz-table5.csv','Vugg-Bytiz-table6.csv','Vugg-Bytiz-archive.csv','Vugg-Bytiz-Raman.csv','Vugg-Bytiz-growth.csv','Vugg-Czech-deposits.csv','Vugg-Czech-observations.csv','Vugg-Trebic-inclusions.csv','Vugg-Trebic-evidence.csv','Vugg-Diego-Garcia.csv','Vugg-Island-workings.csv','Vugg-Sayan-*.csv','Vugg-Lombardy-*.csv','Vugg-Cocos-*.csv','Vugg-Gorno-*.csv','Vugg-Vysokogorskoe-*.csv','Vugg-Baltic-*.csv','Vugg-Littoral-*.csv','Vugg-mine*.csv','Vugg-BC-production.csv','Vugg-regional-*.csv','Vugg-Peru-production.csv','Vugg-facilities.csv','Vugg-Ireland.csv','Vugg-Australia.csv','Vugg-workings.csv','Vugg-workings-review.csv','Vugg-France.csv','Vugg-Sweden.csv','Vugg-Sweden-sources.csv','Vugg-Spain-review.csv','Vugg-Spain-surveys.csv','Vugg-Castilla-Leon.csv','Vugg-Cantabrian.csv','Vugg-Spain-leads.csv','Vugg-Ayala.csv','Vugg-Spain-overlaps.csv','Vugg-Kukulbey-mines.csv','Vugg-Bukuka-trace.csv','Vugg-Kukulbey.csv','Vugg-country-coverage.csv','Vugg-Greenland.csv','Vugg-Latvia.csv','Vugg-IPIS-sites.csv','Vugg-IPIS-visits.csv','Vugg-ICPE.csv','Vugg-Mayotte.csv','Vugg-islands.csv','Vugg-IGN-boundaries.csv','Vugg-IGN-Turbie.csv','Vugg-footprints.csv','Vugg-footprint-coverage.csv','Vugg-footprint-points.csv','Vugg-footprint-sources.csv','Vugg-footprint-studies.csv','Vugg-Bukuka-lakes.csv','Vugg-Batu-Hijau.csv','Vugg-NSW.csv','Vugg-NSW-commodities.csv','Vugg-Broken-Hill.csv','Vugg-Trinidad-notices.csv','Vugg-Timor-areas.csv','Vugg-St-Julien.csv','Vugg-Island-review.csv','Vugg-Faroes.geojson','Vugg-Faroes.csv','Vugg-Poland-extraction.csv','Vugg-Poland-fields.csv','Vugg-Carpathian-fluids.csv','Vugg-Carpathian-growth.csv','Vugg-Solotvyno.csv','Vugg-Chile-access.csv','Vugg-Chile-installations.csv','Vugg-Chile-fluids.csv','Vugg-Chile-growth.csv','Vugg-Chile-plots.csv','Vugg-Chile-pits.csv','Vugg-Brazil-stations.csv','Vugg-Brazil-inclusions.csv','Vugg-Brazil-growth.csv','Vugg-Shore-alignment.csv','Vugg-Shore-profiles.csv','Vugg-Shore-district.csv','Vugg-Shore-cores.csv','Vugg-Shore-controls.csv','Vugg-Shore-walls.csv','Vugg-Shore-sections.csv','Vugg-Shore-readings.csv','Vugg-Shore-means.csv','Vugg-Caribbean-sites.csv','Vugg-Caribbean-patches.csv','Vugg-Caribbean-shore.csv','Vugg-Caribbean-symbols.csv','Vugg-Caribbean-evidence.csv','Vugg-Caribbean-supply.csv','Vugg-Caribbean-populations.csv','Vugg-Caribbean-chemistry.csv','Vugg-Gulf-markers.csv','Vugg-Gulf-controls.csv','Vugg-Gulf-stations.csv','Vugg-Gulf-concessions.csv','Vugg-Gulf-evidence.csv','Vugg-Gulf-phases.csv','Vugg-Gulf-helium.csv','Vugg-Gulf-raman.csv','Vugg-Gulf-thermal.csv','Vugg-Atlantic-sites.csv','Vugg-Atlantic-heritage.csv','Vugg-Atlantic-records.csv','Vugg-Atlantic-inclusions.csv','Vugg-Atlantic-notes.csv','Vugg-Bissau-sites.csv','Vugg-Bissau-controls.csv','Vugg-Bissau-points.csv','Vugg-Bissau-comparison.csv','Vugg-Bissau-production.csv','Vugg-Bissau-totals.csv','Vugg-Bissau-output.csv','Vugg-Bissau-water.csv','Vugg-Bissau-notes.csv','Vugg-Bissau-growth.csv','Vugg-Christmas-identity.csv','Vugg-Christmas-sites.csv','Vugg-Christmas-tenures.csv','Vugg-Christmas-comparisons.csv','Vugg-Christmas-controls.csv','Vugg-Christmas-notes.csv','Vugg-Christmas-growth.csv','Vugg-Christmas-assay.csv','Vugg-Kukulbey-prose.csv','Vugg-Kukulbey-panels.csv','Vugg-Estonia-permits.csv','Vugg-Estonia-balances.csv','Vugg-Estonia-plans.csv','Vugg-Estonia-fluids.csv','Vugg-Estonia-growth.csv','Vugg-Estonia-extraction.csv','Vugg-Estonia-totals.csv','Vugg-Estonia-overlap.csv','Vugg-Finland-boundaries.csv','Vugg-Finland-mines.csv','Vugg-Finland-deposits.csv','Vugg-Finland-areas.csv','Vugg-Finland-leads.csv','Vugg-Finland-pampalo.csv','Vugg-Finland-groups.csv','Vugg-Finland-lapland.csv','Vugg-Finland-history.csv','Vugg-Finland-magnetite.csv','Vugg-Finland-nearby.csv','Vugg-Antilles-sites.csv','Vugg-Antilles-maps.csv','Vugg-Antilles-approvals.csv','Vugg-Antilles-leads.csv','Vugg-Antilles-samples.csv','Vugg-Antilles-groups.csv','Vugg-Antilles-gases.csv','Vugg-Antilles-chlorite.csv','Vugg-Antilles-history.csv','Vugg-Polar-sites.csv','Vugg-Polar-controls.csv','Vugg-Polar-pending.csv','Vugg-Polar-fluids.csv','Vugg-Polar-bins.csv','Vugg-Polar-growth.csv','Vugg-Aruba-marks.csv','Vugg-Aruba-controls.csv','Vugg-Aruba-survey.csv','Vugg-Aruba-lots.csv','Vugg-Aruba-shipments.csv','Vugg-Coal-samples.csv','Vugg-Coal-archive.csv','Vugg-Coal-Svalbard.csv','Vugg-Donbas-cells.csv','Vugg-Donbas-growth.csv','Vugg-Faroes-OSM.csv','Vugg-Faroes-sites.csv','Vugg-Faroes-depths.csv','Vugg-Faroes-tests.csv','Vugg-Faroes-growth.csv','Vugg-Lopra-fluids.csv','Vugg-Lopra-figure.csv','Vugg-Upolu.csv','Vugg-OSM-quarries.geojson','Vugg-OSM-extracts.csv','Vugg-OSM-review.csv','Vugg-Arctic.csv','Vugg-Arctic-history.csv','Vugg-Quarry-samples.csv','Vugg-Trepca.csv','Vugg-Trepca-growth.csv','Vugg-Swiss.csv','Vugg-Swiss-perimeters.csv','Vugg-Lengenbach.csv','Vugg-Afghanistan.csv','Vugg-Afghanistan-grid.csv','Afghanistan-grid.zip','Vugg-Nilaw.csv','Vugg-Kulam-Nilaw.csv','NSW-survey.zip','Vugg-Pacific-locations.csv','Vugg-Pacific-register.csv','Vugg-Tuvatu-inclusions.csv','Vugg-Tuvatu-stages.csv','Vugg-IGN.csv','Vugg-IGN-links.csv','Vugg-IGN-studies.csv','Vugg-IGN-Raman.csv','Vugg-IGN-thermal.csv','Vugg-IGN-bulk.csv','Vugg-NE-Asia.csv','Vugg-gazetteer.csv','Vugg-gazetteer-coverage.csv','Vugg-Wunugetushan.csv','Vugg-NE-Asia-studies.csv','Vugg-Manx-fluids.csv','Vugg-Manx-growth.csv','Vugg-phosphate.csv','Vugg-phosphate-studies.csv','Vugg-phosphate-links.csv','Vugg-Bukuka-catalogue.csv','Vugg-Latvia-areas.csv','Vugg-Yearbook.csv','Vugg-point-review.csv','Vugg-Ivigtut.csv','Vugg-Portugal.csv','Vugg-CVC-workings.csv','Vugg-Canada-900A.csv','Vugg-Nova-Scotia.csv','Vugg-Nova-openings.csv','Vugg-Spain-UTM.csv','Vugg-South-Australia.csv'] for p in out.glob(mask)})
Path('mine-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')
import field_registers, nea
import gsnsw
import steppe
tien=steppe.register()
steppe.export(tien)
# The full provenance stays in the local register. Expand shared BritPits labels only on selection.
for key,v in accepted.items():
    if v['source']=='BGP':
        accepted[key]=dict(source='BGP',bp=v['bp'])
import qmap
regional.nz_study['near']=qmap.compare(rows,regional.mine_surveys.table)
payload=dict(matapu=regional.matapu_study,nz=regional.nz_study,former=regional.former_study,czech=regional.czech_study,island36=regional.coast36,sayan=regional.sayan_study,gorno=regional.gorno_study,tin=regional.tin,baltic=regional.baltic,littoral=regional.shore_areas,hebron=regional.west_bank,askar=regional.askar,british=regional.british,coasts=regional.coasts,tien=tien,msha=regional.msha_data,areas=regional.area_studies,frontier=regional.frontier_data,poland=regional.poland_data,chile=regional.chile_data,brazil=regional.brazil_data,quarryField=regional.quarry_field,shore=regional.shore_data,caribbean=regional.caribbean_data,gulf=regional.gulf_data,atlantic=regional.atlantic,bissau=regional.bissau_data,christmas=regional.christmas_data,kukProse=kuk_prose,kukPanels=kuk_panels,estonia=regional.estonian,finland=regional.finnish,antilles=regional.antilles_studies,polar=regional.polar_studies,aruba=regional.aruba_studies,coal=regional.coal_studies,faroes=regional.faroe_studies,osm=osm,followup=regional.followup,alpine=regional.alpine,afghan=regional.afghan,brokenHill=gsnsw.broken_hill(),pacific=regional.pacific_reports,foot=foot,footnotes=footnotes,batu=batu,lakes=lakes,**comparisons,french=regional.french_studies,neaStudies=nea.studies(),wunu=nea.wunu(),phLinks=phLinks,phosphateStudies=phosphate.readings(),findingAids=field_registers.bukuka_aids(),kuk=kukulbey.fluids(),trace=kukulbey.trace(),cvc=regional.workings.cvc_rows,survey86=regional.workings.survey_rows,cyl=regional.workings.card_rows,
             openings=regional.mine_surveys.nova.openings,utm=regional.workings.zone_rows,spain=regional.workings.review_rows,rows=rows,details=details,regional=accepted,extra=coords,references={k:refs[k] for k in sorted(used)})
import czech
czech.augment(payload,regional.mine_surveys.table)
import qin
payload['qin']=qin.build(regional.mine_surveys.table)
import kalba
payload['kalba']=kalba.build(regional.mine_surveys.table)
import azzer
payload['azzer']=azzer.build(regional.mine_surveys.table)
import kafubu_studies
payload['kafubu']=kafubu_studies.build(regional.mine_surveys.table)
import erz_studies
payload['erz']=erz_studies.build(regional.mine_surveys.table)
import fjord_studies
payload['fjord']=fjord_studies.build(regional.mine_surveys.table)
import kachin_studies
payload['kachin']=kachin_studies.build(regional.mine_surveys.table)
import waikato_studies
payload['waikato']=waikato_studies.build(regional.mine_surveys.table,payload['rows'])
import baksan_studies
payload['baksan']=baksan_studies.build(regional.mine_surveys.table)
import taiga_studies
payload['taiga']=taiga_studies.build(regional.mine_surveys.table)
import forge_studies
payload['forge']=forge_studies.build(regional.mine_surveys.table)
import veld_studies
payload['veld']=veld_studies.build(regional.mine_surveys.table)
import turgai_studies
payload['turgai']=turgai_studies.build(regional.mine_surveys.table)
import sary_studies
payload['sary']=sary_studies.build(regional.mine_surveys.table)
import carpath_studies
payload['carpath']=carpath_studies.build(regional.mine_surveys.table)
import tatry_studies
payload['tatry']=tatry_studies.build(payload['pointChanges'],regional.mine_surveys.table)
import adria_studies
payload['adria']=adria_studies.build(payload['pointChanges'],regional.mine_surveys.table)
import sava_studies
payload['sava']=sava_studies.build(payload['pointChanges'],regional.mine_surveys.table)
import druk_studies
payload['druk']=druk_studies.build(payload['pointChanges'],regional.mine_surveys.table)
import anas
payload['anas']=anas.build(regional.mine_surveys.table)
import eruu
payload['eruu']=eruu.build(regional.mine_surveys.table)
import naito
payload['naito']=naito.build(regional.mine_surveys.table)
import gravel
payload['gravel']=gravel.build(regional.mine_surveys.table)
import namur
payload['namur']=namur.build(regional.mine_surveys.table)
import belgium
payload['belgium']=belgium.build(regional.mine_surveys.table)
import plata
payload['plata']=plata.build(regional.mine_surveys.table)
import cananea
payload['cananea']=cananea.build(regional.mine_surveys.table)
import maus,pilares
payload['maus']=maus.build(rows,coords,comparisons['world'],regional.mine_surveys.table)
payload['pilares']=pilares.build(regional.mine_surveys.table)
import nemunas
payload['nemunas']=nemunas.build(regional.mine_surveys.table)
import paro
payload['paro']=paro.build(regional.mine_surveys.table)
import cairn
payload['cairn']=cairn.pack()
data=json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
Path('mines.gz').write_bytes(gzip.compress(data,compresslevel=5,mtime=0))
print(json.dumps(manifest,indent=2),len(data),Path('mines.gz').stat().st_size)

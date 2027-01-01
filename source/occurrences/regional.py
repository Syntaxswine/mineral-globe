"""Compile regional source facts. Read BC with minfile.cjs first. No network used."""
import csv,json,hashlib,re
import mine_expansion,workings,mine_surveys
import tas_wales,facilities,victoria,ireland,ga_mines
from pathlib import Path
from collections import defaultdict,Counter
from urllib.parse import quote_plus
from datetime import datetime,timezone

out=Path('../..')
wa_url='https://services.slip.wa.gov.au/public/rest/services/SLIP_Public_Services/Industry_and_Mining/MapServer/0/query?where=site_type_%3D%27Mine%27%20AND%20site_stage%20IN%20%28%27Operating%27%2C%27Shut%27%2C%27Care%20and%20Maintenance%27%29&outFields=site_code,site_title,site_commo,site_type_,site_sub_t,site_stage,target_com,commodity,proj_code,proj_title,latitude,longitude,web_link,extract_da,confidenti,point_conf&returnGeometry=false&orderByFields=site_code&resultRecordCount=5000&f=json&resultOffset='
nodd='https://gtkdata.gtk.fi/arcgis/rest/services/Nodd/NordicMineralDepositAndMines_20260220/MapServer'
layers=[3,4,5,6,7,8,9,10,11,12,13,14,15,16,18,19,20,21,22,23,24,25,26,27,28,29,30,31,33,34,35,36,37]
bc_url='https://minfile.gov.bc.ca/publish/minfilepc.zip'
read=lambda f:json.loads(Path(f).read_bytes())
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
combine=lambda a:', '.join(str(x) for x in a if x)
symbols=dict(x.split('=') for x in 'Au=Gold Ag=Silver Cu=Copper Sn=Tin Zn=Zinc Pb=Lead Fe=Iron Co=Cobalt Ni=Nickel Mn=Manganese Cr=Chromium W=Tungsten Sb=Antimony Pt=Platinum Pd=Palladium Mo=Molybdenum Ti=Titanium Ta=Tantalum Zr=Zirconium Nb=Niobium Bi=Bismuth Li=Lithium U=Uranium V=Vanadium As=Arsenic Te=Tellurium Si=Silicon Mg=Magnesium Be=Beryllium P=Phosphorus Ba=Barium Al=Aluminum Hg=Mercury'.split())
def goods(text):
    return combine(symbols.get(t.strip(),t.strip()) for t in re.split(',|(?<=[a-z])-(?=[A-Z])',text or ''))
def bc_query(code):return 'https://minfile.gov.bc.ca/Summary.aspx?minfilno='+quote_plus(code)
links={'minfilepc.zip':bc_url,'minfile-bc.accdb':bc_url+'#MinFile-pc.accdb','bc-input.json':'minfile.cjs',
       'wa-count.json':wa_url.split('&outFields')[0]+'&returnCountOnly=true&f=json'}
records={}
def put(code,source,lon,lat,country,area,name,status,primary,secondary,method,url,raw,**other):
    assert code not in records and name and -180<lon<180 and -90<lat<90 and (lon or lat)
    records[code]=dict(source=source,lon=lon,lat=lat,country=country,area=area,name=name,status=status,
                       primary=primary,secondary=secondary,method=method,url=url,raw=raw,**other)
def prepare_bc():
    b=read('bc-input.json')
    def lookup(table,key,val):return {r[key]:r[val] for r in b[table]}
    def grouped(t):
        result=defaultdict(list)
        for row in sorted(b[t],key=lambda r:r.get('RANK') or 0):result[row['MINFILE_ID']].append(row)
        return result
    stat=lookup('R02','MINFILE_ID','STATUS_ID')
    status=lookup('E02','STATUS_ID','STATUS_D')
    commodity=lookup('E19','COMMOD_ID','COMMOD_D')
    precious=lookup('E19','COMMOD_ID','PRECIOUS_IND')
    group=lookup('E20A','MINCLA_ID','MINCLA_D')
    mineral=lookup('E20B','MINERL_ID','MINERL_D')
    dept=lookup('E30','DEPTYP_ID','DEPTYP_D')
    names,quantities,yields,comps,minerals,types=map(grouped,['R08','R18A','R18B','R19','R20','R30'])
    for site in b['E01']:
        mid=site['MINFILE_ID']
        if status[stat[mid]] not in ['Producer','Past Producer']:continue
        code=site['MINFILNO']
        assert site['N83_LATHEM']=='N' and site['N83_LONHEM']=='W'
        def dms(axis):return round(sum(site['N83_'+axis+t]/v for t,v in [('DEG',1),('MIN',60),('SEC',3600)]),6)
        fields=[[group[r['MINCLA_ID']],mineral[r['MINERL_ID']],str(r['R20_ID'])] for r in minerals[mid] if r['MINERL_ID'] and r['MINCLA_ID'] in (21,22,23)]
        material=[]
        for r in quantities[mid]:
            for t in ('MINED','MILLED'):
                if r[t] is not None:material.append([r['YEAR'],t.title(),'Material',r[t],'t','R18A',r['R18A_ID']])
        for r in yields[mid]:
            if r['QUANTITY'] is None:continue
            m=r['COMMOD_ID']
            assert precious[m] in ('Y','N')
            material.append([r['YEAR'],'Recovered',commodity[m],r['QUANTITY'],'g' if precious[m]=='Y' else 'kg','R18B',r['R18B_ID']])
        material.sort(key=lambda r:(-r[0],r[1]=='Recovered',r[1]=='Milled',r[2]))
        listed=combine(commodity[r['COMMOD_ID']] for r in comps[mid])
        labels=[r['NAME'] for r in names[mid]]
        method=combine(n for n,col in [('Underground','UGROUND'),('Open pit','OPENPIT')] if site[col].upper()=='X')
        put('BC-'+code,'BC',-dms('LON'),dms('LAT'),'Canada','British Columbia',labels[0],status[stat[mid]],listed,'',method,bc_query(code),listed,
            locator='MINFILE '+code+' · MINFILE_ID '+str(mid),fields=fields,history=material,aliases=combine(labels[1:]),
            deposit=combine(dept[r['DEPTYP_ID']] for r in types[mid]),accuracy=site['LOC_ACC'],file='minfile-bc.accdb',
            report='https://minfile.gov.bc.ca/report.aspx?f=PDF&minfilno='+quote_plus(code)+'&r=Production_Detail.rpt')
    boss=records['BC-093A  001']
    assert [1983,'Recovered','Molybdenum',51539,'kg'] in [v[:5]for v in boss['history']]
    assert ['Significant','Molybdenite','688851'] in boss['fields'] and ['Associated','Quartz','688857'] in boss['fields']
def prepare_nordic():
    for layer in layers:
        f='nodd-'+str(layer)+'.json'
        base=nodd+'/'+str(layer)+'/query?'
        links[f]=base+'where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json'
        response=read(f)
        assert not response.get('exceededTransferLimit')
        for item in response['features']:
            r=item['attributes']
            assert r['STATUS'] in ['Active mine','Closed mine','Historic']
            code=r['ID_NAT']
            fields=[]
            for col in ('ORE_MINERALS','ALTERATION_MINERALS'):
                for pos,s in enumerate((r[col] or '').split(','),1):
                    if s.strip():fields.append(['Ore' if col=='ORE_MINERALS' else 'Alteration',s.strip(),col+' #'+str(pos)])
            put('NODD-'+code,'NODD',r['LONGITUDE'],r['LATITUDE'],r['COUNTRY'],r['GEOLOGICAL_DISTRICT'] or '',r['NAME'],r['STATUS'],
                goods(r['MAIN_COMMODITIES']),goods(r['OTHER_COMMODITES']),r['MINING_METHOD'] or '',
                base+'objectIds='+str(r['OBJECTID'])+'&outFields=*&f=pjson',combine([r['MAIN_COMMODITIES'],r['OTHER_COMMODITES']]),
                locator='Layer '+str(layer)+' · OBJECTID '+str(r['OBJECTID'])+' · ID_NAT '+code,fields=fields,aliases=r['ALTERNATIVE_NAMES'],
                deposit=r['GENETIC_TYPE'],rocks=r['HOST_ROCKS'],mined=r['MINED_MT'],years=r['WHEN_MINED'],file=f)
def prepare_wa():
    seen=set()
    exclude=Counter()
    for start in range(0,read('wa-count.json')['count'],5000):
        f='wa-'+str(start)+'.json'
        links[f]=wa_url+str(start)
        for feature in read(f)['features']:
            r=feature['attributes']
            code=r['site_code']
            assert code not in seen and r['site_type_']=='Mine' and r['site_stage'] in ['Operating','Shut','Care and Maintenance']
            seen.add(code)
            assert r['point_conf']==r['confidenti']=='Public'
            sub=r['site_sub_t']
            if sub in ('Tailings storage facility','Costean/Trench','Heap leach pad','Pond','Stockpile','Dump (waste)','Dump (unspecified)'):
                exclude[sub]+=1
                continue
            if r['longitude']<111:
                assert 'Christmas Island' in r['site_title']
                exclude['Christmas Island outside WA']+=1
                continue
            assert r['web_link'].endswith('id='+code) and r['web_link'].startswith('https://minedex.dmirs.wa.gov.au/')
            put('WA-'+code,'WA',r['longitude'],r['latitude'],'Australia','Western Australia',r['site_title'],r['site_stage'],
                goods(r['site_commo']),'',sub,r['web_link'],r['site_commo'],locator='site_code '+code,file=f,
                project=combine([r['proj_code'],r['proj_title']]),target=r['target_com'],extract=datetime.fromtimestamp(r['extract_da']/1000,timezone.utc).date().isoformat())
    assert len(seen)==read('wa-count.json')['count']
    return exclude
def generate():
    prepare_bc();prepare_nordic();exclusions=prepare_wa()
    mine_expansion.register(put,links,goods)
    tas_wales.register(put,links)
    facilities.register(put,links)
    links['literature/machow25.pdf']='https://journals.pan.pl/Content/134914/e42%20Parafiniuk%20et%20al.pdf'
    put('PL-Machow','PL',21.64354,50.54108,'Poland','Tarnobrzeg','Machów Mine','Past Producer',
        'Sulfur','','Open pit','https://doi.org/10.24425/agp.2024.152664','Native sulphur',file='literature/machow25.pdf',
        locator='Parafiniuk et al. (2025) p. 2 · closed 1992',position='Approximate mine reference · https://www.mindat.org/loc-2569.html',
        dated='Closed 1992',references='Tables 1 and 2 concern celestine inclusions. No recovery of celestine inferred.')
    ga_mines.register(put,links)
    ireland.register(put,links)
    victoria.register(put,links)
    workings.register(put,links)
    mine_surveys.register(put)
    import field_registers, phosphate, islands, nea
    nea.register(put,mine_surveys.table)
    islands.register(put,mine_surveys.table)
    phosphate.register(put,mine_surveys.table)
    field_registers.register(put,mine_surveys.table,records)
    import island_licences
    island_licences.register(put,mine_surveys.table)
    import survey_gaps
    global followup
    followup=survey_gaps.register(put,mine_surveys.table)
    import swiss
    global alpine
    alpine=swiss.register(put,mine_surveys.table)
    import afghanistan
    global afghan
    afghan=afghanistan.register(put,mine_surveys.table)
    import gsnsw
    gsnsw.register(put,mine_surveys.table)
    import faroes
    global faroe_studies
    faroe_studies=faroes.build(put,mine_surveys.table)
    import forge
    forge.register(put,links,mine_surveys.table)
    import kafubu
    kafubu.register(put,links,mine_surveys.table)
    import erz
    erz.register(put,links,mine_surveys.table)
    import fjord
    fjord.register(put,links,mine_surveys.table)
    import kachin
    kachin.register(put,links,mine_surveys.table)
    import waikato
    waikato.register(put,links,mine_surveys.table)
    import baksan
    baksan.register(put,links,mine_surveys.table)
    import taiga
    taiga.register(put,links,mine_surveys.table)
    import veld
    veld.register(put,links,mine_surveys.table)
    import cananea
    cananea.register(put,links,mine_surveys.table)
    import plata
    plata.register(put,links,mine_surveys.table)
    import nemunas
    nemunas.register(put,links,mine_surveys.table)
    import belgium
    belgium.register(put,links,mine_surveys.table)
    import namur
    namur.register(put,links,mine_surveys.table)
    import gravel
    gravel.register(put,links,mine_surveys.table)
    import naito
    naito.register(put,links,mine_surveys.table)
    import eruu
    eruu.register(put,links,mine_surveys.table)
    import anas
    anas.register(put,links,mine_surveys.table)
    import paro
    paro.register(put,links,mine_surveys.table)
    import qin
    qin.register(put,links,mine_surveys.table)
    import kalba
    kalba.register(put,links,mine_surveys.table)
    import turgai
    turgai.register(put,links,mine_surveys.table)
    import sary
    sary.register(put,links,mine_surveys.table)
    import carpath
    carpath.register(put,links,mine_surveys.table)
    import tatry
    tatry.register(put,links,mine_surveys.table)
    import adria
    adria.register(put,links,mine_surveys.table)
    import sava
    sava.register(put,links,mine_surveys.table)
    import druk
    druk.register(put,links,mine_surveys.table)
    import matapu,qmap
    global matapu_study,nz_study
    matapu_study=matapu.register(put,links,mine_surveys.table)
    nz_study=qmap.register(put,links,mine_surveys.table)
    import island_histories, sayan, czech, bytiz
    global coast36, sayan_study, czech_study, former_study
    former_study=bytiz.register(put,links,mine_surveys.table)
    czech_study=czech.register(put,links,mine_surveys.table)
    coast36=island_histories.register(put,links,mine_surveys.table)
    sayan_study=sayan.register(mine_surveys.table)
    import lombardy, cocos, gorno
    global gorno_study
    lombardy.register(put,links,mine_surveys.table)
    cocos.register(put,links,mine_surveys.table)
    gorno_study=gorno.register(links,mine_surveys.table)
    import latvian_balance
    global baltic,tin
    import vysokogorskoe
    tin=vysokogorskoe.build(mine_surveys.table)
    baltic=latvian_balance.register(put,links,mine_surveys.table)
    import littoral
    global shore_areas
    shore_areas=littoral.register(put,links,mine_surveys.table)
    import brooketon
    brooketon.register(put,links)
    import hebron
    global west_bank
    links.update(hebron.FILES)
    west_bank=hebron.register(put,mine_surveys.table)
    import bahrain
    global askar
    links.update(bahrain.FILES)
    askar=bahrain.register(put,mine_surveys.table)
    import britpits
    global british
    links.update(britpits.URLS)
    british=britpits.register(put)
    import langdon
    langdon.register(put,links)
    import yukon
    yukon.register(put,links)
    import orphan
    orphan.register(put,links)
    import gemma
    gemma.register(put,links)
    import ngu
    ngu.register(put,links)
    import berg
    berg.register(put,links)
    import matra
    matra.register(put,links)
    import austrian
    austrian.register(put,links)
    import wit
    wit.register(put,links)
    import landing
    landing.register(put,links)
    import parana
    parana.register(put,links)
    import marble
    marble.register(put,links)
    import jetty
    jetty.register(put,links)
    import harbour
    harbour.register(put,links)
    import manto
    manto.register(put,links)
    import orebody
    orebody.register(put,links)
    import lavra
    lavra.register(put,links)
    import tarn
    tarn.register(put,links)
    import rutile
    rutile.register(put,links)
    import karoo
    karoo.register(put,links)
    import facet
    facet.register(put,links)
    import lode
    lode.register(put,links)
    import sud
    sud.register(put,links)
    import pine
    pine.register(put,links)
    import grove
    grove.register(put,links)
    import rift
    rift.register(put,links)
    import ghat
    ghat.register(put,links)
    import pamir
    pamir.register(put,links)
    import terrace
    terrace.register(put,links)
    import scarp
    scarp.register(put,links)
    import emirates
    emirates.register(put,links)
    import suomi
    suomi.register(put,links)
    import agder
    agder.register(put,links)
    import knipan
    knipan.register(put,links)
    import craie
    craie.register(put,links)
    import attica
    attica.register(put,links)
    import tanami
    tanami.register(put,links)
    import survey_coasts
    global coasts
    coasts=survey_coasts.register(put)
    import steppe
    steppe.place(put)
    import msha
    global msha_data
    msha_data=msha.build(put,mine_surveys.table)
    import area_surveys
    global area_studies
    area_studies=area_surveys.register(put,mine_surveys.table)
    import survey_frontiers
    global frontier_data
    frontier_data=survey_frontiers.register(put,mine_surveys.table)
    import poland
    global poland_data
    poland_data=poland.register(put,mine_surveys.table)
    import chile
    global chile_data
    chile_data=chile.register(put,mine_surveys.table)
    import brazil
    global brazil_data
    brazil_data=brazil.register(put,mine_surveys.table)
    import quarry_checks
    global quarry_field
    quarry_field=quarry_checks.register(put,mine_surveys.table)
    import island_field
    global shore_data
    shore_data=island_field.register(put,mine_surveys.table)
    import caribbean
    global caribbean_data
    caribbean_data=caribbean.register(put,mine_surveys.table)
    import gulf
    global gulf_data
    gulf_data=gulf.register(put,mine_surveys.table)
    import sthelena
    global atlantic
    atlantic=sthelena.register(put,mine_surveys.table)
    import bissau
    global bissau_data
    bissau_data=bissau.register(put,mine_surveys.table)
    import christmas
    global christmas_data
    christmas_data=christmas.register(put,mine_surveys.table)
    import estonia
    global estonian
    estonian=estonia.register(put,mine_surveys.table)
    import finland
    global finnish
    finnish=finland.register(put,mine_surveys.table)
    import antilles
    global antilles_studies
    antilles_studies=antilles.register(put,mine_surveys.table)
    import polar_quarries
    global polar_studies
    polar_studies=polar_quarries.register(put,mine_surveys.table)
    import aruba
    global aruba_studies
    aruba_studies=aruba.register(put,mine_surveys.table)
    import coal
    global coal_studies
    coal_studies=coal.register(put,mine_surveys.table)
    import pacific
    global pacific_reports
    pacific_reports=pacific.register(put,mine_surveys.table)
    import ign
    global french_studies
    french_studies=ign.register(put,mine_surveys.table,records)
    import arctic_sites
    arctic_sites.register(put,links)
    import pipe_sites
    pipe_sites.register(put,links)
    import tanzania_sites
    tanzania_sites.register(put,links)
    import minex
    minex.register(put,links,mine_surveys.table)
    import pyrenees
    pyrenees.register(put,links,mine_surveys.table)
    import singapore
    singapore.register(put,links,mine_surveys.table)
    import irish_apm
    irish_apm.register(put,links,mine_surveys.table,records)
    import pripyat
    pripyat.register(put,links)
    import cyprus
    cyprus.register(put,links)
    import moldova
    moldova.register(put,links)
    import armenia
    armenia.register(put,links)
    import reef_sites
    reef_sites.register(put,links)
    import lux_sites
    lux_sites.register(put,links)
    print(Counter(r['source'] for r in records.values()),exclusions)
    return records
def finish(accepted):
    assert Counter(r['source'] for r in accepted.values() if r['source'] in workings.COUNTS)==workings.COUNTS
    assert Counter(r['source'] for r in accepted.values() if r['source'] in mine_surveys.COUNTS)==mine_surveys.COUNTS
    ga_mines.export(out,accepted)
    facilities.export(out,records,accepted)
    mine_expansion.series_csv(out,accepted)
    with (out/'Vugg-BC-production.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow('site_id locator site_name year measure material value unit table row_id production_report'.split())
        for k,r in accepted.items():
            for v in r.get('history',[]):w.writerow([k,r['locator'],r['name'],*v,r['report']])
    with (out/'Vugg-regional-mines.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f)
        w.writerow('site_id source site_name region area longitude latitude status commodity_codes_or_names target_group_or_deposit project operating_years_as_published mined_Mt locator record_url input locality position_method accuracy_as_reported date_utc report_references'.split())
        for k,r in accepted.items():
            w.writerow([k,r['source'],r['name'],r['country'],r['area'],r['lon'],r['lat'],r['status'],r['raw'],r.get('target') or r.get('deposit'),r.get('project'),r.get('years'),r.get('mined'),r['locator'],r['url'],r['file'],*[r.get(k) for k in ('locality','position','accuracy','dated','references')]])
    with (out/'Vugg-regional-sources.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['file','sha256','bytes','input_or_query'])
        for name,url in links.items():w.writerow([name,sha(name),Path(name).stat().st_size,url])
    Path('regional.json').write_text(json.dumps(accepted,ensure_ascii=False,separators=(',',':')),encoding='utf8')

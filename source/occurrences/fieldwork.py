"""Study-level pins and the optional feldspar family map. Never edit the simulator definitions."""
from pathlib import Path
import json,gzip,csv,zipfile,io,re
from collections import defaultdict,Counter
from coverage import loc
import xml.etree.ElementTree as et

erebus='https://doi.org/10.1093/petrology/egs068'
pdf_url='https://www.whoi.edu/science/MCG/groundwater/pubs/PDF/Sims%20Ac.pdf'
pul_pdf='https://mdpi-res.com/d_attachment/minerals/minerals-14-00176/article_deploy/minerals-14-00176.pdf'
north='https://www.mindat.org/loc-440334.html'
papers={
 'Machow':('Machow25','Machów · former sulfur mine','Poland',21.64354,50.54108,'https://www.mindat.org/loc-2569.html',
   'Mine reference only. Mineralogy p. 2 and Text-figs. 13–14. MG-6, MG-7 and MG-8 are held apart from single-host chemistry. No strontianite assignment.',
   'strontianite celestine native_sulfur'),
 'Zingg25':('Zingg25','Zinggenstock · ZINGG 2','Switzerland',8+14.85/60,46+33/60,'https://doi.org/10.1186/s00015-025-00484-9',
   'Gnos et al. §3 and Fig. 1. Older cleft at 2740 m. Table 5 assemblages vary across six quartz populations. Table 3 elemental analyses are from Oberaar only.',
   'quartz epidote albite apatite titanite rutile siderite'),
 'Oberaar25':('Oberaar25','Oberaar · GRIM 3 + 4','Switzerland',8+13.87/60,46+32.31/60,'https://doi.org/10.1186/s00015-025-00484-9',
   'Gnos et al. §3 and Fig. 1. Younger cleft at 2240 m. Only quartz indexed. See Table 5 footnote on uncertainty in the assemblage.',
   'quartz'),
 'Gerstenegg':('Gerstenegg','Gerstenegg · Grimsel power station fissure','Switzerland',8.32349,46.57842,'https://www.mindat.org/loc-134532.html',
   'Approximate fissure reference only. ETH thesis pp. 27, 94 and 141–143. No elevation assigned due to inconsistent altitude descriptions. Distinguish the upper, central and lower parts.',
   'quartz fluorite feldspar calcite epidote albite titanite apatite'),
 'Savda':('min9060351','Savda quarries · Jalgaon','India',75.45,20+59/60,'https://doi.org/10.3390/min9060351',
   'Quarry complex per §1. Tables 2–3 locate the JAL series at Savda. Table 5 reports host groups. The assemblage varies across cavities.',
   'calcite chalcedony heulandite stilbite powellite apophyllite quartz'),
 'Nenthead':('PennineAlston','Nenthead · North Pennines','United Kingdom',-2.33196,54.78729,'https://ars.els-cdn.com/content/image/1-s2.0-S0169136818308989-mmc1.docx',
   'ESM 1 rows 19, 34, 41, 43, 50 only. Approximate centre of NY 787 436 (EPSG 27700 E378750 N543650 to WGS84). Grid cell, no shaft identification. Preserve AL96-19 case variants.',
   'fluorite quartz calcite sphalerite barite'),
 'Naica':('Naica07','Naica mine · Cave of Crystals study','Mexico',-105.50051,27.86694,'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10111567',
   'MRDS 10111567 mine reference only. DR7–9 and DR2 refer to cave gypsum (selenite). DR11 shows separate material near the cave at level 290. No assignment to mine water.',
   'selenite anhydrite'),
 'Corrida':('min11020144','Corrida · Chukotka (regional reference)','Russia',-175.9,66.3,'https://mdpi-res.com/d_attachment/minerals/minerals-11-00144/article_deploy/minerals-11-00144.pdf#page=2',
   'Approx. 145 km east of Egvekinot per p. 2, from https://www.geonames.org/4031742/egvekinot.html rounded to 0.1°. Inset axes on p. 3 appear transposed. Assemblage per §4.1 and §5. No surveyed position.',
   'quartz feldspar pyrite arsenopyrite sphalerite chalcopyrite native_gold acanthite galena native_silver naumannite clausthalite jarosite anglesite pyrargyrite'),
 'Taymet':('Taymet-Cu','Taymet · river headwaters reference','Russia',88.294,52.432,'https://ru.wikipedia.org/wiki/%D0%A2%D0%B0%D0%B9%D0%BC%D0%B5%D1%82',
   'Headwaters reference only. Lesnov et al. (2025), p. 79 locates the deposit on the Taymet–Pyzas divide. See p. 84 and Fig. 5 for textures. No mine coordinates or fragment match.',
   'native_copper quartz datolite calcite feldspar cuprite chrysocolla malachite'),
 'Shulu-S1':('min12040410','Shulu Sag · S1 core (approximate)','China',115.0,37.4,'https://mdpi-res.com/d_attachment/minerals/minerals-12-00410/article_deploy/minerals-12-00410.pdf#page=3',
   'Core reference estimated to 0.1° from the star and frame of Fig. 1a. No surveyed collar. §3.1 ¶1–2 and Fig. 3 describe the beds.',
   'halite anhydrite'),
 'Hadamengou':('min16010099','Hadamengou · Wulashan gold district','China',109.63611,40.75278,'https://www.mindat.org/loc-143886.html',
   'MED 143886 deposit reference only. §§2.2, 3.4 ¶1–5 and Figs. 3–4. No assignment to a particular vein position.',
   'quartz pyrite molybdenite chalcopyrite galena sphalerite native_gold calcite'),
 'Koka':('min9040201','Koka · Zara gold project','Eritrea',37.97111,16.49972,'https://www.mindat.org/loc-426047.html',
   'Koka project reference only. §3 ¶5 and Fig. 3 describe both stages. Table 2 samples lack surveyed positions.',
   'quartz pyrite chalcopyrite galena sphalerite native_gold'),
 'Blagodatnoye':('min11101090','Blagodatnoye · Yenisei Ridge','Russia',92.95,60.06,'https://www.mindat.org/loc-251607.html',
   'MED 251607 deposit reference only. §2 ¶4–6 distinguishes early, ore and post-ore assemblages. The drill positions remain unknown.',
   'quartz pyrite arsenopyrite native_gold galena sphalerite chalcopyrite fluorite'),
 'Ulug-Sair':('min12060712','Ulug-Sair · Aldan-Maadyr cluster','Russia',90.92,51.37,'https://mdpi-res.com/d_attachment/minerals/minerals-12-00712/article_deploy/minerals-12-00712.pdf#page=3',
   'Approximate from Fig. 1, Us symbol and map ticks. Covers multiple veins. §4.1, Figs. 3–7 and §4.2 ¶9.',
   'quartz pyrite galena chalcopyrite native_gold chalcocite hessite acanthite naumannite bornite hematite'),
 'Dobroe':('min13010011','Dobroe · Yenisei Ridge (regional estimate)','Russia',93,59,'https://www.mindat.org/loc-427185.html',
   'Whole-degree estimate only. Fig. 1 and §2 locate the deposit about 12 km west of Sovetsky. §2 ¶9–10, Figs. 2–3.',
   'quartz pyrite arsenopyrite chalcopyrite galena native_gold native_bismuth'),
 'Konduyak':('min15030278','Konduyak · Ayakhta cluster','Russia',94.08078,59.23514,'https://www.mindat.org/loc-453021.html',
   'Deposit reference only. Figs. 1–2 and §2 ¶4. Multiple drill and exploration samples.',
   'quartz pyrite arsenopyrite native_gold'),
 'Pervomaiskoe':('min9100572','Pervomaiskoe · Dzhida Mo stockwork','Russia',103.34444,50.31556,'https://www.mindat.org/loc-333441.html',
   'Estimated locality in Buryatia. Figs. 1–2 and 5–6, §5 and Table 3. High and low grades do not specify ages.',
   'quartz molybdenite fluorite pyrite chalcopyrite wulfenite beryl albite'),
 'Prokop':('min14010086','Krupka · Prokop Stock, Knötel','Czechia',13.86917,50.69556,'https://www.mindat.org/loc-33905.html',
   'Prokop adit reference only. §4.1 ¶2, Fig. 2 and Table 1. Excludes the Martin adit and other sample localities.',
   'quartz molybdenite cassiterite fluorite wolframite'),
 'Svetlinsk':('min10010037','Svetlinsk · South Urals','Russia',60.41667,54.28333,'https://www.mdpi.com/2075-163X/10/1/37',
   'Deposit coordinates in §1 ¶3 rounded to arcminutes. Stage interpretation in §2 ¶7–8 and Fig. 4.',
   'quartz pyrite scheelite native_gold'),
 'ZKN002':('min14020176','North Pulang · ZKN002 (section reference)','China',99.99,28.04889,north,
   'North Ore Section reference only · no surveyed collar. Xu et al. §§4–5, Figs. 2–4, Tables 1–2. Type a, b and c assemblages both vary and overlap.',
   'quartz calcite sphalerite galena chalcopyrite pyrite epidote'),
 'Pohled-W':('min14060610','Pohled quarry · tungsten vein','Czechia',15.66528,49.59694,'https://www.mindat.org/loc-189530.html',
   'Quarry reference only · §2.1 and Fig. 1. Vein mineralogy in §4.1.1–2 and §6.',
   'molybdenite wolframite scheelite quartz calcite arsenopyrite pyrite'),
 'Bytiz-19':('min12121539','Bytíz · mine 19 (town reference)','Czechia',14.07226,49.68190,'https://www.mistopisy.cz/pruvodce/obec/11283/bytiz/',
   'Town reference only · underground vein above level 20 of mine 19. §2 ¶7, §4.2 ¶1, §5.1 ¶1–2 and Fig. 26. No shaft coordinate assigned.',
   'quartz arsenopyrite siderite dolomite calcite'),
 'Erebus':('Sims-Erebus','Erebus crystal · Mount Erebus, Ross Island','Antarctica',167.17,-77.52972,'https://www.mindat.org/loc-27918.html',
   'Volcano reference only · Sims et al. pp. 238–240, Fig. 2. Anorthoclase is a Na–K feldspar in phonolitic magma. Melt inclusions are separate from aqueous inclusion chemistry.',
   'feldspar apatite magnetite')
}
import kukulbey
for _,key,study,box,bounds,name,*_ in kukulbey.sites:
    minerals={'Bukuka':'beryl molybdenite galena bismuthinite sphalerite chalcopyrite',
              'Belukha-East':'topaz molybdenite chalcopyrite bismuthinite sphalerite',
              'Antonovogora':''}[key]
    note='Redina et al. Fig. 1 box '+box+' centre, km scale. Deposit assemblages pp. 94, 96–97. No pit assignment.'
    if key!='Antonovogora':
        note+=' Includes broader sulfide assemblages from Ontoev (1964) pp. 136–137. Same specimen unresolved. '+kukulbey.url(kukulbey.on,3)
    papers[key]=(study,name+' · Kukulbey','Russia',*kukulbey.centre(bounds),kukulbey.url(kukulbey.red,4),
                 note,'quartz wolframite pyrite '+minerals)
papers['Ivigtut']=('Ivigtut99','Ivigtut · cryolite deposit','Greenland',-48.183333,61.2,
   'https://tidsskrift.dk/meddrgroenland_geosci/article/download/140693/185078#page=9',
   'Pauly & Bailey 1999, pp. 4, 8, 30. Granite intrusion reference only. No claim of a surveyed pit or sample point.',
   'quartz siderite fluorite topaz barite galena sphalerite chalcopyrite pyrite')
def register(sites,extra,raw,member,registry,write):
    records=[]
    for code,(study,name,country,x,y,where,locate,keys) in papers.items():
        url=erebus if code=='Erebus' else registry[study]['url']
        i=len(sites)+len(extra)
        extra.append([x,y,name,country,'Paper',code,url,locate,where])
        for k in keys.split():
            term=('Adularia' if code in ('Corrida','Gerstenegg') else 'K-feldspar' if code=='Taymet' else 'Anorthoclase') if k=='feldspar' else k.replace('_',' ').title()
            if code=='Naica' and k=='selenite':term='Gypsum · selenite habit'
            raw[i].append(member(k,term,'Published assemblage',code))
            records.append([code,name,country,x,y,where,k,term,locate,url,study])
    write('Vugg-study-localities.csv','record_id name country approx_lon approx_lat position_source mineral published_name locator citation study',records)
def feldspars(catalog,write):
    terms={v.lower() for v in ['Microcline','Orthoclase','Sanidine','Anorthoclase','Albite','Anorthite','Plagioclase','Oligoclase','Andesine','Labradorite','Bytownite','Adularia','K-feldspar','Potassium feldspar','Alkali feldspar','Amazonite','Perthite','Feldspar','Feldspars']}
    hits=[]
    existing={(catalog['sites'][i][4],catalog['sites'][i][5]) for i,_,_ in catalog['items']['feldspar']['sites']}
    def add(x,y,name,country,src,code,field,s,url):
        labels=list(dict.fromkeys(v.strip() for v in s.split(',') if v.strip().lower() in terms))
        if not labels or not loc(x,y) or (src,code) in existing:return
        existing.add((src,code))
        hits.append([*loc(x,y),name,country,src,code,field,', '.join(labels),url])
    with open('tbl_locality.csv',encoding='utf8') as f:
        meteorites={r[2]for r in (line.split('\t')for line in f)if r[4]=='1'}
    with open('MED_export.csv',encoding='utf8') as f:
        next(f)
        for line in f:
            code,_,leaf,url,_,place,gps,origin,_,_,_,reported=line.rstrip('\r\n').split('\t')
            if leaf!='1' or origin!='mindat' or code in meteorites or not reported:continue
            place=place.strip('"').replace('""','"')
            country=place.rsplit(', ',1)[-1]
            y,x=gps.split(',')
            add(x,y,place,'United States' if country=='USA' else country,'MED',code,'MED_minerals_at_loc',reported,url)
    with zipfile.ZipFile('mrds.zip') as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')):
            for role in ('ore','gangue'):
                add(r['longitude'],r['latitude'],r['site_name'],r['country'],'MRDS',r['dep_id'],role,r[role],r['url'])
    polar=[r for r in hits if r[3]=='Antarctica']
    assert any('Microcline' in r[7] and r[5]=='155834' for r in polar)
    write('Vugg-feldspar-family.csv','longitude latitude name country source record_id field named_feldspars record_url',hits)
    print('Added family map records',len(hits),'Antarctic MED',len(polar))
    print('Antarctic labels',Counter(t for r in polar for t in r[7].split(', ')))
    return [r[:8]for r in hits]

def pulang(obs,write,sha):
    # Expand only explicit first-column row spans. Reject accidental changes in row shapes.
    path='literature/min14020176.xml'
    root=et.parse(path).getroot()
    def table(n):
        t=root.find(".//table-wrap[@id='minerals-14-00176-t00"+str(n)+"']")
        end=1
        for j,row in enumerate(list(t.iter('tr'))[1:],2):
            cols=[' '.join(''.join(t.itertext()).split())for t in row]
            if j>end:
                kind=cols.pop(0)
                assert kind in 'abc' and len(kind)==1
                end=j+int(row[0].get('rowspan','1'))-1
            assert j<=end
            yield j,kind,cols
        assert j==end
    isotopes={c[0]:(j,t,c)for j,t,c in table(4)}
    readings={v['locator']:v for v in obs if v['source']=='min14020176'}
    audits=[];parsed={}
    for j,t,c in table(2):
        sample,host,phase,origin,n,ice,th,salinity=c
        locator=f'Table 2 · tr {j}'
        r=readings[locator]
        assert [host,phase,origin]==['Quartz','LV','Primary']
        assert [r['vugg_id'],r['sample'],r['classification'],r['Th_reported_C'],r['salinity_reported']]==['quartz',sample+' · LV','primary',th,salinity]
        assert r['observation']==f'n {n} · Tm ice °C {ice}'
        parent=sample.rsplit('-',1)[0]
        src,kind,values=isotopes[parent]
        assert kind==t and values[1]=='Quartz'
        _,_,oq,dh,temp,ow=values
        parsed[locator]=dict(sample=sample,vein=t,n=int(n),ice=ice,th=th,salinity=salinity,parent=parent,oxygen=oq,hydrogen=dh,water=ow,isotopeTh=temp,isotopeRow=src)
        audits.append(['resolved to hole and vein type','Paper','ZKN002','min14020176',locator,sample,t,host,phase,origin,n,ice,th,salinity,parent,src,oq,dh,temp,ow,
            'Parent-sample comparison only. Table 4 water oxygen is calculated. No individual depth, surveyed collar, FIA identity or solute recipe inferred.',
            '§4, Figs 2–4, §5 ¶1, §6.1, Tables 1, 2 and 4. Do not join to MED 142692 or USGS pCu 590 / 8063.',
            r['source_url'],north,pul_pdf,sha(path),sha('literature/pulang24.pdf')])
    assert len(parsed)==len(readings)==8 and sum(v['n'] for v in parsed.values())==65
    write('Vugg-growth-review.csv','status site_source record_id study locator sample vein_type host inclusion_type genetic_type analyses Tm_ice_C Th_C salinity_wt_pct_NaCl_eq parent_sample Table4_tr d18O_quartz_permil_VSMOW dD_water_permil_VSMOW isotope_Th_C calculated_d18O_water_permil_VSMOW limits evidence citation reference_position_url pdf_url xml_sha256 pdf_sha256',audits)
    return parsed

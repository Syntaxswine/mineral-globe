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
 'ZKN002':('min14020176','North Pulang · ZKN002 (section reference)','China',99.99,28.04889,north,
   'North Ore Section reference only · no surveyed collar. Xu et al. §§4–5, Figs. 2–4, Tables 1–2. Type a, b and c assemblages both vary and overlap.',
   'quartz calcite sphalerite galena chalcopyrite pyrite epidote'),
 'Pohled-W':('min14060610','Pohled quarry · tungsten vein','Czechia',15.66528,49.59694,'https://www.mindat.org/loc-189530.html',
   'Quarry reference only · §2.1 and Fig. 1. Vein mineralogy in §4.1.1–2 and §6.',
   'molybdenite wolframite scheelite quartz calcite arsenopyrite pyrite'),
 'Bytiz-19':('min12121539','Bytíz · mine 19 (town reference)','Czechia',14.07226,49.68190,'https://www.mistopisy.cz/pruvodce/obec/11283/bytiz/',
   'Town reference only · underground vein above level 20 of mine 19. §2 ¶7, §4.2 ¶1, §5.1 and Fig. 26. No shaft coordinate assigned.',
   'quartz arsenopyrite siderite dolomite calcite'),
 'Erebus':('Sims-Erebus','Erebus crystal · Mount Erebus, Ross Island','Antarctica',167.17,-77.52972,'https://www.mindat.org/loc-27918.html',
   'Volcano reference only · Sims et al. pp. 238–240, Fig. 2. Anorthoclase is a Na–K feldspar in phonolitic magma. Melt inclusions are separate from aqueous inclusion chemistry.',
   'feldspar apatite magnetite')
}
def register(sites,extra,raw,member,registry,write):
    records=[]
    for code,(study,name,country,x,y,where,locate,keys) in papers.items():
        url=erebus if code=='Erebus' else registry[study]['url']
        i=len(sites)+len(extra)
        extra.append([x,y,name,country,'Paper',code,url,locate,where])
        for k in keys.split():
            term='Anorthoclase' if k=='feldspar' else k.title()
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

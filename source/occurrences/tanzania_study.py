"""Tanzania review. Rebuild after mines.py from the public edition and retained documents."""
import csv, json, hashlib
from tanzania_sites import PLACE,D,P,MAP,SURVEY,ROOT,pdf,url,screen,areas
from mine_surveys import table

thesis=D/'geita.pdf'
def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def rows(keys,values):
    return [dict(zip(keys.split(),data,strict=True)) for data in values]
def sources():
    sources=[]
    for f,n in [
        (D/'tsip.pdf','Pure Earth for UNIDO · November 2018 · Appendix I pp. 19–27 and funding lists pp. 28–34'),
        (D/'adm2.json','geoBoundaries gbOpen Tanzania ADM2 metadata · CC BY 3.0 IGO'),
        (D/'districts.json','Tanzania National Bureau of Statistics and UN OCHA ROSA · 2021 districts via geoBoundaries · CC BY 3.0 IGO'),
        (D/'adm1.json','geoBoundaries ADM1 metadata · CC BY 4.0 · rejected check'),
        (D/'regions.json','Tanzania National Bureau of Statistics · 2019 regions via geoBoundaries · CC BY 4.0 · rejected check'),
        (SURVEY,'IPIS – International Peace Information Service vzw · 2019 report pp. 32–33'),
        (MAP,'IPIS – International Peace Information Service vzw · January 2019 map · Emily Doerner'),
        (D/'ip.html','IPIS data migration and attribution terms'),
        (D/'hdxshow.json','HDX · survey pointer, no rows used'),
        (D/'shape1.json','HDX · 2019 preview metadata, no rows used'),
        (thesis,'Van Ryt 2019 · JCU · 10.25903/5ef146396bcce · chapter 5'),
        (D/'jcu.html','James Cook University repository · item 63541')]:
        sources.append(dict(file=f.name,description=n,url=url(f),saved_utc=f.with_suffix(f.suffix+'.time').read_text(),
            bytes=f.stat().st_size,sha256=digest(f)))
    return sources

def geita():
    # The graph inscriptions in 5.4 are raster content. Retain both type labels.
    spectra=rows('panel inclusion plot caption CO2 N2 water note',[
        ('A','302-13A-04-03-06','1','1','1278 / 1382','','3623','Silicification. Caption allows pre- to syn-mineralisation.'),
        ('B','302-13A-09-01-13','1','2a','1277 / 1382','2323','','Stage unresolved. Caption assigns CO₂ melting at −57.1 °C.'),
        ('C','302-13A-09-01-01A','2b','2b','','','3614','Microfracture population. CaCl₂ remains inferred.'),
        ('D','302-13A-11-01-13','3b','3b','','','3439','Vein population. CaCl₂ remains inferred.')])
    for r in spectra:
        r.update(section='GHDD0302-13A',host='Quartz',method='Raman · WITec Alpha Access 300 · 532 nm',
            units='cm⁻¹',locator='Fig. 5.4'+r['panel']+' · p. 117',source=url(thesis)+'#page=130')
    stages=rows('order stage evidence types locator page',[
        (1,'Silicification','Fine hydrothermal quartz follows part of the original fabric in altered diorite.','1','Fig. 5.2 and sample description',127),
        (2,'Gold-bearing microfractures','Fractures cut silicified bands. Local merging and silica halos suggest overlapping processes.','2a, 2b','Fig. 5.2 and p. 116',128),
        (3,'Vein opening','Quartz veins cut most mineralised microfractures. Early equant quartz lines vein edges.','3a, 3b','pp. 118, 125, 127',131),
        (4,'Widening','Elongated quartz retains intragranular aqueous trails along repeated seals.','3b','pp. 118, 127',131),
        (5,'Healed fractures','Fine quartz accompanies irregular fractures cutting the vein. Inclusion evidence is sparse.','','p. 118',131)])
    for r in stages:r.update(section='GHDD0302-13A',source=url(thesis)+'#page='+str(r['page']))
    fluids=rows('type phase CO2_ratio_low CO2_ratio_high NaCl_eq_low NaCl_eq_high NaCl_fraction_low NaCl_fraction_high final_ice_low final_ice_high Th_low Th_high pages limit',[
        ('1','Carbonic',0.83,1,'','','','','','',6,31,'133–135','Table vs prose. N₂ fraction below 0.15 implies CO₂ fraction above 0.85.'),
        ('2a','Carbonic',0.88,1,'','','','','','',7.5,27,'135','Table vs prose. N₂ fraction below 0.1 implies CO₂ fraction above 0.9.'),
        ('2b','Aqueous','','',2.9,25.3,0.55,1,-24.6,-1.7,120,244,'135–136','Prose gives high-salinity NaCl mass fraction below 0.45.'),
        ('3a','Carbonic',0.90,1,'','','','','','',7.5,27,'138','Early vein quartz.'),
        ('3b','Aqueous','','',0,29.0,0.45,1,-30.5,0,110,280,'140','Prose gives high-salinity NaCl mass fraction below 0.45.')])
    for r in fluids:r.update(section='GHDD0302-13A',host='Quartz',method='Microthermometry · pp. 112–113',
        ratio='CO₂/(CO₂ + N₂)',salinity='wt% NaCl equivalent in Table 5.1',salt_fraction='NaCl/(NaCl + CaCl₂) by mass',
        temperature='°C · Th of specified phase',locator='Table 5.1, p. 121 and text at PDF pages indicated',source=url(thesis)+'#page=134')
    return dict(spectra=spectra,stages=stages,fluids=fluids)

def links():
    with (ROOT/'Vugg-Yearbook.csv').open(encoding='utf-8-sig',newline='')as fp:
        ids=[r for r in csv.DictReader(fp)if r['facility']in PLACE]
    with (ROOT/'Vugg-regional-mines.csv').open(encoding='utf-8-sig',newline='')as fp:
        older={r['site_id']:r for r in csv.DictReader(fp)if r['site_id']in PLACE.values()}
    out=[]
    for r in ids:
        assert r['site']==PLACE[r['facility']]
        q=older[r['site']]
        out.append(dict(entry=r['entry'],facility=r['facility'],name=r['name'],place=r['place'],product=r['commodity'],
            source=r['source'],line=r['record'],site=r['site'],earlier_name=q['site_name'],earlier_area=q['area'],
            earlier_commodity=q['commodity_codes_or_names'],earlier_locator=q['locator'],earlier_source=q['record_url']))
    return out

def build():
    data=dict(sites=screen(),areas=list(areas()),links=links(),sources=sources(),**geita())
    for k,values in data.items():
        table('Vugg-Tanzania-'+k+'.csv',values)
    packed={k:[list(v[0]),*[list(r.values())for r in v]] for k,v in data.items()}
    (ROOT/'Vugg-Tanzania.json').write_bytes((json.dumps(packed,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print({k:len(v) for k,v in data.items()})
if __name__=='__main__':build()

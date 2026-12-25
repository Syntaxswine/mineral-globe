"""Use Basse-Terre & Grande-Terre to fit the DEAL map. Reserve Marie-Galante for validation."""
import hashlib
import html
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import pyproj
import shapely as sh
from PIL import Image
from inventory_inputs import INPUTS

ROOT='literature/islands/'
def transform(a,b):
    return pyproj.Transformer.from_crs(a,b,always_xy=True).transform

def registration():
    with Image.open(ROOT+'gp2015.jpg') as im:
        assert im.size==(896,610)
        red,_,blue=np.asarray(im,dtype=float).transpose(2,0,1)
    score=np.clip((blue-red-25)/85,0,1)
    features=json.loads(Path(ROOT+'gp-communes.json').read_bytes())['features']
    regions={f['properties']['nom']:sh.transform(sh.geometry.shape(f['geometry']),transform(4326,32620),interleaved=False) for f in features}
    parts=sorted(sh.get_parts(sh.union_all(list(regions.values()))),key=lambda g:-g.area)

    def shore(part):
        c=part.exterior
        t=np.arange(0,c.length,400)
        def coords(i):
            return sh.get_coordinates(sh.line_interpolate_point(c,i%c.length))
        p=coords(t)
        d=coords(t+200)-coords(t-200)
        n=np.column_stack([-d[:,1],d[:,0]])
        n/=np.maximum(1,np.linalg.norm(n,axis=1)[:,None])
        n[sh.contains_xy(part,*(p+150*n).T)]*=-1
        return np.column_stack([p,n])

    home=np.array([650000,1800000])
    # Solve for translation and isotropic metres per pixel. Detect outward
    # transitions along normals. Ignore lines within the municipal mosaic.
    a=np.array([432.,232.,166.])
    def match(samples):
        p,n=np.split(samples,2,axis=1)
        v=(p-home)*[1,-1]
        n=n*[1,-1]
        z=a[:2]+v/a[2]
        shifts=np.arange(-12,13)
        x,y=np.rint(z[:,None]+n[:,None]*shifts[None,:,None]).astype(int).transpose(2,0,1)
        s=np.cumsum(score[y,x],axis=1)
        edge=(2*s[:,4:-4]-s[:,:-8]-s[:,8:])/4
        good=edge.max(1)>.65
        J=np.column_stack([n,-(v*n).sum(1)/a[2]**2])
        return J[good],shifts[4:-4][edge.argmax(1)[good]]+.5
    train=np.vstack([shore(p) for p in parts[:2]])
    for _ in range(14):
        J,e=match(train)
        w=(1+(e/3)**2)**(-.5)
        a+=np.linalg.lstsq(J*w[:,None],e*w,rcond=None)[0]
    test=shore(parts[2])
    _,error=match(test)
    p90=round(np.percentile(abs(error),90)*a[2])
    def at(u,v):
        return home+([u,v]-a[:2])*[1,-1]*a[2]
    return regions,at,(a,len(test),len(error),p90)

COUNTRY={'IM':'Isle of Man','GG':'Guernsey','JE':'Jersey','GP':'Guadeloupe'}

# Directory page numbers are PDF ordinals. One row per edition, including
# changes in the last digits. Numbers here are atlas references, never operator IDs.
DIRECTORY=[
 (1,'GG','St Sampson','Les Vardes Quarry','Diorite',58,61,'531660 5482640',''),
 (2,'JE','Gigoulandes','Granite Products Quarry · La Gigoulande','Granite',58,61,'560400 5453000',''),
 (3,'JE','St John','La Saline Quarry','Granite',0,61,'563055 5456000',''),
 (4,'JE','St John','Ronez Quarry · Les Houles','Gabbro, Diorite',59,61,'561700 5456780',''),
 (5,'JE','St Peter','Simon’s Sand and Gravel Pit','Sand',100,106,'570000 5450500',''),
 (6,'JE','St Helier','La Collette','Reclamation',141,150,'500000 5450000',''),
 (7,'IM','Peel','Poortown Quarry','Gabbro, Dolerite',59,61,'SC 271 832',''),
 (8,'IM','Foxdale','Stoney Mountain Quarry','Granite',59,61,'SC 291 771','SC 291 770'),
 (9,'IM','Ballasalla','Billown Lime Quarry','Limestone',80,82,'SC 267 702',''),
 (10,'IM','Castletown','Pooil Vaaish Quarry · Poyllvaaish','Limestone',80,82,'SC 246 672',''),
 (11,'IM','Ballaharra','Ballaharra Quarry','Glacial sand and gravel',118,103,'SC 264 824','SC 263 824'),
 (12,'IM','Jurby','Cronk-Y-Scotty Quarry · Ballagarraghyn','Blown sand',118,0,'NX 362 005',''),
 (13,'IM','Point of Ayre','Point of Ayre Quarry','Sand and gravel',118,0,'NX 460 043',''),
 (14,'IM','Point of Ayre','Point of Ayre Sand and Gravel Pit','Sand and gravel',0,123,'NX 464 033',''),
 (15,'IM','Sulby','Starch Mill Quarry','Slate',146,0,'SC 376 931',''),
 (16,'IM','Cringle','Cringle Quarry','Slate',146,154,'SC 247 753','SC 246 751'),
 (17,'IM','Colby','Earystane Quarry','Slate',146,155,'SC 235 728','SC 236 729'),
 (18,'IM','Foxdale','South Barrule Quarry','Slate',0,155,'SC 269 768','')]
BGS=[
 (19,'Laxey','Laxey Mine','Lead, Zinc','SC 432 856','Laxey','Galena and abundant sphalerite in quartz, calcite and dolomite. Mining ended in 1919. The account also describes later attempts to reopen and spoil reprocessing.'),
 (20,'Snaefell','Snaefell Mine','Lead, Zinc','SC 408 875','Laxey','Worked parallel vein with galena and sphalerite. Mining ended in 1898.'),
 (21,'Bradda Head','Bradda Head workings','Lead, Copper','SC 185 698','Bradda Head','Group anchor for coastal veins. Some were only trials. The account dates the end of mining here to 1883.'),
 (22,'Maughold','Maughold Head mines','Iron, Hematite','SC 486 924','Iron ore (hematite) veins','Group of workings. Output described jointly with Drynane.'),
 (23,'Maughold','Drynane Mine','Iron, Hematite','SC 493 910','Iron ore (hematite) veins','Output described jointly with the Maughold Head mines.'),
 (24,'Peel','Creg Malin freestone · south','Sandstone','SC 251 844','Building stone','First of two references for red freestone workings. The number of distinct operations is unknown.'),
 (25,'Peel','Creg Malin freestone · north','Sandstone','SC 254 855','Building stone','Second Creg Malin reference. Grid letters carried from the first reference.'),
 (26,'Dreemskerry','Dreemskerry workings','Quartz arenite','SC 476 911','Crushed rock aggregate and roadstone','Creg Agneash Formation, dominated by quartz arenite.'),
 (27,'Turkeyland','Turkeyland Quarry','Limestone','SC 295 689','Limestone','Agricultural lime and crushed stone. Hendry et al. give an adjacent grid square.'),
 (28,'Peel','Lhergydhoo workings','Sand and gravel','SC 267 850','Sand and gravel','Glacial deposits.'),
 (29,'Dhoon','Dhoon polishing powder workings','Fibrous material','SC 458 867','Asbestos','Early 19th century. The historical label is disputed. Tourmaline and actinolite are competing identifications.'),
 (30,'Foxdale','North-east Foxdale granite · vein','Quartz','SC 288 773','Quartz','Vein stone for ornamental use. No identification with the metalliferous workings or their inclusions.'),
 (31,'St Johns','Kerrowgarroo · north slope','Quartz','SC 294 806','Quartz','Vein stone for ornamental use.'),
 (32,'South Barrule','Cronk Fedjag · polishing earth','Silt','SC 245 753','Rottenstone','Small-scale preparation of polishing material. No permanent quarry established.')]
STUDY=[
 (33,'Cross Welkin Hill','Cross Welkin Hill Quarry','SC 246687'),
 (34,'Balladoole','Balladoole Quarry','SC 245682')]

def locate(grid):
    if grid.startswith(('SC','NX')):
        square=grid[:2]
        t=grid[2:].replace(' ','')
        assert len(t)==6
        e,n=t[:3],t[3:]
        return transform(27700,4326)(200050+100*int(e),{'SC':400050,'NX':500050}[square]+100*int(n))
    return transform(32630,4326)(*map(int,grid.split()))

def digest(t):
    return hashlib.sha256(t).hexdigest()

def register(put,table):
    from collections import defaultdict
    import field_registers
    land=field_registers.regions()
    docs={}
    evidence=[]
    groups=defaultdict(list)
    def add(num,cc,name,area,material,file,page,locator,raw,status,note,decision='plotted',xy=None,match='',priority=0):
        path=ROOT+file
        if path not in docs:
            b=Path(path).read_bytes()
            if file.endswith('.pdf'):
                doc=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',path,'-']).decode().split('\f')
            elif file.endswith('.html'):
                doc=[html.unescape(re.sub('<[^>]*>',' ',b.decode('utf8',errors='replace')))]
            else:doc=['']
            docs[path]=digest(b),[' '.join(t.split()) for t in doc]
        fp,doc=docs[path]
        block=doc[max(page-1,0)]
        for term in match or [raw]:
            assert term in block,(file,page,term)
        lon=lat=altx=alty=delta=''
        if decision=='plotted':
            lon,lat=(round(t,6) for t in (xy or locate(raw)))
            if cc in ('GG','JE'):
                altx,alty=(round(t,6) for t in transform(23030,4326)(*map(int,raw.split())))
                delta=round(pyproj.Geod(ellps='WGS84').inv(lon,lat,altx,alty)[2])
            assert land[cc].distance(sh.Point(lon,lat))<.009,(name,lon,lat)
        r=dict(record=num,site='ISL-'+str(num) if decision=='plotted' else '',code=cc,name=name,area=area,material=material,
               status=status,grid_or_pixel=raw,longitude=lon,latitude=lat,ed50_lon=altx,ed50_lat=alty,datum_shift_m=delta,
               decision=decision,display='no',note=note,locator=locator,file=path,pdf_page=page or '',
               url=INPUTS[path]+('#page='+str(page) if page else ''),sha256=fp,
               normalized_text_sha256=digest(block.encode()) if block else '')
        evidence.append(r)
        if r['site']:groups[num].append((priority,r))
    for num,cc,area,name,mat,p1,p2,pos,pos2 in DIRECTORY:
        for year,page,grid in [(2010,p1,pos),(2020,p2,pos2 or pos)]:
            if not page:continue
            note={4:'Jersey handbook grid [617 568] supports a UTM interpretation. The survey datum is unresolved.',
                  5:'The grid points east across the island from St Ouen’s Bay. No substitute location.',
                  6:'Reclamation listing. No evidence of primary extraction in this entry.',
                  11:'The 2020 directory lists glacial sand. Its separate recycled aggregate entry is excluded.',
                  12:'The 2001 memoir gives SC 362 005 near Jurby. Only the directory’s NX grid is used.',
                  13:'The 2020 pit is about 1.08 km away. Possible overlap, no identity assumed.',
                  14:'The 2010 quarry is about 1.08 km away. Possible overlap, no identity assumed.'}.get(num,'')
            add(num,cc,name,area,'Glacial sand' if num==11 and year==2020 else mat,'dmq'+str(year)[2:]+'.pdf',page,
                f'BGS directory {year} · PDF {page} · {area}',grid,'Listed · '+str(year),note,
                'held' if num in (5,6) else 'plotted',priority=year)
    for num,area,name,mat,grid,section,note in BGS:
        add(num,'IM',name,area,mat,'iom.html',0,'Chadwick et al. 2001 · '+section,grid,'Documented working · 2001 account',note,
            match=[grid if num!=25 else 'SC 251 844 and 254 855'])
    for num,grid,section in [(9,'SC 269 701','Limestone'),(9,'SC 269 101','Crushed rock aggregate and roadstone'),
                            (12,'SC 362 005','Sand and gravel'),(10,'SC 246 672','Building stone')]:
        _,cc,area,name,mat,*_=DIRECTORY[num-1]
        add(num,cc,name,area,mat,'iom.html',0,'Chadwick et al. 2001 · '+section,grid,'Memoir · 2001',
            'Conflicting memoir coordinates. Both are withheld.' if num==9 else
            'Square conflicts with Jurby and the directory.' if num==12 else 'Black marble is ornamental limestone.',
            'held' if num!=10 else 'plotted')
    for num,area,name,grid in STUDY+[(27,'Turkeyland','Turkeyland Quarry','SC 295690'),(10,'Poyllvaaish','Black Marble Quarry','SC 675247')]:
        add(num,'IM',name,area,'Limestone' if num==27 else '', 'man13.pdf',7,'Hendry et al. 2015 · p. 723',grid,
            'Working in study' if num==27 else 'Abandoned in study',
            {10:'Grid falls off island. A possible reversal is unverified. The BGS quarry is independently located and may be a different working.',
             34:'A separate lower foreshore deposit lies about 360 m from this grid reference. No link between quarry output and ore is inferred.',
             27:'Adjacent to the memoir position. Status is historical.'}.get(num,'No product specified in the sampling paragraph.'),
            'held' if num==10 else 'plotted',match=[grid[3:],'243679','lower foreshore at Balladoole'])
    handbook=Path(ROOT+'jersey89.html').read_text('utf8',errors='replace')
    assert 'UTM' in handbook and 'Ronez Quarry [617 568]' in handbook
    regions,at,(fit,attempts,hits,p90)=registration()
    assert hits>120 and p90<600
    mapname='gp2015.jpg'
    for num,place,mat,u,v,tonnes in [
        (35,'Deshaies','Massive rock',309,206,624722),(36,'Baillif','Pozzolan',340,409,23069),
        (37,'Gourbeyre','Pozzolan',359,434,590772),(38,'Marie-Galante','Calcareous tuff',637,492,26400)]:
        point=at(u,v)
        commune,=[k for k,g in regions.items() if g.contains(sh.Point(point))]
        assert regions[place if num!=38 else 'Grand-Bourg'].distance(sh.Point(point))<100
        note=f'One producer on the 2014 map · {tonnes:,} t. Estimated centre falls in {commune}. '
        if num==36:note+='Near the Baillif boundary. Map label retained without snapping. '
        if num==38:note+='The map flags regularisation in progress. '
        note+='The symbol is schematic. No assignment to a 2023 permit.'
        add(num,'GP',place+' · '+mat,place,mat,mapname,0,'DEAL · Oct 2015 map · '+place,f'{u},{v}',
            'Reported production · 2014',note,xy=transform(32620,4326)(*point),match=[''])
    for num,place,material,note in [(39,'Grande-Terre','Calcareous tuff','14 quarries including four under review. Overlapping symbols without individual names.'),
            (40,'La Désirade','Massive rock','One quarry under review, zero tonnes in 2014.'),
            (41,'Le Gosier','Marine aggregate','Zero tonnes in 2014. No permit ID printed.')]:
        add(num,'GP',place,place,material,mapname,0,'DEAL · Oct 2015 map · '+place,'','Map · 2014',note,'held')
    corners=np.array([[665000,1790000],[665000,1789700],[667200,1790080],[667200,1790380]])
    offset=round(np.linalg.norm(corners.mean(axis=0)-at(495,292)))
    add(42,'GP','Permis du Petit Havre','Offshore','Marine aggregate','gp14.pdf',1,'JORF · ERNL1411455A · vertices A–D',
        ' / '.join(' '.join(map(str,c)) for c in corners),'Permit extension · 27 June 2014',
        f'WGS84 UTM 20N. Headers say latitude and longitude. Reading metre columns as E/N places the centre {offset} m from the Le Gosier symbol. No identity assumed.',
        'held',match=['WGS 84','UTM zone 20',*[f'{z:,}'.replace(',',' ') for z in corners.flat]])
    for gid,area,mat,end in [
        (62,'Kervino','', '23/08/2019'),(138,'Plaisance','','09/09/2018'),(82,'Ducos','','29/06/2020'),
        (150,'Dupré','','04/11/2021'),(381,'Guéry','','15/12/2036'),(258,'Bouliqui','','01/06/2025'),
        (408,'Perrin','','22/11/2025'),(418,'Gampo','','31/12/2018'),(425,'Beausoleil','','25/07/2029'),
        (619,'Gallo','','03/08/2022'),(445,'Coton','Pozzolan','11/07/2026'),
        (76,'Rivière Sens','Pozzolan','11/06/2043'),(75,'Guyonneau','Massive rock','11/07/2041')]:
        add('GIDIC-'+str(gid),'GP',area,area,mat or 'Calcareous tuff','gp23.pdf',1,'DEAL · 15 Feb 2023 · GIDIC '+str(gid),'',
            'Printed term · '+end,'Permit list only. No grid or demonstrated match to 2014 production. '+(
                'Restoration indicated.' if gid in (138,418) else 'Marked unworked.' if gid==258 else ''),'held',
            match=[str(gid),area,end])
    fluids,growth=manx()
    table('Vugg-Manx-fluids.csv',fluids)
    table('Vugg-Manx-growth.csv',growth)
    for num,group in sorted(groups.items()):
        item=max(group,key=lambda x:x[0])[1]
        item['display']='yes'
        cc=item['code']
        sightings=[r for r in evidence if r['record']==num]
        position={'IM':'British National Grid · approximate 100 m cell centre. Group references can cover multiple workings.',
                  'GP':f'Schematic map symbol · {fit[2]:.1f} m/px. Marie-Galante coast check · {hits} of {attempts} edges, 90th percentile {p90} m. Symbol error may be larger.'}.get(cc,
                  f'Assumed UTM 30N WGS84 · unresolved datum. ED50 alternative moves the point {item["datum_shift_m"]} m.')
        put(item['site'],'ISL',item['longitude'],item['latitude'],COUNTRY[cc],item['area'],item['name'],
            item['status'],item['material'],'','',item['url'],item['material'],position=position,
            file=item['file'],locator=item['locator'],island=sightings,
            manx=[r for r in fluids+growth if r['context']==item['site']])
    table('Vugg-islands.csv',evidence)

def manx():
    # Table 1 bounds remain unpaired. PS means pseudosecondary.
    # First source is a manual transcription of the online text. No file hash
    # is claimed for that source. Supplementary narrative groups stay separate.
    shelton='https://www.researchgate.net/publication/226026016_Evolution_of_a_Carboniferous_carbonate-hosted_sphalerite_breccia_deposit_Isle_of_Man'
    hendry=INPUTS[ROOT+'man13.pdf']
    def source(key):
        if key:
            return dict(author='Hendry et al. 2015',doi='10.1111/sed.12160',
                url=hendry+'#page='+str(key),file_sha256=digest(Path(ROOT+'man13.pdf').read_bytes()))
        return dict(author='Shelton et al. 2011',doi='10.1007/s00126-011-0358-3',url=shelton,file_sha256='')
    b='Balladoole breccia · lower foreshore SC 243679'
    d='Balladoole Formation · outside breccia'
    h='Derbyhaven Formation'
    w='Bowland Shale veins'
    f='Foxdale · Manx Group veins'
    r='Bradda · Manx Group veins'
    # Context is only the card where a comparison is shown. It never assigns
    # a sample to the quarry or imports its grid reference into a chemistry row.
    fluids=[]
    def group(place,host,stage,timing,th,nt,ice,ni,sal,note='',kind='Table 1',page=0,gas=''):
        fluids.append(dict(id=f'MFI-{len(fluids)+1:02}',context={b:'ISL-34',d:'ISL-34',r:'ISL-21',f:'ISL-30'}.get(place,''),
            population=place,host=host,stage=stage,timing=timing,Th_C=th,n_Th=str(nt),Tm_ice_C=ice,n_ice=str(ni),
            wt_pct_NaCl_eq=sal,carbonic_phase=gas,qualification=note,locator=kind,
            method='Fluid inclusion microthermometry'+(' · Linkam THMSG 600' if not page else ' · synthesis'),
            **source(page)))
    ps='Pseudosecondary'
    mix='Primary and pseudosecondary'
    sec='Secondary'
    group(d,'Dolomite','Early',mix,'86–129',14,'−23.1 to −5.6',14,'8.6–23.3','0.4–1.0 km from breccia.')
    group(d,'Dolomite','Late','Primary','228–268',2,'−22.9',2,'23.2')
    group(h,'Dolomite','Early','Primary','101–111',4,'−5.3 to −4.3',2,'6.8–8.2')
    group(h,'Dolomite','Late','Primary','119–268',10,'−25.1 to −13.8',6,'17.6–24.2')
    group(w,'Ankerite','Vein',mix,'87–288',64,'−24.7 to −13.2',46,'17.0–24.0')
    group(w,'Ankerite','With sphalerite','Table 1 primary/PS pool','114–142',8,'−22.8 to −13.2',8,'16.1–23.2',
          'Possible overlap with the broader ankerite group. Do not sum.')
    group(w,'Calcite','Vein',mix,'95–315',17,'−19.7 to −5.4',6,'8.4–22.1')
    group(b,'Dolomite','I · clast','Primary','87–158',9,'−19.9 to −16.3',9,'19.7–22.3')
    group(b,'Quartz','I · pod',ps,'294–445',11,'−23.1 to −16.1',11,'19.5–23.3','Deformation may affect Th. Compare MFI-24.')
    group(b,'Quartz','I · pod with halite','Table 1 primary/PS pool','325–467',6,'','','36.1–46.0',
          'Halite dissolution at 270–389 °C. Four homogenize by salt dissolution and two by vapour loss. Compare MFI-25.')
    group(b,'Sphalerite','II · outer growth zones',ps,'115–230',3,'−13.0 to −11.2',3,'15.2–16.9')
    group(b,'Quartz','III · rim',ps,'92–169',19,'−22.6 to −9.3',19,'13.2–23.1')
    group(b,'Dolomite','IV · distal to quartz veins',mix,'90–109',6,'−15.8 to −7.9',6,'11.6–19.3')
    group(b,'Dolomite','IV · with quartz veins',mix,'148–292',8,'−21.0 to −14.0',6,'17.8–22.3')
    group(b,'Quartz','IV · vein',ps,'180–324',28,'−21.9 to −2.4',13,'3.9–22.8','Aggregate. Prose separates three lower-salinity inclusions from the main group.')
    group(r,'Quartz','Non-luminescent',ps,'243–355',11,'','','<4.3','Clathrate inference. Methane estimate applies to the carbonic phase.',
          gas='Tm CO₂ −57.4 to −56.5 °C · Th CO₂ 22.4–27.8 °C · inferred CH₄ <0.03 mol%')
    group(r,'Quartz','CL zoned · blue, brown, yellow','Table 1 primary/PS pool','71–132',17,'−20.8 to −3.8',17,'6.1–22.9')
    group(f,'Quartz','Non-luminescent',ps,'250–278',3,'','','<4.3','Clathrate inference. Methane estimate applies to the carbonic phase.',
          gas='Tm CO₂ −58.2 to −57.4 °C · Th CO₂ 21.5–22.0 °C · inferred CH₄ 0.03–0.05 mol%')
    group(f,'Quartz','Aqueous',ps,'257–318',3,'−3.8 to −0.4',3,'0.7–6.1')
    text='Fluid inclusion study · Balladoole breccia zone'
    group(b,'Quartz','I · replacement in clasts',sec,'244–266',5,'−15.0 to −9.0','','12.9–18.6','Table 1 clast quartz line lacks a quantified primary/PS result.',text)
    group(b,'Sphalerite','II · main secondary group',sec,'58–135',22,'−25.3 to −9.5','','13.4–24.2','22 of 24 secondary inclusions.',text)
    group(b,'Sphalerite','II · dilute secondary group',sec,'176–201',2,'−1.5',2,'2.5','The other two secondary inclusions.',text)
    group(b,'Quartz','III · rim',sec,'70–161',10,'−21.8 to −7.3','','11.6–21.7','Fractures continue across boundaries.',text)
    for tag,th,sal,compare in [('1a','318–445','20–23','MFI-09'),('1b · halite','271–467','36–46','MFI-10')]:
        group(b,'Quartz',tag,'Synthesis',th,'','','',sal,
              'Compare '+compare+'. Different published limits. Population selection unresolved. Do not count twice.',
              'p. 734 · Fluid inclusions · Fig. 14B discussion',18)
    group(b,'Quartz','IV',sec,'73–333',44,'−23.9 to −5.9','','9.1–23.7','',text)
    growth=[]
    def event(place,context,earlier,later,basis,locator,page=0):
        growth.append(dict(id=f'MGR-{len(growth)+1:02}',context=context,population=place,earlier=earlier,later=later,
                           basis=basis,locator=locator,**source(page)))
    def order(a,z,reason,loc):
        event(b,'ISL-34',a,z,reason,loc)
    order('II · sphalerite','III · quartz rim','Fracturing separated sphalerite from clasts. Quartz occupies the new gaps.','Stage III · Figs 8b,c and 9a,b')
    order('III · quartz rim','IV · dolomite veinlets','The authors describe the veinlets cutting previous growth stages.','Stage IV · crosscutting veinlets')
    order('IV · dolomite cement','IV · clear quartz','Quartz fills cavities in dolomite cement. Local relation within a single stage.','Stage IV · clear quartz')
    order('IV · dolomite','Hematite','Iron oxide fills pores between dolomite crystals.','Supergene alteration')
    order('II · sphalerite','Hematite','Iron oxide occurs on fractures in sphalerite.','Supergene alteration')
    event('Poyllvaaish','ISL-10','DOL 1 + 2','DOL 3 vein cement','Veins cut the older dolomites. The quarry identity is unresolved.','p. 732 · Fig. 10B caption',16)
    event('Strand Hall','','DOL 1','DOL 2','Overgrowth and partial replacement.','p. 732 · Fig. 10A caption',16)
    return fluids,growth

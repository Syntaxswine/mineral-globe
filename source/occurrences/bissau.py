"""Guinea-Bissau. Recover historical workings without treating deposits as excavations."""
import hashlib
from functools import lru_cache
from pathlib import Path
import subprocess

import pyogrio
from pyproj import Transformer
from shapely import Point, box, from_wkb, transform

from inventory_inputs import INPUTS

UN='gw-undp.pdf'
KP='gw-esia15.pdf'
FS='farim23.pdf'
SDEP='gw-sdep25.pdf'
V1='gw-intro15.pdf'
DIGESTS={SDEP:'ef6e728d3aeb9596',V1:'b1aecb3da62fe627',UN:'45444c651b594a15',KP:'3d9c9cba5bb7edf5',FS:'c5222a038c827e2d'}
to_grid=Transformer.from_crs(4326,32628,always_xy=True).transform
to_geo=Transformer.from_crs(32628,4326,always_xy=True).transform

def sha(b):
    return hashlib.sha256(b).hexdigest()

@lru_cache(None)
def read(name):
    digest=sha(Path(name).read_bytes())
    assert digest.startswith(DIGESTS[name])
    b=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',name,'-'],stderr=subprocess.DEVNULL)
    return digest,[' '.join(p.split()) for p in b.decode().split('\f')[:-1]]

def src(name,n,*anchors):
    digest,p=read(name)
    for a in anchors:assert a in p[n-1],(name,n,a)
    return dict(file=name,page=n,url=INPUTS[name]+'#page='+str(n),file_sha256=digest,
                text_sha256=sha(p[n-1].encode()))

# All name rows on the four lists, including negatives and unlocated positives.
# Reserve volume and January 1989 to June 1990 output are different measures.
LISTS={
 (25,'Sand'):('Aqueiram|Areia Branca|Bidel|Biombo|Bolama de Baixo|Bubaque|Bula|Cajeuol|Canchungo|Canjadude|Catão Joninque|Catió|Colonia de Baixo|Gabu|Galinhas|Juncuma|Malu Mandinga|Niquim|Oco|Porto de Areia|Prainha|Quinhamel|Sucujaque|Varela',
   '0 54 0 39 0 58 0 0 0 0 0 -1 0 0 53 34 0 0 0 41 42 40 0 0'),
 (26,'Clay'):('Bandim|Campossa|Candemode|Cangalem|Code|Codesane|Colufi|Geba|Jolo|Nema|Santa Helena',
   '0 23 0 0 0 0 0 0 0 24 21'),
 (29,'Dolerite'):('Bafata|Cancolim|Cobolóm|Dirsire|Finete|Jabicunda|Pajanhe|Quiliquili|Soares da Costa|Somec|Surir',
   '0 0 0 0 0 0 0 0 11 12 0'),
 (31,'Laterite'):("Antula|Bambadinca|Bono|Buno|Catió|Cemitério|Com|Contumo|Impernal|N’Hacra|Safim",
   '33 86 60 85 -2 61 66 62 64 65 63'),
}
# Mineral Resources Map 1990, 1:500,000. Poppler pdftoppm -scale-to 4000.
# Callout page, page bearing location, anchor in pixels, kind of anchor, note.
MARKS={
 11:(47,48,494,2368,'Finete 10 symbol','Soares da Costa. Extraction suspended while crushing continued. Both quarries share the deposit symbol.'),
 12:(47,48,494,2368,'Finete 10 symbol','Collas. The map reports a licence transfer to SOMEC. No date assigned to this change. The crushing facility on p. 34 is a separate location.'),
 21:(50,48,583,2388,'dashed symbol','Santa Helena supplies clay for ceramics.'),
 23:(47,48,853,2268,'number','Campossa and Nema supply clay. The numbered cluster near Bafatá is too tight for face locations.'),
 24:(47,48,816,2233,'number','Nema. Use the Bafatá cluster on the map. Several settlements share the name. Table 3 gives 50,000 m³ against 72,000 on the map.'),
 33:(47,47,3441,2724,'number','Antula. The map reports occasional local extraction.'),
 34:(48,48,1637,2036,'dashed symbol','Juncuma. Alluvial quartz sand. The map names Soares da Costa and reports output.'),
 39:(49,47,2895,3029,'shore symbol','Biombo. Table 2 says deposit. Map 39 labels a sand pit with sporadic extraction.'),
 40:(49,47,3069,2837,'number','Quinhamel. The map notes seasonal tidal inundation and extraction. Check the differing reserve figures before use.'),
 41:(49,47,3286,2866,'number','Porto de Areia. Artisanal sand extraction.'),
 42:(49,47,3186,3018,'number','Prainha. Beach sand, sporadic extraction.'),
 53:(49,49,3346,313,'island symbol','Galinhas. A marked area on the island, without a shoreline survey.'),
 54:(50,49,3643,113,'island symbol','Areia Branca. Table 2 says sand pit. Map 54 says deposit. Same 10,400 m³ estimate. Historical classification disputed.'),
 58:(49,49,3099,674,'island symbol','Bubaque. Table 2 says sand pit. The map labels a deposit but discusses limits on working. The numbered area is distinct from the island’s shell resource.'),
 59:(48,48,1882,2191,'number','Cabuca. Map 59 lists a sand and gravel pit for filter material. The text mentions a Corubal placer without a site name. Identity unproved.'),
 60:(49,47,3428,2803,'number','Bono. Local production reported. Keep separate from Buno.'),
 61:(49,47,3420,2761,'number','Cemitério. Local production reported.'),
 62:(49,47,3470,2758,'number','Contumo. Map describes an active quarry at compilation.'),
 63:(47,47,3348,2666,'number','Safim. Map describes irregular artisanal extraction.'),
 64:(47,47,3384,2625,'number','Impernal. The table lists a quarry. Map 64 describes a deposit. Extraction unresolved.'),
 65:(47,47,3621,2722,'dashed symbol','N’Hacra. Irregular artisanal production reported.'),
 66:(47,47,3479,2692,'dashed symbol','Com. Use the Bissau-area symbol. Other places share this name.'),
 85:(49,47,3482,2782,'number','Buno. Local production reported. The paired label Bono is a separate entry.'),
 86:(47,47,3404,2838,'number','Bambadinca-Balanta. Callout crosses the scan seam onto PDF 49. The 3,000 m³ estimate links the shortened table name. Do not move it to Bambadinca in Bafatá.'),
}
# Control intersections. No datum asserted for the graticule. Each quadrant
# is registered independently to avoid adding a presumed width at the seams.
GRID={
 47:([(2052,-16.5),(2830,-16),(3620,-15.5)],[(1799,12.5),(2610,12)]),
 48:([(362,-15),(1109,-14.5),(1846,-14)],[(1707,12.5),(2475,12)]),
 49:([(2160,-16.5),(2902,-16),(3638,-15.5)],[(237,11.5),(1005,11)]),
}
def fit(nodes):
    u=sum(x for x,_ in nodes)/len(nodes)
    v=sum(y for _,y in nodes)/len(nodes)
    b=sum((x-u)*(y-v) for x,y in nodes)/sum((x-u)**2 for x,_ in nodes)
    return lambda x:v+b*(x-u)

def historical():
    for (pg,material),(names,keys) in [*LISTS.items(),((26,'Gravel'),('Cabuca','59'))]:
        for idx,(name,k) in enumerate(zip(names.split('|'),map(int,keys.split()),strict=True),1):
            listed={25:'Table 2',26:'Table 3',29:'Table 4',31:'Laterite list'}[pg]
            verdict='Quarry' if pg in (29,31) else 'Sand pit' if pg==25 else 'Pit'
            if k in (0,39):verdict='Prospect' if name in ['Cangalem','Code','Cobolóm','Dirsire','Jabicunda'] else 'Deposit'
            if k==59:listed='§7 · regional lead';verdict='Unnamed placer'
            mapped=k in MARKS
            prefix='DGGM-'+str(k) if mapped else ''
            label=place=pixel_x=pixel_y=kind=x=y=''
            note='No extraction identified in the list.'
            action='Hold deposit or prospect'
            if k<0:
                note='Catió. No corresponding numbered position recovered on the scanned sheets. Keep the two commodities separate.'
                action='Hold location'
            if mapped:
                label,place,pixel_x,pixel_y,kind,note=MARKS[k]
                east,north=GRID[place]
                x,y=round(fit(east)(pixel_x),2),round(fit(north)(pixel_y),2)
                assert -16.5<x<-13.9 and 11.1<y<12.7
                action='Classifications differ' if k in (39,54,58,64) else 'Historic working'
                if k==59:action='Map evidence only'
            yield dict(site=prefix,name=name,commodity=material,table=listed,row=idx if k!=59 else '',
                listed=verdict,decision=action,number=k if mapped else '',caption=label,
                location_sheet=place,pixel_x=pixel_x,pixel_y=pixel_y,anchor=kind,lon=x,lat=y,note=note,
                caption_url=src(UN,label)['url'] if mapped else '',location_url=src(UN,place)['url'] if mapped else '',
                **src(UN,pg))

def controls():
    for page,(east,north) in GRID.items():
        for axis,nodes in [('longitude',east),('latitude',north)]:
            for pixel,value in nodes:
                yield dict(axis=axis,at=pixel,label=value,unit='px · long side 4000 · degrees',
                    fitted=round(fit(nodes)(pixel),6),**src(UN,page))
    for file,pg,scale,east,north in [
        (KP,105,'PDF points · page rotated 90° · metres',FAR_E,FAR_N),
        (SDEP,131,'px · long side 4200 · metres',SUR_E,SUR_N)]:
        for axis,nodes in [('easting',east),('northing',north)]:
            for pixel,value in nodes:
                yield dict(axis=axis,at=pixel,label=value,unit=scale,
                    fitted=round(fit(nodes)(pixel),3),**src(file,pg))

FAR_E=[(108,465000),(310.8,470000),(513.84,475000),(716.4,480000)]
FAR_N=[(394.8,1375000),(192.24,1380000)]
SUR_E=[(918,530000),(1572,535000)]
SUR_N=[(724,1280000),(1379,1275000)]

def positions():
    # Fig 11.1. Local rectangle path in the PDF content stream. Rotated 90°
    # clockwise, so raw y gives the east axis and raw x increases south.
    from pypdf import PdfReader
    page=PdfReader(KP).pages[104]
    assert page.rotation==90
    stream=b' '.join(page.get_contents().get_data().split())
    assert b'1 0 0 1 160.56 321.6 cm 0 0 m 6 0 -6 7.2 re S' in stream
    for y,_ in FAR_E:assert f'448.8 {y} cm 0 0 m -394.56 0 l'.encode() in stream
    for x,_ in FAR_N:assert f'{x} 28.08 cm 0 0 m 0 731.76 l'.encode() in stream
    e,n=fit(FAR_E),fit(FAR_N)
    pit=box(e(321.6),n(166.56),e(328.8),n(160.56))
    bounds=Transformer.from_crs(4326,6933,always_xy=True).transform_bounds(-15.31,12.45,-15.21,12.55)
    _,_,wkb,(ids,)=pyogrio.raw.read('tmp/footprints.shp',columns=['OBJECTID'],bbox=bounds)
    assert list(ids)==[57521]
    tw=transform(from_wkb(wkb[0]),Transformer.from_crs(6933,32628,always_xy=True).transform,interleaved=False)
    overlap=pit.intersection(tw).area
    assert tw.contains(pit.centroid) and .95<overlap/pit.area<1
    air=Point(*to_grid(-(15+16/60+14.49/3600),12+29/60+23.66/3600))
    # Fig 6-5. Read an interior point in the wider north part of the
    # narrow site outline. Avoid the overlapping water symbols at its south.
    quarry=Point(fit(SUR_E)(1311),fit(SUR_N)(1564))
    def rounded(p):return [round(z,2) for z in p]
    paths=dict(pit=[rounded(c) for c in pit.exterior.coords],tw=[rounded(c) for c in tw.exterior.coords])
    out=[]
    for tag,point,file,pg,label,anchor,description in [
      ('GW-F',pit.centroid,KP,105,'Fig. 11.1 · 1985 box cut','1985 BOX CUT','PDF x 163.56 y 325.20 · symbol centre'),
      ('GB 2',air,KP,33,'Table 7.7 · air station','Saliquenhe/Box Cut','12°29′23.66″ N, 15°16′14.49″ W · assumed WGS84'),
      ('GW-S',quarry,SDEP,131,'Fig. 6-5 · SDEP outline','Water Quality Sampling Points','x 1311 y 1564 · long side 4200 px · site reference only')]:
        x,y=point.coords[0]
        lon,lat=to_geo(x,y)
        out.append(dict(id=tag,locator=label,read_at=description,e_m=round(x,2),n_m=round(y,2),
            grid='WGS84 / UTM 28N',lon=round(lon,5),lat=round(lat,5),
            in_TW57521=tw.contains(point),in_symbol=pit.contains(point),**src(file,pg,anchor)))
    comp=dict(symbol_m2=round(pit.area,2),outline_m2=round(tw.area,2),intersection_m2=round(overlap,2),
        symbol_pct=round(100*overlap/pit.area,2),outline_pct=round(100*overlap/tw.area,2),
        separation_m=round(air.distance(pit.centroid),1),source='TW-57521 · original geometry · EPSG:6933 to 32628',
        **src(KP,105))
    return out,[comp],paths

def production():
    # Read the page image. OCR substitutes Batata for Bafata. No regional value
    # assigned to a quarry even when only one working is mapped for a product.
    data=[
        ('Sand','A','White','Bafata 415|Cacheu 1550|Gabu 2985|Oio 575'),
        ('Sand','B','Beach','Bijagos 120|Biombo 7785|Gabu 750|Tombali 884'),
        ('Sand','C','Road','Bafata 203|Biombo 1385|Bissau 815|Gabu 844|Oio 15'),
        ('Clay','D','Clay','Bafata 35105|Bissau 1340|Gabu 50'),
        ('Laterite','E','Aggregate','Bafata 2845|Biombo 1650|Bissau 21400|Cacheu 185|Gabu 3250|Oio 8581|Tombali 760'),
        ('Laterite','F','Block','Bafata 2655|Biombo 3365|Bissau 3350|Gabu 4775|Oio 3125'),
        ('Dolerite','G','Block','Bafata 51420'),('Dolerite','H','Aggregate','Bafata 24710')]
    printed=dict(Sand=18326,Clay=36495,Laterite=55941,Dolerite=76130)
    cells=[]
    for family,section,product,encoded in data:
        for item in encoded.split('|'):
            region,value=item.split()
            cells.append(dict(region=region,commodity=family,product=product,m3=int(value),
                period='1989-01 to 1990-06',scope='Regional estimate',locator='Table 6 · '+section,
                **src(UN,34,'Estimated','Production')))
    totals=[]
    for name,total in printed.items():
        counted=sum(r['m3'] for r in cells if r['commodity']==name)
        totals.append(dict(commodity=name,sum_m3=counted,printed_m3=total,delta_m3=counted-total,
            locator='Table 6 · total rows',**src(UN,34)))
    return cells,totals

def works():
    entries=[
        (11,'1989','Block',1075),(11,'1989','Crushed stone',1510),
        (11,'1990 H1', 'Block',380),(11,'1990 H1','Crushed stone',180),
        (12,'1986 through 1990 H1','Block',43616),(12,'1986 through 1990 H1','Crushed stone',58000),
        (23,'1988','Clay · annual rate',10000),(34,'1990 H1','Sand',200),(86,'1989 H2','Laterite',670)]
    return [dict(site='DGGM-'+str(k),period=t,product=p,m3=v,locator='Map no. '+str(k),
        **src(UN,49 if k==86 else MARKS[k][0])) for k,t,p,v in entries]

def chemistry():
    # Last three columns only. Other columns in Table 11.15 include groundwater.
    samples=['BC-SW-15-0'+str(i) for i in range(1,4)]
    rows=[]
    for name,unit,values in [
        ('Aluminium','µg/L','1,300 1,420 1,940'),('Antimony','µg/L','0.5 0.5 0.5'),
        ('Arsenic','µg/L','2.29 2.19 2.6'),('Barium','µg/L','4.5 3.8 5.2'),
        ('Boron','µg/L','50 50 50'),('Cadmium','µg/L','0.01 0.01 0.01'),
        ('Chromium','µg/L','2.3 2.6 4.5'),('Copper','µg/L','1.37 1.16 1.49'),
        ('Lead','µg/L','0.55 0.55 0.9'),('Magnesium','mg/L','1.69 1.63 1.83'),
        ('Manganese','µg/L','7.7 9.1 15'),('Mercury','µg/L','0.05 0.05 0.05'),
        ('Molybdenum','µg/L','1 1 1'),('Nickel','µg/L','1 1 1'),('Selenium','µg/L','0.12 0.11 0.11'),
        ('Sodium','mg/L','1.17 1.13 1.2'),('Uranium','µg/L','0.1 0.1 0.17'),('Zinc','µg/L','5 5 5'),
        ('Conductivity','µS/cm','37.5 37.1 37.1'),('pH (laboratory)','pH units','7.4 7.46 7.28'),
        ('Hardness as CaCO3','mg CaCO₃/L','14 13.4 14.7')]:
        metal=len(rows)<54
        pg=111 if metal else 136
        flag={'Mercury':'Non-detect at method limit · §11.1.3'}.get(
            name,'Printed value · other limits unknown' if metal else 'Printed value')
        for j,(sample,val) in enumerate(zip(samples,values.split(),strict=True)):
            rows.append(dict(site='GW-F',medium='Trial pit surface water · July 2015 shoreline grab',
                sample=sample,column=j+1,field=name,printed=val,unit=unit,qualification=flag,
                locator='Table 11.4' if metal else 'Table 11.15',repeat_unit=unit if metal else '',
                repeat_url=src(KP,136,sample,values)['url'] if metal else '',**src(KP,pg,sample,values)))
    return rows

def readings():
    # Companion observations are ordered within their own evidence streams.
    # The phosphate body and the test cut have different spatial support.
    for k,n,loc,scope,anchor,note in [
        (UN,15,'p. 8 · inventory','Archive','85 minerals','The inventory covers 12 groups and includes occurrences and prospects. This review screens four lists of construction materials and a gravel pit.'),
        (UN,46,'Annex IV · items 3, 5','Archive','Mineral Inventory','Next lead. Locate the 45-page inventory and five maps for the original coordinates. This copy includes the overview map.'),
        (UN,24,'p. 17 · sand','Archive','8 active','The narrative gives eight active pits. Eight table rows are labelled sand pit, but that does not identify eight active pits on the map.'),
        (UN,30,'p. 23 · Finete','Archive','operating mine','The text describes a single operating mine at Finete. Map 10 distinguishes two quarries and a pause in extraction at one of them.'),
        (UN,41,'p. 34 · aggregate','Archive','Volta de Bissau','A SOMEC crushing plant is mentioned at Volta de Bissau. A processing location cannot locate the extraction face.'),
        (UN,49,'Map · continuation of 86','Archive','670','The top left block continues the Bambadinca-Balanta caption from PDF 47. Its heading is truncated here.'),
        (KP,104,'p. 89 · trial excavation','Farim','trial mining excavation','The authors describe an existing mid-1980s trial excavation roughly 150 × 175 m, reportedly up to 16 m deep. They suggest runoff and shallow groundwater both contributed.'),
        (KP,106,'Fig. 11.2 · North Pit area','Farim','Photo of Box Cut','A photograph shows water at the old excavation. Its presence today and its present depth are unknown.'),
        (FS,79,'§6.1 · p. 50','Farim','excavating a box','The later history credits GB Phosphate Mining with a cut after the 2006 rights grant. A reopening, different excavation or dating error could explain this.'),
        (FS,91,'§9 · p. 62','Farim','non-drilling','This section denies documented non-drilling exploration. Compare the site visit on p. 35 and the §6.1 history.'),
        (FS,117,'Table 12-2 · p. 88','Farim','Zone 29N','The collar narrative says zone 29N. The 2015 water map explicitly labels zone 28N. No collar has been moved.'),
        (KP,110,'§11.1.3 · p. 95','Water','non-detect','Three rainy-season shoreline grabs. Prose says dissolved metals. Both table headings identify total metals for pit water. Mercury entries are non-detects displayed at the method limit.'),
        (KP,136,'Table 11.15 · p. 121','Water','TRIAL MINING','The rightmost three columns repeat the metals and add pH, conductivity and hardness. Blank salinity cells stay unknown. Well data and predictions are separate.'),
        (FS,88,'§7.4.3 · p. 59','Farim geology','phosphatized shell','Shell and bone were phosphatized in the FPA unit. No specimen is assigned to the trial cut.'),
        (FS,90,'§8 · p. 61','Farim geology','destroying the carbonates','The authors interpret shallow-water reworking and loss of carbonate cement as part of enrichment. Crandallite at the top need not be the last mineral to form.'),
        (FS,97,'p. 68 · core petrography','Farim geology','coatings of phosphate grains','Sulfide coatings require a pre-existing grain. Pyrite and marcasite are described jointly. The report gives no relative order between them.'),
        (V1,78,'Vol. 1 · §2.16','Supply question','Saltinho quarry','Saltinho was proposed as a road aggregate source. The proposal supplies no proof of a delivery.'),
        (KP,282,'Vol. 2 · §18.4.1','Supply question','limestone quarry','The traffic study anticipates limestone from an existing quarry. Figure 18.1 on PDF 272 points off the map. No name is given in this paragraph.'),
        (SDEP,61,'§1.4 · operations','Surrire','October 2023','Development began in October 2023. Dispatch is reported in 2025. Closure and rehabilitation were planned. Actual closure needs a later record.'),
        (SDEP,98,'Fig. 3-3 · layout','Surrire','Project Layout','The 6.25 ha layout separates processing to the north from the southern blasting area. The map reference is within the northern part.'),
        (SDEP,124,'§6.1 · Table 6-1','Surrire','Fresh dolerite','Fresh dolerite is the target. The product specification uses basalt aggregate. Thicknesses derive from five pits and three cored holes.'),
        (SDEP,113,'Table 4-1 · alternatives','Surrire','Arezki','Arezki’s flooded quarry about 3 km north and artisanal borrow pits near Prabis are separate leads. No offset-generated markers.'),
        (SDEP,107,'Fig. 3-12 · pit lake','Surrire','Arezki','The report illustrates the former Arezki quarry as a water source. The photograph does not locate the pit on a survey grid.'),
        (SDEP,158,'Village fact sheet · Cherifou','Surrire','314 214','The stated village northing disagrees by tens of kilometres with its described distance from the quarry. Use Fig. 6-5 independently.'),
    ]:
        yield dict(scope=scope,locator=loc,note=note,**src(k,n,anchor))

def growth():
    for i,(file,pg,unit,a,kind,b,reason) in enumerate([
        (FS,88,'FPA','Shell and bone','phosphatization','Phosphatic material','Reported alteration'),
        (FS,90,'Saliquinhé basin','FPB deposition','enrichment and decarbonation','High-grade FPA','Author model'),
        (FS,90,'FPA','Carbonate cement and crystals','destruction','Carbonate loss during reworking','Author model'),
        (FS,97,'FPA','Phosphate grains','coated by','Pyrite / marcasite','Texture · collective identification'),
        (FS,97,'Thin sections','Organic structures','ferruginous overprint','Iron-bearing material','Texture · species unresolved'),
        (SDEP,124,'Surrire ridge','Doleritic ridge','tropical weathering','Ferricrete cap','Author model · no order within the fresh rock')
    ],1):
        yield dict(id='GWG-'+str(i),unit=unit,earlier=a,relation=kind,later=b,basis=reason,**src(file,pg))

def build():
    points,comparison,paths=positions()
    volumes,totals=production()
    return dict(sites=list(historical()),controls=list(controls()),points=points,comparison=comparison,
                production=volumes,totals=totals,output=works(),water=chemistry(),notes=list(readings()),
                growth=list(growth()),paths=paths)

def register(put,table):
    d=build()
    for k,rows in d.items():
        if k!='paths':table('Vugg-Bissau-'+k+'.csv',rows)
    for r in d['sites']:
        if not r['site']:continue
        n=r['number']
        title=r['name']
        if n==86:title='Bambadinca-Balanta'
        if n in (11,12):title='Finete · '+('Soares da Costa' if n==11 else 'Collas / SOMEC')
        status='Historical classification disputed' if n in (54,64) else 'Historical working'
        mat=r['commodity']
        put(r['site'],'DGGM',r['lon'],r['lat'],'Guinea-Bissau','National inventory',title,status,
            mat,'Sand' if n==59 else '','Pit' if mat in ('Gravel','Sand','Clay') else 'Quarry',
            r['caption_url'],mat if n!=59 else 'Gravel + sand',file=UN,dated='Map 1990 · UN report 1991',
            locator=f"Map {n} · position PDF {r['location_sheet']} · {r['table']} PDF {r['page']}",
            position='Approximate map area · 1:500,000 · kilometre-scale only · datum unknown',
            references=r['note'],gw='sites/'+str(n))
    for r in d['points']:
        if r['id']=='GB 2':continue
        farim=r['id']=='GW-F'
        put(r['id'],'GW',r['lon'],r['lat'],'Guinea-Bissau','Farim' if farim else 'Surrire',
            'Farim · trial box cut' if farim else 'Surrire · airport aggregate quarry',
            'Trial excavation · flooded by 2015' if farim else 'Producing in 2025 report',
            'Phosphate target' if farim else 'Dolerite','','Trial pit' if farim else 'Quarry',r['url'],
            'Phosphate project · recovery unknown' if farim else 'Fresh dolerite · basalt aggregate specification',
            file=r['file'],dated='2015' if farim else '2025',locator=r['locator'],
            position=r['read_at']+' · approximate map reading',
            references='Trial working only · date disputed' if farim else 'Planned closure unconfirmed',
            gw='farim' if farim else 'surrire')
    return d

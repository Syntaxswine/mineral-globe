"""Antarctic station aggregate references and a separate granulite study.
A mark inside a published outline represents an area. Never infer a mine,
production amount or today's status from its inclusion in an alternative.
"""
from pathlib import Path
import math
from pyproj import Transformer
from inventory_inputs import INPUTS

def src(f):
    return 'literature/icefield/'+f

def url(f,p=None):
    return INPUTS[src(f)]+(f'#page={p}' if p else '')

# MCST2101.IEE, PDF 8 Table 4-1 in printed order. Original JPEG pixel from
# upper left, PDF 10 Fig 5-2 except GR-6 on PDF 9. Representative by eye.
ROWS=[
    ('GR-1','Surveyor’s Quarry','Gray/Red','AB',420,287,'Surveyor’s Quarry 2014 in Fig. 5-3.'),
    ('G-2','Gray’s Chute','Gray','ABC',409,524,'§4.1 records use of explosives in the 2019–20 summer here.'),
    ('GR-3','2004 Previous','Gray/Red','AB',865,562,'The revised outline surrounds much of the old Twin Lake Expansion and Haz Yard areas. The redrawing leaves the identities open. Do not sum areas.'),
    ('G-4','Arrival Heights Ridge','Gray','A',180,196,'The field outline is narrower than the earlier sketch.'),
    ('R-5','Red’s 2014 ROER','Red Fines','ABC',815,283,'The crosswalk says 2014. Table 1-1 and Fig. 5-3 use 2004 for a red area. Keep the year conflict open.'),
    ('R-6','Big Basin Range','Red','A',172,726,'R-6 and GR-6 have distinct names and materials despite the shared number.'),
    ('GR-6','(2010) 08 Audit','Gray/Red','A',329,590,'Only the older outline is identifiable. No corresponding label in Fig. 5-2. No evidence of closure or merger.'),
    ('GRRp-7','Haz Yard Rock Quarry','Gray/Red/Riprap','AC',775,819,'Small area at the edge of GR-3 in Fig. 5-2. Count as a separate table entry only.'),
    ('G-8','2005 ROER','Gray','AC',1064,908,'The 2005 review is part of the name, not an opening date.'),
    ('GR-9','Larryville Rubble Pile','Gray/Red','A',958,1094,'A rubble pile can supply aggregate without being a primary excavation.')]
# Generalized study outlines in figure pixels, for visual comparison only.
OLD=[
 '345,253 456,182 522,217 461,344 390,383 330,325',
 '261,415 306,395 350,453 435,519 460,595 417,602 395,551 350,524',
 '621,640 697,558 802,593 870,577 911,525 922,477 903,444 854,412 867,360 918,393 957,435 958,499 919,580 837,635 757,638 741,703',
 '80,343 133,202 155,54 210,48 204,247 168,361',
 '718,257 823,206 824,233 758,295',
 '115,769 124,720 178,661 185,597 218,584 211,655 192,700 192,725',
 '280,586 293,563 379,602 358,626',
 '621,640 741,703 725,760 662,742 612,717 583,684',
 '925,864 936,830 981,770 1024,758 1035,768 964,855 956,873',
 '853,981 853,951 876,916 905,915 916,928 905,967 885,987 861,995',
 '717,499 727,480 753,467 784,466 854,488 878,516 874,541 831,563 783,550 727,524']
NEW=[
 '334,296 358,230 395,201 425,199 433,246 530,259 541,277 536,305 504,323 454,333 404,361 372,363 338,331',
 '245,407 273,379 307,388 365,373 368,395 389,415 414,469 415,493 465,543 506,583 530,621 493,677 447,683 434,593 385,552 357,502 309,454',
 '619,763 752,608 714,527 708,442 740,376 775,357 843,359 977,428 1022,477 1032,568 1012,652 943,758 886,781 765,859 664,785',
 '137,291 153,197 162,91 218,97 226,106 209,152 214,206 175,316',
 '703,302 889,202 913,232 870,290 819,345 741,333 719,324',
 '99,726 124,685 138,685 195,630 220,621 222,660 244,707 243,730 150,830 118,804',
 '',
 '742,832 754,797 773,774 790,765 805,779 811,805 789,824 782,847 767,854',
 '1003,961 1030,904 1085,859 1103,856 1121,869 1117,906 1092,927 1073,927 1080,946 1060,981 1018,987',
 '864,1140 906,1110 915,1087 936,1072 959,1019 984,1021 1002,1001 1034,1026 1035,1064 983,1123 931,1173 947,1180 940,1194 893,1173']
POLAR=Transformer.from_crs(32758,4326,always_xy=True)
CASEY=Transformer.from_crs(32749,4326,always_xy=True)
ANCHOR=(539315,1358745)
def grid(x,y):
    # Median peak from three independent dates at printed scale, EPSG:32758.
    c=math.cos(math.radians(1))/.856
    s=math.sin(math.radians(1))/.856
    return ANCHOR[0]+c*(x-590)-s*(y-660),ANCHOR[1]-s*(x-590)-c*(y-660)

def controls():
    from ice_register import SCENES
    for scene,north,score in zip(SCENES,(1358745,1358745,1358735),(.227775,.292575,.361765)):
        yield dict(kind='B04 registration',key=scene,x=590,y=660,epsg=32758,east=539315,north=north,
                   score=score,residual_m=abs(north-ANCHOR[1]),basis='1° clockwise · offset from median · Contains modified Copernicus Sentinel data 2021',
                   source=url(scene+'-header.bin').split('#')[0],locator='TIFF tiles 36 + 47 · see regional register for HTTP byte ranges')
    import json
    from shapely.geometry import Polygon
    project=Transformer.from_crs(4326,32758,always_xy=True)
    tanks={r['attributes']['FID']:r['geometry']['rings'][0] for r in json.loads(Path(src('usgs14.json')).read_bytes())['features']}
    for fid,x,y in [(11,434,790),(10,457,812),(13,499,718),(12,559,744)]:
        e,n=Polygon([project.transform(*p) for p in tanks[fid]]).centroid.coords[0]
        yield dict(kind='USGS tank check',key=fid,x=x,y=y,epsg=32758,east=round(e,2),north=round(n,2),
                   score='',residual_m=round(math.dist((e,n),grid(x,y)),1),basis='Visual candidate centres vs footprint centroids · withheld from fit',
                   source=url('usgs14.json'),locator='USGS EROS Antarctic reference · layer 14 FID vs Fig. 5-2')
    # 1200 px wide AADC rendering. Geographic lines on printed UTM 49S grid.
    # 110°31′10″ to 20″ E at 66°16′50″ S run (160,283) to (424,281).
    fwd=Transformer.from_crs(4326,32749,always_xy=True)
    a,b=[fwd.transform(110+31/60+i/3600,-66-16/60-50/3600) for i in (10,20)]
    m=math.dist(a,b)/264
    for k,x,y,note in [('Q1',220,497,'SW end of working face'),('Q2',229,445,'NW end of working face'),
                       ('Q3',230,371,'NW disturbed corner'),('Q4',271,347,'Near rack'),('Q6',461,369,'NE disturbed corner')]:
        yield dict(kind='Casey map',key=k,x=x,y=y,epsg=32749,east=round(a[0]+(x-160)*m,2),north=round(a[1]-(y-283)*m,2),
                   score='',residual_m='',basis=note,source=url('casey98.pdf'),locator='AADC September 1998 · WGS84 · 1200 px width')

def sites(points):
    for i,(code,name,material,options,x,y,note) in enumerate(ROWS):
        older=not NEW[i]
        e,n=grid(x*1179/1075,y*1525/1391) if older else grid(x,y)
        lon,lat=POLAR.transform(e,n)
        commodity=', '.join(k for a,k in [('Gray','Basalt'),('Red','Felsitic scoria'),('Riprap','Riprap')] if a in material)
        yield dict(site=f'AQP-{i+1}',area='McMurdo',code=code,name=name,material=material,commodity=commodity,
                   status='Used within two years of 2021 review' if i<3 else 'Historical use',alternatives=options,
                   locator='Table 4-1 · PDF 8 · '+('Fig. 5-1 · PDF 9' if older else 'Fig. 5-2 · PDF 10'),
                   x=x,y=y,epsg=32758,east=round(e,2),north=round(n,2),lon=round(lon,5),lat=round(lat,5),
                   position=('Older desktop sketch' if older else 'Field-reviewed outline')+' · approximate interior mark, not a surveyed point',
                   note=note,earlier=OLD[i],revised=NEW[i],source=url('mcm21.pdf',8),map=url('mcm21.pdf',9 if older else 10),
                   file=src('mcm21.pdf'),credit='NSF · MCST2101.IEE · August 2021')
    q=next(r for r in points if r['key']=='Q1')
    lon,lat=CASEY.transform(q['east'],q['north'])
    yield dict(site='AQP-11',area='Casey',code='Q1',name='Casey Station Quarry',material='Crushed rock',commodity='Crushed rock',
               status='Operation reported from 1984',alternatives='',locator='Q1 · September 1998 map and 2013 IEE PDF 5, 10 §2.3',
               x=q['x'],y=q['y'],epsg=32749,east=q['east'],north=q['north'],lon=round(lon,5),lat=round(lat,5),
               position='Estimated SW end of 1998 face · not the modern extent',
               note='The 2013 evaluation describes a roughly 170 m face and proposed work to the north. The GPS catalogue supplies bounds only.',
               earlier='',revised='',source=url('casey.pdf',10),map=url('casey98.pdf'),file=src('casey98.pdf'),credit='Australian Antarctic Data Centre · 1998 and Australian Antarctic Division · 2013')

PAPER='10.2465/jmps.161103'
SAMPLE='Ts11011601M'
# Columns in Fig 3 legend order. Index by labelled Tm centre (a) and Th
# lower tick (b). Include internal zeroes. Outer empty margins omitted.
COUNTS={
    'a':[[0,0,0,1,1,0,0,4,1],[1,0,1,3,2,4,8,19,12],[0,0,0,0,0,0,2,0,1],[2,1,1,1,0,0,0,0,0]],
    'b':[[1,1,0,1,2,1,1,0,0,0,0,0,0],[0,0,0,0,0,0,2,2,9,20,11,4,2],
         [0,0,0,0,0,1,0,1,1,0,0,0,0],[0,1,3,1,0,0,0,0,0,0,0,0,0]]}
HOSTS=[('Garnet','primary','solid',1.8,12.6,'Isolated cavities in garnet cores'),
       ('Garnet','secondary','open',12.5,25.2,'Later cracks, some with possible carbonates'),
       ('Plagioclase','secondary','dots',11.5,16.7,'Later cracks, no accompanying solid reported'),
       ('Quartz','primary','hatching',3.4,6.3,'Interior cluster away from the grain margin')]

def fluids():
    for i,(host,stage,pattern,lo,hi,texture) in enumerate(HOSTS):
        yield dict(sample=SAMPLE,host=host,stage=stage,pattern=pattern,texture=texture,
                   n=sum(COUNTS['b'][i]),Th_low_C=lo,Th_high_C=hi,phase='liquid',method='Linkam heating/freezing · University of Tsukuba',
                   locator='pp. 133–134 · Fluid inclusion · Fig. 2'+('acdb'[i])+' and Fig. 3b',
                   lat_dms='S69°42.4445′',lon_dms='E37°46.5938′',doi=PAPER,source=url('aust.pdf',3))

def bins():
    for panel,series in COUNTS.items():
        for j,values in enumerate(zip(*series)):
            yield dict(sample=SAMPLE,figure='3'+panel,measure='Tm' if panel=='a' else 'Th',
                       tick_C=(-572+j)/10 if panel=='a' else 2*j,meaning='label at centre' if panel=='a' else 'left edge',
                       width_C=0.1 if panel=='a' else 2,primary_garnet=values[0],secondary_garnet=values[1],
                       secondary_plagioclase=values[2],primary_quartz=values[3],n=sum(values),
                       method='Visual stack heights · marginal frequencies only',source=url('aust.pdf',3))

def growth():
    for k,earlier,later,loc,limit in [
        (SAMPLE,'Garnet cores with primary inclusions','Cracks carrying secondary inclusions','Fluid inclusion · Fig. 2a,c','No trapping date.'),
        (SAMPLE,'Plagioclase','Fractures with secondary inclusions','Fluid inclusion · Fig. 2d','Synchrony with garnet cracks is unresolved.'),
        (SAMPLE,'Garnet','Orthopyroxene + plagioclase rim','Fig. 1b · reaction 1','Authors interpret garnet + quartz breakdown during decompression.'),
        (SAMPLE,'Garnet','Hornblende + plagioclase rim','Fig. 1b · reaction 2','Authors infer hydration. Relative order of the two rims unresolved here.'),
        ('Ts11011405A2','Garnet at quartz contact','Plagioclase film and fine orthopyroxene','Right column above Fluid inclusion','Different rock used for phase modeling. Do not transfer the zircon age to inclusions.')]:
        yield dict(sample=k,earlier=earlier,later=later,locator='p. 133 · '+loc,limit=limit,
                   coordinates='69°42.4445′ S 37°46.5938′ E' if k==SAMPLE else '69°42.4388′ S 37°46.5597′ E',
                   doi=PAPER,source=url('aust.pdf',2))

def pending():
    for label,area,volume,note,loc,source in [
            ('Twin Lake Expansion','','','Historical map label without its own Table 4-1 row. Do not merge into GR-3.','Fig. 5-1',url('mcm21.pdf',9)),
            ('Davis quarry','','','Historical extraction on Heidemann Bay confirmed. Need georeferenced face. No station proxy.','1996 plan and 2006 §2.3 · Figs. 1–2',url('davis06.pdf',10)),
            ('Casey GPS','','','D. Wilkins, AADC · CC BY 4.0. 10 Feb 2013 bounds only, S 66.282–66.281, E 110.519–110.521. Face vertices unavailable here.','10.4225/15/59d1ba52473f7 · geo.box',url('casey13.html'))]:
        yield dict(label=label,area_m2=area,volume_m3=volume,limit=note,locator=loc,source=source,
                   sketch=OLD[-1] if label=='Twin Lake Expansion' else '')
    for i,(area,volume) in enumerate([(18000,15750),(80000,70000),(60000,52500),(70000,61250),(25000,21875),(35000,30625)],1):
        yield dict(label='Boulder Clay '+str(i),area_m2=area,volume_m3=volume,
                   sketch='',limit='Proposed source area. Require site-specific extraction evidence.',
                   locator=f'MZS Final CEE · p. 39 §2.4.5 Table 2.6 row {i}',source=url('mzsfinal.pdf',63))

def build():
    points=list(controls())
    return dict(sites=list(sites(points)),controls=points,pending=list(pending()),fluids=list(fluids()),
                bins=list(bins()),growth=list(growth()))

def register(put,table):
    data=build()
    for name,items in data.items():
        table('Vugg-Polar-'+name+'.csv',items)
    for r in data['sites']:
        put(r['site'],'AQP',r['lon'],r['lat'],'Antarctica',r['area'],r['name']+' · '+r['code'],
            r['status'],r['commodity'],'','Aggregate collection' if r['area']=='McMurdo' else 'Quarry',
            r['map'],r['material'],file=r['file'],locator=r['locator'],position=r['position'],
            references=r['credit'],aq=r['site'])
    return data

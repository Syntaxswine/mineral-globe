"""Eastern Caribbean. Independent quarry references, survey accounts and brine populations.
Source material is local only. See inventory_inputs.py for acquisition URLs.
"""
import base64
from functools import lru_cache
import hashlib
import html
import io
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
import zlib

import numpy as np
from PIL import Image
from pypdf import PdfReader
from pyproj import Transformer
import shapely as sh
from inventory_inputs import INPUTS

PIN={
    'gdland.pdf':'4726aba0b33ce2aa',
    'vcland.pdf':'684d28e75031b7c7',
    'lcland.pdf':'d595b17923902753',
    'kn22.pdf':'0ce779d3e1509560',
    'kncoast.geojson':'aa07f05d3e267600',
    'knmap.json':'2f6d2ddf19572f14',
    'ms21.xml':'cb7db9fca7603cba',
    'ms21fig1.json':'39bf693749927953',
    'msS1.png':'7a0b51a0515b29dc',
    'gdte.html':'1f8906414098ba5c',
    'ms20.pdf':'8b03f31adaf12fbd',
    'ms22.html':'c346378ea2223292',
    'msmvo.pdf':'6eacbd4a1acadf5a',
    'msport.pdf':'50e8161efb131593',
}
NAMES={'GD':'Grenada','LC':'Saint Lucia','VC':'Saint Vincent and the Grenadines',
       'KN':'Saint Kitts and Nevis','MS':'Montserrat'}
KN='kn22.pdf'
M='msmvo.pdf'
XML='ms21.xml'
sha=lambda b:hashlib.sha256(b).hexdigest()
clean=lambda s:' '.join(s.split())
text=lambda e:clean(''.join(e.itertext()))

@lru_cache(None)
def digest(file):
    h=sha(Path(file).read_bytes())
    assert h.startswith(PIN[file]),(file,h)
    return h

@lru_cache(None)
def pages(file):
    if file.endswith('.pdf'):
        s=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',file,'-'],stderr=subprocess.DEVNULL)
        return list(map(clean,s.decode().split('\f')))
    if file.endswith('.html'):
        b=Path(file).read_bytes()
        s=b.decode('utf8') if file.startswith('ms') else b.decode('latin1')
        return [clean(html.unescape(re.sub('<[^>]+>',' ',s)))]
    return ['']

def src(f,n=0,*anchors):
    t=pages(f)[max(n-1,0)]
    for a in anchors:assert a in t,(f,n,a)
    return dict(file=f,page=n or '',file_sha256=digest(f),text_sha256=sha(t.encode()) if t else '',
                url=INPUTS[f]+('#page='+str(n) if n else ''))

def site(code,cc,island,name,status,material,x,y,locator,scope,source):
    return dict(site=code,country=cc,island=island,name=name,status=status,material=material,
                lon=round(float(x),5),lat=round(float(y),5),locator=locator,scope=scope,**source)

# Only interpret the ochre legend class. In the shaded image the colour
# differences are attenuated by roughly 50% (GD) or 35% (LC, VC).
def raster(file):
    page=PdfReader(file).pages[0]
    raw=page.get_contents().get_data()
    assert b'0.80392 0.66667 0.4 rg' in raw
    tiles=[r for r in re.findall(rb'([\d.]+) 0 0 -([\d.]+) ([\d.]+) ([\d.]+) cm\r\n(/Image_\d+) Do',raw) if float(r[0])>1400]
    vp=page['/VP'][0]
    measure=vp['/Measure']
    assert 'WGS_1984_UTM_Zone_20N' in measure['/GCS']['/WKT']
    corners=np.asarray(measure['/GPTS'],float).reshape(4,2)
    proj=Transformer.from_crs(4326,32620,always_xy=True)
    grid=np.array(proj.transform(corners[:,1],corners[:,0])).T
    assert np.ptp(grid[:2,0])<2 and np.ptp(grid[1:3,1])<2
    strips=[]
    for i,(width,height,left,top,key) in enumerate(tiles):
        obj=page['/Resources']['/XObject'][key.decode()]
        a=base64.a85decode(obj._data,adobe=True)
        if '/DCTDecode' in obj['/Filter']:
            data=np.asarray(Image.open(io.BytesIO(a)))
        else:
            data=np.frombuffer(zlib.decompress(a),dtype='u1').reshape(obj['/Height'],obj['/Width'],3)
        if i+1<len(tiles):
            assert abs((float(top)-float(tiles[i+1][3]))/float(height)*len(data)-(len(data)-1))<.02
        strips.append(data[::-1][:len(data)-int(i+1<len(tiles))])
    return grid,np.vstack(strips)

def groups(xy,d=1):
    pts=set(xy);a=[]
    while pts:
        root=pts.pop()
        group=[root]
        for x,y in group:
            for i in range(x-d,x+d+1):
                for j in range(y-d,y+d+1):
                    if (i,j) in pts:
                        pts.remove((i,j));group.append((i,j))
        a.append(sorted(group))
    return sorted(a,key=lambda a:(-len(a),a[0]))

def screen(rgb,a,b,t=4):
    cand=[]
    for i in range(0,len(rgb),220):
        r,g,v=rgb[i:i+220].astype(np.int16).transpose(2,0,1)
        y,x=np.nonzero((abs(r-g-a)<=t)&(abs(g-v-b)<=t)&(abs(r-v-a-b)<=t))
        cand.extend(zip(x.tolist(),(y+i).tolist()))
    return groups(cand)

# Visual audit of printed patches. One mark can generate several colour cores.
# Select the nearest member to each core mean to avoid placing its point outside.
def land():
    out=[]
    review=[]
    back=Transformer.from_crs(32620,4326,always_xy=True).transform
    for cc,count,delta in [('GD',4,(18,34)),('VC',7,(23,44)),('LC',21,(23,44))]:
        file=cc.lower()+'land.pdf'
        proof=src(file,1,'Quarry','2015','CHARIM')
        grid,rgb=raster(file)
        A,B,C,D=grid
        all_groups=screen(rgb,*delta)
        cores=[g for g in all_groups if len(g)>=12]
        assert len(cores)==count,(cc,len(cores))
        for i,g in enumerate(cores,1):
            q=np.array(g)
            x,y=map(int,q[np.argmin(((q-q.mean(0))**2).sum(1))])
            u=(x+.5)/rgb.shape[1]
            v=(y+.5)/rgb.shape[0]
            lon,lat=back(*((1-v)*(B*(1-u)+C*u)+v*(A*(1-u)+D*u)))
            use=cc!='LC' or i in [1,2,3,4,5,6,7,8,11,12,14]
            reason='Mapped patch' if use else ('Lake margin · ambiguous' if i in (10,16) else 'Neighbouring fragment · no additional face established')
            if use:
                k='CLQ-'+str(len(out)+1)
                island='Saint Vincent' if cc=='VC' else NAMES[cc]
                loc=f'CHARIM 2015 · {cc} core {i} · pixel {x}, {y}'
                scope='Land cover. No evidence here for a specific operator, product, boundary or current extraction.'
                name=f'{island} · mapped quarry {i}'
                if cc=='GD' and i==4:
                    name='Telescope Point · quarry area'
                    scope='The map marks a quarry at Telescope. Operator reports basalt here. Keep beach sand extraction separate.'
                out.append(site(k,cc,island,name,'Quarry class · 2015','Basalt' if k=='CLQ-4' else '',
                                lon,lat,loc,scope,proof))
            review.append(dict(site=k if use else '',country=cc,rank=i,decision=reason,pixels=len(g),
                x=x,y=y,lon=round(lon,5),lat=round(lat,5),bbox_px=' '.join(map(str,[*q.min(0),*q.max(0)])),
                width=rgb.shape[1],height=rgb.shape[0],red_green=delta[0],green_blue=delta[1],
                small_groups=len(all_groups)-count,**proof))
        del rgb
    return out,review

# Pixels of distinctive coastal bends on the two panels of Wood Fig. 1-1.
PICKS=[
    [[35,310],[50,270],[68,261],[89,232],[115,217],[137,210],[158,214],[198,196],[232,166],[272,230],[302,219],[368,250],[403,296],[471,324],[538,378],[593,436],[646,497],[665,551],[702,594],[696,608],[712,639],[711,720],[652,710],[628,670],[578,662],[529,678],[450,669],[376,645],[312,609],[272,575],[222,539],[164,521],[107,462],[84,419],[56,382]],
    [[879,529],[901,550],[914,607],[958,661],[994,678],[1033,671],[1062,654],[1110,643],[1134,631],[1187,636],[1204,609],[1214,550],[1234,482],[1225,422],[1215,368],[1181,316],[1131,293],[1095,250],[1057,245],[1007,251],[971,250],[947,288],[918,332],[892,373],[886,429],[896,455],[884,505]],
]
def align():
    digest('knmap.json')
    coast='kncoast.geojson'
    outline=sh.from_geojson(Path(coast).read_text())
    proj=Transformer.from_crs(4326,3857,always_xy=True).transform
    back=Transformer.from_crs(3857,4326,always_xy=True).transform
    shapes=sorted(sh.get_parts(outline),key=lambda g:-g.area)[:2]
    controls=[]
    fits=[]
    for h,poly in enumerate(shapes):
        island=['Saint Kitts','Nevis'][h]
        q=sh.transform(poly,proj,interleaved=False).simplify(8).boundary
        a=np.array(PICKS[h])*[1,-1]
        mnx,mny,mxx,mxy=q.bounds
        scale=28.7
        off=np.array([mnx-(878 if h else 34)*scale,mxy+(243 if h else 166)*scale])
        # Iterative closest point. Fit one common scale in both axes per panel.
        # Retain all controls including the poor fits.
        for j in range(40):
            p=a*scale+off
            target=sh.get_coordinates(sh.shortest_line(sh.points(p),q))[1::2]
            scale=((a-a.mean(0))*(target-target.mean(0))).sum()/((a-a.mean(0))**2).sum()
            off=target.mean(0)-scale*a.mean(0)
        assert 28<scale<31
        fits.append((scale,off,back))
        errors=sh.distance(sh.points(a*scale+off),q)
        for (x,y),err in zip(PICKS[h],errors):
            controls.append(dict(island=island,x=x,y=y,scale=round(float(scale),6),
                origin_x=round(float(off[0]),3),origin_y=round(float(off[1]),3),
                mercator_offset_m=round(float(err)),map_file=KN,map_sha256=digest(KN),
                metadata_sha256=digest('knmap.json'),metadata=INPUTS['knmap.json'],**src(coast)))
    return controls,fits

def federation():
    controls,fits=align()
    book=src(KN,6,'Figure 1-1','November 2021')
    marks=[
      (1,34,373,'Belle Tete','Bay sand','Foreshore. Symbol centre may be offshore.'),
      (2,206,221,'Beaumont Estate','Ghaut sand','West of the race track. Operator unknown.'),
      (3,507,354,'Lodge','Ghaut sand','Lower Ottley’s Ghaut.'),
      (4,544,471,'Upper Wash Ghaut','Ghaut sand','Former canyon site.'),
      (5,592,459,'Lower Wash Ghaut','Ghaut sand','Partial rehabilitation reported.'),
      (6,621,538,'Canada Estate','Stone','Aggregate quarry. Multiple operators and processing plants.'),
      (7,1142,313,'Liburd Hill','Aggregate','Closed symbol. Do not equate with the Potworks cuts.'),
      (8,1149,453,'New River 1','Aggregate','NHLDC. Compare the adjacent Lefco site.'),
      (9,1197,435,'New River 2','Aggregate','Lefco.'),
      (10,1132,606,'Indian Castle · paired marks','Aggregate','Western mark. Operator and numbering conflict.'),
      (10,1146,603,'Indian Castle · paired marks','Aggregate','Eastern mark. No assignment of the red stone product to either point.'),
      (11,1201,586,'Bachelors Estate','Ghaut sand','Batchelors on map. Alluvial deposits near the coast. Operator tentative.'),
      (0,54,349,'La Valle','Sand','Prospect'),(0,125,318,'Fahies Ghaut','Sand','Prospect'),
      (0,121,435,'Sandy Point','Sand','Prospect'),(0,155,484,'New Guinea','Sand','Prospect')]
    rows=[]
    symbols=[]
    for i,x,y,name,material,scope in marks:
        index=int(i>=7)
        island=['Saint Kitts','Nevis'][index]
        scale,off,back=fits[index]
        lon,lat=back(*(off+[x*scale,-y*scale]))
        key=f'SKN-{i}' if i else ''
        status=('Closed' if i in (4,5,7) else 'Operational')+' on survey' if i else 'Prospect only'
        r=site(key,'KN',island,name,status,material,lon,lat,f'Fig. 1-1 · {x}, {y} px',scope,book)
        symbols.append(dict(**r,x=x,y=y))
        if i and (not rows or rows[-1]['site']!=key):rows.append(r)
    return rows,symbols,controls

def belham():
    # MVO OFR 20-05 Fig.35. At -scale-to 1592 crop x=93 y=599 W=1040 H=774.
    # A valley reference WEST of the proposed upper loading area, by comparison
    # with the Planning Unit's zone B/C panel (ms20.pdf pp. 6–7).
    x,y=350,276
    lon=-62-14/60+(x-147)/767*(4/60)
    lat=16+45/60-(y-112)/596*(3/60)
    return site('MSA-1','MS','Montserrat','Lower Belham Valley','Extraction reported · 2020','Sand',
        lon,lat,'MVO OFR 20-05 · p. 44 · Fig. 35 · valley at pixel 350, 276',
        'Broad valley reference for four firms together. No excavation boundaries or link to the upper proposal.',
        src(M,52,'four companies','Lower Belham','Figure 35'))

def supply():
    a=[]
    for p,k,label,col,value in [
        (21,6,'Canada Estate','Stone',40733),(21,6,'Canada Estate Boulders','Stone',20415),
        (21,0,'Indian Castle 1 and 2','Stone',3360),(21,6,'Canada Crusher Dust','Crusher dust',13185),
        (21,3,'Ghaut Sand (Lodge)','Sand',25836),(21,2,'Ghaut Sand (Beaumont)','Sand',12006),
        (21,1,'Bay sand (Belle Tete)','Bay sand',4350),
        (22,8,'New River 1 (NHLDC)','Stone',13708),(22,9,'New River 2 (Lefco)','Stone',9700),
        (22,9,'Lefco Crusher Dust','Crusher dust',4321),(22,10,'Indian Castle 1 (Mills)','Stone',3360),
        (22,10,'Indian Castle 2 (Brooks)','Stone',2800),(22,11,'Bachelors Estate Sand','Sand',6720)]:
        name='3-'+str(p-19)
        a.append(dict(site='SKN-'+str(k) if k else '',balance='St Kitts' if p==21 else 'Nevis',
                      locator='Table '+name+' · production / supply',label=label,material=col,yd3_yr=value,
                      scope='Cross-island supply only' if not k else 'Annual balance estimate',
                      **src(KN,p,'Table '+name,label,f'{value:,}')))
    return a

def evidence():
    result=[]
    def add(area,loc,note,limit,f,n,*anchors):
        result.append(dict(area=area,locator=loc,note=note,limit=limit,**src(f,n,*anchors)))
    add('GD','Telescope · operator history','The operator dates the quarry to the 1944 runway works and identifies basalt.',
        'Telescope beach supplied sand separately. The operator reports a beach mining ban in December 2008.',
        'gdte.html',0,'1944','basalt rocks','December 31st 2008')
    for cc in ['GD','LC','VC']:
        add(cc,'CHARIM · legend and credits','Quarries added for 2015 over BGS land cover.',
            'Ochre class only. No extraction status inferred. Shading and compression can obscure small marks.',
            cc.lower()+'land.pdf',1,'quarries','2015')
    add('KN','Wood · §1.2','November 2021 visits. Government PWD at Canada Estate. St Kitts Masonry Products at Lodge.',
        'Beaumont operator unknown. Do not infer the current licence holder.',KN,5,'Canada Estate','November 2021')
    add('KN','Fig. 1-1 and overview','Indian Castle 1 is listed under Brookes and 2 under Mills. The map spells Brooks.',
        'Adjacent symbols retained together. Sections 2.7–2.8 invert the numbers.',KN,6,'Mr Alpheus Brookes','Mr Miguel Mills')
    add('KN','§2.7','Indian Castle 1 is attributed to Mills in the quarry description.',
        'This agrees with Table 3-3 but conflicts with the overview.',KN,15,'Indian Castle 1 is operated by Mr Mills')
    add('KN','§2.8 and Fig. 2-10','Indian Castle 2 is attributed to Brookes. The text describes decorative stone.',
        'Do not place an operator or the decorative cut on either symbol.',KN,16,'Mr Brookes','decorative stone')
    add('KN','§2.9','Bachelors Estate sand occurs in superficial and alluvial deposits near the coast.',
        'Figure 1-1 spells Batchelors. The overview qualifies the operator attribution.',KN,17,'Bachelors Estate','alluvial')
    add('KN','Other visits · p. 3','Two former Potworks / Hick’s Estate cuts, a Grand Canyon working and a site near a ghaut mouth.',
        'No explicit match to Liburd Hill or the two Indian Castle markers.',KN,7,'Potworks','Grand Canyon')
    add('KN','§3.1','Materials balances draw on multiple reported and estimated inputs.',
        'No island totals added together. Indian Castle appears in both balances.',KN,18,'annual average','anecdotal')
    add('MS','Little Bay · Fig. 11.2','A 2011 map reproduced in 2019 distinguishes Phoenix quarry from crushing, screening and stockpiling.',
        'No surveyed tie to the excavation perimeter in this figure. Off map.', 'msport.pdf',274,'Figure 11.2','OPM')
    add('MS','Planning Unit · background','The lower limit was demarcated with GPS in 2019.',
        'Seek Chief Surveyor points. No coordinates in the account.', 'ms20.pdf',3,'GPS','lower limit')
    add('MS','Planning Unit · Fig. 2','The existing B/C zone lies downstream of the proposed Upper Belham zone.',
        'The coloured proposal is excluded from the historical valley reference.', 'ms20.pdf',7,'Zone V','Existing Sand Mining Zone')
    add('MS','MVO · Fig. 35','Four firms in Lower Belham in 2020. Trant’s area mining had ceased.',
        'The red loading zone on this figure concerns proposed activity upstream.',M,52,'Trant’s','Loading Zone')
    add('MS','MVO · Fig. 36','Fort Ghaut was assessed as a candidate site.',
        'No operating status inferred from the proposal.',M,53,'Figure 36','Fort Ghaut')
    add('MS','Ministry · 1 March 2022','Upper Belham activity permitted in principle. Licence and planning applications discussed.',
        'No start of actual production verified from this announcement.', 'ms22.html',0,'1st March 2022','now applying for Licenses')
    return result

def brines():
    z=ET.parse(XML)
    tw=z.find('.//table-wrap')
    assert tw.get('id')=='RSOS202192TB1'
    table=tw.findall('.//tr')
    assert len(table)==16
    foot=text(tw.find('table-wrap-foot'))
    assert 'ppm with 1 s.d.' in foot and 'iteratively' in foot
    assert 'SALTY' in text(z.find('.//sec[@id="s6b"]')) and 'Agilent 8900' in text(z.find('.//sec[@id="s6b"]'))
    fig=json.loads(Path('ms21fig1.json').read_bytes())
    assert fig['files'][0]['size']==Path('msS1.png').stat().st_size
    def at(n):return text(table[n][0])
    def proof(row,col):
        return dict(locator=f'Table 1 · row {row+1} · cell {col+1}',file=XML,page='',
             file_sha256=digest(XML),text_sha256=sha(text(table[row]).encode()),
             url='https://pmc.ncbi.nlm.nih.gov/articles/PMC8242841/#RSOS202192TB1')
    pop=[]
    chem=[]
    for j in range(1,10):
        raw=[text(row[j]) for row in table[1:9]]
        lab=raw[0].removesuffix('a')
        direct=j<=7
        loc='Montserrat' if j<5 else 'Larderello' if direct else 'Kakkonda'
        core=['MVOGP002-SK77147-1480.8 m']*3+['MVOGP006-SK77151-1484.05 m','Travale 1 sud','Radicondoli 26','Radicondoli 26']
        if direct:assert core[j-1] in text(z.find('.//sec[@id="s6a"]'))
        pop.append(dict(place=loc,sample=lab,core=core[j-1] if direct else 'WD-1a',depth=raw[1],well=raw[2],
            n=raw[3],halite_C=raw[4],bubble_C=raw[5],wt_pct=raw[6],homogenization_C=raw[7],
            scope='Quartz · microthermometry and LA-ICPMS' if direct else 'Comparative literature',
            figure_label=lab.upper().replace('-HB','-B') if direct else '',
            s1_sha256=digest('msS1.png') if direct else '',metadata_sha256=digest('ms21fig1.json') if direct else '',
            figure_url='https://doi.org/'+fig['doi'] if direct else '',**proof(1,j)))
    for i in range(9,16):
        row=table[i]
        elem=at(i).removesuffix('d') if i==9 else at(i)
        assert elem==['Na','K','Ca','Fe','Cu','Zn','Pb'][i-9]
        assert sum(int(t.get('colspan','1')) for t in row)==10
        for j in range(1,len(row)):
            cell=row[j]
            raw=text(cell)
            bulk=int(cell.get('colspan','1'))==2
            v=s=''
            if j>7:
                lab='WD-1a · shared' if bulk else 'WD-1a · '+pop[j-1]['depth']
                role='Image estimate' if elem=='Cu' else 'Recovered-fluid estimate'
            else:
                lab=pop[j-1]['sample']
                if raw=='BDL':role='Below detection'
                elif raw=='12 1200 (39 200)':
                    assert elem=='K' and lab=='Rad26-M'
                    role='Spacing unresolved'
                else:
                    a=re.fullmatch(r'(\d{1,3}(?: \d{3})*|\d{4}|\d+\.\d+) \(([\d. ]+)\)',raw)
                    assert a,raw
                    v,s=(q.replace(' ','') for q in a.groups())
                    role='LA-ICPMS summary'
            chem.append(dict(place=pop[j-1]['place'],sample=lab,element=elem,raw_ppm=raw,ppm=v,sd_ppm=s,
                             kind=role,span=2 if bulk else 1,**proof(i,j)))
    return pop,chem

def build():
    sites,patches=land()
    other,symbols,shore=federation()
    pop,chem=brines()
    return dict(sites=sites+other+[belham()],patches=patches,shore=shore,symbols=symbols,
                evidence=evidence(),supply=supply(),populations=pop,chemistry=chem)

def register(put,table):
    d=build()
    for k,rows in d.items():table('Vugg-Caribbean-'+k+'.csv',rows)
    for r in d['sites']:
        key=r['site']
        src=key.split('-')[0]
        args={}
        if key=='SKN-10':args['skn_pair']=[(p['lon'],p['lat']) for p in d['symbols'] if p['site']==key]
        status,mat=r['status'],r['material']
        method='Sand mining' if 'sand' in mat.lower() else 'Quarry'
        label={'CLQ':'2015 mapped class','SKN':'2021 visit programme','MSA':'2020 report'}[src]
        pos={'CLQ':'Map class interior · no measured footprint','SKN':'Approximate · allow hundreds of metres',
             'MSA':'Valley only · no operator coordinates'}[src]
        put(key,src,r['lon'],r['lat'],NAMES[r['country']],r['island'],r['name'],status,mat,'',method,r['url'],mat,
            file=r['file'],position=pos,dated=label,locator=r['locator'],references=r['scope'],caribbean=key,**args)
    return d

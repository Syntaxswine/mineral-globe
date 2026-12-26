"""Dominica's map symbols and operators, plus a separate Guadeloupe fluid study."""
import math,re
from pathlib import Path
from inventory_inputs import INPUTS
from lxml import html
from pypdf import PdfReader
import numpy as np
from pyproj import Geod
def quarries(reader,n):
    p=reader.pages[n-1]
    vp=p['/VP'][0].get_object()
    corners=np.array(vp['/Measure']['/GPTS'],dtype=float).reshape(-1,2)
    left,top,right,bottom=map(float,vp['/BBox'])
    assert vp['/Measure']['/LPTS']==[0,1,0,0,1,0,1,1]
    # Figure A rounds its viewport to integer points. The clipping path
    # preserved inside the map is more precise. Check both below.
    literal=(left,top,right,bottom)
    if n==9:left,top,right,bottom=22.56,1201.439,769.446,194.842
    def xy(x,y,bounds):
        left,top,right,bottom=bounds
        a=(x-left)/(right-left)
        b=(y-bottom)/(top-bottom)
        return tuple((np.array([(1-a)*(1-b),(1-a)*b,a*b,a*(1-b)])@corners).tolist())
    ct=p['/Contents'].get_object()
    stream=b''.join(x.get_object().get_data()for x in ct) if isinstance(ct,list) else ct.get_data()
    # A white [ with brown i overlay is a quarry. The same backing
    # with a black dot is an airport. Omit the symbols below the frame.
    for match in re.finditer(rb'1 1 1 rg/F(\d+) 1 Tf (12\.\d+) 0 0 (12\.\d+) ([-\d.]+) ([-\d.]+) Tm\s*((?:\(\[\)Tj\s*\.659 \.22 0 rg -0\.01 0 Td\s*\(i\)Tj\s*(?:1 1 1 rg [-\d.]+ [-\d.]+ Td\s*)?)+)',stream):
        font,w,h,x,y,block=match.groups()
        x,y,w,h=map(float,[x,y,w,h])
        if y<bottom:continue
        face=p['/Resources']['/Font']['/F'+font.decode()]['/BaseFont']
        assert 'ESRIEnviroHazardSites' in face
        if n==9:
            assert b'22.56 1201.439 m\n22.56 194.842 l\n769.446 194.842 l\n769.446 1201.439 l' in stream
        # Midpoint of the white backing glyph (8.16 x ~8.4 points).
        for j,mark in enumerate(re.finditer(rb'\(\[\)Tj',block)):
            px=x+4.08
            py=y+4.2
            yield n,j+1,round(px,2),round(py,2),*xy(px,py,(left,top,right,bottom)),*xy(px,py,literal)
            q=re.match(rb'\s*\.659 \.22 0 rg -0\.01 0 Td\s*\(i\)Tj\s*1 1 1 rg ([-\d.]+) ([-\d.]+) Td',block[mark.end():])
            if q:
                x+=(float(q.group(1))-.01)*w
                y+=float(q.group(2))*h

P=Path('literature/antilles')
GEOD=Geod(ellps='WGS84')
def link(file,page=None):
    return INPUTS[(P/file).as_posix()]+(f'#page={page}' if page else '')

def distance(a,b):
    return round(GEOD.inv(a[1],a[0],b[1],b[0])[2],1)

# Labels checked against the brown type on the rendered overview in PDF
# drawing order. Keep printed spellings separate from the approvals list.
LABELS=['Pointe Round','Hilsborough','Salisbury','Colihaut South','Colihaut',
        'Les Pointes','Pond Casse','Geneva','Pointe Michel','Grand Bay',
        'Fond Cole','Boetica','Canefield']
CANDIDATES={2:'4',4:'1 2 3',5:'1 2 3',6:'5',7:'9',9:'8',11:'6',13:'7'}
# Earlier PPD map. Search nearby for the legend's red triangle. Two marks
# are partly covered by labels and settlements. Do not use them in the fit.
SEEDS=[(212,422),(388,888),(352,770),(276,617),(289,579),(530,1018),(764,912),(744,1387),(555,1313),(762,1413),(551,1172),(955,1202),(478,1116)]
def tri(mask,guess):
    x,y=guess
    stencil=mask[1321:1346,75:103]
    choices=[]
    for j in range(y-6,y+7):
        for i in range(x-6,x+7):
            block=mask[j-12:j+13,i-14:i+14]
            hits=(block&stencil).sum()
            extra=(block&~stencil).sum()
            choices.append((int(hits)-2*int(extra),-math.hypot(x-i,y-j),i,j,int(hits),int(extra)))
    return max(choices)

def locations():
    reader=PdfReader(P/'plan.pdf')
    marks=[m for n in (9,44,45,46,47) for m in quarries(reader,n)]
    overview,details=marks[:13],marks[13:]
    assert len(marks)==23 and all(a[0]==9 for a in overview)
    img=np.asarray(PdfReader(P/'dm13.pdf').pages[0].images[0].image)
    assert img.shape==(1583,1115,3)
    red=(img[:,:,0]>163)&(img[:,:,1]<85)&(img[:,:,2]<85)
    triangles=[tri(red,p) for p in SEEDS]
    X=np.array([[r[2],r[3],1.] for r in triangles])
    Y=np.array([[m[4],m[5]] for m in overview])
    good=np.array([r[-2]>=150 for r in triangles])
    assert np.flatnonzero(~good).tolist()==[10,12]
    rows=[]
    checks=[]
    for item in details:
        n,j,x,y,lat,lon,_,_=item
        d,i=min((distance(item[4:6],r[4:6]),r[1]) for r in overview)
        checks.append(dict(site=f'DMQ-{i}',sheet='1'+'ABCD'[n-44],ordinal=j,pdf_x=x,pdf_y=y,
                           lat=round(lat,6),lon=round(lon,6),offset_m=d,
                           literal_offset_m=distance(item[4:6],overview[i-1][6:8]),source=link('plan.pdf',n)))
    for idx,(n,i,x,y,lat,lon,la,lo) in enumerate(overview):
        site=f'DMQ-{i}'
        ok=good & (np.arange(len(X))!=idx)
        pred=X[idx]@np.linalg.lstsq(X[ok],Y[ok],rcond=None)[0]
        _,_,u,v,hits,extra=triangles[idx]
        detail=' '.join(a['sheet'] for a in checks if a['site']==site)
        note={
          2:'Hilsborough and Layou are nearby names. No direct company link.',
          4:'Two marks in the Colihaut area, three operator rows. Assignment unresolved.',
          5:'Anse Cola is reported by RDR. No individual symbol identifies an operator.',
          6:'The road assessment also mentions a quarry at Les Pointes (PDF 56).',
          7:'The same symbol appears on overlapping sheets 1C and 1D. The Bois Diable entrance is nearby. Identity unresolved.',
          11:'The earlier triangle is obscured. Do not infer a moved quarry.',
          13:'The approved list describes a plant. The plan marks a quarry. Keep both claims separate.'
        }.get(i,'Compare locality names only. No permit or operation ID is printed.' if i in CANDIDATES else
                 'The approvals list has no clear counterpart. This does not establish inactivity.')
        rows.append(dict(site=site,label=LABELS[idx],lat=round(lat,6),lon=round(lon,6),kind='Plan symbol',
            commodity='',locator=f'NPDP Figure A · PDF 9 · quarry glyph {i}',pdf_x=x,pdf_y=y,
            bbox_lat=round(la,6),bbox_lon=round(lo,6),detail=detail,
            prior_x=u,prior_y=v,visible_pixels=hits,prior_status='partial' if not good[idx] else 'matched pattern',
            prior_check_m=distance(pred,(lat,lon)) if good[idx] else '',
            compare=CANDIDATES.get(i,''),note=note,
            file=(P/'plan.pdf').as_posix(),source=link('plan.pdf',9),earlier=link('dm13.pdf')))
    entrance=(15.390475,-61.31309)
    d=distance(entrance,Y[6])
    rows.append(dict(site='DMQ-14',label='Bois Diable Tarish Pit',lat=entrance[0],lon=entrance[1],kind='Entrance',
            commodity='Tarish',locator='East Coast Roads ESIA · Table 5.8 row 1 · PDF 56, repeated PDF 60 row 3',
            pdf_x='',pdf_y='',bbox_lat='',bbox_lon='',detail='',prior_x='',prior_y='',visible_pixels='',
            prior_status='',prior_check_m='',compare='9',
            note=f'Entrance about {round(d)} m from the Pond Casse symbol. A water-filled excavation was photographed in the 2019 assessment. Current water level unknown.',
            file=(P/'road.pdf').as_posix(),source=link('road.pdf',56),earlier=''))
    return rows,checks

def approvals():
    tree=html.fromstring((P/'approved.html').read_bytes())
    for i,tr in enumerate(tree.xpath('//tr')[1:],1):
        name,kind,place=[' '.join(x.text_content().split()) for x in tr]
        yield dict(row=i,operator=name,material=kind,place=place,
                   status='Plant only' if kind=='Plant' else 'Listed as active · undated',
                   nearby=' '.join(f'DMQ-{k}' for k,items in CANDIDATES.items() if str(i) in items.split()),
                   attribution='Anse Cola · dacite, andesite and basalt reported by RDR' if i==2 else '',
                   source=link('approved.html'),operator_source=link('rdr.html') if i==2 else '')

# Search-index text from Mitchell (2025), Table on PDF 10. Keep out of
# plotted counts until the report bytes can be inspected and fingerprinted.
def leads(rows):
    url='https://dominicanewsonline.com/news/wp-content/uploads/2026/02/Deux-Branches_Geology-Report_2025_Dominca.pdf#page=10'
    for ids,name,lat,lon,note in [
        ('D-1 to D-3','Dump site','28.841','16.969','Dump material. Not a quarry location.'),
        ('D-18','Crapaud Hall Quarry','30.459','17.136','Basaltic andesite. No sulphides reported.'),
        ('D-25','Anse de Mai Quarry','35.564','23.396','Quartz-bearing dacite. Ignimbrite interpretation tentative.'),
        ('D-26','Colihaut','28.647','27.521','Graded basaltic andesite gravel. No operator ID.')]:
        pos=(15+float(lat)/60,-61-float(lon)/60)
        dist,k=min((distance(pos,(r['lat'],r['lon'])),r['site']) for r in rows)
        yield dict(samples=ids,locality=name,north_minutes=lat,west_minutes=lon,
                   lat=round(pos[0],6),lon=round(pos[1],6),closest_reference=k,separation_m=dist,
                   description=note,limit='Indexed text only · PDF 10 · file returned 404 · no site assigned',source=url)

# Beauchamps, 2019, Tables V-1 and V-2. Reprinted in Beauchamps et al.
# (2021), Tables 1 and 2. The same cells are not new observations.
DOI='10.1016/j.jvolgeores.2021.107370'
EQUATION='https://publications.iodp.org/proceedings/376/102/376_102.html'
FIA=[
 (2,1,16,-0.7,0.2,1.2,268,6),
 (2,2,15,-0.4,0.1,0.8,256,14),
 (2,3,6,-0.7,0,1.3,271,13),
 (13,1,11,-0.4,0.1,0.6,240,10),
 (10,1,9,-0.5,0.1,0.9,267,6),
 (2,4,15,-0.8,0.1,1.4,'',''),
 (3,1,13,-0.8,0.1,1.4,'',''),
 (11,1,3,0.7,0.1,1.2,'',''),
 (13,2,6,-0.4,'-',0.7,'',''),
 (14,1,4,0,0,0,'','')]
def salt(d):
    # Positive *depression*, not the signed temperature. IODP 376 Eq. 2.
    if d<0 or d>21.2:raise ValueError('Outside ice melting calibration')
    return round(1.78*d-.0442*d*d+.000557*d**3,5)

def assemblages():
    for row,(frag,n,count,tm,sd,sal,th,sdth) in enumerate(FIA,1):
        core=row<=5
        sign=tm>0
        status='Sign conflict · hold' if sign else 'Rounded ranges overlap'
        if not sign:
            low=salt(max(0,-tm-.05))
            high=salt(-tm+.05)
            if low>sal+.05 or high<sal-.05:status='Review mean and rounding'
        yield dict(sample='GEC 261',mineral='Quartz',row=row,fragment=frag,fia=n,zone='Core' if core else 'Rim',
            type=1 if core else 2,number_of_FI=count,Tmi_C=tm,Tmi_sd_C=sd,reported_wt_pct_NaCl_eq=sal,
            Th_C=th,Th_sd_C=sdth,from_rounded_mean='' if sign else salt(-tm),
            rounding_low='' if sign else low,rounding_high='' if sign else high,review=status,
            negative_sign_trial=salt(tm) if sign else '',equation=EQUATION,
            method='FLUID INC. USGS-type stage, Lille · Bodnar (1993)',
            limit='Printed FI count. Only two-phase inclusions used for rim Tmi. No rim Th.' if not core else
                  'Mean per assemblage. No individual ice or homogenization readings.',
            locator=f'Tables V-2 and 2 · row {row} · fragment {frag} FIA {n}',thesis=link('thesis.pdf',163),
            paper=link('haut.pdf',27),doi=DOI)

def gases():
    for typ,analyte,reading,unit,method,locator,limit in [
      ('LV, first','Ice melting → NaCl equivalent','−1.1 → 1.9','°C → wt%','Freezing','467–470','Two readings only. No individual IDs or FIA allocation.'),
      ('LV, second','Ice melting → NaCl equivalent','−2.3 → 3.8','°C → wt%','Freezing','467–470','Not representative of the whole vein.'),
      ('Dark vapour','CO₂ detected','75','% of inclusions reported','Raman','471–474','Number analysed not stated. This percentage describes detections, not composition.'),
      ('Dark vapour','CO₂ doublet','1285.59 / 1388.38','cm⁻¹','Raman','Fig. 11','Peak spacing 102.79 cm⁻¹. Do not impute H₂S to this spectrum.'),
      ('Dark vapour','CO₂ density','0.03–0.13','g/cm³','Doublet calibration','483–489','Estimate partly below the quoted 0.1–1.24 calibration interval.'),
      ('One dark inclusion, 25 µm','H₂S','3–4','mol% estimated','Raman peak areas','474–475 and 490–492','One detection at 600 s. No bulk concentration follows.'),
      ('Single-phase vapour','CH₄ and H₂O','Not detected','','Raman','475–476','No quantitative upper limits.'),
      ('Single-phase vapour','N₂','At or below air signal','','Raman','475–476','No sample-specific detection.'),
      ('Rare LV','CO₂ vapour and H₂O liquid','Detected','','Raman','476–478','No link to a particular freezing measurement.'),
      ('Clear liquid','H₂O band','3000–3600','cm⁻¹','Raman','478–479','No concentration reported.')]:
        late=locator in ('Fig. 11','483–489','474–475 and 490–492')
        yield dict(sample='GEC 285',host='Banded quartz',phase=typ,analyte=analyte,value_as_reported=reading,unit=unit,
                   method=method,instrument='FLUID INC. USGS-type stage' if method=='Freezing' else
                   'Horiba Jobin Yvon HR 800 UV · 532 nm · 180–600 s',
                   locator=locator,limit=limit,paper=link('haut.pdf',31 if late else 30),
                   thesis=link('thesis.pdf',166 if late else 165),doi=DOI)

# Oxides by Table 1 row, wt%. Preserve trailing zeros and printed totals.
OXIDES="""SiO2 31.89 31.52 32.96 31.99 35.63 35.13
TiO2 0.03 0.00 0.01 0.03 0.11 0.14
Al2O3 16.60 15.75 16.77 15.98 20.02 19.86
FeO 20.62 19.10 16.43 17.99 2.50 2.97
MnO 0.66 0.53 0.64 0.58 0.47 0.54
MgO 16.82 18.18 20.54 18.04 27.02 29.31
CaO 0.66 0.48 0.44 0.65 0.31 0.23
Na2O 0.10 0.02 0.07 0.03 0.04 0.07
K2O 0.02 0.07 0.06 0.04 0.32 0.13
Total 87.39 85.66 87.92 85.34 86.41 88.37
CaO+Na2O+K2O 0.78 0.57 0.57 0.72 0.79 0.43"""
def chlorites():
    for i,(sample,spot) in enumerate(zip((236,236,237,237,270,270),(1,2,5,6,7,9)),1):
        fields={line.split()[0]:line.split()[i] for line in OXIDES.splitlines()}
        yield dict(sample='GEC '+str(sample),spot='z'+str(spot),mineral='Chlorite',basis='Solid · oxide wt%',**fields,
                   sum_rounded=round(sum(float(v) for v in list(fields.values())[:9]),2),
                   locator=f'Tables V-1 and 1 · z{spot}',method='CAMECA SX 100 · Lille · 15 nA · 15 kV · 1 µm',
                   paper=link('haut.pdf',21),thesis=link('thesis.pdf',158),doi=DOI)

def specimens():
    for k,n1,n2,w1,w2,context in [
      (261,52,'03.45',34,'33.34','Euhedral quartz in a brecciated N70 fracture, dip 80° SE'),
      (285,51,'59.29',34,'37.40','Banded quartz vein, N70 fracture, dip 70° SE'),
      (236,52,'04.03',34,'30.34','Chlorite-bearing rock. Location shared with 237.'),
      (237,52,'04.03',34,'30.34','Chlorite-bearing rock. Location shared with 236.'),
      (270,52,'02.27',34,'35.27','Chlorite-bearing rock near a fracture')]:
        yield dict(sample='GEC '+str(k),area='North Grande-Anse · Terre-de-Haut · Guadeloupe',context=context,
                   north=f'15°{n1}′{n2}″',west=f'61°{w1}′{w2}″',lat=round(15+n1/60+float(n2)/3600,7),
                   lon=round(-61-w1/60-float(w2)/3600,7),locator='Fig. 2 · lines 136–137 · O = west',
                   paper=link('haut.pdf',8),thesis=link('thesis.pdf',148),doi=DOI)

def history():
    for item,evidence,early,late,limit,p,t,loc in [
      ('Core → rim','Texture','Fragment 2 · FIA 1–3 → FIA 4','Same','Zoning in GEC 261. Numbers do not order the three core assemblages.',26,162,'Figs. V-9C and 9C · lines 401–410'),
      ('Rim temperature','Inference','Below 70 °C','Below 50 °C','No rim homogenization temperature measured.',28,163,'V.4.3.1 and lines 418–424, 439–446'),
      ('Banded quartz temperature','Inference','Below 70 °C','Below 50 °C','GEC 285. No paired temperature measurement for the H₂S signal.',31,166,'Fig. V-11 discussion and lines 490–494'),
      ('Low-temperature pair','Unordered','2a and 2b','3a and 3b','Separate structures. No order between GEC 261 rim and GEC 285.',41,172,'Chapter V and lines 687–698'),
      ('Chlorite timing','Preferred interpretation','During cooling','Hot quartz → chlorite → two cool fluids','Model for the area. The chlorites are separate samples.',42,172,'Chapter V and lines 701–708'),
      ('Chlorite timing','Alternative','Chlorite before hot quartz','Same','Earlier pervasive alteration is explicitly considered.',42,172,'Chapter V and lines 710–713'),
      ('Water source','Interpretation','Mainly meteoric','Meteoric to mixed seawater and freshwater','A proposed source range. No mixing ratio established for this sample.',42,173,'Chapter V and lines 717–720'),
      ('Banded quartz','Association','Hematite laminae near three FIAs','Same','Proximity is not an order between hematite and quartz.',30,164,'Figs. V-10 and 10 · lines 454–465')]:
        yield dict(subject=item,evidence=evidence,interpretation_2019=early,interpretation_2021=late,
                   limit=limit,locator=loc,paper=link('haut.pdf',p),thesis=link('thesis.pdf',t) if t else '',doi=DOI)

def build():
    sites,maps=locations()
    return dict(sites=sites,maps=maps,approvals=list(approvals()),leads=list(leads(sites)),samples=list(specimens()),
                groups=list(assemblages()),gases=list(gases()),chlorite=list(chlorites()),history=list(history()))

def register(put,table):
    data=build()
    for name,items in data.items():
        table('Vugg-Antilles-'+name+'.csv',items)
    for r in data['sites']:
        entrance=r['kind']=='Entrance'
        put(r['site'],'DMQ',r['lon'],r['lat'],'Dominica',r['label'],r['label']+('' if entrance else ' · quarry symbol'),
            'Operational in 2019 report' if entrance else '2016 plan · status unspecified',
            r['commodity'],'','Quarry',r['source'],r['commodity'],file=r['file'],locator=r['locator'],
            position='Reported entrance, not working face' if entrance else 'Approximate symbol centre · NAD83 map · no survey accuracy claimed',
            references='TYPSA · June 2019' if entrance else 'Government of Dominica · NPDP · Dillon Consulting · 2016',
            dm=r['site'])
    return data

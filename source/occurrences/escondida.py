"""Escondida veins and inclusions, Riveros et al. 2015, printed pp. 215–218."""
import hashlib
import re
from pathlib import Path
import pypdfium2 as pdf

from chile import MAIN,NORTE,GEOD
from inventory_inputs import INPUTS

R='chile/riverosapi.pdf'
W='chile/williams03.pdf'
HOST={'IF35-85A':'mostly Q1 · deeper early and transitional veins · opaque daughters',
      'IF35-85B':'mostly Q2 · all vein types · no daughter crystals',
      'IF20H':'mainly Q1 · shallow early veins · halite bearing',
      'IF90':'mainly Q1 · shallow early veins · vapor rich',
      'IF20':'Q3 · all vein types · liquid rich'}
# Row groups and non-detections are not individual trapped fluids.
PANELS=[
    ('IF35-85A','early and transitional','Fe 2.4% Cu 0.5% Mn 0.4% Zn 0.3%'),
    ('IF35-85A','transitional','Mo 0.17%'),
    ('IF35-85A','early','Mo below-detection'),
    ('IF35-85B','all vein types','Zn 1% Cu 0.5% Fe 0.1% Mo undetected'),
    ('IF20H','coexisting brine','Fe 12.5% Zn 2% Mn 2% Cu 0.7% Pb 0.3% Mo 620ppm'),
    ('IF90','coexisting vapor','Cu 1% Fe 0.3%'),
    ('IF20','all vein types','Cu 610ppm Mo 580ppm Zn 670ppm Mn 410ppm Pb 180ppm')]
EVENTS=[
    (2,'3.1','Quartz Q1','Quartz Q2','overgrowth','Zoned Q2 grows over anhedral Q1, which commonly lines the earlier vein walls.'),
    (2,'3.1','Quartz Q1 and Q2','Quartz Q3','fracture fill','Q3 fills fractures through both older generations.'),
    (2,'3.1','Dissolution of Q1 and Q2','Quartz Q3','void fill','Q3 also occupies spaces left by dissolution.'),
    (2,'3.1','Quartz Q3','Sulfides','association','The authors describe shared crystal boundaries. Internal order stays open.'),
    (3,'4.2','Cu–Fe sulfide veins','Molybdenite veins','crosscutting','Mo-rich veins cut Cu–Fe sulfide veins. This constrains vein order.'),
    (3,'4.3','Cooling','Late Mo-rich pulse','interpretation','The authors invoke cooling for ore deposition and a distinct late pulse for molybdenite.')]
# Figure 3, native raster width, low/high axis x pixels, end exponents,
# black line and red line for IF90 and IF20H. Keep both marks unnamed.
FIG3=[
    ('a','Fe',612,16,577,2,6,200,225,438,450),
    ('b','Zn',595,10,556,0,6,231,277,385,404),
    ('c','Pb',629,19,571,0,5,225,267,408,416),
    ('d','Mn',632,34,581,2,6,105,182,323,353),
    ('e','Mo',631,33,594,-1,5,168,240,306,388),
    ('f','Cu',629,36,582,1,6,241,366,333,351)]

def text(d,p):
    return ' '.join(d[p-1].get_textpage().get_text_bounded().split())

def receipt(file,p):
    return dict(file=file,page=p,url=INPUTS[file]+'#page='+str(p),sha256=hashlib.sha256(Path(file).read_bytes()).hexdigest())

def chemistry():
    with pdf.PdfDocument(R) as d:
        assert '80 fluid inclusions' in text(d,1) and '143 texturally' in text(d,1)
        section=text(d,2).split('3.3 Chemical')[1].split('4 Discussion')[0]
    data=[]
    for key,scope,values in PANELS:
        tokens=values.split()
        for element,value in zip(tokens[::2],tokens[1::2]):
            m=re.fullmatch(r'([\d.]+)(%|ppm)',value)
            number,unit=m.groups() if m else ('','')
            data.append(dict(family=key,scope=scope,host=HOST[key],element=element,printed=number,
                unit=unit,flag='' if m else value,ppm_if_mass_basis=round(float(number)*(10000 if unit=='%' else 1)) if m else '',
                method='LA-ICP-MS',locator='Riveros et al. 2015 · p. 216 §3.3 · '+key,**receipt(R,2)))
    actual=re.findall(r'\[([\d.]+)\s*(%|ppm)\]',section)
    assert [(a['printed'],a['unit']) for a in data if a['printed']]==actual
    assert 'below detection limits in early veins' in section and 'Mo was not detected' in section
    return data

def plots():
    # Axis interpolation only. A two-pixel perturbation is a reading sensitivity,
    # not a confidence interval on analyses.
    result=[]
    def line(p,fig,k,unit,family,width,x0,x1,v0,v1,label,x,log=False):
        def value(i):
            v=v0+(v1-v0)*(i-x0)/(x1-x0)
            return round(10**v if log else v,3)
        result.append(dict(figure=fig,variable=k,unit=unit,family=family,width_px=width,
            axis='log10' if log else 'linear',axis_x0=x0,axis_x1=x1,axis_v0=v0,axis_v1=v1,mark=label,x_px=x,
            estimate=value(x),minus2px=value(x-2),plus2px=value(x+2),**receipt(R,p)))
    for f,coords in [('IF20H',[233,286]),('IF35-85A',[178,83]),('IF35-85B',[136,77]),('IF20',[84,79])]:
        line(2,'1','homogenization','°C',f,323,25,304,200,600,'black',coords[0])
        line(2,'2','salinity','% NaCl eq',f,367,64,346,0,70,'black',coords[1])
    for letter,k,w,lo,hi,a,b,x,y,z,t in FIG3:
        for f,black,red in [('IF90',x,y),('IF20H',z,t)]:
            for label,pixel in [('black',black),('red',red)]:
                line(4,'3'+letter,k,'ppm',f,w,lo,hi,a,b,label,pixel,True)
    return result

def study(items,table):
    sel={a['id_instalacion']:a for a in items if a['id_faena']=='140010'}
    main,norte=sel[MAIN],sel[NORTE]
    assert len(sel)==2 and main['decision']=='mapped' and norte['decision']!='mapped'
    az,_,gap=GEOD.inv(main['x'],main['y'],norte['x'],norte['y'])
    assert 810<gap<830 and norte['y']<main['y']
    with pdf.PdfDocument(W) as d:
        assert '5 km north of the Escondida mine' in text(d,1)
    textures=[dict(a=a,b=b,relation=rel,ordered='no' if rel in ('association','interpretation') else 'yes',
              reading=note,locator=f'Riveros et al. 2015 · p. {214+p} §{sec}',**receipt(R,p))
              for p,sec,a,b,rel,note in EVENTS]
    material=chemistry()
    figures=plots()
    comparison=dict(main=MAIN,norte=NORTE,metres=round(gap,1),bearing=round(az%360,1),
        easting_delta=norte['utm_este_instalacion']-main['utm_este_instalacion'],
        northing_delta=norte['utm_norte_instalacion']-main['utm_norte_instalacion'],
        locator='Williams 2003 · first paragraph',reported='~5 km north',**receipt(W,1))
    for tag,rows in [('fluids',material),('growth',textures),('plots',figures),('pits',[comparison])]:
        table('Vugg-Chile-'+tag+'.csv',rows)
    return dict(material=material,textures=textures,figures=figures,pits=comparison)

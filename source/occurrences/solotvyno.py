"""Solotvyno working references and the separate Carpathian inclusion record."""
from pathlib import Path
import hashlib
import re
import numpy as np
import pypdfium2 as pdf
from inventory_inputs import INPUTS

DIR='poland/'
G='agh225.pdf'
S='solo.pdf'
B='bgs20.pdf'
L='lubin11.pdf'
def reference(f,n):
    name=DIR+f
    return dict(file=name,page=n,url=INPUTS[name]+'#page='+str(n),
                sha256=hashlib.sha256(Path(name).read_bytes()).hexdigest())
def page(f,n):
    with pdf.PdfDocument(DIR+f) as doc:
        return ' '.join(doc[n-1].get_textpage().get_text_bounded().split())

# Centers in Stoeckl et al. 2020, Figure 1, embedded raster (1496 by 1432).
DOTS={7:(826,674),8:(722,818),9:(919,516)}
LONG=[179,371,564,757,950,1143,1335]
LAT=[293,581,868,1155]
MINES=[('Kristina',1778,1781),('Albert',1781,1789),('Kunigunda',1789,1905),
       ('Nicholas',1789,1905),('Joseph',1804,1850),('Old Louis',1804,1810),
       ('Francis',1809,1953),('New Louis',1886,2007),('Mine 9',1975,2008),('Mine 10','','')]
def workings():
    s=page(S,4).split('Table 1. Summary')[1]
    assert 'has never worked' in s and 'abandoned after flooding in 2010' in page(B,3)
    xfit=np.polyfit(LONG,np.arange(3030,3211,30),1)
    yfit=np.polyfit(LAT,np.arange(3480,3389,-30),1)
    sites=[]
    for n,(name,first,last) in enumerate(MINES,1):
        assert name in s and (not first or str(first)+' '+str(last) in s)
        r=dict(mine=n,name=name,start=first,completion=last,site='',x='',y='',lon='',lat='',
               decision='relative map only' if n<7 else 'never worked' if n==10 else 'mapped area reference',
               locator='Szűcs et al. 2021 · table 1 and fig. 3d',**reference(S,4),
               map_url=reference(B,2)['url'],map_sha256=reference(B,2)['sha256'])
        if n in DOTS:
            x,y=DOTS[n]
            r.update(site='SLT-'+str(n),x=x,y=y,lon=round(23+np.polyval(xfit,x)/3600,5),
                     lat=round(47+np.polyval(yfit,y)/3600,5))
        sites.append(r)
    return sites

# Unpaired determinations and authors' means in g/L, not reconstructed inclusion vectors.
CHEM=[
 ('14','16.8 18.7 17.8','55.1 61.5 58.3','37.5 40.4 39.0'),
 ('15','10.9 13.1 12.0','36.2 31.9 34.1','27.1 23.5 25.3'),
 ('18','13.3 14.4 13.9','41.6 36.1 38.9','27.9 27.2 27.6'),
 ('27','14.5 16.4 15.5','42.6 46.8 44.7','29.4 32.7 31.1'),
 ('28','16.9 18.3 17.6','52.0','35.8 38.9 37.4'),
 ('1','10.2 10.9 12.3 11.1','29.6 33.1 34.6 32.4','20.9 22.0 24.3 22.4')]
def chemistry():
    results=[]
    t=page(G,15)
    s=page(G,6).split('Solotvyno, mine no. 9')[1]
    assert 'Mukachevo, borehole 6-T 1' in page(G,7)
    def add(n,e,kind,v,source,where,pg,site='SLT-9'):
        results.append(dict(site=site,sample=n,ion=e,category=kind,g_L=v,
            method='ultramicrochemical analysis',source=source,locator=where,**reference(G,pg)))
    for n,*values in CHEM:
        assert n=='1' or re.search(r'\b'+n+r' (?:Sól|Niestandardowa)',s)
        group=[]
        for el,raw in zip(('K','Mg','SO4'),values):
            vals=raw.split()
            avg=vals.pop() if len(vals)>1 else ''
            group.append('; '.join(vals)+(' ('+avg+')' if avg else ''))
            for j,v in enumerate(vals):
                add(n,el,'primary determination',v,'Table 3','row '+n+' · '+el+' · '+str(j+1),15,
                    'Mukachevo 6-T' if n=='1' else 'SLT-9')
            if avg:add(n,el,'printed mean',avg,'Table 3','row '+n+' · '+el+' · parentheses',15,
                       'Mukachevo 6-T' if n=='1' else 'SLT-9')
        assert n+' '+' '.join(group) in t
    for el,raw in zip(('K','Mg','SO4'),['10.9','21.1','6.6']):
        assert raw+' g/l' in t.split('epsomite')[1]
        add('27',el,'secondary',raw,'Prose','irregular inclusion · clear halite',15)
    for v in ('22.7','27.1'):
        assert v+' g/l' in page(G,13)
        add('27','Mg','reclassified secondary',v,'Prose','low Mg · reinterpretation on p. 259',13)
    assert '17.5 g/l' in t and '16.0 g/l i 14.1 g/l' in page(G,16)
    add('28','SO4','questioned primary','17.5','Prose','last paragraph',15)
    for v in ['16.0','14.1','15.1']:
        add('28','SO4','secondary mean' if v=='15.1' else 'secondary',v,'Prose','opening paragraph',16)
    comparison=page(G,14)
    for site,count,ions in [('Wieliczka','25','6.8 20.0 13.2'),('Bochnia','2','5.4 22.2 13.8'),
         ('Solotvyno','7','15.5 28.5 36.5'),('Solotvyno','5','15.5 45.6 32.1'),
         ('Mukachevo','17','9.5 18.0 20.0'),('Mukachevo','1','11.1 32.4 22.4')]:
        assert site+' ('+count+') '+ions in comparison
        for el,v in zip(('K','Mg','SO4'),ions.split()):
            add('',el,'compiled mean',v,'Table 2',site+' ('+count+')',14,site)
    assert 'mean 15.4 45.6 32.1' in t
    for el,v in zip(('K','Mg','SO4'),('15.4','45.6','32.1')):
        add('',el,'pooled mean',v,'Table 3','Solotvyno · mean',15,'Solotvyno')
    return results

EVENTS=[
 (G,7,'SLT-9','14','Fig. 4a–b','order','Chevron growth','Dissolution','One or both growing tips were dissolved.'),
 (G,7,'SLT-9','14','Fig. 4b','interpretation','Growth zoning','Probable fracture fill','Elongate inclusions share an orientation across zones.'),
 (G,7,'SLT-9','14','Fig. 4b','context','Recrystallized clear halite','Secondary inclusions','Large cubic and irregular inclusions occur in this altered fabric.'),
 (G,9,'SLT-9','34','Fig. 5a','interpretation','Small inclusions','Coalescence','The authors infer migration and merging from the clear halos.'),
 (G,9,'SLT-8','3','Fig. 5b–c','context','Hopper wall','Recrystallized host','Larger inclusions lie outside the preserved hopper wall. No Table 3 ion data for this sample.'),
 (G,10,'SLT-9','29','Fig. 6','context','Growing halite','Mixed rhythms','Growth bands record more than one pattern.'),
 (G,17,'SLT-9','14','p. 261 opening paragraph','order','Nine rhythms at 400–550 µm','Four at 250–1,150 µm','A daily interpretation relies on modern analogues. Individual bands have no chemical key.'),
 (G,8,'Mukachevo 6-T','1','p. 252 final paragraph','interpretation','Trapping','Heating after deposition','The authors relate the tiny gas bubbles to later heating.'),
 (L,1,'Lubin district','','p. 1226 left column','context','Calcite veins and cavity fills','Aqueous inclusions','Three mines are pooled. The abstract reports no per-mine ion concentrations.'),
 (L,1,'Lubin district','','p. 1226 left column','order','Host growth','Late cracking','Secondary inclusions occur in late cracks. No mine-specific isotope or chemistry assignment.')]
def study(table):
    sites=workings()
    fluids=chemistry()
    events=[dict(site=k,sample=sample,locator=where,kind=kind,a=a,b=b,reading=msg,**reference(f,p))
            for f,p,k,sample,where,kind,a,b,msg in EVENTS]
    table('Vugg-Carpathian-fluids.csv',fluids)
    table('Vugg-Carpathian-growth.csv',events)
    table('Vugg-Solotvyno.csv',sites)
    return dict(sites=sites,fluids=fluids,events=events)

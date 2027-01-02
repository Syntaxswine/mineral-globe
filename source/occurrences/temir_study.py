"""Delbegetey emeralds and Pre-Ural calcite. Preserve the print record before testing it."""
from itertools import product
from fractions import Fraction as F
import hashlib
# Gavrilenko et al. (2006), Mineralogical Magazine, p. 165, Table 3. Underscores are blank cells.
fields='key n type TmCO2 TmIce TmClathrate ThCO2 ThTotal Vvap salinity density H2O Na Cl CO2 CH4'.split()
raw="""I-1 8 P1 _ -3.0 _ _ 408 67 5.01 0.50 0.970 0.015 0.015 _ _
I-2 4 P1 -56.9 -4.3 4.6 18.5 416 75 9.65 0.40 0.756 0.025 0.025 0.184 0.009
I-3 4 P2 -56.8 -3.9 5.6 17.5 398 72 8.10 0.42 0.787 0.021 0.021 0.163 0.007
I-13 8 PS1 _ -2.8 _ _ 410 88 4.70 0.49 0.972 0.014 0.014 _ _
I-10 6 PS2 _ -2.6 _ _ 415 68 4.38 0.46 0.974 0.013 0.013 _ _
II-1 10 PS2 _ -3.7 _ _ 414 84 6.08 0.51 0.962 0.019 0.019 _ _
II-2 6 PS2 _ -2.4 _ _ 405 86 4.06 0.49 0.974 0.013 0.013 _ _
III-1 11 PS2 -56.7 -3.5 7.5 22 418 70 4.88 0.45 0.794 0.013 0.013 0.176 0.005
I-14 7 PS3 _ -5.1 _ _ 417 89 8.12 0.55 0.950 0.025 0.025 _ _"""
def inclusions():
 for s in raw.splitlines():
  yield dict(zip(fields,[''if x=='_'else x for x in s.split()],strict=True))
def bounds(t):
 # Fractions keep all endpoints exact. Pair one printed Na with one Cl.
 assert t['Na']==t['Cl']
 x=[F(t[k])for k in ('H2O','Na','CO2','CH4')if t[k]]
 weight=[1,2,1,1][:len(x)]
 limits=[(v-F('0.0005'),v+F('0.0005'))for v in x]
 def pct(z,bulk=False):
  s=F('58.44')*z[1]
  w=F('18.01528')*z[0]
  gas=(F('44.01')*z[2]+F('16.043')*z[3])if bulk and len(z)==4 else 0
  return 100*s/(w+s+gas)
 # Positive denominator. Extrema on the intersection of the box with exact closure occur at vertices.
 box=list(product(*limits));vertices=set()
 for v in box:
  for j,c in enumerate(weight):
   p=list(v);p[j]+=(1-sum(a*b for a,b in zip(v,weight)))/c
   if limits[j][0]<=p[j]<=limits[j][1]:
    assert sum(a*b for a,b in zip(p,weight))==1
    vertices.add(tuple(p))
 assert vertices
 def fmt(v):return f'{float(v):.5f}'
 def test(points,bulk=False):
  values=[pct(v,bulk)for v in points]
  a,b=min(values),max(values)
  v=F(t['salinity'])
  return fmt(a),fmt(b),'Outside'if v+F('0.005')<a or v-F('0.005')>b else'Overlaps'
 a,b,c=test(box)
 lo,hi,res=test(vertices)
 mass=test(vertices,True) if len(x)==4 else ['','','']
 return dict(key=t['key'],salinity=t['salinity'],shown_sum=fmt(sum(v*k for v,k in zip(x,weight))),water_salt_pct=fmt(pct(x)),
  box_low=a,box_high=b,box_test=c,closed_low=lo,closed_high=hi,closed_test=res,vertices=len(vertices),
  gas_inclusive_pct=fmt(pct(x,True))if len(x)==4 else'',gas_low=mass[0],gas_high=mass[1],gas_test=mass[2])
# Bins read from the printed axis. Do not assign a bin edge to an individual inclusion.
# Figure, embedded image xref, host area, first bin edge in tenths of a degree, step, counts, x0, pitch, pixels per count.
hist=[
 ('2a',35,'Dombar Hills',-75,3,'313110000100133',76,37.1,64),
 ('2b',37,'Dombar Hills',760,20,'100000003040324',80,36.9,47),
 ('3a',43,'Alexandrovka',-33,3,'10000014232',81,50.7,44),
 ('3b',45,'Alexandrovka',900,150,'30000121141',81,50.7,50)]
def frequency():
 for fig,ref,where,start,dx,h,x0,pitch,dy in hist:
  assert sum(map(int,h))==(17 if fig[0]=='2'else 13)
  for i,v in enumerate(h):
   yield dict(key=fig+'-'+str(i+1),fig=fig,area=where,variable='Tf'if fig[1]=='a'else'Th',left_to_right=i+1,
    low_C=f'{(start+i*dx)/10:g}',high_C=f'{(start+(i+1)*dx)/10:g}',count=int(v),pdf_page=int(fig[0]),xref=ref)
def textures():
 rows=[
 ('emerald',2,'Geological setting · p. 160','Porphyritic biotite granite','Leucocratic biotite granite','Relative age in the source.'),
 ('emerald',2,'Geological setting · p. 160','Leucocratic biotite granite','Aplite veins','Crosscutting.'),
 ('emerald',2,'Geological setting · p. 160','Carboniferous sandstone','Granite intrusion','Contact metamorphism produced hornfels.'),
 ('emerald',2,'Geological setting · p. 160','Wall-rock alteration','Branching vein system','Authors link these stages. No internal order assigned to quartz, muscovite, tourmaline, fluorite and beryl.'),
 ('emerald',3,'Morphology · p. 161','Prism and bipyramidal faces','Pits and furrows','Dissolution on pre-existing faces. Relation to PS3 unresolved.'),
 ('emerald',9,'Fluid inclusions · p. 167 and Fig. 7','Trapped mica particles','P1 growth-zone trapping','Local association. The particles need only have existed at trapping.'),
 ('emerald',9,'Fluid inclusions · p. 167','P1','P2','Possible later primary trapping. Neither a demonstrated order nor an assignment to a specific P1 row.'),
 ('emerald',9,'Fluid inclusions · pp. 167–168 and Fig. 8','Growth zones','PS3 healed fractures','Crosscutting. Could still be during crystal growth. PS1 and PS2 differ by orientation, without a demonstrated order.'),
 ('eng',3,'Dombar Hills · p. 30','Fractures in limestone','Calcite healing','Mono- and two-phase inclusions in healed fractures. Individual host spots unspecified.'),
 ('eng',3,'Alexandrovka · p. 30','Fractures in limestone','Calcite healing','Mono- and two-phase inclusions in healed fractures. The Akzhar quarry mention alone cannot locate these samples.')]
 for i,(doc,page,section,first,last,limit)in enumerate(rows,1):
  yield dict(key='KZ-'+str(i),source=doc+'.pdf',page=page,locator=section,earlier=first,later=last,limit=limit)
def generate(table):
 a=list(inclusions())
 assert sum(int(t['n'])for t in a)==64 and len(a)==9
 table('emerald',a)
 table('salinity',map(bounds,a))
 table('bins',frequency());table('textures',textures())
def originals(d,table):
 import fitz,numpy as np
 f=fitz.open(d/'emerald.pdf')
 w=f[6].get_text('words')
 loc=[]
 for row in inclusions():
  x,=[u[0]for u in w if u[4]==row['key']]
  found=[a for a in w if abs(a[0]-x)<1.5]
  grid=[611,575,544,505,476,447,413,382,352,296,233,188,156,124,92,60]
  cells={}
  for t in found:
   j=min(range(len(grid)),key=lambda i:abs(grid[i]-t[1]))
   assert abs(grid[j]-t[1])<10 and j not in cells,t
   cells[j]=t
  for j,name in enumerate(fields):
   u=cells.get(j)
   value=u[4].strip('()').replace('ÿ','-')if u else''
   assert row[name]==value,(row['key'],name,value)
   loc.append(dict(key=row['key'],column=name,value=value,raw=u[4]if u else'',box_points=' '.join(f'{b:.3f}'for b in u[:4])if u else''))
 table('cells',loc)
 f=fitz.open(d/'eng.pdf')
 bars=[]
 for fig,ref,where,start,dx,h,x0,pitch,dy in hist:
  pm=fitz.Pixmap(f,ref)
  arr=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,pm.n)
  height=(arr[:,:,2].astype(int)-arr[:,:,0]>60).sum(axis=0)
  for i,v in enumerate(h):
   x=round(x0+i*pitch)
   seen=int(height[x])
   assert abs(seen-dy*int(v))<=3,(fig,i,seen,v)
   bars.append(dict(key=fig+'-'+str(i+1),image=ref,x=x,height_px=seen,pitch_y=dy,count=round(seen/dy)))
 table('heights',bars)
 files={'emerald':[1,2,3,4,7,9,10,11,12,13],'eng':[1,2,3,4],'kuz':[1,17,113,120],'kuz22':[1,2,5],'basin':[1,2,17],'kost':[13,18,41]}
 pages=[]
 for name,nums in files.items():
  with fitz.open(d/(name+'.pdf'))as f:
   for i in nums:
    p=f[i-1]
    sha=lambda a:hashlib.sha256(a).hexdigest()
    pages.append(dict(file=name+'.pdf',page=i,engine='PyMuPDF '+fitz.VersionBind,grayscale_144dpi=sha(p.get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False).samples),
     extracted_text=sha(' '.join(p.get_text().split()).encode())))
 table('pages',pages)

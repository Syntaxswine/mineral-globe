"""Eastern Southern Espinhaço · keep four different observation units distinct."""
import math,re
from collections import Counter

# Table 2 (accepted manuscript p44). These are method flags, not counts.
context={
 'Vp1':('Piçarrão-Liberdade','s31','Quartz · Qtz1','1 S -|2 PS TL'),
 'Vp2':('Piçarrão-Liberdade','s01, s03','Quartz · Qtz2','1 PS TL|1 S -'),
 'Vpe':('Piçarrão-Liberdade','s47','Quartz · Qtz3','1 PS TL|1 S -'),
 'Vmi':('Morro Escuro','s07','Quartz · Qtz1a','1 PS T|2 PS TL'),
 'Vms':('Morro Escuro','s08','Quartz · Qtz1a','1 PS T|2 PS TL'),
 'Vb':('Ponte da Raiz','Be1','Beryl','2a P T|2b PS T|2c PS T')}
# Earlier and later only within the stated relation. Page locators are for the accepted version.
events=[
 ('PLD',12,'Kenomagnetite I','Martite I','Relicts and oxidation','§4.1, Fig. 4 and PDF 25. Martite preserves the earlier crystal shape.'),
 ('PLD',12,'Martite I','Granoblastic hematite','Overprint','Figs. 4c–d and PDF 13, 26. Compact ore can preserve martite without this step.'),
 ('PLD',26,'Granoblastic hematite','Tabular hematite','Recrystallization','See also PDF 12 and the explicit sequence at the top of PDF 27. Applies to high-grade bodies.'),
 ('PLD',13,'Magnetite II in Vp2','Martite II','Oxidation','§4.1, Figs. 4e, 5, 6a. Kenomagnetite II survives inside martite II. A separate branch.'),
 ('PLD',13,'Itabirite foliation','Vp2','Cross-cut','§4.1.2. Discordant quartz and martite vein.'),
 ('PLD',13,'Vp1 · Qtz1','Vp2 · Qtz2','Authors’ relative age','§4.1.2. Vp1 folds with banding. Vp2 cuts foliation. The authors infer order from structures. No direct intersection required.'),
 ('PLD',13,'Granite','Vpe · Qtz3','Cross-cut','§4.1.2. No Vp2 to Vpe age edge follows from this observation.'),
 ('PLD',11,'Metasedimentary sequence','Vpe · Qtz3','Cross-cut','§4.1. Quartz, K-feldspar and plagioclase in the cutting pegmatite. Their internal order is open.'),
 ('Morro Escuro',14,'Kenomagnetite I','Martite I','Relicts','§4.2. Local martitization along fractures or cleavage.'),
 ('Morro Escuro',14,'Kenomagnetite I','Granoblastic hematite','Overprint','§4.2. Restricted to altered lenses. The compact lenses can lack this overprint.'),
 ('Morro Escuro',14,'Granoblastic hematite','Tabular hematite','Overprint','§4.2. The authors also discuss recrystallization from kenomagnetite I on PDF 26.'),
 ('Guanhães',15,'Kenomagnetite I','Granoblastic hematite','Overprint','Opening lines continuing PDF 14. Local overprint in compact high-grade bodies at GNH.'),
 ('PLD and ME discussion',27,'Tabular hematite','Vein-hosted specular hematite','Authors’ relative age','§8, vein-hosted specular hematite. District interpretation only. No assigned inclusion assemblage.')]
# Independent reading from the printed columns in Table 3. Central values only here.
sal='1.5 12.7 4.96 12.7 3.06 2.74 1.23 27.6 27.6 27.6 27.5 26.5 27.2 27.2 27.4 27.5 3.55 4.03 9.34 26.8 26.9 26.6 26.6 4.55 26.9 4.18 26.9 9 7 14.97 7 28.7 29.2 28.7'.split()
th='190 244 144 260 160 145 152.7 315 310 305 315 329 373 315 323 270 156 156 348 290 340 310 300 157 250 140 230 235 230 130 220 320 315 315'.split()
def thermal(doc,url):
 out=[]
 for pg,cuts in [(46,[210,260,294,315,372,420,462,522,558,625,664,755]),(47,[210,260,294,315,385,440,480,534,568,618,682,755])]:
  words=doc[pg-1].get_text('words')
  for x,y,_,_,t,*_ in words:
   if not (260<x<292 and t.isdigit()):continue
   i=int(t)
   cells=[' '.join(z.replace('\uf0b1','±')for a,b,_,_,z,*_ in sorted(words) if abs(b-y)<4 and lo<=a<hi)for lo,hi in zip(cuts,cuts[1:])]
   phase,no,n,ice,clath,tm,tc,xc,total,hal,salt=cells
   assert no==t and phase in ('L-V','L-L-V','L-L-V-S')and n.isdigit(),cells
   assert salt.split()[0]==sal[i-1] and total.split()[0]==th[i-1],cells
   assert all(not q or re.fullmatch(r'-?[\d.]+(?: [±+] ?[\d.]+)?',q)for q in cells[3:]),cells
   vein=next(k for last,k in ((7,'Vp2'),(16,'Vp1'),(19,'Vpe'),(24,'Vmi'),(31,'Vms'),(34,'Vb'))if i<=last)
   place,samples,host,_=context[vein]
   out.append(dict(key='FIA-'+no,vein=vein,area=place,series=samples,host=host,phase=phase,assemblage=no,n=n,
    TmIce_C=ice,Tclath_C=clath,TmCO2_C=tm,ThCO2_C=tc,XCO2=xc,ThTot_C=total,TmHal_C=hal,NaCl_eq_wt_pct=salt,
    page=pg,y_pt=round(y,2),url=url(pg)))
 assert [int(o['assemblage'])for o in out]==[*range(8,17),*range(1,8),*range(17,35)]
 return out

def chemistry(doc,url):
 text=' '.join(doc[47].get_text().split())
 out=[]
 for block,vs in zip(text.split('Vmi Vms'),(('Vp1','Vp2','Vpe'),('Vmi','Vms')),strict=True):
  data=iter(block[block.index('Na 1 0'):].split())
  for el in 'Na K Ca Mg Mn Fe Cu Zn Sr Ag Ba Pb Li'.split():
   assert next(data)==el
   for v in vs:
    ratio=next(data)
    rsd,ppm,sd,n=('','','','')if ratio=='<LOD'else[next(data)for _ in range(4)]
    assert (not n)==(v in ('Vp2','Vmi') and el=='Li')
    if n:assert int(n)>0 and all(float(z)>=0 for z in (rsd,ppm,sd,ratio))
    place,samples,host,_=context[v]
    out.append(dict(key=v+'-'+el,vein=v,area=place,series=samples,host=host,type='1 · L-V'if v in ('Vp2','Vpe')else'2 · L-L-V-S',element=el,
     mass_ratio_Na=ratio,RSD=rsd,calculated_mean_ppm=ppm,sd_ppm=sd,n=n,page=48,url=url(48)))
  assert not list(data)
 return out

# Native image coordinates, zero-based pixel centres. Calibrate to the ticks.
scales=[
 (88,'K','Fe',104,.5,417,4,196,.2,37,1,(62,31,424,240)),
 (88,'Cu','Zn',113,.1,402,.7,466,.05,310,.25,(60,300,418,509)),
 (88,'Ca','Sr',77,.1,392,1,741,.001,568,.007,(63,560,418,769)),
 (90,'K','Ca',110,.5,423,4,188,.2,48,.8,(67,21,425,229)),
 (90,'Cu','Zn',123,.01,388,.05,456,.01,294,.04,(71,287,426,496)),
 (90,'Ca','Sr',86,.1,402,1,728,.001,554,.007,(72,548,426,756))]
def val(p,a,u,b,v):return u+(v-u)*(p-a)/(b-a)
def blobs(img,crop,pld,delta):
 import cv2,numpy as np
 x,y,w,h=crop
 b,g,r=cv2.split(img[y:h,x:w].astype(np.int16))
 if pld:
  masks=[('Vp1',r-np.maximum(g,b)>90+delta),('Vp2',b-np.maximum(r,g)>90+delta),('Vpe',np.maximum(np.maximum(b,g),r)<110+delta)]
 else:masks=[('ME',g-np.maximum(b,r)>54+delta)]
 for name,m in masks:
  _,labels,stats,centres=cv2.connectedComponentsWithStats(m.astype('uint8'))
  for i,((a,b0,ww,hh,size),(u,v))in enumerate(zip(stats,centres)):
   if i==0 or not(10<=size<=(28 if pld else 39) and 3<=ww<=7 and 3<=hh<=7 and abs(ww-hh)<=2):continue
   if min(a,b0,w-x-a-ww,h-y-b0-hh)<1:continue
   tag=name
   if not pld:
    level=np.median(g[labels==i])
    if 169<level<211:continue
    tag='Vmi'if level>=210 else'Vms'
   yield tag,float(u+x),float(v+y),int(size)
def plots(doc,url,sha):
 import cv2,numpy as np
 axes=[];marks=[];lost=[]
 for pg,X,Y,p,u,q,v,r,t,s,w,box in scales:
  fig=20 if pg==88 else 21
  key=str(fig)+'-'+X+'-'+Y
  xref=doc[pg-1].get_images()[0][0]
  raw=doc.extract_image(xref)['image']
  im=cv2.imdecode(np.frombuffer(raw,dtype=np.uint8),1)
  xs=abs((v-u)/(p-q));ys=abs((w-t)/(r-s))
  axes.append(dict(key=key,figure=fig,page=pg,xref=xref,jpeg_sha256=sha(raw),width=im.shape[1],height=im.shape[0],
    x=X,y=Y,px1=p,x1=u,px2=q,x2=v,py1=r,y1=t,py2=s,y2=w,x_2px=round(2*xs,7),y_2px=round(2*ys,7),url=url(pg)))
  a,b,c=[list(blobs(im,box,pg==88,dv))for dv in (0,-7,7)]
  for j,(tag,x,y,area)in enumerate(sorted(a,key=lambda z:(z[2],z[1])),1):
   def sep(z):return math.hypot(z[1]-x,z[2]-y)
   shifts=[min((sep(z)for z in group if z[0]==tag),default=99)for group in (b,c)]
   reason='Mask unstable'if max(shifts)>.65 else'Crowded'if any(1.0<sep(z)<6.5 for z in a+b+c)else''
   row=dict(key=key+'-'+str(j).zfill(3),panel=key,vein=tag,x_px=round(x,3),y_px=round(y,3),area_px=area)
   if reason:lost.append(dict(**row,reason=reason));continue
   marks.append(dict(**row,drift_px=round(max(shifts),4),x=X,y=Y,x_over_Na=round(val(x,p,u,q,v),6),y_over_Na=round(val(y,r,t,s,w),7),url=url(pg)))
 return axes,marks,lost

def test(t):
 out=[]
 for vein in context:
  a=[r for r in t if r['vein']==vein]
  b=[r for r in a if r['XCO2']]
  def num(r,k):return float(r[k].split()[0])
  def top(k):return ' '.join(r['key']for r in b if num(r,k)==max(num(u,k)for u in b))
  def span(k,group):return ' – '.join('%g'%f(num(r,k)for r in group)for f in (min,max))if group else''
  out.append(dict(key=vein,rows=len(a),n_sum=sum(int(r['n'])for r in a),CO2_rows=len(b),XCO2=span('XCO2',b),
   hottest_CO2_group=top('ThTot_C'),most_CO2=top('XCO2'),ThTot_C=span('ThTot_C',a),salinity=span('NaCl_eq_wt_pct',a)))
 return out

def analysis(d,table,sha,urls):
 import fitz
 doc=fitz.open(d/'gom.pdf')
 url=lambda p:urls['gom.pdf']+'#page='+str(p)
 veins=[]
 for v,(area,sample,host,flags)in context.items():
  for item in flags.split('|'):
   kind,timing,m=item.split()
   veins.append(dict(key='-'.join([v,kind,timing]),vein=v,area=area,samples=sample,host=host,kind=kind,
    fluid='Aqueous'if kind=='1'else'Aqueous-carbonic',timing={'P':'Primary','PS':'Pseudosecondary','S':'Secondary'}[timing],
    thermal='x'if'T'in m else'',laser='x'if'L'in m else'',page=44,url=url(44)))
 table('veins',veins)
 t=thermal(doc,url)
 table('thermal',t);table('tests',test(t))
 table('cells',chemistry(doc,url))
 table('growth',[dict(key='BR-'+str(i),place=a,page=p,earlier=e,later=l,basis=b,locator=h,url=url(p))for i,(a,p,e,l,b,h)in enumerate(events,1)])
 axes,marks,lost=plots(doc,url,sha)
 table('axes',axes);table('marks',marks);table('excluded',lost)
 checks=[]
 for p in [1,*range(10,16),*range(18,30),39,40,44,46,47,48,88,90]:
  im=doc[p-1].get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False)
  checks.append(dict(file='gom.pdf',page=p,engine=fitz.VersionBind,width=im.width,height=im.height,sha256=sha(im.samples),url=url(p)))
 table('study',checks)
 doc.close()

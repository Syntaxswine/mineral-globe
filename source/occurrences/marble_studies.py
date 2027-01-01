"""Printed positions in PDF points. Keep blanks, qualifiers, active column and row labels."""
import math,re
from collections import Counter
from decimal import Decimal as D
books={
 "tes.pdf": "https://eprints.whiterose.ac.uk/id/eprint/86159/1/Tesbihdere-2014.pdf",
 "kor.pdf": "https://eprints.whiterose.ac.uk/id/eprint/155997/8/clean%20Koru.pdf",
 "kis.pdf": "https://eprints.whiterose.ac.uk/id/eprint/155502/12/Kisladag-minerals-2020.pdf",
 "avan.html": "https://armsalt.am/about/ru"
}
def test(na,x,y):
 if not na or not x or not y:return 'blank',''
 if not all(re.fullmatch(r'[0-9]*\.?[0-9]+',z)for z in (x,y)):return 'qualified',''
 def interval(z):
  v=D(z);h=D('.5')*D(10)**v.as_tuple().exponent
  return v-h,v+h
 a,b=interval(na);c,d=interval(x);e,f=interval(y)
 return ('overlap'if a*c<=f and e<=b*d else'differs'),str(D(na)*D(x))
def analysis(d,table):
 import fitz
 fluid=[];thermal=[];cells=[]
 for short in ('tes','kor'):
  f=short+'.pdf';tes=short=='tes';page=15 if tes else 54;tp=11 if tes else 53
  doc=fitz.open(d/f)
  def words(j):return [((t[0]+t[2])/2,t[1],t[4])for t in doc[j-1].get_text('words')if t[0]>39]
  def line(w,y):return sorted((u,z)for u,v,z in w if abs(v-y)<2)
  w=words(tp);code=''
  for x,y,k in sorted(w,key=lambda t:t[1]):
   if not (tes and 454<y<698 and abs(x-117)<3 and k in ('P','S','PS')or not tes and 120<y<381 and abs(x-153)<4 and k in ('V','L-V')):continue
   ln=line(w,y)
   def get(pos,rad=9):return ' '.join(z for u,z in ln if abs(u-pos)<rad)
   code=get(88,17)or code
   assert code
   vals=[get(j)for j in (164,182,207,231,250,275)]if tes else[get(j,19)for j in (327,368,416,608,663,718)]
   host='Quartz'if tes else get(217,36)
   thermal.append(dict(key='T'+str(len(thermal)+1),sample=code,host=host,kind=k,Te_C=get(141 if tes else 282,11 if tes else 23),
    Tm_ice_min=vals[0],Tm_ice_max=vals[1],Tm_ice_mean=vals[2],Th_min=vals[3],Th_max=vals[4],Th_mean=vals[5],
    sal_min=''if tes else get(464,18),sal_max=''if tes else get(505,18),sal_mean=''if tes else get(553,18),
    file=f,page=tp,y=round(y,2),url=books[f]+'#page='+str(tp)))
  w=words(page);headers=[(x,k)for x,k in line(w,109 if tes else 115)if x>(174 if tes else 197)]
  assert len(headers)==14 and headers[0][1]=='Na'
  for x,y,k in sorted(w,key=lambda t:t[1]):
   if k!='Average'or abs(x-(155 if tes else 174))>1:continue
   step=13.946 if tes else 13.15
   lines=[line(w,y+i*step)for i in range(3)]
   sample,=[z for u,z in lines[int(tes)]if 60<u<105]
   host='unspecified'if tes else next(z for u,z in lines[1]if u<114)
   sal,=[z for u,z in lines[1 if tes else 2]if 117<u<141]
   rows=[]
   for l in lines:
    v=['']*14
    for u,z in l:
     if u<(172 if tes else 195):continue
     j=min(range(14),key=lambda j:abs(headers[j][0]-u))
     assert not v[j]and abs(headers[j][0]-u)<9,(sample,u,z)
     v[j]=z
    rows.append(v)
   assert rows[0][0]=='1'and rows[1][0]==''
   t=[r for r in thermal if r['sample']==sample]
   shared=[r for r in t if r['host'].split('-')[0]==host]
   url=books[f]+'#page='+str(page)
   fluid.append(dict(key=sample,file=f,page=page,host=host,salinity=sal,
    context='Quartz in Table 2 only'if tes else'Same base mineral'if shared else'Host conflict'if t else'No thermal row',
    thermal=' '.join(r['key']for r in t),same_host=' '.join(r['key']for r in shared),url=url))
   for j,((u,elem),(ratio,sd,ppm))in enumerate(zip(headers,zip(*rows))):
    verdict,pred=test(rows[2][0],ratio,ppm)if j else('reference','')
    cells.append(dict(sample=sample,element=elem,ratio=ratio,sd=sd,ppm=ppm,calc_ppm=pred,test=verdict,
     file=f,page=page,header_x=round(u,2),mean_y=round(y,2),url=url))
 table('thermal',thermal);table('fluids',fluid);table('cells',cells)
 offsets(table,cells)
 generations(d,table)
 graphics(d,table)

def generations(d,table):
 import fitz
 w=fitz.open(d/'kis.pdf')[10].get_text('words')
 out=[]
 for u in w:
  if u[4]not in ('V1','V2')or not 205<u[1]<325:continue
  y=u[1]
  def at(pos,rad=14):
   return ' '.join(t[4]for t in sorted(w)if abs(y-t[1])<2 and abs(pos-(t[0]+t[2])/2)<rad)
  n=len(out)+1
  out.append(dict(key=f'Q{n}',intrusion=1 if n<=7 else 2 if n<=12 else 3,vein=u[4],generation=at(155),
   type_n=at(190),Te=at(226),Tm_CO2=at(265),Tm_ice=at(304),Tm_clathrate=at(339),Th_CO2=at(369),Tm_halite=at(401),
   salinity=at(440),Th=at(479),mode=at(507,7),y=round(y,2),url=books['kis.pdf']+'#page=11'))
 table('stages',out)

def offsets(table,cells):
 # Diagnostic only. Never use an alternate ppm in the primary table.
 trials=[]
 for code in dict.fromkeys(r['sample']for r in cells):
  v=[r for r in cells if r['sample']==code]
  for j,r in enumerate(v):
   if r['test']!='differs':continue
   for shift in [-1,1]:
    if not 1<=j+shift<len(v):continue
    t=v[j+shift]
    verdict,_=test(v[0]['ppm'],r['ratio'],t['ppm'])
    trials.append(dict(sample=code,element=r['element'],ratio=r['ratio'],calc_ppm=r['calc_ppm'],shift=shift,
     neighbour=t['element'],ppm=t['ppm'],test=verdict))
 table('offsets',trials)

def graphics(d,table):
 import cv2,numpy as np,fitz
 from collections import Counter
 doc=fitz.open(d/'tes.pdf')
 panels=[
  (9,'Mg','K',154,12,509,366,1.6,.25),
  (9,'Ca','K',715,12,1070,366,1.6,1.0),
  (9,'Sr','K',154,570,509,925,1.6,.006),
  (9,'Ba','K',701,572,1056,926,1.6,.04),
  (10,'Cu','Fe',126,101,578,553,.05,.1),
  (10,'Pb','Fe',841,101,1293,553,.05,.05),
  (10,'Zn','Fe',126,780,578,1232,.05,.10),
  (10,'Mn','Fe',841,780,1293,1232,.05,.02),
  (10,'Pb','Zn',125,1446,577,1899,.10,.04),
  (10,'Cu','Zn',841,1446,1293,1899,.10,.06)]
 def marks(limit=220):
  res=[]
  for fig,a,b,left,top,right,bottom,xmax,ymax in panels:
   obj=doc[fig+3].get_images()[0][0]
   im=cv2.imdecode(np.frombuffer(doc.extract_image(obj)['image'],dtype=np.uint8),0)
   x0=left+3;y0=top+3;field=im[y0:bottom-2,x0:right-2]
   n,labs,stats,_=cv2.connectedComponentsWithStats((field<limit).astype(np.uint8))
   for x,y,w,h,pixels in stats[1:]:
    if x==0 or y==0 or x+w>=field.shape[1] or y+h>=field.shape[0]:continue
    r=7 if a=='Ba'else 6 if fig==9 else 8
    if not(2*r-1<=w<=2*r+2 and 2*r-1<=h<=2*r+2 and .63<=pixels/(w*h)<=.90):continue
    x=float(x0+x+(w-1)/2);y=float(y0+y+(h-1)/2)
    cr=2 if r==6 else 3
    grey=[]
    for yy in (y-cr,y+cr):
     for xx in (x-cr,x+cr):
      u=int(round(xx));v=int(round(yy))
      grey.append(int(np.median(im[v-1:v+2,u-1:u+2])))
    code=''.join('L'if g>120 else'D'if g<65 else'?'for g in grey)
    label={'LLLL':'TDG-24A','LDLD':'TDG-28','DDLL':'ATM-47','DDDD':'BSM-54B'}.get(code,'?')
    res.append((a+b,x,y,label,grey,(x-left)/(right-left)*xmax,(bottom-y)/(bottom-top)*ymax))
  return res

 def stable():
  sets=[marks(k)for k in (205,213,220)]
  def same(q,t):return q[0]==t[0] and math.dist(q[1:3],t[1:3])<=1 and t[3]==q[3]
  return [q for q in sets[1] if q[3]!='?'and all(sum(same(q,t)for t in arr)==1 for arr in sets)]
 r=stable()
 out=[];trace=[]
 for i,(panel,x,y,label,g,a,b)in enumerate(r,1):
  fig,v,u,l,t,h,j,m,n=next(p for p in panels if p[1]+p[2]==panel)
  out.append(dict(key=f'M{i}',sample=label,panel=panel,fig=fig,page=fig+4,object_id=doc[fig+3].get_images()[0][0],
   x=x,y=y,greys=' '.join(map(str,g)),left=l,top=t,right=h,bottom=j,x_element=u,y_element=v,x_max=m,y_max=n,
   x_ratio=round(a,7),y_ratio=round(b,7),x_tol=round(2*m/(h-l),7),y_tol=round(2*n/(j-t),7),
   warning='Possible trapped solids'if u=='K'and a>1 else'',url=books['tes.pdf']+'#page='+str(fig+4)))
 for y in ('Cu','Pb'):
  for i,a in enumerate(r,1):
   if a[0]!=y+'Fe':continue
   for j,b in enumerate(r,1):
    if b[0]!='ZnFe'or a[3]!=b[3]:continue
    for k,c in enumerate(r,1):
     if c[0]!=y+'Zn'or c[3]!=a[3]:continue
     err=452*max(abs(a[5]-b[5])/.05,abs(b[6]-c[5])/.1,abs(c[6]-a[6])/(.1 if y=='Cu'else .05))
     # Shared axes have exact one-pixel ties. Stabilize comparison before ceil.
     err=round(err,10)
     if err<=3:
      trace.append(dict(sample=a[3],pair=y+'Fe',first=f'M{i}',ZnFe=f'M{j}',third=f'M{k}',max_pixels=round(err,5),first_pass=math.ceil(err)))
 table('marks',out);table('triangles',trace)
books['oz.pdf']='https://pmi.spmi.ru/pmi/article/download/14861/14731'
def archive(d,table,urls,sha):
 import fitz
 from pathlib import Path
 pages=[];sources=[]
 for f,url in {**urls,**books}.items():
  p=Path('portal72/oz.pdf')if f=='oz.pdf'else d/f
  sources.append(dict(file=f,local=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes()),url=url))
  if not f.endswith('.pdf'):continue
  selected={'tes.pdf':[4,11,12,13,14,15],'kor.pdf':[7,20,53,54],'kis.pdf':[7,8,11],'oz.pdf':[21,22]}
  with fitz.open(p)as pdf:
   for j in selected.get(f,[1,2 if f in ('arm143.pdf','arm151.pdf')else 3]):
    pix=pdf[j-1].get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False)
    pages.append(dict(file=f,page=j,width=pix.width,height=pix.height,gray_sha256=sha(pix.samples),engine=fitz.VersionBind,url=url+'#page='+str(j)))
 table('sources',sources);table('pages',pages)
 growth=[]
 def add(key,place,file,page,loc,earlier,later,basis,limit):
  growth.append(dict(key=key,place=place,file=file+'.pdf',page=page,locator=loc,earlier=earlier,later=later,basis=basis,limit=limit,url=books[file+'.pdf']+'#page='+str(page)))
 def buk(n,pg,loc,*a):add('B'+str(n),'Bukuka','oz',pg,loc,*a)
 buk(1,21,'p. 100 · fourth paragraph','Flow through steep fractures','Filling of some conduits, then reopening','Ozerov interprets the same fractures as paths for mineralizing fluids and later as vein cavities.','The author restricts reopening to some fractures. There is no tie to Buk-4.')
 buk(2,21,'p. 100 · long penultimate paragraph','Early Mo–Bi–W enrichment','Sulphides with less W','Author interpretation of changing solutions in a repeatedly fractured system.','No concentrations measured here. This is a district model.')
 buk(3,21,'p. 100 · penultimate paragraph, end','Earlier steep-vein fill','Overlapping phases','Repeated opening produced alternating quartz–sericite bands and vein material from several generations.','Alternation alone gives no universal order for individual bands.')
 buk(4,22,'p. 101 · fourth paragraph','Molybdenum crystallization','Tungsten crystallization','Ozerov explicitly places Mo before W and argues for longer transport of W.','Historical interpretation. No species-specific order, inclusion result or pit identification follows.')
 def tes(n,loc,*a):add('T'+str(n),'Başmakçı'if n==1 else'Tesbihdere district','tes',4,'p. 151 · '+loc,*a)
 tes(1,'after calcite description','Calcite','Euhedral quartz','Quartz associated with sulphides formed later.','The correlation with a second quartz generation elsewhere is tentative.')
 tes(2,'before §5','Early pyrite','Deformation','Pyrite was fractured by later phases.','No named fracture fill in this sentence.')
 for n,s in enumerate(['Tetrahedrite','Tennantite'],3):tes(n,'before §5','Chalcopyrite',s,'The later mineral occupies fractures in chalcopyrite.','Relative order inferred from the fracture. No order between the fills.')
 tes(5,'Fig. 5h discussion','Chalcopyrite','Goethite','Replacement of chalcopyrite.','No direct link to an ablated inclusion.')
 for n,s in enumerate(['Cerussite','Anglesite'],6):tes(n,'last sentence before §5','Galena',s,'Supergene replacement of galena.','No order between the two alteration products.')
 def kor(n,loc,*a):add('K'+str(n),'Koru','kor',7,'p. 6 · '+loc,*a)
 kor(1,'Fig. 3d','Brecciated sphalerite','Galena','Later galena fills cracks in earlier sphalerite.','The next texture records the opposite order. Do not merge the episodes.')
 for n,s in enumerate(['Sphalerite','Chalcopyrite'],2):kor(n,'Fig. 3e','Galena',s,'Replacement of earlier galena.','Different example from Fig. 3d. No order between the replacing minerals.')
 kor(4,'before §3','Small irregular baryte','Large elongate baryte','The larger crystals cut the smaller ones.','No generation tag in the chemistry table.')
 for n,s in enumerate(['Anhedral quartz','Calcite'],5):kor(n,'Fig. 5 discussion',s,'Elongate baryte','Baryte cuts both minerals.','No relative order between calcite and quartz follows.')
 def kis(n,pg,loc,*a):add('Q'+str(n),'Kışladağ','kis',pg,loc,*a)
 for n,x,y in [(1,'Secondary biotite','Silica and pyrite'),(2,'Silica and pyrite','K-feldspar veins')]:
  kis(n,7,'INT#1 · Fig. 7a caption',x,y,'Silica and pyrite replace biotite and are cut by the veins.','The caption credits reference 17.')
 kis(3,7,'INT#2 · Fig. 6b caption','K-feldspar alteration','Tourmaline and quartz vein','The vein overprints the altered rock.','Distinct intrusion from Fig. 7a.')
 kis(4,7,'INT#1 · Fig. 7c caption','Potassic alteration','Quartz and tourmaline vein','The vein cuts the altered zone.','No direct date or individual inclusion.')
 kis(5,8,'V1 · text citing Fig. 10','Q1 mosaic quartz','Q2 quartz','SEM cathodoluminescence shows overgrowth or dissolution of Q1 associated with Q2.','Keep the ambiguous Q2 or Q4 thermal rows together.')
 kis(6,8,'Fig. 10a,c discussion','Vein quartz','Q4 fracture fill','Late quartz fills microfractures in both vein types.','Does not assign every Q2 or Q4 inclusion to the last event.')
 table('growth',growth)

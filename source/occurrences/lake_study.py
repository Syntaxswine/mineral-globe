"""Geita Hill. Locate the original marks in the thesis before calculating any derived values."""
from collections import Counter
import re,hashlib

def pixels(doc,page,ref):
 import fitz,numpy as np
 assert ref in [t[0]for t in doc[page-1].get_images()]
 a=fitz.Pixmap(doc,ref)
 assert a.n==3
 return np.frombuffer(a.samples,np.uint8).reshape(a.height,a.width,a.n)
HIST=[
(136,1108,'5.8E','2b','Tm ice',-30,2,55,40.8,1389,42.2,[0,0,3,8,2,4,4,2,4,1,4,0,2,7,1]),
(136,1108,'5.8F','2b','Th aq',90,10,703,33.05,1391,42.4,[0,0,1,2,2,0,2,8,5,2,2,1,0,1,1,2,0,0]),
(139,1123,'5.11E','3b','Tm ice',-30,2,69,39.93,1392,10.925,[2,0,30,10,14,4,5,0,6,3,1,2,0,7,17]),
(139,1123,'5.11F','3b','Th aq',90,10,712,32.55,1391,31.75,[0,2,2,4,7,10,7,6,11,4,0,6,6,3,1,3,2,2])]
def histogram(doc):
 import numpy as np
 for page,ref,fig,stage,var,lo,dx,x0,pitch,base,h,nums in HIST:
  img=pixels(doc,page,ref)
  for i,v in enumerate(nums):
   x=round(x0+i*pitch)
   # Count a filled vertical column up from the baseline. Bridge white separators in stacks.
   tops=[]
   for col in range(x-2,x+3):
    c=img[1009:base,col].astype(int)
    mask=(c[:,0]<182)|((c[:,0]<214)&(c[:,1]<210)&(c[:,2]<216))
    left=base
    for y in np.flatnonzero(mask)[::-1]+1009:
     if left-y>5:break
     left=int(y)
    tops.append(left)
   top=sorted(tops)[2];err=base-top-h*v
   assert abs(err)<=3,(fig,x,v,top,err,tops)
   yield dict(key=fig+'-'+str(i+1),page=page,xref=ref,figure=fig,fluid=stage,parameter=var,low_C=lo+i*dx,high_C=lo+(i+1)*dx,
     count=v,column=x,top=top,baseline=base,pitch=h,delta_px=round(err,3))
# Figure 5.9. Native pixel readings at the H2O apex and the two 40% ends.
CORNERS={'2b':(430,6,853),'3b':(1303,880,1727)}
def solve(x,y,stage):
 apex,x0,x1=CORNERS[stage]
 h=(y-25)/705
 frac=(x-apex*(1-h)-x0*h)/((x1-x0)*h)
 return 40*h,frac
def fields(doc):
 import numpy as np,cv2
 a=pixels(doc,137,1113)
 assert a.shape==(836,1733,3)
 for value,label in [(102,'High'),(179,'Moderate')]:
  num,m,stat,_=cv2.connectedComponentsWithStats(np.all(a==value,axis=2).astype(np.uint8))
  groups=[i for i in range(1,num)if stat[i,-1]>1000]
  assert len(groups)==2
  for idx in sorted(groups,key=lambda i:stat[i,0]):
   yy,xx=np.where(m==idx)
   stage='2b' if xx.min()<860 else '3b'
   salt,f=solve(xx,yy,stage)
   # Preserve only an approximate polygon of the filled region. No count or individual value implied.
   hull=cv2.convexHull(np.column_stack([xx,yy]).astype(np.int32))
   outline=cv2.approxPolyDP(hull,2,True).reshape(-1,2).tolist()
   expected={'2b':.47,'3b':.42}[stage] if label=='High'else None
   for domain,mask in [('All',salt>=0),('Above 20',salt>20)]:
    if not np.any(mask):continue
    hi=float(f[mask].max());lo=float(f[mask].min())
    ind=np.flatnonzero(mask)[int(np.argmax(f[mask]))]
    # Vary the recorded point only. Calibration, schematization and line thickness are separate limits.
    vals=[float(solve(xx[ind]+dx,yy[ind]+dy,stage)[1])for dx in (-3,3)for dy in (-3,3)]
    yield dict(key=stage+'-'+label+('-20'if domain!='All'else''),fluid=stage,field=label,domain=domain,
      gray=value,pixels=np.count_nonzero(mask),salt_min=f'{salt[mask].min():.2f}',salt_max=f'{salt[mask].max():.2f}',
      f_min=f'{lo:.5f}',f_max=f'{hi:.5f}',x=xx[ind],y=yy[ind],local_low=f'{min(vals):.5f}',local_high=f'{max(vals):.5f}',
      caption_max=expected or '',apex=CORNERS[stage][0],left=CORNERS[stage][1],right=CORNERS[stage][2],
      outline=' '.join(str(x)+','+str(y)for x,y in outline)if domain=='All'else'')
# The left-hand nine columns differ by host. Read each row against its own printed heading.
ASSAYS=[
 ('Magnetite','GQ-03-PIT','Non-mineralised · euhedral',175),
 ('Magnetite','GQ-03-PIT','Mineralised · sulfided mottled',187.8),
 ('Magnetite','0262-11-291.5','Mottled',200.5),
 ('Pyrrhotite','262-11-291.5','Ironstone',252.5),
 ('Pyrrhotite','GQ-02','Quartz vein',265.2),
 ('Pyrite','226-02-256.3','Diorite',317.2),
 ('Pyrite','302-13A-168.3','Diorite',330),
 ('Pyrite','262-07-252.3','Quartz diorite',342.7),
 ('Pyrite','262-11-291.5','Ironstone',355.5),
 ('Pyrite','GQ-03-PIT','Ironstone',368.2),
 ('Pyrite','GQ-01-PIT','Core',393.7),
 ('Pyrite','GQ-01-PIT','Rim',406.5),
 ('Pyrite','GQ-02-PIT','Mineralised',432),
 ('Pyrite','GQ-02-PIT','Post-mineralisation',444.7)]
def assays(doc):
 w=doc[102].get_text('words')
 line=lambda y:sorted([r for r in w if r[0]>250 and abs(r[1]-y)<2])
 for i,(host,label,texture,y)in enumerate(ASSAYS,1):
  hdr=line({'Magnetite':134,'Pyrrhotite':226.5,'Pyrite':291.3}[host])
  expected='Ti V Cr Mn Co Ni Cu Zn As' if host=='Magnetite'else 'V Cr Mn Co Ni Cu Zn As Se'
  assert [r[4]for r in hdr]==(expected+' Mo Ag Sn Sb Te W Au Pb Bi').split()
  for j,(h,r)in enumerate(zip(hdr,line(y),strict=True),1):
   assert abs((h[0]+h[2]-r[0]-r[2])/2)<4 and re.fullmatch(r'bdl|\d+(?:\.\d+)?',r[4]),r
   yield dict(key=f'S{i:02}',host=host,label=label,texture=texture,slot=j,element=h[4],ppm=r[4],
     header_box=' '.join(f'{v:.2f}'for v in h[:4]),value_box=' '.join(f'{v:.2f}'for v in r[:4]))
def statements(doc):
 for i,page,kind,value,token in [
   ('T01',11,'Abstract','> 0.45','mass ratio > 0.45'),
   ('T02',120,'Chapter summary','> 0.45','mass ratio > 0.45'),
   ('T03',134,'Table 5.1 · 2b','0.55–1','0.55 – 1'),
   ('T04',134,'Table 5.1 · 3b','0.45–1','0.45 – 1'),
   ('T05',136,'Type 2b · text','< 0.45','less than 0.45'),
   ('T06',137,'Fig. 5.9 · 2b','≤ 0.47','47 (Type 2b)'),
   ('T07',137,'Fig. 5.9 · 3b','≤ 0.42','42 % (Type 3b)'),
   ('T08',140,'Type 3b · text','< 0.45','less than 0.45'),
   ('T09',149,'Chapter conclusion','> 0.45','mass ratio > 0.45'),
   ('T10',153,'Synthesis','> 0.45','mass ratio > 0.45')]:
  s=' '.join(doc[page-1].get_text().split())
  assert s.count(token)==1,(page,token)
  j=s.index(token)
  yield dict(key=i,page=page,passage=kind,printed=value,offset=j,context_sha256=hashlib.sha256(s[j-80:j+len(token)+80].encode()).hexdigest())
def samples():
 for key,page,loc,identity,evidence,limit in [
  ('G01',90,'Table 4.1','302-11A · GHDD-0302','Depth 159.0 in diorite. The explicitly numbered row above 302-13A names the hole.','The post-gold carbonate label on 302-11A cannot be carried down with the hole number.'),
  ('G02',90,'Table 4.1','302-13A · ditto','Depth 168.3 in diorite, 9.3 below the previous listed depth. Silica, potassic alteration and carbonate.','The depth header gives no unit. The difference is along the hole, not a vertical thickness.'),
  ('G03',97,'Fig. 4.8','302-13A-168.3','Mineralised fractures in porphyritic diorite. Qualitative laser map.','Use the caption here. The introductory list on PDF 92 gives earlier figure numbers.'),
  ('G04',103,'Table 4.2','302-13A-168.3','Diorite pyrite average. The repeated depth supports the reading of Table 4.1.','A solid assay. Individual spots and raw signals cannot be recovered from the mean.'),
  ('G05',125,'Sample selection','GHDD0302-13A','Gold-bearing altered diorite selected for detailed inclusion work in quartz.','Hole number, suffix and rock agree. Common parent sample probable. Exact slice and pit remain unverified.'),
  ('G06',127,'Sample description','GHDD0302-13A','The author excludes a late carbonate overprint in this section.','Some carbonate in a fracture on PDF 97 does not establish a later overprint.'),
  ('G07',90,'Table 4.1','226-02','Printed depth 293.0. Table 4.2 on PDF 103 instead labels diorite pyrite 226-02-256.3.','Unresolved. No correction or depth join.'),
  ('G08',90,'Table 4.1','GQ-01 and GQ-01a','A vein sample marked Geita West, followed by ditto marks. PDF 125 names GQ-01a as a feeder vein sample.','Separate from the drilled sample. A pit label cannot be transferred to 302-13A.')]:
  yield dict(key=key,page=page,locator=loc,sample=identity,evidence=evidence,limit=limit)
def growth():
 for i,(page,ref,before,after,limit)in enumerate([
  (92,'GQ-01 · Fig. 4.5 on PDF 93','Interlayered ironstone and mudstone','Quartz vein cutting the layers','Sulfidation at the ironstone intersection.'),
  (92,'GQ-01 · quartz vein','Pyrite 2a interior','Inclusion-poor outer growth interpreted as pyrite 2b','Some grains only. The averaged core and rim rows need not sample a single pair.'),
  (96,'262-11-291.5 · Fig. 4.7 on PDF 95','Ironstone lamination','Pyrite at the chert and magnetite contact','Local replacement front. The few retained 2a cores do not date every grain.'),
  (97,'302-13A-168.3 · Fig. 4.8','Diorite microfracture opening','Pyrite 2b along the microfracture','Biotite, K-feldspar and minor carbonate occur here. Their internal sequence is open.'),
  (128,'GHDD0302-13A · Fig. 5.2','Foliation','Silicification along fabric','The original texture is partly lost.'),
  (129,'GHDD0302-13A · Figs. 5.2–3','Silicified rock','Gold-related microfractures','Local silica halos can accompany fracture opening. Fluid types 2a and 2b occur together in quartz.'),
  (131,'GHDD0302-13A · Fig. 5.5 on PDF 132','Most gold-bearing fractures','Tension vein opening','Merging locally complicates the contact.'),
  (131,'GHDD0302-13A · crack-seal growth','Initial quartz with types 3a and 3b','Elongated quartz with 3b trails','The aqueous population spans growth stages. Up to 80 trails per grain are reported.'),
  (131,'GHDD0302-13A · healed fractures','Vein quartz','Irregular fractures with fine healed quartz','Too few inclusions to assign a new brine.')],1):
  yield dict(key=f'R{i}',page=page,locator=ref,earlier=before,later=after,limit=limit)
def originals(table):
 import fitz
 with fitz.open('portal77/geita.pdf')as doc:
  table('fields',fields(doc));table('bins',histogram(doc));table('statements',statements(doc));table('assays',assays(doc))
 table('sample',samples());table('growth',growth())
def check(data,rows):
 assert data['growth']==list({**t,'page':str(t['page'])}for t in growth())
 assert data['sample']==list({**t,'page':str(t['page'])}for t in samples())
 assert len(data['statements'])==10 and len(data['fields'])==6
 for t in data['fields']:
  salt,frac=solve(int(t['x']),int(t['y']),t['fluid'])
  assert f'{frac:.5f}'==t['f_max']
  if t['caption_max']:
   assert abs(frac-float(t['caption_max']))<0.001 and salt>20
 assert len(data['bins'])==66
 for page,ref,fig,stage,var,lo,dx,x0,pitch,base,h,nums in HIST:
  bars=[r for r in data['bins'] if r['figure']==fig]
  assert [int(r['count'])for r in bars]==nums
  assert all(abs(int(r['baseline'])-int(r['top'])-h*int(r['count']))<=3 for r in bars)
 a=data['assays']
 assert len(a)==252 and len({(t['key'],t['element'])for t in a})==252
 assert [t['ppm']for t in a if t['key']=='S07']=='3.7 8.2 2.9 254 336 14 2.6 36 63 0.4 7.0 0.2 2.0 57 5.1 3.3 18 8.9'.split()

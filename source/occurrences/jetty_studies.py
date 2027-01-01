"""Source replay of stage, host, thermal and LA-ICP-MS cells. No interpolation."""
import json,math,re,zipfile,statistics
from collections import Counter
from pathlib import Path
extra={
 "mahu.xlsx": "https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc1.xlsx",
 "mahu2.xlsx": "https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc2.xlsx",
 "mahu3.xlsx": "https://ars.els-cdn.com/content/image/1-s2.0-S0169136826003744-mmc3.xlsx",
 "mahux.json": "https://api.crossref.org/works?query.title=Hydrothermal%20evolution%20and%20W-Be-F%20mineralization%20in%20the%20Mahuaping%20deposit&rows=1",
 "mog.xlsx": "https://ars.els-cdn.com/content/image/1-s2.0-S0169136826000776-mmc1.xlsx",
 "mogutux.json": "https://api.crossref.org/works?query.title=Fluid%20inclusion%20composition%20reveals%20mineralization%20potential%20of%20the%20Mogutu&rows=1",
 "kiska.pdf": "https://link.springer.com/content/pdf/10.1007/s00126-026-01480-1.pdf",
 "elaine.pdf": "https://link.springer.com/content/pdf/10.1007/s00126-026-01485-w.pdf",
 "mine.gml": "https://haleconnect.com/ows/services/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=mr-core:Mine",
 "occ.gml": "https://haleconnect.com/ows/services/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=mr-core:MiningFeatureOccurrence",
 "mt-meta.xml": "https://haleconnect.com/services/bsp/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62/md/dataset/dataset1",
 "mthits.xml": "https://haleconnect.com/ows/services/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=mr-core:Mine&resultType=hits",
 "occ-hits.xml": "https://haleconnect.com/ows/services/org.1261.5ec28fc4-f9b4-4369-b074-149e93aeae62_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=mr-core:MiningFeatureOccurrence&resultType=hits",
 "mb-quarry.pdf": "https://www.um.edu.mt/library/oar/bitstream/123456789/79960/1/minerals-1243997-pdf%20revised%207.13.pdf",
 "oz.pdf": "https://pmi.spmi.ru/pmi/article/download/14861/14731"
}
def source(d,f):return {'mb-quarry.pdf':Path('mb-quarry.pdf'),'oz.pdf':Path('portal72/oz.pdf')}.get(f,d/f)
def field(d,table,urls,sha):
 import fitz,pyproj as pp,shapely as sh
 from xml.etree import ElementTree as E
 assert not set(urls)&set(extra)
 sources=[]
 for f,url in {**urls,**extra}.items():
  p=source(d,f)
  sources.append(dict(file=f,local=p.as_posix(),bytes=p.stat().st_size,sha256=sha(p.read_bytes()),url=url))
 table('sources',sources)
 # Use the full service coordinates here, before rounding the displayed WGS84 points.
 projection=pp.Transformer.from_crs(32618,4326,always_xy=True)
 b=[]
 from jetty import rows
 for r in rows('checks'):
  if r['crs']!='32618':continue
  lon,lat=projection.transform(float(r['x']),float(r['y']))
  out=dict(key=r['key'])
  for ell in ['WGS84','clrk66','intl','clrk80']:
   u,v=pp.Proj('+proj=utm +zone=18 +ellps='+ell)(lon,lat)
   out[ell]=round(math.hypot(u-float(r['listed_x']),v-float(r['listed_y'])),5)
  b.append(out)
 table('grid',b)
 def members(f):
  assert E.parse(d/('mthits.xml'if f=='mine.gml'else'occ-hits.xml')).getroot().attrib['numberMatched']=='63'
  q=E.parse(d/f).getroot().findall('{*}member')
  assert len(q)==63
  return {e[0].attrib['{http://www.opengis.net/gml/3.2}id'].removeprefix('Feature_'):e[0]for e in q}
 occ=members('occ.gml')
 assert len(occ)==63 and occ.keys()==members('mine.gml').keys()
 assert 'Attribution-NonCommercial-NoDerivatives' in (d/'mt-meta.xml').read_text()
 rec=occ['QS55']
 proj=pp.Transformer.from_crs(4258,32633,always_xy=True)
 assert any('4258'in e.attrib.get('srsName','')for e in rec.iter())
 rings=rec.findall('.//{*}posList');assert len(rings)==1
 pts=list(map(float,rings[0].text.split()))
 shape=sh.Polygon([proj.transform(x,y)for y,x in zip(pts[::2],pts[1::2])])
 assert shape.is_valid
 trials=[('WGS 84 / UTM 33N','Original trial','',sh.Point(451481,3966547))]
 from pyproj.transformer import TransformerGroup
 for tr in TransformerGroup(23033,32633,always_xy=True,area_of_interest=pp.aoi.AreaOfInterest(14.1,35.8,14.6,36.1)).transformers:
  trials.append(('ED50 / UTM 33N',tr.description.split(' + ')[1],tr.accuracy,sh.Point(*tr.transform(451481,3966547))))
 table('malta',[dict(key='MT'+str(i),grid=a,operation=b,accuracy_m=c,position='inside'if shape.contains(q)else'outside',
                 boundary_m=round(shape.boundary.distance(q),2))for i,(a,b,c,q)in enumerate(trials,1)])
 pages=[];observations=[]
 def page(f,n):
  if any(r['file']==f and r['page']==n for r in pages):return
  with fitz.open(source(d,f))as doc:
   pg=doc[n-1];pix=pg.get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False)
   if f=='mb-quarry.pdf':assert '451481E, 3966547N'in pg.get_text()
   pages.append(dict(file=f,page=n,width=pix.width,height=pix.height,gray_sha256=sha(pix.samples),url=extra[f]+'#page='+str(n)))
 def event(key,place,relation,evidence,limit,f,n,loc):
  page(f,n)
  observations.append(dict(key=key,place=place,relation=relation,evidence=evidence,limit=limit,file=f,page=n,locator=loc,url=extra[f]+'#page='+str(n)))
 page('mb-quarry.pdf',7)
 event('B18','Bukuka · pit 18','Relative position','Ozerov uses pit 18 as the eastern landmark of the ring of quartz porphyry and quartz diorite porphyry bodies around the summit.','Describes the ring around the summit. No coordinates or link to Buk-4. The sentence continues on p. 100.','oz.pdf',20,'p. 99 · last lines below Fig. 8')
 event('B19','Bukuka · fracture intrusions','Author interpretation','The fissure intrusions precede ore deposition. Later solutions used intersecting low-angle and steep fractures.','District model. No order among the minerals listed for the low-angle veins.','oz.pdf',21,'p. 100 · second paragraph')
 event('B20','Bukuka · veins 6 and 3','Conduit interpretation','Steep fractures are interpreted as channels for hot solutions at vein 6 and deeper levels of vein 3. Quartz of the same type occupies both sets.','Geometry and proposed transport path alone give no unique temporal order.','oz.pdf',19,'p. 98 · §6 below Fig. 7')
 event('B21','Bukuka · Ozernaya','Reopening','Repeated opening is invoked to explain distinct quartz bands associated with different ore assemblages.','This describes Ozernaya. Do not copy its sequence into the pit 18 stockwork.','oz.pdf',17,'p. 96 · §8')
 event('B22','Bukuka · pegmatite field','Association','Three quartz generations are reported with feldspar, muscovite, pyrite, fluorite, wolframite and other sulphides in the field northeast of the settlement.','The author lists colours and associates without tying a sulphide to a specific generation.','oz.pdf',17,'p. 96 · §7')
 s='Kiskamavaara · Sweden'
 event('K1',s,'Cross-cutting vein','A carbonate vein carrying coarse pyrite and chalcopyrite cuts the foliated rock with foliation-parallel pyrite.','Applies to this vein. Infill texture alone does not order the two vein sulphides.','kiska.pdf',9,'Figure caption · panel A')
 event('K2',s,'Possible overgrowth','The authors interpret the etched texture as possible incorporation of first-generation pyrite during growth of the second.','Local reworking remains an interpretation. Complete replacement is not required.','kiska.pdf',13,'Discussion · Fig. 5c')
 event('K3',s,'Coexistence','Chalcopyrite is placed with second-generation pyrite in veins, breccia and at grain margins.','Coexistence, with no directed edge within the pair.','kiska.pdf',15,'Discussion · late mineralisation')
 a='Elaine Dorothy · Australia'
 event('E1',a,'Cross-cutting','Scapolite cuts and envelops diopside, partly obscuring the banding.','A local observation in the skarn.','elaine.pdf',7,'Text · Fig. 3g–h')
 event('E2',a,'Overprint','Biotite overprints earlier skarn minerals. Sulphides, albite and chlorite overprint the biotite at boundaries and cleavage.','No internal ordering of the late assemblage.','elaine.pdf',8,'Text · Fig. 3k–l')
 event('E3',a,'Replacement','Chalcopyrite locally replaces diopside and amphibole at grain boundaries.','A contact-scale relation. Other contacts show intergrowths.','elaine.pdf',11,'Text · Fig. 5h–i')
 event('E4',a,'Fracture fill','Chalcopyrite and pyrrhotite occupy fractures in first-generation pyrite.','The host precedes this fill. The two filling minerals are unordered.','elaine.pdf',11,'Text · Fig. 5k–l')
 table('growth',observations);table('pages',pages)
def analysis(d,table):
 import openpyxl as xl
 from openpyxl.utils import get_column_letter as col
 def grid(f,j,n):
  wb=xl.load_workbook(d/f,read_only=True,data_only=True)
  try:
   s=wb.worksheets[j]
   assert len(s.title)>0
   return [()]+list(s.iter_rows(max_col=n,values_only=True))
  finally:wb.close()
 def merges(f):
  with zipfile.ZipFile(d/f)as z:v=z.read('xl/worksheets/sheet1.xml').decode()
  return {j:(int(l),int(h))for l,h in re.findall(r'<mergeCell ref="A(\d+):A(\d+)"',v)for j in range(int(l),int(h)+1)}
 def val(v):return ''if v is None else str(v)
 def num(v):return isinstance(v,(float,int))
 for filename,doi,pii in [('mahux','107475','S0169136826003744'),('mogutux','107178','S0169136826000776')]:
  record=json.loads((d/(filename+'.json')).read_bytes())['message']['items'][0]
  assert record['DOI']=='10.1016/j.oregeorev.2026.'+doi and record['alternative-id']==[pii]
  assert pii in extra['mog.xlsx'if doi=='107178'else'mahu2.xlsx']
 thermal=[];chem=[];cells=[];labels=[];chemdata={}
 def cell(key,i,j,name,x,dl=''):
  kind='number'if num(x)else'limit'if str(x).startswith('<')else'na'
  if kind=='na':assert x in ('n.a.','NA')
  if kind=='limit':assert float(x[1:])>=0
  if dl!='':assert num(dl)and dl>=0
  cells.append(dict(key=key,cell=col(j)+str(i),element=name,unit='ppm',kind=kind,value=x,limit_cell=col(j+1)+str(i)if dl!=''else'',dl=dl))
  chemdata.setdefault(key,{})[name]=x
 for f,n in [('mahu.xlsx',8),('mahu2.xlsx',44)]:
  v=grid(f,0,n);blocks=merges(f);therm=n==8
  if not therm:assert set(v[3][3:44])=={'ppm'}
  for i,r in enumerate(v[4:],4):
   if str(r[0]).startswith('FIAs'):
    h=i;_,stage,host=r[1].split()[:3];continue
   if not r[1]:continue
   lo,hi=blocks[i]
   ass=v[lo][0];assert ass.startswith('MHP-')and v[lo][2]=='LV-type' and r[1].startswith('MHP-')
   k=('T'if therm else'M')+str(i)
   item=dict(key=k,deposit='Mahuaping',file=f,sheet='Table S1 Th'if therm else'Table S2 Trace element',row=i,stage=stage,host=host,header=h,
    block=f'A{lo}:A{hi}',group=ass,inclusion=r[1],kind='LV-type')
   if therm:
    thermal.append(dict(**item,halite='',ice=val(r[3]),Th=val(r[4]),salinity=val(r[5]),P_bar=val(r[6]),rho=val(r[7])))
   else:
    peers=[t for t in thermal if all(t[a]==item[a]for a in ('stage','host','inclusion'))]
    assert len(peers)<=1
    link='no ID match'if not peers else'exact'if peers[0]['group']==ass else'group conflict'
    chem.append(dict(**item,link=link,thermal=peers[0]['key']if peers else''))
    for j in range(4,45):cell(k,i,j,v[2][j-1],r[j-1])
 assert len(thermal)==319 and len(chem)==141
 for group in (thermal,chem):
  for h in sorted({t['header']for t in group}):
   block=[r for r in group if r['header']==h];r=block[0]
   header=grid(r['file'],0,2)[h]
   labels.append(dict(file=r['file'],header=h,stage=r['stage'],host=r['host'],declared_groups=re.search(r'\d+',header[0])[0],
    blocks=len({t['block']for t in block}),distinct_ids=len({t['group']for t in block}),declared_rows=re.findall(r'\d+',header[1])[-1],rows=len(block)))
 # Mogutu labels analyses a/b but numbers thermal observations. Keep the relationship at assemblage level.
 f='mog.xlsx'
 for j in (0,1):
  v=grid(f,j,50);therm=j==0
  if not therm:assert set(v[4][2:50])=={'ppm'}
  for i,r in enumerate(v):
   if i<4 or not r[1]or (therm and not r[3]):continue
   if r[0]:ass=r[0];a=i
   assert ass.startswith('MG23-')
   k=('U'if therm else'G')+str(i)
   if therm:
    assert r[1]=='Pegmatite quartz'
    kind=r[2];h=3;fid=val(r[3])
   else:
    h=5 if i<26 else 26;kind='S1'if h==5 else'L';fid=r[1]
    assert fid.startswith(ass)and ('('+kind+')')in v[h][0]
   item=dict(key=k,deposit='Mogutu',file=f,sheet='Table S'+str(j+1),row=i,stage='Pegmatite',host='Quartz',header=h,block='A'+str(a),group=ass,inclusion=fid,kind=kind)
   if therm:thermal.append(dict(**item,halite=val(r[4]),ice=val(r[5]),Th=val(r[6]),salinity=val(r[7]),P_bar='',rho=''))
   else:
    peers=[t['key']for t in thermal if t['group']==ass and t['kind']==kind]
    assert peers
    chem.append(dict(**item,link='assemblage only',thermal=' '.join(peers)))
    for u in range(3,50,2):
     assert v[3][u]=='DL'
     cell(k,i,u,v[3][u-1],r[u-1],r[u])
 table('thermal',thermal);table('fluids',chem);table('cells',cells);table('headings',labels)
 print('Links',Counter(r['link']for r in chem),Counter(r['kind']for r in cells))
 lookup={r['key']:r for r in thermal}
 def mean(xs):return statistics.mean(xs)if xs else''
 def outcome(y,m):
  if m=='':return 'both unavailable'if not num(y)else'no values'
  if not num(y):return 'not reported'
  return 'agrees'if math.isclose(y,m,rel_tol=1e-6,abs_tol=1e-10)else'differs'
 def ratio(k,expr):
  a,rest=expr.split('/')
  b=rest.strip('()').split('+');c=chemdata[k]
  if all(num(c[j])for j in [a,*b])and sum(c[j]for j in b)>0:return c[a]/sum(c[j]for j in b)
 ratios=[];v=grid('mahu3.xlsx',0,20)
 for i,r in enumerate(v[4:47],4):
  if not r[1]:
   _,stage,host=r[0].split()[:3];continue
  group=[t for t in chem if t['group']==r[0]and t['host']==host and t['stage']==stage]
  alternative=''
  if not group:
   assert i==34 and r[0]=='MHP-6-3-AD2'
   alternative='MHP-6-2-AD2'
   group=[t for t in chem if t['group']==alternative]
   assert [t['key']for t in group]==['M109','M110']
  for j in range(2,20,2):
   field=v[2][j];assert v[3][j]=='Avg.'
   record=dict(key='R'+col(j+1)+str(i),group=r[0],alternative=alternative,stage=stage,host=host,cell=col(j+1)+str(i),ratio=field,mean=r[j],sigma=r[j+1])
   for rule in ('block','strict','thermal'):
    members=group if rule=='block'else[t for t in group if t['link']=='exact']if rule=='strict'else[t for t in chem if t['deposit']=='Mahuaping'and t['stage']==stage and t['host']==host and t['thermal']and lookup[t['thermal']]['group']==r[0]]
    used={t['key']:ratio(t['key'],field)for t in members}
    used={k:x for k,x in used.items()if x is not None}
    ans=mean(list(used.values()))
    record[rule+'_keys']=' '.join(used);record[rule+'_avg']=ans;record[rule+'_test']=outcome(r[j],ans)
   ratios.append(record)
 # Arithmetic sensitivity experiment, never used to join samples or replace limits.
 # Find windows by D (K/Na population SD) ONLY. Score the other 8 spreads separately.
 z={}
 for t in chem:
  if t['deposit']!='Mahuaping':continue
  z[int(t['row'])]={k:x if num(x)else 0. for k,x in chemdata[t['key']].items()}
 def low(i,expr):
  a,rest=expr.split('/')
  b=rest.strip('()').split('+');c=z[i]
  s=sum(c[j]for j in b)
  return c[a]/s if s else 0.
 bystage={}
 for st in ['Ia','Ib','II']:
  rr=[t['row']for t in chem if t['stage']==st]
  spans=[]
  for a in rr:
   for b in rr:
    if b<=a or any(u not in z for u in range(a,b+1)):continue
    spans.append((a,b,statistics.pstdev(low(u,'K/Na')for u in range(a,b+1))))
  bystage[st]=spans
 for r in ratios:
  idx=int(r['cell'][1:])
  window=bystage[r['stage']]
  a,b=next((a,b)for a,b,sd in window if outcome(v[idx][3],sd)=='agrees')
  assert sum(outcome(v[idx][3],sd)=='agrees'for a,b,sd in window)==1
  vals=[low(i,r['ratio'])for i in range(a,b+1)]
  span=' '.join('M'+str(i)for i in range(a,b+1))
  x=mean(vals);pos=mean([u for u in vals if u]);s=statistics.pstdev(vals)
  def compare(y,x):return outcome(y,x)if num(y)else'n.a.'
  r.update(windows=len(window),run=span,diagnostic_avg=x,diagnostic_test=compare(r['mean'],x),
           nonzero_avg=pos,nonzero_test=compare(r['mean'],pos),diagnostic_sigma=s,sigma_test=compare(r['sigma'],s))
  r['sensitivity']=''
  if idx==16 and r['cell'][0]in 'OQS':
   limited=[low(i,r['ratio'])for i in range(a,b+1)if z[i]['K']]
   filled=[low(i,r['ratio'])if z[i]['K']else 0. for i in range(a,b+1)]
   if r['cell']=='O16':
    assert compare(r['sigma'],statistics.pstdev(limited))=='agrees'
    r['sensitivity']='Spread alone agrees if M42 and M45 are dropped (K censored). The mean needs the full run.'
   else:
    assert compare(r['sigma'],statistics.pstdev(filled))==compare(r['mean'],mean(filled))=='agrees'
    r['sensitivity']='Mean and spread agree if the entire ratio is set to zero for M42 and M45 (K censored). This fails elsewhere.'
 table('ratios',ratios)
 print('Ratios',len(ratios),[Counter(t[k+'_test']for t in ratios)for k in ['block','strict','thermal']])
 summary=[];v=grid('mog.xlsx',2,91)
 for i in [*range(5,24),*range(25,37)]:
  r=v[i];group=[t['key']for t in chem if t['group']==r[0]]
  assert group
  for j in range(5,56,2):
   element=v[3][j]
   if element not in chemdata[group[0]]:
    assert element in ('Si','Ti')
    continue
   used={k:chemdata[k][element]for k in group if num(chemdata[k][element])}
   ans=mean(list(used.values()))
   summary.append(dict(key='A'+col(j+1)+str(i),group=r[0],cell=col(j+1)+str(i),element=element,mean=r[j],sigma=r[j+1],
    keys=' '.join(group),numeric=' '.join(used),computed=ans,test=outcome(r[j],ans)))
 table('means',summary)
 print('Means',len(summary),Counter(t['test']for t in summary))

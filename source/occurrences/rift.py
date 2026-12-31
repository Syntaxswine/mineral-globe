"""Historical workings, wetland coordinates, quarry labels and fluid populations. Rebuild from published extracts or check against the PDFs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('rift107')
def read(k):return table('Rift-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Rift-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
from ghat import distance,pdftext
PLACE={'CPV0002':'CVS-2'}
basefiles="min.jpg hk1.jpg eco.html cen.html hkleg.pdf mine1.pdf azores.html un.html ipc.html cape.pdf maio.pdf bdoc.pdf asx.pdf koka.pdf".split()
ramsar="https://rsis.ramsar.org/sites/default/files/rsiswp_search/exports/Ramsar-Sites-annotated-summary-Cabo-Verde.pdf#page=1"
def project(code,e,n):
 from pyproj import Transformer
 return tuple(round(z,6)for z in Transformer.from_crs(code,4326,always_xy=True).transform(e,n))
def spatial(rows):
 import yearbook
 _,changes,rev=yearbook.spatial([[float(t['lon']),float(t['lat']),t['name'],t['country'],'','','',t['key']]for t in rows if not t['hold']],table('country-coverage'))
 for t in rows:
  if t['key']in changes:t['hold']='Coast or boundary unresolved · '+(changes[t['key']]or'no single land unit')
  t['site']='' if t['hold']else t['key']
 return rows
from PIL import Image
import numpy as np
def spots(k,color):
 a=np.asarray(Image.open(d/(k+'.jpg')).convert('RGB')).astype(int)
 red,g,b=a.transpose(2,0,1)
 ok=(g-red>28)&(g-b>16)&(g<197)if color=='green'else (red>194)&(g<133)&(b<133)
 hit=set(zip(*np.where(ok)))
 out=[]
 while hit:
  y,x=hit.pop();q=[(x,y)]
  for i,j in q:
   for v in range(i-1,i+2):
    for w in range(j-1,j+2):
     if (w,v)in hit:q.append((v,w));hit.remove((w,v))
  if len(q)>3:
   a=np.array(q)
   out.append((*[float(t) for t in np.round(a.mean(0),1)],len(q)))
 return sorted(out,key=lambda a:a[1])

def harbour():
 # Connected areas, including touching squares. Keep compound symbols as a group.
 names={1:('Lin Ma Hang','Galena · 1915–1958'),7:('Ma On Shan','Magnetite · 1906–1976'),
  10:('Needle Hill','Wolframite · 1938–1967'),20:('The Brothers','Graphite · 1952–1971'),
  27:('Mui Wo','Galena and pyrite · second half of 19th century onward, end unknown')}
 terms=dict(Pb='Galena',Zn='Sphalerite',Au='Gold',Ag='Silver',K='Kaolin',Q='Quartz',C='Graphite',W='Wolframite',Ma='Magnetite',F='Feldspar',A='Aggregate')
 labels='Pb Zn Ag Au|K|C|Pb Zn|Q W / Q|K|Ma|K Q|W|W|K|Q|K Q|Q / K|K Q|K|F Q|K|Q|C|Q|Q|Q / Q / K Q|K F Q|K|Q|Pb Ag'.split('|')+['A']*6
 def points(k):
  return [(x,y,a)for c in ('green','red')for x,y,a in spots(k,c)if (x<600 if k=='min'else y<620)]
 out=[]
 for i,((x,y,a),(u,v,b),code)in enumerate(zip(points('hk1'),points('min'),labels,strict=True),1):
  assert (a>54)==(b>54)==('/'in code)
  e=round(820000+(x-238.5)*20000/238.5);n=round(840000-(y-145)*20000/239)
  lon,lat=project(2326,e,n)
  gap=distance(lon,lat,*project(2326,820000+(u-211)*20000/211,840000-(v-127)*20000/211))
  kind='Quarry'if code=='A'else 'Mine group'if a>54 else 'Mine'
  material=', '.join(dict.fromkeys(terms[s]for s in code.split()if s!='/'))
  name,annex=names.get(i,(kind+' · CEDD '+str(i),''))
  note='Legend codes describe minerals at a site. Only the annex identifies major products.'
  if i in [13,14,15,22,23,24]:note='Crowded lettering · tentative code assignment. See both maps.'
  if i==26:note='Q by the square. The nearby W label does not establish Sha Lo Wan mine identity.'
  if i==9:note='W square without printed name. Lin Fa Shan is a lead only.'
  if code=='A':note='Triangle denotes an aggregate quarry. No claim about rock type or current operation.'
  out.append(dict(key='HKM-'+str(i),name=name,country='Hong Kong',kind=kind,material=material,codes=code,annex=annex,
    raw=f'{x},{y} px · {a} pixels',comparison=f'{u},{v} px · {b} pixels',gap_m=gap,E=e,N=n,lon=lon,lat=lat,
    file='hk1.jpg',locator=f'CEDD ch. 8 Fig. 1 · {kind} · {x},{y} px',note=note,hold=''))
 for i,name,raw,e,n,mat,note in [(34,'Ho Chung','4275 2428',842750,824280,'Wolframite','Small-scale vein working. Fig. 1 uses a former prospect symbol in this vicinity.'),
  (35,'Tung Lo Wan · Sha Tin','370 268',837000,826800,'Feldspar','Pegmatite working. Do not conflate with a nearby K Q square.')]:
  x,y=project(2326,e,n)
  out.append(dict(key='HKM-'+str(i),name=name,country='Hong Kong',kind='Working',material=mat,codes='',annex='',raw=raw,comparison='',gap_m='',E=e,N=n,lon=x,lat=y,
    file='mine1.pdf',locator='Memoir 1 · PDF 71 · printed 73 · '+raw,note=note,hold=''))
 return spatial(out)

def salt():
 out=[]
 for key,name,raw,x,y,comparison,u,v,file,loc,note in [
  ('CVS-1','Pedra de Lume · Sal','16.772981, −22.900904',-22.900904,16.772981,'N16 47 47.53 W22 56 03.65',-(22+56/60+3.65/3600),16+47/60+47.53/3600,'azores.html','MacPaleo · Caldeira · coordinates','Crater reference. IPC documents salt extraction. UNESCO tentative list 6106 gives a different position.'),
  ('CVS-2','Porto Inglês · Maio','15°09′24″N 23°13′36″W',-(23+13/60+36/3600),15+9/60+24/3600,'15°09′16″N 023°13′33″W',-(23+13/60+33/3600),15+9/60+16/3600,'maio.pdf','Ramsar 2182 header vs description · extraction in Maio field guide PDF 28','Wetland reference. The text and header differ. No individual evaporating pan identified.')]:
  out.append(dict(key=key,name=name,country='Cabo Verde',material='Salt',raw=raw,comparison=comparison,gap_m=distance(x,y,u,v),
   lon=round(x,6),lat=round(y,6),other_lon=round(u,6),other_lat=round(v,6),file=file,locator=loc,note=note,hold=''))
 return spatial(out)
def belt():
 out=[]
 for i,(name,x,y,kind)in enumerate([('Harena',516,439,'Mine'),('Bisha',592,299,'Mine'),('Northwest',582,268,'Deposit'),('Asheli',254,502,'Deposit'),('Hambok',418,482,'Deposit'),('Aderat',439,410,'Showing'),('Shabayt',347,460,'Showing'),('Tekawda',415,598,'Showing')],1):
  e=round(310000+(x-87)*35000/604);n=round(1725000-(y-140)*30000/517)
  u,v=project(32637,e,n)
  out.append(dict(key='HAR-'+str(i),name=name,country='Eritrea',kind=kind,material='Gold'if i==1 else '',raw=f'{x},{y} px',E=e,N=n,lon=u,lat=v,
   file='bdoc.pdf',locator='Nevsun 2017 · Fig. 4 · PDF 34 · '+name,note='Open pits on p. 33. See mining history on p. 52.'if i<3 else 'Classification follows the symbol in Fig. 4.',
   hold=''if i==1 else 'Already mapped · AFR-ERI001'if i==2 else 'No extraction inferred'))
 return spatial(out)
def mapped():return [t for k in ('harbour','salt','belt')for t in read(k)if t['site']]
def register(put,links):
 u=urls()
 for f in basefiles:links['rift107/'+f]=u[f]
 for t in mapped():
  k=t['site'][:3];fields=t['material'].split(', ');file=t['file']
  pos,status,date,page={
   'hk1.jpg':('Map symbol · kilometre scale','Quarry · activity unknown'if t.get('kind')=='Quarry'else'Abandoned on map','CEDD · historical map',''),
   'mine1.pdf':('Memoir grid reference','Historical working','CEDD · Memoir 1','71'),
   'bdoc.pdf':('Mine symbol · approximate','Past production · gold cap','Nevsun · 2017','34'),
   'azores.html':('Crater reference','Historical saltworks','MacPaleo and IPC',''),
   'maio.pdf':('Wetland reference','Documented saltworks','Maio field guide · 2025','28')}[file]
  put(t['site'],k,float(t['lon']),float(t['lat']),t['country'],'',t['name'],status,fields[0],', '.join(fields[1:]),t.get('kind','Saltworks'),
   u[file]+('#page='+page if page else ''),t['material'],position=pos,file='rift107/'+file,locator=t['locator'],dated=date)
def make():
 for f in [harbour,salt,belt]:save(f.__name__,f())
districts=['Thiruvananthapuram','Kollam','Pathanamthitta','Kannur']
sheets=[[4,7,11,15],[21,25,29,34,37],[43,46,49,52,56],[130,132,137]]
def boxes(ts):
 # Consecutive digits in print order at the same baseline. Never assemble across a space or comma.
 x0=last=None;out=[]
 for x,y,c,color,s,font,*_ in ts:
  if not(c.isdigit()and s<=6 and 'ArialMT'in font):
   last=None;continue
  if last and y==last[1] and s==last[2]and .4*s<=x-last[0]<=.66*s:
   out[-1][0]+=c
  else:out.append([c,x,y,s])
  last=x,y,s
 return out
def markers(ts):
 red=[(x,y,s)for x,y,c,color,s,*_ in ts if c=='!'and tuple(color)==(.90196,0.,0.)]
 size=Counter(s for x,y,s in red).most_common(1)[0][0]
 return Counter((round(x,1),round(y,1),s)for x,y,s in red if s==size)
def mapindex(cached):
 import pdfplumber
 labels=defaultdict(list);fits={}
 for dist,group in enumerate(sheets):
  for i in group:
   k='km'+str(i)+'.pdf'
   if cached:ts=load('tc'+str(i))
   else:
    with pdfplumber.open(d/k)as doc:
     ts=[[round(c['x0'],3),round(c['top'],3),c['text'],c['non_stroking_color'],round(c['size'],2),c['fontname']]for c in doc.pages[0].chars]
   red=markers(ts)
   if i in (52,29,7,4,11,15,34,56,49,132,137):fits[k]=register_map(i,red)
   for label,x,y,s in boxes(ts):
    cx=x+s*len(label)*.278;cy=y+s/2
    near=sorted((round(math.hypot(u+w/2-cx,v+w/2-cy),2),u,v,w,j)for (u,v,w),j in red.items())
    gap,u,v,w,j=near[0]
    labels[dist,label].append((k,x,y,s,gap,u,v,w,j,near[1][0]if len(near)>1 else 9999))
 return labels,fits

def register_map(i,red):
 import numpy as np
 ds=next(j for j,g in enumerate(sheets)if i in g)
 pts=np.array([[a,-b] for a,b,_ in red])
 ts=[t for t in table('Ghat-map')if t['district']==districts[ds]and t['site']and t['material'].startswith('Granite')]
 big=np.array([[float(t['lon']),float(t['lat'])]for t in ts])

 base=big.min(0)
 pts1=pts
 if i==52:pts1=pts[np.linalg.norm(pts-[647.4,-636.8],axis=1)>20]
 ix=np.linspace(0,len(pts1)-1,min(45,len(pts1))).round().astype(int)
 near=pts1[ix]
 def trial(z):
  delta=(big[None,:,:]-base-near[:,None,:]*[z,z*.993]).reshape(-1,2)
  q=((1+delta)*1200).round().astype(int)
  val=q[:,0]*5000+q[:,1]
  v,w=np.unique(val,return_counts=True);idx=w.argmax();key,score=v[idx],w[idx]
  return (score,z,*(delta[val==key].mean(0)+base))
 best=max(trial(z)for z in np.arange(.00009,.000481,.000001))
 score,z,x,y=best;A=np.column_stack([pts1,np.ones(len(pts1))]);guess=pts1*[z,z*.993]+[x,y]
 for r in [170,140,90,75,60]:
  dd=np.linalg.norm(guess[:,None]-big[None,:],axis=2);gap,index=dd.min(1),dd.argmin(1)
  mask=gap<r/110500
  fit=np.linalg.lstsq(A[mask],big[index[mask]],rcond=None)[0]
  guess=A@fit

 assert mask.sum()>.90*len(pts1)
 return dict(i=i,controls=int(mask.sum()),held=int(len(pts)-len(pts1)),median=round(float(np.median(gap)*110500),1),fit=fit.tolist(),scale=round(float(z),7),dx=round(float(x),8),dy=round(float(y),8))
def at(f,u,v):
 a,b,c=f['fit']
 return tuple(round(u*a[j]-v*b[j]+c[j],6)for j in (0,1))
legends=[133,134,135,138,139,140,143]
def kannur(cached,labels):
 import ghat
 rows=[]
 for i in legends:
  if cached:grid=load('gr'+str(i))
  else:
   old=ghat.d
   try:
    ghat.d=d;grid=list(ghat.grids('km'+str(i),1,1))
   finally:ghat.d=old
  for pg,j,g in grid:
   assert g[0][:6]==['Sl.No.','Code','Mineral','Rocktype','Village','Locality']
   for ix,t in enumerate(g[1:],2):
    number,code,material,rock,village,locality=t[:6]
    taluk,sheet=('Thalipparamba',132)if i<138 else ('Thalassery',137)if i<143 else ('Kannur',130)
    raw=labels[3,code];a=[v for v in raw if v[0]=='km'+str(sheet)+'.pdf']
    rows.append(dict(key='KN-'+code,taluk=taluk,number=number,code=code,material=material,rock=rock,village=village,locality=locality,
        file='km'+str(i)+'.pdf',grid=j,row=ix,sha256=fingerprint(t[:6]),sheet='km'+str(sheet)+'.pdf',matches=len(a),other=len(raw)-len(a),
        boxes=' | '.join(str(x)+','+str(y)for _,x,y,*_ in a)))
 save('kannur',rows)
def leads(cached=False):
 index,fits=mapindex(cached)
 save('fit',[dict(file=k,**{a:b for a,b in v.items()if a!='fit'},coefficients=json.dumps(v['fit']))for k,v in fits.items()])
 kannur(cached,index)
 link={r['key']:r for r in table('Ghat-links')}
 fields={r['key']:r for r in table('Ghat-field')}
 out=[];summary=[]
 for g in [t for t in table('Ghat-contrasts')if t['pair']and t['single_village']]+[dict(key='KQF-612',links='KQF-612-1',village='Naranganam',labels='Charnockite')]:
  f=fields[g['key']];dist=districts.index(f['district'])
  groups=g['links'].split('|')
  located=[];marks=set();sturdy=[];files=set()
  for ref in groups:
   t=link[ref];a=index[dist,t['code']]
   for j,hit in enumerate(a or [None],1):
    k,x,y,s,gap,u,v,w,n,second=hit or ('',)*10
    lon=lat=residual=stable=''
    if hit and gap<=10 and k in fits and len(a)==1:
     lon,lat=at(fits[k],u,v)
     test_lon=float(f['lon'])-(100 if g['key']=='KQF-612'else 0)
     residual=distance(lon,lat,test_lon,f['lat'])
     located.append((lon,lat));marks.add((u,v));files.add(k)
     stable='yes'if second-gap>4 else 'crowded'
     sturdy.append(stable=='yes')
    out.append(dict(key=ref+'-'+str(j),field=f['key'],link=ref,code=t['code'],rock=t['rock'],locality=t['locality'],listed=t['listed'],hits=len(a),
      file=k,x=x,y=y,size=s,red_left=u,red_top=v,red_size=w,prints=n,gap_pt=gap,next_pt=second,stable=stable,
      fit_lon=lon,fit_lat=lat,field_gap_m=residual,trial='subtract 100°'if g['key']=='KQF-612'else''))
  span=max([distance(*a,*b)for a in located for b in located]or[0])
  verdict='Longitude trial'if g['key']=='KQF-612'else 'Incomplete labels'if len(located)!=len(groups)or len(files)!=1 else 'Crowded symbols'if not all(sturdy)else 'One printed position'if len(marks)==1 else 'Separate positions'
  summary.append(dict(key=g['key'],district=f['district'],village=g['village'],labels=g['labels'],codes=f['dmg'],count=len(groups),placed=len(located),stable=sum(sturdy),positions=len(marks),span_m=span,verdict=verdict,files='|'.join(sorted(files)),field_lon=f['lon'],field_lat=f['lat'],report=f['report'],page=f['page'],row=f['row']))
 save('leads',summary);save('labels',out)
def vertices():
 from shapely.geometry import Polygon
 src=pdftext(d/'cape.pdf');points=[];out=[]
 for pg in (5,6):
  for num,a,b in re.findall(r'\s(\d{1,2})\s+(2\d{5},\d+)\s+(5\d{4},\d+)',src[pg-1]):
   x,y=[float(z.replace(',','.'))for z in (a,b)]
   lon,lat=project(4826,x,y)
   out.append(dict(key=num,file='cape.pdf',page=pg,easting=a,northing=b,lon=lon,lat=lat,previous_m=round(math.dist((x,y),points[-1]),2)if points else ''))
   points.append((x,y))
 assert [int(r['key'])for r in out]==list(range(1,57))
 print('Closure test only',Polygon(points).area/1e4,math.dist(points[-1],points[0]))
 save('vertices',out)

def numeric(v):return float(v.replace('–','-').replace('−','-'))
def chemistry():
 p=pdftext(d/'koka.pdf')
 thermal=[];extracts=[];elements=[];stable=[];sulphur=[]
 sample=['KO-15','KO-16','KO-17','KO-3','KO-7','KO-14']
 def stage(t):return 'I'if t in sample[:3]or t=='KO-11'else 'II'
 endpoints=[]
 rows=[clean(s)for s in p[7].splitlines()if 'Type 'in s]
 for i,(raw,t)in enumerate(zip(rows,[x for j,x in enumerate(sample)for _ in range(3 if j<3 else 2)],strict=True),1):
  typ,desc,size,n,*z=raw.split('Type ')[1].replace(',','').split()
  ice=co=cl=partial=th=sal=pred=delta=''
  if typ=='I':ice,th,flag,sal,rho=z
  if typ=='II':co,partial,rho=z
  if typ=='III':co,cl,partial,th,flag,sal,rho=z
  if sal:
   assert flag=='(V)'
   def s(t):return 15.52022-1.02342*t-.05286*t*t if cl else 1.78*t-.0442*t*t+.000557*t**3
   calc=sorted(s(abs(numeric(v)))for v in (cl or ice).split('~'))
   for j,(value,printed)in enumerate(zip(sorted(abs(numeric(v))for v in (cl or ice).split('~'))[::(-1 if cl else 1)],sal.split('~')),1):
    def bounds(dx):
     low,high=sorted([s(max(0,value-dx)),s(value+dx)])
     return max(0,low-float(printed)-.05,float(printed)-.05-high)
    endpoints.append(dict(key=t+'-'+typ+'-'+str(j),sample=t,stage=stage(t),kind=typ,row=i,end='low'if j==1 else'high',input_C=value if cl else -value,reported=printed,calculated=round(s(value),4),difference=round(s(value)-float(printed),4),
       rounding_gap=round(bounds(.05),4),narrow_gap=round(bounds(.15),4),wide_gap=round(bounds(1.05),4)))
   pred='~'.join(f'{a:.2f}'for a in calc)
   delta=round(max(abs(a-float(b))for a,b in zip(calc,sal.split('~'))),3)
  thermal.append(dict(key=t+'-'+typ,sample=t,stage=stage(t),row=i,kind=typ,abundance=desc,size_um=size,n=n,tm_co2_C=co,tm_ice_C=ice,
    tm_clathrate_C=cl,th_co2_C=partial,th_C=th,total_flag=flag if th else '',wt_NaCl=sal,density_g_cm3=rho,
    calculated_endpoints=pred,max_abs_delta=delta,sha256=sha(raw.encode())))
 assert sum(int(r['n'])for r in thermal)==135
 save('thermal',thermal);save('endpoints',endpoints)
 old=[t for t in table('inclusion-chemistry')if t['source']=='min9040201']
 ions=['K+','Na+','Ca2+','Mg2+','Cl−','SO42−']
 assert [t['analyte']for t in old]==ions*5
 for i,line in enumerate([clean(s)for s in p[10].splitlines()if clean(s).startswith('KO-')],1):
  t,*vals=line.replace(' Stage II','').replace(' Stage I','').split()
  h=sha(line.encode())
  if i<=5:
   assert t==sample[i-1]and len(vals)==10
   for j,(k,v)in enumerate(zip(['H2O','CO2','CO','CH4']+ions,vals),1):
    if j>4:
     a=old[(i-1)*6+j-5]
     assert a['sample']==t+' · Stage '+stage(t)and a['reported_text']==v and a['unit']=='mg/L'
    elements.append(dict(key=t+'-'+str(j),sample=t,stage=stage(t),row=i,column=j,analyte=k,reported=v,unit='mol%'if j<=4 else 'mg/L',status='Gas scale unresolved'if j<=4 else 'Bulk ions · checked',qualifier='below'if v.startswith('<')else 'printed',locator=''if j<=4 else a['locator'],sha256=h))
   water,carbon,co,ch4,k,na,ca,mg,cl,so=vals
   nk=('>'if k.startswith('<')else '')+f"{float(na)/float(k.lstrip('<')):.2f}"
   cs=f"{float(cl)/float(so):.2f}"
   extracts.append(dict(key=t,stage=stage(t),row=i,water=water,co2=carbon,co=co,ch4=ch4,pair_sum=f"{float(water)+float(carbon):.3f}",
    K=k,Na=na,Ca=ca,Mg=mg,Cl=cl,SO4=so,Na_K_mass=nk,Cl_SO4_mass=cs,sha256=h))
  else:
   assert t==sample[i-6]
   q,dh,do,fluid,carbon,temp=vals
   calc=numeric(do)-(3.38e6/(273.15+float(temp))**2-3.40)
   stable.append(dict(key=t,stage=stage(t),row=i-5,host=q,dD_SMOW=dh,d18O_SMOW=do,d18O_fluid=fluid,d13C_VPDB=carbon,temp_C=temp,
    linear_check=round(calc,3),sha256=h))
 for j,line in enumerate([clean(s)for s in p[12].splitlines()if clean(s).startswith('KO-')],1):
  t,k,v=line.replace(' Stage II','').replace(' Stage I','').split()
  sulphur.append(dict(key=t+'-'+str(j),sample=t,row=j,stage=stage(t),mineral=k,d34S_CDT=v,sha256=sha(line.encode())))
 for name,r in [('extracts',extracts),('cells',elements),('isotopes',stable),('sulphur',sulphur)]:save(name,r)
binghi='https://nswdpe.intersearch.com.au/nswdpejspui/bitstream/1/2525/1/Geological%20Survey%20Report%20No%2042%20Mineral%20Deposits%20in%20the%20Binghi%20District%20Northern%20New%20South%20Wales%201966.pdf'
def patterns():
 from itertools import combinations
 source=table('Overprint-records');windows=table('Ghat-windows')
 base={'pyrite','sphalerite','chalcopyrite'}
 out=[];hits=[];pairs=[]
 for t in windows:
  key=t['key'];rows=[r for r in source if r['candidate']==key]
  selected=[]
  for q in rows:
   terms=set(q['strict_mapped_list'].split('|'))
   if base<=terms:
    marker=('both'if 'chalcocite'in terms else 'covellite')if 'covellite'in terms else 'chalcocite'if 'chalcocite'in terms else 'neither'
    k=key+'-'+q['source']+'-'+q['code']
    h=dict(key=k,window=key,marker=marker,sulphate='listed'if 'chalcanthite'in terms else '',source=q['source'],code=q['code'],
     row=q['original_row'],atlas_id=q['atlas_id'],position=q['position'],name=q['name'],lon=q['longitude'],lat=q['latitude'],minerals=q['strict_mapped_list'],n=q['mapped_count'],
     field=q['evidence'],sha256=fingerprint(q))
    hits.append(h);selected.append(h)
  for a,b in combinations(selected,2):
   if a['marker']==b['marker']or a['source']!=b['source']:continue
   u,v=[set(x['minerals'].split('|'))-base-{'chalcocite','covellite'}for x in (a,b)]
   pairs.append(dict(key=key+'-'+a['source']+'-'+a['code']+'-'+b['code'],window=key,a=a['key'],b=b['key'],distance_m=distance(a['lon'],a['lat'],b['lon'],b['lat']),
     shared='|'.join(sorted(u&v)),left='|'.join(sorted(u-v)),right='|'.join(sorted(v-u)),intersection=len(u&v),union=len(u|v),
     jaccard=round(len(u&v)/len(u|v),4)if u|v else '',difference=len(u^v)))
  c=Counter(h['marker']for h in selected)
  def trio(q):return {'chalcanthite','pyrite','chalcopyrite'}<=set(q['strict_mapped_list'].split('|'))
  out.append(dict(key=key,place=t['place'],target=t['mineral'],total=len(rows),core=len(selected),neither=c['neither'],covellite=c['covellite'],chalcocite=c['chalcocite'],both=c['both'],
    contrasts=sum(p['window']==key for p in pairs),three=sum(trio(q)for q in rows),three_ids='|'.join(q['source']+'-'+q['code']for q in rows if trio(q)),test=t['test']))
 save('windows',out);save('hits',hits);save('pairs',pairs)
def growth():
 out=[]
 def add(locality,code,early,late,basis,limit,k,page,where):
  out.append(dict(key=str(len(out)+1),locality=locality,code=code,first=early,second=late,basis=basis,limit=limit,file=k,page=page,locator=where))
 add('Bailiff Lode','105496','Galena grains','Covellite coating','A pocket on the east wall near the face is tied to assay B 7.',
     'The coating postdates the surface. No reaction extent or fluid is specified.','binghi','','Report 42 · Bailiff Lode · after Fig. 1 · B 7')
 add('Copper Lode','105497','Chalcopyrite','Partial alteration dominated by covellite','The authors identify supergene alteration. The same passage describes galena and sphalerite inclusions within chalcopyrite.',
     'Inclusions here are minerals. No dissolved concentrations follow.','binghi','','Report 42 · Mineralogy · Chalcopyrite, first paragraph')
 add('Bailiff Lode','105496','Rutile inclusions','Cassiterite host','A polished section at the adit face contains abundant enclosed rutile.',
     'Enclosure alone leaves the relative timing of crystallisation open.','binghi','','Report 42 · Bailiff Lode · adit face near B 7')
 add('Copper Shaft','','Chalcocite and galena','Separate shaft southeast of Bailiff','The report lists chalcocite here and describes galena in a chalcocite concentrate.',
     'The shaft, the Bailiff adit and Copper Lode have different locators. Do not transfer the shaft evidence to either lode.','binghi','','Report 42 · Galena and Bailiff Lode, after Fig. 1')
 add('Copper Lode','105497','Chalcopyrite and pyrite','Associated cassiterite','The northern pit in albitite also has microscopic sphalerite, galena, rutile and pyrrhotite.',
     'The pit description confirms the association. It gives no order between these grains.','binghi','','Report 42 · Copper Lode · Fig. 2 and northern pit')
 add('Hilarion mine','1936','Chalcopyrite and pyrite','Chalcanthite','The caption explicitly interprets the blue material as later than both sulphides.',
     'The photo alone cannot date the alteration or distinguish mine exposure from earlier weathering. No order between the two sulphides.','lavr.pdf',11,'Voudouris et al. 2021 · Fig. 6b')
 add('Esperanza mine','10472','Sphalerite-rich breccia','Upper marble','The authors locate the breccia in the Kamariza area.',
     'This is a host observation. The Hilarion caption does not transfer here.','lavr.pdf',9,'Fig. 5i')
 add('Adami mine','8008','Wulfenite','Mimetite','Two photographs from Adami in the Plaka area.',
     'The list combines Adami No. 2 and others. No specific adit or relative growth order established.','lavr.pdf',11,'Fig. 6f–g')
 add('Sounion 19','10471','Kapellasite','Type locality','The table identifies Sounion 19.',
     'A locality cross-check only. No copper sulphide replacement sequence in that cell.','lavr.pdf',12,'Table 1 · Kapellasite · ref. 86')
 add('Bisha','','Sphalerite and chalcopyrite','Chalcocite, covellite, digenite and native copper','The technical report describes replacement in the enriched zone and also lists minor covellite in the primary zone.',
     'The primary zone is a spatial designation. It does not prove primary origin for each grain. The cited 36-core-sample report 846 is unpublished (PDF 309).','srk.pdf',66,'Printed 65 · Supergene and Primary zones')
 add('Bisha','','Pyrite, sphalerite and chalcopyrite','Chalcocite replacement','The authors describe a weathering section studied by X-ray diffraction.',
     'Conference abstract. The mineral inventory alone cannot identify which grain was replaced.','abstract.pdf',20,'Halama and Stanley 2012 · weathering section')
 add('Bisha','','Oxidation of massive sulphide','Copper redeposited at depth','The filing links near-surface leaching to enrichment at the sulphide interface. Covellite dominates its account.',
     'The commodities recovered from each zone do not reveal the composition of the original fluid.','bdoc.pdf',38,'Oxide and Supergene · PDF 37–38')
 add('Harena','','Massive sulphides','Weathered cap','Pyrite, chalcopyrite and sphalerite recur here. The report describes a weakly developed enriched zone and an oxidised gold cap.',
     'Sharing three sulphides with Bisha does not imply equivalent enrichment.','bdoc.pdf',38,'Primary Sulphide · Harena')
 add('Koka','','Stage I gold and sulphide-bearing veins','Stage II milky quartz veins','Pyrite and chalcopyrite recur. Galena and sphalerite are described in the early veins.',
     'Read the two vein populations separately. A shared name does not date a grain.','koka.pdf',5,'Fig. 3 and §3')
 add('Koka','','Carbonate, sericite and silica','Chlorite or pyrite alteration','The feasibility study allows several alteration phases and multiple vein episodes.',
     'No one-to-one assignment to the later study’s two stages.','asx.pdf',10,'Project geology · printed 2.5')
 save('growth',out)
def trace():
 evidence={t['code']:t for t in read('hits')if t['window']=='L45'}
 rows=[]
 for code,name,carrier,relation,subject,refs in [
  ('105496','Bailiff Lode','Galena','coated by','Covellite','1|3|4'),
  ('105497','Copper Lode','Chalcopyrite','altered to','Covellite','2|5|4')]:
  q=evidence[code];other=evidence['105497'if code=='105496'else '105496']
  a,b=[set(t['minerals'].split('|'))for t in [q,other]]
  assert q['source']=='MED'and q['name'].lower().startswith(name.lower())and carrier.lower()in a and 'covellite'in a
  rows.append(dict(key=code,name=name,precursor=carrier,relation=relation,product=subject,refs=refs,
   shared='|'.join(sorted(a&b)),additional='|'.join(sorted(a-b)),gap_m=distance(q['lon'],q['lat'],other['lon'],other['lat']),hit=q['key']))
 save('section',rows)
 reasons={
 'ERI0002':'Four commodities at Bisha match the existing USGS feature. Fig. 4 plots the mine separately from Harena. The property centre is not a pit.',
 'ERI0003':'Gold and Koka match the existing USGS feature. The laboratory sample positions are not inferred from the mine marker.',
 'ERI0006':'Assab and salt works identified. A city name does not locate an individual pan.',
 'ERI0007':'Massawa and salt works identified. Look for an evaporation works plan.',
 'ERI0008':'Gheleb granite. Need quarry identifier or survey plan.',
 'ERI0009':'Gogne marble. Need quarry identifier or survey plan.',
 'CPV0001':'Pedra de Lume crater position falls outside the atlas land mask. The alternative heritage position is over four kilometres away.',
 'CPV0002':'Salt at Porto Inglês, Maio. Use only the Ramsar wetland reference. The private operator and exact harvesting pan remain open.',
 'CPV0003':'Sal. The yearbook lists cement. USGS AFR-CPV001 gives aggregates. No specific quarry match.',
 'CPV0004':'Santiago. The yearbook lists salt. USGS AFR-CPV002 gives aggregates. No specific quarry match.'}
 fac=table('facilities');book=table('Yearbook')
 import kafubu
 rows=[]
 for k,reason in reasons.items():
  lines=[t for t in book if t['facility']==k];first=lines[0];code=first['site']
  assert {q['site']for q in lines}=={PLACE.get(k,kafubu.PLACE.get(k,''))}
  gis=[t for t in fac if t['site_id']==code]
  if gis:assert {t['name']for t in gis}=={first['name']}and {t['commodity']for t in gis}=={t['commodity']for t in lines}
  cross=read('belt')[1]if k=='ERI0002'else None
  gap=distance(gis[0]['longitude'],gis[0]['latitude'],cross['lon'],cross['lat'])if cross else ''
  rows.append(dict(key=k,name=first['name'],date=first['currentness'],place=first['place'],products=', '.join(t['commodity']for t in lines),entry='|'.join(t['entry']for t in lines),source=first['source'],
    feature='|'.join(t['row']for t in gis),gis=gis[0]['source']if gis else '',map_gap_m=gap,site=code,decision=reason))
 save('links',rows)

def sources():
 u=urls();out=[];pp=[]
 extra=['abstract.pdf','srk.pdf','lavr.pdf']+['km'+str(i)+'.pdf'for group in [*sheets,legends]for i in group]
 keep={'srk':[66,94,100,156,309],'abstract':[20,27],'bdoc':[33,34,37,38,52],'koka':list(range(5,14)),'lavr':[9,10,11,12],'maio':[28],'cape':[5,6],'asx':[6,9,10],'hkleg':[1],'mine1':[71]}
 for k in basefiles+extra:
  path=d/k;b=path.read_bytes()
  if k.endswith('.pdf'):assert b.startswith(b'%PDF')
  out.append(dict(file=path.as_posix(),url=u[k],bytes=len(b),sha256=sha(b),scope='Source snapshot'))
  if k.endswith('.pdf'):
   q=pdftext(path)
   for pg in keep.get(path.stem,[1]):
    text=clean(q[pg-1])
    pp.append(dict(file=k,page=pg,characters=len(text),sha256=sha(text.encode())if text else '',scope='Layout text'if text else 'Image only · verify file'))
 save('sources',out);save('pages',pp)
 save('external',[dict(key='binghi',url=binghi,source='McClatchie, Fitzpatrick and Irvine · NSW Geological Survey Report 42 · March 1966',locator='Mineralogy · Galena and Chalcopyrite. Ore bodies · Bailiff Lode, B 7 and Copper Lode, Figs 1–2',access='Indexed report text only · archive returned an HTML challenge to direct download'),
 dict(key='ramsar',url=ramsar,source='Ramsar · Cabo Verde annotated list',locator='2182 · site heading and description, 3 July 2013',access='Indexed PDF only · direct file access refused')])

counts={"section":2,"windows":54,"hits":121,"pairs":127,"growth":15,"thermal":15,"endpoints":24,"extracts":5,"cells":50,"isotopes":5,"sulphur":13,"leads":28,"labels":146,"kannur":685,"harbour":35,"belt":8,"salt":2,"vertices":56,"links":10}
def build(original=False):
 if original:
  make();leads();chemistry();vertices();sources()
 patterns();growth();trace()
 assert len(mapped())==30 and all(float(t['gap_m'])<180 for t in read('harbour')if t['gap_m'])
 assert len(read('sources'))==41 and len(read('fit'))==11 and len(read('external'))==2
 assert len([r for r in read('pairs')if r['difference']=='0'])==1
 assert sum(int(t['total'])for t in read('windows'))==2851
 assert [(t['sample'],t['kind'])for t in read('endpoints')if float(t['narrow_gap'])>0]==[('KO-17','III'),('KO-7','III'),('KO-14','I')]
 assert all(float(t['wide_gap'])==0 for t in read('endpoints'))
 assert all(round(float(t['linear_check']),1)==float(t['d18O_fluid'])for t in read('isotopes'))
 assert {r['key']for r in read('leads')if r['verdict']=='One printed position'}=={'KQF-295','KQF-334'}
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')})
 payload['urls'].update({s['key']:s['url']for s in read('external')})
 payload['urls'].update({Path(s['file']).name:s['url']for s in table('Ghat-sources')if Path(s['file']).stem in ['thir','kol','path']})
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Rift.json',b)
 print('Rift',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Rift*')if p.suffix in ('.csv','.json')}==manifest['rift_audits']
 from study_pack import verify_register
 verify_register(root,'Rift')
 assert {k for k in rows if k.startswith(('HKM-','CVS-','HAR-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4]==t['material'].split(', ')[0],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

"""Far East, Alaska and Canadian Cordillera. Run here with --sources to reopen originals.
The 1997 text files contain embedded carriage returns. Record boundaries need the next map ID.
"""
from pathlib import Path
import sys,io,csv,re,json
from collections import Counter,defaultdict
from disc import sha,dist,ref,rows,root
cache=Path('atlas36/taimyr38')
def emit(s,b):
 p=root/('Vugg-FarEast'+s)
 if '--write'in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(name,items):
 a=list(items)
 out=io.StringIO(newline='')
 w=csv.DictWriter(out,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 emit('-'+name+'.csv',out.getvalue().encode('utf-8-sig'))
def read(k):return ref('FarEast-'+k)
def norm(s):return ' '.join(s.split())
def pdf(name):
 import fitz
 return fitz.open(cache/(name+'.pdf'))
def sources():
 a=[]
 for name in ['1_readme.txt','lode.txt','plac.txt','rfe93.pdf','rfe96.pdf','lode.pdf','rfe96key.pdf','rfenaref.pdf','karal17.pdf','kekura.pdf']:
  b=(cache/name).read_bytes()
  url=(cache/(name+'.url')).read_text('utf8').strip()
  a.append(dict(file=name,url=url,bytes=len(b),sha256=sha(b)))
 table('sources',a)
 pages=[]
 for f,nums in [('rfe93',range(192,201)),('rfe96key',[1,2,34,35,36]),('karal17',range(1,20)),('kekura',[3,4,91])]:
  with pdf(f)as doc:
   for i in nums:
    pages.append(dict(source=f+'.pdf',page=i,sha256_text=sha(doc[i-1].get_text().encode())))
 table('pages',pages)
def survey():
 import footprints,numpy as np
 out=[]
 for kind,f,book in [('L','lode','lode'),('P','plac','rfe96')]:
  raw=(cache/(f+'.txt')).read_bytes()
  starts=[m.start()for m in re.finditer(rb'(?<=\r)[A-Z]\d\d-\d+[a-c]?\t',raw)]
  headers=[]
  clipped=[]
  def clean(s):return re.sub('[^a-z0-9]','',s.lower())
  with pdf(book)as doc:
   for i,p in enumerate(doc,1):
    w=sorted(p.get_text('words'),key=lambda v:v[1])
    for x,y,_,_,k,*_ in w:
     if x<115 and re.fullmatch(r'[A-Z]\d\d-\d+[a-c]?',k):
      coord=[v[4] for v in w if abs(v[0]-80)<3 and 5<v[1]-y<31]
      first=min((v for v in w if 139<v[0]<(258 if kind=='L'else 286)and -4<v[1]-y<6),key=lambda v:v[0])[4]
      band=clean(' '.join(v[4]for v in p.get_text('words')if y-4<v[1]<y+42))
      headers.append((k,i,y,coord,first,band))
  assert len(starts)==len(headers)==(1079 if kind=='L'else 161)
  for i,((key,page,y,coord,first,band),start,end)in enumerate(zip(headers,starts,starts[1:]+[len(raw)]),1):
   block=raw[start:end].rstrip(b'\r')
   r=[norm(x) for x in block.decode('cp1252').replace('¿','°').split('\t')]
   assert len(r)==(19 if kind=='L'else 22)
   assert r[0]==key and coord==r[9:11] and r[1].startswith(first),(key,first)
   model,major,minor=r[11:14]if kind=='L'else r[2:5]
   # Header-band consistency only. A short commodity substring may occur elsewhere in the band.
   assert all(clean(s)in band for s in (model,major,minor)),key
   if clean(r[1])not in band:clipped.append(key)
   out.append(dict(key='FE'+kind+'-'+str(i).zfill(4),series=kind,number=key,name=r[1],model=model,major=major,minor=minor,
    lat_dms=r[5],lon_dms=r[6],lat=r[7],lon=r[8],print_lat=r[9],print_lon=r[10],source_region=r[18]if kind=='L'else '',
    references=r[16 if kind=='L'else 20],file=f+'.txt',ordinal=i,line=raw.count(b'\r',0,start)+1,
    byte_offset=start,length=len(block),sha256=sha(block),pdf=book+'.pdf',page=page,y_pt=round(y,1)))
  assert clipped==(['M10-33','N09-03','N10-06','O05-05','P04-07','P06-24','P08-14','R53-03']if kind=='L'else [])
 flags=footprints.units(np.array([(float(r['lon']),float(r['lat']))for r in out]),ref('country-coverage'))
 for r,c in zip(out,flags):r['interior']=c
 table('survey',out)
def validate(r):
 for axis,limit in [('lat',90),('lon',180)]:
  s=r[axis+'_dms']
  d,m,t=map(int,s[:-1].split())
  v=float(r[axis])
  assert 0<=d<limit and 0<=m<60 and 0<=t<60 and s[-1]in ('N' if axis=='lat'else 'WE')
  assert abs((d+m/60+t/3600)*(-1 if s[-1]=='W'else 1)-v)<1e-8
  dm=r['print_'+axis]
  assert dm[-1]==s[-1] and dm[-2]=="'"
  a,b=map(int,dm[:-2].split('°'))
  assert a==d and 0<=b<=60 and abs(60*a+b-60*abs(v))<.500001
 assert r['name']and r['major']
def screen():
 a=read('survey')
 places=defaultdict(list)
 coord=lambda k,x,y:(k,round(float(x)*3600),round(float(y)*3600))
 for t in ref('NE-Asia'):
  places[coord(t['entry'][0],t['longitude'],t['latitude'])].append(t)
 matches=[]
 points=[]
 shared=defaultdict(list)
 for r in a:shared[float(r['lon']),float(r['lat'])].append(r['key'])
 for r in a:
  validate(r)
  c=r['interior']
  expected={'Russia':'RU','Canada':'CA','Alaska':'US','':''}[r['source_region']]
  hold='No single land interior'if not c else 'Region disagrees with map'if expected and c!=expected else ''
  assert c in ('RU','US','CA')or hold
  candidates=places[coord(r['series'],r['lon'],r['lat'])]
  for t in candidates:
   matches.append(dict(key=r['key'],entry=t['entry'],site=t['site'],name=t['name'],code=t['code'],
    decision=t['decision'],same_name=int(t['name'].casefold()==r['name'].casefold()),
    km=dist(r['lon'],r['lat'],t['longitude'],t['latitude']),line=t['line'],source=t['source'],sha256=t['sha256']))
  # Nominal 1:1,000,000 sheet bounds are only a consistency screen.
  x,y=float(r['lon']),float(r['lat'])
  west=(int(r['number'][1:3])-1)*6-180
  south=(ord(r['number'][0])-ord('A'))*4
  others=' '.join(k for k in shared[x,y]if k!=r['key'])
  outside=int(not(west<=x<=west+6 and south<=y<=south+4))
  points.append(dict(key=r['key'],other_positions=others,outside_sheet=outside,code=''if hold else c,hold=hold,rollover=int("°60'"in r['print_lon']+r['print_lat']),
   shared_id=int(sum(t['series']==r['series']and t['number']==r['number']for t in a)>1),candidates=len(candidates)))
 table('screen',points)
 table('editions',matches)
def districts():
 # MAS suffix, published group assignment, 1993 map index and PDF pages, editorial reading.
 links=[
 ('0319','P54-01','','','Allakh-Yun','The MAS reference is a town. Placer district P54-01 reports about 23 t Au for 1940–64. The later survey repeats the district coordinates (P84). No basis to move the town or attach every working to one point.'),
 ('3081','P56-01','P56-01','192–193','East Kolyma','Debin-Srednikan, At-Yuryakh and Orotukan share one position in 1993. Only the Orotukan heading lists tin as well as gold. The later district lists gold and mentions cassiterite. The MAS tin code alone cannot establish tin production.'),
 ('3082','P57-01','P57-01','193','Taigonoss','MAS repeats both raw angles from the preceding East Kolyma record. Both survey editions place Taigonoss on the peninsula, citing at least twelve placers. The repeated coordinates suggest a copied location. The origin of the error is unproven.'),
 ('3084','Q56-01','Q56-01','193–194','Shamanikha','The earlier table splits Stolbov and Glukhariny. The later record groups them under Shamanikho-Stolbov. It describes buried valley deposits at depths of 15–70 m.'),
 ('3085','Q57-01','Q57-01','194','Khetachan','Both tables describe at least twelve placers. Dalniy, Topolevka and Ruslan are examples. The reference cannot locate those three workings separately.'),
 ('3088','Q58-01','Q58-01','195','Aliskerov','The main district and Egilkytveem share the printed position. Hydraulic exhaustion in the example does not establish closure across the district.'),
 ('3089','Q58-02','Q58-02','195','Stadukhin','The Yarakvaam name in MAS recurs in both accounts. The later summary reports at least twelve worked placers there. The survey gives one district coordinate.'),
 ('3091','Q59-01','Q59-02','196','Chaanay','The 1993 gold district exchanges numbers with the Omrelkai tin district. Its name and 170°06′ E distinguish it. The authors describe a buried Oligocene–Miocene valley that does not follow the modern drainage.'),
 ('3094','R60-02','R01-02','197–198','Ryveem','The 1993 proper district has 178°24′45″ E, the same longitude as the digital table. The lower river and coastal plain use rounded minutes. Titanium appears alongside gold and agate. No separate titanium mine established.'),
 ('3095','R60-03','R01-03','198','Kuvet','Match on the name and 178°19′04″ E across the numbering change. The later compilation describes partial exhaustion and recovery of nuggets.'),
 ('3096','R58-01','R58-01','198–199','Bilibino','Keperveem prints 165°60′ E. The digital longitude is 165°59′39″ E. The Karalveem placer separately prints 166°00′ E in 1993. The authors propose a Karalveem lode source. The vein samples belong to that bedrock study.'),
 ('3097','R59-03','R59-03','199','Ichuveem','The earlier table separates the group and M. Ichuveem example. Later authors describe reworking earlier mining deposits. Historic production status varies by scope and date.'),
 ('3098','R59-04','R59-04','200','Baraneecha','The earlier table puts Rauchan and Gremuchaya under Baraneecha. The later Rauchan district includes the Gremuchaya example. Its reported grade cannot be applied to the entire district.')]
 mas={t['key']:t for t in rows('mas')}
 plac={t['number']:t for t in read('survey')if t['series']=='P'}
 result=[]
 for suffix,n,old,pages,name,note in links:
  key='DM-452000'+suffix
  m=mas[key];r=plac[n]
  km=dist(m['lon'],m['lat'],r['lon'],r['lat'])
  conflict=suffix in ('0319','3082')
  assert km>300 if conflict else km<1
  result.append(dict(key=key,label=name,row=m['row'],archive=m['name'],point=m['POR'],north=m['north'],east=m['east'],lat=m['lat'],lon=m['lon'],commodity=m['commod'],
   map93=old,pages93=pages,survey=r['key'],map97=n,km=km,assessment='Location conflict'if conflict else 'District correspondence',note=note))
 assert {r['key']for r in result}=={r['key']for r in rows('unmatched')if r['code']=='RU'and not r['closest']}
 assert all(result[1][w]==result[2][w]for w in ['north','east','lat','lon'])
 table('districts',result)
def karalveem():
 # Read the merged sample/location cells separately from the ten printed data lines.
 a=pdf('karal17')
 w=a[17].get_text('words')
 left=[v[4]for v in w if 50<v[0]<142 and 159<v[1]<336]
 assert left=='3002 Жила 36, гор. 520, шт-19 3006-2 Жила 45, гор. 520, шт-19 3015 Зона 75, гор. 480, шт-6 3032 Жила 3а, гор. 680, шт-5'.split(),left
 o=[]
 for i,loc in enumerate([0,1]+[2]*4+[3]*4):
  sample,body,num,_,level,adit=left[6*loc:6*loc+6]
  y=[175,210,234,247,260,274,287,300,314,327][i]
  cells=sorted(v for v in w if v[0]>144 and abs(v[1]-y)<1.5)
  typ,eut,ice,hyd,carbon,mix,th,sal,system=[v[4]for v in cells]
  assert all(l<v[0]<h for l,h,v in zip([145,179,214,250,288,323,355,398,439],[178,213,249,286,322,354,397,438,540],cells))
  o.append(dict(key='K'+str(i+1),pdf='karal17.pdf',page=18,printed=43,table=7,row=i+1,y_pt=round(cells[0][1],1),
   sample=sample,location=('Vein 'if body=='Жила'else 'Zone ')+num[:-1].replace('а','a'),level=level[:-1],adit=adit[3:],
   host='Quartz',type=typ,eutectic_C=eut,ice_C=ice,hydrate_C=hyd,CO2_melt_C=carbon,CO2_hom_C=mix,hom_C=th,
   calculated_wt_pct_NaCl_eq=sal,proposed_system=system))
 table('groups',o)
 p=a[16]
 labels=[t for t in p.get_text('words')if 53<t[0]<142 and 174<t[1]<616]
 minerals='Epidote|Axinite|Muscovite|Chlorite|Sericite|Beryl|Actinolite|Apatite|Quartz|Ankerite|Siderite|Calcite|Scheelite|Pyrrhotite|Arsenopyrite|Pyrite|Sphalerite|Galena|Chalcopyrite|Fahlore|Schirmerite?|Native Bi|Native Au|Fe hydroxides|Mn hydroxides|Scorodite|Anglesite|Cerussite|Calamine|Gypsum'.split('|')
 ys=sorted(set(round(t[1],1)for t in labels))
 assert len(ys)==len(minerals)==30
 strokes=[]
 for v in p.get_drawings():
  b=v['rect']
  if v['color']!=(0,0,0)or not (170<b.y0<618 and b.x0>135):continue
  assert len(v['items'])==1 and b.height<1
  i=min(range(30),key=lambda i:abs(ys[i]+6-b.y0))
  assert abs(ys[i]+6-b.y0)<6.5
  strokes.append(dict(key='G'+str(i+1),row=i+1,label=' '.join(t[4]for t in labels if round(t[1],1)==ys[i]),
   mineral=minerals[i],x1=round(b.x0,2),x2=round(b.x1,2),y=round(b.y0,2),width=round(v['width'],2),
   dashed=int(v['dashes']!='[] 0'),page=17,printed=42,table=6))
 assert len(strokes)==47 and len(set(t['row']for t in strokes))==30
 table('strokes',sorted(strokes,key=lambda r:r['y']))
 z=norm(a[14].get_text())+' '+norm(a[15].get_text())
 assert 'Кекура'in norm(a[18].get_text()).split('14. Кряжев')[1].split('15. Мельников')[0]
 held=[]
 for unit,s in [('g/kg H2O','Na 0,87 K 0,07 Ca 0,03 Mg 0,03 Cl 0,03 SO4 0,06 HCO3 0,91'),
  ('g/L','Mineralization 25'),('mg/kg H2O','Li 40 B 550 Rb 2 Sr 2 Sb 4 As 335 Ba 1 Pb 6 Zn 160 Cu 80 Ni 3 Sn 1 W 1')]:
  it=iter(s.split())
  for k,v in zip(it,it):
   assert (k+' '+v if k!='Mineralization'else 'минерализация 25')in z
   held.append(dict(analyte=k,value=v,unit_as_printed=unit,page=15 if len(held)<13 else 16,
    citation_page=19,reference=14,disposition='Unassigned bulk values. Cited work names Kekura. No Karalveem sample join.'))
 table('unassigned',held)
 a.close()
def kekura():
 with pdf('kekura')as doc:
  p=doc[90]
  s=norm(p.get_text())
  assert 'Кекура'in s and 'Каральвеем'not in s and 'Кряжев'in s
  assert 'кварце (120)'in s and 'валового анализа (6)'in s
  w=sorted(p.get_text('words'))
  def cell(y,x=282,end=512):
   return ' '.join(t[4] for t in w if x<t[0]<end and abs(t[1]-y)<1.2).replace('\uf02d','–')
  assert cell(505)=='KCl-NaHCO3 (-12.5…-7ºС)'
  out=[]
  for j,zone in enumerate(['Krutaya','Pologaya','Ore field flank']):
   def col(y):return cell(y,283+75*j,358+75*j)
   label=col(438)+' '+col(448)
   assert label==['Рудная зона Крутая','Рудная зона Пологая','Фланг рудного поля'][j],label
   out.append(dict(key='Kek'+str(j+1),deposit='Kekura',zone=zone,original=label,pdf='kekura.pdf',page=91,printed=89,column=j+1,
    quartz_hom_C=col(493),NaCl_equiv_pct=col(515),bulk_Cl_g_kg_H2O=col(537),
    mol_CO2_H2O=col(558),mol_CO2_CH4=col(569),mol_Na_K=col(579),mol_K_Rb=col(589),
    indicator_elements=col(619)))
  table('kekura',out)
def growth():
 a=read('strokes')
 # Stage bounds read against the rendered column rules. Some paths extend under the cell clipping masks.
 cols=[146,228,296.5,365,440,538]
 out=[]
 for i in range(1,31):
  items=[r for r in a if int(r['row'])==i]
  # Ignore the small tails of strokes at a column rule. Preserve individual vectors for inspection.
  phases=[k+1 for k,(l,h)in enumerate(zip(cols,cols[1:])) if any(min(h,float(r['x2']))-max(l,float(r['x1']))>=15 for r in items)]
  m=items[0]
  out.append(dict(key=m['key'],row=i,mineral=m['mineral'],label=m['label'],stages=' '.join(map(str,phases)),
   dashed=max(r['dashed']for r in items),page=17,printed=42,table=6))
 assert [v['stages']for v in out]==['1','1','1','1 4','1 4','2','4','4','1 2 3 4','1 3','3','1 3 4','3','1','2 3 4','2 4','3','3','1 3','3','3','3','2 3 4','5','5','5','5','5','5','5']
 table('growth',out)
def build(original):
 if original:
  sources();survey();karalveem();kekura()
 screen();districts();growth()
 names='sources survey screen editions districts groups growth unassigned kekura'.split()
 d={k:read(k)for k in names}
 r=d.pop('screen')
 assert len(d['survey'])==len(r)==1240
 for t,c in zip(d['survey'],r):
  assert t['key']==c['key']
  t.update(c)
 assert len({v['key']for v in d['survey']})==1240
 assert Counter(t['code']for t in r)=={'RU':664,'CA':256,'US':280,'':40}
 assert sum(int(v['rollover'])for v in r)==17
 assert sum(int(v['shared_id'])for v in r)==4
 assert sum(int(v['outside_sheet'])for v in r)==12
 assert len({(float(t['lon']),float(t['lat']))for t in d['survey']if not t['hold']})==1194
 assert len(d['editions'])==259 and len({v['key']for v in d['editions']})==251
 assert all(not next(v for v in r if v['key']==z['survey'])['hold']for z in d['districts'])
 assert [v['calculated_wt_pct_NaCl_eq']for v in d['groups']]==['4,65','2,35','3,39','5,86','4,8','3,39','4,5','4,18','4,96','5,11']
 assert [v['sample']for v in d['groups']]==['3002','3006-2']+['3015']*4+['3032']*4
 assert len(d['unassigned'])==21
 assert [' '.join(list(t.values())[8:])for t in d['kekura']]==[
  '290–230 9.7…8.7 1.2 0.015 58 2 1700 W Mo Ba Sr',
  '270–230 9.0…7.0 0.3 0.007 56 6 870 Pb Zn',
  '250–180 5.7…3.7 1.1 0.002 4 8 380 Bi Cu Mo W']
 assert all(v['pdf']in {p['file']for p in d['sources']}for v in d['survey']+d['groups'])
 emit('.json',(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf8'))
 print('Far East · 1,240 records, 40 held, 259 edition pairs, 13 districts, 30 stage rows and ten fluid populations')
def hashes():return {p.name:sha(p.read_bytes())for p in sorted(root.glob('Vugg-FarEast*'))if p.suffix in ('.csv','.json')}
def verify(records,manifest,original):
 build(original)
 assert manifest['far_audits']==hashes()
 assert not any(t['key']in records for t in read('survey'))
 assert all(not r['site']or r['site']in records for r in read('editions'))
if __name__=='__main__':build('--sources'in sys.argv)

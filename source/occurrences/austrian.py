"""GeoSphere Austria · four views of IRIS and separate fluid-evidence tests."""
from pathlib import Path
import sys,io,json,csv,re,math,struct,sqlite3
from collections import Counter,defaultdict
from yukon import table,blob,sha
root=Path('../..')
d=Path('iris95')
def get(k):
 if k=='urls' and ('--write' not in sys.argv or not (d/'urls.json').exists()):
  # A replay needs only the published register and its hashed snapshots.
  return {Path(t['file']).name:t['url'] for t in read('sources')}
 return json.loads((d/(k+'.json')).read_bytes())
def read(k):return table('Iris-'+k)
def save(k,rows):
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Iris-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def trim(t):return ' '.join((t or '').split())
def tab(k):
 m=get(k+'i');oid=m['objectIdFieldName'];ids=m['objectIds'];out=[]
 for i in range(math.ceil(len(ids)/1000)):
  file=k+'p'+str(i);r=get(file)
  assert 'error'not in r and 4258 in r['spatialReference'].values()
  for j,t in enumerate(r['features'],1):
   out.append(dict(**t['attributes'],**t['geometry'],file=file+'.json',ordinal=j))
 assert [v[oid]for v in out]==sorted(ids)and len(ids)==len(set(ids)),k
 return out
labels=['Prehistoric','Roman','Early medieval','Medieval']+[str(i)+'th century'for i in range(15,21)]+['21st century']
periods='PRAEHIST ROEMERZEITLICH FRUEHMITTELALTER MITTELALTER JH15 JH16 JH17 JH18 JH19 JH20 JH21'.split()
status={'in Betrieb':'Operating at survey','bei Bedarf in Betrieb':'Intermittent at survey','ausser Betrieb':'Out of operation',
        'ausser Betrieb; historisch (19. Jh und älter)':'Historical · 19th century or earlier','prähistorisch':'Prehistoric','rekultiviert':'Reclaimed'}
kinds={'Kies-, Kiessand-, Schottergrube':'Gravel pit','Sandgrube':'Sand pit','Steinbruch':'Quarry','Ton-, Lehm, Schliergrube':'Clay or loam pit',
       'Geschiebeentnahme':'Bedload extraction','Untertageabbau':'Underground working','Bergbau-Tagbau':'Open pit','Bergbau-Schurfbau':'Trial working'}
materials={'KIES-SAND':'Sand and gravel','MARMOR':'Marble','KALKSTEIN':'Limestone','GNEIS':'Gneiss','SAND':'Sand','SCHUTT':'Rock debris',
 'GRANIT':'Granite','DOLOMIT':'Dolomite','SERPENTINIT':'Serpentinite','KIES':'Gravel','GRUS':'Grus','AMPHIBOLIT':'Amphibolite',
 'DIABAS':'Diabase','GRANULIT':'Granulite','LEHM':'Loam','QUARZIT':'Quartzite','TON':'Clay','DUNIT':'Dunite','BASALT':'Basalt',
 'GRÜNSCHIEFER':'Greenschist','GLIMMERSCHIEFER':'Mica schist','KONGLOMERAT':'Conglomerate','QUARZSAND':'Quartz sand'}
def major(raw):
 values=[]
 for text in raw.split('(H)')[:-1]:
  s=re.split(r'\([A-Z]\)',text)[-1].strip(' ,')
  field=s.split(' (')[0].strip()
  if field:values.append(materials.get(field.rstrip('?'),field.rstrip('?'))+('?'if '?'in field else ''))
 return ', '.join(dict.fromkeys(values))
# Yearbook ID to named source reference. A grouped facility is not a face coordinate.
F={26:1155,27:892,28:826,29:840,31:2024,35:2904,37:3135,41:3118,42:1368,47:257,50:3141,51:1682,54:1870,
   59:1052,60:3070,76:45,77:2645,81:1663,100:2167,101:1247,106:1707}
Q={46:3177,61:2774,80:1806,83:8402,91:925,95:1696}
PLACE={'AUT%04d'%k:code+'-'+str(v)for code,x in [('ATI',F),('ATQ',Q)]for k,v in x.items()}
def survey():
 from lxml import etree
 import pyproj
 geo=pyproj.Geod(ellps='GRS80')
 with sqlite3.connect((d/'at.gpkg').resolve().as_uri()+'?mode=ro',uri=True)as db:
  db.row_factory=sqlite3.Row
  v={int(t['irisID']):dict(t)for t in db.execute('select * from mineraloccurrenceview')}
  assert len(v)==5630
  view={int(t['irisID']):dict(t)for t in db.execute('select * from mineraloccurrence')}
  assert view.keys()==v.keys()
  items={int(t['id']):dict(t)for t in db.execute('select * from commodity')}
  assert len(items)==9335
 xml=etree.parse(str(d/'at.gml'))
 def features(k):
  return {int(u.findtext('{*}identifier').rsplit('/',1)[-1]):u for u in xml.findall('.//{*}featureMember/{*}'+k)}
 points=features('MappedFeature');names=features('MineralOccurrence')
 assert v.keys()==points.keys()==names.keys()
 assert items.keys()==features('Commodity').keys()
 def xy(j):return struct.unpack('<dd',v[j]['geom'][-16:])
 def diff(j,t):return geo.inv(t['x'],t['y'],*xy(j))[2]
 g={int(t['DocumentationURL'].split('=')[-1]):t for t in tab('dep0')}
 assert len(g)==5613 and g.keys()<=v.keys()
 spans=[];hist=defaultdict(list);diffs=[];refs=[]
 for i,key in enumerate(periods):
  layer=tab('ba'+str(i))
  ids=set()
  for t in layer:
   s={k.split('.')[-1]:u for k,u in t.items()if k.startswith('GSA.Rohstoffe_IRIS_BETRZEIT_T.')}
   j=s['IRIS_ID']
   assert t['GSA.IRIS_P.ID']==j and j not in ids and s[key]==1 and diff(j,t)<.01
   ids.add(j);hist[j].append(labels[i])
   spans.append(dict(id=j,era=labels[i],layer=i,object_id=t['GSA.IRIS_P.OBJECTID'],dates=trim(s['GBA_BETR_DAUER']),file=t['file'],ordinal=t['ordinal']))
  for j in sorted(ids^{k for k,u in g.items()if u[key+'_A']=='ja'}):
   diffs.append(dict(id=j,name=v[j]['name'],era=labels[i],activity=int(j in ids),detail=g.get(j,{}).get(key+'_A','missing row')))
 out=[]
 for j,t in sorted(v.items()):
  x,y=xy(j);north,east=map(float,points[j].findtext('.//{*}pos').split())
  err=geo.inv(x,y,east,north)[2]
  assert err<.01 and 9<x<18 and 46<y<50,(j,err)
  assert names[j].findtext('{*}name').strip()==t['name'].strip(),j
  u=g.get(j,{})
  if u:assert diff(j,u)<.01
  name=trim(u.get('VORK_NAME')or t['name']);st=u.get('STATUS_TXT','')
  refs.append(dict(id=j,name=t['name'],fid=t['OBJECTID'],category=t['type'],importance=t['importance_EN'],commodity=t['representativeCommodity'],
    latitude=y,longitude=x,gml_m=round(err,7),detail_m=round(diff(j,u),7)if u else '',url=t['sourceReference_link']))
  shafts=u.get('SCHACHT_ANZAHL');adits=u.get('STOLLEN_ANZAHL')
  basis=status.get(st,'');held=''
  if not u:held='No detail row'
  elif u['ART']=='ENER_KW':held='Oil or gas'
  elif not basis:
   if adits or shafts:basis='Adit or shaft recorded'
   else:held='Activity only'if hist[j]else 'No working test passed'
  commodity=u.get('commodities')or t['representativeCommodity']
  main,_,extra=commodity.partition(', ')
  out.append(dict(key='ATI-'+str(j),site='ATI-'+str(j)if not held else '',id=j,layer='IRIS',name=name,basis=basis if not held else '',held=held,raw=st,
    primary=main,secondary=extra,source=commodity,original=u.get('WERTSTOFFE'),number=u.get('GBANR'),method='',map_name=t['name'],group=u.get('BEZIRKNAME'),
    formation=u.get('STRAT_EINH'),host=u.get('LITHOLOGIE_NG'),form=u.get('FORM_TXT'),minerals=u.get('MINERALS'),original_minerals=u.get('MINERALIEN'),
    dates=trim(u.get('GBA_BETR_DAUER')),activity=' | '.join(hist[j]),adits=adits,shafts=shafts,dumps=u.get('HALDEN_ANZAHL'),trials=u.get('SCHURF_ANZAHL'),
    depth=u.get('BERGBAU_TIEFE_M'),quarry=u.get('ABBAU_ID'),latitude=u.get('y',y),longitude=u.get('x',x),url=u.get('DocumentationURL',t['sourceReference_link']),
    file=u.get('file','at.gpkg'),ordinal=u.get('ordinal',t['OBJECTID']),object_id=u.get('OBJECTID_1')))
 q={};catalog=[]
 for layer in [1,5,9]:
  for t in tab('irb'+str(layer)):
   k=t['ID']
   catalog.append(dict(id=k,layer=layer,file=t.pop('file'),ordinal=t.pop('ordinal'),repeat=int(k in q)))
   assert k not in q or q[k][0]==t
   if k not in q:q[k]=(t,catalog[-1])
 for k,(t,ref)in sorted(q.items()):
  raw=t['AUFSCHLUSSART'];basis=kinds.get(raw,'');desc=trim(t['ROHSTOFFE'])
  main=major(desc)
  assert t['Dokumentation'].endswith('='+str(k)) and 9<t['x']<18 and 46<t['y']<50 and (main or k==46478),(k,desc)
  out.append(dict(key='ATQ-'+str(k),site='ATQ-'+str(k)if basis else '',id=k,layer='Quarry survey',name=trim(t['VORK_NAME']),basis=basis,
    held=''if basis else 'Exposure class outside working set',raw=raw,primary=main or t['LITHOLOGIE'],secondary='',source=desc,original=desc,number=t['NR'],
    method=basis,formation=t['STRAT_EINH'],host=t['LITHOLOGIE'],latitude=t['y'],longitude=t['x'],url=t['Dokumentation'],file=ref['file'],ordinal=ref['ordinal'],object_id=k))
 assert len(q)==9215 and len(catalog)==9264
 assert all(x in {t['site']for t in out}for x in PLACE.values())
 save('records',out);save('map',refs);save('activity',spans);save('disagreements',diffs);save('exposures',catalog)
 print(len(out),len(spans),len(diffs),Counter(v['basis']for v in out),Counter(v['held']for v in out))
def register(put,links):
 u=get('urls')
 for t in read('records'):
  if not t['site']:continue
  file='iris95/'+t['file'];links[file]=u[t['file']]
  code=t['site'].split('-')[0]
  note='GeoSphere Austria. Status at source date. Workings and operation groups can overlap. Materials listed, production unverified.'
  if t['quarry']:note+=' Survey links exposure '+t['quarry']+'.'
  if t['id']=='46478'and code=='ATQ':note+=' Lithology only. Main material unspecified.'
  put(t['site'],code,float(t['longitude']),float(t['latitude']),'Austria','',t['name'],t['basis'],t['primary'],t['secondary'],t['method'],t['url'],t['source'],
      position=note,file=file,locator='GeoSphere Austria · '+t['layer']+' '+t['id']+(' · '+t['number']if t['number']else ''))
elements='Li Na K Rb Cs Mg Ca Sr Ba B Al Fe Mn Cu Zn Pb Ag As Sb Ti S'.split()
def chip(p,code):
 k=code[0];n=int(code[1:])
 if p in (148,149):
  if k=='A':return 'Gauli','KM-G-71','1'if n<=7 else '2'if n<=10 else '3'
  return 'Gauli','KM-G-51'if k=='B'else 'KM-G-72',''
 if p==153:return 'Gerstenegg','KM-GE-11'if k=='C'else 'KM-GE-6',dict(A='1',B='2',C='')[k]
 if p==155:return 'Tiefengletscher','KM-P-1',dict(A='1',B='2',C='3')[k]
 if p in (161,162):return 'Cavagnoli','KM-C-22',dict(A='1',B='1',C='2',D='3')[k]
 assert p==165
 return 'Faido','KM-F-5','1'if k=='A'else '2'
# Right edges, in PDF points on the rotated display page. Use the same
# grid on continuation pages. Keep overflowing columns as positional tokens.
anchors={
 149:[124,156,188,217,245,272,300,328,365,393,421,457,485,513,541,569,604,636,675,702,730],
 153:[128,157,188,216,245,273,307,337,365,393,422,451,479,507,535,563,592,620,648,676,712],
 155:[117,146,176,209,237,266,301,330,358,386,415,443,471,499,528,556,585,613,648,677,705],
 161:[117,147,175,204,232,260,289,317,345,374,402,431,459,487,516,544,572,601,629,658,687,716],
 165:[117,146,174,203,230,258,287,316,344,372,401,428,456,486,514,542,571,599,627,656,684]}
def swiss():
 import pdfplumber
 rows=[];cells=[];held=[]
 with pdfplumber.open(d/'eth.pdf',pages=[148,149,153,155,161,162,165])as h:
  for pg in h.pages:
   p=pg.page_number;w=pg.extract_words(x_tolerance=.45)
   headers=[v['top']for v in w if v['text']=='FIA'and v['x0']<67]
   top=headers[-1]if p==148 else headers[0]
   stop=headers[1]if p in (153,162)else pg.height
   line=lambda y:sorted((v for v in w if abs(v['top']-y)<1.1),key=lambda t:t['x0'])
   head=line(top)
   assert [t['text']for t in head]==['FIA']+elements,(p,[t['text']for t in head])
   for label in w:
    y=label['top'];code=label['text']
    if not(top<y<stop and label['x0']<68 and re.fullmatch('[ABCD][0-9]+',code)):continue
    place,sample,part=chip(p,code)
    ref=dict(key=sample+'-'+code,place=place,sample=sample,chip=part,fia=code,page=p,printed=p-11)
    data=dict.fromkeys(elements,'')
    for v in line(y)[1:]:
     raw=v['text'];right=round(v['x1'])
     j=anchors[{148:149,162:161}.get(p,p)].index(right)
     if p in (161,162)and j>=17 and (code[0]in 'CD'or code in ('B4','B5','B6','B7')):
      held.append(dict(**ref,right_pt=right,raw=raw,reason='Alignment shifts after Ag. No analyte assigned.'))
      continue
     field=elements[j]
     assert not data[field]and re.fullmatch(r'<?\d+(\.\d+)?',raw),(ref,field,raw,data,v)
     data[field]=raw
     cells.append(dict(**ref,element=field,ppm=raw,x=round(v['x0'],3),top=round(y,3)))
    assert data['Na']and float(data['Na'])>0
    rows.append(dict(**ref,**data))
 print('Swiss rows',len(rows),'cells',len(cells),Counter(t['place']for t in rows))
 save('swiss',rows);save('cells',cells);save('held',held)
def cuts():
 a=read('swiss');r={t['key']:t for t in a};assert len(r)==len(a)
 edges=[]
 def edge(sample,before,after,note):
  t=r[sample+'-'+before];u=r[sample+'-'+after]
  assert t['chip']==u['chip']
  rec=dict(row=len(edges)+1,place=t['place'],sample=sample,chip=t['chip'],earlier=before,later=after,order=note,page1=t['page'],page2=u['page'])
  for el in ('Sr','Ba','Pb'):
   def val(v):
    x=v[el]
    return 1000*float(x)/float(v['Na'])if x and '<'not in x else ''
   b,c=val(t),val(u)
   rec[el+'1']=b;rec[el+'2']=c
   rec[el]='unknown'if b==''or c==''else 'lower'if c<b else 'higher'if c>b else 'same'
  rec['test']='incomplete'if 'unknown'in (rec['Ba'],rec['Pb'])else 'both lower'if rec['Ba']==rec['Pb']=='lower'else 'both higher'if rec['Ba']==rec['Pb']=='higher'else 'mixed or equal'
  edges.append(rec)
 for target in ('A9','A10'):edge('KM-G-71','A8',target,'Both trails cut A8. No order between them.')
 for sample,series,lo,hi,page in [('KM-G-71','A',1,7,148),('KM-G-71','A',11,14,149),('KM-GE-6','A',1,3,152),('KM-GE-6','B',1,3,153),
   ('KM-GE-11','C',1,3,153),('KM-P-1','C',1,8,155),('KM-C-22','C',1,3,161),('KM-F-5','A',1,4,165)]:
  for i in range(lo,hi):edge(sample,series+str(i),series+str(i+1),'Adjacent in the reported textural order · PDF '+str(page))
 print('cuts',len(edges),Counter(t['test']for t in edges))
 save('cuts',edges)
def leach():
 import subprocess
 page=subprocess.check_output(['pdftotext','-f','4','-l','4','-layout','-enc','UTF-8',str(d/'sb.pdf'),'-']).decode()
 rows=[]
 for line in page.splitlines():
  vals=line.replace('− ','-').replace('−','-').replace(',','').split()
  if len(vals)<2 or vals[1]not in ('Quartz','Stibnite'):continue
  code,host,*xs=vals
  if code=='16064'and host=='Stibnite':xs=['','']+xs
  if code=='HUB':xs=xs[:2]+['']*6+xs[2:]
  fields='O18 H2 He4 He3_4 sigma2 He4_Ne20 Ne20_Ar36 He4_Ar40 Na K Li Cl Br Na_K Na_Br Cl_Br'.split()
  assert len(xs)in (2,8,16)
  rows.append(dict(row=len(rows)+1,sample=code,host=host,**dict(zip(fields,xs+['']*(16-len(xs))))))
 assert len(rows)==17
 save('leach',rows)
def ratios():
 weights=dict(Na=22.990,K=39.098,Cl=35.45,Br=79.904)
 out=[]
 for t in read('leach'):
  if not t['Na']:continue
  for a,b in [('Na','K'),('Na','Br'),('Cl','Br')]:
   x,y=float(t[a]),float(t[b]);key=a+'_'+b
   q=float(t[key]);fact=weights[b]/weights[a]
   lo=(x-.5)*fact/(y+.5);hi=(x+.5)*fact/(y-.5)
   tol=.05 if b=='K'else .5
   out.append(dict(row=t['row'],sample=t['sample'],host=t['host'],ratio=key,top_ppb=t[a],bottom_ppb=t[b],reported=t[key],
    calculated=x*fact/y,low=lo,high=hi,roundable=int(lo<=q+tol and q-tol<=hi),implied_denominator=x*fact/q))
 save('ratios',out)
def symbols():
 import pdfplumber,numpy as np
 with pdfplumber.open(d/'sb.pdf',pages=[9])as doc:
  obj=doc.pages[0].images[2]
  assert obj['name']=='Im2'and obj['srcsize']==(969,1244)
  raw=np.frombuffer(obj['stream'].get_data(),dtype=np.uint8).reshape(1244,969,3)
 r,g,b=raw.transpose(2,0,1)
 black=(r<90)&(g<90)&(b<90)
 assert list(np.where(black[600:].sum(axis=0)>350)[0])==[139,140,942,943]
 assert list(np.where(black.sum(axis=1)>555)[0])[-4:]==[661,662,1131,1132]
 out=[]
 for host,mask in [('Stibnite',(r>159)&(g<75)&(b<75)),('Quartz',(r>178)&(g>102)&(b<80))]:
  # Lower plot only. Exclude the two key symbols in its lower right.
  pool={(x,y)for y,x in zip(*np.where(mask))if 662<y<1131 and not (x>690 and y>950)}
  while pool:
   stack=[pool.pop()];cluster=[]
   while stack:
    x,y=stack.pop();cluster.append((x,y))
    for i in (-1,0,1):
     for j in (-1,0,1):
      if (x+i,y+j)in pool:pool.remove((x+i,y+j));stack.append((x+i,y+j))
   if len(cluster)<20:continue
   x,y=map(float,np.mean(cluster,axis=0));u=(x-139.5)*100/803;v=(1131.5-y)*800/470
   # Nearest printed pair within host. The plot has no sample numbers.
   a=sorted((math.hypot((float(t['Na_K'])-u)*803/100,(float(t['Cl_Br'])-v)*470/800),int(t['row']))for t in read('leach')if t['host']==host and t['Na_K'])
   out.append(dict(row=a[0][1],host=host,x=x,y=y,pixels=len(cluster),Na_K=u,Cl_Br=v,nearest_px=a[0][0],next_px=a[1][0]))
 assert len(out)==len(set(v['row']for v in out))==8
 save('symbols',sorted(out,key=lambda t:t['row']))
def distances():
 import orphan,pyproj
 geo=pyproj.Geod(ellps='WGS84');a=read('records');ids={t['key']:t for t in a}
 near=orphan.neighbours([t for t in a if t['site']],geo)
 out=[]
 for t in a:
  if not t['quarry']:continue
  v=ids.get('ATQ-'+t['quarry'],{})
  sep=geo.inv(*[float(r[k])for r in (t,v)for k in ('longitude','latitude')])[2]if v else None
  out.append(dict(key=t['key'],name=t['name'],id=t['quarry'],label=v.get('name'),material=v.get('primary'),gap_m=round(sep,3)if v else '',both=int(bool(t['site']and v.get('site')))))
 save('extraction',out)
 out=[];memo={}
 for t in table('Overprint-records'):
  k=t['longitude'],t['latitude']
  if k not in memo:memo[k]=near(t)
  m,h,i,j,p,l,z=memo[k]
  out.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
         distance_m=m,ids=' '.join(v['site']for v in h),within25=i,within100=j,within500=p,within1000=l,within5000=z))
 save('nearest',out)
def survey_tests():
 import orphan
 orphan.tests(read,save)
 l={t['code']:t for t in table('Matra-koralpe')}
 save('koralpe',[dict(t,working=l[t['code']]['working'],note=l[t['code']]['note'],text=l[t['code']]['text'],url=l[t['code']]['url'])for t in read('nearest')if t['candidate']=='L16'])
def facilities():
 notes={
 23:'Two products under one ID. IRIS 1583 lists quartz sand alone. A feldspar source needs its own evidence.',
 27:'Rigaus in Abtenau. Keep separate from the Moosegg gypsum record in the same general area.',
 28:'Grubach at Golling includes Moosegg as an alias. The facility place alone does not distinguish the two mines.',
 34:'Dorfelstein. No unique named gypsum operation identified in the mapped subset.',
 37:'Weißenbach-Untergaicht corresponds to the named gypsum operation. No individual bench located.',
 39:'Existing GIO operation reference retained. Compare ATI-2757 at Steirischer Erzberg. No second facility count.',
 40:'The operator and Waldenstein an der Pack suggest checking across the provincial border. The facility lists Styria. Check the location before linking.',
 42:'The title gives Kriechbaum. The facility place field spells it Kirechbaum.',
 46:'Höfen, limestone and Schretter agree. Lime in the facility record is a product.',
 50:'The Weissenstein location and magnesite identify a mining reference. Separate the Hochfilzen works.',
 53:'Oberdorf covers several workings. No unique Angerer reference.',
 54:'Kaintaleck at Oberdorf. The survey name also covers Hohenburg.',
 55:'Oberdorf covers several workings. No unique Wieser reference.',
 61:'PRONAT and dunite identify the quarry. USGS calls magnesite presumed. IRIS 137 links ABBAU 2774. It does not measure magnesite production.',
 73:'Bad Ischl and Hallstatt have different mine references, 151 and 894. No single point represents both.',
 74:'Saltworks at Ebensee. No distinct extraction coordinate established.',
 77:'Krempelbauer, St. Georgen and quartz sand distinguish this facility from AUT0023.',
 83:'Pfaffenboden, Bernegger and limestone all agree.',
 84:'Several Klöch basalt references. Need an operator or named face match.',
 85:'Several Saalfelden diabase sites. The municipality alone does not identify a face.',
 91:'Müllendorf, chalk and the Kreide name identify the limestone reference.',
 93:'Keep the dolomite centre separate from the Hochfilzen magnesite listing.',
 94:'Dürnbach alone is unsafe. Check commodity and district.',
 95:'Steyrling, voestalpine and limestone all agree.',
 97:'Multiple Leube references at Ofenauer Berg. No face selected.',
 99:'Multiple Gratkorn limestone references. The municipality is insufficient.',
 104:'The Kleinfeistritz leucophyllite entry does not establish identity with Aspangberg-Zöbern.',
 106:'Westfeld is a reference for Mittersill. Both product rows share the operation. No separate positions inferred.'}
 out=[]
 for t in table('Yearbook'):
  if t['code']!='AT':continue
  k=t['facility'];note=notes.get(int(k[3:]),'Named locality or working and material agree. Operation scale only.')
  assert t['site']==({**PLACE,'AUT0039':'GIO-100000128127'}).get(k,'')
  out.append(dict(entry=t['entry'],facility=k,row=t['record'],name=t['name'],place=t['place'],operator=t['operator'],commodity=t['commodity'],
    form=t['form'],note=t['note'],site=t['site'],review=note,url=t['source']))
 save('facilities',out)
def sensitive():
 # Test how much independent fractional variation on each positive mean
 # would bring either of two ratios to equality. This is not a measured error.
 out=[]
 for t in read('cuts'):
  if t['test']=='incomplete':continue
  def change(e):return float(t[e+'2'])/float(t[e+'1'])
  def margin(e):
   k=math.sqrt(change(e))
   return abs(k-1)/(k+1)
  out.append(dict(row=t['row'],sample=t['sample'],earlier=t['earlier'],later=t['later'],test=t['test'],
   Ba_factor=change('Ba'),Pb_factor=change('Pb'),Ba_margin=margin('Ba'),Pb_margin=margin('Pb'),both_margin=min(margin(e)for e in ('Ba','Pb'))))
 save('sensitivity',out)
def boundaries():
 import pyogrio,pyproj,shapely as sh
 k,_,bb,c=pyogrio.raw.read('/vsizip/'+(d/'austria.zip').resolve().as_posix(),encoding='utf-8')
 assert k['crs']=='EPSG:31287'and len(bb)==7850
 shapes=sh.from_wkb(bb);idx=sh.STRtree(shapes)
 trans=pyproj.Transformer.from_crs(4258,31287,always_xy=True)
 pts=[v for v in read('records')if v['site']]
 flags={r['id']:r for r in table('point-review')}
 out=[]
 for t in pts:
  x,y=trans.transform(float(t['longitude']),float(t['latitude']))
  q=sh.Point(x,y);found=idx.query(q,predicate='covered_by')
  assert len(found)<=1
  j=idx.nearest(q)if not len(found)else found[0]
  v=dict(zip(k['fields'],[a[j]for a in c]))
  gap=q.distance(shapes[j].boundary)
  out.append(dict(key=t['site'],east=round(x,3),north=round(y,3),inside=int(bool(len(found))),kg=v['KG_NR'],cadastre=v['KG'],code=v['GKZ'],municipality=v['PG'],province=v['BL'],
    edge_m=round(gap,3),world=flags.get(t['site'],{}).get('point_code','AT')))
 save('boundaries',out)
 print(trans.get_last_used_operation().description,Counter((t['inside'],t['world'])for t in out))
def archives():
 from lxml import html
 out=[]
 for i in (1,2):
  a='list'+str(i)+'.html';k='count'+('2'if i==2 else '')+'.html'
  doc=html.fromstring((d/a).read_bytes())
  assert len(doc.xpath('//tr'))==1 and '(0)'in (d/k).read_text(encoding='utf8')
  out.append(dict(fond='Р-153',inventory=i,years='1935–55'if i==1 else '1942–60',counter=get('urls')[k],index=get('urls')[a],
    rows_after_header=0,items_shown=0,scope='Annual activity and capital reports'if i==1 else 'Production and planning departments and geological parties'))
 r=html.fromstring((d/'reports.html').read_bytes()).xpath('//tr')[1]
 assert '309229'in r.text_content()and 'Букукинского'in r.text_content()
 save('archive',out)
def sources():
 u=get('urls')
 keys='at.gpkg at.gml meta.html ba.json irb.json dep.json ba0.json ba10.json irb1.json irb5.json irb9.json dep0.json bam.json irbm.json depm.json sb.pdf eth.pdf weights.html hand.pdf border.pdf tern.pdf salt.pdf bev.html austria.zip pit.html inv.html count.html count2.html list1.html list2.html reports.html book.html'.split()
 for k in ('ba','dep','irb'):assert 'CC BY 4.0'in get(k+'m')['licenseInfo']
 for key in u:
  if re.fullmatch(r'(ba|dep|irb)\d+(p\d+|i)\.json|q\d+\.html',key):keys.append(key)
 rows=[]
 for key in sorted(keys):
  b=(d/key).read_bytes()
  assert b and (not key.endswith('.pdf')or b.startswith(b'%PDF'))
  rows.append(dict(file='iris95/'+key,url=u[key],bytes=len(b),sha256=sha(b)))
 save('sources',rows)
def build(original=False):
 if original:
  sources();survey();boundaries();facilities();distances();archives();swiss();leach();symbols()
 cuts();sensitive();ratios();survey_tests()
 counts=dict(activity=8554,archive=2,boundaries=11939,cells=1471,cuts=29,disagreements=11,exposures=9264,extraction=348,facilities=45,held=42,
   koralpe=15,leach=17,map=5630,nearest=2851,pairs=159,ratios=24,records=14845,sensitivity=21,swiss=87,symbols=8,windows=54)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 assert Counter(t['test']for t in read('cuts'))=={'both lower':6,'both higher':5,'mixed or equal':10,'incomplete':8}
 assert [t['test']for t in read('cuts')[:2]]==['both higher','both lower']
 assert [(t['earlier'],t['later'])for t in read('cuts')[:2]]==[('A8','A9'),('A8','A10')]
 stable=[t for t in read('sensitivity')if float(t['both_margin'])>.05]
 assert [t['row']for t in stable if t['test']=='both lower']==['2','16','23']
 assert [t['row']for t in stable if t['test']=='both higher']==['1','17']
 assert len(stable)==10
 assert [(t['sample'],t['ratio'])for t in read('ratios')if t['roundable']=='0']==[('16066','Na_K')]
 assert all(float(t['nearest_px'])<6 and float(t['next_px'])>10 for t in read('symbols'))
 assert len({v['facility']for v in read('facilities')if not v['site']})==14 and len(PLACE)==27
 assert {t['site']for t in read('records')if t['site']}=={t['key']for t in read('boundaries')}
 assert Counter(t['inside']for t in read('boundaries'))=={'1':11932,'0':7}
 assert sum(v['world']!='AT'for v in read('boundaries'))==95
 assert {v['key']for v in read('boundaries')if v['inside']=='0'}=={
   'ATI-1817','ATI-5283','ATI-5284','ATI-6653','ATI-6855','ATI-7513','ATI-7685'}
 assert all(v['world']=='AT'or v['inside']=='1'for v in read('boundaries'))
 assert sum(r['both']=='1'for r in read('extraction'))==111
 assert sum(r['site'].startswith('AT')for r in read('facilities'))==29
 assert [sum(int(t['within'+n])>0 for t in read('koralpe')) for n in ('100','1000','5000')]==[8,11,15]
 assert [t['candidate']for t in read('windows')if int(t['within5000'])]==['L16']
 assert sum(t['repeat']=='1'for t in read('exposures'))==49
 assert sum(bool(t['label'])for t in read('extraction'))==133
 payload={}
 for k in counts:
  if k in ('nearest','pairs','cells','map','exposures','activity','held'):continue
  a=read(k);fields=list(a[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Iris.json',b)
 print('IRIS',len(b),'bytes',len(payload['urls']),'inputs')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in (root/'Vugg-Iris.json',*root.glob('Vugg-Iris-*.csv'))}==manifest['iris_audits']
 from study_pack import verify_register
 assert len(manifest['iris_audits'])==23 and not manifest['iris_audits'].keys() & manifest['irish_audits'].keys()
 verify_register(root,'Iris')
 items=[t for t in read('records')if t['site']]
 assert {k for k in rows if k.startswith(('ATI-','ATQ-'))}=={t['site']for t in items}
 for t in items:
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Austria',t['primary'],t['secondary']]==r[2:6],(t['site'],r[2:6])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

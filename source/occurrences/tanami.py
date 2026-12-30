"""NTGS mineral deposit and working evidence, plus seven strict Mineral Layers pairs."""
from pathlib import Path
import io,json,csv,sys,math,re,zipfile
from collections import Counter,defaultdict
from yukon import table,blob,sha
root=Path('../..')
d=Path('binghi94')
def read(k):return table('Tanami-'+k)
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def urls():return get('urls')if (d/'urls.json').is_file()else {Path(t['file']).name:t['url']for t in read('sources')}
def save(k,rows):
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Tanami-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def by(name,k='Deposit_Id'):
 a=get(name);r={v[k]:v for v in a}
 assert len(a)==len(r)
 return r
def raw(k,i):
 with zipfile.ZipFile(d/(k+'.zip'))as z:return z.read(z.namelist()[i])
def groups(rows,key):
 dd=defaultdict(list)
 for v in rows:dd[v[key]].append(v)
 return dd
def joined(rows,key):return ' | '.join(dict.fromkeys(str(v[key]).strip()for v in rows if v[key]))
def line(s):return ' '.join((s or '').split())
def load():
 import openpyxl,subprocess
 db=raw('dip',5)
 assert db==(d/'db.accdb').read_bytes()
 subprocess.run(['node','tanami.mjs'],check=True,stdout=subprocess.DEVNULL)
 w=openpyxl.load_workbook(io.BytesIO(raw('dip',6)),read_only=True,data_only=True)
 assert w.sheetnames==['NT_MineralOccurrences']
 it=w.active.values;keys=next(it)
 a={t[0]:dict(zip(keys,t))for t in it};w.close()
 assert len(a)==3370
 return a
def strike():
 import pyogrio,shapely as sh,pyproj
 from lxml import etree
 b=list(csv.DictReader(io.StringIO(raw('csv',0).decode('utf-8-sig'))))
 meta,_,bb,cols=pyogrio.raw.read('/vsizip/'+(d/'shp.zip').resolve().as_posix())
 assert meta['crs']=='EPSG:4283' and list(meta['fields'])==list(b[0])
 xml=etree.fromstring(raw('kml',1))
 marks=xml.findall('.//{*}Placemark')
 geo=pyproj.Geod(ellps='GRS80')
 out=[]
 for j,(t,g,m)in enumerate(zip(b,bb,marks,strict=True),1):
  for field,col in zip(meta['fields'],cols,strict=True):
   if field in ('LENGTH','WIDTH','DIPDIRECTN','DIP','DEPTH'):continue
   assert (t[field]or '').strip()==str(col[j-1]or '').strip()
  assert m.findtext('{*}name')==t['NAME']
  a,c,z=map(float,m.findtext('.//{*}coordinates').split(','))
  p=sh.from_wkb(g)
  xy=pyproj.Transformer.from_crs(28300+int(t['ZONE_MGA']),4283,always_xy=True).transform(float(t['EASTING']),float(t['NORTHING']))
  r=geo.inv(*xy,p.x,p.y)[2]
  assert z==0 and geo.inv(a,c,p.x,p.y)[2]<.01 and r<2,(j,r)
  out.append(dict(row=j,id=t['MODAT_ID'],name=t['NAME'],stage=t['STATUS'],major=t['COM_MAJOR'],minor=t['COM_MINOR'],east=t['EASTING'],north=t['NORTHING'],
     zone=t['ZONE_MGA'],longitude=p.x,latitude=p.y,gap_m=round(r,6),method=t['MIN_METHOD'],accuracy=t['LOC_ACCURY'],field=t['MIN_FIELD']))
 h={int(t['id']):t for t in out}
 assert len(h)==len(b)==61
 save('strike',out)
 return h
def production(q):
 p=by('Data_Production','Period_Id')
 pc=get('Data_Production_Commodity')
 g=by('General_Data')
 out=[];used=set();prod=set()
 for k in sorted(pc,key=lambda v:v['Period_Id']):
  j=k['Period_Id'];v=p[j];i=k['Commodity_Id'];m=q[i];n=m['Deposit_Id']
  assert j not in used and n in g
  used.add(j)
  eligible=bool(((k['Contained_Metal']or 0)>0 and k['Contained_Metal_Unit'])or ((v['Ore_Amount']or 0)>0 and v['Ore_Amount_Unit']))
  if eligible:prod.add(n)
  # Preserve lookup keys and the evidence test. No aggregation across commodities,
  # overlapping time ranges, mine groups or third-party series.
  out.append(dict(id=n,commodity_id=i,period_id=j,period=v['Period'],commodity=m['Commodity'],ore_unit=v['Ore_Amount_Unit'],
   product_unit=k['Contained_Metal_Unit'],ore_positive=int((v['Ore_Amount']or 0)>0),product_positive=int((k['Contained_Metal']or 0)>0),qualifies=int(eligible)))
 for j in sorted(p.keys()-used):
  v=p[j];out.append(dict(id='',commodity_id='',period_id=j,period=v['Period'],commodity='',ore_unit=v['Ore_Amount_Unit'],product_unit='',
     ore_positive=int((v['Ore_Amount']or 0)>0),product_positive='',qualifies=0))
 assert len(out)==1160 and len(used)==1132
 save('production',out)
 return prod
states={'ceased mine','operating mine','care and maintenance','historical workings'}
held={5984:'Tailings only',5988:'Tailings only',1603:'Proposed excavation',2584:'Explicitly no workings',5394:'Ore lenses only',5426:'Questioned shafts'}
fac={19:5951,20:5953,140:5955,175:5948,211:5956,240:5949,241:5950}
PLACE={'AUS%04d'%k:'NTG-'+str(v)for k,v in fac.items()}
def survey():
 import pyproj
 a=load();h=strike()
 g=by('General_Data');s=by('Site','Site_Id');z=by('General_Description')
 q=by('Commodity_Summary','Commodity_Id');commodities=groups(q.values(),'Deposit_Id')
 aliases=groups(get('Other_Name'),'Deposit_Id')
 assert len(g)==3438 and g.keys()==s.keys()==z.keys()==commodities.keys()
 assert not a.keys()-g.keys() and not a.keys()&h.keys() and h.keys()-g.keys()=={6344,6345}
 prod=production(q)
 xlsrow={k:n for n,k in enumerate(a,2)}
 proj={j:pyproj.Transformer.from_crs(28300+j,4283,always_xy=True)for j in [52,53]}
 geo=pyproj.Geod(ellps='GRS80')
 out=[];flags=[]
 for i in sorted(g.keys()|h.keys()):
  c=g.get(i,{});v=s.get(i,{});w=z.get(i,{});b=h.get(i,{});t=a.get(i,{})
  nm=c.get('Common_Name')or b['name'];st=b.get('stage')or w['Status']
  obs=line(c.get('Mine_Workings_Description'))
  x=v.get('Longitude_GDA',b.get('longitude'));y=v.get('Latitude_GDA',b.get('latitude'))
  e=v.get('MGA_E',b.get('east'));n=v.get('MGA_N',b.get('north'));zone=v.get('MGA_Zone',b.get('zone'))
  r=geo.inv(*proj[int(zone)].transform(float(e),float(n)),x,y)[2]
  assert 129<=x<=138 and -26<=y<=-10 and r<2,(i,r)
  if t:assert (t['Easting'],t['Northing'],t['Zone'])==(e,n,zone)
  if b and c:
   assert b['name']==nm
   if (int(b['east']),int(b['north']),int(b['zone']))!=(e,n,zone):
    gap=geo.inv(x,y,b['longitude'],b['latitude'])[2]
    flags.append(dict(id=i,field='Position',source='STRIKE',database=str(e)+' '+str(n),other=b['east']+' '+b['north'],gap_m=round(gap,2)))
  for key,u,l in [('Name',t.get('CommonName'),nm),('Status',t.get('Status')or b.get('stage'),w.get('Status'))]:
   if u and l and u.strip().casefold()!=l.strip().casefold():flags.append(dict(id=i,field=key,source='STRIKE'if b else 'Excel',database=l,other=u,gap_m=''))
  decision='';basis=''
  if i in held:decision=held[i]
  elif st.lower()in states:basis='Mine status'
  elif i in prod:basis='Production series'
  elif obs:
   assert re.search('shaft|pit|adit|cut|cast',obs,re.I),(i,obs)
   basis='Physical working'
  else:decision='No working evidence in screen'
  if i==6193:decision='Location conflict';basis=''
  cc=commodities[i]
  major=[k['Commodity']for k in cc if k['Major_Minor']=='Major'] if c else [b['major']]
  minor=[k['Commodity']for k in cc if k['Major_Minor']!='Major'] if c else [b['minor']]
  materials=list(dict.fromkeys(m.strip()for m in major+minor if m))
  assert materials or decision
  out.append(dict(site='NTG-'+str(i)if basis else '',id=i,name=nm,other=joined(aliases[i],'Other_Name'),basis=basis,held=decision,stage=st,access=w.get('Status'),strike=b.get('row'),excel=xlsrow.get(i),
   major=' | '.join(major),minor=' | '.join(filter(None,minor)),primary=materials[0]if materials else '',secondary=', '.join(materials[1:]),
   method=c.get('Mining_Method')or b.get('method'),working=obs,production=int(i in prod),category=c.get('Mineral_Categories'),
   district=c.get('Mineral_Field')or b.get('field'),region=c.get('Tectonic_Unit'),sheet=v.get('100K_Name'),east=e,north=n,zone=zone,
   latitude=y,longitude=x,gap_m=round(r,6),accuracy=v.get('Accuracy')if c else b['accuracy'],location=line(v.get('Accuracy_Method')),
   model=c.get('Model'),host_relation=c.get('Host_Relationship'),styles=joined([{'s':c.get(k)}for k in ['Overall_Style1','Overall_Style2']],'s')))
 assert len(flags)==5 and {t['id']for t in flags}=={1639,5556,6193,5984,6189}
 save('records',out);save('conflicts',flags)
 print(len(out),Counter(t['basis']for t in out),Counter(t['held']for t in out))
def register(put,links):
 u=urls();links.update({'binghi94/'+name:u[name]for name in ['dip.zip','csv.zip','shp.zip','kml.zip','mod.html','mines.html']})
 for t in read('records'):
  if not t['site']:continue
  live=t['strike']and t['basis']=='Mine status'
  file='csv.zip' if live else 'dip.zip'
  source='mines.html' if live else 'mod.html'
  note='Survey reference only. Separate sites and operation groups can overlap. Status at source date.'
  if t['basis']=='Physical working':note+=' Pit, shaft or adit recorded. Production unverified.'
  if t['id']in ('911','5948'):note+=' Callie and Tanami Operations have the same coordinate.'
  if t['id']=='6230':note+=' Gold listed only as minor. No major commodity identified.'
  if t['id']=='6189':note+=' STRIKE and the 2023 status differ.'
  put(t['site'],'NTG',float(t['longitude']),float(t['latitude']),'Australia','Northern Territory',t['name'],
   t['stage']if t['basis']=='Mine status'else t['basis']+' · '+t['stage'],t['primary'],t['secondary'],t['method'],
   u[source],t['major']+' | '+t['minor'],position=note,file='binghi94/'+file,locator='NTGS · MODAT '+t['id']+(' · STRIKE '+t['strike']if t['strike']else ' · DIP003'))
def minerals():
 ids={int(t['id'])for t in read('records')}
 out=[]
 for name,field in [('Ore_Minerals','Ore_Mineral'),('Gangue_Minerals','Gangue_Mineral'),('Ore_Textures','Macro_Ore_Texture')]:
  for i,t in enumerate(get(name),1):
   assert t['Deposit_Id']in ids
   out.append(dict(id=t['Deposit_Id'],source=name,ordinal=i,term=t[field],rank=t.get('Major_Minor'),origin=t.get('Primary_Secondary')))
 save('terms',out)
 a=by('Alteration','Alteration_Id');b=groups(get('Alteration_Mineral'),'Alteration_Id')
 assert not b.keys()-a.keys()
 out=[]
 for i,t in a.items():
  assert t['Deposit_Id']in ids
  out.append(dict(id=t['Deposit_Id'],alteration=i,style=t['Wallrock_Alteration'],relative=t['Location_Rel_Ore'],age=t['Age_Rel_To_Min'],minerals=joined(b[i],'Mineral')))
 save('alteration',out)
def laser():
 import openpyxl,statistics
 w=openpyxl.load_workbook(d/'s1.xlsx',read_only=True,data_only=True)
 assert w.sheetnames==['Sheet1']
 r=[()]+list(w.active.values);w.close()
 assert 'Zhou' in r[2][1] and 'bright CL' in r[123][0]
 sites={'Callie':911,'Groundrush':2609,'Dempseys Choice':1894,'Kurinelli':866,'Power of Wealth':857,'Kurundi':858,'Coyote':''}
 fields=[v.split()[0]for v in r[8][3:23]]
 assert fields=='Li7 B11 Na23 Mg24 K39 Ca44 Mn55 Fe57 Cu63 Zn66 As75 Rb85 Sr88 Sb121 Cs133 Ba137 La139 Au197 Pb208 Bi209'.split()
 out=[];cells=[];checks=[];summary=[]
 numeric=lambda x:type(x)in(float,int)
 for start in range(9,120):
  if not r[start][1]:continue
  name,group=r[start][:2];end=next(j for j in range(start,120)if r[j][0]=='Average')
  assert r[start+1][0].startswith('Sample ')and r[end+1][0]=='SD'
  h=dict(start=start,deposit=name,id=sites[name],sample=r[start+1][0][7:],fia=group)
  for j in range(start,end):
   t=r[j];assert t[2]!=None and t[24]==None and (t[23]==None)==(t[25]==None)
   fi=dict(**h,row=j,fi=t[2])
   out.append(dict(**fi,tm=t[23],th=t[24],salinity=t[25],**dict(zip(fields,t[3:23]))))
   for k in range(3,23):
    x=t[k];kind='number'if numeric(x)else 'unreliable'if x=='--'else 'limit'
    if kind=='limit':assert x.startswith('<')and float(x[1:])>0
    cells.append(dict(**fi,cell=chr(65+k)+str(j),analyte=fields[k-3],unit='µg/g',raw=x,kind=kind))
  summary.append(dict(**h,n=end-start,average=end,tm=r[end][23],th=r[end][24],salinity=r[end][25]))
  for k in range(3,26):
   if k==24:continue
   xs=[t[k]for t in r[start:end]if numeric(t[k])]
   for z,fn in enumerate((statistics.mean,statistics.stdev)):
    ex=fn(xs)if len(xs)>z else None;v=r[end+z][k]
    if ex==None and v==None:continue
    cell=chr(65+k)+str(end+z)
    assert (v==None and cell in ('X52','Z52')) or math.isclose(ex,v,rel_tol=1e-7,abs_tol=1e-7),(cell,xs,v,ex)
    checks.append(dict(start=start,field=r[8][k].strip(),stat=r[end+z][0],n=len(xs),cell=cell,published=v,recomputed=ex))
 save('fluids',out);save('assays',cells);save('groups',summary);save('checks',checks)
def compare():
 a=groups(read('fluids'),'start');out=[]
 # Mean bounds conditional on every censored result lying between zero and its own limit.
 for key in list(a['49'][0])[10:]:
  for unit in ['µg/g','1000 × element/Na']:
   bands=[];result=[]
   for s in ['31','40','49']:
    xs=[(v[key],1 if unit=='µg/g'else 1000/float(v['Na23']))for v in a[s]]
    assert all(x for x,n in xs)
    good=all(x!='--'for x,n in xs)
    pairs=[(0 if x.startswith('<')else float(x)*n,float(x.lstrip('<'))*n)for x,n in xs if x!='--']
    lo,hi=[sum(v[i]for v in pairs)/len(xs)if good else None for i in range(2)]
    bands.append((lo,hi))
    result.append(dict(analyte=key,unit=unit,start=s,n=len(xs),limits=sum(x.startswith('<')for x,n in xs),bad=len(xs)-len(pairs),low=lo,high=hi))
   if any(lo==None for lo,hi in bands):direction='unreliable'
   elif bands[2][0]>max(bands[0][1],bands[1][1]):direction='higher'
   elif bands[2][1]<min(bands[0][0],bands[1][0]):direction='lower'
   else:direction='overlap'
   stable=direction=='higher'and min(x for x,y in pairs)>max(bands[0][1],bands[1][1])or direction=='lower'and max(y for x,y in pairs)<min(bands[0][0],bands[1][0])
   for t in result:out.append(dict(**t,direction=direction,each=int(stable)))
 save('bounds',out)
def follow():
 import pyproj
 geo=pyproj.Geod(ellps='WGS84')
 rec=table('Overprint-records')
 db={v['med_code']:v for k in ['Iveland','Alaska']for v in table('Overprint-'+k)}
 nsw={v['id'].split('.')[-1]:v for v in get('detail')['features']}
 mr=[]
 with zipfile.ZipFile('mrds.zip')as z:
  for j,v in enumerate(csv.DictReader(io.TextIOWrapper(z.open('mrds.csv'),'cp1252',errors='replace')),2):
   if v['mrds_id']in ('DB00644','DB01792'):
    mr.append(dict(row=j,**{k:v[k]for k in 'mrds_id dep_id site_name dev_stat work_type latitude longitude ore url'.split()}))
 save('utah',mr)
 cases={
  28:('Different collecting surfaces','The pit and the dump expose different material. Check the historical use of alvite against a surviving specimen.'),
  29:('Uncertain name match','First confirm that no. 2 is Varmekrekken. A dump list at no. 3 does not locate a growth zone.'),
  38:('Tentative identification','The report questions pentlandite at MH150. It suggests a marcasite overprint on pyrrhotite at MH144. That concerns a different mineral.'),
  68:('Unresolved species','No. 4 has monazite without an analysis for Ce dominance. No. 5 had little exposure. Check both dikes in place.'),
  83:('Different hosts','Separate schist, altered diorite and gneiss before testing whether pyrrhotite changes across these veins.'),
  110:('Repeated identifiers','Four records reuse two legacy IDs. Only one row in each set has an ore list. Check mine plans and oxidation textures before inferring a front.'),
  137:('Vocabulary and sampling','The NSW records confirm tin. They give no host or model. Compare thin sections from both settings and check the original Grafton–Maclean sheets.')}
 out=[];sides=[]
 for i,t in enumerate(table('Overprint-pairs'),1):
  if t['match']!='original':continue
  tag=t['candidate'];pair=[]
  for k in ['listed','unlisted']:
   code=t[k+'_code']
   v,=[x for x in rec if x['candidate']==tag and x['code']==code]
   assert v['original_row']==t[k+'_row'] and v['evidence']==k
   xy=(float(v['longitude']),float(v['latitude']));pair.append(xy)
   ref=db.get(code);gap=''
   if ref:
    assert ref['candidate']==tag
    text=ref.get('observation',ref.get('interpretation'));source=ref.get('url',ref.get('source'))
    loc=ref.get('ardf_id','Iveland')+' · PDF '+ref['pdf_page']
    assert source.endswith('#page='+ref['pdf_page'])
   elif i==110:
    z,=[x for x in mr if x['dep_id']==code];other,=[x for x in mr if x['dep_id']!=code and x['mrds_id']==z['mrds_id']]
    assert z['ore']and not other['ore']
    loc=z['mrds_id']+' · MRDS rows '+str(z['row'])+' and '+str(other['row'])
    text=z['ore']+'. Ore field blank in '+other['dep_id']+'.';source=z['url']
   else:
    key={'242944':'162477','242916':'162237'}[code]
    z=nsw[key];props=z['properties'];gap=round(geo.inv(*xy,*z['geometry']['coordinates'])[2],2)
    assert gap<50 and props['commodity']=='tin' and props['positionalAccuracy']=='50 metres'
    assert all(props[field].endswith('/unknown')for field in ['hostGeologicUnit_uri','mineralDepositModel_uri'])
    loc='GSNSW '+key+' · tin · positional accuracy 50 m'
    text='Secondary catalogue lists '+('feldspar group and sericite.'if k=='listed'else 'tourmaline and an open cut.')+' Check the source sheet.'
    source='https://www.mindat.org/loc-'+code+'.html'
   sides.append(dict(row=i,side=k,code=code,name=v['name'],text=text,locator=loc,url=source,gap_m=gap))
  out.append(dict(row=i,candidate=tag,mineral=v['mineral'],shared=t['shared'],km=t['km'],geodesic_m=round(geo.inv(*pair[0],*pair[1])[2],2),issue=cases[i][0],test=cases[i][1]))
 save('pairs',out);save('sides',sides)
def inputs():
 u=urls()
 names='dip.zip csv.zip shp.zip kml.zip mod.html mines.html meta.html laser.pdf anu.pdf s1.xlsx ga.pdf front.pdf callie.html detail.json'.split()
 rows=[]
 for name in names:
  b=(d/name).read_bytes()
  rows.append(dict(file='binghi94/'+name,url=u[name],bytes=len(b),sha256=sha(b)))
 assert (d/'laser.pdf').read_bytes()==(d/'anu.pdf').read_bytes()
 save('sources',rows)
def proximity():
 import pyproj,orphan,gsnsw
 geo=pyproj.Geod(ellps='WGS84')
 a=[v for v in read('records')if v['site']]
 near=orphan.neighbours(a,geo)
 cache={};out=[];nsw=[]
 o=gsnsw.load('occ');m=gsnsw.load('mine');c=gsnsw.load('com')
 items=[dict(key=k,longitude=t['xy'][0],latitude=t['xy'][1])for k,t in o.items()]
 occ=orphan.neighbours(items,geo)
 for t in table('Overprint-records'):
  key=t['longitude'],t['latitude']
  if key not in cache:cache[key]=near(t)
  gap,sites,n25,n100,n500,n1,n5=cache[key]
  head=dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'])
  out.append(dict(**head,distance_m=gap,ids=' '.join(v['site']for v in sites),within25=n25,within100=n100,within500=n500,within1000=n1,within5000=n5))
  if t['candidate']!='L45':continue
  dist,refs,x,y,*_=occ(t)
  for v in refs:
   k=v['key'];u=o[k]
   if t['code']in ('242944','242916'):
    assert k=={'242944':'162477','242916':'162237'}[t['code']]and k not in m
    assert c[k+'.SN']['mineralOccurrence_uri']==u['specification_uri'] and c[k+'.SN']['commodity']=='tin'
   nsw.append(dict(**head,distance_m=dist,within25=x,within100=y,key=k,ordinal=u['i'],label=u.get('name'),commodity=u.get('commodity'),
     accuracy=u.get('positionalAccuracy'),source=u.get('source'),mine=m.get(k,{}).get('status'),url=gsnsw.endpoint('occ',k)))
 save('nearest',out);save('binghi',nsw)
 print('NSW',len(nsw),Counter(t['within100']for t in nsw))
def replay():
 import orphan
 def ntread(k):return read('trials'if k=='pairs'else k)
 def ntsave(k,a):save('trials'if k=='pairs'else k,a)
 orphan.tests(ntread,ntsave)
 compare()
def build(original=False):
 if original:
  survey();minerals();laser();inputs();follow();proximity()
 replay()
 counts=dict(records=3440,conflicts=5,strike=61,production=1160,terms=15572,alteration=1614,fluids=70,groups=14,checks=447,assays=1400,bounds=120,
             pairs=7,sides=14,utah=4,sources=14,nearest=2851,trials=159,windows=54,binghi=103)
 for k,n in counts.items():assert len(read(k))==n,(k,n)
 assert all(v['url'].startswith('https://')and v['url'].count('#')<=1 for v in read('sides'))
 assert len({(v['longitude'],v['latitude'])for v in read('records')if v['site']})==1200
 assert Counter(v['kind']for v in read('assays'))==dict(number=787,limit=589,unreliable=24)
 assert {v['cell']for v in read('checks')if not v['published']}=={'X52','Z52'}
 assert not any(v['th']for v in read('fluids'))and sum(bool(v['salinity'])for v in read('fluids'))==25
 assert [v['row']for v in read('fluids')if '*'in v['fi']]==['49','50']
 assert all(t['th'] for t in read('groups'))
 assert [t['row']for t in read('pairs')]==[str(j)for j,t in enumerate(table('Overprint-pairs'),1)if t['match']=='original']
 assert min(float(t['nearest_m'])for t in read('windows'))==1012199.48
 assert len({v['code']for v in read('binghi')if int(v['within100'])>1})==21
 assert Counter(v['basis']for v in read('records')if v['site'])=={'Mine status':915,'Physical working':192,'Production series':111}
 assert {v['unit']+v['analyte']for v in read('bounds')if v['each']=='1'}=={'µg/gSr88','µg/gNa23','1000 × element/NaBa137','1000 × element/NaPb208'}
 assert sum(1 for v in table('Yearbook')if v['site']in PLACE.values())==9
 payload={}
 for k in counts:
  if k in ('trials','nearest','assays','checks','sources'):continue
  a=read(k);fields=list(a[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Tanami.json',b)
 print('Tanami',len(b),'bytes',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Tanami*')if p.suffix in ('.csv','.json')}==manifest['tanami_audits']
 from study_pack import verify_register
 verify_register(root,'Tanami')
 items=[t for t in read('records')if t['site']]
 assert {k for k in rows if k.startswith('NTG-')}=={t['site']for t in items}
 for t in items:
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Australia',t['primary'],t['secondary']]==r[2:6],(t['site'],r[2:6])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

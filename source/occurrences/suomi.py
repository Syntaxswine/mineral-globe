"""Finland · NOTTO permit totals and independent Luumäki fluid evidence."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,math,json,re,hashlib
from yukon import table,blob,sha
root=Path('../..')
d=Path('suomi101')
def read(k):return table('Suomi-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Suomi-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def digest(a):return sha(json.dumps(a,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
parts={'kalliokivi':['kalliokivi'],'sorahiekka':['sora'+str(i*10000)for i in range(4)],'muu':['muu']}
status={k:[k+'voimassa0']+[k+'paattyneet'+str(i*10000)for i in range(3 if k=='sorahiekka'else 1)]for k in parts}
files=[n+'.json'for p in (parts,status)for names in p.values()for n in names]
fields='sorajahiekka_k_m3 kalliokivi_k_m3 muu_k_m3'.split()
classes=['Sand and gravel','Rock','Other']
license_files=['open.html','terms.html','meta.json','notto.html','wfs.xml','schema.xml','units.html','web.json']+[k+'.xml'for k in parts]+files
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def stream(names):
 out={}
 for k in names:
  a=load(k)
  assert a['crs']['properties']['name'].endswith('::3067') and len(a['features'])==a['numberReturned']
  for j,t in enumerate(a['features'],1):
   prop=t['properties'];i=prop['lupa_id']
   assert i not in out and t['geometry']['type']=='Point'
   if 'voimassa'in k:assert prop['voimassa']==1
   if 'paattyneet'in k:assert prop['voimassa']==2
   p=dict(prop,alue=' '.join((prop['alue']or '').split()),xy=tuple(t['geometry']['coordinates']))
   out[i]=(k+'.json',j,t['id'].split('.')[-1],p,digest(t))
 return out
def survey():
 import pyproj,shapely as sh,yearbook
 from shapely.geometry import shape
 mun=json.loads(Path('literature/finn/municipal.json').read_bytes())['features']
 poly=[shape(t['geometry'])for t in mun]
 tree=sh.STRtree(poly);assert len(mun)==308
 pr=pyproj.Transformer.from_crs(3067,4326,always_xy=True).transform
 groups=defaultdict(list);variants=[];changes=Counter()
 for k in parts:
  full=stream(parts[k]);check=stream(status[k])
  total=int(re.search(r'numberMatched="(\d+)"',(d/(k+'.xml')).read_text(encoding='utf-8'))[1])
  print(k,len(full),len(check),len(set(full)^set(check)))
  assert set(full)==set(check)and len(full)==total
  for i,(f,n,feature,p,h)in full.items():
   z,m,second,q,h2=check[i]
   diff='|'.join(sorted(l for l in p if p[l]!=q[l]))
   changes[diff]+=1
   groups[i].append((k,p,diff))
   x,y=p['xy']
   variants.append(dict(permit=i,layer=k,file=f,ordinal=n,feature=feature,status_file=z,status_ordinal=m,status_feature=second,status_delta=diff,
     kohde=p['kohde_id'],town=p['kunta'],area=p['alue'],east=p['koordertmita'],north=p['koordertmpohj'],x=x,y=y,
     start=p['luvanalkamispvm'],end=p['luvanpaattymispvm'],active_code=p['voimassa'],
     sand=p[fields[0]],rock=p[fields[1]],other=p[fields[2]],taken=p['otettuyhteensa_k_m3'],remaining=p['ottojaljella_k_m3'],
     feature_sha256=h,status_sha256=h2))
 print('status differences',changes)
 save('layers',variants)
 ref={z['permit']:z for z in reversed(variants)}
 rows=[];shared=defaultdict(list)
 for i,l in sorted(groups.items()):
  a=l[0][1];x,y=a['xy'];p=sh.Point(x,y)
  ids=tree.query(p,predicate='within')
  near=ids[0]if len(ids)==1 else tree.nearest(p)
  unit=mun[near]['properties']
  town=a['kunta']
  same=len(ids)==1 and town in (unit['nimi'],unit['name'],unit['namn'])
  conflict=sorted({col for _,v,_ in l for col in a if v[col]!=a[col]})
  taken=a['otettuyhteensa_k_m3'];left=a['ottojaljella_k_m3']
  limits=[a[k]for k in fields]
  kinds=[v for v,n in zip(classes,limits)if n>0]
  m=kinds[0]if len(kinds)==1 and kinds[0]!='Other'else ''
  delta=sum(limits)-taken-left if taken>0 else ''
  lng,lat=(round(v,8)for v in pr(x,y))
  why=''
  if any(z for _,_,z in l):why='Status export conflict'
  elif conflict:why='Layer conflict'
  elif (x,y)!=(a['koordertmita'],a['koordertmpohj']):why='Geometry differs from fields'
  elif taken==-999:why='No amount reported (-999)'
  elif taken==0:why='Zero extracted'
  elif taken<0 or min(limits)<0 or not kinds:why='Quantity needs review'
  elif delta not in (0,1):why='Balance needs review'
  elif not same:why='Municipal boundary check'
  elif not (19<lng<32 and 59<lat<71):why='Check mainland scope'
  site=''if why else 'SYK-'+str(i)
  t=dict(permit=i,file=ref[i]['file'],ordinal=ref[i]['ordinal'],site=site,kohde=a['kohde_id'],town=town,area=a['alue'],layers='|'.join(k for k,v,z in l),
   conflicts='|'.join(conflict),reason=why,east=x,north=y,lon=lng,lat=lat,unit=unit['kunta'],polygon=unit['nimi'],inside=int(len(ids)==1),
   edge_m=round(p.distance(poly[near].boundary),1),world='',start=(a['luvanalkamispvm']or '')[:10],end=(a['luvanpaattymispvm']or '')[:10],
   status=a['voimassa'],sand=limits[0],rock=limits[1],other=limits[2],taken=taken,remaining=left,delta=delta,
   licensed='|'.join(kinds),material=m,same_xy='')
  rows.append(t)
  if site:shared[x,y].append(str(i))
 _,maps,_=yearbook.spatial([[r['lon'],r['lat'],'','','','','',r['permit']]for r in rows],table('country-coverage'))
 for r in rows:
  r['world']=maps.get(r['permit'],'')
  if r['site']:r['same_xy']='|'.join(s for s in shared[r['east'],r['north']]if s!=str(r['permit']))
 save('records',rows)
 ok=[r for r in rows if r['site']]
 print('reasons',Counter(r['reason']for r in rows))
 print('material',Counter(r['material']for r in ok),'map',Counter(r['world']for r in ok))
 print('locations',len(shared),sum(len(z)>1 for z in shared.values()),'towns',len({r['town']for r in ok}))
 print('debit',Counter(r['delta']for r in ok),sum(r['remaining']<0 for r in ok))
def mapped():return [r for r in read('records')if r['site']]
def register(put,links):
 u=urls()
 for k in license_files:links['suomi101/'+k]=u[k]
 main='https://www.arcgis.com/home/item.html?id=9af59a7f70ee43e5a6cd43cc47980422'
 for r in mapped():
  title=r['area']or r['town']+' · '+r['licensed'].replace('|',' / ')
  pos='Permit point · municipality agrees'
  if r['world']!='FI':pos+=' · coarse map differs'
  put(r['site'],'SYK',float(r['lon']),float(r['lat']),'Finland',r['town'],title,'Extraction reported',r['material'],'',
   'Aggregate permit',main,r['licensed'],position=pos,file='suomi101/'+r['file'],
   locator='Syke · NOTTO · lupa_id '+r['permit'],dated='Permit register · 30 Dec 2026')

dataset='10.17632/cg3nsh79b3.1'
paper='10.1016/j.lithos.2020.105852'
angle='shigar_pegmatite'
def column(n):
 s=''
 while n>=0:
  s=chr(n%26+65)+s;n=n//26-1
 return s
def point(v):
 return isinstance(v,(int,float))
def classify(v):
 if point(v):return 'zero'if not v else 'value'
 s=str(v).strip()
 if not s:return 'blank'
 if s=='<0':return 'ambiguous limit'
 if s.startswith('<'):return 'upper limit'
 if s.endswith('?'):return 'questioned'
 if s.endswith('b')and s[:-1].replace('.','').isdigit():return 'halite calculation'
 return 'text'
def model():
 v={r['initial_field']:r for r in table('broth-audit')if r['scenario']==angle}
 s=next(t for t in table('salinity-audit')if t['scenario']==angle)
 assert len(v)==22 and {r['revision']for r in v.values()}=={s['revision']}
 assert s['engine_per_mille']==v['salinity']['model_value']=='8'
 assert s['activity_proxy_wt_pct']==v['salinity']['activity_proxy_wt_pct']=='0.8'
 return v,s
def chemistry():
 import xlrd,statistics as stats
 p=d/'luu.xls';a=load('files')[0]
 assert p.stat().st_size==a['size']==68608 and sha(p.read_bytes())==a['content_details']['sha256_hash']
 assert urls()['luu.xls']==a['content_details']['download_url']
 assert dataset==load('mend')['doi']['id']and paper==load('doi')['message']['DOI']
 book=xlrd.open_workbook(p,formatting_info=True)
 sheet=book.sheet_by_name('Sheet1')
 assert (book.nsheets,sheet.nrows,sheet.ncols)==(1,49,69)
 assert 'individual fluid inclusions'in sheet.cell_value(46,0)and 'halite'in sheet.cell_value(44,0)
 head=sheet.row_values(0)
 types={i:head[i].split()[0]for i in range(21,69,2)}
 assert list(types.values())=='Li Be B Na Mg Al S Cl K Ca Ti Mn Fe Cu Zn Br Rb Sr Sn I Cs Ba Tl Pb'.split()
 groups=[];cell=[];pairs=[];units={};by=defaultdict(list)
 for i in range(2,42):
  n=i+1;r=sheet.row_values(i)
  if r[0]:sample=r[0];sa=n
  if r[1]:host=r[1];ho=n
  assert sheet.cell_value(ho-1,0)==sample
  tp=r[19].split()[-1]if r[19]else 'U'
  assert (tp=='U')==(host=='gem beryl')
  sal=float(str(r[15]).removesuffix('b'))
  s=dict(row=n,sample=sample,sample_ref='A'+str(sa),host=host,host_ref='B'+str(ho),fia=int(r[2]),count=int(r[3]),
    phase=r[4],group=tp,printed_group=r[19],q3=r[5],q3_sd=r[6],ice=r[7],ice_sd=r[8],clathrate=r[9],clathrate_sd=r[10],
    carbonic=r[11],carbonic_sd=r[12],total=r[13],total_sd=r[14],salt_raw=r[15],salt_wt=sal,density=r[16],into=r[17],calc=r[18],
    co2=r[20],reference='Sheet1!A%d:U%d'%(n,n),doi=dataset)
  groups.append(s);by[tp].append(s)
  units[n]={}
  for j,v in enumerate(r):
   key=column(j)+str(n);style=sheet.cell_xf_index(i,j)
   italic=book.font_list[book.xf_list[style].font_index].italic
   cell.append(dict(cell=key,row=n,col=j+1,header=head[j],original=v,kind=classify(v),xls_type=sheet.cell_type(i,j),xf=style,italic=italic,sha256=digest([key,head[j],v,sheet.cell_type(i,j),style,italic])))
   if j not in types:continue
   el=types[j]
   assert el+' (µg/g)'==head[j] and head[j+1]==head[j]+' stdev'
   z=dict(row=n,sample=sample,host=host,fia=s['fia'],group=tp,analyte=el,cell=key,value=v,kind=classify(v),
    sd_cell=column(j+1)+str(n),sd=r[j+1],unit='µg/g',method='LA-ICP-MS',doi=dataset)
   units[n][el]=z;pairs.append(z)
 save('fluids',groups);save('cells',cell);save('analytes',pairs)
 assert len({(r['sample'],r['fia'])for r in groups})==40
 print('measurements',Counter(t['kind']for t in pairs),sum(t['count']for t in groups),Counter(t['host']for t in groups))
 reported={'I':(8.,2.7),'II':(8.1,.9),'III':(1.2,1.1),'IV':(39.6,4.5)}
 statsrows=[]
 for tp in ['I','II','III','IV','U']:
  v=by[tp];l=[r['salt_wt']for r in v];pop=sum(r['count']for r in v)
  mean=stats.mean(l);sd=stats.stdev(l)
  avg=sum(r['count']*r['salt_wt']for r in v)/pop
  first,last=reported.get(tp,('',''))
  flag={'III':'Mean rounds to 1.3 with the archived numbers. Abstract 1.2.','IV':'Inputs rounded to tenths. Mean on rounding boundary.',
   'U':'Blank type cells. Kept separate from quartz.'}.get(tp,'Matches at printed precision')
  statsrows.append(dict(group=tp,host='|'.join(sorted(set(r['host']for r in v))),specimens=len(set(t['sample']for t in v)),
   assemblages=len(v),count=pop,first=min(l),last=max(l),mean=mean,sample_sd=sd,n_weighted=avg,
   published=first,published_sd=last,check=flag,columns='|'.join('P'+str(t['row'])for t in v),doi=paper))
 save('populations',statsrows)
 fit=[];v,s=model()
 for row in by['I']:
  a=units[row['row']]
  for left,right in [('K','Na'),('K','Li'),('B','Li'),('Fe','Mn'),('Be','Li'),('B','K'),('Li','Na'),('Mg','Fe')]:
   z=a[left];q=a[right]
   x,y=[float(v[t]['model_value'])for t in (left,right)]
   assert q['kind']=='value'and z['kind']in('value','upper limit')
   ratio=float(str(z['value']).lstrip('<'))/q['value']
   bound=z['kind']=='upper limit'
   assert not bound or ratio<x/y
   fit.append(dict(row=row['row'],pair=left+' / '+right,top=left,bottom=right,top_cell=z['cell'],bottom_cell=q['cell'],
    a=z['value'],b=q['value'],ratio=ratio,operator='<'if bound else '=',model_a=x,model_b=y,model=x/y,
    factor=x/y/ratio,relation='>'if bound else '=',scenario=angle,revision=s['revision'],doi=dataset))
 save('ratios',fit)
 contrasts=[]
 for vr in by['IV']:
  for ar in by['III']:
   if vr['sample']!=ar['sample']:continue
   for el in types.values():
    a=units[ar['row']][el];b=units[vr['row']][el]
    def comp(z,q):
     if z['kind']!='value'or q['kind']not in('value','upper limit'):return False
     n=float(str(q['value']).lstrip('<'))
     return z['value']>n or z['value']==n and q['kind']=='upper limit'
    sign='IV higher'if comp(b,a)else 'III higher'if comp(a,b)else 'unresolved'
    contrasts.append(dict(sample=vr['sample'],element=el,low_row=a['row'],salt_row=b['row'],low_cell=a['cell'],low=a['value'],salt_cell=b['cell'],brine=b['value'],
      direction=sign,scope='Same sample only. Assemblage means or limits. No inclusion pairing.',doi=dataset))
 save('contrasts',contrasts)
 print('contrasts',len(contrasts),Counter(t['direction']for t in contrasts))
 print('series',[(k,Counter(t['direction']for t in contrasts if t['element']==k))for k in ('Cu','Na','Li','Mn','Fe','K','Cl')])

def sources():
 import inventory_inputs
 u=urls()
 keys=license_files+'files.json mend.json doi.json luu.xls beryl.pdf beryl04.pdf quartz.pdf mdae.json gtkterms.html explore.html explore.json l30.json q30.json proof.json operator.json hgeo.json history.json old.json'.split()
 entries=[(d/k,u[k])for k in keys]
 f='literature/finn/municipal.json'
 entries.append((Path(f),inventory_inputs.INPUTS[f]))
 save('sources',[dict(file=p.as_posix(),url=url,bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p,url in entries])
def mines():
 return {r['site']:r for r in table('Finland-mines')if r['site']and not r['decision'].startswith('Same')and r['region']=='Finland'}
def archive():
 import pyproj
 from datetime import datetime,timezone
 def index(k):
  a=load(k)
  assert not a.get('exceededTransferLimit')and len(a['features'])==16
  return {int(z['attributes']['ARCHIVE_NUMBER']):z['attributes']for z in a['features']}
 holes=index('q30')
 assert set(holes)==set(range(33591,33607)) and holes==index('history')==index('proof')==index('operator')
 assert load('l30')['sourceSpatialReference']['latestWkid']==3067
 geo=load('hgeo')['features']
 assert len(geo)==2 and all(t['geometry']==None and holes[t['properties']['ARCHIVE_NUMBER']]==t['properties']for t in geo)
 mine=mines()['GTK-327']
 med=next(r for r in table('feldspar-family')if r['source']=='MED'and r['record_id']=='21777')
 pr=lambda a,b:pyproj.Transformer.from_crs(a,b,always_xy=True).transform
 fi=pr(2393,3067);wgs=pr(3067,4326)
 medxy=pr(4326,3067)(float(med['longitude']),float(med['latitude']))
 xy=float(mine['EASTING_EUREF']),float(mine['NORTHING_EUREF'])
 assert mine['DEPOSIT_ID']=='220'and xy==(539831,6760027)
 out=[]
 for k,z in sorted(holes.items()):
  a,b=z['EASTING'],z['NORTHING']
  error=math.dist(fi(z['EASTING_YKJ'],z['NORTHING_YKJ']),(a,b))
  assert error<1 and z['DRILLING_YEAR']=='2006'and z['ORGANIZATION']==mine['CURRENT_HOLDER']
  lon,lat=wgs(a,b)
  ref=z['HOLE_ID2'].split('_')[-1]
  matches=[r for r in read('fluids')if r['sample'].startswith(ref+'-')]
  out.append(dict(number=k,objectid=z['OBJECTID'],label=z['HOLE_ID2'],hole=ref,year=z['DRILLING_YEAR'],operator=z['ORGANIZATION'],
   received=datetime.fromtimestamp(z['RECEIVING_DATE']/1000,timezone.utc).date(),store=z['STORAGE_PLACE'],address=z['ARCHIVE_PLACE'],boxes=int(z['BOXES']),
   length=z['HOLE_LENGTH'],soil=z['SOIL_DRILLING'],azimuth=z['HOLE_AZIMUTH'],dip=z['HOLE_DIP'],east=int(a),north=int(b),lon=round(lon,8),lat=round(lat,8),
   ykj_e=int(z['EASTING_YKJ']),ykj_n=int(z['NORTHING_YKJ']),residual=round(error,3),gtk_e=int(xy[0]),gtk_n=int(xy[1]),gtk_m=round(math.dist(xy,(a,b)),1),
   med_e=round(medxy[0],2),med_n=round(medxy[1],2),med_m=round(math.dist(medxy,(a,b)),1),paper=paper if ref in ('R-009','R-011')else '',
   possible='|'.join('A'+r['row']for r in matches),confidence='Sample prefix only'if matches else 'Paper only'if ref=='R-011'else 'Archive context',sha256=digest(z)))
 save('cores',sorted(out,key=lambda t:t['hole']))
 print('Kännätsalo',medxy,max(r['residual']for r in out))
def near():
 import pyproj,shapely as sh
 from shapely.geometry import Point
 g=pyproj.Geod(ellps='WGS84')
 a=mapped()
 xy=[(float(t['lon']),float(t['lat']))for t in a]
 index=sh.STRtree([Point(p)for p in xy])
 out=[]
 for k,r in mines().items():
  lon,lat=float(r['LON_WGS84']),float(r['LAT_WGS84'])
  # Conservatively bound even the nearest point outside 2 km in Finland's latitude range.
  dist=lambda i:g.inv(lon,lat,*xy[i])[2]
  r0=max(2000,dist(index.nearest(Point(lon,lat))))+1
  assert r0<200000 and 59<lat<71
  l=r0/30000
  ids=index.query(sh.box(lon-l,lat-l,lon+l,lat+l))
  for j,(m,i)in enumerate(sorted((dist(i),i)for i in ids)):
   if j and m>2000:break
   t=a[i]
   out.append(dict(gtk=k,name=r['MINE_NAME'],commodity=r['MAIN_COMMODITY_MINED'],site=t['site'],town=t['town'],licensed=t['licensed'],
    metres=round(m,3),rank=j+1,within_2km=int(m<=2000),reason='Distance screen only'))
 save('near',out)
 print('Near',len(out),sum(r['within_2km']for r in out),sum(r['rank']==1 and r['within_2km']for r in out),sum(r['metres']<=250 for r in out),[r for r in out if r['gtk']=='GTK-327'])

# Candidate evidence only. Keep national facility codes unplaced until separately reviewed.
trials={
 3:('206','Name, operator and chromite. GTK places the mine in Keminmaa.'),
 4:('142','Operator and name agree. Check each of the six product rows separately.'),
 5:('202','Terrafame and multi-metal suite agree. GTK uses Sotkamo. Confirm the renamed complex.'),
 11:('188','Name, operator and Cu–Zn–S agree. Compare end date with inactive status.'),
 13:('273 380 440 441','Four Sibelco feldspar and quartz leads on Kimitoön. No specific pit supplied.'),
 16:('134 373','Two Sibelco quartz leads in modern Kuopio. Check the former Nilsiä boundary.'),
 17:('86 90','Same operator, different quartz and carbonate workings. Do not pool their products.'),
 18:('164','Agnico, gold and Kittilä agree. Older gold workings exist in the same municipality.'),
 19:('153','Jokisivu and Dragon Mining agree. Keep other operations of the same company separate.'),
 20:('374','Distinctive name, Dragon Mining and gold. GTK records a 2021 end.'),
 21:('156','Pampalo, Ilomantsi and Endomines agree. Verify the reporting entity.'),
 22:('91','Both Otso and Laiva appear in GTK. Reconcile dates and operating company.'),
 23:('161','Gold near Sodankylä. Avoid the Pahtavaara iron namesake in Kittilä.'),
 24:('203','Silver operator and place agree. Do not infer the main product from the first gold row.'),
 29:('72','Siilinjärvi and Yara. Apatite is consistent with phosphate rock.'),
 36:('375 81','Plural mines. Check Matara closure and Ruokolanvaara separately.'),
 37:('80 381','Two dolomite leads for one operator in Paltamo.'),
 38:('83','Ankele fits the dolomite and operator. Check possible grouping with FIN0041.'),
 39:('58','Nordkalk calcite fits the limestone lead. Check wollastonite separately.'),
 40:('59','Nordkalk at Pargas. Check the separate wollastonite row.'),
 41:('83 84','Plural limestone listing. Ankele also fits FIN0038. Montola is historical.'),
 42:('75','Pehmytkivi accounts for only one name. Seek an outline including Hormanaho.'),
 43:('349','Karnuka versus Karnukka. Check the Mondo to Elementis link.'),
 44:('334','Name, town and talc agree. Reconcile holders and reporting dates.'),
 45:('74','Name, town and talc agree. Reconcile holders and reporting dates.'),
 50:('132','Tytyri and Nordkalk agree. Verify limestone and wollastonite independently.')}
def facilities():
 y=defaultdict(list)
 for r in table('Yearbook'):
  if r['code']=='FI':y[int(r['facility'][3:])].append(r)
 assert y.keys()==trials.keys()
 gtk=mines()
 bounds={r['site']:r['municipality']for r in table('Finland-boundaries')}
 out=[]
 for k,rows in sorted(y.items()):
  a=rows[0];ids,why=trials[k]
  for v in ids.split():
   i='GTK-'+v;t=gtk[i]
   out.append(dict(facility=a['facility'],name=a['name'],place=a['place'],operator=a['operator'],status=a['status'],entries='|'.join(t['entry']for t in rows),
    products='|'.join(t['commodity']+(' · '+t['form']if t['form']else '')for t in rows),site=i,match=t['MINE_NAME'],town=bounds[i],
    holder=t['CURRENT_HOLDER'],commodity=t['MAIN_COMMODITY_MINED'],end=t['MINING_END_YEAR'],question=why,site_link=t['LINK_TO_DATABASE'],source=a['source']))
 save('facilities',out)
 print('Trials',len(out),len(set(r['site']for r in out)))
events=[
 ('Beryl','beryl.pdf',3,'p. 32 · Fig. 3 and text','Common beryl in the intermediate zone precedes gem beryl in cavities. Etching affected gem crystals.','Published local sequence','The older pit dimensions cannot position a later sample.'),
 ('Mine visit','beryl04.pdf',61,'pp. 256–258','The account places the Karelia Beryl working on Kännätsalo in Lake Kivijärvi.','May 2004 visit','This establishes the locality only.'),
 ('Core to pocket','doi.json','','Abstract · I','Intermediate salinity at the transition between core quartz and cavity growth.','Authors’ timing','All three type I means come from Luu14-15.'),
 ('Pocket growth','doi.json','','Abstract · II','Smoky quartz and gem beryl record an intermediate-salinity population.','Authors’ grouping','Four gem beryl rows have no T-column classification. Kept separate.'),
 ('Late populations','doi.json','','Abstract · III and IV','Late carbonic and halite-bearing fluids sometimes share trails in smoky quartz.','Published texture','B37 instead labels core zone quartz. Preserve the host and seek a trail photograph.'),
 ('Phase separation','doi.json','','Abstract · interpretation','The authors infer separation of a type I fluid into types III and IV.','Genetic interpretation','Same-specimen contrasts alone establish neither co-trapping nor a mass balance.'),
 ('Pocket conditions','doi.json','','Abstract · isochores','Estimated 380 ± 80 °C and 1.2 ± 0.7 kbar from beryl and fluid constraints.','Derived P–T','This estimate applies to pockets. Homogenization temperatures and the Shigar opening state have different meanings.'),
 ('Archive test','doi.json','','Sampling section','Open pit, R-009 and R-011 cores and company material contributed to the study.','Source context','No assignment of unlabelled specimens to individual holes.'),
 ('Location check','quartz.pdf',1,'p. 87','Loose crystals from road works at Luotoistenkylä.','Independent comparison','Original bedrock uncertain. Do not assign these fluids to Kännätsalo.')]
def notes():
 save('growth',[dict(id=i,topic=t,file=f,page=p,locator=l,record=o,basis=b,limit=n,doi=paper if f=='doi.json'else '')for i,(t,f,p,l,o,b,n)in enumerate(events,1)])
 rows=[
 ('P','H₂O–CO₂','−54.0 to −56.4','','8 to 9.3','343–372','V/L','1.8–4.1','8–23'),
 ('PS','H₂O–CO₂','−56.2 to −56.5','','7 to 7.3','221–236','V','5.3–5.9','60.5–100'),
 ('PS','H₂O','','−2.6 to −3.3','','214–251','L','3.6–5.2',''),
 ('S','H₂O ± CO₂','','−2.3 to −3.2','','160–174','L','3.5–5.0','?')]
 save('road',[dict(id=i,stage=g,phase=h,tm_co2_C=a,tm_ice_C=b,tm_clathrate_C=c,th_C=t,into=v,salt_wt=s,co2_pct=q,f=['0.4–0.7','0.0–0.1','0.9','0.9–0.95'][i-1],th_co2_C=['21–23 (V)','15–16 (V)','',''][i-1],d_co2=['0.20','0.17','',''][i-1],density=['0.52–0.76','0.17–0.25','0.84–0.86','0.93–0.95'][i-1],source='quartz.pdf',locator='p. 91 · Table 1 · column '+str(i))for i,(g,h,a,b,c,t,v,s,q)in enumerate(rows,1)])


def reuse():
 # Keep the published matching fixed, then test how much evidence appears more than once.
 cases=table('Overprint-cases');hits=table('Overprint-pairs')
 records={(t['candidate'],t['source'],t['code'],t['original_row']):t for t in table('Overprint-records')}
 assert len(records)==2851
 trials=['original','exact','relaxed']
 replay={(r['candidate'],r['rule']):r for r in table('Overprint-rematch')}
 assert len(replay)==162
 out=[];summary=[]
 for j,r in enumerate(hits,1):
  t=r['candidate']
  a,b=[records[t,r['source'],r[k+'_code'],r[k+'_row']]for k in ('listed','unlisted')]
  x,y=a['position'],b['position']
  assert x!=y and a['evidence']=='listed' and b['evidence']=='unlisted'
  out.append(dict(row=str(j),tag=t,rule=r['match'],mineral=a['mineral'],source=r['source'],yes=x,no=y,yes_code=a['code'],no_code=b['code'],
    shared=r['shared'],first=a['name'],second=b['name'],km=r['km'],pair='|'.join(sorted([x,y])),reused='',reversed='',rules='',shared_points=''))
 def join(v):return '|'.join(sorted(set(v)))
 for a in out:
  b=[r for r in out if a['pair']==r['pair']and r!=a]
  a['reused']=join(r['tag']for r in b if r['tag']!=a['tag']and r['rule']==a['rule'])
  a['reversed']=join(r['tag']for r in b if r['rule']==a['rule']and r['yes']==a['no'])
  a['rules']=join(r['rule']for r in b if r['rule']!=a['rule'])
  a['shared_points']=join(r['tag']for r in out if a['tag']!=r['tag']and a['rule']==r['rule']and {a['yes'],a['no']}&{r['yes'],r['no']})
 for c in cases:
  k=c['tag'];v=[r for r in out if r['tag']==k]
  z=dict(tag=k,region=c['region'],mineral=c['mineral'],target_positions=c['n'],positions=c['total'],unique_pairs=len({r['pair']for r in v}),next_test=c['next_test'])
  for rule,field in zip(trials,['original_pairs','matched','relaxed']):
   group=[r for r in v if r['rule']==rule]
   assert len(group)==int(c[field])and len({r[f]for r in group for f in ['yes','no']})==len(group)*2
   z[rule]=len(group)
   z[rule+'_unshared']=sum(not r['shared_points']for r in group)
   trial=replay[k,rule]
   assert (z[rule],z[rule+'_unshared'])==(int(trial['selected']),int(trial['retained']))
   z[rule+'_rematched']=trial['rematched']
   z[rule+'_exclusive']=trial['exclusive']
   z[rule+'_cases']=join(t for r in group for t in r['shared_points'].split('|')if t)
  summary.append(z)
 assert [t['row']for t in out if t['reversed']]==['8','12','14','45','50','98']
 assert len(set(r['pair']for r in out))==129
 assert [sum(r[k+'_unshared']for r in summary)for k in trials]==[7,28,73]
 save('reuse',out)
 save('cases',summary)
 for k in trials:
  v=[r for r in out if r['rule']==k]
  print('reuse',k,len(v),len(set(t['pair']for t in v)),sum(not t['shared_points']for t in v),sum(s[k+'_unshared']>0 for s in summary),[r['row']for r in v if r['reversed']])
 print('distinct positions',len({r[f]for r in out for f in ('yes','no')}),'pairs',len({r['pair']for r in out}))

counts=dict(cases=54,reuse=159,sources=44,layers=40743,records=39888,fluids=40,cells=2760,analytes=960,ratios=24,populations=5,contrasts=216,cores=16,near=308,facilities=34,growth=9,road=4)
def build(original=False):
 if original:sources();survey();chemistry();archive()
 near();facilities();notes();reuse()
 a=mapped()
 assert len({r['site']for r in a})==len(a)==15708 and len(set((r['east'],r['north'])for r in a))==14904
 assert len({r['town']for r in a})==285 and Counter(r['material']for r in a)=={'Rock':3539,'Sand and gravel':10615,'':1554}
 assert all(int(t['taken'])>0 and not t['reason']and t['inside']=='1'and t['delta']in ('0','1')for t in a)
 assert not any(t['status_delta']for t in read('layers'))
 assert [r['number']for r in read('cores')if r['possible']]==['33602']
 assert sum(int(t['count'])for t in read('fluids'))==253
 assert Counter(r['kind']for r in read('analytes'))=={'value':560,'upper limit':301,'blank':96,'ambiguous limit':1,'zero':2}
 for k in ['Na','K','Fe','Cl','Li','Mn']:
  assert all(r['direction']=='IV higher'for r in read('contrasts')if r['element']==k),k
 assert sum(t['direction']=='III higher'and t['element']=='Cu'for t in read('contrasts'))==3
 assert round(float(read('populations')[0]['mean']),6)==8.045101
 assert all(float(t['factor'])>1 for t in read('ratios')if t['pair']in ('K / Na','Fe / Mn','Be / Li'))
 assert len({r['facility']for r in read('facilities')})==26 and sum(int(t['within_2km'])for t in read('near'))==160
 bad={r['permit']for r in read('records')if r['reason']in ('Layer conflict','Geometry differs from fields')}
 assert len(bad)==179
 payload={}
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,n,len(rows))
  if k in ('cells','sources'):continue
  if k=='layers':rows=[t for t in rows if t['permit']in bad]
  if k=='records':
   rows=a;fields='site town area start end status licensed taken remaining delta material same_xy east north world file ordinal sand rock other'.split()
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 _,s=model()
 payload['model']={k:s[k]for k in ('field_source','revision','engine_per_mille','activity_proxy_wt_pct','trial_per_mille','measured_effect','temperature_C','seed','steps')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Suomi.json',b)
 print('Suomi',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Suomi*')if p.suffix in ('.csv','.json')}==manifest['suomi_audits']
 from study_pack import verify_register
 verify_register(root,'Suomi')
 a=mapped()
 assert {k for k in rows if k.startswith('SYK-')}=={t['site']for t in a}
 for t in a:
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='Finland'and (r[4]or '')==t['material'],(k,r[3:5])
  assert data['regional'][k]['source']=='SYK'
 for t in read('near'):assert t['site']in rows and t['gtk']in rows
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

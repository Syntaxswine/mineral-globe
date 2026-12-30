"""European marine aggregate areas and reported removal. Standalone register replay."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,math,json,re,hashlib,zipfile
from yukon import table,blob,sha
root=Path('../..')
d=Path('scarp103')
def read(k):return table('Scarp-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Scarp-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
meta='https://ows.emodnet-humanactivities.eu/geonetwork/srv/api/records/fde45abd-7bf3-4f05-869c-d1ce77f4ac63'
def raw(i):
 import pyogrio,shapely as sh
 p=d/'sea.zip'
 db='/vsizip/'+p.resolve().as_posix()+'/EMODnet_HA_AggregatesExtraction_20260831.gdb'
 key=pyogrio.list_layers(db)[i][0]
 assert ('pt_Data','_pg_','pt_Locations')[i]in key
 a,ids,g,f=pyogrio.raw.read(db,layer=key,return_fids=True)
 if i:assert a['crs']=='EPSG:4326'
 return [dict(fid=int(j),geom=sh.from_wkb(g[h])if g is not None else None,**dict(zip(a['fields'],r)))for h,(j,r) in enumerate(zip(ids,zip(*f)))]
def num(x):
 if x is None or math.isnan(x):return ''
 return int(round(x))if abs(x-round(x))<1e-7 else float(x)
def tidy(v):return ' '.join((v or '').split())
def survey():
 import yearbook,pyproj,shapely as sh
 rows,pg,places=map(raw,range(3))
 idx={int(t['ID_1']):t for t in places}
 features={t['properties']['areaid']:t for t in load('point')['features']}
 assert len(features)==len(rows)==3651 and len(pg)==1369 and len(idx)==len(places)==469
 src=defaultdict(list);items=[];spots=[];disagree=[]
 keys=['PAMOUNT_m3','PAMOUNT_t','RAMOUNT_m3','RAMOUNT_t','EAMOUNT_m3','EAMOUNT_t']
 fields='permitted_m3 permitted_t requested_m3 requested_t extracted_m3 extracted_t'.split()
 geod=pyproj.Geod(ellps='WGS84')
 for r in rows:
  k=r['ID'];point=int(r['ID_1']);t=idx[point];f=features[k];a=f['properties']
  assert (a['country'],int(a['year_']))==(t['COUNTRY'],int(r['YEAR']))
  assert all(abs(a[field.lower()]-t[field])<1e-6 for field in ('LATITUDE','LONGITUDE'))
  vals={name:num(r[col])for name,col in zip(fields,keys)}
  diffs=[]
  for name,val in vals.items():
   fv=a[name.replace('_','_amount_')]
   if val=='' and not fv:continue
   if not fv or abs(float(fv)-val)>1e-6:
    diffs.append(name+' '+str(fv));disagree.append(k)
  v=vals['extracted_m3'];m=vals['extracted_t']
  claim='Positive'if (v or 0)>0 or (m or 0)>0 else 'Explicit zero'if 0 in (v,m)else 'Not reported'
  mapped=point;test=''
  if point==357 and k.startswith('A-DK'):
   assert r['AREA_NAME']==idx[154]['AREA_NAME']=='Tranesand'and r['NOTES']=='Area number: 542-EA'
   assert '542-EA'in idx[154]['NOTES'] and len([p for p in pg if p['CODE']=='542-EA'and p['geom'].contains(idx[154]['geom'])])==2
   mapped=154;test='Danish area 542-EA'
  elif tidy(t['AREA_NAME'])!=tidy(r['AREA_NAME']):
   if point in (17,77,342):test='Spelling variant'
   elif point in (372,377,380):test='Suffix differs'
   elif point==151:test='Number omitted'
   elif point==224:test='Joint area'
   elif point in (373,406):test='Area name conflict'
   else:raise ValueError(point)
  line=dict(id=k,record=r['fid'],web_id=a['objectid'],original=point,ref=mapped,area=tidy(r['AREA_NAME']),year=int(r['YEAR']),activity_km2=num(r['A_ACT_km2']),material=tidy(r['MATERIAL']),purpose=tidy(r['PURPOSE']),use=tidy(r['ENDUSE']),**vals,
    claim=claim,comparison=test,web_differences='|'.join(diffs),note=tidy(r['NOTES']),source=tidy(r['SOURCEDETA']),url=tidy(r['SOURCELINK']),accessed=str(r['LASTACCESS'])[:10])
  src[mapped].append(line);items.append(line)
 assert sorted(disagree)==['A-ES2','A-ES9'],disagree[:8]
 saved=defaultdict(list)
 for p in places:saved[tuple(round(z,6)for z in p['geom'].coords[0])].append(int(p['ID_1']))
 for p in places:
  n=int(p['ID_1']);x,y=p['geom'].coords[0]
  country=p['COUNTRY'].replace('The Netherlands','Netherlands')
  err=geod.inv(x,y,float(p['LONGITUDE']),float(p['LATITUDE']))[2]
  group=src[n];a=[v for v in group if v['claim']=='Positive' and v['comparison']not in ('Area name conflict','Joint area')]
  if not group:reason='No linked measurements'
  elif err>1:reason='Coordinate conflict'
  elif not a:reason='Area name conflict'if n in (373,406)else 'No positive extraction'
  elif country=='United Kingdom':reason='Regional reporting unit'
  elif not any((v['extracted_m3']or 0)>1 or (v['extracted_t']or 0)>1 for v in a):reason='One tonne over a period'
  else:reason=''
  minerals=sorted(set(v['material']for v in a)-{'','N/A'})
  years=sorted(set(v['year']for v in a))
  spots.append(dict(ref=n,fid=p['fid'],name=p['AREA_NAME'],country=country,sea=tidy(p['SEA']),basis=p['POSINFO'],lon=round(x,9),lat=round(y,9),field_x=p['LONGITUDE'],field_y=p['LATITUDE'],offset_m=round(err,2),coast_m=num(p['COAST_DIST']),
   notes=tidy(p['NOTES']),same='|'.join(str(i)for i in saved[round(x,6),round(y,6)]if i!=n),
   linked=len(group),positive=len(a),years='|'.join(map(str,years)),materials='|'.join(minerals),hold=reason,site='',world=''))
 world=table('country-coverage')
 labels={t['source_label']:t['code']for t in world}
 _,changes,_=yearbook.spatial([[p['lon'],p['lat'],p['name'],p['country'],'','','',p['ref']]for p in spots],world)
 for t in spots:
  t['world']=changes.get(t['ref'],labels[t['country']])
  if not t['hold']and t['world']:t['hold']='Coast or inland review'
  if not t['hold']:t['site']='EMD-'+str(t['ref'])
 print('Sites',Counter(t['hold']for t in spots))
 print('countries',Counter(t['country']for t in spots if t['site']))
 print('missing products',sum(not t['materials']and bool(t['site'])for t in spots))
 print('claims',Counter(t['claim']for t in items),Counter(t['comparison']for t in items))
 save('sites',spots);save('measurements',items)
def mapped():return [t for t in read('sites')if t['site']]
def register(put,links):
 for k in ['sea.zip','hag.xml','point.json','law12.pdf']:links['scarp103/'+k]=urls()[k]
 for t in mapped():
  materials=t['materials'].split('|')
  put(t['site'],'EMD',float(t['lon']),float(t['lat']),t['country'],t['sea'],t['name'],'Reported removal',materials[0],', '.join(materials[1:]),'Marine aggregate extraction',meta,', '.join(materials),
    position=t['basis']+' · area reference',file='scarp103/sea.zip',locator='AZTI / EMODnet · pt_Locations ID_1 '+t['ref'],dated='2026-08-31 edition · see reporting periods')
# Fabricius (1984) B.1A, Tables I and II, page images. One chemical entry per
# printed block, usually on its mean line. Only individual thermal rows at right.
batum="""2 15.7 160 40 1:1 1.09 - 141,41,45
2 13.6 110 >45 1:1 1.07 174,74,79 174,76,81 179,86,92 180,87,93 176,73,78 164,67,72 173,54,58
2 12.3 90 45 1:1 1.08 154,72,78 154,73,79 153,71,77
2 11.1 60 >35 2:1 1.11 156,58,64 151,47,52 157,64,71 161,62,69
2 10.10 60 40 1:1 1.09 - 152,50,55
2 10.8 50 45 1:1 1.09 - 124,18,20
2 10.5 50 45 1:3 1.08 - 140,40,43
1 8.3 -25 ? - 1.09 - 141,39,43
1 8.2 -25 42 1:1 1.11 - 112,13,14
1 7.14-I -30 >45 2:1 1.08 - 140,46,50
1 7.14-II -30 40 1:1 1.09 155,66,72 151,62,68 157,66,72 149,63,69 158,72,79 157,68,74
1 3.11 -90 45 1:2 1.08 162,60,65 157,56,61 164,63,68
1 1.8 -125 40 3:1 1.10 - 135,29,32
1 1.7 -130 45 1:1 1.08 158,64,69 151,58,63 165,69,75"""
def brines():
 groups=[];obs=[]
 for i,line in enumerate(batum.splitlines(),1):
  z,crystal,level,sal,ratio,slope,mean,*values=line.split()
  page=213-int(z);tab='I'if z=='2'else 'II'
  samples=[list(map(int,v.split(',')))for v in values]
  means=mean.split(',')if mean!='-'else ['']*3
  av=[round(sum(v)/len(v),2)for v in zip(*samples)]
  groups.append(dict(ref=i,well='Batum 1A',host='Quartz',Z=z,page=page,table=tab,crystal=crystal,level_m=level,n=len(samples),chem_line='mean'if len(samples)>1 else 'single',sal_wt_pct=sal,Ca_Mg=ratio if ratio!='-'else '',dP_dT=slope,Tt_mean=means[0],delta_mean=means[1],P_mean=means[2],Tt_recount=av[0],delta_recount=av[1],P_recount=av[2],source='10.3406/bulmi.1984.7752'))
  for j,(t,delta,p)in enumerate(samples,1):
   obs.append(dict(ref=i,page=page,crystal=crystal,line=j,Tt_C=t,delta_C=delta,Th_derived_C=t-delta,P_paper_MPa=p,P_replay_MPa=round(float(slope)*delta,2)))
 save('crystals',groups);save('inclusions',obs)
 print('Batum',len(groups),len(obs),[(g['crystal'],g['Tt_recount'])for g in groups if g['Tt_mean']and abs(g['Tt_recount']-int(g['Tt_mean']))>.5])

def locations():
 import pyogrio,shapely as sh,pyproj
 p=d/'sea.zip'
 def shape(layer):
  name=next(f for f in zipfile.ZipFile(p).namelist()if layer in f and f.endswith('.shp'))
  a,ids,g,f=pyogrio.raw.read('/vsizip/'+p.resolve().as_posix()+'/'+name,return_fids=True)
  assert a['crs']=='EPSG:4326'
  return {v:sh.from_wkb(x)for v,x in zip(f[list(a['fields']).index('ID'if layer=='_pg_'else 'ID_1')],g)}
 shp=shape('_pg_');point=shape('_pt_')
 def key(x):
  k=x.split()
  assert len(set(k))==1 and re.fullmatch('A_pg_[0-9]+',k[0])
  return k[0]
 w={key(x['properties']['id']):x for x in load('sarea')['features']}
 pg=raw(1);pts=raw(2)
 assert len(pg)==len(w)==len(shp)==1369 and len(pts)==len(point)==469
 web={x['properties']['areaid']:sh.geometry.shape(x['geometry'])for x in load('point')['features']}
 idx={int(t['ID_1']):t['geom']for t in pts}
 for k,g in idx.items():assert sh.distance(g,point[k])<1e-8
 for t in read('measurements'):assert sh.distance(idx[int(t['original'])],web[t['id']])<1e-8
 sites={int(t['ref']):t for t in read('sites')}
 refs=list(idx);candidates=sh.STRtree(list(idx.values()))
 out=[];edges=[];ell=pyproj.Geod(ellps='WGS84')
 for p in pg:
  g=p['geom'];k=key(p['ID']);a=w[k]['properties']
  assert all(tidy(p[h]).casefold()==tidy(a[h.lower()]).casefold()for h in ('CODE','NAME','Country','SITE_TYPE','STATUS','MATERIAL')),(k,a['name'])
  assert all(int(p[h])==int(a[h.lower()])for h in ('Year_start','Year_end'))
  assert sh.hausdorff_distance(g,shp[p['ID']])<1e-8 and sh.hausdorff_distance(g,sh.geometry.shape(w[k]['geometry']))<1e-8
  repair=''if g.is_valid else sh.is_valid_reason(g)
  if repair:g=sh.make_valid(g)
  area=abs(ell.geometry_area_perimeter(sh.orient_polygons(g))[0])
  inside=[];country=tidy(p['Country']).replace('The Netherlands','Netherlands')
  start=int(p['Year_start']);end=int(p['Year_end'])
  for ref in candidates.query(g,predicate='covers'):
   n=int(refs[ref]);r=sites[n];inside.append(n)
   years=[int(i)for i in r['years'].split('|')if i]
   shared=[v for v in years if start and end and start<=v<=end]
   edges.append(dict(id=k,ref=n,same_country=int(country==r['country']),same_code=int(bool(re.fullmatch(r'[0-9]{3}-[A-Z]{2}',tidy(p['CODE'])))and tidy(p['CODE'])in r['notes']),bounded=int(bool(start and end and start<=end)),in_window='|'.join(map(str,shared))))
  out.append(dict(id=k,fid=p['fid'],country=country,code=tidy(p['CODE']),name=tidy(p['NAME']),material=tidy(p['MATERIAL']),kind=tidy(p['SITE_TYPE']),status=tidy(p['STATUS']),start=start or '',end=end or '',area_m2=round(area),repair=repair,inside='|'.join(map(str,sorted(inside))),note=tidy(p['Notes']),source=tidy(p['Sourcedeta']),url=tidy(p['Sourcelink']),accessed=str(p['Lastaccess'])[:10],plan=outline(g,sorted(inside),idx)))
 edges.sort(key=lambda v:(v['ref'],v['id']))
 print('Polygons',len(out),len(edges),len(set(v['ref']for v in edges)),sum(bool(v['in_window'])for v in edges),Counter(v['same_country']for v in edges),sum(len(v['plan'])for v in out))
 print('Tranesand',[(v['id'],v['ref'],v['in_window'])for v in edges if v['ref']in (154,357)])
 save('areas',out);save('overlap',edges)
def outline(g,inside,idx):
 import shapely as sh
 # Local equirectangular sketch. Equal axes in the tangent plane, north up.
 x,y,X,Y=g.bounds;f=math.cos(math.radians((y+Y)/2))
 scale=304/max((X-x)*f,Y-y)
 def xy(a,b):return str(round(160+scale*f*(a-(x+X)/2)))+','+str(round(160-scale*(b-(y+Y)/2)))
 def draw(h):
  if h.geom_type=='Polygon':
   return ''.join('M'+' '.join(xy(*p)for p in list(r.coords)[:-1])+'Z'for r in [h.exterior,*h.interiors])
  return ''.join(draw(o)for o in getattr(h,'geoms',[]))
 return draw(sh.simplify(g,.3/scale))+'|'+' '.join(xy(*idx[n].coords[0])for n in inside)
qurl='https://mst.dk/media/cc2bwkkv/indvindingsmaengder-for-faellesomraader-2010-2019.pdf'
qnames="""502-AA Hesbjerg Grund
502-CA Fløjstrup Skov
502-JA Hesbjerg Grund Syd
502-KA Nord for Wullfs Flak
502-KB Wullfs Flak
504-DA Nord for Fyns Hoved
504-EA Bolsaks
504-GB Nord for Bolsaks
506-DA Middelflak
506-FA Nordby Bugt
506-GA Klørgrund
506-HA Hjelm Nordvest
506-NA Moselgrund
506-PA Marthe Flak
506-SA og 506-SB Moselgrund Nord og Øst
506-TA Nord for Tvillingerne
510-AA Knudshoved
510-EA Karrebæksminde
520-DA Nordmandshage
520-EA og 520-EB Gyldenløves Flak
520-EC Gyldenløves Flak Midt
520-EF og 520-EG Gyldenløves Flak Vest
520-FA Gyldenløves Flak Syd
520-AA Fakse Bugt Nord
524-AA og 524-AB Cancer Nord
524-BA Cancer Syd
524-CA Vyl Syd
524-DA Vyl Vest
524-EA Vyl Nordvest
526-CA Rønne
526-DA Klintegrund
526-EA Bakkegrund Nord
526-HA Klintegrund Vest
526-IA Bakkegrund Syd
526-IA (Delområde 1) Bakkegrund Syd
526-JA Rønne Banke Øst
530-BA Lysegrund Syd
530-DA Lysegrund Sydøst
532-AA Lappegrund
536-AA Grønnerevle
536-BA Grønnerevle Vest
538-AA Grønsund
538-GA Bjelkes Flak
542-BA Halk Hoved
542-EA Tranesand
542-FA Stokkebæk Flak
542-OA Trelde Næs
542-PA Tragten
542-QA Lyø Sand
542-VA Tragten ved Lillebælt
544-EA Agersø Flak
544-JA Musholm Syd
544-QA Lysegrunde Nordvest
544-QB Lysegrunde
544-TA Musholm Sydvest
548-AA Køge
548-BA Juelsgrund
548-EA Mosede
548-FA Køge Bugt Øst
548-HA Juelsgrund Øst
550-BA Tørresø
550-EA Øst for Tørresø
550-EB Vest for Tørresø
550-FB Hasmark Syd
550-GA Nord for Hasmark
554-AA Skovshoved
558-CB Skagens Rev
560-BA Gedser Rev
562-HA Jyske Rev
562-JC Jyske Rev F
562-KD Jyske Rev E
562-LC Jyske Rev A
562-MB Jyske Rev D
562-NA Jyske Rev C
564-AA Adler Grund Øst
566-BA Vejsnæs Flak
568-AA Rødbyhavn
568-CA Gedser
570-BA Lille Lysegrund
580-AA Jammerbugt""".splitlines()
paired={'Areas number: 520-EA and EB':'520-EA','Areas number: 506-SA and 506-SB':'506-SA','Area number: 520-EF and 520-EG':'520-EF','Area number: 524-AA og 524-AB':'524-AA'}
qfields='q1 fill1 q2 fill2 q3 fill3 q4 fill4'.split()
def transcript():
 f=d/'quarters.txt'
 if f.exists():return f.read_bytes()
 rows=read('quarters');lines=[]
 for a,b in zip(rows[::2],rows[1::2]):
  lines.append(','.join([a['page'],a['row'],a['code']]+[t[h]for t in (a,b)for h in qfields]))
 return ('\n'.join(lines)+'\n').encode()
def quarters():
 exact=defaultdict(list);out=[];codes={};checked={}
 for t in read('measurements'):
  if not (t['id'].startswith('A-DK')and '2010'<=t['year']<='2019'):continue
  m=re.fullmatch(r'Area number: (\d{3}-[A-Z]{2})',t['note'])
  if m and m[1]not in paired.values():exact[m[1],int(t['year'])].append(t)
  elif t['note']in paired:exact[paired[t['note']],int(t['year'])].append(t)
  elif re.fullmatch(r'Area number: 526-IA \(del(?:omaråde|område) 1\)',t['note']):exact['526-IA-1',int(t['year'])].append(t)
 for i,(page,row,code,*v)in enumerate(csv.reader(io.StringIO(transcript().decode()))):
  assert int(page)==1+i//80 and int(row)==1+i%80 and len(v)==16
  assert codes.setdefault(row,code)==code
  label=qnames[int(row)-1]
  assert label.startswith(code)
  zone=code+('-1'if row=='35'else '')
  if row in ('34','35'):assert code=='526-IA'
  for j in (0,1):
   year=2010+2*(int(page)-1)+j
   q=list(map(int,v[j*8:j*8+8]))
   total=sum(q[::2]);fill=sum(q[1::2])
   a=exact.get((zone,year),[])
   refs=sorted(set(t['ref']for t in a))
   if len(refs)>1:print('Mixed',zone,year,[(t['area'],t['ref'],t['id'])for t in a])
   amounts=[float(t['extracted_m3'])for t in a if t['extracted_m3']]
   summ=num(sum(amounts))if amounts and len(amounts)==len(a)else ''
   diff=num(summ-total)if summ!=''else ''
   verdict='Mixed references'if len(refs)>1 else ('Equal volume'if diff==0 else 'Volume differs')if diff!=''else 'Incomplete volume'if a else 'No exact code and year'
   checked[zone,year]=True
   out.append(dict(zone=zone,code=code,label=label,year=year,page=page,row=row,**dict(zip(qfields,q)),removed_m3=total,of_which_fill_m3=fill,fill_flag='Check subset'if any(q[h]<q[h+1]for h in range(0,8,2))else '',
    ref='|'.join(refs),ids='|'.join(t['id']for t in a),EMD_m3=summ,difference=diff,verdict=verdict,url=qurl+'#page='+page))
 assert len(checked)==len(out)==800
 for t in out:
  t['counterpart']=''
  if t['verdict']!='Volume differs':continue
  for v in out:
   if v['year']!=t['year']or v==t:continue
   if v['difference']==-t['difference']:t['counterpart']=v['zone']+' opposite residual'
   if t['zone']=='526-IA' and v['zone']=='526-IA-1'and not v['ids']and v['removed_m3']==t['difference']:t['counterpart']='Subarea volume equals difference'
 print('Quarterly',Counter(t['verdict']for t in out),Counter(t['fill_flag']for t in out),Counter(t['verdict']for t in out if t['removed_m3']),sum(len(v)for k,v in exact.items()if k in checked))
 print([(t['year'],t['removed_m3'],t['EMD_m3'])for t in out if t['zone']=='542-EA'])
 print('Differences',[(t['zone'],t['year'],t['removed_m3'],t['EMD_m3'])for t in out if t['verdict']=='Volume differs'][:8])
 save('quarters',out)
def legal():
 import subprocess
 heading=re.compile(r'(?i)omr[åa]de\s+(\d{3}-[A-Z]{2}\d?)\b(.*)')
 corner=re.compile(r"^\s*(\d{1,2})\s*°\s*(\d+[,.]\d+)['′´]?E?\s+(\d\d)\s*°\s*(\d+[,.]\d+)['′´]?N?\s*«?\s*$")
 for doc in ('hist09','law12','law13','law'):
  key=None;data={};label={};bad=[];first={}
  for page,text in enumerate(subprocess.check_output(['pdftotext','-layout',d/(doc+'.pdf'),'-'],stderr=subprocess.DEVNULL).decode().split('\f'),1):
   if page<7 or page>{'hist09':126,'law12':174,'law13':164,'law':27}[doc]:continue
   for line in text.splitlines():
    m=heading.search(line)
    if m:
     key=m[1];label[key]=tidy(m[2]);data.setdefault(key,[]);first.setdefault(key,page)
    if key:
     c=corner.fullmatch(line)
     if c:data[key].append((page,*c.groups()))
     elif '°'in line or re.search(r'(?i)delområde|delområde|^\s*\d{1,2}\s+\d+[,.]',line):bad.append((key,page,tidy(line)[:80]))
  yield doc,data,label,first,bad
def bounds():
 import shapely as sh,pyproj
 tr=pyproj.Transformer.from_crs(4326,32632,always_xy=True).transform
 def utm(g):return sh.transform(g,tr,interleaved=False)
 shapes=defaultdict(list)
 for t in raw(1):
  if t['Country']=='Denmark'and t['geom'].is_valid and utm(t['geom']).is_valid:shapes[tidy(t['CODE'])].append((t['ID'].split()[0],utm(t['geom'])))
 sites={int(t['ref']):utm(sh.Point(float(t['lon']),float(t['lat'])))for t in read('sites')if t['country']=='Denmark'}
 out=[]
 for doc,data,label,first,bad in legal():
  for code,coords in data.items():
   pairs=[(int(x)+float(u.replace(',','.'))/60,int(y)+float(v.replace(',','.'))/60)for p,x,u,y,v in coords]
   poly=sh.Polygon(pairs)if len(pairs)>=3 else None
   reason='Complex or unparsed lines'if any(t[0]==code for t in bad)else 'Incomplete or invalid ring'if poly is None or not poly.is_valid or not utm(poly).is_valid or not all(6<=x<=16 and 54<=y<=59 for x,y in pairs)else 'No simple same-code outline'if not shapes[code]else ''
   inside=[];matches=[];best='';error='';iou='';distance=''
   if not reason:
    ring=utm(poly)
    inside=sorted(n for n,g in sites.items()if ring.covers(g))
    tests=[]
    for k,pg in shapes[code]:
     share=pg.intersection(ring).area/pg.union(ring).area
     tests.append((share,k,ring.hausdorff_distance(pg)))
     if share>=.99:matches.append(k)
    iou,best,error=max(tests)
    reason='At least 99% overlap'if matches else 'Footprint differs'
    if code=='542-EA':
     assert inside==[154]
     distance=round(ring.boundary.distance(sites[154]),1)
     print('Boundary',doc,tests,distance)
    iou=round(iou,7);error=round(error,2)
   out.append(dict(source=doc+'.pdf',first=first[code],pages='|'.join(map(str,sorted({p for p,*_ in coords}))),code=code,name=label[code],parsed_pairs=len(pairs),vertices='|'.join(f'{x} {u} E {y} {v} N'for p,x,u,y,v in coords),decision=reason,inside='|'.join(map(str,inside)),best=best,iou=iou,hausdorff_m=error,agreement='|'.join(sorted(matches)),tranesand_margin_m=distance))
 print('Decrees',len(out),Counter(t['decision']for t in out))
 save('decrees',out)
def graben():
 # Summary statistics, not a row per inclusion. Reserve a single chemistry
 # key for every shared range statement.
 rows=[]
 for i,(page,well,host,stat,values,key,sal,limit)in enumerate([
  (22,'Gert-1','Quartz cement','Average at onset','101','Q','20–25','High end only. Same result on p. 21.'),
  (23,'Gert-1','Patchy carbonate','Homogenization','96','P','>25','Shared statement across both wells.'),
  (23,'Ravn-1','Patchy carbonate','Homogenization','115','P','>25','Shared statement across both wells.'),
  (24,'Gert-1','Calcite veins','Two approximate mean Th','55|101','G','20–25','One range for two populations. The authors leave the low temperature unexplained.'),
  (24,'Ravn-1','Calcite veins','Approximate Th','107','R','>25','No event identity across wells.'),
  (25,'Ravn-2 context','Baryte veins','Reported temperatures','70|123|153','B','>25','Inferred, possibly as high as 45. Cleavage permits stretching or leakage. See also p. 26.')
 ],1):
  rows.append(dict(ref=i,file='central.pdf',page=page,well=well,host=host,statistic=stat,temperatures_C=values,chem_key=key,sal_eq_wt_pct_NaCl=sal,sal_basis='Inference'if key=='B'else 'Reported summary',limit=limit))
 save('wells',rows)
 history=[
 ('salt.html',206,'Batum 1A','Fine tabular anhydrite','Quartz','Together?','Many rounded tablets enclosed in quartz. Author suggests joint growth in early diagenesis.'),
 ('salt.html',206,'Batum 1A','Diagenesis','Quartz with scattered larger anhydrite','Earlier','Author assigns this second texture to later metamorphism. No assignment of individual table blocks.'),
 ('salt.html',210,'Batum 1A','Entrapment','Daughter halite','Earlier','Cooling below trapping conditions can leave a cube in the inclusion. This is not a later vein.'),
 ('central.pdf',21,'Central Graben','Kaolinite and illitic material','Quartz','Earlier','Quartz overgrows clays. Timing applies to the observed textures.'),
 ('central.pdf',22,'Porous sandstone','Main quartz cement','Feldspar dissolution','Earlier','Reported for sandstones with high secondary porosity.'),
 ('central.pdf',22,'Secondary pores','Feldspar dissolution','Some syntaxial quartz','Earlier','Minor crystals occupy the new space. Combining quartz generations would hide the exception.'),
 ('central.pdf',23,'Cemented horizons','Concretionary carbonate','Quartz cement','Earlier?','Inferred from missing overgrowths within cemented horizons. Separate from patchy carbonate.'),
 ('central.pdf',24,'Gert and Ravn','Patchy carbonate','Calcite veins','Order open','Both interpreted as late except for the unexplained 55 °C population. No mutual sequence assigned.'),
 ('central.pdf',25,'Ravn-2 context','Euhedral quartz','Vein baryte','Earlier','Enclosed crystals suggest later baryte. No ordering of quartz versus calcite.'),
 ('central.pdf',25,'Ravn-2 context','Euhedral calcite','Vein baryte','Earlier','Enclosed crystals suggest later baryte. No ordering of calcite versus quartz.'),
 ('central.pdf',25,'Other cement textures','Quartz','Baryte','Together or earlier','Broader petrographic statement permits overlap. Do not apply one vein order to every texture.'),
 ('central.pdf',26,'Ravn-2','Fracture pathways','Baryte precipitation','Hypothesis','Authors propose ascent from deeper formations. Temperatures alone cannot establish that route.')]
 save('growth',[dict(ref=i,file=f,page=page,scope=s,a=a,b=b,relation=rel,evidence=ev)for i,(f,page,s,a,b,rel,ev)in enumerate(history,1)])
def land():
 import pyogrio,shapely as sh,pyproj
 a,ids,g,f=pyogrio.raw.read('/vsizip/'+(d/'raastof.zip').resolve().as_posix()+'/zipfolder/RAASTOFOMR_GDB.gdb',return_fids=True)
 assert a['crs']=='EPSG:25832'and len(ids)==1321
 tr=pyproj.Transformer.from_crs(25832,4326,always_xy=True).transform
 assert Counter(f[list(a['fields']).index('Omr_tnavn')])=={'Råstofgraveområde':837,'Råstofinteresseområde':484}
 keep={'Aggersund','Mjels','Harhøj Vest','Skarrehage Nord','Skarrehage','Skarrehage Øst','Ejerslev Nord','Ejerslev United','Hesselbjerg'}
 out=[]
 for i,j in enumerate(ids):
  r=dict(zip(a['fields'],[x[i]for x in f]))
  if r['CVR_navn']!='Region Nordjylland'or r['Omr_navn']not in keep:continue
  poly=sh.from_wkb(g[i]);v=sh.transform(poly,tr,interleaved=False)
  out.append(dict(fid=j,uid=r['Objekt_id'],version=r['Version_id'],name=r['Omr_navn'],kind=r['Omr_tnavn'],product=r['Raastof_tnavn'],area_ha=round(poly.area/10000,3),bbox=' '.join(str(round(x,6))for x in v.bounds),plan=outline(v,[],{})))
 print('Regional zones',[(v['fid'],v['name'])for v in out])
 save('zones',out)
 fac=[]
 places={
  'DNK0002':('EUR-311','Fur is shared by two operators in the table. The older point has no unique modern assignment.'),
  'DNK0017':('EUR-311','The second operator on Fur prevents a name-only match.'),
  'DNK0003':('EUR-312','Two permits for Imerys on Mors. An island label cannot select one of them.'),
  'DNK0016':('','The chapter names Nordsalling. An island reference is insufficient.'),
  'DNK0005':('','A planning area named Aggersund does not locate a particular working.'),
  'DNK0006':('','One named operation, two permits in the 2022 decision. Do not duplicate a pit for each product.')}
 import subprocess
 lines=subprocess.check_output(['pdftotext','-layout',d/'dkyear.pdf','-'],stderr=subprocess.DEVNULL).decode().split('\f')[4].splitlines()
 for t in table('Yearbook'):
  if t['country']!='Denmark':continue
  site,note=places[t['facility']]
  line={4537:10,4538:12,4540:13,4541:17,4543:21,4544:24,4546:28,4547:34}[int(t['record'])]
  assert 'Quarry'in lines[line-1]and t['name'].split()[-1 if 'Island'not in t['name']else -2]in lines[line-1]
  fac.append(dict(**{h:t[h]for h in ('entry','facility','name','operator','place','commodity','form','status','record','source')},page=5,line=line,lead=site,limit=note))
 save('facilities',fac)
 licenses=[
 ('DNK0003','2018-014697','Skarrehage','Imerys','5c, 5n · Hesselbjerg by, Sejerslev','moler1.pdf',3,37,'24 Apr 2019 – 25 Apr 2029',30000,'4.5 ha project, 2.5 ha extraction. See p. 29 on two planning zones and the September amendment.'),
 ('DNK0003','2018-014697','Skarrehage','Imerys','5c, 5n · Hesselbjerg by, Sejerslev','moler0.pdf',1,7,'30 Sep 2019 amendment','','Same case. The revised drawing distinguishes 2.9 ha for extraction from 2 ha of restoration in the 4.9 ha project.'),
 ('DNK0003','2017-033764','Harhøj','Imerys','5s, 6f, 6ar · Ejerslev by, Ejerslev','moler2.pdf',3,37,'1 Jul 2018 – 1 Jul 2033',60000,'9.8 ha. Annex B distinguishes stripping, extraction and protected land. Harhøj Vest is only an interest area in the planning file.'),
 ('DNK0006','2014-017669 / 2014-018182','Mjels','Dankalk','1m et al. Nøtten By and 1l et al. Mjels By · Ferslev','moler3.pdf',1,0,'9 Dec 2022 amendment','','Two permissions dated 23 Feb 2011 and 5 Jun 2013. One was transferred. See p. 3. No parcel-to-case assignment.')]
 save('decisions',[dict(ref=i,facility=k,case=c,name=n,operator=o,parcel=p,file=f,page=j,map_page=ann or '',date=z,ceiling_m3_y=m,notes=s)for i,(k,c,n,o,p,f,j,ann,z,m,s)in enumerate(licenses,1)])
def azores():
 import shapely as sh,pyproj
 tr=pyproj.Transformer.from_crs(4326,32626,always_xy=True).transform
 source=next(p['geom']for p in raw(1)if p['ID']=='A_pg_881')
 area=sh.transform(source,tr,interleaved=False)
 point=next(p['geom']for p in raw(2)if p['ID_1']==406)
 vertices=sh.get_coordinates(area)
 out=[]
 for i,(y,x)in enumerate([('51.296','52.125'),('51.287','51.265'),('47.570','47.202'),('47.126','47.231')],1):
  lon=-25-float(x)/60;lat=37+float(y)/60
  u,v=tr(lon,lat)
  error,j=min((math.hypot(u-a,v-b),j)for j,(a,b)in enumerate(vertices))
  out.append(dict(corner=i,page=2,map=2,north_deg=37,north_min=y,west_deg=25,west_min=x,lon=round(lon,9),lat=round(lat,9),polygon='A_pg_881',vertex0=j,error_m=round(error,3),point=406,covers=int(source.covers(point)),url='https://jo.azores.gov.pt/api/public/anexo/1405687098?filename=1.pdf#page=2'))
 print('Azores',[(v['vertex0'],v['error_m'],v['covers'])for v in out])
 assert len(set(t['vertex0']for t in out))==4 and all(t['covers']and t['error_m']<1 for t in out)
 save('azores',out)
def margins():
 # For a fixed closed segment, distance varies by at most the movement of
 # a point. Apply triangle inequality to the two withheld points separately.
 trials=defaultdict(list);bands=defaultdict(list);out=[]
 for t in table('Emirates-trials'):trials[t['row']].append(t)
 loc={(r['candidate'],r['med_code']):r for r in table('Overprint-Alaska')}
 for p in table('Emirates-pairs'):
  xs=trials[p['row']];low=min(xs,key=lambda t:float(t['margin']));high=max(xs,key=lambda t:float(t['margin']))
  direction=1 if float(low['margin'])>0 else -1 if float(high['margin'])<0 else 0
  limiting=low if direction>0 else high if direction<0 else None
  budget=abs(float(limiting['margin'])) if limiting else 0
  left,right=[loc.get((p['tag'],p[k+'_code']))for k in ['yes','no']]
  offsets=[float(t['offset_m'])if t and t['offset_m']else None for t in (left,right)]
  remaining=round(budget-sum(offsets),3)if None not in offsets and direction else ''
  r=dict(**{k:p[k]for k in ['row','tag','mineral','rule','yes_code','no_code','first','second','stable','trials','min_m','max_m','always_bracketed']},joint_budget_m=budget,equal_radius_m=round(budget/2,4),limiting_omission=(limiting['omitted']or 'pair only')if limiting else '',
    listed_offset=offsets[0],unlisted_offset=offsets[1],residual_m=remaining)
  for n in (25,100,250,500,1000):
   r['at_'+str(n)]=direction if budget>2*n else 0
  bands[p['tag']].append(r);out.append(r)
 save('stability',out)
 allbands=[]
 for t in table('Emirates-transects'):
  items=bands[t['tag']]
  r={k:t[k]for k in ('tag','mineral','region','test','reading','paper','locator')}
  r['pairs']=len(items)
  for rule in ('original','exact','relaxed'):
   a=[v for v in items if v['rule']==rule]
   assert int(t[rule])==len(a)
   for n in (25,100,250,500,1000):
    r[rule+str(n)]='|'.join(str(sum(v['at_'+str(n)]==i for v in a))for i in (1,-1,0))
  allbands.append(r)
 save('bands',allbands)
 print('Windows',Counter(bool(r['pairs'])for r in allbands))
 for rule in ('original','exact','relaxed'):
  print(rule,[tuple(sum(v['at_'+str(n)]==i for v in out if v['rule']==rule)for i in (1,-1,0))for n in (25,100,250,500,1000)])
 print('Alaska',[(r['row'],r['residual_m'])for r in out if r['residual_m']!=''])
def archive():
 from lxml import html
 out=[]
 for name in ['ned.html','ned2.html']:
  v=next(r for r in table('Belgium-sources')if r['source']==urls()[name])
  def paragraphs(p):
   return [tidy(x.text_content())for x in html.fromstring(p.read_bytes()).xpath('//p')if '7858'in x.text_content()or '1344'in x.text_content()]
  new=paragraphs(d/name)
  assert len(new)==2 and '1955'in new[0]and '1956'in new[1]
  old=Path(v['path'])
  if old.exists():assert sha(old.read_bytes())==v['sha256']and paragraphs(old)==new
  for i,s in enumerate(new):
   out.append(dict(file=name,locator=['7858','1344 and 628'][i],characters=len(s),paragraph_sha256=sha(s.encode()),earlier=v['path'],earlier_file_sha256=v['sha256']))
 assert len(set(t['paragraph_sha256']for t in out))==2
 save('archive',out)
names=('sea.zip hag.xml point.json sarea.json hist09.pdf law12.pdf law13.pdf law.pdf dk.html raastof.zip dkyear.pdf licence.html moler0.pdf moler1.pdf moler2.pdf moler3.pdf central.pdf salt.html t211.jpg t212.jpg ned.html ned2.html'.split()+['p%d.html'%i for i in range(203,217)])
def sources():
 u=urls();out=[]
 for k in names+['quarters.txt']:
  txt=k=='quarters.txt'
  b=transcript()if txt else (d/k).read_bytes()
  role='Numeric transcription from text of pp. 1–5. Hash covers transcription only.'if txt else 'PNG table page returned by publisher'if k.endswith('jpg')else 'Source snapshot'
  out.append(dict(file=(d/k).as_posix(),url=qurl if txt else u[k],sha256=sha(b),bytes=len(b),scope=role))
 save('sources',out)
counts=dict(azores=4,stability=159,bands=54,sites=469,measurements=3651,areas=1369,overlap=912,quarters=800,decrees=255,zones=9,facilities=8,decisions=4,crystals=14,inclusions=28,growth=12,wells=6,archive=4,sources=37)
def build(original=False):
 if original:
  sources();survey();locations();quarters();bounds();land();archive();azores()
 brines();graben();margins()
 m=read('measurements');a=read('areas');q=read('quarters');s=mapped();g=read('decrees')
 assert len(s)==len(set(t['site']for t in s))==389 and len(set(t['country']for t in s))==14
 assert sum(not t['materials']for t in s)==165
 assert all(t['site']=='EMD-'+t['ref']and int(t['positive'])and not t['world']and not t['hold']for t in s)
 assert Counter(t['claim']for t in m)=={'Positive':3416,'Not reported':194,'Explicit zero':41}
 assert [t['id']for t in m if t['web_differences']]in (['A-ES2','A-ES9'],['A-ES9','A-ES2'])
 fix=[t for t in m if t['original']!=t['ref']]
 assert len(fix)==6 and all(t['original']=='357'and t['ref']=='154'and t['area']=='Tranesand'for t in fix)
 assert sum(int(t['extracted_m3'])for t in fix)==29717
 assert {t['id']for t in m if t['ref']=='357'}=={'A-PT1','A-PT154','A-PT155'}
 assert {r['id']for r in a if '154'in r['inside'].split('|')}=={'A_pg_231','A_pg_793'}
 assert len([t for t in g if t['code']=='542-EA'and t['inside']=='154'and t['tranesand_margin_m']=='252.2'])==3
 assert sum(bool(t['agreement'])for t in g)==84 and sum(bool(t['best'])for t in g)==207
 assert len({r['ref']for r in read('overlap')})==347
 assert Counter(t['verdict']for t in q)=={'Equal volume':326,'Volume differs':32,'Mixed references':1,'No exact code and year':441}
 assert sum(bool(t['counterpart'])for t in q)==9
 assert all(int(t['removed_m3'])==sum(int(t[h])for h in qfields[::2])and int(t['of_which_fill_m3'])==sum(int(t[h])for h in qfields[1::2])for t in q)
 assert {t['year']for t in q if t['ids']in {r['id']for r in fix}and t['difference']=='0'}=={'2013','2014','2015','2018'}
 assert sha(transcript())==read('sources')[-1]['sha256']
 assert sum(int(t['n'])for t in read('crystals'))==28
 assert all(int(t['Th_derived_C'])+int(t['delta_C'])==int(t['Tt_C'])for t in read('inclusions'))
 model=next(t for t in table('salinity-audit')if t['scenario']=='tn457_barite_pulses')
 assert (model['temperature_C'],model['engine_per_mille'])==('120','4.5')
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')},model={k:model[k]for k in ('scenario','field_source','revision','temperature_C','engine_per_mille')},meta=meta)
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k=='sources':continue
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Scarp.json',b)
 print('Marine areas, salt and cements',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Scarp*')if p.suffix in ('.csv','.json')}==manifest['scarp_audits']
 from study_pack import verify_register
 verify_register(root,'Scarp')
 assert {k for k in rows if k.startswith('EMD-')}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and (r[4]or '')==t['materials'].split('|')[0],(k,r[3:5])
  assert data['regional'][k]['source']=='EMD'
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

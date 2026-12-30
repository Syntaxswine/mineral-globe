"""Classical workings, the two Lavrion tests, and fluid stages at Thorikos."""
from pathlib import Path
import csv,io,sys,math,json,zipfile,re
from collections import defaultdict,Counter
from yukon import sha,blob,table
root=Path('../..')
d=Path('attica97')
def read(k):return table('Attica-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Attica-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def digest(t):
 return sha(json.dumps(t,ensure_ascii=False,separators=(',',':'),default=str).encode())
def urls():
 if '--write'in sys.argv:return json.loads((d/'urls.json').read_bytes())
 return {Path(r['file']).name:r['url'] for r in read('sources')}
def plfile(z,k):
 return csv.DictReader(io.TextIOWrapper(z.open('data/gis/'+k+'.csv'),encoding='utf-8-sig'))
def clean(s):return ' '.join(s.split())

# Positive material calls from the title or short description only.
materials={
 'Sandstone':'993452096 148139 324453576','Iron':'707678907 612316 183817913 307289',
 'Copper':'707564 746825 109303 167907 106515918 454513 302648169',
 'Limestone':'763166251 177618 167688 148033 148014 148076 148021 148173 215815905 246496',
 'Marble':'612319 612328 163292061 318615 256163 599791 599782 599508 504349 570462',
 'Granite':'12364847 473387 550652','Travertine':'426605 200179583',
 'Tuff':'910112285 426593 423032 422942 422978 422891 54771560',
 'Alabaster':'837133566','Porphyry':'766391','Gold':'82301 209138 281718504 236536',
 'Lead':'82299','Silver':'503211161','Sulfur':'423075','Flint':'567638603',
 'Copper | Gold':'409810773','Lead | Silver':'403189','Copper | Lead | Silver':'265845',
 'Silver | Lead | Copper | Mercury':'265792'}
skip={
 '707460':'Smelting description. No demonstrated extraction point.',
 '746584647':'Archaeological pit. Extraction uncertain.',
 '52893085':'Processing area. Do not infer an extraction point.',
 '766624229':'Salt springs and baths. Extraction location uncertain.'}
def antiquity():
 import shapely as sh,yearbook
 z=zipfile.ZipFile(d/'ply.zip')
 types=defaultdict(list)
 for t in plfile(z,'places_place_types'):types[t['place_id']].append(t['place_type'])
 K={'mine-2','mine','pit','quarry','salt-pan-salina'}
 sel={k for k,v in types.items()if K.intersection(v)}
 places={t['id']:(i,t) for i,t in enumerate(plfile(z,'places'),2) if t['id']in sel}
 assert set(places)==sel
 def geo(t):return tuple(float(t['representative_'+k])for k in ('longitude','latitude'))
 xy={k:geo(t)for k,(_,t)in places.items()if t['representative_longitude']}
 world={t['code']:t for t in table('country-coverage')}
 _,ch,review=yearbook.spatial([[*xy[k],places[k][1]['title'],'','','','',k]for k in xy],world.values())
 units={r['id']:r['units'] for r in review}
 loc=defaultdict(list);points=[]
 for f in ('location_points','location_linestrings','location_polygons'):
  for i,r in enumerate(plfile(z,f),2):
   k=r['place_id']
   if k not in sel:continue
   shape=sh.from_wkt(r['geometry_wkt'])
   x,y=(shape.x,shape.y) if shape.geom_type=='Point' else ('','')
   t=dict(place=k,id=r['id'],file=f,row=i,lon=x,lat=y,precision=r['location_precision'],certainty=r['association_certainty'],radius=r['accuracy_radius'],
     after=r['year_after_which'],before=r['year_before_which'],remains=r['archaeological_remains'],ref=r['provenance'],url=r['uri'],accuracy=r['accuracy_assessment_uri'],record_sha256=digest(r))
   loc[k].append(t);points.append(t)
 out=[];mats={k:m for m,v in materials.items()for k in v.split()}
 assert mats.keys()<=sel
 for k,(i,r)in places.items():
  kind=types[k];title=r['title'];a=loc[k];t=a[0]if len(a)==1 else {}
  x,y=xy.get(k,('',''))
  code=ch.get(k,'')
  country=world[code]['source_label'] if code else ''
  material=mats.get(k,'')
  if title=='Mine of Laureion':
   assert r['description'].rstrip('.')=='An Athenian lead or silver mine'
   material='Lead or silver'
  for mineral in material.lower().split(' | '):assert mineral in (title+' '+r['description']).lower(),(k,mineral)
  reason=skip.get(k,'')
  if not reason:
   if 'salt-pan-salina'in kind:reason='Salt pan or associated settlement. Separate extraction class.'
   elif x=='':reason='No representative coordinate'
   elif r['location_precision']!='precise':reason='Rough location only'
   elif not a:reason='No component geometry in the three location files'
   elif len(a)>1:reason='Multiple locations. Representative point may be a composite.'
   elif t['certainty']!='certain':reason='Less certain association'
   elif t['file']=='location_points'and max(abs(x-t['lon']),abs(y-t['lat']))>.000002:reason='Component differs from representative position'
   elif not country:reason='Coast or unresolved reporting unit'
  level='Mine and quarry'if 'quarry'in kind and 'mine-2'in kind else 'Quarry'if 'quarry'in kind else 'Mine'if 'mine-2'in kind else 'Mine or quarry'if 'mine'in kind else 'Other'
  name=title if title!='Untitled'else (r['description'].split('cited: ')[-1] if 'cited: 'in r['description']else 'Unnamed '+level.lower()+' · '+k)
  out.append(dict(id=k,site=''if reason else 'PLY-'+k,row=i,name=name,title=title,kind=level,types=' | '.join(kind),description=clean(r['description']),
    material=material,code=code,country=country,unit=units.get(k,''),lon=x,lat=y,precision=r['location_precision'],components=len(a),radius=t.get('radius',''),
    hold=reason,provenance=r['provenance'],url=r['uri'],record_sha256=digest(r)))
 print('Pleiades',len(out),len(points),Counter(t['hold']for t in out),flush=True)
 a=[t for t in out if t['site']]
 print('Map',len(a),len(set(t['code']for t in a)),sum(not t['material']for t in a),Counter(t['code']for t in a))
 save('places',out);save('locations',points)

def agrileza():
 from lxml import html
 a=clean(html.fromstring((d/'agr.html').read_bytes()).text_content())
 s=re.search(r'Agrileza quarry, Marble.+?Latitude: ([\d.]+) Longitude: ([\d.]+) Confidence: High \((\d+)\) Place ID: (377240QAgr) .{0,100}?Country: Greece',a)
 assert s
 return dict(id=s[4],site='TPX-377240',row='',name='Agrileza quarry',title='Agrileza quarry',kind='Quarry',types='Marble quarry',
  description='Agrileza valley. The catalogue describes traces of block extraction.',material='Marble',code='GR',country='Greece',unit='East Attica',
  lon=s[2],lat=s[1],precision='High · '+s[3],components=0,radius='',hold='',provenance='ToposText',url=urls()['agr.html'],record_sha256=sha(s[0].encode()))
def sites():return [t for t in read('places') if t['site']]+read('valley')
def register(put,links):
 u=urls()
 for t in sites():
  gr=t['site'].startswith('TPX')
  f='agr.html'if gr else 'ply.zip'
  path='attica97/'+f;links[path]=u[f]
  radius=t['radius']
  if gr:
   note='ToposText field description. Confidence refers to the place. No surveyed footprint.'
   ref='ToposText '+t['id']+' · Agrileza valley'
  else:
   note='Pleiades contributors · CC BY 3.0. Ancient place reference. Modern country inferred from the map point. '
   if radius:note+='Published component accuracy radius '+radius+' m. '
   if t['material']=='Lead or silver':note+='Material alternatives unresolved. '
   note+='Association does not date a working or establish a portal position.'
   ref='Pleiades '+t['id']+' · places.csv row '+t['row']+' · '+t['provenance']
  put(t['site'],t['site'][:3],float(t['lon']),float(t['lat']),t['country'],t['unit'],t['name'],'Historical reference',
   t['material'],'',t['kind'],t['url'],t['material'],position=note,file=path,locator=ref)

def sources():
 u=urls()
 fs='ply.zip ply.html credits.html license.html agr.html mines.xlsx mines.html russell.pdf quarries.html explore.pdf sc.pdf pl.pdf handbook.pdf stal.pdf equation.html esm1.docx esm2.7z'.split()
 values=[]
 for k in fs:
  b=(d/k).read_bytes()
  assert b'Making sure you\'re not a bot' not in b and (not k.endswith('.pdf')or b.startswith(b'%PDF-'))
  values.append(dict(file='attica97/'+k,url=u[k],sha256=sha(b),bytes=len(b)))
 save('sources',values)
def rus():
 import pdfplumber
 out=[]
 with pdfplumber.open(d/'russell.pdf',pages=list(range(3,63)))as p:
  for page in p.pages:
   tables=page.find_tables()
   for j,t in enumerate(tables):
    r=t.extract()
    for i,a in enumerate(r):
     if i==0 and 'Latitude'in a:continue
     fields=[clean(f)for f in a if f and f.strip()]
     out.append((page.page_number,j+1,i+1,round(t.rows[i].bbox[1],2),fields))
 return out

# Both Oxford tables are read from the authors' files. Publish the comparison,
# not a second edition of either gazetteer.
def oxford():
 import openpyxl
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 book=openpyxl.load_workbook(d/'mines.xlsx',read_only=True,data_only=True)
 h,*rows=book.worksheets[0].values
 assert len(rows)==1399
 refs=[]
 for j,c in enumerate(rows,2):
  t=dict(zip(h,c))
  assert (t['latitude']is None)==(t['longitude']is None)
  refs.append((dict(key='M'+str(t['mineID']),page='Sheet 1',row=j,top='',record_sha256=digest(c)),t['longitude'],t['latitude'],t['site'],t['country'],t['coordinateAccuracy']))
 book.close()
 qa=rus()
 assert len(qa)==792
 for page,tab,i,y,f in qa:
  assert tab==1 and len(f)==8
  refs.append((dict(key=f'Q{page}-{i}',page=str(page),row=i,top=y,record_sha256=digest(f)),float(f[2]),float(f[1]),f[0],f[4],None))
 pp=sites()
 lon=[float(r['lon'])for r in pp];lat=[float(r['lat'])for r in pp]
 counts=Counter((r['key'][0],x,y) for r,x,y,*_ in refs if x is not None)
 out=[];examples=[]
 for r,x,y,name,country,accuracy in refs:
  same=near=within=radii='';n1=n5=ties=0
  if x is not None:
   assert 10<y<63 and -18<x<67
   ds=g.inv([x]*len(pp),[y]*len(pp),lon,lat)[2]
   idx=min(range(len(ds)),key=ds.__getitem__)
   near=pp[idx]['site']
   within=round(ds[idx],2)
   n1=sum(v<=1000 for v in ds);n5=sum(v<=5000 for v in ds)
   same=counts[r['key'][0],x,y]
   ties=sum(abs(ds[idx]-v)<.01 for v in ds)
   if r['key'][0]=='M'and accuracy and pp[idx]['radius']:
    radii='Inside sum' if ds[idx]<=float(accuracy)+float(pp[idx]['radius'])else 'Outside sum'
  out.append(dict(**r,source_xy_uses=same,nearest=near,metres=within,ties_cm=ties,within_1km=n1,within_5km=n5,screen=radii))
  if country=='Greece'and name in ('Agrileza','Thorikos','Laurion','Kantanos'):
   for p in pp:
    if p['id'] in ('503211161','377240QAgr'):
     examples.append(dict(key=r['key'],label=name,lat=y,lon=x,site=p['site'],metres=round(g.inv(x,y,float(p['lon']),float(p['lat']))[2],3)))
 print('Oxford',len(out),len(set(t['key']for t in out)),len(examples),flush=True)
 for kind in ('M','Q'):
  a=[t for t in out if t['key'].startswith(kind)]
  print(kind,len(a),sum(not t['nearest']for t in a),*[sum(bool(t[f])for t in a)for f in ('within_1km','within_5km')],sum((t['source_xy_uses']or 0)>1 for t in a),Counter(t['screen']for t in a),flush=True)
 assert len(set(t['key']for t in out))==2191
 save('oxford',out);save('addresses',examples)
def compare():
 from pyproj import Geod
 geo=Geod(ellps='WGS84')
 a=[t for t in table('Overprint-records')if t['candidate']in ('L22','L49')]
 grid=defaultdict(dict)
 for r in a:grid[r['code']][r['candidate']]=r
 pts=[t for t in sites()if t['code']=='GR']
 rows=[];edges=[]
 for k,(key,v) in enumerate(grid.items(),1):
  aa,b=v['L22'],v['L49']
  assert all(aa[h]==b[h]for h in ('longitude','latitude','name','position','original_row'))
  x,y=float(b['longitude']),float(b['latitude'])
  ds=sorted((geo.inv(x,y,float(p['lon']),float(p['lat']))[2],p['site'],p['radius'])for p in pts)
  for m,s,r in ds:
   if m<=15000:edges.append(dict(med=key,site=s,metres=round(m,3),radius=r,inside='unknown'if not r else 'yes'if m<=float(r)else 'no'))
  rows.append(dict(med=key,position=b['position'],source_row=b['original_row'],name=b['name'],lon=x,lat=y,
   ankerite=aa['evidence'],epsomite=b['evidence'],nearest=ds[0][1],metres=round(ds[0][0],2),
   within_1km=sum(m<=1000 for m,_,_ in ds),radii=sum(bool(r)and m<=float(r)for m,_,r in ds)))
 print('MED',Counter((t['ankerite'],t['epsomite'])for t in rows),len(edges),min(t['metres']for t in rows),sum(t['within_1km']for t in rows))
 save('lists',rows);save('distances',edges)

def contrasts():
 """Counterfactual list screen. Condition on the other flag and rank strict lists by Jaccard."""
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 b={t['med']:t for t in read('lists')}
 core={}
 for t in table('Overprint-records'):
  if t['candidate']not in ('L22','L49'):continue
  terms=frozenset(filter(None,t['strict_mapped_list'].split('|')))
  assert not terms.intersection({'epsomite','ankerite'})
  assert core.setdefault(t['code'],terms)==terms
 assert set(core)==set(b)
 def cells(group):
  c=Counter((b[k]['ankerite']=='listed',b[k]['epsomite']=='listed')for k in group)
  return tuple(c[key]for key in [(1,1),(1,0),(0,1),(0,0)])
 assert cells(b)==(8,7,1,22)
 assert cells(k for k in b if not re.search('slag|sulfate|dump',b[k]['name'],re.I))==(5,6,1,10)
 assert cells(k for k,v in core.items() if len(v)>=20)==(5,5,1,2)
 sets=defaultdict(list)
 for k,v in core.items():sets[v].append(k)
 assert {tuple(sorted(v))for v in sets.values()if len(v)>1}=={('10477','10481'),('10476','269588')}
 assert cells(v[0]for v in sets.values())==(7,7,1,21)
 for m,other,n,best in [('epsomite','ankerite',76,('10470','10471')),('ankerite','epsomite',148,('8009','8007'))]:
  pairs=[]
  for x,s in core.items():
   for y,t in core.items():
    if min(len(s),len(t))<2 or b[x][other]!=b[y][other]:continue
    if b[x][m]!='listed'or b[y][m]!='unlisted':continue
    dist=g.inv(*[float(b[k][j])for k in (x,y)for j in ('lon','lat')])[2]
    pairs.append((len(s&t)/len(s|t),x,y,len(s&t),len(s|t),round(dist,2)))
  result=max(pairs)
  assert len(pairs)==n and result[1:3]==best and result[0]<.70
  print(m,'conditional contrasts',n,'closest by composition',result)
  x,y=best
  print('Additional terms on each side',sorted(core[x]-core[y]),sorted(core[y]-core[x]))

def gridcheck():
 import pdfplumber
 from pyproj import Geod,Transformer
 geo=Geod(ellps='WGS84')
 fixed=lambda a:a[0]+(a[1]*60+a[2])/3600
 out=[];labels=[];tests=[]
 locs=[]
 for name,lat,lon in [('Thorikos',(37,44,16.40),(24,3,16.55)),('Megala Pefka',(37,42,3.51),(24,0,34.25)),('Spitharopoussi',(37,40,51.61),(24,0,29.32))]:
  x=fixed(lon);y=fixed(lat)
  byname={}
  for t in read('lists'):
   byname[t['med']]=geo.inv(x,y,float(t['lon']),float(t['lat']))[2]
  med=min(byname,key=byname.get)
  locs.append(dict(name=name,dms=' '.join(map(str,lat))+' N / '+' '.join(map(str,lon))+' E',lat=y,lon=x,med=med,metres=round(byname[med],2),page=194))
 save('photos',locs)
 with pdfplumber.open(d/'explore.pdf',pages=[8,9,19])as pdf:
  idx={p.page_number:p for p in pdf.pages}
  def center(t):return ((t['x0']+t['x1'])/2,(t['top']+t['bottom'])/2)
  def x(k,i):return idx[k].lines[i-1]['x0']
  left=idx[19].rects[0]
  west=24+176.35/3600;north=37+2687.98/3600
  for j in [5560,5566,5569,5572,5575,5579]:
   t=idx[19].curves[j-1]
   assert t['non_stroking_color']==(0,1,1,0) and len(t['pts'])==28
   u,v=center(t)
   lon=west+(u-left['x0'])*44.27/3600/left['width']
   lat=north-(v-left['top'])*39.64/3600/left['height']
   labels.append(dict(id=j,u=round(u,4),v=round(v,4),lon=lon,lat=lat))
  # Section 5 uses a geographic frame. These six unnumbered symbols are NOT control points.
  save('symbols',labels)
  for key,k,j in [('M1',8,748),('M2',8,743),('M6',9,1272),('M4',9,1275),('M5',9,1278),('S1',8,72),('S2',9,63),('S3',9,66),('S4',9,61)]:
   if key.startswith('M'):
    glyph=idx[k].curves[j-1]
    assert round(glyph['width'],1)==6.8 and len(glyph['pts'])==20
    u,v=center(glyph);method='Curve centre'
   else:
    glyph=idx[k].chars[j-1];assert glyph['text']=='»'
    u=center(glyph)[0];v=glyph['top']+13.2;method='Shaft glyph · top + 13.2 pt'
   first,base=(440,240000)if k==8 else(624,240500)
   low,mid,high=[idx[k].lines[first+l-1]['top'] for l in (6,8,10)]
   assert abs(mid-(low+high)/2)<.001
   e=base+250*(u-x(k,first))/(x(k,first+3)-x(k,first))
   n=4181250-500*(v-high)/(low-high)
   out.append(dict(id=key,page=k,object=j,method=method,u=round(u,4),v=round(v,4),east=round(e,3),north=round(n,3)))
   for code,meaning in [(2100,'Printed'),(32635,'Campaign grid candidate'),(23035,'Datum sensitivity')]:
    tr=Transformer.from_crs(code,4326,always_xy=True)
    lon,lat=tr.transform(e,n)
    dist=lambda p:geo.inv(lon,lat,float(p['lon']),float(p['lat']))[2]
    sym=min(labels,key=dist)
    gps=next(p for p in read('places')if p['id']=='503211161')
    tests.append(dict(id=key,epsg=code,basis=meaning,lon=lon,lat=lat,photo_m=round(dist(locs[0]),2),
      gps_m=round(dist(gps),2),symbol=sym['id'],symbol_m=round(dist(sym),2)))
 save('plan',out);save('grids',tests)
 print('Figure 65',[(p['med'],p['metres'])for p in locs])
 print('Mine 6',[(p['epsg'],p['photo_m'],p['symbol_m'])for p in tests if p['id']=='M6'])

# Manual readings of scanned tables, page index includes cover. Pixel coordinates
# refer to the original embedded 1240 x 1754 image, not the browser display.
def thermal():
 out=[]
 fields=['Vapour vol% at 25 C','First melting C','Hydrohalite melting C','Ice melting C','Homogenisation C','NaCl equivalent wt%']
 types=['Spitaropoussi fluorite','Megala Pefka fluorite','Thorikos fluorite','Thorikos geode core','Thorikos geode rim']
 def group(token):
  if token=='-':return ('','','','','No measurement')
  s=token.split()
  if len(s)==4:return (*s,'Range and mean')
  if len(s)==3:return (s[0],s[1],'',s[2],'No printed mean')
  assert len(s)==2
  return (s[0],s[0],'',s[1],'Single printed value with count')
 for table_id,rows in [(9,[
 '6 20 13 40|-49 -30 -37 39|-24.5 -22.0 -23.5 17|-13.2 -11.7 -12.4 43|153 207 166 45|15.7 17.1 16.3 43',
 '6 24 16 35|-55 -44 -51 30|-36.6 -23.8 -28.6 35|-16.5 -6.6 -10.3 33|105 182 149 33|10.0 19.8 14.1 33',
 '4 13 9 34|-|-34.0 -22.0 -27.1 20|-4.6 -0.9 -3.2 21|111 144 124 35|1.6 7.3 5.3 21',
 '-|-|-|-|115 132 126 10|8.4 11.6 10.1 6',
 '-|-|-|-|92 137 113 23|0.0 6.4 2.6 25']),
 (10,[
 '98.8 100.0 99.5 17|0.0 1.0 0.4 17|0.0 17|0.0 0.7 0.3 17',
 '94.8 99.9 98.9 10|0.0 0.5 0.0 10|0.0 4.3 0.9 10|0.0 0.7 0.2 10',
 '90.6 100 97.2 27|0.0 1.3 0.4 27|0.0 4.0 0.8 27|0.0 4.8 1.6 27',
 '0.0 100 26|0.0 26|0.0 26|0.0 26'])]:
  a=table_id==9
  labels=fields if a else ['CO2','CH4','N2','H2']
  for i,t in enumerate(rows):
   for j,v in enumerate(t.split('|')):
    low,high,mean,count,note=group(v)
    x=([236,366,492,621,760,896]if a else[347,429,506,590])[j]
    y=([660,735,811,884,959]if a else[687,751,812,874])[i]
    name=types[i]if a or i!=3 else 'Thorikos geode pooled'
    method=('Raman salinity'if a and i>=3 and j==5 else 'Microthermometry / petrography' if a else 'Raman · non-aqueous phase mol%')
    if not a and i==3:note+='. No stage split. CO2 range refers to the non-water fraction only.'
    out.append(dict(id=len(out)+1,page=204 if a else 206,table=table_id,line=i+1,field=labels[j],name=name,method=method,low=low,high=high,mean=mean,n=count,x=x,y=y,note=note))
 save('populations',out)
 # Table 11. Preserve the two halves of the printed table and slash positions.
 isotopes=[]
 def row(name,side,start,values):
  for i,t in enumerate(values.split('|'),start):
   fields=t.split()
   def cell(j):return fields[j]if j<len(fields)and fields[j]!='/'else ''
   isotopes.append(dict(id=len(isotopes)+1,page=206,table=11,side=side,line=i,name=name,dD=cell(0),d18O_fluid=cell(1)if side=='left'else '',
    d18O_solid=cell(1)if side=='right'else '',d18O_model=cell(2),temperature=cell(3),calibration=cell(4),reading=t))
 row('Spitharopoussi fluorite','left',1,'-61.0 /|-58.6 /|-57.6 -10.4|-57.6 -10.2')
 row('Megala Pefka fluorite','left',5,'-55.2 /|-60.2 /|-73.0 -9.5|/ -6.7')
 row('Thorikos119 fluorite','left',9,'-75.1 /|-52.6 /|-72.6 /|-58.6 -9.6|-58.6 -9.5')
 row('ThorikosTopo7 fluorite','left',14,'-71.8 /|-82.1 /|-71.5 /')
 row('Plaka quartz','right',1,'-63.6 / / / /|/ 10.6 3.6 300 Zheng1993|/ 10.6 7.6 500 Zheng1993|/ 11.0 4.0 300 Zheng1993|/ 11.0 8.0 500 Zheng1993')
 row('Thorikos geode rim','right',6,'-46.5 / / / /|-49.9 / / / /|/ 17.4 -1.9 90 Zheng1999|/ 17.4 3.5 140 Zheng1999|/ / -0.9 90 Horita2014|/ / 4.0 140 Horita2014')
 row('Thorikos geode core','right',12,'-56.0 / / / /|-56.3 / / / /|/ 12.8 -4.1 110 Zheng1999|/ 12.8 -1.1 140 Zheng1999|/ / -3.3 110 Horita2014|/ / -0.6 140 Horita2014')
 save('isotopes',isotopes)
 leach=[]
 for i,(name,s,unit)in enumerate([
 ('Plaka quartz','5989 5989 1184 1400 35 35','Approximate comparison in text. One Cl value.'),
 ('Spitharopoussi fluorite','2687 2926 125 144 15.7 17.1','Table 9 uses Spitaropoussi.'),
 ('Megala Pefka fluorite','1711 3388 135 159 10.0 19.8','Upper ratio exceeds the 144 prose limit on PDF 210.'),
 ('Thorikos119 fluorite','274 2138 108 131 1.6 7.3','Compare with pooled fluorite only.'),
 ('ThorikosTopo7 fluorite','274 2138 102 110 1.6 7.3','Same Cl endpoints as 119. Pool uncertain.'),
 ('Thorikos geode calcite','0 1985 162 188 0 11.6','No core/rim split for Cl/Br. Zero is a printed endpoint.')],1):
  lo,hi,r1,r2,a,b=s.split()
  leach.append(dict(line=i,name=name,page=209,table=13,cl_min=lo,cl_max=hi,molar_min=r1,molar_max=r2,
   reference_min=a,reference_max=b,note=unit))
 save('leach',leach)

def plaka():
 import subprocess,docx,openpyxl
 from pyproj import Geod
 def workbook(path):
  b=subprocess.check_output(['tar','-xOf',d/'esm2.7z',path])
  return openpyxl.load_workbook(io.BytesIO(b),data_only=True,read_only=True)
 def header(row):return [str(c.value).strip()for c in row]
 def coord(t):
  deg,minute=re.findall(r'[\d.]+',t)
  return round(float(deg)+float(minute)/60,8)
 def info(n):return [[c.text.strip()for c in r.cells]for r in doc.tables[n].rows]
 doc=docx.Document(d/'esm1.docx')
 base=next(t for t in read('lists')if t['med']=='1935')
 geo=Geod(ellps='WGS84')
 samples=[]; epma=[];laser=[];summ=[]
 for i,(s,style,area,y,x,assemblage)in enumerate(info(0)[2:],3):
  k=s.replace('-','_')
  ep=f'EPMA/{k}.xlsx'
  la="LA-ICP-MS/Sphalerite/"+k.replace('PLA_','Pla_')+'.xlsx'
  dist=geo.inv(float(base['lon']),float(base['lat']),coord(x),coord(y))[2]
  samples.append(dict(sample=s,esm1_row=i,area=area,style=style,sulfides=assemblage,lat_text=y,lon_text=x,lat=coord(y),lon=coord(x),
   to_med1935_m=round(dist,2),epma=ep,laser=la))
  w=workbook(ep)
  def epcols(sheet):
   h,*rows=list(w[sheet].rows);h=header(h)
   out={}
   for j,r in enumerate(rows,2):
    if not r[1].value:continue
    line=r[h.index('LINE')].value
    fe=r[h.index('Fe WT%')]
    assert line and line not in out
    out[line]=(r[1].value,fe.coordinate,fe.value)
   return out
  raw=epcols('Raw');pr=epcols('Processed')
  assert pr.keys()<=raw.keys()
  for line,(g,cell,val)in raw.items():
   gen,addr,v=pr.get(line,(g,'',''))
   assert gen==g and g in ('Sph I','Sph II')
   epma.append(dict(sample=s,line=line,generation=g[4:],raw_cell=cell,raw_wt=val,processed_cell=addr,fe_wt=v,
    state='omitted'if not addr else 'changed'if val!=v else 'same'))
  w=workbook(la)
  tabs=[list(w[t].rows) for t in ('Concentrations','Uncertainties (2SE)','Detection limits')]
  h=header(tabs[0][2]);ig=h.index('Mineral generation')
  assert all(header(t[2])[j].startswith('Fe_µg/g_m57')for t,j in zip(tabs,[4,3,3]))
  for r in tabs[0][3:]:
   g=r[ig].value
   if not g:continue
   name=r[0].value
   assert g in ('I','II','I/II')
   a,b=[next(row[3]for row in tab[3:]if row[0].value==name) for tab in tabs[1:]]
   fe=r[4]
   color=fe.fill.fgColor.value
   assert color in ('00000000','FFFFFF00',0),color
   state='mixed' if g=='I/II' else 'yellow' if color=='FFFFFF00' else 'censored'if fe.value<=0 else 'include'
   laser.append(dict(sample=s,source=name,generation=g,size_um=r[h.index('Spot size (µm)')].value,cell=fe.coordinate,fe_ug_g=fe.value,
    se2_cell=a.coordinate,se2_ug_g=a.value,dl_cell=b.coordinate,dl_ug_g=b.value,fill=color,state=state))
 k=None
 for i,(s,g,n,fe,*rest)in enumerate(info(4)[1:],2):
  k=s or k
  summ.append(dict(sample=k,generation=g,esm15_row=i,n=n,fe_wt=fe))
 save('samples',samples);save('epma',epma);save('laser',laser);save('summary',summ)
 print('EPMA',Counter(t['state'] for t in epma),'LA',Counter(t['state'] for t in laser))

def iron():
 from statistics import mean
 ep=read('epma');la=read('laser')
 rows=[];gaps=[]
 for s in read('summary'):
  k,g=s['sample'],s['generation']
  for method,points,col,scale in [('EPMA',ep,'fe_wt',1),('LA-ICP-MS',la,'fe_ug_g',10000)]:
   group=[t for t in points if (t['sample'],t['generation'])==(k,g)]
   v=[float(t[col])/scale for t in group if t['state']in ('include','same','changed')]
   lo=[(sum(v)-x)/(len(v)-1)for x in v]if len(v)>1 else []
   probe=method=='EPMA'
   if probe:
    digits=len(s['fe_wt'].split('.')[1])
    assert abs(mean(v)-float(s['fe_wt']))<.5*10**-digits,(k,g,mean(v))
   rows.append(dict(sample=k,method=method,generation=g,n=len(v),excluded=len(group)-len(v),low=min(v),high=max(v),
    mean=round(mean(v),6),drop_low=round(min(lo),6)if lo else '',drop_high=round(max(lo),6)if lo else '',
    esm15_row=s['esm15_row']if probe else '',reported_n=s['n'] if probe else '',reported_mean=s['fe_wt']if probe else ''))
   if g=='II':
    before=next((t for t in rows if t['sample']==k and t['method']==method and t['generation']=='I'),None)
    if before:
     gaps.append(dict(sample=k,method=method,n_I=before['n'],n_II=len(v),mean_I=before['mean'],mean_II=rows[-1]['mean'],
      gap_wt=round(before['low']-max(v),6),change_wt=round(mean(v)-before['mean'],6),
      drop_both_min_decline=round(before['drop_low']-max(lo),6)if lo else ''))
 save('iron',rows);save('gaps',gaps)

def crosscheck():
 from statistics import geometric_mean
 checks=[]
 def add(k,lo,hi,w1,w2,src,tgt,tol):
  for side,n,r in [('low',lo,w1),('high',hi,w2)]:
   checks.append(dict(id=len(checks)+1,name=k,side=side,source=src,target=tgt,calculated=round(n,6),
    printed=r,margin=tol,verdict='agrees'if abs(n-float(r))<=tol else 'conflict'))
 a=read('populations')
 def ice(t):
  x=abs(float(t))
  return 1.78*x-.0442*x*x+.000557*x**3
 for i in [3,9,15]:
  t=a[i];s=a[i+2]
  add(t['name'],ice(t['high']),ice(t['low']),s['low'],s['high'],'T9 · ice '+t['id'],'T9 · salinity '+s['id'],.05)
 for r in read('leach'):
  add(r['name'],float(r['cl_min'])*.005844,float(r['cl_max'])*.005844,r['reference_min'],r['reference_max'],
   'T13 · Cl '+r['line'],'Salinity envelope'if r['line']!='1'else 'Text estimate',.052922)
 save('tests',checks)
 out=[]
 for t,r in zip(read('iron')[1::2],['20 5.3','2 0.50','19 10.4','20 10.1','10 10.5','12 1.1','27 5.5','9 0.83','21 1.1']):
  s,g=t['sample'],t['generation']
  n,fe=r.split()
  v=[float(x['fe_ug_g'])/1e4 for x in read('laser')if x['sample']==s and x['generation']==g and x['state']=='include']
  m=geometric_mean(v)
  assert len(v)+int(t['excluded'])==int(n) and abs(m-float(fe))<.5*10**-len(fe.split('.')[1]),(s,g,m)
  out.append(dict(sample=s,generation=g,n_total=n,n_fe=len(v),reported_geomean=fe,calculated=round(m,6)))
 save('published',out)
def growth():
 out=[]
 def row(src,page,loc,site,method,observation,limit):
  out.append(dict(id=len(out)+1,file=src+'.pdf',page=page,locator=loc,site=site,method=method,observation=observation,limit=limit))
 row('sc',194,'Fig. 65a–b','Thorikos','Outcrop','Purple fluorite follows green. Brown calcite covers fluorite.','Local barite. No unique mine number or sample code in the photo.')
 row('sc',194,'Fig. 65c','Megala Pefka','Outcrop','Fluorite cements a breccia with carbonate and schist fragments.','Clasts predate cement. No age of breakage.')
 row('sc',194,'Fig. 65d','Spitharopoussi','Outcrop','A vein cuts schist.','Cleavage alignment alone does not order the sulfides.')
 row('sc',195,'Fig. 66d–f and PDF 196','Lavrion','Petrography','A quartz and calcite cement encloses fluorite.','No order assigned between the cement minerals.')
 row('sc',197,'Fig. 67 and PDF 196','Lavrion','Rim maps','Ag and Cu enrichment and S loss at an altered galena margin.','No temporal tie to the calcite geode.')
 row('sc',198,'Fig. 68','Lavrion','Author sequence','A supergene interval follows hydrothermal mineralization.','The dashed late fluorite assignment remains uncertain.')
 row('sc',202,'Solids in fluorite','Lavrion','Inclusion petrography','The author lists ankerite among accidental solids in fluorite.','No unique cavity, relative age or epsomite contact.')
 row('sc',203,'Fig. 72f–h and Table 9','Thorikos','Growth bands','Primary inclusions follow calcite growth zones above fluorite. Core precedes rim.','Population summaries only. No pairing between temperature and salinity.')
 row('pl',7,'Fig. 3A','FL8015','Reflected light','A siderite-rich vein carrying sphalerite II cuts host with sphalerite I and chalcopyrite I.','A local crosscut. Siderite is a separate carbonate identification.')
 row('pl',7,'Fig. 3B–C','FL8012','Reflected light','Pyrite replaces pyrrhotite I. Later siderite overgrows the replacement. Late sulfides also fill and replace.','Partial replacement of pyrrhotite II is a separate texture.')
 row('pl',7,'Fig. 3D','38','Backscattered electrons','Star-shaped sphalerite exsolutions in chalcopyrite I record unmixing.','This texture alone cannot date a second fluid pulse.')
 row('pl',7,'Fig. 3E','FL8012','Backscattered electrons','Sphalerite II overgrows I.','Circular pits in the image are laser ablation spots.')
 row('pl',7,'Fig. 3F','FL8012','Backscattered electrons','Fe-poor sphalerite II veinlets cut Fe-rich I.','The two generations are solid analyses. No salt sequence is demonstrated.')
 save('growth',out)
counts=dict(places=839,locations=846,valley=1,oxford=2191,addresses=10,lists=38,distances=1672,plan=9,grids=27,photos=3,
 symbols=6,populations=46,isotopes=33,leach=6,samples=6,epma=103,laser=141,summary=9,iron=18,gaps=6,published=9,tests=18,growth=13,sources=17)
def build(original=False):
 if original:
  sources();antiquity();save('valley',[agrileza()]);oxford()
 compare()
 if original:gridcheck();thermal();plaka()
 growth();iron();crosscheck();contrasts()
 payload={}
 for k,n in counts.items():
  a=read(k);fields=list(a[0])
  assert len(a)==n,(k,n,len(a))
  if k in ('sources','locations','distances','summary','oxford'):continue
  if k=='places':fields=[f for f in fields if f not in ('provenance','record_sha256','title','unit')]
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 a=sites()
 assert len(a)==664 and len({t['code']for t in a})==28 and sum(not t['material']for t in a)==585
 assert sum(t['code']=='GR'for t in a)==83
 assert sum(t['ankerite']==t['epsomite']=='listed'for t in read('lists'))==8
 assert [t['med']for t in read('lists')if t['ankerite']=='unlisted'and t['epsomite']=='listed']==['10472']
 assert [(t['id'],t['epsg'])for t in read('grids')if float(t['photo_m'])<10]==[('M6','32635')]
 assert [t['id']for t in read('tests')if t['verdict']=='conflict']==['14','16']
 assert all(float(r['gap_wt'])>0 for r in read('gaps'))
 assert [t['esm15_row'] for t in read('iron')if t['reported_n'] and t['n']!=t['reported_n']]==['6']
 assert len([t for t in read('epma')if t['state']=='changed'])==1
 assert Counter(t['state']for t in read('laser'))=={'include':132,'yellow':8,'mixed':1}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Attica.json',b)
 print('Historical places and Lavrion',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Attica*')if p.suffix in ('.csv','.json')}==manifest['attica_audits']
 from study_pack import verify_register
 verify_register(root,'Attica')
 assert {k for k in rows if k.startswith(('PLY-','TPX-'))}=={t['site']for t in sites()}
 for t in sites():
  r=rows[t['site']]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[2:5]==[t['name'],t['country'],t['material']],(t['site'],r[2:5])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

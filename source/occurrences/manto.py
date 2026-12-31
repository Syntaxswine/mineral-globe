"""Mine workings and evidence time in Peru. See Vugg-Manto.md."""
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import json,csv,io,sys,math,re,unicodedata
from yukon import blob,sha,table
from rift import spatial
from tarn import textpages
root=Path('../..')
d=Path('lode118')
def read(k):return table('Manto-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Manto-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return json.loads((d/'urls.json').read_bytes())if (d/'urls.json').exists()else {Path(t['file']).name:t['url']for t in read('sources')}
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def clean(s):return ' '.join(str(s).split())if s is not None else ''
def fingerprint(a):return sha(json.dumps(a,separators=(',',':'),ensure_ascii=False,default=str).encode())
@lru_cache(None)
def norm(t):
 return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFD',clean(t).upper()))

def cells(year,only=()):
 import pdfplumber,bisect
 def breaks(coords):
  seq=[]
  for v in sorted(set(round(n,2)for n in coords)):
   if not seq or v-seq[-1][0]>1:seq.append([v])
   else:seq[-1].append(v)
  return [round((s[0]+s[-1])/2,3)for s in seq]
 def phrase(s):
  seg=[]
  for y in sorted(s):
   chars=sorted(s[y]);t='';end=0
   for x,e,c in chars:
    if x-end>.63:t+=' '
    t+=c;end=e
   seg.append(t)
  return clean(' '.join(seg))
 with pdfplumber.open(d/f'book{year}.pdf')as pdf:
  for i,p in enumerate(pdf.pages,1):
   if only and i not in only:continue
   x=breaks(t['x0']for t in p.edges if t['height']>4 and t['width']<1)
   y=breaks(t['top']for t in p.edges if t['width']>600)
   if year==24 and i in (174,175,176):
    # Last row has a partial bottom rule on these pages. Confirm against the numerical block in layout text.
    last=breaks(t['top']for t in p.edges if t['width']>250 and t['top']>y[-1]+2)
    assert len(last)==1
    y+=last
   slots=defaultdict(lambda:defaultdict(list))
   for ch in p.chars:
    col=bisect.bisect(x,(ch['x0']+ch['x1'])/2)-1
    row=bisect.bisect(y,(ch['top']+ch['bottom'])/2)-1
    if 0<=col<14 and 0<=row<len(y)-1:
     slots[row,col][round(ch['top'],1)].append((ch['x0'],ch['x1'],ch['text']))
   for j in range(len(y)-1):
    s=[phrase(slots[j,c])for c in range(14)]
    if s[1]=='ID':continue
    yield [i,j,y[j],y[j+1],*s]
   p.close()

@lru_cache(None)
def districts():
 import pyogrio.raw as og,shapely as sh
 spec,ids,geom,cols=og.read(d/'dist.geojson',return_fids=True)
 assert len(ids)==1892 and sorted(ids)==sorted(get('distids')['objectIds'])
 assert spec['crs']=='EPSG:4326'
 a=sh.from_wkb(geom);sh.prepare(a)
 assert all(sh.is_valid(a))and set(cols[-2])=={'INEI'}
 data=[dict(zip(spec['fields'],row))for row in zip(*cols)]
 assert len({r['IDDIST']for r in data})==len(a)
 return sh.STRtree(a),a,data

def where(x,y):
 import shapely as sh
 tree,a,data=districts();p=sh.Point(x,y)
 hit=[data[j]for j in tree.query(p)if sh.contains(a[j],p)]
 r=hit[0] if len(hit)==1 else {}
 return dict(hits=len(hit),ubigeo=r.get('IDDIST',''),department=r.get('NOMBDEP',''),province=r.get('NOMBPROV',''),district=r.get('NOMBDIST',''),objectid=r.get('OBJECTID',''))

def check_town(r,t):
 if t['hits']!=1:return 'Unresolved district'
 errors=[k for k in ('department','province','district')if norm(r[k])!=norm(t[k])]
 return 'Check '+', '.join(errors)if errors else ''

def archives(year,seq):
 pgs=textpages(d/f'book{year}.pdf')
 proofs=[re.sub(r'\s+','',s)for s in pgs]
 reg={}
 for number,t in enumerate(seq,1):
  pg,line,top,base,order,k,name,kind,detail,basin,dep,prov,town,e,n,z,datum,rights=t
  assert order==str(number)and k.isdigit() and k not in reg,(year,pg,line,order,k)
  assert z in ('17','18','19')and datum=='WGS84' and e.isdigit() and n.isdigit()
  # A second PDF engine must see the numerical block together on that page.
  direct=e+n+z+datum in proofs[pg-1]
  reg[k]=dict(year=year,page=pg,line=line,top=top,base=base,number=order,ref=k,unit=name,kind=kind,work=detail,basin=basin,
    department=dep,province=prov,district=town,east=e,north=n,zone=int(z),datum=datum,rights=rights,poppler=int(direct),sha256=fingerprint(t))
 print(year,len(reg),Counter(t['poppler']for t in reg.values()))
 return reg

types={'BOCAMINA':'Mine entrance','CHIMENEA':'Raise / chimney','TRINCHERA':'Trench','TAJEO COMUNICADO':'Connected stope','PIQUE':'Shaft','TAJO':'Open cut','MEDIA BARRETA':'Partial adit (media barreta)','RAMPA':'Ramp'}
def pam(old,new):
 from pyproj import Transformer,Geod
 tr={z:Transformer.from_crs(32700+z,4326,always_xy=True)for z in [17,18,19]}
 g=Geod(ellps='WGS84')
 records=[];positions=defaultdict(list)
 for k in sorted(old.keys()|new.keys(),key=int):
  a=old.get(k);b=new.get(k);r=b or a
  values=['unit','kind','work','basin','department','province','district','east','north','zone','datum']
  changes='|'.join(f for f in values if norm(a[f])!=norm(b[f]))if a and b else ''
  era='Both' if a and b else '2025 only' if b else '2024 only'
  x,y=tr[r['zone']].transform(float(r['east']),float(r['north']))
  x,y=round(x,8),round(y,8)
  t=where(x,y)
  issue=check_town(r,t)
  tag=types.get(r['work'],'')
  hold=''
  if not b:hold='Earlier register only'
  elif r['kind']!='LABOR MINERA':hold='Ancillary or waste'
  elif not tag:hold='Unspecified working or platform'
  elif changes and changes not in ('district','basin'):hold='Check editions'
  elif not r['poppler']:hold='Coordinate readback'
  elif issue:hold=issue
  ref='PEL-'+k
  name=r['unit']+' · '+tag+' '+k
  item=dict(key=ref,ref=k,unit=r['unit'],kind=r['kind'],work=r['work'],tag=tag,edition=era,changes=changes,
   page24=a['page']if a else '',row24=a['number']if a else '',page25=b['page']if b else '',row25=b['number']if b else '',
   east=r['east'],north=r['north'],zone=r['zone'],lon=x,lat=y,basin=r['basin'],**t,issue=issue,hold=hold,country='Peru',name=name)
  positions[x,y].append(k)
  records.append(item)
 for t in records:
  nearby=[v for v in positions[t['lon'],t['lat']]if v!=t['ref']]
  t['coincident']='|'.join(nearby)
 spatial(records)
 print('PAM',Counter(t['hold']for t in records),Counter(t['changes']for t in records).most_common(5))
 print('Mapped',Counter(t['tag']for t in records if t['site']))
 save('workings',records)
 save('returns',list(old.values())+list(new.values()))
 return records

def dataset(n):
 k='o'+str(n)
 row=get(k+'ids')
 features=[]
 for j in range(4 if n==25 else 1):
  source=k+('p'+str(j) if n!=5 else '')
  layer=get(source)
  assert layer['spatialReference']['wkid']==4326
  for i,t in enumerate(layer['features'],1):
   features.append((source+'.json',i,t['attributes'][row['objectIdFieldName']],t))
 assert sorted(t[2]for t in features)==sorted(row['objectIds'])
 return features

def shape(t):
 import shapely as sh
 rings=t['geometry']['rings'];parts=[];holes=[]
 for coords in rings:
  ring=sh.LinearRing(coords)
  (holes if ring.is_ccw else parts).append(sh.Polygon(ring))
 area=sh.MultiPolygon([sh.Polygon(p.exterior,[q.exterior for q in holes if p.contains(q)])for p in parts])
 valid=bool(parts)and area.is_valid and sum(len(p.interiors)for p in area.geoms)==len(holes)
 return area if valid else None

def parties(n):
 result={}
 for row in get('co'+str(n))['features']:
  r=row['attributes'];oid=r.get('OBJECTID_1',r.get('OBJECTID'))
  assert oid not in result
  result[oid]=r
 return result

def units():
 import shapely as sh
 import datetime as dt
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 shapes={};records=[]
 labels={'EXPLOTACIÓN':'Exploitation','Paralizado':'Suspended','PARALIZADA':'Suspended','EXPLORACIÓN':'Exploration','CONSTRUCCIÓN':'Construction','En Operación':'Operating','Inoperativo':'Inactive','En cierre progresivo':'Progressive closure','En Estabilización':'Stabilization','Nd':'Unknown'}
 for n in [9,10,7,5]:
  alt={t['id']:t for t in json.loads((d/f'top{n}.geojson').read_bytes())['features']}if n!=5 else {}
  holders=parties(n)if n!=7 else {}
  for file,seq,oid,f in dataset(n):
   a=f['attributes']
   if n!=7:
    assert holders[oid]['NOMBRE']==a['NOMBRE']
    party=holders.pop(oid)['TITULAR']
   else:party=''
   key={9:'PEM',10:'PEN',7:'PEJ',5:'PEU'}[n]+'-'+str(oid)
   stamp=a.get('FECHA_ACTU',a.get('FECHA_DE_A'))
   date=dt.datetime.fromtimestamp(stamp/1000,dt.timezone.utc).date().isoformat()if stamp else ''
   state=a.get('SITUACIÓN',a.get('SITUACI_1',a.get('ESTADO','')))
   label=labels.get(state,'Unreviewed')
   material=a.get('SUSTANCIA','')
   unit=a.get('ID_UNIDAD',a.get('CODIGO',a.get('CODIGO_UNI','')))
   name=a.get('NOMBRE',a.get('NOMBRE_U_1',''))
   pit=a.get('NOMBRE_T_1','')
   place=dict(department=a.get('DEPARTAM_1',a.get('DEPARTAM_2','')),province=a.get('PROVINCI_1',''),district=a.get('DISTRITO_1',''))
   hold=area=x=y=topology=reason=''
   if n==5:
    x,y=(round(f['geometry'][s],8) for s in ('x','y'))
   else:
    poly,topology,reason=test_shape(f,alt.pop(oid))
    if poly is None:hold='Check polygon'
    else:
     area=round(abs(g.geometry_area_perimeter(poly)[0])/10000,5)
     pt=poly.representative_point();x,y=round(pt.x,8),round(pt.y,8)
     if not poly.contains(sh.Point(x,y)):hold='Precision limit'
     else:shapes[key]=poly
   loc=where(x,y)if x!=''else dict(hits=0,ubigeo='',department='',province='',district='',objectid='')
   if not hold:
    if loc['hits']!=1:hold='District unresolved'
    elif n in (9,10):hold=check_town(place,loc)
   if not hold and n==10 and norm(material)!='NOMETALICA':hold='Conflicting layer and material'
   if not hold and n in (9,10)and state not in ('EXPLOTACIÓN','PARALIZADA','Paralizado'):hold='Other stage'
   if not hold and not clean(name):hold='Missing unit'
   records.append(dict(key=key,layer=n,file=file,feature=seq,oid=oid,unit=unit,name=clean(name),pit_id=a.get('CODIGO_TAJ',''),pit=clean(pit),material=material,minerals=a.get('MINERALES_',''),method=a.get('TIPO_DE_MI',''),scale=a.get('ESTRATO_MI',a.get('ESTRATO_1','')),state=state,label=label,date=date,
    named_department=place['department'],named_province=place['province'],named_district=place['district'],**loc,topology=topology,reason=reason,ha=area,lon=x,lat=y,country='Peru',hold=hold,holder_sha256=fingerprint(party)if party else'',feature_sha256=fingerprint(f)))
  assert not holders and not alt
 # Different observation scales can occupy the same site. Test containment independently of operator/ID.
 spatial(records)
 info={r['key']:r for r in records}
 for t in records:
  ref=[r for r in records if r['layer'] in (9,10)and t['layer'] in (5,7)]
  def test(r):
   if t['layer']==5:return norm(r['name'])==norm(t['name'])
   return t['unit'] and r['unit']==t['unit']
  t['reported']='|'.join(r['key']for r in ref if test(r))
  loc=sh.Point(t['lon'],t['lat']) if t['lat']!=''else None
  t['inside']='|'.join(r['key']for r in ref if loc is not None and r['key']in shapes and shapes[r['key']].contains(loc))
  t['joint']='|'.join(sorted((set(t['inside'].split('|'))&set(t['reported'].split('|')))-{''}))
  t['whole']='|'.join(k for k in t['inside'].split('|')if k and t['key']in shapes and shapes[k].covers(shapes[t['key']]))
 print('Units',Counter((r['layer'],r['hold'])for r in records))
 print('joint',Counter((r['layer'],bool(r['reported']),bool(r['inside']),bool(r['joint']))for r in records))
 save('units',records)
 return records

def test_shape(f,alt):
 import shapely as sh
 from shapely.geometry import shape as geometry
 a=shape(f)
 b=geometry(alt['geometry'])
 def vertices(c):return set((round(x,8),round(y,8))for x,y in c)
 src=vertices(xy for ring in f['geometry']['rings']for xy in ring)
 assert src==vertices(sh.get_coordinates(b))
 if a is not None and b.is_valid:
  assert sh.equals(a,b)
  return a,'Valid',''
 # Require the area represented by the invalid ring set to be unambiguous under two independent GEOS algorithms.
 parts=[]
 for method in ('structure','linework'):
  q=sh.make_valid(b,method=method)
  if q.geom_type not in ('Polygon','MultiPolygon')or not q.is_valid or q.is_empty:return None,'Unresolved',sh.is_valid_reason(b)
  if not vertices(sh.get_coordinates(q))<=src:return None,'Extra vertex',sh.is_valid_reason(b)
  parts.append(q)
 if not parts[0].equals(parts[1]):return None,'Disagreement',sh.is_valid_reason(b)
 return parts[0],'Reconstructed',sh.is_valid_reason(b)

# An operation name (including documented qualifiers), an operator and a department
# must all agree. Verify the production point independently against the unit layer.
MATCH={20:64,21:83,31:81,32:38,33:31,34:85,36:21,40:55,43:20,48:78,49:45,50:72,70:114,75:18,80:32}
PLACE={'PER'+str(n).zfill(4):'PEU-'+str(s) for n,s in MATCH.items()}
def candidates():
 u={t['key']:t for t in read('units')};rows=[];matched=set()
 hs=parties(5)
 for r in table('Yearbook'):
  if r['country']!='Peru' or r['facility']=='PER0044':continue
  fid=r['facility']
  title=norm(r['name'].replace('Mine',''))
  hits=[v for v in u.values()if v['layer']=='5' and title and title in norm(v['name'])]
  for t in hits or [None]:
   site=t['key']if t else ''
   name=t['name']if t else ''
   owner=hs[int(t['oid'])]['TITULAR']if t else ''
   poly=u.get(t['reported'],{})if t else {}
   if not t:why='No name candidate'
   elif not t['site']:why='Position held'
   elif norm(r['division'])!=norm(t['department']):why='Department'
   elif norm(owner)!=norm(r['operator']):why='Operator'
   elif not t['joint']or t['joint']!=t['reported']:why='Outline unresolved'
   elif any(norm(t[h])!=norm(poly['named_'+h])for h in ('department','province','district')):why='Check administrative area'
   else:why='Review'
   if PLACE.get(fid)==site:
    assert why=='Review',(fid,site,why)
    assert fingerprint(owner)==t['holder_sha256']
    why='Operation';matched.add(fid)
   rows.append(dict(key=r['entry']+'-'+(site or'none'),entry=r['entry'],facility=fid,name=r['name'],record=r['record'],division=r['division'],
     operator=r['operator'],commodity=r['commodity'],candidate=site,unit=name,listed_holder=owner,outline=poly.get('key',''),result=why,site=site if why=='Operation'else''))
 assert matched==set(PLACE)
 print('USGS',Counter(t['result']for t in rows))
 save('links',rows)
 return rows

def earlier(records):
 from pyproj import Geod
 import shapely as sh
 import datetime as dt
 g=Geod(ellps='WGS84')
 tree=sh.STRtree([sh.Point(float(t['lon']),float(t['lat']))for t in records])
 out=[]
 for file,seq,oid,f in dataset(25):
  r=f['attributes']
  x,y=(round(f['geometry'][s],8) for s in ('x','y'))
  kind,work,unit=[clean(r[h])for h in ['TIPO_COMPO','DESCRIPCIO','NOMBRE_EX_']]
  label=types.get(work,'')
  loc=where(x,y)
  place=dict(department=r['DEPARTAMEN'],province=r['PROVINCIA'],district=r['DISTRITO'])
  issue=check_town(place,loc)
  overlaps=[];similar=[]
  for j in tree.query(sh.box(x-.003,y-.003,x+.003,y+.003)):
   t=records[j]
   dist=g.inv(x,y,float(t['lon']),float(t['lat']))[2]
   if dist<=250:
    ref=(round(dist,2),t['ref'])
    overlaps.append(ref)
    if norm(unit)==norm(t['unit'])and work==t['work']:similar.append(ref)
  nearest=sorted(overlaps);same=sorted(similar)
  hold=''
  if kind!='LABOR MINERA'or not label:hold='Ancillary or unspecified'
  elif r['SITUACION']!='ADMITIDA'or r['ESTADO']=='NO CONFIRMADA':hold='Unconfirmed or in review'
  elif not unit:hold='Missing name'
  elif issue:hold=issue
  elif nearest and nearest[0][0]<=25:hold='Near later inventory'
  elif same:hold='Possible repeated listing'
  if not hold and norm(unit)in ('SINNOMBRE','NODENOMINADO','ND','SN'):hold='Missing name'
  date=dt.datetime.fromtimestamp(r['FEC_MODIFI']/1000,dt.timezone.utc).date().isoformat()if r['FEC_MODIFI'] else ''
  out.append(dict(key='PEH-'+str(oid),file=file,feature=seq,oid=oid,unit_id=r['ID_EX_UNID'],unit=unit,name=unit+' · '+label+' '+str(oid),kind=kind,work=work,tag=label,
   situation=r['SITUACION'],state=r['ESTADO'],modified=date,reported_department=place['department'],reported_province=place['province'],reported_district=place['district'],
   **loc,issue=issue,near25=sum(v[0]<=25 for v in overlaps),near250=len(overlaps),same250=len(same),near_id=nearest[0][1]if nearest else'',near_m=nearest[0][0]if nearest else'',
   similar_id=same[0][1]if same else'',similar_m=same[0][0]if same else'',lon=x,lat=y,country='Peru',hold=hold,sha256=fingerprint(f)))
 spatial(out)
 print('Earlier',Counter(t['hold']for t in out))
 save('earlier',out)
 return out

surveyfiles=['dserv.json','distids.json','dist.geojson','rm24.html','rm25.html','book24.pdf','book25.pdf','law25.pdf','osmin.json','o5.json']+['o'+str(n)+'ids.json'for n in (5,7,9,10,25)]+['o'+str(n)+'p0.json'for n in (7,9,10)]+['o25p'+str(i)+'.json'for i in range(4)]+['co'+str(n)+'.json'for n in (5,9,10)]+['top'+str(n)+'.geojson'for n in (7,9,10)]
def register(put,links):
 u=urls()
 for k in surveyfiles:links['lode118/'+k]=u[k]
 server=u['osmin.json'].split('/layers')[0]
 for group in ('workings','earlier','units'):
  for t in read(group):
   if not t['site']:continue
   k=t['key'];source=k[:3];name=t['name']
   primary=raw=''
   if group=='workings':
    url=u['book25.pdf']+'#page='+t['page25']
    path='book25.pdf';where='Annex · PDF '+t['page25']+' · row '+t['row25']+' · ID '+t['ref']
    basis='WGS84 · zone '+t['zone']+'S · printed metre coordinates'
    status='Recorded legacy working · present condition unknown'
    dated='MINEM · RM 056-2025';method=t['tag']
   else:
    layer=t.get('layer','25')
    url=server+'/'+layer+'/'+t['oid'];path=t['file']
    where='Layer '+layer+' · object '+t['oid']+' · feature '+t['feature']
    basis='Inventory point'
    if group=='earlier':
     status='Historical listing · '+t['state']
     dated='Record modified '+t['modified'];method=t['tag']
    else:
     if t['pit']:name+=' · '+t['pit']
     if layer!='5':basis='Interior point · '+t['topology'].lower()+' outline'
     raw=t['material'];primary={'METALICA':'Metallic','NOMETALICA':'Nonmetallic'}.get(norm(raw),'')
     status='Inventory · '+t['label']
     method={'5':'Production unit','7':'Open pit','9':'Mining unit','10':'Mining unit'}[layer]
     dated='Updated '+t['date']if t['date']else 'Historical layer · date unspecified'
   put(k,source,float(t['lon']),float(t['lat']),'Peru',t['department'],name,status,primary,'',method,url,raw,
    file='lode118/'+path,locator=where,position=basis,dated=dated)

# Catchpole et al. (2011), manuscript PDF pp. 6, 7, 9, images 15/18/35.
# A tilde separates a printed mean from one standard deviation. A colon introduces
# an independent count. Hyphen means blank. Preserve explicit limits and orphan n.
thermal="""241a_2-B L2 qz PS -2.3~0.1:8 - 3.9~0.1 0.87~0.01 <0.13 10 226~4:6 22~2
241a_2-C L2 qz PS -3.3~0.0:4 - 5.4~0.0 0.88~0.01 <0.13 10 224~5:4 22~2
241a_5-A L2 carb P -2.4~0.4:5 - 4.0~0.6 0.83~0.02 <0.13 15 253~8:8 39~9
241a_5-B L2 carb P -1.5~0.3:7 - 2.5~0.5 0.82~0.01 <0.13 15 249~4:16 34~2
241a_6-A L2 carb P -3.4~0.4:6 - 5.5~0.6 0.85 <0.13 10-15 248~5:9 33~1
241a_11-A L2 qz P -1.1~0.1:6 - 2.0~0.1 0.85~0.01 <0.13 10-15 227~6:7 23~3
241a_3-A L2 qz P -1.2~0.1:8 - 2.0~0.2 0.84~0.01 <0.13 10-15 232~4:9 25~2
241a_3-B L2 qz P -1.7:1 - 2.9 - <0.13 10-15 259:1 44
241a_4-A L2 qz P -1.2~0.1:6 - 2.1~0.2 0.85~0.01 <0.13 10 225~9:6 22~4
241a_4-B L2 qz P -1.3~0.2:5 - 2.3~0.3 0.86~0.01 <0.13 10 220~4:5 20~2
241a_16 L2 sl S -1.4~0.2:4 - 2.4~0.2 0.82~0.01 <0.13 10-15 246~8:3 33~5
241a_7 L2 sl S -1.3~0.3:5 - 2.3~0.5 0.83 <0.13 10-15 241~1:5 30~1
241a_13-A L2 qz S-boiling -2.7~0.2:6 - 4.5~0.3 0.83~0.01 <0.13 20-25 254~4:7 39~3
241a_8-C L2 qz S-boiling -2.5~0.1:8 - 4.2~0.1 0.82~0.01 <0.13 20-25 260~5:12 43~5
241a_8-D L2 qz S -1.8~0.2:5 - 3.1~0.3 0.81~0.01 <0.13 20-25 260~8:8 40~1
241_1_3-G L2 qz S-boiling -1.4~0.2:5 - 2.0~1.0 0.78~0.06 <0.13 10-15 266~10:3 53~26
241_1_5-A L1 qz S -5.0~0.8:12 5.8~0.3:7 4.4~0.2 0.71~0.04 4.20~0.5 35-40 343~8:8 505~116
241_1_5-B L1 qz S -2.9~0.4:6 - 4.8(2.2)~0.6 - 0.0(1.6) 20-25 326~17:6 -
241_2_5-A L1 qz S -2.1~0.4:13 - 2.7(1.0)~0.6 - 0.0(1.6) 20 316~6:12 -
241_2_5-C L1 qz S-boiling -2.0~0.1:5 - 3.4~0.2 0.68~0.01 0.0(1.6) 20 327~2:4 117
241_2_7-B L1 qz S -5.7~0.4:6 3.0~0.0:2 4.8~0.1 0.68~0.04 3.30~0.4 35 359~20:5 487~142
241_2_7-C L1 qz S -2.2~0.2:3 - 3.8(1.1)~0.3 0.72~0.01 0.0(1.6) 25 319~10:4 -
241_2_7-D L1 qz S -4.5~0.5:11 2.6~0.4:6 4.9~0.1 0.68~0.01 3.10~0.5 35 357~9:11 414~69
241a_9-B L1 qz S -4.3~0.6:11 3.0~0.0:3 4.6~0.2 0.55 4.12~0.8 50 373~7:12 340~15
241a_8-B L1 qz S -4.2~0.1:3 3.0~0.0:2 4.4~0.3 0.45 5.06 55-60 382~3:6 295~7
241a_8-G L1 qz S -3.2~0.3:6 1.8~0.0:2 4.7~0.3 0.38 5.17~1.4 60-65 355~18:9 -
241a_8-A V qz S -1.6~0.0:2 - 2.7(0.2)~0.0 - - 75 384~6:8 -"""
species='Na S K Fe Cu Zn As Ag Sb Cs Pb'.split()
assays="""241a_2-B 15500~500:2 - 400:1 - 20:1 - 90:1 - 18~18:2 4~1:2 -
241a_5-A 14000~800:2 - 5500~400:2 - - - 50:1 - - 20~2:2 -
241a_5-B 8800~600:7 - 3700~800:6 - 50:1 - 70~50:4 19~15:2 40~20:2 16~2:5 14~18:2
241a_11-A 7500:1 - -:1 - - 40:1 200:1 2:1 70:1 2~3:2 -
241a_3-A 7600~900:11 1200:1 500~200:8 - 50~60:2 50:1 160~80:10 30:1 100~70:9 5~3:8 6~3:3
241a_3-B 11200:1 2300:1 600:1 - - - 160:1 - 180:1 7 -
241a_16 4700~200:7 - 2000~500:7 200~180:2 200~160:4 - 70~40:4 n.a. 15~16:4 6~3:7 30~20:5
241a_7 7700~1200:8 - 3200~800:8 -:1 190:1 - 120~70:7 n.a. 150~90:6 11~4:8 -
241_1_5-A 16200~800:9 2000~400:4 3700~1700:9 600~300:2 200~60:8 70~40:6 27~7:6 1:1 19~17:8 22~9:9 30~20:9
241_1_5-B 8000~2000:8 900~400:2 2200~700:8 300:1 180~200:6 210~150:5 50~50:5 4~2:3 10~5:4 12~11:8 40~30:7
241_2_5-A 3800~1800:7 - 1700~600:7 80:1 100~30:6 39~16:4 22~13:7 <1:1 5~2:3 17~10:7 3~4:3
241_2_5-C 11100~700:5 - 6000~2000:5 200:1 270~200:5 160:1 30:1 26:1 6:1 12~11:5 110:1
241_2_7-B 16000~2000:4 5400:1 7000~6000:4 1500~1000:2 200~60:3 320~200:2 100~40:3 10~2:3 30~20:3 21~9:4 150~90:4
241_2_7-D 17700~1200:8 1500~700:6 4000~2000:8 1000~600:5 400~200:6 150~60:8 50~40:7 3~4:6 50~70:7 15~9:8 60~40:8
241a_8-A 500~110:7 800~500:7 500~300:7 200~70:5 900~200:7 20~7:5 4~2:4 <1:5 2:3 1:6 5~3:7
241a_8-B 15100~1700:3 11000~6000:2 6000~4000:3 3000~2500:3 1100:1 200:1 180:1 7:1 30~6:3 27~4:2 80~60:3
241a_8-C 14600~700:5 - 5000~2000:5 - 240~100:3 - - 26~17:2 56~18:2 45~22:4 27~17:2
241a_9-B 15100~900:8 3800~1900:7 9000~2000:8 2000~1400:7 2700~1800:7 300~150:8 50~30:9 10~12:8 30~20:4 13~4:10 140~60:8"""
ratios="""241a_2-B - 0.02 - 0.00 - 0.010 - 0.0010~0.0012 0.0003~0.0001 -
241a_5-A - 0.39~0.05 - - - 0.004 - - 0.0014 -
241a_5-B - 0.40~0.11 - 0.01 - 0.010~0.010 0.0020~0.0020 0.0040~0.0030 0.0018~0.0003 0.0020~0.0020
241a_11-A - - - - 0.010 0.030 0.0002 0.0090 0.0003~0.0004 -
241a_3-A 0.15:1 0.06~0.03:4 - 0.01~0.010:1 0.010:1 0.020~0.010:5 0.0044 0.0130~0.0090:4 0.0007~0.0006:3 0.0008~0.0003:2
241a_3-B 0.21 0.06 - - - 0.014 - 0.0160 0.0006 -
241a_16 -:7 0.40~0.14:7 0.04~0.04:2 0.04~0.030:4 - 0.015~0.010:5 - 0.0030~0.0040:5 0.0013~0.0006:7 0.0060~0.0050:5
241a_7 -:7 0.41~0.09:8 - 0.02 - 0.020~0.010:7 - 0.0190~0.0120:6 0.0014~0.0005:8 -
241_1_5-A 0.12~0.03:3 0.20~0.12:7 0.04~0.02:2 0.01~0.004:7 0.005~0.003:5 0.002~0.000:4 0.0001 0.0010~0.0010:7 0.0014~0.0006:7 0.0020~0.0014:6
241_1_5-B 0.11~0.07:2 0.28~0.06:8 0.06 0.02~0.020:6 0.020~0.020:5 0.010~0.010:5 0.0005~0.0002:3 0.0010~0.0010:4 0.0016~0.0013:8 0.0040~0.0040:7
241_2_5-A - 0.45~0.07:7 0.04 0.03~0.010:6 0.010~0.010:4 0.006~0.002:7 0.0001 0.0020~0.0011:3 0.0050~0.0030:7 0.0010~0.0014:3
241_2_5-C - 0.50~0.20:4 0.02 0.02~0.020:3 0.010 0.002 0.0023 0.0005 0.0010~0.0010:5 0.0100
241_2_7-B 0.34 0.50~0.50:4 0.11~0.09:2 0.02~0.002:3 0.020~0.020:2 0.007~0.004:3 0.0006~0.0002:3 0.0020~0.0011:3 0.0013~0.0004:4 0.0100~0.0060:4
241_2_7-D 0.08~0.04:6 0.20~0.12:7 0.06~0.04:5 0.02~0.011:6 0.010~0.003:8 0.003~0.002:7 0.0002~0.0002:6 0.0030~0.0040:7 0.0009~0.0005:8 0.0040~0.0020:8
241a_8-A 1.60~0.90:8 1.00~0.80:8 0.30~0.18:6 1.78~0.800:7 0.040~0.010:6 0.010~0.010:5 0.0010~0.0003:6 0.0038~0.0002:4 0.0012~0.0003:7 0.0080~0.0040:8
241a_8-B 0.70~0.35:2 0.40~0.40:3 0.20~0.15:3 0.08 0.010 0.011 0.0005 0.0018~0.0007:2 0.0018~0.0001:3 0.0050~0.0040:2
241a_8-C - 0.30~0.20:5 - 0.02~0.010:3 - - 0.0020~0.0011:2 0.0040~0.0014:2 0.0031~0.0014:4 0.0020~0.0014:2
241a_9-B 0.26~0.12:6 0.60~0.20:8 0.13~0.09:5 0.18~0.130:5 0.020~0.010:8 0.003~0.002:8 0.0005~0.0008:6 0.0020~0.0020:3 0.0009~0.0003:8 0.0090~0.0040:8"""

def check_symbols(fields):
 # Within these fixed raster tables, recurring printed glyphs should have
 # consistent transcriptions, independently of whether they are in a count.
 import numpy as np
 symbols={};extra=[]
 def crop(a):
  y=np.nonzero(a)[0];q=a[y.min():y.max()+1]
  return q.shape,q.tobytes()
 for key,a,s in fields:
  edges=np.nonzero(np.diff(np.r_[0,a.any(axis=0).astype(int),0]))[0]
  parts=edges.reshape(-1,2)
  if len(parts)!=len(s):extra.append((key,a,s));continue
  for (x,u),letter in zip(parts,s):
   glyph=crop(a[:,x:u])
   assert symbols.setdefault(glyph,letter)==letter,(key,letter,symbols[glyph])
 # Some adjacent glyphs touch. Try every exact partition into known glyphs.
 def fits(a,s):
  cols=a.any(axis=0)
  if not s:return not cols.any()
  if not cols.any():return False
  a=a[:,np.nonzero(cols)[0].min():]
  for shape,raw in symbols:
   if symbols[shape,raw]!=s[0]:continue
   z=shape[1]
   if crop(a[:,:z])==(shape,raw)and fits(a[:,z:],s[1:]):return True
  return False
 manual=[(k,s)for k,a,s in extra if not fits(a,s)]
 assert manual==[('241a_13-A-1-pressure','39~3'),('241_1_5-B-1-ice','-2.9~0.4')]
 print('Touching',len(extra),'manual',manual)

def lab(original):
 import statistics
 # Original, unscaled image space. Rectangles include the independent n column.
 data=[]
 if original:
  import pdfplumber,numpy as np
  pics={}
  with pdfplumber.open(d/'fr2.pdf')as pdf:
   for page,oid in [(6,15),(7,18),(9,35)]:
    pic=pdf.pages[page-1].images[-1]
    assert pic['stream'].objid==oid
    pics[page]=np.frombuffer(pic['stream'].get_data(),np.uint8).reshape(*pic['srcsize'][::-1],3)
 else:digests={r['key']:r['pixels']for r in read('cells')}
 samples={};by={};seen={};glyphs=[]
 def parse(t,width):
  a=[s.split()for s in t.splitlines()]
  assert all(len(row)==width for row in a)
  assert len(set(r[0]for r in a))==len(a)
  return a
 def extract(k,n,j,col,field,units,s):
  key=f'{k}-{n}-{field}'
  page,image=[(6,15),(7,18),(9,35)][n-1]
  if n==1:
   edges=[255,382,530,694,813,920,987,1111,1198]
   cuts=[345,480,0,0,0,0,1076,0]
   y=[116,134,152,170,188,206,224,243,261,279,297,316,334,352,370,388,406,424,442,460,478,496,514,532,550,568,586][j]
   bottom=min(599,y+14)
  elif n==2:
   edges=[122,242,354,461,562,670,765]
   cuts=[218,335,443,545,648,739]
   y=(63 if col<5 else 398)+17*j
   bottom=min(364,y+13) if col<5 else min(699,y+13)
   if col>=5:col-=5
  else:
   edges=[124,225,327,430,539,649,758,880,1002,1124,1243]
   cuts=[207,302,409,521,631,742,864,985,1107,1230]
   y=64+16*j;bottom=y+11
  x,end=edges[col:col+2];split=cuts[col]or end
  top=y-2
  entry,_,count=s.partition(':')
  main,_,sd=entry.partition('~')
  mean,_,alt=main.rstrip(')').partition('(')
  kind={'-':'Blank with n'if count else'Blank','n.a.':'Not analysed'}.get(mean,'Less than'if mean.startswith('<')else 'Range'if field=='vapour'and '-'in mean else 'Printed')
  value=mean.lstrip('<')if kind in ('Printed','Less than','Range')else ''
  if value and kind!='Range':float(value)
  if sd:assert float(sd)>=0
  if count:assert int(count)>0
  if original:
   im=pics[page]
   tile=im[top:bottom,x:end]
   digest=sha(tile.tobytes())
   for l,r,term in [(x,split,entry),(split,end,count)]:
    if l>=r:continue
    mark=im[top:bottom,l:r,1]<145
    assert bool(mark.any())==(term not in ('','-')),(key,s,l,r,term)
    if mark.any():
     glyphs.append((key,mark,term))
     yy,xx=np.nonzero(mark)
     code=sha(mark[yy.min():yy.max()+1,xx.min():xx.max()+1].tobytes())
     assert seen.setdefault(code,term)==term,(key,seen[code],term)
  else:digest=digests[key]
  t=samples[k]
  rec=dict(key=key,fia=k,group=t['group'],host=t['host'],table=n,page=page,row=j+1,field=field,units=units,token=s,kind=kind,value=value,sd=sd,n=count,alternate=alt,
    image=image,x0=x,y0=top,x1=end,y1=bottom,n_start=cuts[col]or'',pixels=digest,from_means='',counts='')
  data.append(rec);by[k,n,field]=rec
  return rec
 fields='ice clathrate salinity density CO2 vapour Th pressure'.split()
 for j,(k,group,host,trail,*items)in enumerate(parse(thermal,12)):
  row=dict(key=k,group=group,host=host,trail=trail,row=j+1,**dict(zip(fields,items)),pressure_basis='Absolute'if trail=='S-boiling'else'Minimum'if items[-1]!='-'else'',
    assay='',sample='KMO-7-241',source='fr2.pdf')
  samples[k]=row
  for col,(f,u,v)in enumerate(zip(fields,['°C','°C','wt% NaCl eq.','g/cm³','mol%','vol%','°C','bar'],items)):
   extract(k,1,j,col,f,u,v)
 assert [sum(int(r['n']or 0)for r in data if r['field']==f)for f in ('ice','clathrate','Th')]==[167,22,194]
 for n,lines in [(2,assays),(3,ratios)]:
  names=species if n==2 else species[1:]
  for j,(k,*items)in enumerate(parse(lines,len(names)+1)):
   if n==2:samples[k]['assay']=j+1
   else:assert j+1==samples[k]['assay']
   for col,(f,s)in enumerate(zip(names,items)):
    r=extract(k,n,j,col,f,'µg/g'if n==2 else f+'/Na',s)
    if n!=3:continue
    a=by[k,2,f];b=by[k,2,'Na']
    if a['kind']=='Printed':
     r['from_means']=format(float(a['value'])/float(b['value']),'.8g')
    counts=[c['n']for c in (a,b,r)]
    r['counts']='Incomplete'if not all(counts)else'Mixed'if len(set(counts))>1 else'Equal n'
 for n in (1,2,3):
  print('Cells',n,Counter(t['kind']for t in data if t['table']==n),sum(int(r['n']or 0)for r in data if r['field']=='Na'and r['table']==n))
 if original:check_symbols(glyphs)
 save('fluids',samples.values());save('cells',data)
 stats=[]
 for n in [2,3]:
  for field in (species if n==2 else species[1:]):
   for choose in ('All','Quartz'):
    a=dict(key=f'{field}-{n}-{choose}',field=field,table=n,host=choose)
    for g in ('L1','L2','V'):
     group=[r for r in data if r['field']==field and r['table']==n and r['group']==g and (choose=='All'or r['host']=='qz')]
     ok=[r for r in group if r['kind']=='Printed']
     vals=[float(r['value'])for r in ok]
     a[g+'_count']=len(ok);a[g+'_of']=len(group)
     a[g+'_ids']='|'.join(r['fia']for r in ok)
     a[g]=format(statistics.median(vals),'.8g')if vals else''
     loo=[statistics.median(vals[:i]+vals[i+1:])for i in range(len(vals))]if len(vals)>1 else[]
     a[g+'_low']=format(min(loo),'.8g')if loo else''
     a[g+'_high']=format(max(loo),'.8g')if loo else''
    a['test']='Sparse'
    if min(a['L1_count'],a['L2_count'])>=3:
     a['test']='Higher late'if float(a['L2_low'])>float(a['L1_high'])else 'Lower late'if float(a['L2_high'])<float(a['L1_low'])else 'Ranges touch or overlap'
    stats.append(a)
    if n==2:print(choose,field,a['L1'],a['L2'],a['test'])
 save('contrasts',stats)

def sources():
 u=urls()
 records=[];pages=[]
 def put(file,scope,ns=()):
  path=d/file;b=path.read_bytes()
  records.append(dict(file=path.as_posix(),url=u[file],bytes=len(b),sha256=sha(b),scope=scope))
  if ns:
   text=textpages(path)
   for n in ns:
    s=text[n-1];pages.append(dict(file=file,page=n,chars=len(s),sha256=sha(s.encode())))
 for file in surveyfiles:
  scope='SERFOR · INEI districts' if file.startswith('d')else 'MINEM · RM 351-2024'if '24.' in file else 'MINEM · RM 056-2025'if file.startswith(('rm','book','law'))else 'OSINERGMIN · MINERIA_MEM'
  put(file,scope,range(1,len(textpages(d/file))+1)if file.startswith('book')else())
 put('fr2.pdf','Catchpole et al. 2011 · 10.1016/j.chemgeo.2010.12.016 · KMO-7-241',range(1,14))
 put('at5.pdf','Voudouris et al. 2021 · 10.3390/min11010076 · Lavrion',[1,10,11,12])
 put('at3.pdf','AUTh SEG Student Chapter · October 2020 · Plaka',[1,4,5])
 put('mo.html','NGU · 8121 · Mølland')
 put('mo2.html','NGU · 40776 · Kjetevann')
 put('bv1.pdf','Direktoratet for mineralforvaltning · BV1276 · Fossefjell',[4])
 put('bv2.pdf','Direktoratet for mineralforvaltning · BV994 · Falconbridge · Mølland',range(10,25))
 save('sources',records);save('pages',pages)

def originals():
 a,b=[archives(y,cells(y)) for y in (24,25)]
 earlier(pam(a,b));units();candidates();sources()

def areas(original):
 # Hold the eligible MED appearances and pair selection fixed. Read complete
 # lists before restricting to these names. The two events have separate sources.
 base=table('Orebody-hits')
 places={(t['candidate'],t['code']):t for t in table('Overprint-records')if t['source']=='MED'and t['evidence']!='held'}
 tests=dict(ground='Quartz Pyrite',copper='Quartz Pyrite Tennantite',zinc='Quartz Pyrite Sphalerite Galena',carbonate='Quartz Pyrite Sphalerite Galena Rhodochrosite',
  all_six='Quartz Pyrite Sphalerite Galena Rhodochrosite Tennantite',sulfides='Pyrite Chalcopyrite',salt='Pyrite Chalcopyrite Chalcanthite')
 if original:
  path=Path('MED_export.csv');need={t['site']for t in base}
  assert sha(path.read_bytes())==next(t['sha256']for t in table('Overprint-inputs')if t['path'].endswith('/MED_export.csv'))
  sets={}
  with path.open(encoding='utf-8-sig',newline='')as f:
   for n,t in enumerate(csv.DictReader(f,delimiter='\t'),2):
    k=t['mindat_id']
    if k in need:
     assert k not in sets
     sets[k]=(n,set(t['MED_minerals_at_loc'].split(',')))
  hits=[]
  for t in base:
   row,s=sets[t['site']]
   assert str(row)==t['row']and len(s)==int(t['length']) and fingerprint(sorted(s))==t['sha256']
   hits.append(dict(**t,**{k:int(set(v.split())<=s) for k,v in tests.items()},record=places[t['window'],t['site']]['name']))
  for t in hits:del t['matches']
  save('hits',hits)
  from pyproj import Geod
  g=Geod(ellps='WGS84');pairs=[]
  for a,b in [('10476','269588'),('8008','10476'),('8008','269588')]:
   u,v=[places['L22',k]for k in (a,b)]
   x,y=[sets[k][1]for k in (a,b)]
   def names(a):return '|'.join(sorted(a))
   both=[r['key']for r in table('Lavra-pairs')if set(r['key'].split('-')[1:])=={a,b}]
   pairs.append(dict(key=a+'-'+b,left=a,right=b,row_a=u['original_row'],row_b=v['original_row'],
    metres=round(g.inv(float(u['longitude']),float(u['latitude']),float(v['longitude']),float(v['latitude']))[2],2),shared=len(x&y),
    left_n=len(x),right_n=len(y),similarity=round(len(x&y)/len(x|y),6),common=names(x&y),left_only=names(x-y),right_only=names(y-x),
    selected='|'.join(both),same_screen=int(u['strict_mapped_list']==v['strict_mapped_list'])))
  save('plaka',pairs)
 hits=read('hits')
 assert [t['key']for t in hits]==[t['key']for t in base]
 assert len({t['site']for t in hits})==1730
 grouped=defaultdict(dict)
 for t in hits:grouped[t['window']][t['site']]=t
 contrasts=[];windows=[]
 for w in table('Lavra-windows'):
  k=w['key'];sites=grouped[k]
  pairs=[t for t in table('Lavra-pairs')if t['area']==k and t['within']=='1']
  cases=defaultdict(list)
  for t in pairs:
   _,a,b=t['key'].split('-')
   for field,parent in [('copper','ground'),('zinc','ground'),('carbonate','ground'),('salt','sulfides')]:
    x,y=sites[a],sites[b]
    if x[parent]!='1'or y[parent]!='1'or x[field]==y[field]:continue
    if x[field]=='0':x,y=y,x
    r=dict(key=t['key']+'-'+field,area=k,rule=field,pair=t['key'],positive=x['site'],other=y['site'],
      name=x['record'],comparison=y['record'],row=x['row'],other_row=y['row'],length=x['length'],other_n=y['length'],metres=t['metres'],
      matched=int(float(t['metres'])>0 and x['length']==y['length']),focus_used=int(w['focus']in tests[field].split()))
    cases[field].append(r);contrasts.append(r)
  windows.append(dict(key=k,place=w['place'],focus=w['focus'],sites=len(sites),pairs=len(pairs),**{c:sum(int(t[c])for t in sites.values())for c in tests},
   leads=sum(map(len,cases.values())),balanced=sum(v['matched']for rows in cases.values()for v in rows)))
 save('windows',windows);save('pairs',contrasts)
 print('Area counts',[(c,len({t['site']for t in hits if t[c]=='1'}),sum(t[c]>0 for t in windows))for c in tests])
 print('Contrasts',len(contrasts),Counter(t['rule']for t in contrasts),sum(t['matched']for t in contrasts),len({frozenset((t['positive'],t['other']))for t in contrasts}))
 assert len(windows)==54 and sum(w['pairs']for w in windows)==446

def events():
 rows=[
 ('rim','Jackeline · KMO-7-241','fr2',8,'§4.1 · Fig. 2a on PDF 10','Quartz rim dissolution','Quartz regrowth','SEM cathodoluminescence','Zoned quartz in the initial pyrite stage records rim dissolution and renewed growth before the first copper minerals. A single name hides that interruption.'),
 ('crack','Jackeline · KMO-7-241','fr2',8,'§4.1 · Fig. 2a,b on PDF 10','Quartz and pyrite','Tennantite in fractures','Reflected light and SEM cathodoluminescence','The cracks continue as healed inclusion trails in quartz. The authors place L1 and V with copper deposition.'),
 ('zinc','Jackeline · KMO-7-241','fr2',4,'Paragenesis · compare §4.1 on PDF 8','Tennantite and minor sphalerite','Fe-poor sphalerite and galena','Author substage interpretation','Sphalerite occurs twice in the sequence. A locality list cannot distinguish the two populations. L1 predates the Zn–Pb substage.'),
 ('late','Jackeline · KMO-7-241','fr2',8,'§4.1 · Fig. 2c,d on PDF 10','Zn–Pb substage','L2 inclusions','Author petrographic grouping','L2 formed during and after rhodochrosite deposition. Some inclusions sit in fractures in older sphalerite. The host can predate the trapped fluid.'),
 ('salt','Hilarion · Kamariza','at5',12,'Fig. 6b · also PDF 11','Chalcopyrite and pyrite','Chalcanthite','Published photograph and caption','The authors identify a secondary sulfate after sulfides at Hilarion. The photograph has a 1 cm scale. The caption supplies the order. No mine level or MED specimen key is given.'),
 ('adami','Adami · Plaka','at5',12,'Fig. 6f,g','Wulfenite','Mimetite','Separate photographs · no order','Both names occur in MED 8008. The caption identifies Adami generally. It does not identify the two sulfate galleries or a contact between these minerals.'),
 ('village','Plaka village','at3',5,'Printed p. 4 · below Fig. 3','Pyrrhotite','Pyrite, sphalerite, galena and chalcopyrite','Field report citing Voudouris et al.','The authors distinguish a carbonate replacement stop from the Filoni 80 vein. No order within the later group or tie to a sulfate locality is inferred.')]
 save('events',[dict(key=k,locality=place,file=file+'.pdf',page=n,locator=locator,first=a,second=b,method=method,note=note)for k,place,file,n,locator,a,b,method,note in rows])
 pair=next(t for t in table('Orebody-pairs')if t['key']=='299409')
 ngu=table('NGU-nearest')
 for code,m in [('299409','27.516'),('299410','112.197')]:
  a=[t for t in ngu if t['code']==code]
  assert {t['candidate']for t in a}==set(pair['windows'].split('|'))
  assert all(t['ids']=='NGM-40776'and t['distance_m']==m for t in a)
 save('quarries',[dict(key=k,file=file,page=page,locator=locator,note=note,windows=pair['windows'],pair=pair['pair'])for k,file,page,locator,note in [
  ('Kjetevann','mo2.html','','NGU 40776 · Fritekst','The NGU describes a disused, water-filled feldspar pit east of the lake near the road. The register has zero sample points or analytical methods. Neither Mølland number appears there.'),
  ('Name','mo.html','','NGU 8121 · Lokalisering','The record named Mølland is at 58.4932297° N, more than a kilometre south of both points. The name alone cannot place workings 12 and 13.'),
  ('Road','bv2.pdf',10,'BV994 · Location','The nickel survey places two pits, a shaft and a drift by the dam and mentions a pegmatite road. Look for the Mølland 1:5,000 map and air photo 1-61 64-2439.'),
  ('Sketch','bv2.pdf',22,'BV994 · sketch and PDF 23–24','The sketch shows a mineralized zone. The next page shows the northern prospect at 107 N. These are nickel survey references. Neither drawing identifies the two pegmatite records.'),
  ('Stone','bv1.pdf',4,'BV1276 · §1','The report locates dimension-stone trials at Fossefjell northeast of the lake. A stone trial need not be the feldspar quarry or quartz prospect.')]])

def build(original=False):
 if original:originals()
 lab(original);areas(original);events()
 files={Path(t['file']).name:t for t in read('sources')}
 assert set(surveyfiles)<=set(files)
 payload=dict(urls={name:t['url']for name,t in files.items()})
 def attach(k,rows,fields=None):
  fields=fields.split()if fields else list(rows[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 for k,n in dict(windows=54,quarries=5,plaka=3,events=7,fluids=27,contrasts=42,cells=594,pairs=17,links=78,units=374).items():
  a=read(k)
  assert len(a)==len({t['key']for t in a})==n
  attach(k,a)
 a=read('workings');b=read('earlier');c=read('units')
 assert [sum(bool(r['site'])for r in t)for t in (a,b,c)]==[3163,305,330]
 assert all(t['site']==(''if t['hold']else t['key'])for t in a+b+c)
 assert {r['facility']:r['site'] for r in read('links')if r['site']}==PLACE
 assert sum(t['site']!=''for t in read('links'))==30
 returns={(t['ref'],t['year']):t for t in read('returns')}
 assert len(returns)==12027 and all(t['poppler']=='1'for t in returns.values())
 for r in a:
  for y in ('24','25'):
   item=returns.get((r['ref'],y))
   r['description'+y]=' · '.join(item[f]for f in ['kind','work','district','basin'])if item else ''
 attach('workings',a,'key unit edition changes page24 page25 row24 row25 description24 description25 district ubigeo east north zone coincident hold site')
 attach('earlier',b,'key file feature oid unit work state situation modified reported_district district ubigeo near25 near250 near_id near_m similar_id similar_m hold site')
 attach('hits',[r for r in read('hits') if r['salt']=='1'or r['carbonate']=='1'])
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Manto.json',b)
 print('Manto',len(b),'bytes')

def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Manto*')if p.suffix in ('.csv','.json')}==manifest['manto_audits']
 from study_pack import verify_register
 verify_register(root,'Manto')
 sites={r['site']:r for k in ['workings','earlier','units']for r in read(k)if r['site']}
 assert set(sites)=={x for x in rows if x.split('-')[0]in ('PEL','PEH','PEM','PEN','PEU','PEJ')}
 for key,t in sites.items():
  r=rows[key]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='Peru'and r[2]and r[9]==t['department'],key
  v=data['regional'][key]
  assert v['source']==key[:3] and r[4]==v['primary']=={'METALICA':'Metallic','NOMETALICA':'Nonmetallic'}.get(norm(t.get('material','')),''),key
if __name__=='__main__':build('--sources'in sys.argv)

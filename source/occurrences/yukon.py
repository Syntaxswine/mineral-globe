"""GeoYukon map evidence, isotope labels and the separate Bukuka water record."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timezone
import csv,io,sys,json,re,math,hashlib
root=Path('../..')
d=Path('buk88')
def sha(b):return hashlib.sha256(b).hexdigest()
def table(name):
 with (root/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def read(name):return table('Yukon-'+name)
def blob(path,b):
 if '--write'in sys.argv:path.write_bytes(b)
 assert path.read_bytes()==b,path
def save(name,rows):
 buf=io.StringIO(newline='')
 c=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
 c.writeheader();c.writerows(rows)
 blob(root/('Vugg-Yukon-'+name+'.csv'),buf.getvalue().encode('utf-8-sig'))
def get(name):return json.loads((d/(name+'.json')).read_bytes())
counts={'yk':3223,'yg':678,'ys':2628,'ya':1955,'yt':38,'yu':237,'yv':3,'yw':50}
pages={'ya':8,'yk':4,'ys':3}
meta={'yg':'gp'}
codes={'ya':'YGD','yu':'YAU','yt':'YAT','yk':'YPM'}
title={'ya':'Mapped disturbance','yt':'NTDB point','yu':'NTDB polygon','yk':'MINFILE reference'}
def fn(k,j):return 'buk88/'+k+str(j)+'.json'
def urlmap():
 return {'buk88/'+k:u for k,u in get('urls').items()}if (d/'urls.json').exists()else{t['file']:t['url']for t in read('sources')}
def inputfiles():
 for k in counts:
  yield 'buk88/'+meta.get(k,k)+'.json'
  for q in ['Info','IDs','End']+(['Stats'] if k in ('ya','yt','yu','yv','yw')else []):
   yield 'buk88/'+k+q+'.json'
  for j in range(pages.get(k,1)):yield fn(k,j)
def date(n):return datetime.fromtimestamp(n/1000,timezone.utc).date().isoformat()if n else ''
def originals():
 import pyogrio,shapely as sh
 rows={};shapes={}
 for k,n in counts.items():
  rows[k]={};shapes[k]={}
  info=get(k+'Info')
  assert info['extent']['spatialReference']['wkid']==3578
  item=get(meta.get(k,k))
  assert item['owner']=='Yukon.government'and 'Open Government Licence'in item['licenseInfo']
  for j in range(pages.get(k,1)):
   file=fn(k,j);a=json.loads(Path(file).read_bytes())
   assert a['spatialReference']['wkid']==3578
   if info['geometryType']=='esriGeometryPolygon':
    hdr,idx,wkb,cols=pyogrio.raw.read(file,return_fids=True)
    assert hdr['crs']=='EPSG:3578'
    geo=dict(zip(idx,sh.from_wkb(wkb),strict=True))
   for h in a['features']:
    r=h['attributes'];i=r['OBJECTID']
    assert i not in rows[k]
    rows[k][i]={**r,'file':file}
    if info['geometryType']=='esriGeometryPoint':
     g=sh.Point(h['geometry']['x'],h['geometry']['y'])
    else:
     g=geo[i]
     assert abs(g.area/(r.get('SHAPE.AREA')or r['GEOMETRY.AREA'])-1)<1e-6
    assert not g.is_empty
    shapes[k][i]=g
  assert len(rows[k])==n
  assert list(rows[k])==sorted(get(k+'IDs')['objectIds'])==sorted(get(k+'End')['objectIds'])
  if k in ['ya','yt','yu','yv','yw']:
   fields=('TYPE_INDUSTRY','TYPE_DISTURBANCE','DATABASE')if k=='ya'else('FEATURE','FEATURE_DESCRIPTION')
   def group(a):return tuple(a[q]for q in fields)
   matched=Counter(group(t)for t in rows[k].values())
   totals={group(f['attributes']):list(f['attributes'].values())[-1]for f in get(k+'Stats')['features']}
   assert all(totals[x]==v for x,v in matched.items())
   assert k=='ya' or all(x[0]=='Mining area'for x in matched)
 return rows,shapes
def survey(a,shapes):
 import pyproj,shapely as sh
 out=pyproj.Transformer.from_crs(3578,4326,always_xy=True)
 back=pyproj.Transformer.from_crs(4326,3578,always_xy=True)
 pts=[];areas=[]
 for k in ('ya','yt','yu','yv','yw'):
  item=get(k)
  for i,t in a[k].items():
   g=shapes[k][i];valid=g.is_valid
   q=k=='ya';pt=k in ('yt','yw')
   if q:
    rid=t['REF_ID'];scale=t['SCALE_CAPTURED'];kind=t['TYPE_DISTURBANCE'];day=date(t['IMAGE_DATE'])
    prefix='GeoYukon · '+rid+' · '
    fixed=kind.startswith('Gravel')
    note='Gravel or aggregate class.'if fixed else 'Placer and quartz are mining categories. No specific commodity assigned.'
    note+=' A disturbance can span workings or include waste. Image date does not date production.'
   else:
    level='50K'if k in ('yt','yu')else '250K'
    rid=str(t['CULTURAL_'+('PT' if pt else 'POLY')+'_'+level+'_ID'])
    scale=int(level[:-1])*1000
    kind=t['FEATURE_DESCRIPTION'].split(':')[-1]
    day=date(t['UPDATE_DATE'])
    prefix='NTDB · '+t['NTS_MAP'+level]+' · '+rid+' · '
    fixed=False
    note='Legacy topographic symbol. Status describes the historical map. The update date cannot establish when work occurred.'
   reason='Invalid polygon' if not valid else 'Coarse comparison only' if k in ('yv','yw')else ''
   site=''if reason else codes[k]+'-'+str(i)
   lon=lat=margin=''
   if valid:
    anchor=g if pt else g.representative_point()
    lon,lat=[round(v,7)for v in out.transform(anchor.x,anchor.y)]
    p=sh.Point(*back.transform(lon,lat))
    assert p.distance(anchor)<.02 and g.contains(p)if not pt else p.distance(anchor)<.02
    if not pt:margin=round(g.boundary.distance(p),3)
    if lat<60:note+=' South of 60° N on a cross-border sheet. No Yukon jurisdiction inferred.'
   areas.append(dict(key=k+str(i),site=site,source=k,object_id=i,reference=rid,kind=kind,sector=t.get('TYPE_INDUSTRY',''),
                     map_sheet=t.get('NTS_MAP50K',t.get('NTS_MAP250K','')),scale=scale,date=day,
                     image=t.get('IMAGE_NAME',''),sensor=t.get('IMAGE_SENSOR',''),resolution=t.get('IMAGE_RESOLUTION',''),
                     area_m2='' if pt else round(g.area,3),margin_m=margin,longitude=lon,latitude=lat,
                     review=reason or 'Mapped',geometry=sh.is_valid_reason(g),file=t['file']))
   if site:
    pts.append(dict(site=site,name=prefix+kind,commodity='Aggregate'if fixed else '',longitude=lon,latitude=lat,
                   source=k,locator=item['title']+' · OBJECTID '+str(i)+' · '+rid,
                   basis=('Source point. 'if pt else 'Interior point of a surveyed outline. ')+note,
                   url=item['url']+'/query?objectIds='+str(i)+'&outFields=*&returnGeometry=true&f=pjson',file=t['file']))
 assert Counter(t['review']for t in areas)=={'Mapped':2223,'Invalid polygon':7,'Coarse comparison only':53}
 save('areas',areas)
 return pts
def producers(a,shapes,pts):
 import pyproj
 dist=pyproj.Geod(ellps='WGS84')
 occ={t['MINFILE_NUMBER']:t for t in a['yk'].values()}
 assert len(occ)==3223
 stats=Counter((t['DEPOSIT_STATUS'],t['PRODUCER_IND'])for t in occ.values())
 assert stats['Deposit','Y']==292==sum(c for (status,flag),c in stats.items()if flag=='Y')
 evidence=defaultdict(list)
 for i,t in a['ys'].items():
  if t['JURISDICTION']=='Yukon'and t['DEPOSIT_STATUS']in ('Mine','Producer','Past Producer'):
   evidence[t['MINFILE_NUMBER']].append(t)
 assert len(evidence)==35 and sum(map(len,evidence.values()))==357
 hold={'105M 008':'Porcupine subdivision and Comstock label require a second tie.',
       '115N 164':'Prospect in the current compilation. Historical production label needs a separate check.'}
 decisions=[]
 for key,row in sorted(evidence.items()):
  t=occ[key];lon,lat=t['LONGITUDE_DD'],t['LATITUDE_DD']
  assert t['LINK_TO_DOCUMENT'].endswith('/'+str(t['MINFILE_ID']))
  offsets=[round(dist.inv(v['LONGITUDE_DD'],v['LATITUDE_DD'],lon,lat)[-1],1) for v in row]
  status=sorted(set(v['DEPOSIT_STATUS']for v in row))
  code=''if key in hold else 'YPM-'+str(t['MINFILE_ID'])
  caveat=hold.get(key,'Same published MINFILE number. The production label may cover several zones.')
  if key=='105B 007':caveat+=' Dale Mountain has a separate location over 57 km away. Retain the five nearby references separately.'
  decisions.append(dict(number=key,site=code,minfile=t['MINFILE_ID'],name=t['MINFILE_NAME'].strip(),occurrence=t['DEPOSIT_STATUS'],
           flag=t['PRODUCER_IND'],isotope_status=', '.join(status),evidence_ids=' '.join(str(r['OBJECTID'])for r in row),
           nearest_m=min(offsets),farthest_m=max(offsets),decision=caveat,url=t['LINK_TO_DOCUMENT']))
  if not code:continue
  pts.append(dict(site=code,name=t['MINFILE_NAME'].strip(),commodity=', '.join(v.strip().capitalize() for v in t['MAIN_COMMODITY'].split(',')),
            longitude=lon,latitude=lat,source='yk',locator=key+' · '+', '.join(status)+' in the isotope compilation',
            basis='MINFILE occurrence position. '+caveat+' Listed commodities do not establish recovery of each metal.',
            url=t['LINK_TO_DOCUMENT'],file=t['file']))
 save('producers',decisions)
 assert len(pts)==len({t['site']for t in pts})==2256
 save('workings',pts)
def register(put,links):
 urls=urlmap()
 links.update({f:urls[f]for f in inputfiles()})
 for r in read('workings'):
  site=r['site'];k=r['source']
  first,_,rest=r['commodity'].partition(', ')
  put(site,site[:3],float(r['longitude']),float(r['latitude']),'Canada','GeoYukon',r['name'],
      'Historical or survey evidence',first,rest,title[k],r['url'],r['commodity'],position=r['basis'],file=r['file'],locator=r['locator'])
# Tables in the original repositories. PDF numbers are one-based throughout.
import subprocess
from decimal import Decimal as D
def pages_of(key):
 b=subprocess.check_output(['pdftotext','-layout',str(d/(key+'.pdf')),'-'],stderr=subprocess.DEVNULL)
 return b.decode('utf8').split('\f')
import pypdfium2 as pdf
from bisect import bisect_right
def ha_grid(page):
 ch=page.get_textpage()
 lines=[]
 for i in range(ch.count_chars()):
  t=ch.get_text_range(i,1)
  if t.strip() and t!='"':
   x,y,w,h=ch.get_charbox(i)
   lines.append((612-(y+h)/2,(x+w)/2,t))
 edges=[174,202,238,273,313,348,383,418,456,497,547,597,647]
 row=[];y0=-10
 for y,x,t in sorted(lines):
  if y>y0+6:
   row.append((round(y),[[]for _ in range(14)]));y0=y
  row[-1][1][bisect_right(edges,x)].append((x,t))
 return [(y,[''.join(t for x,t in sorted(v))for v in r]) for y,r in row]
xlate=str.maketrans('EPQIRF!*=%TXU+7SO;V<','BKUD0912345678.-:mPS')

# Appendix IV uses a non-Unicode subset. Map the visible glyphs in situ, only
# for these pinned pages and columns. Numeric superscripts in prose are unrelated.
groups=[
 (262,0,'Bellekeno','siderite','2'),(263,301,'Bellekeno','quartz','2–3'),(263,475,'Bellekeno','siderite','6'),
 (266,442,'Bellekeno','sphalerite','7'),(268,400,'Bellekeno','siderite','9'),(269,359,'Bellekeno','sphalerite','9'),
 (270,189,'Bellekeno','quartz','8'),(271,118,'Bellekeno','calcite','12'),(271,301,'Keno 700','quartz','1'),
 (272,169,'Homestake','quartz','1'),(272,478,'Silver King','siderite','6 (?)'),
 (273,268,'Keno 700','siderite','6 (?)'),(273,436,'Alice','siderite','6'),
 (274,189,'Alice','sphalerite','7'),(274,385,'Pool','sphalerite','9'),(275,175,'Pool','calcite','12')]
def belle():
 out=[];seq=Counter()
 with pdf.PdfDocument(d/'ha0.pdf')as b:
  for i in range(262,276):
   for y,raw in ha_grid(b[i-1]):
    r=[v.translate(xlate)for v in raw]
    if not (r[1].isdigit()and r[2].isdigit()):continue
    g=max(j for j,(p,h,*_)in enumerate(groups)if (p,h)<(i,y))
    _,_,mine,mineral,stage=groups[g]
    seq[g]+=1
    r[0]=r[0].replace('abW','HOM').replace('&)-03','Alice')
    r[13]=r[13].replace('W(4','Mar').replace('&:4','Apr')
    assert re.fullmatch(r'(?:BKUD09-\d+:.*m|K0\d-\d+:.*m|HOM-053|Alice)',r[0]),r
    assert re.fullmatch(r'\d\d-(?:Mar|Apr)-11',r[13])
    if r[1]=='119':
     assert i==264 and (r[4],r[6])==(':B9?G','HD?J')
     r[4],r[6]='269.0','-8.5' # two bold entries read in page image
    assert all(not z or math.isfinite(float(z))for z in r[4:13])
    assert r[3] in ('P','S','PS','')
    out.append(dict(page=i,group=g+1,mine=mine,host=mineral,stage=stage,sample=r[0],fi=r[1],chip=r[2],timing=r[3],
     Th=r[4],Te=r[5],Tm=r[6],TmCl=r[7],ThCO2=r[8],TmCO2=r[9],final=r[10],ice=r[11],clathrate=r[12],
     date=r[13],y_pt=y,glyph_row='|'.join(raw)))
 layout=pages_of('ha0')
 for p in range(262,276):
  t=layout[p-1]
  assert t.count('SW(4S!!')+t.count('S&:4S!!')==sum(r['page']==p for r in out)
 missing=set(range(1,289))-{int(r['fi'])for r in out}
 assert missing=={9,17,18,19,20,21,22,67,70,114,122,220,236,239}
 assert len(out)==274 and [seq[g]for g in range(16)]==[20,8,77,48,20,11,19,7,12,16,7,6,6,8,8,1],seq
 assert [t['fi']for t in out if not t['timing']]==['32','33','16']
 save('belle',out)
 print('Bellekeno and district',len(out),seq)
def cutcols(line,limits):
 cols=[line[l:r].strip()for l,r in zip([0]+limits,limits+[None])]
 assert ' '.join(' '.join(cols).split())==' '.join(line.split()),(line,cols)
 return cols
def keg():
 lines=pages_of('pr0')
 out=[]
 for page in (205,206):
  for line in lines[page-1].splitlines():
   if not re.match(r'\s*1[01]-',line):continue
   if page==205:
    bore,depth,place,n,fia,host,fluid,timing,first,ice,th,sa,l,v=line.split()
    clath=carbon=td=sb=solid=''
   else:
    bore,depth,place,n,fia,fluid,timing=line[:58].split()
    host='Qtz-4'
    first,clath,carbon,ice,th,td,sa,sb,l,v,solid=cutcols(line[58:],[8,19,29,39,46,54,65,76,85,91])
   assert timing in ('P','S','PS') and all(not t or math.isfinite(float(t.rstrip('*')))for t in [n,fia,first,ice,th,sa,l,v,clath,carbon,td,sb,solid]),line
   out.append(dict(page=page,row=1+sum(x['page']==page for x in out),location=bore+' '+depth,area=place,count=n,
    fia=fia,host=host,fluid=fluid,timing=timing,first=first,clath=clath,carbon=carbon,ice=ice,Th=th,Td=td,
    sal_ice=sa,sal_clath=sb,liquid=l,vapour=v,solid=solid,raw=' '.join(line.split())))
 assert len(out)==50 and sum(t['page']==205 for t in out)==22
 save('keg',out)
 print('Keg',len(out),sum(int(t['count'])for t in out))
def therm(lines):
 arr=[];sample=chip=section=''
 for i,line in enumerate(lines[333].splitlines()[3:58],1):
  raw=cutcols(line,[12,19,29,40,55,65,75,87,97,106])
  label,b,c,num,host,co2,m1,cl,hc,m2,th=raw
  if label:sample=label;chip=section=''
  chip=b or chip;section=c or section
  assert num and host in ('Quartz','Ankerite','Barytocalcite',''),raw
  assert all(not x or math.isfinite(float(x))for x in raw[5:])
  arr.append(dict(row=i,sample=sample,chip=chip,section=section,number=num,host=host,TmCO2=co2,ice1=m1,
   TmCl=cl,ThCO2=hc,ice2=m2,Th=th,as_printed='|'.join(raw)))
 save('thermo',arr)
 print('C2',len(arr),Counter(t['host']for t in arr if t['Th']))
gas_fields='H2 He CH4 H2O N2 H2S Ar CO2 SO2 C2H4 C2H6 C3H6 C3H8 C4H8 C4H10 Benzene mol'.split()
def gases(lines):
 data=[];means=[]
 for p in range(330,334):
  rows=lines[p-1].splitlines()
  for i,line in enumerate(rows):
   if not line.strip().startswith('#'):continue
   sample=' '.join(rows[i-1].split()[1:])
   cols=line.split()[1:-2]+['Weighted mean']
   vals=[r.split()[-len(cols):] for r in rows[i+1:i+18]]
   assert all(re.fullmatch(r'\d+(?:\.\d+)?(?:E-\d+)?|#####',t)for v in vals for t in v)
   block=[]
   for j,col in enumerate(cols,1):
    v={name:nums[j-1] for name,nums in zip(gas_fields,vals,strict=True)}
    total=sum(D(v[n])for n in gas_fields[:-1])
    r=dict(page=p,sample=sample,run=col,col=j,**v,total=str(total))
    data.append(r)
    if col!='Weighted mean':block.append(r)
   for name in gas_fields[:-1]:
    calc=''
    if all(t['mol']!='#####' for t in block):
     calc=round(sum(D(t[name])*D(t['mol'])for t in block)/sum(D(t['mol'])for t in block),7)
    means.append(dict(sample=sample,gas=name,bursts=len(block),printed=data[-1][name],calculated=calc))
 assert len(data)==70 and [t['run']for t in data if t['mol']=='#####']==['9286d']
 save('gases',data);save('means',means)
 print('Gas',len(data),min(float(t['total'])for t in data),max(float(t['total'])for t in data))
def spots(lines):
 records=[]
 for i in range(318,326):
  for l in lines[i-1].splitlines():
   if '@'not in l:continue
   spot,sample,value,err=l.split()
   g=re.search(r'_(Py|Ba)_(\d+)@',spot)
   records.append(dict(page=i,spot=spot,sample=sample,host='pyrite'if i<322 else 'barite',label=''.join(g.groups()),value=value,err=err))
 assert len(records)==371
 save('spots',records)
def lab():
 pages=pages_of('ma0')
 for fn in (belle,keg,lambda:therm(pages),lambda:gases(pages),lambda:spots(pages)):fn()

def isotopes(a,g):
 import pyproj,shapely as sh
 xy=pyproj.Transformer.from_crs(4326,3578,always_xy=True)
 ll=pyproj.Transformer.from_crs(3578,4326,always_xy=True)
 occ={t['MINFILE_NUMBER']:t for t in a['yk'].values()}
 save('deposits',[dict(key=i,number=t['MINFILE_NUMBER'],name=t['MINFILE_NAME'],status=t['DEPOSIT_STATUS'],
      flag=t['PRODUCER_IND'],commodity=t['MAIN_COMMODITY'],alias=t['ALIAS'],longitude=t['LONGITUDE_DD'],
      latitude=t['LATITUDE_DD'],url=t['LINK_TO_DOCUMENT'],file=t['file'])for i,t in a['yk'].items()])
 catalogue=[];possible={}
 sp=read('spots')
 for i,t in a['ys'].items():
  distance=sh.Point(*xy.transform(t['LONGITUDE_DD'],t['LATITUDE_DD'])).distance(g['ys'][i])
  lon,lat=ll.transform(g['ys'][i].x,g['ys'][i].y)
  link=occ.get(t['MINFILE_NUMBER'])if t['JURISDICTION']=='Yukon'else None
  keys=list(t)
  r={k:t[k]for k in keys[:7]+keys[8:10]+keys[keys.index('JURISDICTION'):keys.index('COMMENTS')]+['file']}
  catalogue.append(dict(**r,geometry_lon=round(lon,8),geometry_lat=round(lat,8),offset_m=round(distance,3),
             deposit=link['OBJECTID']if link else ''))
  if t['REFERENCE']=='Magnall, 2015':
   possible[i]=[j for j,p in enumerate(sp,1)if t['SAMPLE_NUM'].split()[-1]==p['sample']
     and p['host']==t['MINERAL_S'] and p['label']==t['GENERATION_S']
     and abs(D(p['value'])-D(str(t['S34_VCDT'])))<=D('.05')
     and abs(D(p['err'])-D(str(t['S34_ERR'])))<=D('.05')]
 save('isotopes',catalogue)
 assert [r['OBJECTID']for r in catalogue if r['offset_m']>2]==[330,2383,2384]
 print('Catalogue',sum(bool(r['deposit'])for r in catalogue),Counter(map(len,possible.values())))
 # Hold one assignment fixed, then see whether the other rows can
 # all be assigned different original rows by augmenting paths.
 def fits(i0=0,j0=0):
  taken={}
  def visit(i,used):
   for j in possible[i]:
    if j==j0 or j in used:continue
    used.add(j)
    if j not in taken or visit(taken[j],used):
     taken[j]=i
     return True
   return False
  return all(visit(i,set())for i in possible if i!=i0)
 assert len(possible)==363 and all(possible.values())
 full=fits()
 matches=[]
 for i,choices in possible.items():
  viable=[j for j in choices if fits(i,j)]if full else []
  matches.append(dict(key=i,candidates=' '.join(map(str,choices)),feasible=' '.join(map(str,viable)),
   verdict='Unique at tolerance' if len(choices)==1 else 'Unique if one to one' if len(viable)==1 else 'Ambiguous'))
 print('At printed precision',full,Counter(t['verdict']for t in matches),len(set(sum(possible.values(),[]))))
 save('matches',matches)
def spatial(a,g):
 import shapely as sh,pyproj
 ll=pyproj.Transformer.from_crs(3578,4326,always_xy=True)
 save('roads',[dict(key=i,pit=t['PIT_ID'],name=t['PIT_NAME'],kind=t['SOURCE_DESCRIPTION'],road=t['HIGHWAY_NAME'],
     km=t['KILOMETRE_POST'],longitude=round(ll.transform(p.x,p.y)[0],7),latitude=round(ll.transform(p.x,p.y)[1],7),file=t['file'])
     for i,p in g['yg'].items() for t in [a['yg'][i]]])
 inside=[];overlap=[]
 for k in ('ya','yu'):
  for src in ('yg','yt','yk','yu'):
   if src==k:continue
   ids=list(g[src])
   tree=sh.STRtree(list(g[src].values()))
   for i,poly in g[k].items():
    if not poly.is_valid:continue
    for j in sorted(ids[x]for x in tree.query(poly,predicate='intersects')):
     p=g[src][j]
     if src=='yu':
      area=poly.intersection(p).area
      if area<=0:continue
      overlap.append(dict(area=k+str(i),other='yu'+str(j),intersection_m2=round(area,5),
        area_pct=round(100*area/poly.area,5),other_pct=round(100*area/p.area,5)))
     else:
      inside.append(dict(area=k+str(i),layer=src,object_id=j,relation='Inside'if poly.contains(p)else'Boundary',
       edge_m=round(poly.boundary.distance(p),3)))
 print('Intersections',Counter((r['area'][:2],r['layer'])for r in inside),len(overlap))
 save('inside',inside);save('overlap',overlap)

# Table 3.2, printed pp. 70–71. Transcribed from indexed text, no local PDF.
thesis="""БК-15-1 6.70 235 65,3 341,0 1,38 11,2 135,3 5,19 15,5 1,3 8,89 0,065 564,9
БК-88-144 6,70 – 17,7 8,20 0,62 1,51 10,4 1,40 0,20 1,10 9,80 – 40,4
БК-15-3 6,02 279 14 384,8 1,95 5,74 124,2 6,59 18,5 2,79 12 0,068 552,8
БК-15-7 2,97 466 0 1562 4,15 151,1 339,3 250,1 36,7 4,39 34,2 0,065 2348
БК-15-8 2,59 526 0 671,6 4,6 50 167,9 89,9 10,3 0,89 28,7 0,075 995,2
БК-02-12 6,04 – 13,7 12,0 2,51 2,39 9,50 0,59 0,75 0,44 3,50 0,063 41,8
БК-83-38 6,77 – 33,9 9,50 1,50 0,15 12,8 2,40 4,30 0,80 – – 65,3
БК-88-106 6,56 – 11,0 6,40 0,40 1,07 7,30 0,80 0,40 0,60 6,70 0,034 28,0
БК-88-118 6,60 – 14,6 13,4 0,45 0,15 7,90 1,20 0,40 0,70 11,3 – 38,60"""
def lakes():
 cols='pH Eh CO2 HCO3 SO4 Cl F Ca Mg Na K total_ions Si P Sr Mn Fe Zn Cu Pb Ni Cd Co Al'.split()
 col2='pH Eh HCO3 SO4 Cl F Ca Mg Na K Si P mineralization'.split()
 t=pages_of('irj')[100]
 lines=t[t.index('1-В'):].splitlines()
 assert lines[0].split()==['1-В','1-С','2','3','4','5-0м','5-7м','5-14м','6']
 block=[r.split()[-9:]for r in lines[1:]if r.strip()][:24]
 names=['Bukuka · east','Bukuka · north','Spokoyninskoye','Bom-Gorkhon','Pervomayskoye',
        'Sherlovogorsk · surface','Sherlovogorsk · 7 m','Sherlovogorsk · 14 m','Zavitinskoye',
        'Kapitalnaya · adit 1','Sushanika · adit 4','Kalenikha · waste seep','Kalenikha · underflow',
        'Bukuka · east · К.1','Bukuka · north · К.2','Kalanguy stream','Karuy stream','Ozernaya stream']
 out=[]
 for j in range(18):
  if j<9:
   sample=lines[0].split()[j]
   vals=[line[j]for line in block]
   source='Chechel 2018';page=101
  else:
   sample,*vals=thesis.splitlines()[j-9].split()
   source='Chechel thesis · indexed text only';page=70 if j<16 else 71
  for field,s in zip(cols if j<9 else col2,vals,strict=True):
   unit='pH' if field=='pH' else 'mV'if field=='Eh' else 'µg/L'if field in cols[15:]else 'mg/L'
   state={'–':'Not measured','н.о.':'Undetected'}.get(s,'Printed')
   value=str(D(s.replace(',','.'))) if state=='Printed' else ''
   out.append(dict(key=j+1,sample=sample,location=names[j],source=source,page=page,field=field,
        printed=s,unit=unit,value=value,state=state))
 assert len(out)==333 and [t['value']for t in out if t['field']=='SO4'and t['key']in (1,2,14,15)]==['300.0','25.0','671.6','12.0']
 save('lakes',out)
def stages():
 # PDF pages. Labelled stages are not interchangeable between districts.
 entries=[
 ('Keg','pr0',154,'Fig. 5.5J','Sphalerite-2','Hydrous silicates','Overprint','Tremolite, talc, hornblende and clinozoisite needles on sphalerite. Stage 2b alters existing sulphides.'),
 ('Keg','pr0',154,'Stage 2b','Stage 1 and 2a sulphides','Silicates and apatite with quartz','Rims','The margins carry fine mats and intergrown quartz. This supplies order without identifying a source fluid.'),
 ('Keg','pr0',154,'Stage 3a–c','Stages 1 to 2b','Stage 3 fractures','Local cuts','Only rare intersections with earlier mineralization. Do not transfer a cut to every inclusion assemblage.'),
 ('Keg','pr0',155,'Stage 3b','Quartz-4','Galena-2','Association','The minerals share a stage. A quartz-4 analysis alone cannot date the galena or distinguish 3a from 3b.'),
 ('Keg','pr0',156,'Fig. 5.7J–L','Earlier mineralization','Quartz-5, calcite-4 and zeolite','Crosscut','Late narrow fractures traverse prior mineralization. Stage 4 is distinct from the quartz-4 analyses.'),
 ('Keg','pr0',160,'Quartz-2','Quartz-2','Trails of inclusions','Secondary','Trails traverse a crystal. Its growth need not date the trapped water.'),
 ('Macmillan Pass','ma0',148,'Fig. 4.6B–E','Stage 1 ankerite','Stage 2 quartz and barytocalcite','Author sequence','Growth zones in ankerite host aqueous inclusions. Quartz and barytocalcite contain aqueous and carbonic populations. Proximity to sulphides informs the ore-fluid interpretation.'),
 ('Macmillan Pass','ma0',148,'Table 4.1 discussion','Milky quartz Q1','Clear quartz Q2','Optical comparison','Both can occur in one vein. No systematic correlation claimed. Do not translate Q1 and Q2 into Stage 1 and Stage 2.'),
 ('Keno Hill','ha0',262,'Appendix IV, pp. 262–270','Siderite 2','Siderite 6 and 9','Repeated host','The appendix assigns several stages to one mineral at Bellekeno. Separate primary and secondary inclusions before comparing temperatures.'),
 ('Keno Hill','ha0',270,'Appendix IV, pp. 266–270','Sphalerite 7','Sphalerite 9','Repeated host','Stage labels follow the table headings. Numerical order alone cannot establish the timing of each inclusion.')]
 save('events',[dict(key=i,region=s,file='buk88/'+f+'.pdf',page=p,locator=q,first=x,second=y,relation=r,scope=t)
        for i,(s,f,p,q,x,y,r,t)in enumerate(entries,1)])
 # Table 4.1 is a page image. Link the seven repeated carbon dioxide cells
 # to their numeric C.1 transcription, and keep the eighth mean separate.
 arr=[]
 for name,v in zip(['TYK1-7','TYK1-9 Q2','TYK1-11 Q1','82-86A-22 Q2','82-86A-37 Q2','TYK1-9 Q1','TYK1-11 Q2','TY71-13 Q2'],
      '24.98 8.35 45.18 57.54 39.40 21.06 23.46 29.28'.split()):
  alias=name.removeprefix('82-')if name=='82-86A-22 Q2'else name
  c=[t for t in read('means')if t['sample']==alias and t['gas']=='CO2']
  assert c[0]['printed']==v if c else name=='TYK1-11 Q2'
  arr.append(dict(sample=name,CO2=v,appendix=alias if c else '',n=c[0]['bursts']if c else 7,page=171))
 save('carbon',arr)
def diagrams(g):
 from shapely.geometry import Polygon
 def points(poly):
  return [[[round(x,2),round(y,2)]for x,y in ring.coords]for h in ([poly] if isinstance(poly,Polygon)else poly.geoms) for ring in [h.exterior,*h.interiors]]
 def geom(k):return g[k[:2]][int(k[2:])]
 panels=[]
 for t in read('overlap'):
  x,y=t['area'],t['other']
  a,b=geom(x),geom(y)
  x0,y0,x1,y1=a.union(b).bounds
  scale=max(x1-x0,y1-y0)
  def draw(poly):
   return [[[round((i-x0)/scale*300,2),round((y1-j)/scale*300,2)]for i,j in ring]for ring in points(poly.simplify(scale/900))]
  markers=[]
  for u in read('inside'):
   if u['area']not in [x,y]:continue
   code=u['layer']+u['object_id']
   p=geom(code)
   markers.append([code,round((p.x-x0)/scale*300,2),round((y1-p.y)/scale*300,2)])
  panels.append(dict(area=x,other=y,span_m=round(scale,1),a=draw(a),b=draw(b),markers=markers))
 return panels

# Indexed Table 6 text. Keep the first sample spelling, Tradewell spelling,
# AJSP-3 coordinate and the rows printed as dashes open until image review.
akrows="""1045|South Pit|7860-1|58 18 30|134 21|GN|19.572|15.687|38.898
1086|South Pit|AJSP-3|58 18 30|134 21|GN|19.539|15.655|38.775
1082|South Pit|AJ-3759|58 18 30|134 21|GN|19.544|15.646|38.724
1081|Level 4, 400 Stope|AJ-3756|58 18 30|134 21|GN|19.558|15.662|38.819
0|Level 4, 400 Stope|AJ-3757|58 18 30|134 21|GN|—|—|—
0|Level 4, 400 Stope|AJ-3758|58 18 30|134 21|GN|—|—|—
0|L-6 Silver Bow fault|AJ-3851|58 18 30|134 21|GN|—|—|—
0|Level 6, 91 Winze|AJ-3852|58 18 30|134 21|GN|—|—|—
0|Level 6, 800 Stope|AJ-3853|58 18 30|134 21|GN|—|—|—
0|Level 7, 800 Stope|AJ-3898|58 18 30|134 21|GN|—|—|—
0|Level 7, 830 Stope|AJ-3847|58 18 30|134 21|GN|—|—|—
1084|Level 8, 53 Winze|AJ-3845|58 18 30|134 21|GN|19.553|15.674|38.820
1085|Level 8, 1000 Stope|AJ-3846|58 18 30|134 21|GN|19.553|15.676|38.845
1083|Level 9, 1010 Stope|AJ-3844|58 18 30|134 21|GN|19.578|15.685|38.862
1089|Ascension|I-3763|58 16 52|134 18 38|GN|19.513|15.667|38.854
0|Ascension|I-3764|58 16 52|134 18 38|GN|—|—|—
1087|Ground Hog|GH-3671|58 15|134 20|GN|19.545|15.663|38.796
0|Ground Hog|GH-3672|58 15|134 20|GN|—|—|—
0|Reagan|R-3766|58 16 30|134 16 50|GN|—|—|—
1122|Perseverance|P-3670|58 18|134 20|GN|19.535|15.650|38.748
0|Glacier Mine|GM-3765|58 17 10|134 18 50|GN|—|—|—
1091|Tradewell|JA0143R9|58 15 42|134 22 10|CP, PY|18.554|15.537|38.113"""
def compare():
 import pyproj,numpy as np
 iso=read('isotopes')
 rows={r['OBJECTID']:r for r in iso}
 alaska=[]
 for i,line in enumerate(akrows.splitlines(),1):
  key,name,sample,lat,lon,host,a,b,c=line.split('|')
  match=''
  if key!='0':
   r=rows[key]
   assert [D(r['PB'+k+'_204'])for k in ['206','207','208']]==[D(a),D(b),D(c)]
   assert sample==r['SAMPLE_NUM']or key=='1045'
   match={'1045':'Sample spelling conflict','1091':'Locality spelling conflict','1086':'Latitude differs'}.get(key,'Sample and ratios agree')
  alaska.append(dict(row=i,locality=name,sample=sample,latitude_N=lat,longitude_W=lon,host=host,
      Pb206=a,Pb207=b,Pb208=c,ys=key if key!='0' else '',comparison=match or 'No ratios in indexed row',
      basis='Indexed text only · USGS OFR 87-259 Table 6 · Juneau',url='https://pubs.usgs.gov/of/1987/0259/report.pdf#page=30'))
 save('alaska',alaska)
 geod=pyproj.Geod(ellps='WGS84')
 # Use the tabulated coordinates. Repeat with the geometry to expose rank changes.
 windows=table('Overprint-cases')
 members=table('Overprint-records')
 coords=[(np.array([float(r[k])for r in iso]),np.array([float(r[l])for r in iso]))
         for k,l in [('LONGITUDE_DD','LATITUDE_DD'),('geometry_lon','geometry_lat')]]
 def closest(x,y,idx):
  a,b=coords[idx]
  dd=geod.inv(np.full(len(a),float(x)),np.full(len(a),float(y)),a,b)[2]
  minimum=min(dd)
  return round(minimum,2),' '.join(iso[j]['OBJECTID']for j in np.where(dd<=minimum+.001)[0])
 hits=[]
 for t in members:
  a,b=closest(t['longitude'],t['latitude'],0)
  c,e=closest(t['longitude'],t['latitude'],1)
  hits.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
       distance_m=a,ids=b,geometry_m=c,geometry_ids=e))
 save('nearest',hits)
 out=[]
 for r in windows:
  tag=r['tag'];a,b=closest(r['lon'],r['lat'],0)
  subset=[t for t in hits if t['candidate']==tag]
  t=min(subset,key=lambda v:v['distance_m'])
  out.append(dict(candidate=tag,region=r['region'],mineral=r['mineral'],centre_m=a,centre_ids=b,
      members=len(subset),within_1km=sum(t['distance_m']<=1000 for t in subset),
      within_5km=sum(t['distance_m']<=5000 for t in subset),
      nearest_m=t['distance_m'],nearest_code=t['code'],label=t['name'],evidence=t['evidence'],ids=t['ids']))
 save('windows',out)
 print('Near',[(t['candidate'],t['within_1km'],t['within_5km'],t['nearest_m'])for t in out if t['nearest_m']<500000])
 assert len(hits)==2851 and len(out)==54


def pair_check():
 rows=read('nearest')
 lookup={(r['candidate'],r['code'],r['row']):r for r in rows}
 assert len(lookup)==len(rows)
 windows=read('windows')
 out=[]
 for i,t in enumerate(table('Overprint-pairs'),1):
  k=t['candidate']
  a,b=[lookup[k,t[s+'_code'],t[s+'_row']]for s in ['listed','unlisted']]
  assert a['evidence']=='listed'and b['evidence']=='unlisted'
  def both(q):return ' '.join(v for v in a[q].split() if v in b[q].split())
  out.append(dict(row=i,candidate=k,trial=t['match'],mineral=next(v['mineral']for v in windows if v['candidate']==k),
    listed=a['code'],listed_m=a['distance_m'],listed_ids=a['ids'],unlisted=b['code'],unlisted_m=b['distance_m'],unlisted_ids=b['ids'],
    common=both('ids'),geometry_common=both('geometry_ids')))
 assert len(out)==159 and sum(bool(t['common'])for t in out)==154
 assert sum(t['candidate']=='L13' and bool(t['common'])for t in out)==7
 save('pairs',out)


# Use the thesis pages independently of the later survey table. PDF glyph
# encodings change between tables. Column, line and unit are page-specific.
def htables():
 lines=pages_of('ha0')
 sulphur=lines[58].splitlines()
 def spell(k):
  return re.sub(r':0+(?=\d)',':',''.join(k.split())).replace('BKUD09-','BKUD-')
 legend={'1':'arsenopyrite','2':'pyrite','3':'sphalerite','4':'pyrite + sphalerite',
         '5':'galena','7':'sphalerite','8':'galena','Late (?)':'pyrite'}
 num=str.maketrans('.0>;"214#76/3','0123456789.-:')
 names={'8-9:':'BKUD','8-':'BK','-.7':'K09','-.4':'K07','-.1':'K06','-.#':'K08','@QR':'EAG','GFH':'HOM','JFK':'POR','$J':'SP','G@O':'HEC','$-':'SK'}
 rows=[]
 for col,stages in [('L',[(8,8,'1'),(10,12,'2'),(14,23,'3'),(25,45,'4')]),
                     ('R',[(8,10,'5'),(12,16,'7'),(18,42,'8'),(44,45,'Late (?)')])]:
  for lo,hi,label in stages:
   for i in range(lo,hi+1):
    part=sulphur[i][3:53] if col=='L'else sulphur[i][57:]
    raw,place,val=part.strip().split()
    a,b=raw.split('/',1)
    sample=names[a]+'-'+b.replace('ABCD%E)','surface').replace('?','L').replace('&','m').replace('!','').translate(num)
    value=val.strip('!').translate(num)
    assert D(value).is_finite()
    rows.append(dict(row=str(len(rows)+1),column=col,page=59,line=i+1,sample=sample,stage=label,host=legend[label],CDT=value))
 assert len(rows)==70
 save('sulphur',rows)
 lead=[]
 samples=['BKUD09-163:16.5m','BKUD09-160:54.5m','BKUD09-158:37m','BKUD09-171:32.8m','BK-021:surface',
        'BK-L750-572','K07-66:146m','K07-109:87.8m','K09-187:201.2m','BKUD09-134',
        'BKUD09-143:52.8m','BKUD09-143:54m','BKUD09-144:38.5m','HOM-051:surface','POR-056:surface',
        'K06-25:44m','LQ-007:surface','K08-161:229.7m']
 ratios=['PB208_204','PB207_204','PB206_204','PB207_206']
 for j,s in enumerate(samples,1):
  fields=lines[61].splitlines()[8+j].split()[-8:]
  vals=[t.strip('!').translate(str.maketrans('(#9,7"+:8)','0123456789'))for t in fields]
  assert len(vals)==8 and all(D(v).is_finite()for v in vals)
  lead.append(dict(row=str(j),page=62,sample=s,**dict(zip([name+u for name in ratios for u in ('','_2SE')],vals))))
 save('lead',lead)
 audits=[]
 for r in read('isotopes'):
  if r['REFERENCE']!='Hantelmann, 2013':continue
  k=spell(r['SAMPLE_NUM'])
  for tag,source in [('S',rows),('Pb',lead)]:
   if tag=='S':
    if not r['S34_VCDT']:continue
    def same(t):return t['host']==r['MINERAL_S'] and t['stage']==r['GENERATION_S'].replace('Stage ','')and D(t['CDT'])==D(r['S34_VCDT'])
   else:
    if not r['PB206_204']:continue
    def same(t):return all(D(t[q])==D(r[q])for q in ratios[:3])
   site=[t['row']for t in source if spell(t['sample'])==k]
   signature=[t['row']for t in source if same(t)]
   agree=[j for j in site if j in signature]
   audits.append(dict(key=r['OBJECTID']+'-'+tag,ys=r['OBJECTID'],series=tag,sample=r['SAMPLE_NUM'],at_label=' '.join(site),
      by_fields=' '.join(signature),both=' '.join(agree),verdict='Fields coincide' if agree else 'Fields differ' if site else 'No equal label'))
 print('Original vs YGS',Counter((r['series'],r['verdict'])for r in audits))
 assert [r['key']for r in audits if r['both']]==['2028-S','2028-Pb','2029-S']
 assert Counter(t['series'] for t in audits if t['by_fields'])=={'S':67,'Pb':16}
 assert [(t['at_label'],t['by_fields'])for t in audits if t['key']=='2188-S']==[('12','42')]
 survey=read('isotopes')
 published=Counter((r['host'],r['stage'],D(r['CDT'])) for r in rows)
 compiled=Counter((r['MINERAL_S'],r['GENERATION_S'].replace('Stage ',''),D(r['S34_VCDT']))for r in survey
          if r['REFERENCE']=='Hantelmann, 2013' and r['S34_VCDT'])
 assert sorted(d for _,_,d in (published-compiled).elements())==list(map(D,['-9.4','-1.5','-1.4']))
 assert published-compiled==Counter((h,s,-d) for h,s,d in (compiled-published).elements())
 save('comparison',audits)

def ties():
 # Test equal printed drill-hole depths before comparing the S host and stage.
 b=[t for t in read('belle')if t['mine']=='Bellekeno']
 chem=[r for r in read('isotopes')if r['MINFILE_NUMBER']=='105M 082'and r['JURISDICTION']=='Yukon']
 assert len(chem)==53 and all(r['REFERENCE']=='Hantelmann, 2013' for r in chem)
 links=[]
 for j,label in enumerate(sorted({t['sample']for t in b}),1):
  at=[r for r in chem if re.sub(r':0+(?=\d)',':',''.join(r['SAMPLE_NUM'].split()))==label]
  fi=[t for t in b if t['sample']==label]
  same=[t['fi']for t in fi if any(t['host']==r['MINERAL_S'] and 'Stage '+t['stage']==r['GENERATION_S']for r in at)]
  original=[t for t in read('sulphur')if t['sample']==label.replace('BKUD09-','BKUD-')]
  assert not any(t['host']==v['host']and t['stage']==v['stage']for t in original for v in fi)
  links.append(dict(key=j,sample=label,table46=' '.join(t['row']for t in original),ys=' '.join(r['OBJECTID']for r in at),inclusions=' '.join(t['fi']for t in fi),
        survey_only=' '.join(same),test='Stage conflict' if same else 'Depth only' if at else 'No depth match'))
 assert len(links)==15 and sum(bool(r['ys'])for r in links)==7
 assert [r['ys']for r in links if r['survey_only']]==['2188']
 assert [r['survey_only']for r in links if r['survey_only']]==[' '.join(map(str,range(259,269)))]
 save('depths',links)

def originals_check():
 a,g=originals()
 producers(a,g,survey(a,g))
 spatial(a,g)
 isotopes(a,g)
 compare()
 pair_check()
 htables()
 lab()
 ties()
 stages()
 lakes()
 blob(root/'Vugg-Yukon-outlines.json',(json.dumps(diagrams(g),separators=(',',':'))+'\n').encode())
 sources=[]
 urls=urlmap()
 if (d/'papers.json').exists():urls.update({'buk88/'+k:v for k,v in get('papers').items()})
 for k in ['ha','ma','pr']:
  pdfpath=d/(k+'0.pdf')
  t=get(k+'t')['_embedded']['bitstreams'][0]
  assert t['sizeBytes']==pdfpath.stat().st_size
  assert hashlib.new(t['checkSum']['checkSumAlgorithm'].lower().replace('-',''),pdfpath.read_bytes()).hexdigest()==t['checkSum']['value']
 names=[k+j for k in ['ha','ma','pr']for j in ['0.pdf','t.json','b.json']]
 for file in list(inputfiles())+['buk88/'+k for k in names+'irj.pdf irj.jpg lakes.html mag16.pdf ykmet.xml ysmet.xml'.split()]:
  content=Path(file).read_bytes()
  sources.append(dict(file=file,url=urls[file],bytes=len(content),sha256=sha(content)))
 save('sources',sources)
def build(original):
 if original:originals_check()
 tables={}
 for name,n in dict(areas=2283,producers=35,belle=274,keg=50,thermo=55,gases=70,means=112,carbon=8,spots=371,
       isotopes=2628,matches=363,deposits=3223,roads=678,inside=450,overlap=57,lakes=333,events=10,sources=72,windows=54,alaska=22,depths=15,pairs=159,sulphur=70,lead=18,comparison=88).items():
  rows=read(name)
  assert n==0 or len(rows)==n,(name,len(rows))
  fields=[k for k in rows[0]if k not in ('glyph_row','raw','as_printed','alias')]
  tables[name]=[fields,[[t[k]for k in fields]for t in rows]]
 assert Counter(t['verdict']for t in read('matches'))=={'Unique at tolerance':293,'Unique if one to one':6,'Ambiguous':64}
 assert read('spots')[351]==read('spots')[352] and len({t['spot']for t in read('spots')})==370
 assert len([t for t in read('means')if t['calculated']])==96
 assert [(r['at_label'],r['by_fields'],r['both'])for r in read('comparison')if r['key']=='2188-S']==[('12','42','')]
 assert [(r['stage'],r['CDT'])for r in read('sulphur')if r['row']=='12']==[('3','1.0')]
 assert sum(int(t['count'])for t in read('keg'))==99
 assert sum(bool(t['Th'])for t in read('thermo'))==39
 assert all(abs(D(t['total'])-100)<=D('.01') for t in read('gases'))
 for t in read('sources'):
  if original:assert sha(Path(t['file']).read_bytes())==t['sha256']
 data=dict(tables=tables,outlines=json.loads((root/'Vugg-Yukon-outlines.json').read_bytes()))
 buf=(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script' not in buf.lower()
 blob(root/'Vugg-Yukon.json',buf)
 print('Replayed 2,256 records, 57 intersections, 363 isotope links, 333 water fields and',len(buf),'reader bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Yukon*')if p.suffix in ('.csv','.json')}==manifest['yukon_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-Yukon.json').read_bytes().strip())==1
 mapped={k for k in rows if k.startswith(('YGD-','YAU-','YAT-','YPM-'))}
 assert mapped=={t['site']for t in read('workings')}
 for t in read('workings'):
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Canada']==r[2:4]
  assert t['commodity']==', '.join(v for v in r[4:6]if v)
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

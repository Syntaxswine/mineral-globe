"""South Africa operating references, farm checks and Kazakhstan mining licenses."""
from pathlib import Path
from collections import Counter, defaultdict
import csv, json, re, zipfile, warnings, hashlib
from functools import lru_cache
import openpyxl
import turgai as tg
from turgai import pack,sha
import sary
D=Path(__file__).resolve().parent/'veld48'
ROOT=sary.ROOT
def read(f):return (D/f).read_bytes()
def url(f):return read(f+'.url').decode().strip()
@lru_cache(None)
def fp(f):return sha(read(f))
def book(f):return openpyxl.load_workbook(D/(f+'.xlsx'),read_only=True,data_only=True)
def clean(q):return ' '.join(str('' if q is None else q).split())
def getrows(f,k):
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',UserWarning)
  a=book(f)
  rows=[[clean(x)for x in r]for r in list(a.worksheets[k].values)[1:]]
  a.close()
  return rows
import shapely as sh,pyogrio as io
import numpy as np
from pyproj import Transformer,Geod
def polys(f):
 info,_,gs,fields=io.raw.read(D/f)
 return dict(zip(fields[list(info['fields']).index('shapeName')],sh.from_wkb(gs)))
def geo():
 za=sh.union_all(list(polys("adm.geojson").values()))
 provinces=polys("adm1.geojson")
 return za,provinces
def which(p,g):
 return [k for k,v in g.items()if v.contains(p)]
def trim(s):return re.sub(r'[^A-Z0-9]','',str(s or '').upper())
def province(s):
 for v in ['EASTERN CAPE','WESTERN CAPE','NORTHERN CAPE','FREE STATE','KWAZULU NATAL','NORTH WEST','LIMPOPO','GAUTENG','MPUMALANGA']:
  if trim(s).endswith(trim(v)):return trim(v)
 return ''
def identifiers():
 index=defaultdict(list)
 for f in sorted((D/'farm').glob('*.json')):
  for q in json.loads(f.read_bytes())['features']:
   t=q['attributes']
   if t['FARMNAME'] and t['PARCEL_NO']:index[trim(t['FARMNAME']),int(t['PARCEL_NO'])].append(t)
 return index
def land(rows,idx,limit=True):
 for i,r in enumerate(rows,2):
  for pos,s in enumerate(r[8 if limit else 15].split(';'),1):
   q=re.match(r'^\s*([^0-9]+?)\s+(\d+)(?=\s|$)(?:\s+([A-Z]{2})(?=\s|$))?',s.upper())
   if not q or not int(q[2]) or not trim(q[1]):continue
   matches=idx.get((trim(q[1]),int(q[2])),[])
   if limit:matches=[t for t in matches if trim(t['PROVINCE'])==province(r[5])]
   if q[3] and q[3]not in ('RE','OF','PT','NO','TO','EN'):matches=[t for t in matches if q[3]==trim(t['MAJ_REGION'])]
   yield i,r[0],pos,s.strip(),matches
def parceldata():
 result={}
 for p in sorted((D/'parcels').glob('*.json')):
  info,_,gs,fields=io.raw.read(p)
  assert info['crs']=='EPSG:4326'
  for i,g in zip(fields[0],gs):
   poly=sh.from_wkb(g)
   if poly.is_valid:result[int(i)]=poly
 return result
def mpairs(t,i):
 s=t
 if i in [1,2]:s=re.sub(r'(?<!\d)(\d\d)0(\d\d)’',r'\1°\2’',s)
 if i==52:s=s.replace('⁰0','°')
 return tg.dms_text(s)
def kzraw():
 with warnings.catch_warnings():
  warnings.simplefilter("ignore")
  b=book("kz2")
  rows=[list(s.values)for s in b.worksheets[2:]]
  b.close()
  return rows

def area(poly):
 return abs(tg.GEOD.geometry_area_perimeter(sh.orient_polygons(poly))[0])/1e6
def gap(poly,pt):
 if poly.covers(pt):return 0
 zone=32701+int((pt.x+180)//6)
 t=Transformer.from_crs(4326,zone,always_xy=True)
 return round(sh.transform(poly,t.transform,interleaved=False).distance(sh.Point(t.transform(pt.x,pt.y))),1)
def district(i):return 'ZAC-'+str(i)
KZ={43:(41,'Geofizicheskoye IX'),47:(42,'Geofizicheskoye XI'),48:(43,'Iyunskoye')}
# Multiple shafts stay as alternatives. Identity refers to the operation only.
CANDIDATES={
17:[721], 18:[530,531], 19:[733], 20:[537,540], 21:[734], 22:[536], 23:[601], 25:[525], 26:[727],
29:[513], 31:[722,723], 32:[518], 33:[520], 34:[715], 35:[519], 38:[516], 39:[716,717,718,719,720],
42:[735], 125:[715], 126:[522,523], 127:[528], 128:[514,515], 130:[709,710,711,712,713,714],
131:[828], 132:[504], 140:[501], 141:[801], 142:[315], 143:[201], 144:[802], 146:[803], 147:[802],
172:[509], 173:[510], 174:[902], 177:[726], 178:[312], 179:[205,206], 180:[703], 182:[646],
183:[212], 184:[701], 185:[306], 186:[213], 187:[301], 188:[311], 189:[314], 190:[207], 192:[204],
193:[203], 194:[302,304,305], 195:[210,211], 196:[307,308,309,310], 197:[602,604,606], 198:[319],
203:[313], 213:[715], 214:[522,523], 216:[526,527], 217:[533,534,535], 218:[724,725], 221:[824],
222:[826], 223:[825], 224:[827], 226:[505], 227:[820], 232:[507], 240:[808], 241:[804], 242:[805],
243:[807], 244:[806], 247:[809], 248:[813,831], 249:[811], 252:[601], 255:[731], 256:[517],
264:[904], 316:[401], 318:[403], 324:[732], 326:[738], 328:[829]}
REVIEWED={
 17:'Tharisa',19:'Eastern Platinum',21:'Northam',22:'Northam',29:'Two Rivers',38:'Assore',127:'Anglo Platinum',
 131:'Black Mountain · Aggeneys',132:'Palabora',140:'De Beers',141:'Petra',142:'Petra',143:'Petra listed as former owner',
 172:'Vergenoeg · D1 10682 · Kromdraai 209 JR',173:'Nokeng · D1 15476 · Kromdraai and Naauwpoort',
 177:'Styldrift · BRPM',178:'Gold Fields',180:'Harmony',182:'Pan African · shaft 8 only',
 183:'Village Main Reef',184:'Village Main Reef',185:'Blyvoor',186:'Harmony',187:'Harmony',188:'Harmony',
 189:'Harmony',190:'Harmony',192:'Harmony · shaft 5 only',193:'Harmony',198:'Gold One',
 221:'Kumba',222:'Kumba',223:'Assmang',224:'Assmang',226:'Foskor · phosphate complex',227:'Afrimat',
 240:'Tshipi Borwa · Hotazel district',242:'Wessels · D1 10966',243:'Gloria · D1 10909',244:'Nchwaning · Assmang',
 255:'Sedibelo',264:'Kropz',316:'Richards Bay Minerals',326:'Glencore',328:'Gamsberg · Aggeneys district'}
PLACEMENTS={**{f'ZAF{k:04d}':district(CANDIDATES[k][0])for k in REVIEWED},
    **{f'KAZ{v[0]:04d}':'KML-'+str(i)for i,v in KZ.items()}}
def kg():
 ru,kz=kzraw()
 country=sh.union_all(sh.from_wkb(io.raw.read(sary.D/'adm.geojson')[2]))
 previous={d['site']:d for d in tg.sites()['sites']}
 regs=[];pins=[]
 for i,(r,k)in enumerate(zip(ru[1:],kz[1:]),1):
  if i==46:
   assert not r[5] and not k[5]
   continue
  assert str(r[0]).strip()==str(i),(i,r[0])
  pairs=mpairs(r[5],i);v=tg.degrees(pairs,i in (3,50))
  assert v and v==tg.degrees(mpairs(k[5],i),i in (3,50))
  geom=sh.Polygon(v[:4],[v[4:]])if i==50 else sh.Polygon(v)
  assert geom.is_valid and country.contains(geom),i
  area_text=re.findall(r'(\d+(?:[.,]\s*\d+)?)\s*(?:кв|км|га)',clean(r[5]))[0]
  stated=float(area_text.replace(' ','').replace(',','.'))
  measured=area(geom)
  match=abs(measured-stated)<=max(.5*10**-len(area_text.split(',')[-1].strip()),.005*stated)
  site={4:'KTG-1',5:'KTG-4',6:'KTG-2',7:'KTG-3'}.get(i,'')
  if site:
   assert geom.contains(sh.Point(previous[site]['lon'],previous[site]['lat']))
  if i==6:assert v==tg.degrees(tg.parse(23778)[0])
  if i in KZ:
   assert match and 'Казхром'in r[8]
   site='KML-'+str(i)
   pins.append(dict(site=site,name=KZ[i][1],source_name=clean(r[5]).split(' в Актюб')[0],
        commodity='Chromium',kind='Mining license',basis='Historical Kazchrome mining area. Chromium from USGS. No opening or current status inferred.',
        file='kz2.xlsx',locator=f'лицензии на добычу рус + каз · D{i+1}, F{i+1}, I{i+1}',xy=tg.interior(v)))
  note={3:'E/N inferred against headings',50:'E/N inferred against headings. Exclude inner five-point ring.',
   6:'Confirms 53″ E, not the 33″ mine-plan variant.',24:'Area repeats ML 23 despite a different ring.',
   52:'Three-digit minute fields with leading zero.'}.get(i,'')
  regs.append(dict(id='ML-'+str(i),site=site,row=i+1,license=clean(r[3]),name=clean(r[5]).split('площадью')[0][:156],
    ru=clean(r[5]),kk=clean(k[5]),pairs=len(v),order='E,N'if i in(3,50)else'N,E',reported_km2=stated,
    measured_km2=round(measured,5),decision='Area check'if not match else 'Interpreted axes'if i in(3,50)else 'Aligned',
    note=note,geometry=sh.to_geojson(geom),url=url('kz2.xlsx')))
 return regs,pins

def ledger():
 a=getrows('cole_alt',1);d=getrows("dmpr",0)
 assert len(a)==245 and len(d)==2059
 za,provs=geo()
 for p in (za,*provs.values()):sh.prepare(p)
 idx=identifiers();polys=parceldata()
 rows=[];points=[];candidates=defaultdict(list);repeated=defaultdict(set)
 for group,items in [('D1',d),('Cole',a)]:
  for row,k,pos,ref,found in land(items,idx,group=='D1'):
   oid=found[0]['OBJECTID']if len(found)==1 else ''
   if oid:
    candidates[group,k].append(oid)
    if group=='D1':repeated[oid].add(k)
   rows.append(dict(series=group,code=k,row=row,part=pos,listed=ref,candidates=len(found),
       oid=oid,key=found[0]['PRCL_KEY'] if oid else '',state=('geometry checked'if oid in polys else 'invalid geometry')if oid else ('ambiguous' if found else 'unmatched')))
 operating=[]
 for row,r in enumerate(a,2):
  code=int(r[0]);site=district(code)
  point=sh.Point(float(r[14]),float(r[13]))
  pr=which(point,provs);province_name=' | '.join(pr).replace('Nothern Cape','Northern Cape')
  ids=candidates['Cole',r[0]]
  parcels=[(gap(polys[k],point),k)for k in ids if k in polys]
  distance,oid=min(parcels)if parcels else ('','')
  basis='Survey point. Check status independently.'
  reason={318:'Shared with Phalanndwa. D1 15527 gives another province.',
   637:'Shared with Chilwavhusiku. D1 15014 gives another province.',
   615:'Same pair as Khanyisa. Outside the listed farm.',
   663:'Same name, operator, farm and position as 639. One map symbol for this pair.',
   902:'Coastal reference outside the province screen. No inland adjustment.'}.get(code,'')
  if code==616:
   assert distance==0
   basis='Also used for iMpunzi. Inside the matching Heuvelfontein 215 IR parent. Compare D1 14475.'
  if code==639:basis='Shared with 663, one point. D1 15680 also names Ubuntu and Braakfontein 264 IR.'
  if code in (813,831):basis='Two Mokala references. Distinct positions retained. Identity and pit count unresolved.'
  if code in (509,510):basis='Survey and D1 place this in Gauteng. USGS lists Limpopo. No province correction to the USGS row.'
  if not reason and distance!='' and distance>5000:reason='Over 5 km from every resolved listed parent. Seek a plan.'
  if not za.contains(point) or len(pr)!=1:assert reason,code
  if not reason:
   if distance not in ('',0):basis+=' Outside the matched parent land. Farm list may be incomplete.'
   points.append(dict(site=site,name=r[1],source_name=r[1],commodity=r[8].title(),kind='Survey point',
    basis=basis,xy=point.coords[0],file='cole_alt.xlsx',locator=f'data row {row} · MineID {code} · N:O'))
  operating.append(dict(id=site,row=row,name=r[1],alias=r[2],owner=r[5],prior=r[6],commodity=r[8],method=r[9],
   lat=r[13],lon=r[14],land=r[15],province=province_name,matched=len(parcels),closest_oid=oid,distance_m=distance,
   decision='Hold' if reason else 'Map',reason=reason or basis,url='https://doi.org/10.17632/8hf9sb73tw.1'))
 # Limit area pins to one whole named parcel, unique across matched D1 rows.
 # The label point belongs to the parent farm, never the excavation.
 tran=Transformer.from_crs(4326,6933,always_xy=True)
 box=tran.transform_bounds(16,-35,33,-22)
 _,fids,gs,_=io.raw.read(D.parent/'tmp/footprints.shp',return_fids=True,bbox=box)
 geoms=sh.from_wkb(gs)
 valid=sh.is_valid(geoms)
 geoms=geoms[valid];fids=fids[valid];tree=sh.STRtree(geoms)
 footprints=defaultdict(list)
 for oid,poly in polys.items():
  geo6933=sh.transform(poly,tran.transform,interleaved=False)
  for j in tree.query(geo6933,predicate='intersects'):
   intersection=geo6933.intersection(geoms[j]).area
   if intersection>=10000:
    footprints[oid].append(('TW-'+str(int(fids[j])+1),round(intersection/10000,3)))
 for r in rows:
  r['intersections_ha']=pack(sorted(footprints.get(r['oid'],[])))if r['oid']in polys else ''
 directory=[]
 for row,r in enumerate(d,2):
  k,name,loc,kind,metal,farms=r[0],r[1],r[5],r[6],r[7],r[8]
  oid=next(iter(candidates['D1',k]),None)
  poly=polys.get(oid)
  area_km2='';site=''
  status='Scope review'
  if kind=='MINE OPENCAST':
   status='Land review'
   if ';'not in farms and oid and poly is not None and re.fullmatch(r'[^0-9]+?\s+\d+(?: [A-Z]{2})?',farms) and not re.search(r' (PT|OF|RE|EN|NO|TO)$',farms):
    area_km2=round(area(poly),4)
    status='Shared or broad'
    if (len(repeated[oid])==1 and 0<area_km2<=40 and poly.geom_type=='Polygon' and
        not poly.interiors and za.contains(poly) and not any(poly.covers(sh.Point(float(v[14]),float(v[13])))for v in a)):
     status='No footprint test match'
     if footprints[oid]:
      status='Farm reference';site='ZAD-'+k
      xy=tg.interior(list(poly.exterior.coords))
      points.append(dict(site=site,name=name,source_name=name,commodity=metal.replace('; ',' | ').title(),
       kind='Parent farm',basis='Farm interior only. A mining footprint intersects the farm. Neither the operation nor its entrance is located.',
       xy=xy,file='dmpr.xlsx',locator=f'D1-2024 row {row} · {k} · parent OBJECTID {oid}'))
  directory.append(dict(code=k,site=site,row=row,name=name,district_province=loc,kind=kind,commodity=metal,
     farms=farms,matched=len(candidates['D1',k]),area_km2=area_km2,decision=status,url=url('dmpr.html')))
 regs,more=kg()
 pts=[]
 for v in points+more:
  x,y=v.pop('xy');f=v['file']
  ref='https://doi.org/10.17632/8hf9sb73tw.1' if f=='cole_alt.xlsx'else url('dmpr.html')if f=='dmpr.xlsx'else url(f)
  pts.append(dict(**v,lon=x,lat=y,facility=next((k for k,s in PLACEMENTS.items()if v['site']==s),''),
      country='Kazakhstan'if f=='kz2.xlsx'else'South Africa',sha256=fp(f),url=ref))
 assert set(PLACEMENTS.values())<={r['site']for r in pts}
 return dict(sites=pts,directory=directory,operations=operating,land=rows,licenses=regs)
BASE='sites directory operations land licenses'.split()
def register(put,links,table):
 data=ledger()
 for key,records in data.items():table('Vugg-Veld-'+key+'.csv',records)
 for r in data['sites']:
  file='veld48/'+r['file']
  links[file]=url(r['file'])
  put(r['site'],r['site'].split('-')[0],r['lon'],r['lat'],r['country'],'',r['name'],r['kind'],r['commodity'],'',
      'Survey and historical register references',r['url'],r['source_name'],file=file,locator=r['locator'],position=r['basis'])

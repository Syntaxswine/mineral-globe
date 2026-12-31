"""Quarry inventories, paired working records and inclusion tables. Rebuild from published extracts or check against the PDFs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('grove108')
def read(k):return table('Grove-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Grove-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
from ghat import pdftext,distance
from rift import project,spatial
PLACE={'ISR0042':'HIL-4'}
basefiles='mar.pdf mar3.pdf prov.geojson adm.json akwa.pdf il1.pdf il2.pdf il3.pdf il4.pdf il5.pdf il6.pdf il7.pdf'.split()
def harvest(k):
 import pdfplumber
 rows=[]
 with pdfplumber.open(d/(k+'.pdf'))as src:
  for i,p in enumerate(src.pages[7:],8):
   gs=p.extract_tables()
   for j,g in enumerate(gs,1):
    for h,row in enumerate(g,1):
     if len(row)==14:
      rows.append([i,j,h,[' '.join((v or '').split())if z not in (3,4,5) else ''for z,v in enumerate(row)]])
     else:print('odd',i,j,h,len(row))
   if i%20==0:print(k,i,len(rows),flush=True)
   p.close()
 return rows
def clipped(p):
 out=[];clip=[]
 def start(op,args,cm,tm):
  if op==b're'and float(args[0])>710:
   clip[:]=[float(v)for v in args]
   out.append((clip[:],[]))
  elif op==b'Q':clip.clear()
 def text(s,cm,tm,font,size):
  if clip and s.strip():out[-1][-1].append(s.strip())
 p.extract_text(visitor_operand_before=start,visitor_text=text)
 return [(r,' '.join(s))for r,s in out if s]
def coords():
 import pypdf
 src=pypdf.PdfReader(d/'mar.pdf')
 result={}
 for i,p in enumerate(src.pages[7:],8):
  origin=447.67 if i==8 else 446.71
  for (x,y,w,h),s in clipped(p):
   if x!=768.96 or y>455 or y<73:continue
   r=(origin-y)/32
   n=round(r)
   assert abs(n-r)<.12 and 0<=n<12,(i,n,r,x,y,w,h)
   ref=f'{i}-{n+1}'
   assert ref not in result
   result[ref]=[' '.join(s.split()),y]
 return result
import unicodedata
def norm(t):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',t.lower()))

def number(v):
 if re.fullmatch(r'\d{2,3}[.,]\d{2,3}',v):return round(float(v.replace(',','.'))*1000,3)
 if re.fullmatch(r'\d{5,6}(?:[.,]\d{1,4})?',v):return round(float(v.replace(',','.')),3)
 if re.fullmatch(r'\d{2,3}\.\d{3},\d{1,3}',v):return round(float(v.replace('.','').replace(',','.')),3)
def parse(s):
 v=re.split(r'Z\s*[:=]',s.upper())[0].replace(' ','').replace('À','~').replace('AU','~')
 v=re.sub('([XY])DE',r'\1',v)
 v=re.sub('([XY])[;:=]',r'\1',v)
 s1=r'(\d+(?:[.,]\d+){0,2})'
 four=re.fullmatch('X'+s1+'~'+s1+'Y'+s1+'~'+s1,v)
 if four:
  a,b,c,e=four.groups();vals=[a,c,b,e];label='Range midpoint'
 else:
  pair='X'+s1+r'[/;-]?Y'+s1
  seq=re.fullmatch(pair+pair,v)
  if seq:vals=seq.groups();label='Two limits midpoint'
  else:
   one=re.fullmatch(pair,v)
   if not one:return '',[]
   vals=one.groups();label='One coordinate pair'
 nums=[number(a)for a in vals]
 if not all(nums):return '',[]
 return label,nums

def morocco(cached=False):
 import shapely as sh,itertools
 from shapely.geometry import shape,Point
 from pyproj import Transformer
 provs=json.loads((d/'prov.geojson').read_bytes())['features']
 def province(t):
  a=t['properties']['shapeName'].split(' إ')[0].split(' ع')[0]
  return re.sub('^((Province|Préfecture|Prefecture) (du |de |of |d.)|[ ]+)','',a.split(' Province')[0].split(' Prefecture')[0])
 names={norm(province(t)):i for i,t in enumerate(provs)}
 names.update(skhirattemara=14,oujda=27,fkihbensalah=49,elkelaa=54,smara=57,tangerassila=65)
 geo=[sh.make_valid(shape(t['geometry']))for t in provs]
 tree=sh.STRtree(geo)
 crs=[26191,26192,26194,26195]
 trans={j:Transformer.from_crs(j,4326,always_xy=True)for j in crs}
 from collections import defaultdict
 clips=load("clips")if cached else coords()
 out=[];other=defaultdict(list)
 def records(k):
  for i,j,n,r in (load(k)if cached else harvest(k)):
   if r[11].lower()in ('ac','ar','ab'):yield i,j,n,r
 for i,j,n,r in records('mar3'):other[fingerprint(r)].append(str(i)+'-'+str(n))
 controls=[];state=Counter()
 mat={'gr':'Gravel','sc':'Crushed sand','sd':'Dune sand','sf':'River sand','sm':'Marine sand','tv':'Run-of-quarry material','ag':'Clay','mr':'Marble','au':'Other material','ca':'Unresolved material code Ca'}
 for i,group in itertools.groupby(records('mar'),lambda r:r[0]):
  for seq,(_,j,n,t) in enumerate(group,1):
   ref=str(i)+'-'+str(seq)
   assert i==8+len(out)//12 and seq==1+len(out)%12
   raw,y=clips.get(ref,('',''));province_id=names[norm(t[1])]
   k='MCQ-'+str(len(out)+1);label,nums=parse(raw)
   reason='No complete coordinate pair'if raw else 'No coordinate cell'
   x=z=lon=lat=span=epsg=boundary=''
   if nums:
    x,z=nums[:2];span=0
    if len(nums)>2:
     u,v=nums[2:];span=round(math.hypot(x-u,z-v),1)
     x,z=round((x+u)/2,3),round((z+v)/2,3)
    fits=[]
    for code,tr in trans.items():
     a,b=tr.transform(x,z)
     ids=tree.query(Point(a,b),predicate='within')
     agrees=list(ids)==[province_id]
     if agrees:fits.append((code,a,b))
     controls.append(dict(key=k,epsg=code,lon=round(a,6),lat=round(b,6),province_hits='|'.join(provs[h]['properties']['shapeID']for h in sorted(ids)),match=int(agrees)))
    reason='Several grid matches'if len(fits)>1 else 'No unique province fit'
    if len(fits)==1:
     epsg,a,b=fits[0];lon,lat=round(a,6),round(b,6);boundary=provs[province_id]['properties']['shapeID']
     reason=''
     if span>2000:reason='Limits over 2 km apart'
     elif epsg>26192 or lat<27.67:reason='Southern area · review separately'
     elif len(nums)>2 and not all(geo[province_id].contains(Point(*trans[epsg].transform(*p)))for p in (nums[:2],nums[2:])):reason='Endpoint crosses boundary'
   region=t[0]+(' Draa'if i==123 and n==6 else'')
   material=mat[t[10].lower()]
   state[t[11].lower()]+=1
   out.append(dict(key=k,name=t[2]+' · quarry '+str(len(out)+1),country='Morocco',region=region,province=t[1],commune=t[2],material=material,material_code=t[10],
    status={'ar':'Temporarily stopped','ac':'Active at inventory','ab':'Abandoned'}[t[11].lower()],state=t[11],kind=t[12],page=i,grid_row=n,entry=seq,
    raw=raw,clip_y=y,layout=t[13],method=label,east=x,north=z,span_m=span,epsg=epsg,lon=lon,lat=lat,province_id=boundary,
    other='|'.join(other.get(fingerprint(t),[])),sha256=fingerprint(t),hold=reason))
 assert Counter(t['material_code'].lower()for t in out)==dict(gr=641,au=286,mr=282,tv=204,sc=143,sd=138,ag=126,ca=44,sf=16,sm=5)
 assert len(out)==1885 and state=={'ac':1080,'ar':429,'ab':376}
 spatial(out)
 groups=defaultdict(list)
 for r in out:
  if r['site']:groups[r['lon'],r['lat']].append(r['site'])
 for r in out:
  r['shared']='|'.join(k for k in groups.get((r['lon'],r['lat']),[])if k!=r['site'])if r['site']else ''
 save('quarries',out);save('trials',controls)
 print(len(controls),Counter(t['hold']for t in out),len(groups),sum(bool(t['other'])for t in out))

def sites():
 permits=[];sites=[]
 for i,idx in enumerate([1,1,2,1,3,4,4],1):
  file=f'il{i}.pdf'
  s=re.sub('[\u200e\u200f\u202a-\u202e]','',pdftext(d/file)[0])
  permit=re.findall(r'\d{3}-\d{4}',s)[0];raw=re.findall(r'\d{6}/\d{6}',s)[0]
  start,end=re.findall(r'\d\d/\d\d/\d{4}',s)[:2]
  def heb(label):return clean(s.split(label)[1].split('\n')[0]).strip(': ')
  permits.append(dict(key='HIL-'+str(idx),permit=permit,raw=raw,from_date=start,until=end,name=heb('שם המחצבה'),material=heb('החומר המותר לחציבה'),file=file,page=1))
 save('permits',permits)
 for i,title in enumerate(['Yeruham · file 712','Har Zavua (Yeruham)','Yeruham · file 751','Hatira'],1):
  key='HIL-'+str(i);series=sorted([p for p in permits if p['key']==key],key=lambda p:p['from_date'][-4:])
  t=series[-1];assert all(p['raw']==t['raw'] and p['permit'][:3]==t['permit'][:3]for p in series)
  lon,lat=project(2039,*map(int,t['raw'].split('/')))
  sites.append(dict(key=key,name=title,country='Israel',material='Silica sand'if i==4 else'Limestone',lon=lon,lat=lat,raw=t['raw'],file=t['file'],page=1,
   locator='p. 1 · licence '+t['permit'],dates=t['from_date']+' – '+t['until'],method='Licence reference · EPSG:2039 inferred',status='Quarry licence',
   note='USGS ISR0042 · same district, quarry, operator (Negev Industrial Minerals) and silica product. File-level placement only.'if i==4 else 'Separate licence file. Nearby permits can cover parts of the same operation.',hold=''))
 pp=pdftext(d/'akwa.pdf')
 for i,operator,size in [(1,'China Civil Engineering Construction Company',80),(2,'Impresite Bakalori',40)]:
  raw=['5°20"30’’N and 8°24’00"E','5°20"45’’N and 8°24’45"E'][i-1]
  assert raw in clean(pp[20])and operator in clean(pp[34])and 'rock type is granite'in clean(pp[57])
  a,b,c,x,y,z=map(int,re.findall(r'\d+',raw))
  sites.append(dict(key='OBG-'+str(i),name='Obung · Quarry '+'I'*i,country='Nigeria',material='Granite',lon=round(x+y/60+z/3600,6),lat=round(a+b/60+c/3600,6),raw=raw,
   file='akwa.pdf',page=21,locator='PDF 21 ES1.3 · 35 §1.1 · 58 geology',dates='Akamkpa EIA',method='Project reference · DMS assumed',status='Former plant · reuse proposed',
   note=f'{size} ha · previous operator in list order: {operator}. Mixed minute marks, datum unspecified. Granite is the proposed resource.',hold=''))
 save('sites',spatial(sites))
def mapped():return [t for k in ('quarries','sites') for t in read(k)if t['site']]
def register(put,links):
 u=urls()
 for f in basefiles:links['grove108/'+f]=u[f]
 for t in mapped():
  k=t['site'][:3];file=t.get('file','mar.pdf');page=t['page']
  if k=='MCQ':
   pos='Inferred EPSG:'+t['epsg']+' · '+t['method'];loc='PDF '+page+' · entry '+t['entry']+' · '+t['province']+' · '+t['material_code']
   date='Morocco · inventory released 2012'
  else:pos=t['method'];loc=t['locator'];date=t['dates']
  put(t['site'],k,float(t['lon']),float(t['lat']),t['country'],t.get('province',''),t['name'],t['status'],t['material'],'','Quarry',u[file]+'#page='+page,t['material'],position=pos,file='grove108/'+file,locator=loc,dated=date)

def sources():
 u=urls();out=[];pp=[]
 for k in basefiles+['au.pdf','eth.json','b1.json','st1.json','fr.html','fer.html','fer12.html']:
  path=d/k;b=path.read_bytes()
  out.append(dict(file=path.as_posix(),url=u[k],bytes=len(b),sha256=sha(b),scope='Source snapshot'))
  if k.endswith('.pdf'):
   assert b.startswith(b'%PDF')
   q=pdftext(path)
   keep={'akwa':[1,21,35,57,58],'au':[1,2,*range(81,90),166,171,176,*range(177,194)]}
   for pg in keep.get(path.stem,range(1,len(q)+1) if k.startswith('mar')else [1]):
    text=clean(q[pg-1])
    pp.append(dict(file=k,page=pg,characters=len(text),sha256=sha(text.encode())if text else '',scope='Layout text'if text else 'Image only'))
 save('sources',out);save('pages',pp)
def originals():
 from lxml import html
 def visible(file):
  h=html.fromstring((d/file).read_text(encoding='utf8'))
  return clean(' '.join(h.xpath('//body//text()[not(ancestor::script or ancestor::style)]')))
 assert 'АРАН. Ф.544. Оп.4. Д.12.' in visible('fer12.html') and 'Букука и Белуха' in visible('fer.html')
 assert 'contemporains' in visible('fr.html') and 'orthose albitisée' in visible('fr.html')
 morocco();sites();sources()

# Audétat 1999, ETH 13168, printed pp. 174–177 and 184. Read columns in order.
# Each block starts with its first analysis number. Hyphens stay unquantified.
columns="""112 b b v b v v v v v
F 0.65 0.65 0.55 0.65 0.50 0.50 0.50 0.50 0.50
Th 595 595 595 595 ~580 ~580 ~580 ~580 ~580
salt 29.6 25.8 8.9 28.8 7.9 7.9 7.9 7.9 7.9
basis i i i i i i i i i
boiling x x x x - - - - -
Li 1280 1167 822 1276 1611 1388 1710 2024 1992
B 1653 2363 3281 2409 2967 3656 2587 3452 4044
Na 6.76 5.92 2.92 7.43 1.98 2.12 2.15 2.14 2.09
K 4.16 4.35 1.06 4.22 0.98 0.67 0.61 0.66 0.79
Mn 15126 15868 770 14077 3582 1849 1503 1407 1774
Fe 5.93 4.22 0.30 3.71 1.36 - - - -
Cu 340 87 1777 184 2405 2938 2922 2845 3398
Zn 3524 3349 557 3064 758 692 - - 475
As 310 38 248 282 399 468 359 - 414
Sn 32 - 8 49 418 314 287 - -
W 28 3 2 37 33 - - - -
Pb 2028 917 545 2468 498 522 371 557 443

121 v v v v b b b b b b b b
F 0.50 0.50 0.50 0.50 0.70 0.70 0.70 0.70 0.70 0.70 0.70 0.70
Th ~580 528 528 528 528 528 528 528 528 528 528 528
salt 8.2 5.7 5.9 7.2 28.0 28.0 27.9 27.6 27.8 27.7 28.5 28.5
basis i i i i i i i i i i i i
boiling - x x x x x x x x x x x
Li 1506 411 556 694 1534 1531 1190 2008 1336 1367 1371 1572
B 4497 2841 2801 4123 2437 2789 1713 2405 2544 2307 2344 2204
Na 2.15 1.73 1.39 1.71 7.74 7.84 6.19 6.65 7.16 7.24 7.42 7.27
K 0.84 0.67 0.40 0.67 3.45 3.65 3.68 4.51 4.06 3.02 3.91 2.96
Mn 1957 1757 1037 344 12492 11587 18079 15596 14777 13898 14609 14108
Fe - 0.44 1.62 - 3.18 2.89 5.77 4.05 3.56 4.20 3.67 4.87
Cu 3729 2005 2111 743 139 331 - - 570 732 24 763
Zn 807 424 275 355 2323 2426 4368 4341 3188 3579 2559 3860
As 524 177 137 224 161 209 143 257 185 235 164 194
Sn - 131 115 137 13 - 657 216 407 700 418 747
W - 3 - - - - 36 16 21 50 30 49
Pb 585 329 262 319 2287 2941 2139 2538 1850 3098 2489 3422

133 v v b b b b b b b b b b
F 0.50 0.50 0.75 0.75 0.75 0.75 0.75 0.80 0.80 0.80 0.80 0.80
Th ~510 ~510 500 500 500 500 500 460 460 460 460 460
salt 4.8 4.8 28.7 28.7 28.9 28.9 28.8 30.6 31.0 30.7 30.6 30.8
basis i i h h h h h h h h h h
boiling - - - - - - - - - - - -
Li 1032 1047 1572 1174 1048 1002 1715 1041 685 1149 745 941
B 5076 3884 2615 2177 2088 2390 2635 1273 1070 1654 884 1169
Na 1.29 1.31 8.39 7.83 7.11 7.46 7.73 5.06 8.23 6.29 6.53 7.12
K 0.68 0.64 2.92 3.27 4.91 4.02 3.70 5.30 2.80 4.39 3.90 3.04
Mn 1290 1074 10431 12506 13887 13616 13536 19366 9912 14827 14628 12587
Fe - 0.67 2.98 3.73 3.96 3.97 3.59 9.15 5.51 7.75 7.58 7.30
Cu 7511 7094 272 658 - 351 39 287 328 167 153 313
Zn - 422 1970 2995 3472 3259 2936 4076 2025 2726 4146 3851
As 876 660 77 206 142 169 98 129 168 - 174 243
Sn - 253 318 601 194 459 49 - 366 165 526 634
W - - 49 17 18 46 34 - 103 29 39 77
Pb 341 367 3407 2524 1706 2404 2753 2818 2872 3160 2552 3061

145 b b b b b b b b b b b b
F 0.80 0.60 0.60 0.70 0.70 0.70 0.70 0.70 0.80 0.85 0.85 0.85
Th 460 610 504 453 453 453 453 453 492 455 450 438
salt 30.6 28.7 31.5 35.3 35.4 35.2 35.1 35.1 31.7 32.0 32.8 34.5
basis h h h h h h h h h h h h
boiling - - - - - - - - - - - -
Li 864 1085 1422 299 409 584 661 534 1325 1186 580 577
B 1144 2685 1306 1433 1598 2174 2728 1555 3501 793 3436 2286
Na 7.38 7.31 5.23 6.89 9.05 5.81 8.26 8.79 7.96 5.13 8.18 8.30
K 3.44 4.15 7.88 6.01 3.96 6.45 5.55 4.86 4.90 5.99 4.22 4.54
Mn 12397 14797 22621 23721 16851 27772 18094 17073 14506 20425 15300 15433
Fe 6.23 3.87 7.11 8.22 5.86 9.77 5.93 5.38 4.52 9.63 5.44 6.39
Cu 400 149 605 146 94 245 147 378 - - - 177
Zn 2661 2721 5110 4285 6169 4510 3260 2538 2886 8369 3113 3686
As 284 30 58 64 - 198 115 109 - 181 93 160
Sn 670 159 - 344 89 - 378 457 390 - 176 163
W 50 18 16 59 - 80 44 41 40 - 24 -
Pb 3607 2195 4893 2764 3248 4175 4075 2640 2827 4196 2782 2407

157 b b b b b b a a a a a a
F 0.65 0.65 0.65 0.65 0.60 0.60 0.65 0.65 0.70 0.80 0.90 0.90
Th 414 414 414 414 422 422 371 371 365 314 264 220
salt 17.9 17.9 17.8 18.1 15.8 15.7 3.9 3.5 4.2 4.5 0.1 0.0
basis i i i i i i i i i i i i
boiling - - - - - - - - - - - -
Li 1227 1302 1375 415 843 866 1826 339 1169 125 113 89
B 2390 2777 1742 1057 3296 3164 - 390 336 546 - -
Na 5.80 5.94 5.94 4.91 5.13 4.80 1.37 1.21 1.55 1.74 0.03 0.01
K 1.89 1.71 1.75 3.20 1.37 1.62 0.34 0.40 0.22 0.06 0.01 -
Mn 5002 5482 4317 7041 4850 5541 569 209 488 161 2.8 -
Fe 0.67 0.46 0.47 1.53 0.82 1.17 - - - - - -
Cu 111 118 370 - - - - - - - 5.4 -
Zn 1760 1824 1629 2229 1024 1673 - 146 149 - 3.1 -
As - 25 39 - - 99 - 31 - - - -
Sn - - 21 64 - - - - - - 4.9 -
W - - - - - - - - - - - -
Pb 1251 1541 1699 332 765 1197 164 213 166 108 0.2 -

292 v v v v
F 0.45 0.45 0.45 0.45
Th ? ? ? ?
salt ~8.0 ~8.0 ~8.0 ~8.0
basis i i i i
boiling - - - -
Li - 1346 1619 1493
B 5225 8912 9834 5943
Na 3.10 3.10 3.10 3.10
K 0.83 0.98 1.07 0.83
Mn 3751 2871 3666 4096
Fe - - - 0.93
Cu 8689 12344 18568 7847
Zn 1208 1086 1171 1563
As 1231 2331 2709 2873
Sn - - - -
W - 38 - -
Pb 356 603 598 558"""
markers=[
 (112,115,'20C','trail 39','just after zircon + K-feldspar'),
 (116,121,'20C','trail 33a','just after zircon + K-feldspar'),
 (122,132,'20C','trail 26','just after zircon + K-feldspar'),
 (133,134,'20C','trail 33b','after zircon + K-feldspar'),
 (135,139,'20C','trail 36','after zircon + K-feldspar'),
 (140,145,'20C','trail 37','between zircon and cassiterite · 1–6'),
 (146,146,'20A','trail 5a*','before cassiterite 1 + ilmenite'),
 (147,147,'20A','trail 4*','just before cassiterite 1 + ilmenite'),
 (148,152,'21','piece 26','before cassiterite 1 ?'),
 (153,153,'20A','trail 5b*','between cassiterite 1 and 2'),
 (154,156,'21','piece 9','after cassiterite 1 / possibly after 2'),
 (157,160,'21','piece 17','after cassiterite 1'),
 (161,162,'21','piece 9','after cassiterite 3'),
 (163,164,'21','piece 7','after cassiterite 3 + tourmaline'),
 (165,165,'21','piece 2','between tourmaline and muscovite'),
 (166,166,'20A','trail 1*','between tourmaline and muscovite'),
 (167,168,'21','piece 2','between tourmaline and muscovite'),
 (292,295,'17','vapour 1–4','primary in embayment · separate context')]
masses=dict(Li=7,B=11,Na=23,K=39,Mn=55,Fe=57,Cu=65,Zn=66,As=75,Sn=118,W=182,Pb=208)
def chemistry():
 from statistics import median
 analyses=[];cells=[]
 for block in columns.split('\n\n'):
  rows=[t.split()for t in block.splitlines()]
  start=int(rows[0][0]);page=177+2*((start-1)//36)+int((start-1)%36>=12)
  assert len({len(t)for t in rows})==1 and [t[0]for t in rows[6:]]==list(masses)
  for j,col in enumerate(zip(*[r[1:]for r in rows])):
   n=start+j
   [(a,b,samp,trail,event)]=[t for t in markers if t[0]<=n<=t[1]]
   phase,F,th,salt,basis,boil=col[:6]
   loc='PDF '+str(page)+' · p. '+str(page-9)+' · '+('lower'if (n-1)%36>=24 else'upper')+' · col. '+str((n-1)%12+1)
   context=page if page%2 else page-1
   t=dict(key=n,sample='Yank '+samp,phase={'v':'Vapour','b':'Brine','a':'Aqueous'}[phase],trail=trail,event=event,F=F,Th_C=th,salt=salt,basis={'i':'ice','h':'halite'}[basis],boiling='x'if boil=='x'else'',
    page=page,locator=loc,register=context,file='au.pdf')
   for (k,m),v in zip(masses.items(),col[6:]):
    assert v=='-'or float(v)>0
    t[k]=v
    cells.append(dict(key=str(n)+'-'+k,analysis=n,sample=t['sample'],analyte=k,mass=m,unit='wt%'if k in ('Na','K','Fe')else'ppm',value=''if v=='-'else v,
     qualifier='Dash'if v=='-'else 'Calculated internal standard'if k=='Na'else 'LA-ICP-MS · Na calibrated',page=page,locator=loc+' · '+k+' '+str(m),register=context))
   analyses.append(t)
 save('analyses',analyses);save('cells',cells)
 summaries=[]
 for sample,trail,phase in dict.fromkeys((t['sample'],t['trail'],t['phase'])for t in analyses):
  ss=[t for t in analyses if (t['sample'],t['trail'],t['phase'])==(sample,trail,phase)]
  # Piece 9 spans different growth markers. Do not aggregate it across episodes.
  for event in dict.fromkeys(t['event'] for t in ss):
   ts=[t for t in ss if t['event']==event]
   rec=dict(key=ts[0]['key'],sample=sample,trail=trail,event=event,phase=phase,ids='|'.join(str(t['key'])for t in ts),n=len(ts))
   for k in ['salt','Cu','Sn','Pb']:
    vals=[float(t[k])for t in ts if t[k]!='-'and not t[k].startswith('~')]
    rec[k+'_n']=len(vals);rec[k]=median(vals)if vals else''
   summaries.append(rec)
 save('groups',summaries)
 print(len(analyses),len(cells),sum(bool(t['value'])for t in cells),len(summaries))

def screen(original=False):
 from itertools import groupby
 terms=['Quartz','Cassiterite','Ilmenite','Muscovite','Zircon','Schorl','Tourmaline']
 rows=table('Overprint-records')
 refs={s['code']:int(s['original_row']) for s in rows if s['source']=='MED'}
 if original:
  path=Path('MED_export.csv')
  assert sha(path.read_bytes())==next(t['sha256']for t in table('Overprint-inputs')if t['path'].endswith('/MED_export.csv'))
  flags=[]
  with path.open(encoding='utf-8-sig',newline='')as fh:
   for j,t in enumerate(csv.DictReader(fh,delimiter='\t'),2):
    k=t['mindat_id']
    if k not in refs:continue
    assert refs[k]==j
    a=t['MED_minerals_at_loc'].split(',');s=set(a)
    flags.append(dict(key=k,row=j,terms='|'.join(m for m in terms if m in s),n=len(s),list_hash=fingerprint(sorted(s)),field='MED_minerals_at_loc'))
  save('flags',flags)
 db={t['key']:t for t in read('flags')}
 assert refs=={k:int(t['row'])for k,t in db.items()}
 base=set(terms[:2]);full=set(terms[:4]);hits=[];out=[]
 for w in table('Rift-windows'):
  key=w['key'];allrows=[r for r in rows if r['candidate']==key]
  med=[r for r in allrows if r['source']=='MED']
  sel=[]
  for r in med:
   t=db[r['code']];m=set(t['terms'].split('|'))
   if not base<=m:continue
   sel.append(dict(key=key+'-'+r['code'],window=key,code=r['code'],row=t['row'],name=r['name'],lon=r['longitude'],lat=r['latitude'],terms=t['terms'],n=t['n'],
    quartet=int(full<=m),family=t['list_hash'],target=r['mineral'],evidence=r['evidence'],strict=r['strict_mapped_list']))
  out.append(dict(key=key,place=w['place'],target=w['target'],total=len(allrows),med=len(med),base=len(sel),ilmenite=sum('Ilmenite'in h['terms']for h in sel),
    quartet=sum(h['quartet']for h in sel),families=len({h['family'] for h in sel if h['quartet']}),ids='|'.join(t['key']for t in sel),test=w['test']))
  hits.extend(sel)
 assert sum(t['med']for t in out)==2599 and sum(t['total']for t in out)==2851
 assert len({h['code']for h in hits if h['quartet']})==7
 assert len({h['family'] for h in hits if h['quartet']})==4
 save('areas',out);save('hits',hits)
 print(len(hits),len({h['code']for h in hits}),sum(bool(t['base'])for t in out))
def nsw():
 import gsnsw,zipfile
 mines={r['site']:r for r in table('NSW')}
 with zipfile.ZipFile(root/'NSW-survey.zip')as z:f=json.loads(z.read('gs-occ.json'))
 assert f['numberMatched']==len(f['features'])==30710
 area=[]
 for j,t in enumerate(f['features'],1):
  xy=(t['geometry']or{}).get('coordinates')
  if xy and 150.8<xy[0]<152 and -29.7<xy[1]<-28.5:area.append((j,t['id'].split('.')[-1],t['properties'],*xy))
 def near(x,y):
  return sorted((distance(x,y,u,v),k,j,r,u,v)for j,k,r,u,v in area if abs(x-u)<0.04 and abs(y-v)<0.04)
 out=[];trials=[];idx=[]
 for s in table('Overprint-records'):
  if s['candidate']!='L45':continue
  x,y=float(s['longitude']),float(s['latitude']);ids=[]
  for dist,k,j,r,u,v in near(x,y):
   if dist>100:break
   key=s['code']+'-'+k;mine=mines.get('NSW-'+k,{})
   out.append(dict(key=key,code=s['code'],name=s['name'],distance_m=dist,within50=int(dist<=50),occ=k,ordinal=j,label=r['name'],commodity=r['commodity'],accuracy=r.get('positionalAccuracy',''),method=r.get('observationMethod',''),
    source=r.get('source',''),lon=u,lat=v,status=mine.get('status',''),site=mine['site']if mine.get('decision')=='mapped'else'',url=gsnsw.endpoint('occ',k)))
   ids.append(key)
  idx.append(dict(key=s['code'],name=s['name'],row=s['original_row'],lon=x,lat=y,n=len(ids),ids='|'.join(ids)))
 for crs in [20256,20356,28356,32756]:
  x,y=project(crs,351500,6759900)
  for dist,k,j,r,u,v in near(x,y):
   if dist>750:break
   mine=mines.get('NSW-'+k,{})
   trials.append(dict(key=str(crs)+'-'+k,epsg=crs,lon=x,lat=y,distance_m=dist,occ=k,label=r['name'],accuracy=r.get('positionalAccuracy',''),ordinal=j,
    site=mine['site']if mine.get('decision')=='mapped'else'',url=gsnsw.endpoint('occ',k)))
 save('localities',idx);save('neighbours',out);save('grids',trials)
 print(len(out),Counter(t['n']for t in idx),len(trials))

def growth():
 v=[]
 def add(key,place,file,page,loc,older,relation,later,limit):
  v.append(dict(key=key,place=place,file=file,page=page,locator=loc,older=older,relation=relation,later=later,limit=limit))
 def au(n,page,loc,a,b,c,e):
  add('Y'+str(n),'Yankee · quartz growth','au.pdf',page,loc,a,b,c,e)
 au(1,84,'p. 75 · Fig. 48','Zircon + K-feldspar','inside the zone marked by','Cassiterite + ilmenite','Interpreted growth surfaces in Yank 20. Trail numbers do not give the order.')
 au(2,85,'p. 76 · Fig. 49','Ilmenite + cassiterite','inner zone before','Tourmaline + cassiterite','Cassiterite recurs. A species name alone cannot date a trail.')
 au(3,85,'p. 76 · Fig. 49','Tourmaline + cassiterite','inside the later','Muscovite zone','This longitudinal section is a reconstruction, not a position for every analysis.')
 au(4,183,'p. 174 · analysis key 122–132','Zircon + K-feldspar','followed by','Trail 26 · brine and vapour','Same trail designation. Individual columns are not paired one-to-one.')
 au(5,185,'p. 176 · analysis key 148–152','Yank 21 · piece 26','possibly before','Cassiterite 1','Question mark in the table. Piece 26 and trail 26 belong to different samples.')
 au(6,185,'p. 176 · analysis key 153','Cassiterite 1','then trail 5b* before','Cassiterite 2','A single brine in Yank 20A. Do not assume the number of cycles from the mineral name.')
 au(7,185,'p. 176 · analysis key 163–164','Cassiterite 3 + tourmaline','followed by','Aqueous inclusions in piece 7','Only Yank 21. Does not link either analysis to a particular working.')
 au(8,185,'p. 176 · analysis key 165–168','Tourmaline','then aqueous inclusions before','Muscovite','Yank 21 piece 2 and Yank 20A trail 1* are separate records.')
 for n,a,b,c,limit in [
 (1,'Mica schist','cut by','Pegmatite and aplite veins','Two sets described as contemporaneous. The contact is enriched in tourmaline. No crosscut order between the sets.'),
 (2,'Orthoclase','modified by','Albitization','Primary albite is also reported. Secondary chlorite is not dated relative to the albitization.')]:
  add('C'+str(n),'Cabanas · Portugal','fr.html','', 'Cotelo Neiva, Rimsky & Sandréa 1955 · p. 97 · paragraphs 2–3',a,b,c,limit)
 save('growth',v)
counts={"groups":19,"analyses":61,"cells":732,"growth":10,"areas":54,"hits":68,"localities":101,"neighbours":124,"grids":24,"quarries":1885,"sites":6,"permits":7}
def build(original=False):
 if original:originals()
 chemistry();growth();nsw();screen(original)
 assert len(mapped())==1158 and len(read('trials'))==5380 and len(read('sources'))==19
 assert len({(t['lon'],t['lat'])for t in mapped()})==1060
 assert sum(bool(t['value'])for t in read('cells'))==624
 assert Counter(t['key'] for t in read('permits'))=={'HIL-1':3,'HIL-2':1,'HIL-3':1,'HIL-4':2}
 assert {t['key']for t in read('neighbours')if t['code']=='105496'}=={'105496-162123','105496-162362'}
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')})
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k!='permits':assert len({t['key']for t in rows})==n
  else:rows=[dict(t,key=t['permit'],site=t['key'])for t in rows];fields=list(rows[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Grove.json',b)
 print('Grove',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Grove*')if p.suffix in ('.csv','.json')}==manifest['grove_audits']
 from study_pack import verify_register
 verify_register(root,'Grove')
 assert {k for k in rows if k.startswith(('MCQ-','HIL-','OBG-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4]==t['material'],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

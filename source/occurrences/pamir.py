"""Kyrgyz historical map and modern evidence, plus USGS CAREE. Workings and occurrences stay separate."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,math,json,re,hashlib,subprocess
from yukon import table,blob,sha
root=Path('../..')
d=Path('pamir105')
def read(k):return table('Pamir-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Pamir-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(t):return ' '.join((t or '').split())
def pages(k):
 return subprocess.check_output(['pdftotext','-layout',d/(k+'.pdf'),'-'],stderr=subprocess.DEVNULL).decode().split('\f')
def distance(x,y,u,v):
 import pyproj
 if not hasattr(distance,'g'):distance.g=pyproj.Geod(ellps='WGS84')
 return round(distance.g.inv(float(x),float(y),float(u),float(v))[2],1)
def ticks():
 return [('top',x,70,70+i*2)for i,x in enumerate([671.5,1609.5,2571.5,3520.5,4472,5416])]+[('foot',x,3533,70+i*2)for i,x in enumerate([434.5,1477.5,2542,3599,4663.5])]+[('west',70,y,42-i*2)for i,y in enumerate([818,2110,3403])]+[('east',5746,y,42-i*2)for i,y in enumerate([840,2137,3422])]
def locate(x,y,t=ticks()):
 a=[v for v in t if v[0]=='top']
 b=[v for v in t if v[0]=='foot']
 frac=(y-70)/(3533-70)
 L=[i[1]+(j[1]-i[1])*frac for i,j in zip(a,b)]
 from bisect import bisect
 i=min(3,max(0,bisect(L,x)-1))
 lon=70+2*(i+(x-L[i])/(L[i+1]-L[i]))
 # Latitude ticks around their reference parallel in transverse Mercator
 west=[v[2]for v in t if v[0]=='west'];east=[v[2]for v in t if v[0]=='east']
 u=(x-70)/(5746-70)
 ys=[]
 for lat,h,k in zip([42,40,38],west,east):
  scale=172.
  c=scale*math.tan(math.radians(lat))/(2*6371000)
  ys.append(h+(k-h)*u+c*(x-70)*(5746-x))
 i=0 if y<ys[1]else 1
 return round(lon,5),round(42-2*(i+(y-ys[i])/(ys[i+1]-ys[i])),5)
# Manual plate readings. Pixel x,y from upper left in the 5817 by 3603 image on plate 2.
hammers="""45 2886 302
229 4573 324
119 3565 348
227 4611 349
68 3231 373
225 4379 377
69 3294 377
120 3661 391
67 3095 394
223 4307 403
63 2855 384
41 2467 450
101 3326 454
40 2421 471
111 3510 429
92 3096 476
99 3210 488
285 4815 484
91 3004 450
103 3365 500
102 3332 493
282 4731 536
13 1617 539
83 2585 562
23 1739 586
206 3617 590
278 4465 593
281 4710 554
31 1870 627
22 1492 624
208 3700 632
205 3622 699
55 1947 726
272 4181 787
195 3305 834
271 4169 799
197 3381 813
270 4125 814
80 1984 885
362 4651 956
139 2125 1026
259 2960 1103
250 2755 1115
133 1355 1150
129 1145 1187
255 2778 1192
349 3436 1266
131 1177 1236
347 3364 1294
242 1721 1297
348 3398 1298
240 1639 1310
175 1190 1329
243 1802 1366
307 2635 1308
239 1564 1356
245 1829 1350
303 2558 1433
296 1762 1428
295 1825 1449
302 2376 1488
338 2144 1488
294 1749 1475
325 1949 1611
327 1983 1616
326 1962 1617
334 2198 1628
329 2024 1637
377 2313 1699
374 1969 1826
452 1858 1884
457 1941 1877
453 2000 1932
449 1843 1949
445 1796 1968
444 1758 1965
456 1934 1979
440 1708 2036
403 581 2048
446 1806 2002
394 301 2071
433 1622 2070
416 1240 2081
413 1117 2102
420 1377 2111
397 307 2148
435 1680 2153
396 276 2183
478 1166 2202
480 1191 2204
399 325 2184
395 248 2184
475 786 2206
482 1200 2229
517 928 2309"""
others="""126 1056 1206
173 1084 1341
130 1157 1204
108 3397 462
109 3433 460
110 3470 421
230 4637 313
231 4730 326
43 2600 440
59 2520 484
61 2825 444
288 5003 452
345 2878 1531
182 1697 1239
252 2760 1160
254 2840 1181
323 1913 1542
336 2152 1554
267 4155 890
427 1597 2048
434 1638 2041
430 1589 2091
454 1914 1912
490 1885 2052
401 502 2078
209 3698 660
207 3685 737
204 3601 697
443 1767 1939"""
def marks():
 out={}
 for letters,role in [(hammers,'Operating symbol'),(others,'Deposit symbol')]:
  for line in letters.splitlines():
   n,x,y=map(int,line.split())
   label='Abandoned symbol'if n in (119,102,270,129,255,175,245,449,416)else role
   assert n not in out
   out[str(n)]=(x,y,label)
 return out
# Products follow the section headings, not inferred extraction tonnages.
building={336:'Granite or granodiorite',340:'Syenite or alkali basalt',344:'Limestone or marble',364:'Dolomite',367:'Gypsum',373:'Clay or loam',424:'Bentonite',425:'Clay or loam',434:'Sand or sand-gravel',471:'Moulding sand'}
# Only these four anchor choices have corroborating evidence beyond the historical plate.
anchors={219:('KGZ0048',72+44/60,42+17/60,'gold',13),234:('KGZ0019',73+58/60,41+11/60,'gold',22),
 87:('KGZ0015',71+3/60+43/3600,41+15/60+30/3600,'imc',276),223:('KGZ0016',None,None,'un',2)}
PLACE={v[0]:'KYA-'+str(n)for n,v in anchors.items()}

def atlas():
 import yearbook
 ps=pages('bro');out=[];heads=[];loc=marks()
 for i in range(138,160):
  for j,l in enumerate(ps[i-1].splitlines(),1):
   s=clean(l)
   if not s or s in ['Nos.','reference occurrence development','Deposit name','Large Medium Small','number',str(i-14)]or s.startswith(('Map ','reference ','Nos. ','Large ','number ','Deposit name')):continue
   if not re.match(r'^\d+ ',s):
    heads.append(s);continue
   m=re.fullmatch(r"(\d+) (.*?) (P\s*-\s*\d+|[\d,]+) (?:\+ |4- )?(not exploited|exploited|worked out|-|—)",s)
   assert m,s
   n,name,raw,status=m.groups();n=int(n);assert n==len(out)+1
   if heads:group=heads[-1]
   mat=group
   if 336<=n<=472:mat=building[max(k for k in building if k<=n)]
   if n==251:mat='Gold, antimony' # combined Au/Sb symbol at 129
   if n==261:mat='Uranium, molybdenum, vanadium'
   if n==262:mat='Gold'
   code=raw.replace(' ','')
   x,y,mark=loc.get(code,('','',''))
   lon,lat=locate(x,y)if x else ('','')
   pinx,piny=lon,lat;volume='';source='un';page=2
   hold=''
   if n<=18:hold='Oil or gas'
   elif n>=549:hold='Water or mud'
   elif not mark:hold='No checked symbol'
   elif code in ('456','466','152','418','369','464'):hold='Repeated number'
   elif status=='not exploited':hold='Negative in index'
   elif mark=='Deposit symbol':hold='No clear work symbol'
   elif (status=='exploited')!=(mark=='Operating symbol'):hold='Status conflict'
   elif code in ('91','250','257','120','166','131','433','482','282','229','271'):hold='Check leader or adjacent symbols'
   if n==122:hold='Possible repeat of CAREE row 163'
   if n==159:hold='Obscured number near 433'
   if n in anchors:
    key,u,v,source,page=anchors[n]
    if u:pinx,piny=round(u,7),round(v,7)
    if n==87:hold='' # Later mine, specific IMC location
   out.append(dict(no=n,page=i,line=j,ref=code,name=name,headings=' / '.join(heads),group=group,material=mat,status=status,layout_sha256=sha(s.encode()),pixel_x=x,pixel_y=y,symbol=mark,plate_lon=lon,plate_lat=lat,lon=pinx,lat=piny,position_source=source,source_page=page,hold=hold,world='',site=''))
   heads=[]
 assert len(out)==606
 checks=[[r['lon'],r['lat'],r['name'],'Kyrgyzstan','','','','KYA-'+str(r['no'])]for r in out if r['lon']]
 _,changes,_=yearbook.spatial(checks,table('country-coverage'))
 for r in out:
  k='KYA-'+str(r['no'])
  if r['lon']:r['world']=changes.get(k,'KG')
  if not r['hold']and r['world']!='KG':r['hold']='Country comparison'
  if not r['hold']:r['site']=k
 print('Kyrgyz plate',Counter(r['hold']for r in out),[(r['name'],r['world'])for r in out if r['hold']=='Country comparison'])
 save('atlas',out)
 assert set(PLACE.values())<={r['site']for r in out}

# Worksheet rows reviewed for mine activity. Commodity is a tag, not a production amount.
selected={i:k for k,seq in {'Bauxite':[10,20,72],'Vanadium':[24],'Phosphate':[55],'Uranium':[90,128,137,144,301,312,325,334,341],'Titanium':[94],'Tungsten':[148,245,323],'Coal':[154],'Rare earth elements':[163,206],'Beryllium':[198],'Gold':[349]}.items()for i in seq}
countries=dict(Kyrgyzstan='KG',Kazakhstan='KZ',Uzbekistan='UZ',Tajikistan='TJ',Turkmenistan='TM')
def tien():
 import openpyxl,yearbook
 book=openpyxl.load_workbook(d/'ree0.xlsx',read_only=True,data_only=True)
 data=list(book['CAREE'].values);book.close()
 assert len(data)==385 and data[0][17]=='Status_Act' and data[0][58]=='Sources'
 out=[]
 for i,t in enumerate(data[1:],2):
  key='TSR-'+str(i)
  assert t[1]in countries
  if i in selected:assert t[9]=='Yes'and t[7]in('Accurate','Good','Ok')and '?' not in t[17]and re.search(r'min|produ|mothball',t[17],re.I)
  out.append(dict(no=i,id=t[0],country=t[1],name=t[2],also=t[3],includes=t[4],lon=t[6],lat=t[5],accuracy=t[7],where=t[8],verified=t[9],note=t[10],deposit=t[13],status=t[17],operation=t[19],commodities=t[20],ree=t[21],minerals=t[22],alteration=t[23],source=t[58],material=selected.get(i,''),world='',hold='' if i in selected else 'Context only',site=key if i in selected else ''))
 _,changes,_=yearbook.spatial([[r['lon'],r['lat'],r['name'],r['country'],'','','',r['site']]for r in out if r['site']],table('country-coverage'))
 for r in out:
  if r['site']:
   c=countries[r['country']];r['world']=changes.get(r['site'],c)
   if r['world']!=c:r.update(site='',hold='Country comparison')
 print('CAREE',Counter((t['country'],t['hold'])for t in out))
 save('tien',out)
def mapped():return [t for k in ['atlas','tien'] for t in read(k)if t['site']]
def register(put,links):
 u=urls()
 for k in 'bro.pdf un.pdf gold.pdf imc.pdf ree0.xlsx bo.html'.split():links['pamir105/'+k]=u[k]
 for t in mapped():
  k=t['site'][:3];fields=t['material'].split(', ')
  if k=='KYA':
   file=t['position_source']+'.pdf'
   loc='Catalogue '+t['no']+' / symbol '+t['ref']+' · '+file+' p. '+t['source_page']
   pos={'un':'1997 map symbol · regional only (~10 km or more)','gold':'2004 deposit · minute precision','imc':'2011 mine reference'}[t['position_source']]
   link=u['esc.html']if file=='un.pdf'else u[file]+'#page='+t['source_page']
   status='Later mine · operator'if t['no']=='87'else 'Catalogue · '+t['status']
   method='Historical working';date='1997 plate · 1998 index · historical only'
  else:
   file='ree0.xlsx';loc='CAREE row '+t['no']+' · '+t['id']
   pos='USGS · '+t['accuracy']+(' · GPS'if t['no']in('198','206')else '')
   link='https://doi.org/10.5066/F7TM7913';status=t['status'].split('.')[0][:100]
   method=t['operation']or'Mine reference';date='CAREE compilation · historical only'
  put(t['site'],k,float(t['lon']),float(t['lat']),t.get('country','Kyrgyzstan'),'',t['name'],status,fields[0],', '.join(fields[1:]),method,link,t['material'],position=pos,file='pamir105/'+file,locator=loc,dated=date)

# Poppler -layout physical columns. Keep all qualifiers and blanks as printed.
cols='H2O CO2 CH4 Cl SO4 HCO3 Na K Ca Mg B As Sb Pb Bi Ag Au'.split()
def bulk_calc(r):
 c=float(r['Na'])+float(r['K'])+2*(float(r['Ca'])+float(r['Mg']))
 a=float(r['Cl'])+float(r['HCO3'])+2*float(r['SO4'])
 return dict(gas_ratio=round(float(r['CO2'])/float(r['CH4']),4),cations=round(c,3),anions=round(a,3),balance_pct=round(100*(c-a)/(c+a),3))
def muruntau():
 a=pages('dis')
 out=[]
 for i,s in enumerate(a[171].splitlines(),1):
  line=clean(s)
  if not line:continue
  if line.startswith(('Кварц-','Безрудные','Кварцевая жила')):
   group=line
   phase='Q'+line[6]if line.startswith('Кварц-')else ('West'if line.startswith('Безрудные')else 'Auminzatau')
   continue
  if len(line.split())!=18:continue
  code,*values=line.split()
  if code=='Номер':continue
  assert all(re.fullmatch(r'[\d.]+',v)for v in values),line
  r=dict(no=len(out)+1,page=172,line=i,phase=phase,heading=group,sample=code,**dict(zip(cols,values,strict=True)),sha256=sha(line.encode()))
  out.append(dict(**r,**bulk_calc(r)))
 print('Bulk',Counter(r['phase']for r in out))
 save('bulk',out)
 tests=[]
 def parts(s,b):
  return [clean(s[i:j]).replace('\uf0b1','±')for i,j in zip(b,b[1:]+[None])]
 for p,tab,start,end,b,headers in [
 (170,33,6,54,[0,4,26,37,49,59,78,85],[6,9,27,35,38,42]),
 (171,34,7,24,[0,4,23,36,50,65,80,94],[7,15,18]),
 (171,35,36,57,[0,4,23,35,52,65,80,94],[36,43,50,53,55])]:
  for i in range(start,end+1):
   s=a[p-1].splitlines()[i-1]
   if i in headers:
    group=clean(s);phase='Q'+str(1+['I','II','III'].index(re.match('Кварц-([I]+)',group)[1])) if group.startswith('Кварц')else 'Granite' if 'гранит'in group else 'Carb IV'
    continue
   kind,code,c1,c2,c3,c4,c5,n=parts(s,b)
   assert kind in ('П','В')and re.fullmatch(r'>?\d+',n)and code and c2+c4,s
   tests.append(dict(id=f'T{tab}-{i}',tab=tab,page=p,line=i,phase=phase,heading=group,kind=kind,sample=code,c1=c1,c2=c2,c3=c3,c4=c4,c5=c5,n=n,sha256=sha(clean(s).encode())))
 print('Thermal',Counter(r['tab']for r in tests))
 save('inclusions',tests)
def comparison():
 bulk=read('bulk');inc=read('inclusions')
 out=[]
 # Preserve the stricter literal pass before considering punctuation variants.
 for b in bulk:
  nearest=[t for t in inc if t['sample']==b['sample']and t['phase']==b['phase']]
  rule='Literal'
  if not nearest:
   rule='Punctuation variant'
   key=lambda x:re.sub('[- /]','',x)
   nearest=[t for t in inc if key(t['sample'])==key(b['sample'])and t['phase']==b['phase']]
  if not nearest:continue
  ratio=[int(t['c1'])for t in nearest if t['tab']=='35' and t['c1'].isdigit()]
  assert len(ratio)<=1
  out.append(dict(no=b['no'],rule=rule,sample=b['sample'],phase=b['phase'],tests='|'.join(t['id']for t in nearest),bulk_ratio=b['gas_ratio'],gas_ratio=ratio[0]if ratio else '',factor=round(ratio[0]*float(b['CH4'])/float(b['CO2']),2)if ratio else '',secondary='Yes'if any(t['kind']=='В'for t in nearest)else 'No explicit secondary in match'))
 save('compare',out)
 print('Shared label',[(r['sample'],r['tests'],r['factor'])for r in out])

# Book PDF page as key. The OCR prints no. 82 twice. Candidate licensing rows are regional tests.
sheet_refs={13:[420],22:[24,1452],24:[42],27:[1231],33:[51],36:[71,1622],40:[1576],44:[13],53:[467],56:[918],59:[1507],62:[1760],69:[163],99:[467],103:[1336],114:[467],117:[1414],124:[233],130:[1012],139:[37],149:[1943],194:[1411],196:[137]}
plate_refs={13:219,16:236,22:234,24:223,33:87,36:227,44:246,53:229,99:251,114:251}
test_shifts={24:(3,0),36:(0,1)}
def sheet(k):
 b,z,n=k.split('-');i,j=divmod(int(n)-1,12)
 assert b in 'JK' and 0<=i<12
 return (int(z)-31)*6+j/2,(44 if b=='K' else 40)-i/3
def test(keys,x,y):
 if not (keys and x and y):return ''
 # Published minutes rounded to seven decimal places. Resolve edges before rejecting a point.
 delta=max(min(x-l,l+.5-x,y-u+1/3,u-y)for l,u in map(sheet,keys))
 return 'On edge' if abs(delta)<1e-7 else 'Inside' if delta>0 else 'Outside'
def gold():
 a={int(t['row']):t for t in table('Kyrgyzstan')if t['edition']=='26'}
 b={int(t['no']):t for t in read('atlas')}
 out=[];name=''
 for p,t in enumerate(pages('gold'),1):
  for j,s in enumerate(t.splitlines(),1):
   s=clean(s)
   if re.match(r'^\d+[. ]+\s*[А-Я]',s):name=s
   if 'координат'not in s.lower():continue
   z=re.findall(r"(\d{2})\s*°\s*(\d{1,2})\s*'",s)
   x=y=''
   if len(z)==2 and all(int(m)<60 for _,m in z)and 'в'in s.split(',')[-1]:
    y,x=(round(int(h)+int(m)/60,7)for h,m in z)
   ids=sheet_refs.get(p,[])
   keys=sorted(set(k for r in ids for k in re.findall(r'[JK]-\d\d-\d+',a[r]['raw_sheet'].replace('К','K'))))
   assert bool(keys)==bool(ids)
   n=plate_refs.get(p,'');m=b.get(n,{})
   u,v=(float(m[f])if m.get(f)else ''for f in ('plate_lon','plate_lat'))
   tx=ty=''
   if p in test_shifts:
    h,k=test_shifts[p];tx,ty=round(x+h,7),round(y+k,7)
   out.append(dict(page=p,line=j,name=name,printed=s,lon=x,lat=y,parse='Literal minutes'if x else 'Check typography or direction',rows='|'.join(map(str,ids)),objects=' / '.join(a[r]['object']for r in ids),sheets='|'.join(keys),book_test=test(keys,x,y),atlas=n,plate_lon=u,plate_lat=v,plate_test=test(keys,u,v),offset_m=distance(x,y,u,v)if x and u else '',trial_lon=tx,trial_lat=ty,trial_test=test(keys,tx,ty),trial_m=distance(tx,ty,u,v)if tx else '',sha256=sha(s.encode())))
 print('Book',len(out),Counter(t['parse']for t in out),Counter(t['book_test']for t in out))
 print([(r['page'],r['book_test'],r['plate_test'],r['offset_m'],r['trial_m'])for r in out if r['book_test']=='Outside'or r['plate_lon']])
 save('gold',out)
def facilities():
 why={15:(33,'Separate project coordinate in IMC §6.2. Central licence and plate support the district. Gold text has a nonnumeric minute.'),
 16:(24,'Specific left-bank name, Chuy and both sheets support the plate region. Book longitude is disputed. Exclude the Talas namesake on p. 50.'),
 17:(114,'Three deposits share a licence. The old symbol groups two names. Province also needs review.'),
 18:(16,'Existing operator location. Legacy point already held.'),
 19:(22,'Deposit minutes agree regionally with the named licence and plate. Keep legacy offset visible.'),
 20:(107,'Existing Solton-Sary reference. The book uses a related district name.'),
 24:('','District wording alone cannot isolate a gypsum working.'),
 25:('','No. 2 is more specific than the complex symbol. Licence row 1459 has no sheet.'),
 42:('','Need a particular cut within the named locality.'),
 43:(36,'Degree conflict. Licence rows cover parts. Historical symbol alone does not establish working identity.'),
 45:('','Several similarly named material sites. Check the quarry permit and commodity.'),
 46:('','Need a footprint for the named subarea.'),
 48:(13,'Deposit minutes, named licence, plate and Talas agree at regional scale.'),
 51:('','Confirm the antimony working independently of the complex and plant.')}
 old={16:[252],18:[258],19:[257],20:[255],48:[254,256]}
 f={r['site_id']:r for r in table('facilities')}
 g={r['page']:r for r in read('gold')};a={r['site']:r for r in read('atlas')if r['site']}
 out=[]
 for r in table('Yearbook'):
  if r['code']!='KG':continue
  fid=r['facility'];no=int(fid[-2:])
  p,reason=why[no];t=g.get(str(p),{});site=r['site']
  m=a.get(site,t)
  prev=[]
  for i in old.get(no,[]):
   v=f['NEU-'+str(i)];dist=distance(m['lon'],m['lat'],v['longitude'],v['latitude'])if m.get('lon')else ''
   prev.append(f"{v['site_id']} · {v['map_status']} · {v['latitude']} N {v['longitude']} E"+(f" · {dist/1000:.1f} km from {'selected reference'if site in a else 'book'}"if dist else ''))
  out.append(dict(**{k:r[k] for k in 'record facility name place commodity operator status site'.split()},book=p,reason=reason,legacy=' / '.join(prev)))
 assert {t['facility']:t['site']for t in out if t['site']and t['site'].startswith('KYA-')}==PLACE
 save('facilities',out)

# Kuru-Tegerek p. 514, right column. Intersection of named propylitic and late carbonate-phyllic minerals.
repeat={'quartz','pyrite','molybdenite','chalcopyrite','pyrrhotite','gold'}
def masks():
 obs={(r['candidate'],r['evidence'],r['code']):r for r in table('Overprint-records')}
 pairs=[];w=[]
 for t in table('Scarp-stability'):
  k=t['tag']
  x,y=[set(filter(None,obs[k,j,t[h+'_code']]['strict_mapped_list'].split('|')))for j,h in [('listed','yes'),('unlisted','no')]]
  both=x&y
  fmt=lambda a:'|'.join(sorted(a))
  pairs.append(dict(**{h:t[h]for h in 'row tag mineral rule yes_code no_code first second at_100'.split()},both=fmt(both),recurring=fmt(both&repeat),other=fmt(both-repeat),result='Outside set'if both-repeat else 'All recur'if both else 'Empty'))
 for b in table('Scarp-bands'):
  a=[r for r in pairs if r['tag']==b['tag']]
  r=dict(tag=b['tag'],mineral=b['mineral'],region=b['region'],test=b['test'],pairs='|'.join(t['row']for t in a),flagged='|'.join(t['row']for t in a if t['result']=='All recur'))
  for rule in ['original','exact','relaxed']:
   z=[v for v in a if v['rule']==rule]
   r[rule]=len(z);r[rule+'_all']=sum(v['result']=='All recur'for v in z)
  w.append(r)
 save('windows',w);save('pairs',pairs)
 print('Repeated set',Counter((r['rule'],r['result'])for r in pairs))
def growth():
 g=[
 ('K1','Kuru-Tegerek','Garnet skarn','Andradite-rich replacement','Garnet persists as a mineral family across replacement. A locality list can hide the change.','Look for truncated growth zones and map andradite composition across the contact.','sol.pdf',3,'514, lower left column'),
 ('K2','Kuru-Tegerek','Pyroxene skarn','Pyroxene-rich replacement','A second family survives as the dominant name. The description gives no individual crystal continuity.','Check for reaction fronts inside the earlier skarn.','sol.pdf',3,'514, lower left column'),
 ('K3','Kuru-Tegerek','Garnet and magnetite skarns','Propylitic zones with chalcopyrite, pyrrhotite and gold','The authors describe an overprint. The abstract gives no coordinates for a traversed contact.','Map replacement and sulfide textures across a single contact.','kuru.html','','2018 abstract, opening sequence'),
 ('K4','Kuru-Tegerek','Propylitic zones','Late carbonate-phyllic veins','Quartz, chalcopyrite, molybdenite, pyrrhotite, pyrite and native gold occur in both descriptions. Repeated names do not establish a single event.','Separate vein-hosted grains from the adjacent alteration. Recheck growth bands in quartz.','sol.pdf',3,'514, right column'),
 ('K5','Kuru-Tegerek','Intrusive rocks','Carbonate-phyllic replacement zones','The same late alteration also replaces intrusive rock. Host choice can change a comparison.','Match host lithology across the alteration front.','sol.pdf',3,'514, right column, after native gold'),
 ('K6','Kuru-Tegerek','Mafic quartz monzogabbro dikes','Quartz, muscovite and carbonate veins','A later gold-bearing assemblage follows the dikes. A magmatic fluid source remains an interpretation.','Date crosscutting relationships separately from zircon crystallization.','kuru.html','','2018 abstract, dikes and veins'),
 ('M1','Muruntau','Pre-ore quartz I','Quartz II with scheelite and arsenopyrite II','The stage labels in the dissertation order the hosts. Several secondary populations occur in early hosts.','Check each mapped trail against growth boundaries.','dis.pdf',170,'Table 33, also pp. 168–169'),
 ('M2','Muruntau','Gold-quartz stage II','Gold-sulfide stage III','Arsenopyrite and quartz recur. Bulk chemistry is grouped by quartz generation.','Compare gas release and bulk extraction on matched growth zones.','dis.pdf',172,'Table 36 and p. 168'),
 ('M3','Muruntau','Ore-stage quartz','Post-ore carbonate IV','Primary and secondary measurements have separate rows in carbonate.','Check carbonate boundaries and use the text with Fig. 51.','dis.pdf',170,'Table 33, last block and p. 169'),
 ('M4','Muruntau','Vein quartz','Later aqueous inclusions','Secondary aqueous fluids occur in several vein types. Low-temperature brines occur near the Southern Fault.','Check fault proximity before assigning a late brine. Do not splice the two studies by stage number.','mur.pdf',2,'ECROFI 2001, pp. 183–184, across page break'),
 ('U1','Kutessai II','Greenschist-facies host','Granophyre and quartz-fluorite veins','The caption identifies both cutting the host. Their relative order is unspecified.','Check vein intersections with a dike margin.','ree3.txt','','USGS image panel 1'),
 ('U2','Kutessai II','Fluorite vein','Sulfide stringers in fluorite','Only the spatial relation is explicit. Panel 4 names sulfides elsewhere.','Follow the contact in panel 6 before deciding whether stringers crosscut or grew with fluorite.','ree3.txt','','USGS image panels 4 and 6')]
 save('growth',[dict(zip('id place first second reading test file page locator'.split(),r,strict=True))for r in g])
 # Ranges in abstract sequence, not a set of separately measured homogenization temperatures.
 fluids=[
 ('K1','Earliest retrograde garnet','Vapor','1.7–3.4','460–500','Homogenization to vapor','Host explicit'),
 ('K2','Retrograde','Aqueous','4.0–5.0','400–440','Fluid temperature','No individual host in abstract'),
 ('K3','Retrograde boiling','Gas-rich','0.6–1.2','420 → 370','Boiling model','~350 → 300 bar, conjugate of K4'),
 ('K4','Retrograde boiling','Brine','~39 → 31','420 → 370','Boiling model','Same episode as K3. Metal partition is proposed.'),
 ('K5','End of retrograde','Saline','~40–42','','Direct separation proposed','No temperature assigned here'),
 ('K6','Propylitic','Saline','~40 → 14','~370 → 320','Cooling interpretation','Authors link cooling and redox change to Au deposition'),
 ('K7','Phyllic','Aqueous','4.5–6.7','','Influx','Keep subsequent carbonic fluid separate'),
 ('K8','Phyllic','NaCl–CO₂–H₂O','','~340 → 255','Cooling and boiling interpretation','No transfer of preceding salinity')]
 save('fluids',[dict(zip('id phase fluid NaCl_eq_wt_pct temperature_C basis limit'.split(),r,strict=True))for r in fluids])

names='bro.pdf un.pdf esc.html gold.pdf imc.pdf bo.html sb.json tien.json tien.html ree0.xlsx ree2.jpg ree3.txt ree4.txt ree5.xml mur.pdf gr.pdf dis.pdf kuru.html sol.pdf li.pdf sv.pdf'.split()
def sources():
 u=urls();out=[]
 for name in names:
  b=(d/name).read_bytes()
  role='PDF mirror'if name in ['imc.pdf','gold.pdf','mur.pdf']else 'Abstract'if name in ['gr.pdf','kuru.html']else 'Bibliography'if name in ['li.pdf','sv.pdf']else 'Source snapshot'
  ck=actual=''
  if name.startswith('ree'):
   file=load('sb')['files'][int(name[3])]
   ck=file['checksum']['value'];actual=hashlib.md5(b).hexdigest()
   assert (actual!=ck)==(name=='ree5.xml')and len(b)==file['size']
   role=file['name']+(' · checksum mismatch, excluded'if actual!=ck else '')
  out.append(dict(file=(d/name).as_posix(),url=u[name],sha256=sha(b),bytes=len(b),scope=role,catalogue_md5=ck,download_md5=actual))
 save('sources',out)
 loc={'bro':list(range(138,160)),'gold':sorted({1,2,50}|{int(t['page'])for t in read('gold')}),'imc':[276],'li':[10],'sv':[5],'dis':[1,34,35,36,37,38,39]+list(range(168,179)),'sol':[3,4],'mur':[1,2],'gr':[1]}
 v=[]
 for k,pp in loc.items():
  a=pages(k)
  for p in pp:
   s=clean(a[p-1])
   assert s
   v.append(dict(file=k+'.pdf',page=p,characters=len(s),sha256=sha(s.encode())))
 save('pages',v)
 print('Pages',len(v))
 assert '414—426'in clean(pages('li')[9])and'Букукинского'in pages('sv')[4]
 assert '41° 15’ 30”'in clean(pages('imc')[275]) and '71° 03’ 43”'in clean(pages('imc')[275])
 assert '460-500'in (d/'kuru.html').read_text(encoding='utf8')
def controls():
 from itertools import combinations
 u=Counter(t for r in table('Overprint-records')if r['evidence']!='held'for t in set(r['strict_mapped_list'].split('|'))if t)
 rank=sorted(u,key=lambda t:(-u[t],t))
 mask=repeat&set(rank)
 assert mask=={rank[i-1]for i in (1,3,6,16)}
 pairs=[(r['row'],set(r['both'].split('|')))for r in read('pairs')if r['rule']=='exact'and r['both']]
 def hits(v):return [n for n,s in pairs if s<=v]
 out=[]
 for kind,n in [('Rank bands',16),('All top 16',16),('All top 20',20),('All top 24',24)]:
  z=rank[:n]
  sets=[set(k)for k in combinations(z,4)]
  if kind=='Rank bands':
   sets=[x for x in sets if len(x.intersection(z[:4]))==2 and len(x.intersection(z[4:8]))==1 and len(x.intersection(z[12:16]))==1]
  assert mask in sets
  counts=Counter(len(hits(x))for x in sets)
  num=len(hits(mask));hi=max(counts);best=next(x for x in sets if len(hits(x))==hi)
  out.append(dict(no=len(out)+1,kind=kind,ranked='|'.join(z),frequency='|'.join(str(u[t])for t in z),tested=len(sets),lower=sum(v for k,v in counts.items()if k<num),equal=counts[num],higher=sum(v for k,v in counts.items()if k>num),highest=hi,example='|'.join(sorted(best)),pair_ids='|'.join(hits(best)),histogram='|'.join(str(counts[i])for i in range(hi+1))))
 print('Common terms',[(r['kind'],r['tested'],r['equal'],r['higher'],r['highest'])for r in out])
 save('controls',out)
counts=dict(controls=4,atlas=606,tien=384,gold=96,facilities=21,windows=54,pairs=159,growth=12,fluids=8,inclusions=75,bulk=15,compare=5,pages=146,sources=21)
def build(original=False):
 if original:
  atlas();tien();gold();muruntau();sources()
 masks();controls();comparison();growth();facilities()
 a=read('atlas');s=mapped();t=read('tien')
 assert len({r['site']for r in s})==len(s)==86
 assert Counter(r['world']for r in s)=={'KG':66,'KZ':12,'UZ':7,'TJ':1}
 assert all(not r['hold'] and r['material']for r in s)
 assert all(r['site']=='TSR-'+r['no'] and r['verified']=='Yes'for r in t if r['site'])
 for r in a:
  if r['pixel_x']:assert locate(int(r['pixel_x']),int(r['pixel_y']))==(float(r['plate_lon']),float(r['plate_lat']))
  if r['site']and r['no']!='87':
   assert r['status']in('worked out','exploited')and r['symbol']in('Operating symbol','Abandoned symbol')
 assert Counter(r['book_test']for r in read('gold'))=={'':78,'Inside':14,'Outside':2,'On edge':2}
 assert {r['page']for r in read('gold')if r['trial_test']=='Inside'and float(r['trial_m'])<2000}=={'24','36'}
 assert sum(r['site'].startswith('KYA-')for r in read('facilities'))==9
 assert {r['tag']for r in read('windows')if r['flagged']}=={'L01','L02','L13'}
 for r in read('bulk'):
  assert all(str(v)==r[k] for k,v in bulk_calc(r).items())
 assert [r['factor']for r in read('compare')if r['factor']]==['9.89','12.75','16.72']
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')})
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k in ('pages','sources'):continue
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Pamir.json',b)
 print('Central Asia',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Pamir*')if p.suffix in ('.csv','.json')}==manifest['pamir_audits']
 from study_pack import verify_register
 verify_register(root,'Pamir')
 assert {k for k in rows if k.startswith(('KYA-','TSR-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t.get('country','Kyrgyzstan')and (r[4]or '')==t['material'].split(', ')[0],(k,r[3:5])
  assert data['regional'][k]['source']==k[:3]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

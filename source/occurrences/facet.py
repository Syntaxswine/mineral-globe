"""Historical production, regional source checks and Austrian inclusion populations. See Vugg-Facet.md."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,re,hashlib,sys,json,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('lode112')
def read(k):return table('Facet-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Facet-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join((s or '').split())
def scr(s):return ''.join(s.split())
def fingerprint(row):return sha(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode())
from ghat import pdftext,distance
from rift import project,spatial

import zipfile
import shapely as sh
from pyproj import Geod
import numpy as np
def ca():
 import openpyxl
 m=load('can4')['files'][0]
 z=zipfile.ZipFile(d/'pr.zip')
 b=z.read(m['name'])
 assert len(b)==m['size'] and hashlib.md5(b).hexdigest()==m['computed_md5']
 return openpyxl.load_workbook(io.BytesIO(b),data_only=True)

prov=dict(zip('10 12 13 24 35 46 47 48 59 60 61 62'.split(),'Newfoundland-and-Labrador/Nova Scotia/New Brunswick/Quebec/Ontario/Manitoba/Saskatchewan/Alberta/British Columbia/Yukon/Northwest Territories/Nunavut'.split('/')))
import unicodedata
def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s or '').lower())
def bare(s):return re.sub('(mines?|colliery)$','',norm(s))
def caindex():
 a=[r for i in range(8)for r in load('mine'+str(i))['features']]
 assert sorted(r['attributes']['OBJECTID']for r in a)==sorted(load('hcids')['objectIds'])
 idx=defaultdict(dict)
 for t in a:
  r=t['attributes']
  for k in ('Mine_Name','Alias'):
   n=bare(r[k])
   if len(n)>3:idx[n][r['OBJECTID']]=t
 return a,idx

doi='https://doi.org/10.6084/m9.figshare.23740071.v4'
def v(z):return '' if z is None else str(z).strip()
def periods(r):
 out=[]
 for j in range(1,4):
  a,b=[v(r[k+str(j)])for k in ('open','close')]
  if not a and not b:continue
  checks=[]
  if not a.isdigit() or not (b.isdigit()or b=='open'):checks.append('read cells')
  elif b!='open' and int(a)>int(b):checks.append('reversed')
  if any(t['start']==a and t['end']==b for t in out):checks.append('repeat')
  if a.isdigit()and any(t['end']=='open'or t['end'].isdigit()and int(t['end'])>=int(a)for t in out):checks.append('touch or overlap / order')
  out.append(dict(key='MCN-'+str(r['i']),slot=j,start=a,end=b,check=' · '.join(checks)))
 return out
def canada():
 book=ca()
 s=list(book['Data'].values)
 cs=[dict(i=j,**dict(zip(s[0],row)))for j,row in enumerate(s[1:],2)]
 assert len(cs)==947 and load('can4api')['data']['id']==load('can4')['doi']==doi[16:]
 polys={}
 for c,p in prov.items():
  f=load('ca'+c)
  assert f['crs']['properties']['name']=='EPSG:4269' and len(f['features'])==1 and f['features'][0]['properties']=={'PRUID':c}
  g=sh.from_geojson(json.dumps(f['features'][0]));sh.prepare(g)
  polys[p]=g
 a,idx=caindex()
 editions=[r for r in table('Canada-900A')if r['site_id']]
 twins=defaultdict(list)
 for r in cs:twins[r['longitude'],r['latitude']].append(str(r['i']))
 geod=Geod(ellps='WGS84')
 xs,ys=np.transpose([(r['longitude'],r['latitude'])for r in cs])
 assert np.isfinite(xs).all() and np.isfinite(ys).all()
 def dist(locs):
  u,w=np.transpose(locs)
  return [geod.inv(np.full_like(u,x),np.full_like(w,y),u,w)[2]for x,y in zip(xs,ys)]
 yearly=dist([(float(r['geometry_lon']),float(r['geometry_lat']))for r in editions])
 # Search name variants only within the same named province.
 sites=[];ops=[];leads=[];rows=[]
 for r,mm in zip(cs,yearly):
  x,y=r['longitude'],r['latitude'];i=r['i'];key='MCN-'+str(i);pr=r['province']
  peers=' '.join(j for j in twins[x,y]if j!=str(i))
  falls=[p for p,g in polys.items()if sh.contains_xy(g,x,y)]
  name=clean(r['namemine'])
  hits=[]
  for t in idx[bare(name)].values():
   z=t['attributes'];u=t['geometry']
   if z['Province']==pr.replace('-',' '):
    hits.append((distance(x,y,u['x'],u['y']),z['OBJECTID'],v(z['MUID'])))
  for gap,oid,muid in sorted(hits):leads.append(dict(key=key,oid=oid,muid=muid,gap_m=gap))
  match=min(hits)if hits else ('','','')
  close=[]
  for j in np.argsort(mm):
   t=editions[j]
   same=bool(len(bare(name))>3 and bare(name)==bare(t['name']) and pr.replace('-',' ')==t['province'])
   if same:close.append(mm[j])
   if mm[j]<=1000 or same:
    rows.append(dict(key=key,year=t['year'],feature=t['feature'],site=t['site_id'],name=t['name'],gap_m=round(float(mm[j]),1),label=int(same),source=t['source_url']))
  why=[]
  if falls!=[pr]:why.append('province')
  if hits and match[0]>20000:why.append('Hub name >20 km')
  if close and min(close)>20000:why.append('900A name >20 km')
  if x==-y:why.append('mirrored degrees')
  prod=[clean(r[f'commodity{k}'])for k in range(1,9)if r[f'commodity{k}']]
  vals={clean(z).lower()for z in r['commodityall'].split(',')}
  same=set(z.lower()for z in prod)==vals
  keep=list(dict.fromkeys(z for z in prod if z.lower()in vals))
  assert keep
  op=periods(r);ops.extend(op)
  dates=' · '.join(t['start']+'–'+t['end']for t in op)
  sites.append(dict(key=key,row=i,name=name or clean(r['company1'])+' · operator, row '+str(i),label='mine' if name else 'operator',town=clean(r['town']),province=pr,country='Canada',lon=x,lat=y,in_province=' | '.join(falls),shared=peers,hold=' · '.join(why),products=', '.join(keep),listed=r['commodityall'],priority=' | '.join(prod),disagree=int(not same),periods=dates,check=int(any(t['check']for t in op)),status='Historical production · MinCan 1950–2022',hub_source=v(r['source1']),hub_count=len(hits),hub_oid=match[1],hub_id=match[2],hub_m=match[0],edition_m=round(float(mm.min()),1),label_m=round(float(min(close)),1)if close else '',sha256=fingerprint(r)))
 spatial(sites)
 save('sites',sites);save('periods',ops);save('names',leads);save('editions',rows)
 print(len(sites),len(ops),len(rows),len(leads),Counter(r['hold']for r in sites))
def placed():return [r for r in read('sites')if r['site']]
def register(put,links):
 for s in ['can4.json','can4api.json','pr.zip']+['ca'+c+'.json'for c in prov]:
  links['lode112/'+s]=urls()[s]
 for r in placed():
  put(r['site'],'MCN',float(r['lon']),float(r['lat']),'Canada',r['province'],r['name'],r['status'],r['products'],'','',doi,r['products'],
      position='MinCan reference point · province screened'+(' · shared coordinates' if r['shared']else ''),
      file='lode112/pr.zip',locator='Data · row '+r['row'],dated='MinCan · 1950–2022')
region_names=dict(zip('충남 강원 경북 충북 전남 경기 경남 전북 인천 울산 세종 광주 부산 대구 서울 대전'.split(),'South Chungcheong/Gangwon/North Gyeongsang/North Chungcheong/South Jeolla/Gyeonggi/South Gyeongsang/North Jeolla/Incheon/Ulsan/Sejong/Gwangju/Busan/Daegu/Seoul/Daejeon'.split('/')))
classes={'석탄':'Coal','금속':'Metal','비금속':'Nonmetal'}
def korea():
 def rows(k):return [r for r in csv.reader(io.StringIO((d/(k+'.csv')).read_bytes().decode('cp949')))if r]
 hdr,*kr=rows('kr')
 assert hdr=='가행광여부 광산명 광산유형 시도 시군구 읍면동 리'.split()
 assert len(kr)==5147 and set(r[1]for r in kr)==set(classes)
 totals=[];krs=[]
 for j,(year,cat,n,status)in enumerate(rows('kcls')[1:],2):
  assert status=='폐광' and cat.endswith('광산')
  typ=cat[:-2]
  check=sum(r[1]==typ for r in kr)if year=='2024'else ''
  assert check==''or check==int(n)
  totals.append(dict(key=year+'-'+classes[typ],row=j,year=year,category=cat,kind=classes[typ],official=int(n),observed=check))
 exact=defaultdict(list);freq=Counter(t[2]for t in kr)
 for i,r in enumerate(kr,2):exact[tuple(r)].append(str(i))
 for i,r in enumerate(kr,2):
  status,cat,name,prov,district,town,ri=r
  assert status=='폐광' and name and name not in classes
  krs.append(dict(key='KR-'+str(i),row=i,status=status,mine_name_column=cat,mine_type_column=name,kind=classes[cat],province=prov,region=region_names[prov],district=district,town=town,village=ri,frequency=freq[name],same=' '.join(k for k in exact[tuple(r)]if k!=str(i)),sha256=fingerprint(r)))
 save('korea',krs);save('totals',totals)
 print('Korea',len(exact),len(freq),Counter(r['kind']for r in krs),sum(bool(r['same'])for r in krs),freq.most_common(2))
def maltacodes(ref):
 for part in ref.split('-'):
  kind,gozo,num,suffix=re.fullmatch('Q([HS])(G?)([0-9]+)([A-Z]?)',part).groups()
  yield kind+(gozo or 'M')+num.zfill(2)+suffix
def malta():
 from lxml import etree as et
 def data(k):return et.parse(str(d/(k+'.xml'))).xpath('//*[local-name()="member"]')
 def field(t,k):return t.xpath('.//*[local-name()="'+k+'"]')
 def gid(t):return t.attrib['{http://www.opengis.net/gml/3.2}id']
 mines={};areas={}
 for t in data('mtmine'):
  ident=gid(t[0])
  assert field(t,'localId')[0].text==field(t,'mineName')[-1].text==ident and ident not in mines
  mines[ident]=clean(field(t,'description')[0].text)
 for t in data('mtocc'):
  spec=field(t,'specification')[0].attrib['{http://www.w3.org/1999/xlink}href']
  ident=spec.split('#')[-1]
  assert spec.endswith('&ID='+ident+'#'+ident) and gid(t[0])=='Feature_'+ident and ident not in areas
  areas[ident]=gid(t[0])
  for poly in field(t,'Polygon'):
   assert poly.attrib['srsName'].endswith('/4258')
   for ring in field(poly,'posList'):
    pts=np.array(ring.text.split(),dtype=float).reshape((-1,2))
    assert np.all(pts[0]==pts[-1]) and np.all((pts>[35,14])&(pts<[37,15]))
 assert len(mines)==len(areas)==63 and set(mines)==set(areas)
 # Publish ERA codes and the comparison outcome only. Keep the licensed layer local.
 assert 'isqof'in mines['QS32'].lower() and 'mqabba'in mines['QS32'].lower()
 c=defaultdict(list);features=defaultdict(list)
 for r in table('Pripyat-Malta'):
  for code in r['codes'].split():c[code].append(r['row'])
 for k in mines:
  for code in maltacodes(k):features[code].append(k)
 cross=[]
 assert len(set(features)-set(c))==10 and len(c)==86
 for code in sorted(c):
  ids=features[code]
  cross.append(dict(key=code,rows=' '.join(c[code]),test='candidate'if ids else 'ERA only'))
 print('Malta',Counter(t['test']for t in cross),len(c),len(features))
 save('malta',cross)
from lxml import html
def paper():
 return html.fromstring((d/'kor.html').read_bytes().decode("utf8"))
def observations():
 # See §§3 and 5.1, especially the starred Spd host. No assignment of ranges to single specimens.
 yield 'N','Wirtbartl','WB01/02',8,'Nitrogen bubble, not carbon dioxide. Post-entrapment modification precludes trapping estimates.'
 yield 'A','Wirtbartl','WB01/02',8,'About four parts calcium chloride to one sodium chloride inferred from hydrohalite.'
 yield 'G','Handalpe, Gressenberg, Koralpetunnel','W01/02/05, W06, Kor_3 (area set)',8,'Re-equilibration. The solid inventory in the text differs from the grouped table.'
 yield 'T1','Handalpe and Gressenberg','W04/05, W06',12,'Early carbonic population. Retain the unusual printed mol% scale.'
 yield 'T2','Handalpe and Gressenberg','W04/05, W06',12,'Near graphite-bearing cracks. Initially grouped with primary fluids in the text, later assigned to pseudo-secondary or secondary ones.'
 yield 'S','Brandrücken','W07/08',12,'First Type-S row. Necking and reaction with the host compromise the original composition. Figure 3i labels Fl in W08. The text also mentions fluorite at Klementkogel.'
 yield 'SK','Klementkogel','Klem_1',13,'Second Type-S row, Spd*. Section 5.1.3 specifically reports zircon here. Do not project it into the W07/08 fluid.'
 yield 'Q1','Wirtbartl','WB01/02',13,'Earlier clusters in matrix quartz. Text reports one phase at room temperature. Retain the different phase entry in Table 1.'
 yield 'Q2','Wirtbartl','WB01/02',13,'Rupture and necking. The original connection to Q1 is unresolved. Eutectic endpoints printed in descending order.'
 yield 'Q3','Wirtbartl','WB01/02',13,'Younger planes cross grain boundaries in recrystallized quartz. An Eoalpine origin remains an interpretation.'
def chemistry():
 rows=[[clean(h.text_content())for h in t.xpath('./td|./th')]for t in paper().xpath('//table')[0].xpath('.//tr')]
 hosts={'Qz':'Quartz','Spd':'Spodumene','Spd*':'Spodumene','Grt':'Garnet','Tur':'Tourmaline'}
 cols='melt_car eutectic hydrohalite ice clathrate car_L car_V total_aqu total_car density salt'.split()
 groups=[];cells=[];extras=[]
 assert len(rows)==33
 for j,(k,area,samples,page,note)in enumerate(observations(),1):
  a,b,c=rows[j],rows[11+j],rows[22+j]
  assert a[1]==b[0]==c[0]=='Type-'+k[0] + (k[1:] if k!='SK' else '')
  assert (k=='SK')==(a[0]=='Spd*')
  group=dict(key=k,host=hosts[a[0]],symbol=a[0],type=a[1],texture=a[2],system=a[3],phases=a[4],area=area,samples=samples,page=page,note=note)
  for i,(col,raw)in enumerate(zip(cols,b[-5:]+c[1:],strict=True)):
   flag={'':'blank','n.o.':'not observed','n.c.':'not calculated'}.get(raw,'approximate' if raw.startswith('~')else 'range')
   n=re.findall(r'-?[0-9]+\.[0-9]+',raw.replace('−','-'))
   assert len(n)==(2 if flag=='range'else 1 if flag=='approximate'else 0)
   label=(rows[11][-5:]+rows[22][1:])[i]
   unit=['°C']*9+['g/cm³','total equiv. mass%']
   cells.append(dict(key=k+'-'+col,group=k,field=col,raw=raw,flag=flag,first=n[0]if n else '',second=n[1]if len(n)==2 else '',unit=unit[i],method='calculation' if i>=9 else 'microthermometry',page=7 if i<5 else 8,column=label,ordinal=j))
   group[col]=raw
  groups.append(group)
 save('fluids',groups);save('cells',cells)
 for k,field,relation,v1,v2,unit,page,basis in [
  ('A','CaCl2:NaCl','about','4','1','ratio',8,'Hydrohalite melting'),
  ('G','CO2','greater than','60','','mol%',8,'Carbonic melting'),
  ('T1','CO2','printed range','0.71','0.80','mol%',12,'Check fraction versus percent before use'),
  ('T2','NaCl/(NaCl+CaCl2)','about','0.7','','ratio',12,'Hydrohalite melting'),
  ('S','NaCl/(NaCl+CaCl2)','about','0.7','','ratio',12,'Hydrohalite melting'),
  ('Q2','NaCl/(NaCl+CaCl2)','about','0.4','','ratio',13,'Hydrohalite melting'),
  ('Q3','NaCl/(NaCl+CaCl2)','about','0.3','','ratio',13,'Hydrohalite melting')]:
  extras.append(dict(key=k,field=field,relation=relation,first=v1,second=v2,unit=unit,page=page,basis=basis))
 save('chemistry',extras)
 print('table',Counter(r['flag']for r in cells))
def stages():
 # Observation, interpretation, and remaining test are different columns.
 data=[
 ('N A G','Garnet',8,'§5.1.1, Fig. 3a–d','Separate gas-rich and aqueous inclusions occur in garnet. Some have necks and abundant solids.','The authors propose trapping of separate fluids during garnet growth.','G comes from other fields. Compare growth zones before combining populations.'),
 ('T1','Tourmaline',12,'§5.1.2, Fig. 3h','Quartz enclosed in tourmaline preserves rounded carbonic inclusions.','Raman chemistry suggests trapping alongside T1.','Similar chemistry alone cannot synchronize the two hosts.'),
 ('T2','Tourmaline',12,'§5.1.2, Fig. 3g','Aqueous and carbonic inclusions lie near graphite-bearing fractures.','Later trapping or modification is plausible.','Trace the fractures against mapped growth zones.'),
 ('S SK','Spodumene',12,'§5.1.3, Fig. 3i–j','Elongate cavities contain variable solids. W08 and Klem_1 are separate panels.','Necking may partition one trapped fluid into several pockets.','Do not count each pocket as a distinct pulse.'),
 ('S SK','Spodumene',17,'§6, reaction 1','Carbonates and hydrous silicates occur inside the host.','The authors propose wall reactions producing zabuyelite and mica after trapping.','Check the reaction rim and the Ca, K and F budget. The equation combines multiple observations.'),
 ('S SK T2 Q2','Multiple fields',17,'§6, stage 2 and Fig. 7','Mixed carbonic and aqueous populations occur in several hosts.','The authors associate spodumene growth with a later mixed fluid.','This ordering spans samples. Find a single specimen with cross-cutting contacts.'),
 ('Q1 Q2','Wirtbartl quartz',13,'§5.1.4, Fig. 3k','Small aqueous inclusions surround some larger carbonic ones.','Rupture and necking can redistribute earlier fluid.','Q1 ancestry of Q2 remains open.'),
 ('Q3','Wirtbartl quartz',13,'§5.1.4, Fig. 3l','Similar small inclusions form planes across grain boundaries in recrystallized quartz.','The authors distinguish a younger generation.','Crossing establishes relative age locally. It does not date the Brandrücken prospect.'),
 ('Q3','Wirtbartl quartz',18,'§6, before §6.3','Q3 is confined to recrystallized matrix quartz.','The authors suggest an Eoalpine overprint after pegmatite growth.','Test against independently dated deformation fabrics.'),
 ('N A G','Garnet',18,'§6.3, Fig. 6','Ca-rich rims and healed cracks contrast with Ca-poor cores.','The authors interpret the rims as later metamorphic growth.','Register each inclusion against a chemical traverse before assigning an age.')]
 save('growth',[dict(key='K'+str(j),groups=g,host=h,page=p,locator=l,observation=o,interpretation=t,test=q)for j,(g,h,p,l,o,t,q)in enumerate(data,1)])
def comparisons():
 ix={(t['group'],t['field']):t for t in read('cells')}
 out=[]
 for a,b,fields in [('S','SK','salt total_car ice hydrohalite density clathrate melt_car eutectic car_L'),('Q2','Q3','salt total_aqu ice hydrohalite eutectic')]:
  for f in fields.split():
   ca,cb=[ix[k,f]for k in (a,b)]
   assert ca['flag']==cb['flag']=='range'
   (x,y),(u,w)=[sorted([float(t['first']),float(t['second'])])for t in (ca,cb)]
   left=max(x,u);right=min(y,w)
   out.append(dict(key=a+'-'+b+'-'+f,a=a,b=b,field=f,unit=ca['unit'],one=ca['raw'],two=cb['raw'],overlap='separate' if left>right else 'touch' if left==right else 'overlap',lo=left if left<=right else '',hi=right if left<=right else '',gap=round(max(left-right,0),3)))
 save('ranges',out)
def windows():
 flags={r['key']:r for r in table('Lode-flags')}
 base=table('Overprint-records')
 markers=set('Quartz Beryl Muscovite Ilmenite Zircon'.split())
 rows=[];drops=[]
 for r in table('Lode-areas'):
  k=r['key']
  local={z['code']:z for z in base if z['candidate']==k and z['source']=='MED'and z['evidence']!='held'}
  assert len(local)==int(r['eligible'])
  sets={code:set(flags[code]['terms'].split('|'))-{''}for code in local}
  count=Counter(m for s in sets.values()for m in s)
  assert set(count)==set(r['union'].split('|'))-{''}
  full=[code for code,s in sets.items()if s==markers]
  single=[code for code in sets if any(count[m]==1 for m in sets[code])]
  assert set(full)==set(r['ids'].split('|'))-{''}
  attempts=survive=0
  for code,t in local.items():
   lost=sorted(m for m in sets[code]if count[m]==1)
   remain=len(full)-int(code in full)
   if len(count)==5:
    attempts+=1;survive+=int(not lost)
    drops.append(dict(key=k+'-'+code,window=k,code=code,row=flags[code]['row'],name=t['name'],position=t['position'],lost=' | '.join(lost),left=remain))
  rows.append(dict(key=k,place=r['place'],focus=r['focus'],eligible=len(local),held=r['held'],total=r['rows'],terms=len(count),full=len(full),ids=r['ids'],attempts=attempts,survive=survive,critical=' | '.join(single),minimum=min([count[m]for m in markers]),**{m:count[m]for m in sorted(markers)}))
 save('windows',rows);save('removals',drops)
 print(len(drops),[(t['key'],t['eligible'],t['minimum'],t['critical'])for t in rows if t['terms']==5])
case={
 '32623':('Solås',0,0,'','The modern survey has a Solås point. No secure numbered counterpart in the historical comparison.'),
 '32427':('Knipan',66,23,'2 6 11','Ljosland 4 and the small thortveitite working are plausible counterparts. See the 1911 field description.'),
 '49716':('Storsynken',72,24,'2 6 11','Number and area suggest Ljosland 10. The author includes dump finds and calls the site Ljoslandsheia 5.'),
 '49342':('Tuten',80,27,'2 6','The historical Tuten has no suffix. The closest NGU point is Tuten 1 while the MED name says Tuten 2.'),
 '2483':('Tuftane',90,29,'2 6','The field description spans three cuts. The nearest NGU name covers Frikstad.'),
 '14152':('Katterås',0,32,'','Numbers 104–106 cover Katterås 1–3. The MED name says 4. Do not transfer the topaz or apatite observations.'),
 '49352':('Undeland',0,0,'','Two NGU entries have the same name. The spelling Unneland in 1922 alone cannot identify Berylbruddet.'),
 '2471':('Landsverk',108,33,'2 6','No. 108 describes quartz cement and a later dyke. The text does not identify Jokeli by name.'),
 '5609':('Brandrücken',0,4,'','The study gives one area coordinate for W07/08. A rounded position cannot identify the tunnel, depth or growth surface.')}
def med():
 rows=[];candidates=[]
 n={s['key']:s for s in table('NGU-records') if s['layer'].startswith('Industr')}
 assert len(n)==2616
 for r in table('Lode-members'):
  if r['full']!='1':continue
  k=r['key'];short,num,page,marks,note=case[k]
  x=float(r['lon']);y=float(r['lat'])
  if k=='5609':
   gap=distance(x,y,14+59/60+30/3600,46+50/60+21/3600)
   assert gap<1
   first='W07/08'
   for label,lat,lon in [('W07/08','46 50 21','14 59 30'),('Klem_1','46 56 16','14 59 18'),('WB01/02','46 44 41','15 02 12')]:
    def deg(a):return sum(int(z)/60**i for i,z in enumerate(a.split()))
    candidates.append(dict(key=k+'-'+label.split('/')[0],med=k,oid='',name=label,lon=lon,lat=lat,gap=distance(x,y,deg(lon),deg(lat)),site='',url=urls()['kor.pdf']+'#page=4'))
  else:
   dist=sorted((distance(x,y,float(t['longitude']),float(t['latitude'])),oid)for oid,t in n.items())
   gap,oid=dist[0];first=n[oid]['name']
   alternatives={'49342':['40775','40774'],'2471':['8173'],'14152':['8151'],'49352':['8170']}
   for h,z in dist:
    t=n[z]
    if z!=oid and t['oid']not in alternatives.get(k,[]):continue
    z=t['oid'];file='no'+z+'.html'
    doc=html.fromstring((d/file).read_bytes())
    body=clean(' '.join(doc.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]')))
    u,w=re.search(r'Grader øst ([0-9.]+) Grader nord ([0-9.]+)',body).groups()
    assert t['name']in body and distance(float(u),float(w),float(t['longitude']),float(t['latitude']))<=0.1,(z,body[:90],u,w)
    candidates.append(dict(key=k+'-'+z,med=k,oid=z,name=t['name'],lon=u,lat=w,gap=h,site=t['site'],url=urls()[file]))
  rows.append(dict(key=k,short=short,windows=r['areas'],record=r['name'],row=r['row'],minerals=r['n'],lon=x,lat=y,reference=first,gap=gap,number=num or '',page=page or '',table_page=(92 if num<78 else 93)if num else '',marks=marks,note=note))
 save('records',rows);save('positions',candidates)
 print(len(candidates),[(t['name'],t['gap'])for t in candidates])
def permits():
 import lode
 _,features,_,native=lode.operations()
 by_id={r['key']:r for r in table('Lode-features')}
 rows=[];refs=[]
 ledger={t['key']:t for t in table('Lode-sites')}
 for t in features:
  assert t['geometry_sha']==by_id[t['key']]['geometry_sha']
  refs.append((t['key'],t['site'],str(t['layer']),native[t['key']]))
 _,polys=lode.mto()
 for r in polys:
  g=r['g'];refs.append(('MTO-'+str(r['fid']),lode.mref(r['fid']),'MTO',g if g.is_valid else sh.make_valid(g)))
 tree=sh.STRtree([r[-1]for r in refs])
 for t in read('sites'):
  if t['province']!='Ontario':continue
  x,y=float(t['lon']),float(t['lat']);pt=sh.Point(x,y)
  candidates=tree.query(pt,predicate='intersects')
  for i in sorted(candidates):
   key,site,layer,g=refs[i]
   q=ledger[site]
   rows.append(dict(mine=t['key'],authority=site,feature=key,layer=layer,name=q['name'],kind=q['kind'],status=q['status'],inside=int(pt.within(g)),edge_m=round(lode.flat(pt).distance(lode.flat(g).boundary),1)))
 assert len(rows)==len({r['mine']for r in rows})==6 and all(t['inside']for t in rows)
 assert Counter(t['layer']for t in rows)=={'17':5,'16':1}
 save('permits',rows)

def sequence():
 rows=[]
 for mineral,i,early,mid,late,test in [
  ('Euxenite group','1','Before · probable identification','First in the list','Always before','Only the euxenite mineral is described inside thortveitite in 1911. Check its species.'),
  ('Monazite','3','After','Listed before','Small grains older, larger masses partly younger','Section both size classes. Look for grains cut by, enclosed in or replacing thortveitite.'),
  ('Xenotime and alvite','4','After · historical series','Alvite listed before','Small grains older, larger masses partly younger','Original names group minerals differently. Reidentify the grains before comparing.'),
  ('Ilmenorutile','6','After','Listed before','Small grains older, larger masses partly younger','Keep the original mineral term. It is not an ilmenite observation.'),
  ('Beryl','5','After','Listed after','Generally after','Find the actual beryl contact before extending the sequence across workings.'),
  ('Magnetite','7','After','Listed after','After','Check for multiple generations in the contact zone.'),
  ('Biotite and muscovite','8','After · same numbered step','Listed after','After','There is no fixed order between the two micas in the numbered step.'),
  ('Feldspars and quartz','9–11','After · partial co-growth','Partial co-growth stated','After','Graphic texture permits overlap. Do not convert steps 9–11 to a strict chain.')]:
  rows.append(dict(key='Kni'+i.split('–')[0],phase=mineral,contact='Thortveitite',rank=i,early=early,mid=mid,late=late,test=test))
 save('sequence',rows)
def sources():
 tags={'MinCan v4':'can4.json can4api.json pr.zip can.html',
 'Statistics Canada · provincial screen':' '.join('ca'+i+'.json'for i in prov),
 'Historical Canadian Mines Hub · comparison only':'sk.json skd.json map.json mapd.json hci.json hsrv.json hc.json hcids.json '+' '.join('mine'+str(i)+'.json'for i in range(8)),
 '한국광해광업공단 · closed mines and annual class totals':'kr.html eng.html kclass.html kfile.json kcls.json kr.csv kcls.csv',
 'Malta · INSPIRE · internal comparison only':'mtmeta.json hale.xml halemeta.xml mtmine.xml mtocc.xml',
 'NGU · industrial mineral fact sheets':' '.join('no'+r['oid']+'.html'for r in read('positions')if r['oid']),
 'Krenn, Husar & Mikulics 2021 · doi:10.3390/min11060638':'kor.pdf kor.html',
 'Schetelig 1911 · pp. 721–726':'central.json cent.pdf cent.txt',
 'Schetelig 1922 · pp. 233–244':'knip3.pdf',
 'Göttingen type catalogue · GZG.MIN.8.3.1.4':'goet.html'}
 paths=urls()
 files=[];pagehash=[]
 for scope,names in tags.items():
  for key in names.split():
   b=(d/key).read_bytes()
   if key.startswith('cent.'):
    m=next(f for f in load('central')['files']if f['name'].endswith('_djvu.txt'if key.endswith('txt')else '.pdf'))
    assert hashlib.md5(b).hexdigest()==m['md5']
   files.append(dict(file='lode112/'+key,url=paths[key],bytes=len(b),sha256=sha(b),scope=scope))
 old=next(t for t in table('Lode-sources')if t['file']=='lode111/ivel.pdf')
 assert sha(Path(old['file']).read_bytes())==old['sha256']
 files.append(old)
 import subprocess
 for key,ns in [('cent',range(745,751)),('knip3',[1,2,6,12,14]),('ivel',[23,24,27,29,32,33,36,62,67,68,69,92,93,99]),('kor',range(1,23))]:
  path=Path('lode111/ivel.pdf')if key=='ivel'else d/(key+'.pdf')
  start,end=min(ns),max(ns)
  text=subprocess.check_output(['pdftotext','-layout','-f',str(start),'-l',str(end),path,'-'],stderr=subprocess.DEVNULL).decode('utf8').split('\f')
  for i in ns:
   t=text[i-start]
   pagehash.append(dict(file=path.name,page=i,characters=len(t),sha256=sha(t.encode())))
 save('sources',files);save('pages',pagehash)
 print('Sources',len(files),len(pagehash))
counts={"windows":54,"records":9,"sequence":8,"fluids":10,"ranges":14,"growth":10,"sites":947,"korea":5147,"malta":86}
linked=dict(positions=16,chemistry=7,removals=995,periods=1088,names=350,editions=674,totals=15,permits=6)
def build(original=False):
 if original:
  canada();korea();malta();med();sources();chemistry();permits()
 stages();comparisons();windows();sequence()
 files={Path(t['file']).name:t for t in read('sources')}
 assert len(files)==65 and len(read('pages'))==47
 assert files['knip3.pdf']['sha256']==next(t['sha256']for t in table('Knipan-sources')if t['file'].endswith('/sc2.pdf'))
 assert len(read('cells'))==110
 assert len(placed())==906 and len({(r['lon'],r['lat'])for r in placed()})==892
 assert sum(t['terms']=='5'for t in read('windows'))==11
 assert sum(bool(t['lost'])for t in read('removals'))==5
 assert len({t['code']for t in read('removals')if t['lost']})==4
 assert sum(t['test']=='candidate'for t in read('malta'))==54
 assert sum(bool(r['same'])for r in read('korea'))==54
 assert sum(t['overlap']=='overlap'and t['a']=='S'for t in read('ranges'))==8
 payload=dict(urls={name:t['url'] for name,t in files.items()}|{'doi':doi})
 for k,n in (counts|linked).items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k in counts:assert len({t['key']for t in rows})==n
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Facet.json',b)
 print('Facet',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Facet*')if p.suffix in ('.csv','.json')}==manifest['facet_audits']
 from study_pack import verify_register
 verify_register(root,'Facet')
 assert {k for k in rows if k.startswith('MCN-')}=={t['site']for t in placed()}
 for t in placed():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country']and r[4],(k,r[3:5])
  assert data['regional'][k]['source']=='MCN'and data['regional'][k]['primary']==t['products']
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

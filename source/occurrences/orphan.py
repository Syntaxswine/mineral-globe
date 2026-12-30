"""Federal Canadian orphaned/abandoned site inventory, independent map and deposit checks."""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
import csv,io,json,sys,hashlib,subprocess,math,re
from urllib.parse import quote_plus
from yukon import table,blob,sha
root=Path('../..')
d=Path('drill89')
def read(name):return table('OAM-'+name)
def save(name,rows):
 buf=io.StringIO(newline='')
 c=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
 c.writeheader();c.writerows(rows)
 blob(root/('Vugg-OAM-'+name+'.csv'),buf.getvalue().encode('utf-8-sig'))
def raw(k):
 with (d/(k+'.csv')).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def layout(k):
 return subprocess.check_output(['pdftotext','-layout',str(d/(k+'.pdf')),'-'],stderr=subprocess.DEVNULL).decode('utf8').split('\f')
def legend(dd,bc):
 c={};b={};rev={}
 for p,right in [(9,54),(10,21),(11,25),(12,22)]:
  for r in dd[p-1].splitlines():
   if not re.match(r'^\s*[A-Z]{2}\s{2,}',r):continue
   k,label=r[:right].strip().split(maxsplit=1)
   c[k]=(p,label)
 for p in range(127,131):
  for l in bc[p-1].splitlines():
   m=re.fullmatch(r'(.+?)\s{3,}([A-Z*]{2})\s+([A-Z*]{2})\s+(.+?)\s*',l)
   if not m:continue
   v,k,q,w=m.groups()
   b[k]=(p,v.strip());rev[q]=w.strip()
 return c,b,rev
def clean(v):return ''if v.strip()in ('NUL','NULL')else v.strip()

files='noami.json licence.html en.csv fr.csv dct.pdf en.json fr.json enGeo.json frGeo.json enID.json enEnd.json frEnd.json pr2.zip bc.pdf a2314.html a2401.html a2402.html'.split()
def urls():
 if (d/'urls.json').exists():return get('urls')
 return {Path(t['file']).name:t['url']for t in read('sources')}
regions={'BC':'British Columbia','NU':'Nunavut','ON':'Ontario','QC':'Québec','NS':'Nova Scotia','SK':'Saskatchewan','YT':'Yukon','NL':'Newfoundland and Labrador'}
ak={'A2314':'Past Producer','A2401':'Developed Prospect','A2402':'Past Producer'}
def published():
 import numpy as np,pyogrio,shapely as sh,pyproj
 from lxml import html
 meta=get('noami')['result']
 assert meta['license_id']=='ca-ogl-lgo'
 u=urls()
 assert {u[k]for k in ('en.csv','fr.csv','dct.pdf')}<={v['url']for v in meta['resources']}
 c,b,rev=legend(layout('dct'),layout('bc'))
 assert len(c)==91 and len(b)==162 and {k:x for k,(p,x)in b.items()}==rev
 assert all(b[k][1]==c[k][1]for k in c.keys()&b.keys())
 a,f=raw('en'),raw('fr')
 assert len(a)==len(f)==len(set(t['OID']for t in a))==8771
 # Canadian 2021 census digital boundaries include adjacent waters.
 hdr,_,wk,cols=pyogrio.raw.read(d/'pr2.zip')
 assert hdr['crs']=='EPSG:3347'and hdr['fields'][0]=='PRUID'
 provinces=sh.from_wkb(wk)
 sh.prepare(provinces)
 tr=pyproj.Transformer.from_crs(4326,3347,always_xy=True)
 ids={'BC':'59','SK':'47','ON':'35','NS':'12','QC':'24','NU':'62','YT':'60','NL':'10'}
 zones={v:provinces[list(cols[0]).index(i)]for v,i in ids.items()}
 ref=pyproj.Transformer.from_crs(4326,3978,always_xy=True)
 pages=[]
 for key in ['en','fr']:
  service=get(key+'Geo')
  assert service['spatialReference']['wkid']==3978
  pages.append(service['features'])
  assert len(pages[-1])==8771
  assert sorted(get(key+'End')['objectIds'])==list(range(1,8772))
 assert sorted(get('enID')['objectIds'])==list(range(1,8772))
 out=[];glossary={};holds=Counter();borders=[];links=[]
 for i,(r,s,ma,mb)in enumerate(zip(a,f,*pages,strict=True),1):
  key=r['OID'];region=r['Jurisdiction'];lon=float(r['Long_DD']);lat=float(r['Lat_DD'])
  assert key.isalnum() and [clean(r[t]) for t in list(r)[:5]]==[clean(s[t]) for t in list(s)[:5]]
  assert [clean(r[t]) for t in list(r)[7:10]]==[clean(s[t])for t in list(s)[7:10]]
  p=sh.Point(*tr.transform(lon,lat))
  xy=ref.transform(lon,lat);deltas=[]
  for src,m,fr in ((r,ma,False),(s,mb,True)):
   h=m['attributes']
   assert h['OBJECTID']==i
   assert list(h.values())[1]==('' if fr else key)
   assert [float(np.float32(q)) for q in [lat,lon]]==[h['Lat_DD'],h['Long_DD']]
   assert list(h.values())[4:12]==list(src.values())[3:11],(i,h,src)
   deltas.append(math.dist(xy,(m['geometry']['x'],m['geometry']['y'])))
  assert max(deltas)<.001
  distance=zones[region].distance(p)
  assert bool(distance)==(key in ak)
  status=clean(r['Status']);kind=clean(r['Mine_Type'])
  oname=clean(r['Name'])
  jid=clean(r['Juris_ID'])
  name=oname
  why='Federal inventory reference. Site boundaries, production and present status are unverified.'
  reason=''
  if status in ('Deposit','Dev Prosp','Advanced Exploration')or kind in ('Showing','Occurrence'):
   reason=status if kind not in ('Showing','Occurrence')else kind
   why='Hold for evidence of a working. The inventory label alone does not establish extraction.'
  if key in ak:
   filename=key.lower()+'.html'
   doc=html.fromstring((d/filename).read_bytes())
   text=' '.join(' '.join(doc.xpath('//body//text()[not(parent::script)]')).split())
   assert name in text and 'Mining Division Alaska, USA' in text and 'Status '+ak[key]in text
   assert quote_plus(jid) in u[filename]
   if key=='A2401':assert 'Titan adit' in text
   why='Canadian inventory, BC key. MINFILE places this site in Alaska, USA. '+('Developed prospect with a documented adit. No production inferred.' if key=='A2401'else 'Past producer in MINFILE.')
   borders.append(dict(key=key,number=jid,name=name,classification=ak[key],distance_m=round(distance,2),
           longitude=lon,latitude=lat,locator='Mining Division, Status and Inventory',file='drill89/'+filename,url=u[filename]))
  code=clean(r['Commodity_Code'])
  full=clean(r['Commodity_Full_Name'])
  labels=[full]if full else []
  unknown=[]
  for token in code.split(',')if code else []:
   z=token.strip().upper()
   if not z:continue
   if z in c:
    page,label=c[z];src='dct.pdf'
   elif z in b and region=='BC':
    page,label=b[z];src='bc.pdf'
   else:
    label=src=page=''
    unknown.append(z)
   if label:labels.append(label)
   if (region,z)not in glossary:
    glossary[region,z]=dict(jurisdiction=region,code=z,label=label,file='drill89/'+src if src else '',page=page,rows=0)
   glossary[region,z]['rows']+=1
  site='' if reason else 'OAM-'+key
  url=u[key.lower()+'.html']if key in ak else u['en.json'].split('?')[0]+'/query?where=Unique_Identifier%3D%27'+key+'%27&outFields=*&f=pjson'
  row=dict(oid=key,site=site,row=i,source_region=region,number=jid,name=oname,fr_name=clean(s['Nom']),status=status,kind=kind,
   raw_codes=code,raw_name=full,material=', '.join(labels),unknown=' '.join(unknown),tonnes=clean(r['Mined_Quantity']),
   last_year=clean(r['Last_Year']),updated=clean(r['Last_Updated']),longitude=r['Long_DD'],latitude=r['Lat_DD'],
   boundary_m=round(distance,2),geometry_error_mm=round(max(deltas)*1000,4),hold=reason,basis=why,url=url,reference=clean(r['URL']))
  out.append(row)
  if reason:holds[reason]+=1
 save('borders',borders)
 save('codes',list(glossary.values()))
 save('records',out)
 print('OAM',len(out),holds,len(borders),'mapped',sum(bool(t['site']) for t in out),
       'no commodity',sum(not t['material']and bool(t['site'])for t in out))
 assert len(borders)==3 and sum(holds.values())==121
 assert len([t for t in out if t['site']])==8650
def register(put,links):
 u=urls()
 links.update({'drill89/'+name:u[name]for name in files})
 for t in read('records'):
  site=t['site']
  if not site:continue
  primary,_,secondary=t['material'].partition(', ')
  ak_site=t['oid']in ak
  raw_name=t['raw_codes']or t['raw_name']
  put(site,'OAM',float(t['longitude']),float(t['latitude']),'United States'if ak_site else 'Canada',
      'Alaska' if ak_site else regions[t['source_region']],t['name'],t['status']or 'Status unreported',primary,secondary,
      t['kind']or 'Federal inventory',t['url'],raw_name,position=t['basis'],file='drill89/en.csv',
      locator='NRCan · OID '+t['oid']+' · row '+t['row']+' · '+t['source_region']+' '+t['number'])

def distance(x,y,g):
 return g.inv(float(x['longitude']),float(x['latitude']),float(y['longitude']),float(y['latitude']))[2]
def neighbours(a,g,lon='longitude',lat='latitude'):
 import numpy as np
 x,y=[np.array([float(r[k])for r in a])for k in (lon,lat)]
 def near(t):
  dd=g.inv(np.full(len(a),float(t['longitude'])),np.full(len(a),float(t['latitude'])),x,y)[2]
  dist=min(dd)
  return round(dist,3),[a[j]for j in np.where(dd<=dist+.001)[0]],*[int((dd<=r).sum())for r in (25,100,500,1000,5000)]
 return near
def reconcile():
 import pyproj
 g=pyproj.Geod(ellps='WGS84')
 known=read('records')
 yt=[v for v in known if v['source_region']=='YT']
 keys=Counter(t['number']for t in yt)
 assert len(keys)==137
 places=table('Yukon-deposits')
 deposits={t['number']:t for t in places}
 assert len(deposits)==len(places)
 decisions={t['number']:t for t in table('Yukon-producers')}
 comp=[]
 for t in yt:
  k=t['number'];q=deposits[k];p=decisions.get(k,{})
  comp.append(dict(oid=t['oid'],number=k,listed=keys[k],name=t['name'],label=t['status'],deposit=q['key'],
    survey_name=q['name'],other=q['alias'],survey_status=q['status'],survey_commodity=q['commodity'],
    distance_m=round(distance(t,q,g),3),producer=p.get('site',''),isotope_rows=p.get('evidence_ids',''),url=q['url']))
 save('yukon',comp)
 print('Yukon',len(comp),len(set(t['number'] for t in comp if t['label']!='Deposit')),sum(t['distance_m']>1000 for t in comp),max(t['distance_m'] for t in comp))
 ns=[]
 for key,layer,field in [('opening','Nova-openings','S_Location'),('producer','Nova-Scotia','Name')]:
  a=table(layer)
  near=neighbours(a,g,'Lon_WM84dd','Lat_WM84dd')
  for t in known:
   if t['source_region']!='NS':continue
   m,h,i,j,k,_,_=near(t)
   ns.append(dict(oid=t['oid'],name=t['name'],comparison=key,distance_m=m,
      ids=' '.join(r['site_id']for r in h),features=' '.join(r['feature']for r in h),nearest_names=' | '.join(dict.fromkeys(r[field]for r in h)),
      nearest_commodities=' | '.join(dict.fromkeys(r.get('Commodity',r.get('Comm_prim')) for r in h)),
      within25=i,within100=j,within500=k))
  print(key,'within 100m',sum(t['within100']>0 for t in ns if t['comparison']==key),'multiple',sum(t['within100']>1 for t in ns if t['comparison']==key))
 save('nova',ns)
 # Distances to an inventory marker only. Repeated coordinates stay tied.
 near=neighbours([r for r in known if r['site']],g)
 hits=[];seen={}
 for t in table('Overprint-records'):
  pt=t['longitude'],t['latitude']
  if pt not in seen:seen[pt]=near(t)
  m,h,i,j,k,l,z=seen[pt]
  hits.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
         distance_m=m,ids=' '.join(v['oid']for v in h),within25=i,within100=j,within500=k,within1000=l,within5000=z))
 save('nearest',hits)
def tests(read=read,save=save):
 hits=read('nearest')
 lookup={(r['candidate'],r['code'],r['row']):r for r in hits}
 assert len(lookup)==len(hits)==2851
 out=[];windows=[]
 for i,t in enumerate(table('Overprint-pairs'),1):
  k=t['candidate']
  a,b=[lookup[k,t[s+'_code'],t[s+'_row']]for s in ['listed','unlisted']]
  assert a['evidence']=='listed'and b['evidence']=='unlisted'
  common=' '.join(v for v in a['ids'].split() if v in b['ids'].split())
  out.append(dict(row=i,candidate=k,trial=t['match'],listed=a['code'],listed_row=a['row'],listed_m=a['distance_m'],listed_ids=a['ids'],
       unlisted=b['code'],unlisted_row=b['row'],unlisted_m=b['distance_m'],unlisted_ids=b['ids'],common=common))
 for t in table('Yukon-windows'):
  k=t['candidate']
  a=[v for v in hits if v['candidate']==k]
  b=[v for v in out if v['candidate']==k]
  q=min(a,key=lambda v:float(v['distance_m']))
  windows.append(dict(candidate=k,region=t['region'],mineral=t['mineral'],members=len(a),nearest_m=q['distance_m'],code=q['code'],
      name=q['name'],ids=q['ids'],within100=sum(int(v['within100'])>0 for v in a),
      within1000=sum(int(v['within1000'])>0 for v in a),within5000=sum(int(v['within5000'])>0 for v in a),
      trials=len(b),both1km=sum(max(float(v['listed_m']),float(v['unlisted_m']))<=1000 for v in b),
      shared1km=sum(bool(v['common'])and max(float(v['listed_m']),float(v['unlisted_m']))<=1000 for v in b)))
 assert len(out)==159 and len(windows)==54
 save('windows',windows);save('pairs',out)
 print('near',[(v['candidate'],v['within100'],v['within1000'],v['within5000'],v['both1km'],v['shared1km'])for v in windows if v['within5000']])

workbooks=['a1.xlsx','a2.xlsx','a3.xlsx']
sheet_names=['SI1 - Table A1 Microtherm Data','TABLE _ Raman Table_ALL DATA','FINAL']
fields=[
 'assemblage FI type size_um AqLiquid_pct TmCO2 TmICE TmCLA aq_wt bulk_wt ThCO2 Mode ThTOT density Vm P_MPa XH2O XCO2 XCH4 XN2 XNa XCl CO2_CH4 CO2_CH4N2',
 'sample type spacing density XCO2 XCH4 XN2 XH2S CO2_CH4N2',
 'filename sample saddle type FI_FIA area_um2 B Na Mg S K Ca Fe Cu Zn As Rb Sr Mo Ag Sb Cs W Au Pb Bi Mg_Na Ca_Na K_Na Sr_Na counts block']
tabs=['thermal','gas','laser']
paper='https://doi.org/10.1029/2024GC011861'
borealis='https://doi.org/10.5683/SP3/JIZXXK'
def extract():
 import openpyxl as xl
 from openpyxl.utils import get_column_letter as col
 meta=get('datK')['data']['latestVersion']
 assert meta['license']['name']=='CC0 1.0'and (meta['versionNumber'],meta['versionMinorNumber'])==(1,1)
 assert get('regK')['data']['id']==borealis.split('org/')[1].lower()
 data={t['dataFile']['id']:t['dataFile']for t in meta['files']}
 hdr=[];ratios=[]
 for n,(path,tab,name,key,uid,tc)in enumerate(zip(workbooks,tabs,sheet_names,fields,[747383,747381,747382],[2,1,3]),1):
  item=data[uid];b=(d/path).read_bytes()
  assert hashlib.md5(b).hexdigest()==item['checksum']['value']and len(b)==item['originalFileSize']
  assert '/'+str(uid)+'?format=original' in urls()[path]
  orig=xl.load_workbook(d/path)[name]
  s=xl.load_workbook(d/path,data_only=True)[name]
  labels=key.split()
  for j,k in enumerate(labels,1):
   hdr.append(dict(book=path,repository_name=item['originalFileName'],file_id=uid,title=s['A1'].value,sheet=name,column=col(j),
        label=s.cell(2,j).value,unit=s.cell(3,j).value if n==3 else '',key=k))
  out=[];saddle=None
  for i,row in enumerate(s.values,1):
   if i<3:continue
   if str(row[0]).startswith('DUFFERIN SADDLE'):
    saddle=row[0][-1];continue
   if row[tc]not in ('1a','1b',2):
    assert n!=1 and (i==3 or not row[tc] and ('Average'in row[0]or 'Standard Dev.'in row[0]))
    continue
   if n==3:saddle=str(row[2])
   assert saddle in ('3','6') and not any(v!=None for v in row[len(labels):])
   entry=dict(row=i,zone=saddle)
   entry.update(zip(labels,row[:len(labels)],strict=True))
   out.append(entry)
   # Re-evaluate every derived single-row ratio from its actual operands.
   rules=[{'W':'R@/S@','X':'R@/(S@+T@)'},{'I':'E@/(F@+G@)'},{'AA':'I@/H@','AB':'L@/H@','AC':'K@/H@','AD':'R@/H@'}][n-1]
   for c in orig[i]:
    if c.data_type!='f':continue
    formula=rules[c.column_letter]
    assert c.value=='='+formula.replace('@',str(i)),(c.coordinate,c.value)
    vals=[s[z+str(i)].value for z in re.findall('[A-Z]',formula)]
    v=vals[0]/sum(vals[1:])
    assert math.isclose(v,s[c.coordinate].value,rel_tol=1e-12)
    ratios.append(dict(table='A'+str(n),cell=c.coordinate,calculation=c.value[1:],cached=s[c.coordinate].value,recomputed=v))
  save(tab,out)
 save('headers',hdr);save('ratios',ratios)
 print('recomputed',len(ratios),'worksheet ratios')
def bounds():
 from statistics import median
 a=read('laser')
 dup=Counter(t['filename']for t in a)
 assert sorted(n for n in dup.values()if n>1)==[2,2]
 assert sum(not t['S']for t in a)==26
 c=Counter('blank'if not v else 'limit'if v.startswith('<')else 'number'for t in a for v in [t[k]for k in fields[2].split()[6:26]])
 print('laser',c)
 # Assuming a nonnegative concentration below each printed limit, the
 # componentwise minimum and supremum also bound the ordinary sample median.
 # Reject comparisons with blanks. Test block composition independently.
 def eligible(t):return t['zone']=='6'and dup[t['filename']]==1
 keep=[t for t in a if eligible(t)]
 common=sorted(set.intersection(*({r['block']for r in keep if r['type']==z}for z in ('1a','2'))))
 def compare(relative):
  results=[]
  for test,subset in [('All',a),('Unique', [r for r in a if dup[r['filename']]==1]),('Saddle 6',keep)]+[('Block '+k,[r for r in keep if r['block']==k])for k in common]:
   for element in fields[2].split()[6:26]:
    if relative and element=='Na':continue
    row=dict(scope=test,element=element,column=chr(65+fields[2].split().index(element)))
    for tag,z in [('early','1a'),('late','2')]:
     rows=[t for t in subset if t['type']==z]
     values=[t[element]for t in rows if t[element]]
     low=[D('0')if v.startswith('<')else D(v)for v in values]
     high=[D(v.lstrip('<'))for v in values]
     assert all(v>=0 for v in high)
     if relative:
      bases=[D(t['Na'])for t in rows if t[element]]
      assert all(v>0 for v in bases)
      low=[v/base for v,base in zip(low,bases,strict=True)]
      high=[v/base for v,base in zip(high,bases,strict=True)]
     row.update({tag+'_rows':' '.join(t['row']for t in rows),tag+'_total':len(rows),tag+'_reported':len(values),
         tag+'_limits':sum(v.startswith('<')for v in values),
         tag+'_min':median(low)if len(values)==len(rows)else '',tag+'_max':median(high)if len(values)==len(rows)else ''})
    row['result']=('Missing'if ''in [row['early_min'],row['late_min']]else
          'Higher in 1a'if row['early_min']>row['late_max']else 'Higher in 2'if row['early_max']<row['late_min']else 'Overlap')
    results.append(row)
  return results
 results=compare(False)
 save('bounds',results)
 relative=compare(True)
 save('sodium',relative)
 for k in ['As','Sb']:
  assert {t['result']for t in relative if t['element']==k}=={'Higher in 1a'}
 assert [t['result']for t in relative if t['element']=='Ca'][:3]==['Higher in 2','Higher in 1a','Higher in 1a']
 for k in ('As','Au','Sb','Ca'):
  print(k,[t['result']for t in results if t['element']==k])
 thermal=read('thermal')
 summary=[]
 for j,typ in enumerate(('1a','1b','2')):
  for k,n in [('aq_wt',[36,52,37]),('bulk_wt',[36,52,37]),('ThTOT',[30,40,34])]:
   nums=[t for t in thermal if t['type']==typ and t[k].strip()not in ('','-')]
   a=[D(t[k])for t in nums]
   summary.append(dict(type=typ,field=k,column=chr(65+fields[0].split().index(k)),paper_n=n[j],workbook_n=len(a),
        low=min(a),high=max(a),rows=' '.join(t['row']for t in nums),locator='Table 2',url=paper))
 save('counts',summary)

def dwyer():
 import pyproj
 from lxml import html
 text=' '.join(' '.join(html.fromstring((d/'mdi.html').read_bytes()).xpath('//body//text()[not(parent::script)]')).split())
 assert all(v in text for v in ['Dwyer Fluorite Mine','UTM Zone: 17 Easting: 722003 Northing: 4993979 UTM Datum: NAD83',
       'Point Location Description: open cut','Location Method: AMIS Site Visit','old pit 2000 feet west'])
 a=layout('imr')
 assert 'Dwyer property' in a[22]and 'old pit 200 feet west' in a[23]and 'zircon' in a[13]
 tr=pyproj.Transformer.from_crs(26917,4326,always_xy=True)
 x,y=tr.transform(722003,4993979)
 sites={t['oid']:t for t in read('records')}
 g=pyproj.Geod(ellps='WGS84')
 rows=[]
 def add(k,name,longitude,latitude,source):
  azi,_,m=g.inv(x,y,longitude,latitude)
  rows.append(dict(key=k,name=name,longitude=longitude,latitude=latitude,from_cut_m=round(m,3),azimuth=round(azi,3)if m else '',
     from_200ft_m=round(g.inv(*g.fwd(x,y,270,60.96)[:2],longitude,latitude)[2],3),
     from_2000ft_m=round(g.inv(*g.fwd(x,y,270,609.6)[:2],longitude,latitude)[2],3),source=source))
 add('MDI31E01SE00152','Open cut',x,y,urls()['mdi.html'])
 for k in ['A3751','A3750']:
  r=sites[k]
  add(r['site'],r['name'],float(r['longitude']),float(r['latitude']),r['url'])
 with open('MED_export.csv',encoding='utf-8-sig',newline='')as fp:
  for i,r in enumerate(csv.DictReader(fp,delimiter='\t'),2):
   if i>31976:break
   if i not in [31963,31976]:continue
   assert r['mindat_id']==('21759' if i==31963 else '205886')
   assert ('Zircon'in r['MED_minerals_at_loc'].split(','))==(i==31963)
   lat,lon=map(float,r['gps'].split(','))
   add('MED-'+r['mindat_id'],r['LSN'],lon,lat,'MED_export.csv row '+str(i))
 print('Dwyer',[(t['key'],t['from_cut_m'])for t in rows])
 save('dwyer',rows)
def cross():
 journal=table('Bukuka-lakes')
 cells=[t for t in table('Yukon-lakes')if t['key']in ('1','2')]
 src=next(t for t in table('Yukon-sources')if t['file']=='buk88/irj.jpg')
 out=[]
 for i,(t,q)in enumerate(zip(journal,cells,strict=True),1):
  assert src['sha256']==t['sha256']and src['url']==t['image']
  assert t['sample']==q['sample']and t['printed']==q['printed']
  assert {'sum_ions':'total_ions','P_total':'P'}.get(t['field'],t['field'])==q['field']
  assert t['units']==q['unit'] or q['field']==q['unit']=='pH'
  out.append(dict(bukuka_row=i,yukon_row=i,sample=t['sample'],field=t['field'],second_label=q['field'],printed=t['printed'],
      unit=q['unit'],locator=t['locator'],image_sha256=src['sha256'],image=src['url']))
 save('repeat',out)
def catalogue():
 from lxml.html import fromstring
 out=[]
 for f,k in [('bk56.html','122104'),('bk2.html','305670')]:
  t=next(t for t in table('Namur-archive')if t['accession']==k)
  assert urls()[f]==t['source']
  tr=fromstring((d/f).read_bytes()).xpath('//tr')[int(t['locator'].split()[-1])-1]
  cells=[' '.join(q.text_content().split())for q in tr.xpath('./td')]
  assert sha(json.dumps(cells,ensure_ascii=False).encode())==t['row_sha256']
  assert tr.xpath('.//a/@href')==[t['catalogue']]
  out.append(dict(accession=k,file=f,locator=t['locator'],title=t['title'],row_sha256=t['row_sha256'],catalogue=t['catalogue'],url=t['source']))
 save('catalogue',out)
def events():
 u=urls()
 a=[
  ('Dwyer','Rock','Wilson describes replacement in the wall rock.','A highly altered host can contribute to the mineral contrast. The original zircon habit is unknown.','Lithology comments · 7 Nov 2013',u['mdi.html']),
  ('Dwyer','Texture','The cut exposes a divided vein. Weathering brings out the fluorite against calcite.','Vein geometry and differential weathering cannot date the zircon.','Guillet 1964 · pp. 15–16',u['imr.pdf']+'#page=23'),
  ('Cardiff','Interpretation','The district account suggests overlapping pegmatitic and hydrothermal stages.','Zircon appears in the regional accessory list. Neither a Dwyer grain nor the roadcut is dated here.','Guillet 1964 · p. 6',u['imr.pdf']+'#page=14'),
  ('Dufferin','Vein','Massive quartz cuts the earlier laminated veins.','The photograph establishes a local order. It gives no age for each laser analysis.','Fig. 2d',paper),
  ('Dufferin','Crystal','Inclusions lie in later quartz cutting growth zones.','All three fluid types are secondary. Their chemistry cannot establish a starting growth solution.','§4.2.1 · Fig. 4d',paper),
  ('Dufferin','Trail','Type 2 trails cut type 1a trails.','Some earlier cavities may have emptied and resealed with new fluid. This is an interpretation of the intersections.','§4.2.1 · Fig. 4e',paper),
  ('Dufferin','Interpretation','The authors propose changing fluid composition from 1a to 1b.','Keep this inferred transition separate from the observed 1a to 2 intersections. The laser table omits 1b.','Discussion · Fig. 8a–c and §4.2.3',paper),
  ('Dufferin','Sampling','Saddle 3 contributes 51 type 1a laser rows and only one type 2.','Check saddle 6 separately and remove ambiguous file labels. The table does not assign a particular ablation to a pictured trail.','A3 · FINAL!A4:AF121',borealis)]
 save('events',[dict(key=i,place=p,kind=k,evidence=e,boundary=b,locator=l,url=r)for i,(p,k,e,b,l,r)in enumerate(a,1)])

extra=['datK.json','regK.json',*workbooks,'bk56.html','bk2.html','imr.pdf','mdi.html']
def originals():
 published()
 reconcile()
 extract()
 dwyer()
 catalogue()
 u=urls();out=[]
 for f in files+extra:
  b=(d/f).read_bytes()
  out.append(dict(file='drill89/'+f,url=u[f],bytes=len(b),sha256=sha(b)))
 save('sources',out)
def build(original=False):
 if original:originals()
 tests()
 bounds()
 cross()
 events()
 counts=dict(records=8771,codes=176,borders=3,yukon=172,nova=1594,nearest=2851,pairs=159,windows=54,
           thermal=129,gas=58,laser=116,headers=65,ratios=721,bounds=160,sodium=152,counts=9,events=8,dwyer=5,
           repeat=48,catalogue=2,sources=26)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 assert [r['row']for r in read('pairs')if max(float(r['listed_m']),float(r['unlisted_m']))<=1000]==['71']
 assert [r['candidate']for r in read('windows')if int(r['within5000'])]==['L10','L14','L15']
 a=read('bounds')
 for k in ['As','Sb','Ca','Na','Sr','Cs']:
  assert {t['result']for t in a if t['element']==k}=={'Higher in 1a' if k in ['As','Sb']else 'Higher in 2'}
 assert [t['result']for t in a if t['element']=='Au'].count('Overlap')==6
 assert len({t['oid']for t in read('records')})==8771
 # Store repeated strings once in the downloadable tables. Compact view
 # uses field order + values and reconstructs links from the English OID.
 payload={}
 omit={'records':{'basis','reference','url','boundary_m'},'bounds':set(),'sodium':{'early_rows','late_rows'},'nova':{'name'},'yukon':{'name'},
       'headers':{'title'},'counts':{'url','locator'}}
 for k in counts:
  if k in ('ratios','nearest','sources','repeat'):continue
  rows=read(k)
  header=[v for v in rows[0]if v not in omit.get(k,set())]
  payload[k]=[header,[[r[v]for v in header]for r in rows]]
 u={Path(t['file']).name:t['url']for t in read('sources')}
 payload['links']={**u,'paper':paper,'borealis':borealis}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script' not in b.lower()
 blob(root/'Vugg-OAM.json',b)
 print('OAM reader bytes',len(b),'verified',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-OAM*')if p.suffix in ('.csv','.json')}==manifest['oam_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-OAM.json').read_bytes().strip())==1
 mapped={k for k in rows if k.startswith('OAM-')}
 assert mapped=={t['site']for t in read('records')if t['site']}
 for t in read('records'):
  if not t['site']:continue
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'United States'if t['oid']in ak else 'Canada']==r[2:4]
  assert t['material']==', '.join(v for v in r[4:6]if v),(t['oid'],r[4:6],t['material'])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

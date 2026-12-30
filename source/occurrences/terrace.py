"""Argentina. Compare IGN extraction objects to SEGEMAR records without conflating deposits with workings."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,sys,math,json,re,hashlib,zipfile
from yukon import table,blob,sha
root=Path('../..')
d=Path('terrace104')
def read(k):return table('Terrace-'+k)
def load(k):return json.loads((d/(k+'.json')).read_bytes())
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Terrace-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return load('urls')if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def tidy(s):return ' '.join((s or '').split())
def snap(k):
 import pyogrio,shapely as sh
 p=d/(k+'.zip')
 file=next(f for f in zipfile.ZipFile(p).namelist()if f.endswith('.shp'))
 a,ids,g,f=pyogrio.raw.read('/vsizip/'+p.resolve().as_posix()+'/'+file,return_fids=True)
 assert a['crs']=='EPSG:4326'
 return [dict(fid=int(j),geom=sh.from_wkb(x),**dict(zip(a['fields'],r)))for j,x,r in zip(ids,g,zip(*f))]
def geos(k):
 import shapely as sh
 a=snap(k)
 key='gid'if k in ('mina','cantera')else 'objectid'if k=='hot'else 'depno'
 idx={int(t[key]):t for t in a}
 data=load(k)
 assert len(idx)==len(a)==data['totalFeatures']==len(data['features'])
 for f in data['features']:
  t=f['properties'];r=idx[t[key]];g=r['geom']
  if key=='gid':
   for h,u in t.items():
    assert (tidy(u)==tidy(r[h])if h not in ('gid','ppo','fun','entidad')else u==r[h]),(h,r[h],u)
  else:
   prefix=[]
   for h,u in t.items():
    val=r[h[:10]]
    if isinstance(u,str):
     if tidy(u)!=tidy(val):
      assert tidy(u).startswith(tidy(val))and len(tidy(val))>150,(k,h,val)
      prefix.append(h)
    elif u is None:assert val is None or math.isnan(val),(k,h,val)
    else:assert val==u,(k,h,u,val)
   t['prefix']='|'.join(prefix)
  err=sh.hausdorff_distance(g,sh.geometry.shape(f['geometry']))
  assert err<(8e-5 if k=='hot'else 1e-8) and g.is_valid
  yield dict(t,geom=g,fid=r['fid'],rounding_deg=round(err,10))
def dictionary():
 import openpyxl,subprocess
 x=openpyxl.load_workbook(d/'codes.xlsx',read_only=True,data_only=True)
 pdf=[]
 for name in ('mine2','c2'):
  pages=subprocess.check_output(['pdftotext','-layout',d/(name+'.pdf'),'-'],stderr=subprocess.DEVNULL).decode().split('\f')
  pdf.append({('FUN'if i<8 else 'PPO',int(m[1])):(i,tidy(m[2]))for i,t in enumerate(pages,1)for m in re.finditer(r'o Valor (-?\d+) (.+)',t)})
 assert pdf[0]==pdf[1]
 out={}
 for name in ('FUN','PPO'):
  for i,r in enumerate(x[name].values,1):
   if i<=4 or r[1]is None:continue
   n=int(r[1]);page,label=pdf[0].get((name,n),('',''))
   out[name,n]=dict(field=name,code=n,cell='C'+str(i),label=tidy(r[2]),metadata_page=page,metadata_label=label)
 x.close()
 save('codes',out.values())
 return {k:t['label']for k,t in out.items()}
def cards():
 from lxml import html
 a=html.fromstring((d/'deposit.html').read_text(encoding='utf8'))
 for i,t in enumerate(a.xpath('//tr[td/a[starts-with(@href,"dp")]]'),1):
  code,where,ll,name,sub=[tidy(v.text_content())for v in t.xpath('td')]
  ll=ll.split()
  yield dict(number=int(code),line=i,location=where,lat=ll[0]if len(ll)==2 else '',lon=ll[1]if len(ll)==2 else '',names=name,products=sub)
# Keep map-label products distinct from codes and deposit commodities.
words=dict(zip('Cal|Arcilla|Carbón|Canto Rodado|Cobre|Granito|Hierro|Plomo|Mármol|Petróleo|Roca|Sal|Plata|Cinc|Calcita|Mineral de oro'.split('|'),'Lime|Clay|Coal|Rounded gravel|Copper|Granite|Iron|Lead|Marble|Petroleum|Rock|Salt|Silver|Zinc|Calcite|Gold ore'.split('|')))
words.update(dict(zip('Áridos|Arcilla|Arena|Arena Volcánica|Arsénico|Asfaltita|Azufre|Bario|Baritina|Basalto|Bentonita|Bismuto|Borato|Bórax|Calcáreo|Caliza|Calizas|Caolín|Celestina|Cromo|Cuarzo Aurífero|Diatomita|Dolomita|Estaño|Estroncio|Granulado Volcánico|Limo Arcilloso|Litio|Manganeso|Molibdeno|Oro|Oro Diseminado|Perlita|Piedra|Piedra Caliza|Piedra Laja|Piedra de Afilar|Piedra de Construcción|Pirofilita|Puzolana|Ripio|Sal de Roca|Talio|Toba|Travertino|Uranio|Wolframio|Yeso|Zinc|Áridos Calcáreos|Ónix'.split('|'),'Aggregates|Clay|Sand|Volcanic sand|Arsenic|Asphaltite|Sulfur|Barium|Barite|Basalt|Bentonite|Bismuth|Borate|Borax|Calcareous material|Limestone|Limestone|Kaolin|Celestine|Chromium|Gold-bearing quartz|Diatomite|Dolomite|Tin|Strontium|Volcanic granules|Clayey silt|Lithium|Manganese|Molybdenum|Gold|Disseminated gold|Perlite|Stone|Limestone|Flagstone|Whetstone|Building stone|Pyrophyllite|Pozzolan|Gravel|Rock salt|Thallium|Tuff|Travertine|Uranium|Tungsten|Gypsum|Zinc|Calcareous aggregates|Onyx'.split('|'))))
extra={'Ag':'Silver','Au':'Gold','Ba':'Barium','Cu':'Copper','Fe':'Iron','In':'Indium','Li':'Lithium','Pb':'Lead','Sb':'Antimony','V':'Vanadium','Zn':'Zinc','Tosca':'Tosca','Piedra granític':'Granitic stone','Suelo seleccion':'Selected soil','Broza':'Broza','Arena silícea':'Silica sand','Grava':'Gravel','Filita':'Phyllite','Talco':'Talc','Dioptasa':'Dioptase','Anfibolita':'Amphibolite','Gneis':'Gneiss','Coquinas':'Coquina','Tonalita':'Tonalite'}
def products(q,deposit=False):
 out=[]
 for s in q:
  for z in re.split(r',|-| y |\||;',s):
   v=tidy(z)
   if v in ('Abandonado','Abandonada','Sur','Este','Oeste','Norte','Rafaelita','Zitro',''):continue
   l=words.get(v,extra.get(v))
   if not l and deposit:
    l=next((w for k,w in {**words,**extra}.items()if k.casefold()==v.casefold()),None)
   assert l,v
   if l not in out:out.append(l)
 return out
# Published report text, pp. 8–109. A link under each row repeats its deposit number.
def paper():
 import subprocess
 pages=subprocess.check_output(['pdftotext','-layout',d/'sig25.pdf','-'],stderr=subprocess.DEVNULL).decode().split('\f')
 rows={};links={}
 for i,p in enumerate(pages[7:],8):
  for j,l in enumerate(p.splitlines(),1):
   m=re.match(r'^\s*(\d+)\s+(-?\d+[.,]\d+)\s+(-?\d+[.,]\d+)(.*)',l)
   if m:
    n=int(m[1]);assert n not in rows
    rows[n]=dict(number=n,x=float(m[2].replace(',','.')),y=float(m[3].replace(',','.')),page=i,line=j)
   for k in re.findall(r'dp(\d+)\.html',l):links[int(k)]=(i,j)
 assert rows.keys()==links.keys()and len(rows)==3404
 for k,r in rows.items():
  i,j=links[k];assert i==r['page']and abs(j-r['line'])<6
  r['link_line']=j
 return rows
# A mine-level match to the official deposit reference. Two product IDs for Casposo.
picks={5:(92460,11267),9:(93067,11268),35:(145348,339),38:(145354,11037),42:(145287,11336),86:(145287,11336),87:(93127,13),36:(0,602),37:(0,587),39:(0,3084),43:(0,11243),46:(0,559),88:(0,24520),90:(0,3401)}
PLACE={'ARG%04d'%n:'AIM-'+str(i)if i else 'SGA-'+str(k)for n,(i,k)in picks.items()}
def survey():
 import pyproj,yearbook,shapely as sh
 codes=dictionary();geo=pyproj.Geod(ellps='WGS84')
 g={};out=[];seen={};edges=[]
 index={r['number']:r for r in cards()};pdf=paper()
 def attach(pre,k,t,r):
  shape=t['geom'];p=shape.representative_point();x,y=p.coords[0]
  ref=pre+'-'+str(k)
  dup=seen.setdefault((round(x,7),round(y,7)),ref)
  duplicate=''if dup==ref else dup
  if duplicate and not r['hold']:r['hold']='Repeated position'
  r.update(ref=ref,fid=t['fid'],lon=round(x,9),lat=round(y,9),duplicate=duplicate,inside='',world='',site='')
  g[ref]=shape;out.append(r)
 for k,pre in [('cantera','AIQ'),('mina','AIM')]:
  for t in geos(k):
   n=t['gid'];name=tidy(t['fna']);kind=tidy(t['gna'])
   pa=[tidy(v)for v in re.findall(r'\(([^()]*)\)',name)]
   terms=products(pa)
   code=codes.get(('PPO',t['ppo']),'')
   c=products([code],True)if t['ppo']>0 else []
   hold=''
   if t['ppo']==83:hold='Petroleum'
   elif t['fun']==-2 or t['ppo']==-2:hold='Undocumented code'
   elif kind in ('Cementera','Calera','Campamento','Minera','Compañía Minera','Yacimiento','Salar','Salinas')or re.search(r'(?i)^(Calera|Cementera|Compa[nñ][ií]a Minera|Campamento|Yacimiento|Minera )',name):hold='Ambiguous feature type'
   size=round(abs(geo.geometry_area_perimeter(sh.orient_polygons(t['geom']))[0]))if pre=='AIQ'else ''
   r=dict(source=pre,id=n,name=name,kind=kind,short=tidy(t['nam']),sag=tidy(t['sag']),origin=tidy(t['fdc']),fun=t['fun'],status=codes.get(('FUN',t['fun']),''),ppo=t['ppo'],code_product=code,word_product='|'.join(terms),area_m2=size,material='|'.join(terms or c),hold=hold)
   attach(pre,n,t,r)
 polygons=[v for v in out if v['source']=='AIQ']
 tree=sh.STRtree([g[t['ref']]for t in polygons])
 # No automatic transfer of a commodity between surveys, even within a polygon.
 for k in ('ind','met'):
  for t in geos(k):
   n=t['depno'];name=tidy(t['nombre'])
   if not re.match(r'(?i)^(Mina|Arenera|Cantera) ',name)and n not in {y for x,y in picks.values()if not x}:continue
   hold=''
   p=t['geom'];pt=pdf.get(n)
   if not pt or geo.inv(p.x,p.y,pt['x'],pt['y'])[2]>20:hold='No close report point'
   elif t['tamaño']=='ocurrencia':hold='Occurrence'
   r=dict(source='SGA',id=n,name=name,kind='Industrial'if k=='ind'else 'Metal',short='',sag='SEGEMAR',origin='Deposit name'if re.match(r'(?i)^(Mina|Arenera|Cantera) ',name)else 'Yearbook match',fun='',status='',ppo='',code_product='',word_product=tidy(t['commodity']),area_m2='',material='|'.join(products([t['commodity']],True)),hold=hold)
   attach('SGA',n,t,r)
 for t in out:
  if t['source']=='AIQ':continue
  inside=sorted(polygons[i]['ref']for i in tree.query(g[t['ref']],predicate='covered_by'))
  t['inside']='|'.join(inside)
  if inside and not t['hold']:t['hold']='Inside quarry outline'
 world=table('country-coverage')
 _,changes,_=yearbook.spatial([[r['lon'],r['lat'],r['name'],'Argentina','','','',r['ref']]for r in out],world)
 for t in out:
  t['world']=changes.get(t['ref'],'AR')
  if not t['hold']and t['world']!='AR':t['hold']='Review boundary'
  if not t['hold']:t['site']=t['ref']
 print('Sites',Counter((t['source'],bool(t['site']))for t in out))
 print('Skip',Counter(t['hold']for t in out))
 print('Unknown',sum(bool(t['site'])and not t['material']for t in out))
 print('Yearbook',[(t['ref'],t['hold'])for t in out if t['ref']in PLACE.values()and t['hold']])
 assert set(PLACE.values())<={t['site']for t in out}
 save('sites',out)
def mapped():return [t for t in read('sites')if t['site']]
def register(put,links):
 u=urls()
 for k in 'mina.json cantera.json met.json ind.json codes.xlsx terms.html sigam.html sig25.pdf arg24.pdf'.split():links['terrace104/'+k]=u[k]
 for t in mapped():
  k=t['source'];fields=t['material'].split('|')
  file={'AIM':'mina','AIQ':'cantera','SGA':'met'if t['kind']=='Metal'else 'ind'}[k]
  link=u['capas.html']if k!='SGA'else u['sig.html']
  precision={'AIM':'IGN point','AIQ':'Point on IGN quarry polygon','SGA':'SEGEMAR deposit reference · 1:250,000'}[k]
  title=t['name'] or {'AIM':'Extraction point','AIQ':'Quarry outline','SGA':'Deposit'}[k]+' '+t['id']
  status={'2':'Abandoned in inventory','6':'Active in inventory'}.get(t['fun'],'Mapped reference')
  put(t['site'],k,float(t['lon']),float(t['lat']),'Argentina','',title,status,fields[0],', '.join(fields[1:]),'Quarry'if k=='AIQ'else 'Extraction reference',link,', '.join(fields),position=precision,file='terrace104/'+file+'.json',locator=('SEGEMAR DEPNO 'if k=='SGA'else 'IGN GID ')+t['id'],dated='Retrieved 2026-12-30 · status date unknown')

def pdftext(k):
 import subprocess
 return subprocess.check_output(['pdftotext','-layout',d/(k+'.pdf'),'-'],stderr=subprocess.DEVNULL).decode().split('\f')
def detail(n):
 from lxml import html
 a=html.fromstring((d/f'dp{n}.html').read_text(encoding='utf8'))
 t=a.xpath('//tr[td]')
 key,where,ll,name,sub=[tidy(v.text_content())for v in t[1].xpath('td')]
 assert int(key)==n
 lat,lon=ll.split()
 return dict(card_lat=lat,card_lon=lon,card_place=where,card_name=name,card_product=sub,card_date=tidy(t[3].text_content()).split()[-1])
check_ids=sorted({n for i,n in picks.values()}|{316,25829,26196,26129,26259,5233,11261,26215,291,11214,585,11179,39,26141,24521,24371})
def meters(x,y,u,v):
 import pyproj
 if not hasattr(meters,'g'):meters.g=pyproj.Geod(ellps='WGS84')
 if not all((x,y,u,v))or not all(map(float,(x,y,u,v))):return ''
 return round(meters.g.inv(float(x),float(y),float(u),float(v))[2],2)
def card_ids():
 return sorted(set(check_ids)|{int(r['number'])for r in read('deposits')if r['result']=='Report differs'})
def catalogue():
 a=paper();index={r['number']:r for r in cards()}
 by={t['depno']:(k,t)for k in ('met','ind')for t in geos(k)}
 assert (len(index),len(by))==(3523,3544)
 out=[];sites={int(t['id']):t['ref']for t in read('sites')if t['source']=='SGA'}
 for i,n in picks.values():sites[n]='AIM-'+str(i)if i else 'SGA-'+str(n)
 for n in sorted(by.keys()|index.keys()|a.keys()):
  k,t=by.get(n,('',{}));p=a.get(n,{});v=index.get(n,{})
  need=n in check_ids or (t and p and meters(*t['geom'].coords[0],p['x'],p['y'])>20)
  f=detail(n)if need else {h:''for h in ('card_lat','card_lon','card_place','card_name','card_product','card_date')}
  x,y=[round(z,8)for z in t['geom'].coords[0]]if t else ('','')
  q=lambda k:tidy(t.get(k))
  u,w=p.get('x',''),p.get('y','')
  ix,iy=v.get('lon',''),v.get('lat','')
  a1=meters(x,y,u,w);a2=meters(x,y,ix,iy);a3=meters(x,y,f['card_lon'],f['card_lat'])
  state='No WFS'if not k else 'Zero coordinate'if not x or not y else 'No report'if a1==''else 'Report differs'if a1>20 else 'Index zero'if a2==''and ix else 'Index missing'if a2==''else 'Index differs'if a2>20 else 'Within 20 m'
  out.append(dict(number=n,name=q('nombre')or v.get('names',''),series=k,fid=t.get('fid',''),lon=x,lat=y,commodity=q('commodity'),size=q('tamaño'),district=q('distrito_minero'),model=q('modelo'),style=q('estilo_min'),association=q('asoc_min'),alteration=q('alt_hidrotermal'),host=q('lito_caja'),age_from=q('edad_inf_min'),age_to=q('edad_sup_min'),shp_prefix=t.get('prefix',''),page=p.get('page',''),line=p.get('line',''),href_line=p.get('link_line',''),pdf_lon=u,pdf_lat=w,index_row=v.get('line',''),index_name=v.get('names',''),place=v.get('location',''),index_products=v.get('products',''),index_lon=ix,index_lat=iy,**f,report_m=a1,index_m=a2,card_m=a3,result=state,ref=sites.get(n,'')))
 print('Catalog',len(out),Counter(r['result']for r in out))
 print('Offsets',[(k,len(s),sum(z>20 for z in s),sum(z>1000 for z in s),sum(z>100000 for z in s),max(s))for k in ('report_m','index_m','card_m')for s in [[t[k]for t in out if t[k]!='']]])
 print('Details',len([r for r in out if r['card_name']]))
 print('Geo',[(k,sum(bool(t[k])for t in out))for k in ('association','alteration','shp_prefix')])
 save('deposits',out)
# Partial charge balance. Reported zeros retained. No zero fill and no conversion of trace data.
weights={'na':22.9898,'k':39.0983,'ca':40.078/2,'mg':24.305/2,'cl':35.45,'so4':96.06/2,'hco3':61.0168,'co3':60.0089/2}
def balance(t):
 h={k:float(t[k+'_mgl'])/v for k,v in weights.items()if t[k+'_mgl']not in (None,'')}
 p='';a='';b='';c=''
 if len(h.keys()-{'co3'})==7 and min(h.values())>=0:
  p=sum(h[k]for k in ('na','k','ca','mg'));a=sum(h[k]for k in ('cl','so4','hco3'))
  if p+a>0:
   b=round(100*(p-a)/(p+a),6)
   if 'co3'in h:c=round(100*(p-a-h['co3'])/(p+a+h['co3']),6)
  p,a=round(p,6),round(a,6)
 return dict(cations_meq_L=p,anions_meq_L=a,residual_pct=b,with_carbonate_pct=c)
def waters():
 out=[]
 for t in geos('hot'):
  x,y=t.pop('geom').coords[0]
  out.append(dict(lon=round(x,10),lat=round(y,10),**t,**balance(t)))
 print('Waters',len(out),len({(r['lon'],r['lat'])for r in out}),Counter('missing'if r['residual_pct']=='' else 'within'if abs(r['residual_pct'])<=5 else 'outside'for r in out),sum(r['with_carbonate_pct']!=''for r in out))
 save('waters',out)

def annual():
 # First line, including where a ditto in the Location column carries across a page.
 mapping={11:([387,388,389,390,391,397,411,412,413,422,427,428],[17,19,20,21,23,25,50,53,55,59,61,62]),
  12:([417,430,431,419,418,415,420,416,421,425,426,429,423,424,443,444,450,451,449],[1,4,5,6,7,9,12,15,16,18,19,22,23,26,48,50,56,60,62]),
  13:([447,452,448,471,472,461,464,470,465,469,467,468,463,462,466],[1,6,8,39,40,41,44,47,50,53,55,56,58,61,62]),14:([473,474],[1,3])}
 lines={r:(i,j)for i,(rs,js)in mapping.items()for r,j in zip(rs,js,strict=True)}
 pages=pdftext('arg24')
 keys={int(t['number']):t for t in read('deposits')}
 mine={t['site']:t for t in mapped()}
 notes={
  5:'IGN has no commodity. SEGEMAR independently lists borates. Use the mine row, not the plant on p. 11 line 13.',
  9:'Place conflict. Jujuy strategy p. 39 separates extraction at Loma Blanca, Susques from transport to the Palpalá plant. Retain the mine anchor and USGS place verbatim.',
  33:'Fluorspar in Córdoba. Do not borrow the gold and silver location in Santa Cruz.',
  36:'Gold and silver, Santa Cruz. The Córdoba fluorspar namesake is unrelated.',
  38:'San Juan and Minas Argentinas. The preceding Gualcamayo row for Eris carries forward Santa Cruz.',
  41:'Inactive in print (note 1 on p. 14). Two national references, 585 and 11179. Study covers multiple veins. No choice between anchors.',
  42:'Gold record. Same operator and place as the separate silver ID ARG0086.',
  43:'Catamarca gold and silver. The SEGEMAR card also names Alto de la Blenda. Deposit scale only.',
  86:'Silver record. Same operator and place as the separate gold ID ARG0042.',
  92:'Eris LLC. Location ditto inherits Santa Cruz from p. 11. No transfer to the San Juan mine.',
  96:'Brine row gives Catamarca. Compare the downstream rows on p. 13 lines 27 and 36 in Salta. No shared pin assumed.'}
 out=[]
 for t in table('Yearbook'):
  if t['code']!='AR':continue
  fid=t['facility'];n=int(fid[-2:]);i,j=lines.pop(int(t['record']))
  s=tidy(pages[i-1].splitlines()[j-1])
  assert tidy(t['name']).split()[0]in s,(i,j,s,t['name'])
  site=PLACE.get(fid,'');distance='';depn=''
  if site:
   depn=picks[n][1];v=keys[depn];r=mine[site]
   assert v['ref']==site and v['card_name']and float(v['card_m'])<=20 and float(v['report_m'])<=20
   assert t['division'].casefold()in v['card_place'].casefold(),(v['card_place'],t['division'])
   distance=meters(r['lon'],r['lat'],v['lon'],v['lat']);assert distance<1700
  out.append(dict(record=t['record'],facility=fid,name=t['name'],commodity=t['commodity'],operator=t['operator'],place=t['place'],status=t['status'],page=i,line=j,layout_sha256=sha(s.encode()),site=site,number=depn,anchor_m=distance,note=notes.get(n,'Same name, province and product family. Mine or district reference only.'if site else 'Unplaced. No reviewed mine-level coordinate in this comparison.')))
 assert len(out)==48 and not lines
 save('annual',out)

def bodnar(d):
 return round(1.78*d-.0442*d*d+.000557*d*d*d,6)
def chemistry():
 rows=[];p=pdftext('nat')[184].splitlines()
 # Data rows by visual group on printed p.168. Do not sum sample counts across overlapping summary and detail lines.
 for j,area,vein in [(11,'Cerro Moro','Escondida'),(14,'Cerro Moro','Michelle'),(16,'Cerro Moro','Dora'),(18,'Cerro Moro','Deborah'),(20,'Cerro Moro','3 Lomas'),(22,'Cerro Moro','Moro'),(23,'Cerro Moro','Esperanza'),(25,'Cerro Moro','Nini'),(27,'Buena Esperanza','Del Dique 2'),(29,'Bajo Leonardo','Venillas'),(32,'Chispas','Stockwork'),(35,'Henriette','Venillas')]:
  assert vein.split()[0]in p[j-1]
  for l in [j]+({11:[12,13],22:[],29:[31],32:[33,34],35:[]}.get(j,[j+1])):
   s=tidy(p[l-1]);body=s.replace('Esperanza 2 ','')if l==28 else s
   if l==20:body=body.replace('3 Lomas ','')
   raw=re.sub(r'^[^\d]*','',body).replace(',','.').replace(' a ','–').replace(' y ','+').split()
   n,size,vap,th,*a=raw
   mode=tf=te=sal=rho=bar=replay=delta=''
   kind='Vapor'if 'vapor'in s else 'Range'if '-'in th else 'Freezing'
   if kind=='Range':
    mode=a[0]+(' / '+tidy(p[29]).split()[-1]if l==29 else '')
   elif kind=='Vapor':
    if l==13:tf=a[0]
   else:
    if l==33:a.insert(1,'')  # Te blank in Chispas stockwork
    tf,te,*mid,sal,rho,bar=a;mode=' '.join(mid)
    delta=round(float(sal)-bodnar(-float(tf)),6)
   if tf:replay=bodnar(-float(tf))
   rows.append(dict(line=l,area=area,vein=vein,kind=kind,n=n,size_um=size,vapor_pct=vap,Th_C=th,mode_C=mode,Tice_C=tf,Te_C=te,NaCl_eq_wt_pct=sal,density_g_cm3=rho,Pmin_bar=bar,Bodnar_wt_pct=replay,reported_minus_Bodnar=delta,layout_sha256=sha(s.encode())))
 assert len(rows)==24 and sum(bool(t['NaCl_eq_wt_pct'])for t in rows)==11
 print('Guido',[(r['line'],r['Tice_C'],r['NaCl_eq_wt_pct'],r['Bodnar_wt_pct'])for r in rows if r['Tice_C']])
 save('inclusions',rows)
events=[
 ('Cerro Moro','Escondida','Wall-rock clasts','Fine massive quartz matrix','Breccia, pulse 1','nat',163,'146–147, Escondida'),
 ('Cerro Moro','Escondida','Breccia, pulse 1','Porous saccharoidal quartz, pulse 3','Crosscutting','nat',164,'147, third pulse'),
 ('Cerro Moro','Escondida','Gray veinlets, pulse 2','Porous quartz, pulse 3','Locally banded together. No strict break','nat',164,'147, third pulse'),
 ('Cerro Moro','Escondida','Earlier vein pulses','Comb quartz with amethyst, pulse 4','Crosscutting. Author interprets late pulse as barren','nat',164,'147, fourth pulse'),
 ('Cerro Moro','Escondida','Porous quartz with sulfides','Oxidation and secondary concentration','Author interpretation. Porosity helped oxidation','nat',164,'147, comparison of pulses 2 and 3'),
 ('Cerro Moro','Moro','Calcite','Quartz','Pseudomorph','nat',163,'146, photo 4-8 caption'),
 ('Cerro Moro','Loma Mosquito','Colloform gray quartz','Brecciation','Fragmentation','nat',164,'147, photo 4-11 caption'),
 ('Cerro Moro','Escondida, Esperanza and Nini','Base metal sulfides','Silver sulfide called argentite','Replacement at grain rims. Pooled description, phase identification as printed','nat',166,'149, argentita paragraph'),
 ('Cerro Moro','Esperanza context','Chalcopyrite','Chalcocite, covellite and silver sulfide','Replacement assemblage. Internal order unknown','nat',166,'149, paragraph citing photo 4-17'),
 ('Cerro Moro','Escondida','Silver ore','Silver halides','EDS observation. Weathering origin inferred by author','nat',167,'150, halogenuros'),
 ('Chispas','South vein','Bladed calcite','Silica','Pseudomorph','nat',170,'153, Ganga'),
 ('Chispas','South vein','Lattice quartz','Quartz breccia cement','Pulse 2 incorporates earlier clasts','nat',170,'153, Ganga'),
 ('Chispas','Stockwork','Chalcopyrite','Covellite and copper oxides','Replacement. No order among products','nat',170,'153, Minerales metalíferos'),
 ('Manantial Espejo','María','Early wall quartz','Younger quartz with growth lines','Distinct generations. Primary fluid inclusions reported only for younger quartz','sch',5,'1215, Inclusiones fluidas'),
 ('Manantial Espejo','District','Laminated travertine','Silica','Partial replacement','raga',6,'374, fig. 3b caption'),
 ('Manantial Espejo','District','Travertine','Jasperoid','Replacement along a fracture','raga',6,'374, fig. 3d caption'),
 ('Manantial Espejo','Quartz–illite zone','Plagioclase dissolution','Adularia and quartz in cavity','Fill of leached space','raga',7,'375, fig. 4a caption'),
 ('Manantial Espejo','Quartz–illite zone','Biotite','Sericite','Complete replacement in this sample','raga',7,'375, fig. 4a caption')]
def stages():
 out=[]
 for i,(a,v,h,k,t,s,n,l)in enumerate(events,1):
  out.append(dict(event='E'+str(i),area=a,vein=v,first=h,second=k,evidence=t,claim='Overlap'if i==3 else 'Interpretation'if i in(5,10)else 'Sequence',file=s,page=n,locator=l))
 save('growth',out)
def observations():
 # The ranges are not individual inclusions. Do not pair maxima or pool hosts.
 v=[
 ('M1','María','Unspecified in sentence','Cryometry','Apparent NaCl equivalent','0.35','6.54','wt%','sch',5,'1215, last paragraph','Quartz and sphalerite discussed together. No host assignment for these endpoints.'),
 ('M2','María','Drill core, to 150 m','Heating','Th','180','320','°C','sch',6,'1215–1216, page break','Peaks at 200, 240 and 275 °C. No assignment to a single host.'),
 ('M3','María','Surface','Heating','Th','200','270','°C','sch',6,'1216, top left','Most measurements. Not full range.'),
 ('M4','María','Sphalerite','Primary two-phase, heating','Th to liquid','140','197','°C','sch',6,'1216, second paragraph','No individual measurements given.'),
 ('M5','María','Sphalerite','Final ice melting','Apparent NaCl equivalent','','12.28','wt%','sch',6,'1216, second paragraph','Maximum only. No paired Th.'),
 ('B1','Bukuka','Galena II','Solid composition, retrospective','Bi','','7.61','%','ont',11,'144, final paragraph','Upper end for generation. No pit allocated.'),
 ('B2','Bukuka','Galena II','Solid composition, retrospective','Ag','','3.44','%','ont',11,'144, final paragraph','Separate upper end. No paired grain or fluid.')]
 save('observations',[dict(zip('id area host method field low high unit file page locator limit'.split(),t,strict=True))for t in v])
def passages():
 pages={k:pdftext(k)for k in ('nat','sch','raga','jujuy','pa','dob','ont','odp')}
 keys=[('nat',n)for n in (163,164,165,166,167,170,184,185,188)]+[('sch',5),('sch',6),('raga',6),('raga',7),('jujuy',39),('pa',14),('dob',10),('ont',4),('ont',11),('ont',12),('odp',4)]
 save('pages',[dict(file=f+'.pdf',page=n,characters=len(s),sha256=sha(s.encode()))for f,n in keys for s in [tidy(pages[f][n-1])]])
 assert all(x in tidy(pages['sch'][5])for x in ('140º','197º','12,28'))
 assert 'Palpalá'in pages['jujuy'][38]and 'Susques'in pages['jujuy'][38]
 assert '7,61%'in pages['ont'][10]and '3,44%'in pages['ont'][10]and 'Букук'in pages['dob'][9]

def sequence():
 # Reading test only. Concatenate coordinate pairs in physical cell order, including the two stray pairs.
 pairs=[];a=sorted((r for r in read('deposits')if r['index_row']),key=lambda r:int(r['index_row']))
 for t in a:
  for label,s in [('Localización',t['index_lat']+' '+t['index_lon']),('Nombre',t['index_name']),('Commodities',t['index_products'])]:
   if re.fullmatch(r'-?\d+(?:\.\d+)? -?\d+(?:\.\d+)?',s):
    y,x=s.split()
    pairs.append((t['index_row'],t['number'],label,x,y))
 assert len(a)==len(pairs)==3523
 assert [(i,k)for i,n,k,x,y in pairs if k!='Localización']==[('1188','Nombre'),('2952','Commodities')]
 out=[]
 for t,(i,n,k,x,y)in zip(a,pairs):
  z=meters(t['lon'],t['lat'],x,y)
  def measure(x,y,distance):
   return 'No pair'if not x or not t['series']else 'Zero'if not float(x)or not float(y)else 'Within 20 m'if float(distance)<=20 else 'Over 1 km'if float(distance)>1000 else '20 m to 1 km'
  out.append(dict(number=t['number'],index_row=t['index_row'],source_row=i,source_number=n,field=k,lag=int(t['index_row'])-int(i),test_lon=x,test_lat=y,raw=measure(t['index_lon'],t['index_lat'],t['index_m']),test=measure(x,y,z),test_m=z))
 print('Transitions',Counter((t['raw'],t['test'])for t in out))
 save('sequence',out)
names='sig.xml arg.xml sig.html deposit.html sig25.pdf mina.json cantera.json ind.json met.json hot.json mina.zip cantera.zip ind.zip met.zip hot.zip capas.html ann.html sigam.html dic.html arg24.pdf terms.html codes.xlsx open.html mine2.pdf c2.pdf nat.pdf sch.pdf pa.pdf raga.pdf ont.pdf dob.pdf odp.pdf jujuy.pdf'.split()
def sources():
 u=urls();out=[]
 for name in names+[f'dp{i}.html'for i in card_ids()]:
  b=(d/name).read_bytes()
  role='SEGEMAR report, mirror'if name=='sig25.pdf'else 'Individual deposit card'if name.startswith('dp')else 'Source snapshot'
  out.append(dict(file=(d/name).as_posix(),url=u[name],sha256=sha(b),bytes=len(b),scope=role))
 save('sources',out)
counts=dict(observations=7,sites=2576,codes=33,deposits=3558,waters=233,annual=48,sequence=3523,inclusions=24,growth=18,pages=20,sources=121)
def build(original=False):
 if original:
  survey();catalogue();annual();waters();chemistry();passages();sources()
 observations();stages();sequence()
 s=mapped();a=read('annual');v=read('deposits')
 assert Counter(t['source']for t in s)=={'AIM':1532,'AIQ':405,'SGA':278}
 assert len({t['site']for t in s})==2215 and sum(not t['material']for t in s)==989
 assert all(t['site']==t['ref']and not t['hold']and t['world']=='AR'and not t['inside']for t in s)
 assert {t['facility']:t['site']for t in a if t['site']}==PLACE
 ar={r['record']:r for r in table('Yearbook')if r['code']=='AR'}
 for t in a:
  assert all(t[k]==ar[t['record']][k]for k in ('facility','commodity','operator','place','status','name','site'))
 assert sum(bool(t['site'])for t in a)==21
 assert len(card_ids())==88 and sum(bool(t['card_name'])for t in v)==88
 assert sum(bool(t['report_m'])and float(t['report_m'])>20 for t in v)==59
 assert sum(t['result']=='Report differs'and float(t['card_m'])<=20 for t in v)==47
 assert sum(bool(t['association'])for t in v)==2096
 z=read('sequence')
 assert sum(t['raw']=='Within 20 m'for t in z)==1153
 assert sum(t['test']=='Within 20 m'for t in z)==3321
 assert sum(t['raw']=='Over 1 km'and t['test']=='Within 20 m'for t in z)==2123
 q=read('waters')
 for t in q:
  for h,x in balance(t).items():assert t[h]==str(x)
 assert sum(t['with_carbonate_pct']!=''and abs(float(t['residual_pct']))>5>=abs(float(t['with_carbonate_pct']))for t in q)==15
 for t in read('inclusions'):
  if t['Tice_C']:assert bodnar(-float(t['Tice_C']))==float(t['Bodnar_wt_pct'])
 payload=dict(urls={Path(t['file']).name:t['url']for t in read('sources')})
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,len(rows),n)
  if k in ('pages','sources'):continue
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Terrace.json',b)
 print('Argentina',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Terrace*')if p.suffix in ('.csv','.json')}==manifest['terrace_audits']
 from study_pack import verify_register
 verify_register(root,'Terrace')
 assert {k for k in rows if k.startswith(('AIM-','AIQ-','SGA-'))}=={t['site']for t in mapped()}
 for t in mapped():
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='Argentina'and (r[4]or '')==t['material'].split('|')[0],(k,r[3:5])
  assert data['regional'][k]['source']==t['source']
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

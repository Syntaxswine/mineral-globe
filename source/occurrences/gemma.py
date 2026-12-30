"""Reconcile GeMMA site, mining-plan, mineral, decree and underground-work evidence."""
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal as D
import csv,io,json,sys,hashlib,subprocess,math,re
from yukon import table,blob,sha
root=Path('../..')
d=Path('oliva90')
def read(name):return table('GeMMA-'+name)
def save(name,rows):
 buf=io.StringIO(newline='')
 out=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
 out.writeheader();out.writerows(rows)
 blob(root/('Vugg-GeMMA-'+name+'.csv'),buf.getvalue().encode('utf-8-sig'))
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def urls():
 if (d/'urls.json').exists():return get('urls')
 return {Path(t['file']).name:t['url']for t in read('sources')}
def keyfile(i,j):return 't'+str(i)+'_'+str(j)+'.json'
def clean(v):return ' '.join(str(v).split()) if v is not None else ''
def pages(i):return range(1+int(i in (1,13,23)))
def ft(i):
 records=[x for j in pages(i) for x in json.loads((d/keyfile(i,j)).read_bytes())['features']]
 ids=[x['attributes']['objectid']for x in records]
 assert sorted(set(ids))==ids==sorted(get('ids'+str(i))['objectIds'])
 if i in [1,13,14,17,18,19,23,24]:assert ids==sorted(get('end'+str(i))['objectIds'])
 return records
def db(i):return [t['attributes']for t in ft(i)]
def pg(k):return subprocess.check_output(['pdftotext','-layout',str(d/(k+'.pdf')),'-'],stderr=subprocess.DEVNULL).decode('utf8').split('\f')
labels="""Sphalerite|Galena|Pyrite|Hematite|Magnetite|Fluorite|Uraninite|Apatite|Bauxite|Chalcopyrite
Pyrrhotite|Cinnabar|Ilmenite|Molybdenite|Arsenopyrite|Halite|Sulfur|Gypsum|Barite|Siderite
Potassium feldspar (orthoclase)|Sodium feldspar (albite)|Rutile|Kaolin|Stibnite|Cassiterite|Talc|Wolframite|Zircon|Celestine
Graphite|Kainite|Carnallite|Sylvite|Dolomite|Quartz|Chrysotile asbestos|Iron|Manganese minerals|Lead
Copper|Mixed sulfides|Pitch lignite|Woody lignite|Magnesite|Alunite|Kaolin clays|Refractory clay|Clay|Lignite
Cement marl|Tin|Cupriferous pyrite|Anthracite|Garnets|Hydrous aluminium silicates|Leucite|Phosphorite|Mica|Bentonite
Asphalt|Alunite|Iron sand|Zinc|Uranium|Magnesium salts|Bituminous shale|Tungsten|Silver-bearing galena|Manganiferous iron
Silver|Cobalt|Nickel|Steatite|Bleaching earth|Mixed alkali salts|Gold|Arsenic|Radioactive minerals|Beryl
Feldspar|Cement limestone|Nickel|Calamine (hemimorphite)|Albite|Cuprite|Pyrolusite|Soluble sulfates|Marcasite|Iron sulfides
Limonite|Goethite|Cerussite|Witherite|Cobaltite|Nickeline|Chalcocite|Covellite|Smithsonite|Chamosite
Bismuthinite|Scheelite|Pyrolusite|Romanèchite|Argentite|Lithographic stone|Granite|Silica sand|Porphyry for aggregate|Bituminous coal
Olivine|Vanadinite|Peat|Iron slag|Volpinite|Braunite|Nickel-bearing pyrrhotite|Gold-bearing cuprite|Magnesian dolomite|Lime stone
Tetrahedrite|Chromium""".replace('\n','|').split('|')
states={'abbandonato':'Abandoned','cura e manutenzione':'Care and maintenance','storico':'Historical',
        'non operativo':'Non-operational','operativo':'Operational in inventory','fattibilità':'Feasibility','':'Unreported'}
# Some permit records and non-production histories require direct evidence before plotting.
screen=re.compile(r'(?:\bmai\b.{0,26}(?:coltiv|produ|sfrutt|attiv|eserc|funzion|estraz|operat)|(?:nessun[oa]?|non (?:fu |si |è |venne |risult|sono )).{0,13}(?:pro[du]|attivi|lavor|estraz|coltiv|inizi|eseguit)|permesso (?:di |d[ie]ll[ae] )?ricerc|non (?:fu|è|sono|venne).{0,19}concess|nessuna notiz|mancano notiz|non si hanno notiz|nessun cenno|nessuna estraz|sol[oa] (?:qualche )?ricerc)',re.I)
manual={37:'Exploration permit and feasibility only',51:'Conflicting extraction history',
 840:'The plan explicitly reports no production',1529:'The plan says the concession was never worked',
 3355:'The plan says exploitation never started'}
pending={490,520,528,530,535,539,881,882,1381,1386,1401,1709,1864,1911,3260}
borderfiles='ita.zip istat.html tende.json frplace.json gu29.pdf tende.html'.split()
def mainfiles():
 yield from 'db.json dball.json meta1.json lic.html status.html'.split()+borderfiles
 for i in (1,13,14,17,18,19,23,24):
  yield 'ids'+str(i)+'.json';yield 'end'+str(i)+'.json'
  for j in pages(i):yield keyfile(i,j)
def sites():
 import pyogrio,pyproj,numpy as np,shapely as sh
 from lxml import html
 from shapely.geometry import shape
 a=ft(1)
 f='/vsizip/'+(d/'ita.zip').absolute().as_posix()+'/Com01012026/Com01012026_WGS84.shp'
 meta,_,b,cols=pyogrio.raw.read(f)
 assert meta['crs']=='EPSG:32632'
 div=sh.from_wkb(b)
 assert len(div)==7896
 units={k:v for k,v in zip(meta['fields'],cols)}
 proj=lambda src,dst:pyproj.Transformer.from_crs(src,dst,always_xy=True).transform
 ll=proj(3857,4326);adm=proj(4326,32632);utm=proj(25832,4326)
 assert get('t1_0')['spatialReference']['wkid']==102100
 coords=[ll(v['geometry']['x'],v['geometry']['y'])for v in a]
 pts=sh.points([adm(*p)for p in coords])
 ii,jj=sh.STRtree(div).query(pts,predicate='within')
 by=dict(zip(ii,jj))
 assert len(a)==3009 and len(ii)==len(by)==3008
 codes=Counter(p for p in coords)
 assert len(codes)==2692
 notes={r['codice']:r for r in db(13)}
 assert len(notes)==2866
 assert set(notes)-{v['attributes']['codice'] for v in a}=={'MS08033032'}
 geod=pyproj.Geod(ellps='WGS84')
 def dist(p,q):return geod.inv(*p,*q)[2]
 defs=sorted(db(14),key=lambda r:r['codice'])
 assert [t['codice']for t in defs]==list(range(1,123))
 glossary=[dict(code=t['codice'],oid=t['objectid'],italian=t['nome'],label=k,group=t['gruppo'])for t,k in zip(defs,labels,strict=True)]
 save('minerals',glossary)
 lookup={t['italian']:t for t in glossary}
 out=[];history=[];flags=[]
 for i,(v,p)in enumerate(zip(a,coords,strict=True)):
  r=v['attributes'];oid=r['objectid'];k=r['codice']
  raw=r['minerali_estratti'];name=clean(r['nome'])
  terms=[lookup[z.strip()] for z in raw.split(',')]if r['comune']else []
  source=r['longitude'],r['latitude'];xy=r['x_25832'],r['y_25832']
  err=dist(p,source)if source[0]else None
  delta=dist(p,utm(*xy))if xy[0]else None
  assert (err is None or err<7.2) and (delta is None or delta<.004)
  j=by.get(i)
  area=units['COMUNE'][j]if j is not None else 'Tende'
  code=units['PRO_COM_T'][j]if j is not None else '06163'
  country='Italy'
  if j is None:
   assert oid==900 and name=='VALLAURIA'
   for t in [get('tende'),get('frplace')['features'][0]]:
    assert t['properties']['nom']==area and t['properties']['code']==code and shape(t['geometry']).contains(sh.Point(*p))
   assert 'Vallauria' in pg('gu29')[15]
   doc=html.fromstring((d/'tende.html').read_bytes()).text_content()
   assert 'Vallauria'in doc and 'galène'in doc and 'blende'in doc
   country='France'
  elif r['comune']:assert int(k[2:4])==units['COD_REG'][j]
  note=notes.get(k,{})
  memo=clean(note.get('note_'))
  if note:
   history.append(dict(code=k,oid=oid,plan_id=note['objectid'],characters=len(memo),
      years=" ".join(dict.fromkeys(re.findall(r"\b(?:1[789]|20)\d\d\b",memo))),sha256=sha(memo.encode())))
  hold=manual.get(oid,'')
  state=clean(r['status'])
  if not r['comune']:hold='Missing historical key, date and coordinate attributes. Map geometry only.'
  elif not state:hold='Empty status and missing UTM fields'
  elif oid in pending:hold='Check permit, inactivity or research language against a working record'
  elif r['periodo_di_coltivazione']=='-999/-999':hold='Both period bounds unknown'
  hit=screen.search(memo)
  if hold or hit:
   flags.append(dict(oid=oid,code=k,name=name,phrase=hit.group()if hit else '',plan_id=note.get('objectid',''),hold=hold))
  site='' if hold else 'GMA-'+str(oid)
  out.append(dict(oid=oid,site=site,code=k,name=name,locality=clean(r['località']),municipality=clean(r['comune']),province=clean(r['provincia']),
     region=clean(r['regione']),country=country,istat=clean(r['codice_istat']),map_unit=area,unit_id=code,
     status=state,screen=clean(r['situazione']),period=clean(r['periodo_di_coltivazione']),raw=raw,
     material=', '.join(q['label']for q in terms),mineral_ids=' '.join(str(q['code'])for q in terms),
     deposit=clean(r['giacimento']),host=clean(r['tipo_lito_incass']),method=clean(r['sist_colt']),treatment=clean(r['trattam_minerale']),
     longitude=round(p[0],8),latitude=round(p[1],8),same_point=codes[p],published_lon=clean(source[0]),published_lat=clean(source[1]),
     east=clean(xy[0]),north=clean(xy[1]),degree_error_m=round(err,4)if err!=None else '',utm_error_mm=round(delta*1000,5)if delta!=None else '',
     map_sheet=clean(r['igm']),source=clean(r['fonte']),reference=clean(r['riferimento']),plan_id=note.get('objectid',''),hold=hold))
 save('history',history);save('review',flags);save('records',out)
 print('mapped',sum(bool(t['site'])for t in out),Counter(t['hold']for t in out if t['hold']),len(flags),len(history))
def register(put,links):
 u=urls()
 links.update({'oliva90/'+name:u[name]for name in mainfiles()})
 for i,t in enumerate(read('records')):
  if not t['site']:continue
  oid=t['oid'];name=t['name'];country=t['country']
  first,_,rest=t['material'].partition(', ')
  url=u['meta1.json'].split('?')[0]+'/query?where=objectid%3D'+oid+'&outFields=*&f=pjson'
  basis='ISPRA mine-site reference. Dates can describe concessions. Separate records can share one position.'
  if country=='France':basis='Vallauria is inside Tende, France. Italian inventory label retained. Check the 1929 gazette and French survey.'
  put(t['site'],'GMA',float(t['longitude']),float(t['latitude']),country,t['region'].title() if country=='Italy'else 'Alpes-Maritimes',
      name,states[t['status']],first,rest,t['method']or 'Mine inventory',url,t['raw'],position=basis,
      file='oliva90/'+keyfile(1,int(i>=1700)),locator='GeMMA · site '+t['code']+' · objectid '+oid+' · '+t['period'])

# Appendix 1. A frame is a physical table on one PDF page. Blank identifiers
# in the first part of 1-E are kept blank instead of inventing analysis IDs.
ub_names={'ub03':3,'ub04':4,'ub05':5,'ub06':6,'c7alt':7,'c11':11}
areas={'A':'Subiza · Navarra','B':'Súria-19 · Spain','C':'Rhine Graben · Alsace','D':'Wojnicz IG-4 · Poland',
 'E':'Lorca-4 · Spain','F':'Realmonte · Sicily','G':'Dead Sea floor','H':'Biurrun · Navarra','I':'Salar del Rincón · Argentina'}
def annex():
 import pdfplumber
 docs=get('ubfiles')['_embedded']['bitstreams']
 for f,n in ub_names.items():
  t=next(q for q in docs if q['name'].startswith('%02d.'%n))
  b=(d/(f+'.pdf')).read_bytes()
  assert t['uuid']in urls()[f+'.pdf'] and len(b)==t['sizeBytes']
  assert hashlib.md5(b).hexdigest()==t['checkSum']['value']
 file=d/'c11.pdf'
 groups=[];out=[];fontinfo=Counter();summaries=[]
 batch=[]
 with pdfplumber.open(file)as pdf:
  for page,p in enumerate(pdf.pages[2:],3):
   tabs=p.find_tables()
   assert len(tabs)==1+int(page==26)
   for j,frame in enumerate(tabs,1):
    tag='ABCDEFGHI'[sum(page>=k for k in [6,11,16,19,24,26,27])+(page==26 and j==2)+(page==27)]
    cols=1 if page in [*range(6,19),21,22,23]else 0
    for ri,(cells,row)in enumerate(zip(frame.rows,frame.extract(),strict=True),1):
     ident=f'{page}-{j}-{ri}'
     v=[clean(t)for t in row]
     if not any(v)or 'Na'in v[cols+1]:continue
     ref=v[cols]
     if ref.lower()in ('media','sdt'):
      if ref.lower()=='media':
       assert batch and all(r['section']==tag for r in batch)
       for r in batch:r['mean_key']=ident
       summaries.append(dict(key=ident,section=tag,members=' '.join(r['key']for r in batch),margin=v[0]if cols else '',
                  Na1=v[cols+1],Na2=v[cols+2],Mg=v[cols+3],SO4=v[cols+4],Cl=v[cols+5],K=v[cols+6],Ca=v[cols+7]))
       batch=[]
      continue
     assert ref or page in (19,20)
     for q in range(cols+1,len(v)):
      assert not v[q]or re.fullmatch(r'-?\d+\.\d+',v[q]),(ident,q,v[q])
     def styles(q):
      box=cells.cells[q+cols]
      chars=[x for x in p.chars if x['text'].strip()and box[0]<=(x['x0']+x['x1'])/2<box[2]and box[1]<=(x['top']+x['bottom'])/2<box[3]]
      assert ''.join(x['text']for x in chars)==v[q+cols]
      return {x['fontname'].split('+')[-1]for x in chars}
     assert styles(1)==({'Times-Roman'}if v[cols+1]else set())
     assert styles(2)=={'Times-Italic'}
     ca=styles(7)
     assert ca in ({'Times-Italic'},{'Times-Roman'})
     font=ca.pop();fontinfo[font]+=1
     values=v[cols+1:]
     keys='Na1 Na2 Mg SO4 Cl K Ca BC1 BC2'.split()+(['IS12']if tag=='I'else['IS1','IS2'])+['IS_syl','IS_car']
     if len(values)==len(keys)+2:keys.append('IS_anh')
     keys.append('IS_pol')
     rec={k:''for k in 'Na1 Na2 Mg SO4 Cl K Ca BC1 BC2 IS1 IS2 IS12 IS_syl IS_car IS_anh IS_pol'.split()}
     rec.update(dict(zip(keys,values,strict=True)))
     item=dict(key=ident,section=tag,area=areas[tag],pdf=page,printed=page-2,frame=j,row=ri,margin=v[0]if cols else '',
        sample=ref,**rec,calcium_font=font,calcium_basis='Calculated below detection' if font.endswith('Italic')else 'Above detection',
        source='Cendón 1999',
        mean_key='',label_count='',file='oliva90/c11.pdf')
     out.append(item);batch.append(item)
   p.close()
 assert not batch
 freq=Counter((r['section'],r['sample'])for r in out if r['sample'])
 for r in out:r['label_count']=freq[r['section'],r['sample']] if r['sample']else ''
 print('Thesis',len(out),len(summaries),fontinfo,Counter(t['section']for t in out))
 # Table 6-2 puts L147* BEFORE L147. Map by label and test all
 # seven fields against the appendix so line order cannot swap the runs.
 chapter=pg('c7alt')
 assert '6-15' in chapter[26]and 'Mg' in chapter[26]
 lines=[s.replace(',','.').split()[:8]for s in chapter[9].splitlines() if re.match(r'^L[0-9]',s.strip())]
 assert len(lines)==15
 lorca=[]
 for q in summaries:
  if q['section']!='E':continue
  members=[r for r in out if r['mean_key']==q['key']]
  label=re.match(r'L\d+',members[0]['sample'])[0]
  if q['key']in ('21-1-15','22-1-14'):label+='*'
  line,=[t for t in lines if t[0]==label]
  for r in members:
   r['source']='Cendón 1999 · comparison run'if label.endswith('*')else 'García-Veigas 1993 · reprocessed in Cendón 1999'
  ions='Na1 Na2 Mg SO4 Cl K Ca'.split()
  changed=[ion for ion,v in zip(ions,line[1:],strict=True)if D(v)!=D(q[ion])]
  lorca.append(dict(mean_key=q['key'],sample=label,source=members[0]['source'],n=len(members),table='6-1'if int(label[1:].rstrip('*'))<147 else '6-2',
   **dict(zip(ions,line[1:])),changed=' '.join(changed),file='oliva90/c7alt.pdf',pdf=10))
 assert {t['sample']:t['changed']for t in lorca if t['changed']}=={'L147*':'K','L222':'Na1 Na2 SO4 Cl K'}
 save('lorca',lorca)
 save('halite',out);save('means',summaries)
 # A separate chapter gives the four Realmonte means and earlier gallery
 # and borehole averages. Preserve the two 647s and the prime on 3'.
 lines=pg('c7alt')[27].replace('\r','').splitlines()
 basin=[]
 for i in (7,9,10,11,13,14,15,17,18,19,20):
  source='Cattolica 5' if i==7 else 'Siculiana-1' if i<=11 else 'Porto Empedocle 38' if i<=15 else 'Realmonte'
  sample,unit,num,na,mg,k,cl,so4=lines[i-1].split()
  basin.append(dict(key=i,site=source,sample=sample,unit=unit,n=num,Na=na,Mg=mg,K=k,Cl=cl,SO4=so4,
      locator='Thesis chapter 6 · Table 6-7 · p. 212 · PDF 28',file='oliva90/c7alt.pdf'))
 save('basin',basin)
 means=[q for q in summaries if q['section']=='F']
 for name,q in zip(['KR146','KR144','KR85','83'],means,strict=True):
  line=next(l for l in lines if l.strip().startswith(name) and len(l.split())>=12 and l.split()[-1].startswith("-"))
  values=line.split()
  assert values[-11:-5]==[q[k]for k in ('Na2','Mg','SO4','Cl','K','Ca')],(name,values,q)

def archives():
 from datetime import datetime,timezone,timedelta
 def stamp(v):return (datetime(1970,1,1,tzinfo=timezone.utc)+timedelta(milliseconds=v)).date().isoformat() if v is not None else ''
 sites={t['code']:t for t in read('records')if t['code']}
 survey=[];decrees=[];types=[]
 comp,log=[{q['codice']:q for q in db(i)}for i in (18,19)]
 assert len(comp)==217 and comp.keys()==log.keys()=={q['codice_lavori']for q in db(17)}
 for t in db(17):
  k=t['codice_lavori'];a=comp[k];b=log[k];s=sites[t['codice']]
  survey.append(dict(key=k,code=t['codice'],oid=s['oid'],id17=t['objectid'],id18=a['objectid'],id19=b['objectid'],
   work=clean(t['cantiere']),work19=clean(b['cantiere']),mine_material=t['minerali_estratti'],project=a['progetto'],project19=b['progetto'],
   rocks=clean(a['litologie']),minerals=clean(a['minerali']),samples=clean(a['campioni']),
   utc_ms=b['data_rilievo'],date=stamp(b['data_rilievo']),municipality=b['comune'],sheet=b['sezione_ctr'],quota=b['quota'],
   rock19=clean(b['litologia_prevalente']),area_m2=b['superficie_totale__m2_'],volume_m3=b['volume_totale__m3_']))
 assert len({t['oid']for t in survey})==15
 for t in db(24):
  k=clean(t['codice_miniera']);s=sites.get(k,{})
  if t['objectid']==137:
   assert s['oid']=='2042'and '18 maggio 2001'in t['testo']and 'trenta'in t['testo']
  decrees.append(dict(id24=t['objectid'],code=k,oid=s.get('oid',''),reference=clean(t['riferimento']),number=t['numero'],
   utc_ms=t['data'],date=stamp(t['data']),authority=clean(t['tipo']),subject=clean(t['oggetto'])))
 for t in db(23):
  k=t['codice'];s=sites[k]
  types.append(dict(id23=t['objectid'],code=k,oid=s['oid'],kind=clean(t['tipo']),
         flags=' '.join(name for name,value in t.items() if name not in ['objectid','tipo']and value==1)))
 print('unlinked notices',sum(not t['oid']for t in decrees))
 save('survey',survey);save('decrees',decrees);save('types',types)
def neighbors():
 import pyproj
 from orphan import neighbours
 a=[t for t in read('records')if t['site']]
 near=neighbours(a,pyproj.Geod(ellps='WGS84'))
 hits=[];seen={}
 for t in table('Overprint-records'):
  pt=t['longitude'],t['latitude']
  if pt not in seen:seen[pt]=near(t)
  m,h,i,j,k,l,z=seen[pt]
  hits.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
          distance_m=m,ids=' '.join(v['oid']for v in h),within25=i,within100=j,within500=k,within1000=l,within5000=z))
 save('nearest',hits)

def tests():
 import orphan
 orphan.tests(read,save)

# Brennan, Lowenstein & Cendón (2013), A1, A2 and A3, Sicilian blocks
# only. Transcribed twice from indexed publisher and attachment text.
# The checks below compare A2 with the original, not a second laboratory.
journal="""AGS1 (1/21/99)|580|170|180|5130|6120
BGS1 (1/21/99)|340|160|220|5630|6030
BGS2 (1/21/99)|270|160|230|5780|6000
AGS1 (1/20/99)|740|190|110|4750|6220
AGS2 (1/20/99)|800|180|300|4870|6030
AGS3 (1/20/99)|680|180|310|5090|6010
BGS1 (1/20/99)|980|180|270|4510|6110
BGS2 (1/20/99)|360|110|170|5550|6080
KR146I1|1070|220|300|4720|5620|10|1070|220|300|4330|6110|10
KR146I2|1080|220|310|4560|5790|10|1080|220|310|4320|6100|10
KR146I3|1130|220|320|4440|5840|10|1130|220|320|4240|6100|10
KR146I4|1050|240|300|4610|5780|10|1050|240|300|4360|6120|10
KR146I5|860|230|300|5230|5460|10|860|230|300|4700|6070|10
KR146I6|1050|210|320|4480|5950|10|1050|210|320|4390|6080|10
KR146I7|870|220|310|4850|5880|10|870|220|310|4700|6060|10
KR146I9|1150|220|320|4600|5620|10|1150|220|320|4210|6110|10
KR 144I1|860|180|240|4930|5790|10|860|180|240|4660|6100|10
KR144I4|810|180|230|4880|5920|10|810|180|230|4740|6100|10
KR144I5|840|150|230|4610|6210|10|840|150|230|4700|6090|10
KR144I6|840|170|240|4670|6120|10|840|170|240|4700|6090|10
KR144I7|750|160|190|4750|6210|10|750|160|190|4820|6120|10
KR85I1|460|50|140|5810|6270|10|460|50|140|5350|6060|10
KR85I2|440|50|160|5680|6370|10|440|50|160|5410|6040|10
KR85I4|430|40|150|5190|6380|10|430|40|150|5420|6040|10
KR85I5|380|30|160|5820|5700|10|380|30|160|5530|6020|10
KR85I6|470|20|160|5570|5890|10|470|20|160|5370|6030|10
KR85I7|460|40|150|5660|5770|10|460|40|150|5370|6050|10
KR85I8|480|50|150|5900|6210|10|480|50|150|5330|6060|10
83i1|520|110|150|5600|5670|20|520|110|140|5210|6100|10
83i2|460|90|120|5560|5820|20|460|90|120|5300|6110|20
83i3|480|100|160|5650|5690|20|480|100|150|5300|6080|10
83i4|420|70|160|5520|5960|10|420|70|160|5440|6050|10
83i5|470|90|150|5590|5790|20|470|90|150|5310|6080|20
83i6|440|90|150|5620|5810|20|440|90|150|5370|6080|20
83i7|510|90|140|5660|5630|20|510|90|140|5230|6100|20
647|2150|520|550|2470|6190|0|2150|520|550|2660|6380|0
745|2480|460|580|2620|6880|0|2480|460|580|2220|6480|0
675|2500|470|590|2200|6490|0|2500|470|590|2190|6480|0
647|3250|610|720|1360|7030|0|3250|610|720|1320|6990|0
3'|2210|460|540|2430|6230|0|2210|460|540|2580|6380|0
340|800|230|230|4420|5790|0|800|230|230|4750|6120|0
13|1130|250|310|4210|6100|0|1130|250|310|4230|6120|0
SRe95-14/04|820|170|230|4770|6050|0|820|170|230|4750|6100|0
SRe95-14/06|1030|220|310|4690|5740|0|1030|220|310|4420|6080|0"""
def chemistry():
 keys=['Mg','K','SO4','Na','Cl','Ca']
 def mmol(x):return int(D(x)*1000)
 def diff(t):return 2*t['Mg']+t['K']+t['Na']+2*t['Ca']-2*t['SO4']-t['Cl']
 means=read('means');hal=read('halite');basin=read('basin')
 checks=[]
 for t in means:
  subset=[r for r in hal if r['mean_key']==t['key']]
  assert [r['key']for r in subset]==t['members'].split()
  for ion in 'Na1 Na2 Mg SO4 Cl K Ca'.split():
   values=[D(r[ion])for r in subset if r[ion]]
   if not (values and t[ion]):continue
   x=sum(values)/len(values)
   checks.append(dict(mean_key=t['key'],ion=ion,count=len(values),printed=t[ion],recount=round(x,6),
       delta=round(D(t[ion])-x,6),flag='Check print'if abs(D(t[ion])-x)>D('.01')else ''))
 assert [(t['mean_key'],t['ion'])for t in checks if t['flag']]==[('22-1-19','Na1')]
 save('checks',checks)
 out=[];matched=set()
 for num,row in enumerate(journal.splitlines()):
  name,*values=row.split('|')
  tag,page,i=('A1',761,num+1)if num<8 else ('A2',769,num-7)if num<35 else ('A3',771,num-34)
  assert len(values)==(5 if tag=='A1'else 12)
  first=dict(zip(keys,map(int,values[:6])))
  last=dict(zip(keys,map(int,values[6:])))
  claim='A1 · paper only';k='';na='';charge='';old='';delta='';n='';site='Realmonte'
  if tag=='A2':
   t,=[r for r in hal if r['section']=='F'and r['sample'].replace(' ','')==name.replace(' ','')]
   assert t['calcium_font']=='Times-Italic'and t['key']not in matched
   assert [mmol(t[h if h!='Na'else'Na2'])for h in keys]==list(first.values())
   matched.add(t['key'])
   claim='Six fields repeat 1-F using Na2'
   k=t['key'];na=mmol(t['Na1']);charge=diff(dict(first,Na=na))
  if tag=='A3':
   site='Regional compilation'
   tests=[r for r in basin if r['sample']==name and all(mmol(r[h])==first[h]for h in ['Na','Mg','SO4','K'])]
   if tests:
    t,=tests
    k=t['key'];old=mmol(t['Cl']);delta=first['Cl']-old;n=t['n']
    assert delta
    claim='Possible Table 6-7 average · Cl differs'
    site=t['site']+'?'
   else:claim='No Table 6-7 key'
  out.append(dict(key=f'{tag}-{i}',sample=name,site=site,table=tag,section_row=i,page=page,pdf=page-712,
   **{ion:first.get(ion,'')for ion in keys},**{'HMW_'+ion:last.get(ion,'')for ion in keys},
   changed=' '.join(ion for ion in keys if first.get(ion)!=last.get(ion))if last else '',
   link=claim,source_key=k,Na1=na,prior_Cl=old,Cl_delta=delta,prior_n=n,
   charge_Na1=charge,charge_left=diff(first)if last else '',charge_HMW=diff(last)if last else '',
   doi='10.2475/08.2013.01'))
 assert len(matched)==27 and sum(bool(t['prior_n'])for t in out)==7
 assert sum(bool(t['Na1'])and t['Na1']!=t['Na']for t in out)==21
 print('Rechecked',len(checks),'means',Counter(t['changed']for t in out if t['table']=='A2'))
 save('compare',out)

def local():
 import pyproj
 g=pyproj.Geod(ellps='WGS84')
 records={t['oid']:t for t in read('records')}
 a=[t for t in table('Overprint-records')if t['candidate']=='L41']
 out=[]
 for t in a:
  k=t['code']
  q,=[v for v in read('nearest')if v['candidate']=='L41'and v['code']==k]
  def dist(z):
   return round(g.inv(float(t['longitude']),float(t['latitude']),float(z['longitude']),float(z['latitude']))[2],3)
  p=records[q['ids']]
  assert dist(p)==float(q['distance_m'])
  out.append(dict(code=k,row=t['original_row'],name=t['name'],list=t['strict_mapped_list'],evidence=t['evidence'],
   nearest=p['oid'],distance_m=q['distance_m'],**{'m_'+n:dist(records[n])for n in ('1166','1162','1167','1172')}))
 x,y=[next(t for t in out if t['code']==k)for k in ['133035','57010']]
 one,two=[set(t['list'].split('|'))for t in (x,y)]
 assert len(one&two)==6 and len(one|two)==12 and x['nearest']==y['nearest']=='1166'
 save('malenco',sorted(out,key=lambda t:float(t['distance_m'])))
 events=[
 ('Bagnada','Museum interpretation','Dolomitic marble','Secondary talc','The museum places two worked veins along NE–SW fractures. A source list cannot date clinochlore.','bag.html','Il talco · paragraphs 1–3',0),
 ('Lanzada','Contrast','White talc at Bagnada','Grey talc at Brüsada','Separate host rocks and origins in the museum account. No time order between the two mines.','bag.html','Il talco oggi · paragraphs 1–2',0),
 ('Lanzada','Legal · 16 April 1988','Ponticelli di Riva Franscia + Brusada e Largone','Brusada–Ponticelli','The merger names both predecessors. Neither is Bagnada.','gu88.pdf','GU 299 · list 555 · left column · second notice',29),
 ('Lanzada','Legal · 27 July 1989','Brusada–Ponticelli','Unitalc','The name Unitalc also occurs in a mineral locality alias. A company cannot isolate a working.','gu90.pdf','GU 303 · list 568 · lower right · first notice',95),
 ('Lanzada','Operator account','IMI Fabi','Brusada Ponticelli','The engineering report describes this mine. The IMI Fabi mineral record specifies Mt Motta. Its precise relation remains open.','brusada.pdf','Crottogini · mine description',7),
 ('Realmonte','Concession · 18 May 2001','Decree 518','30-year extension','The issue date and the decree date differ. Neither dates a trapped fluid.','t24_0.json','GURS 47 · objectid 137 · MS19084012',0),
 ('Sicily','Stratigraphy','Lower halite','Potassium salts','The regional lower unit extends into the potassium interval.','c7alt.pdf','Chapter 6 · p. 209',25),
 ('Realmonte','Interpretation','Kainite beds','Dilution and upper halite','The author places KR146, KR144, KR85 and 83/7 in the upper unit. Figure 6-15 sorts poorly located samples by magnesium. It cannot date their growth.','c7alt.pdf','Chapter 6 · p. 212 between Tables 6-7 and 6-8',28),
 ('Realmonte','Interpretation','Diluted brine','Slight reconcentration','The interpretation stops short of renewed kainite precipitation. These are salt inclusions, with no tie to a gypsum generation.','c7alt.pdf','Chapter 6 · p. 212 between Tables 6-7 and 6-8',28),
 ('Vallauria','Concession · 21 October 1929','Tenda · Cuneo','Vallauria','238.49 ha in the contemporary decree. The inventory still uses Limone Piemonte.','gu29.pdf','GU 294 · p. 5640 · right column bottom',16),
 ('Vallauria','Present geography','Tende · France','Vallauria','The département identifies both galena and sphalerite. Two French service requests put the point inside Tende.','tende.html','Les mines de la Vallauria',0)]
 save('events',[dict(key=i,area=r[0],kind=r[1],a=r[2],b=r[3],limit=r[4],file='oliva90/'+r[5],locator=r[6],pdf=r[7])for i,r in enumerate(events,1)])
def originals():
 sites()
 archives()
 neighbors()
 annex()
 extra='bag.html brusada.pdf gu88.pdf gu90.pdf ub.json bundle.json ubfiles.json ub03.pdf ub04.pdf ub05.pdf ub06.pdf c11.pdf c7alt.pdf brdoi.json brus.html pat.html av.html'.split()
 u=urls();sources=[]
 for k in list(mainfiles())+extra:
  b=(d/k).read_bytes()
  assert b and (not k.endswith('.pdf')or b.startswith(b'%PDF'))
  sources.append(dict(file='oliva90/'+k,url=u[k],bytes=len(b),sha256=sha(b)))
 save('sources',sources)
def build(original=False):
 if original:originals()
 tests()
 local()
 chemistry()
 counts=dict(records=3009,minerals=122,history=2865,review=116,types=2763,survey=217,decrees=1653,
   nearest=2851,windows=54,pairs=159,malenco=17,halite=413,means=70,checks=490,lorca=15,basin=11,compare=44,events=11,sources=55)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 assert sum(not t['site']for t in read('records'))==43
 assert sum(not t['oid']for t in read('decrees'))==122
 assert [(t['candidate'],t['within1000'],t['within5000'])for t in read('windows')if int(t['within5000'])]==[('L41','8','12')]
 assert not any(max(float(t['listed_m']),float(t['unlisted_m']))<=5000 for t in read('pairs'))
 payload={}
 omit={'records':set('source reference treatment east north screen province published_lon published_lat istat map_sheet'.split()),
   'history':{'sha256','characters','code'},'types':{'code','kind'},'halite':{'file'},'decrees':{'utc_ms'}}
 for k in counts:
  if k in ('minerals','review','nearest','pairs','sources','checks'):continue
  a=read(k)
  fields=[h for h in a[0]if h not in omit.get(k,set())]
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['links']={Path(t['file']).name:t['url']for t in read('sources')}
 payload['links'].update(paper='https://ajsonline.org/article/65515.pdf',attachment='https://ajsonline.org/article/65515-the-major-ion-composition-of-cenozoic-seawater-the-past-36-million-years-from-fluid-inclusions-in-marine-halite/attachment/143976.pdf')
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-GeMMA.json',b)
 print('GeMMA reader',len(b),'bytes',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-GeMMA*')if p.suffix in ('.csv','.json')}==manifest['gemma_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-GeMMA.json').read_bytes().strip())==1
 assert {k for k in rows if k.startswith('GMA-')}=={t['site']for t in read('records')if t['site']}
 for t in read('records'):
  if not t['site']:continue
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],t['country']]==r[2:4]
  assert t['material']==', '.join(v for v in r[4:6]if v),(t['oid'],r[4:6],t['material'])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

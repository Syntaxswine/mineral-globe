"""Rwanda and Burundi site evidence, mineral reactions and fluids. See Vugg-Tarn.md."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,io,json,hashlib,math,re,sys,subprocess
from yukon import table,sha,blob
from ghat import distance
from rift import spatial
root=Path('../..')
d=Path('lode115')
def read(k):return table('Tarn-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Tarn-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def urls():return json.loads((d/'urls.json').read_bytes())if (d/'urls.json').exists()else {Path(r['file']).name:r['url']for r in read('sources')}
def clean(s):return ' '.join(str(s).split())if s is not None else ''
def fingerprint(a):return sha(json.dumps(a,separators=(',',':'),ensure_ascii=False,default=str).encode())
PLACE={'BDI0024':'AFR-BDI003','RWA0036':'AFR-RWA027'}
import pdfplumber,shapely as sh
from pypdf import PdfReader,PdfWriter
from pyproj import Geod
from functools import lru_cache
geod=Geod(ellps='WGS84')
@lru_cache(None)
def bounds(k):
 t=json.loads((d/(k+'.geojson')).read_bytes())['features']
 assert len(t)==int(json.loads((d/(k+'.json')).read_bytes())['admUnitCount'])
 ids=[v['properties']for v in t]
 return sh.STRtree([sh.geometry.shape(v['geometry'])for v in t]),ids
def unit(k,x,y):
 tree,ids=bounds(k)
 return [ids[j]for j in tree.query(sh.Point(x,y),predicate='within')]
def mark(k,x,y):return '|'.join(t['shapeName']for t in unit(k,x,y))
RWA={'L':('rlo2',102,107,'Nyabarongo Lower','VI.3'), 'U':('rup2',93,97,'Nyabarongo Upper','VII.3'),'A':('rak',83,85,'Akagera Upper','IV.2')}
def grid(k,a,b,rotate=False):
 path=d/(k+'.pdf')
 if rotate:
  f=PdfWriter()
  q=PdfReader(path)
  for j in range(a,b+1):f.add_page(q.pages[j-1].rotate(90))
  path=io.BytesIO()
  f.write(path)
 with pdfplumber.open(path,pages=None if rotate else range(a,b+1))as doc:
  for j,pg in enumerate(doc.pages,a):
   if not rotate:
    yield j,pg.extract_tables()
    continue
   tb=pg.find_tables()[-1]
   xs=sorted({round(x[0])for x in tb.cells})+[tb.bbox[2]]
   ys=[r.bbox[1]for r in tb.rows]+[tb.bbox[3]]
   yield j,[pg.extract_table({'horizontal_strategy':'explicit','vertical_strategy':'explicit','explicit_horizontal_lines':ys,'explicit_vertical_lines':xs})]
def names(s):
 return clean(re.sub(r'(?<=[a-zA-Z])\n(?=[a-z])','',s or ''))
def rwanda():
 rows=[]
 for code,(src,a,b,basin,annex)in RWA.items():
  serial=int(code!='L')
  for j,tabs in grid(src,a,b,code=='A'):
   for raw in tabs[-1 if code=='A'else 0]:
    if not clean(raw[0]).isdigit():continue
    v=list(map(clean,raw))
    n,left,right=v[:3];assert int(n)==serial,(j,n,serial)
    serial+=1
    z=4+int(code=='U')
    dis,sector,cell,name=map(names,raw[z:z+4]);material=v[z+4]
    assert not any(v[z+5:]) and name and (material or code=='A'and n=='31'),(j,n,raw)
    lon,lat=map(float,(left,right))
    assert not mark('RWA2',lat,lon)
    admin=mark('RWA2',lon,lat);sub=mark('RWA3',lon,lat)
    fields=[c for c in ('Cassiterite','Coltan','Wolfram','Gold')if c.lower()in material.lower()]
    assert fields or (code=='A'and n=='31'and not material),(j,n,material)
    hold=''if admin.lower()==dis.lower()else 'District conflict'
    rows.append(dict(key='RMP-'+code+n.zfill(3),country='Rwanda',name=name,basin=basin,annex=annex,file=src+'.pdf',page=j,
       serial=n,latitude_column=left,longitude_column=right,lon=lon,lat=lat,district=dis,sector=sector,cell=cell,
       district_check=admin,sector_check=sub,company_id=v[4]if z==5 else '',mine_type=material,commodities=', '.join(fields),hold=hold,row_sha256=fingerprint(raw)))
 print('Rwanda',len(rows),Counter(r['hold']for r in rows),len({(r['lon'],r['lat'])for r in rows}))
 print([(r['key'],r['name'],r['district'],r['district_check'])for r in rows if r['hold']][:12])
 spatial(rows)
 save('rwanda',rows)
issues=['bb0','bb1','bb2','bb3','bb5','bb6','bb7']
def textpages(path):
 return subprocess.check_output(['pdftotext','-layout',path,'-'],stderr=subprocess.DEVNULL).decode().split('\f')
def orders(k):
 pages=textpages(d/(k+'.pdf'))
 groups=[]
 for j,t in enumerate(pages,1):
  for n,l in enumerate(t.splitlines(),1):
   if re.search(r'Longitude\s+(Es|Latitude)',l,re.I):
    groups.append(dict(page=j,line=n,col=l.lower().index('longitude'),raw=[],ll=l))
   if re.search(r'(?:29|30)\s*°|(?<!\w)[A-Z01]\s+(?:29|30)\D.*?0?[234]\s*°',l):
    assert groups and j-groups[-1]['page']<=1
    groups[-1]['raw'].append((j,n,l))
 return groups
degpat=r'(\d{1,2})\s*°\s*(\d{1,2})\s*[\x27’′‘]\s*(\d{1,2}(?:[.,]\s*\d+)?)\s*(?:"|”|″|’’|\x27\x27)'
pointpat=re.compile(r'(?<!\w)([A-Z])\s+'+degpat+r'\s+'+degpat)
def vertices(g):
 v=[];bad=[]
 for j,n,l in g['raw']:
  if not pointpat.search(l)or len(pointpat.findall(l))!=len(re.findall(r'(?:29|30)\s*°',l)):
   bad.append((j,n,l));continue
  for hit in pointpat.finditer(l):
   z,*parts=hit.groups()
   def angle(i):
    a,b,c=[float(u.replace(',','.').replace(' ',''))for u in parts[i:i+3]]
    return round(a+b/60+c/3600,9)if b<60 and c<60 else 0
   v.append((z,angle(0),-angle(3),clean(hit[0]),j,n))
 v.sort()
 return v,bad

def gloss(material):
 t=material.upper().replace('É','E').replace(' ','').replace('-','').replace("'","’")
 fields={'MOELLON':'Rubble stone','GRAVIER':'Gravel','GRAVELEUX':'Lateritic gravel','LATERITE':'Laterite','SABLE':'Sand','ARGILE':'Clay','TERREROUGE':'Red earth','L’OR':'Gold','COLTAN':'Coltan','COLOMBOTANTALITE':'Coltan','CASSITERITE':'Cassiterite','WOLFRAMITE':'Wolframite','GALENE':'Galena','CALCAIRE':'Limestone','PIERRESÀCHAUX':'Lime stone'}
 out=', '.join(v for k,v in fields.items()if k in t)
 assert out,t
 return out
def burundi():
 groups={k[-1]+'-'+str(i):g for k in issues for i,g in enumerate(orders(k),1)}
 assert len(groups)==134
 groups['5-16']['raw']+=groups.pop('5-17')['raw']
 rows=[];corners=[]
 for i,r in enumerate(read('orders'),1):
  key='BAQ-'+str(i).zfill(3)
  g=groups.pop(r['ref'])
  v,b=vertices(g)
  for z,x,y,t,j,n in v:
   corners.append(dict(key=key,file=r['file'],page=j,line=n,vertex=z,dms=t,lon=x or '',lat=y or '',rejected_sha256=''))
  for j,n,l in b:
   corners.append(dict(key=key,file=r['file'],page=j,line=n,vertex='',dms='',lon='',lat='',rejected_sha256=sha(l.encode())))
  letters=''.join(u[0]for u in v)
  x=y=pr=co=ha=h=''
  if b or not v or any(not(28<a<32 and -5<c<-2)for _,a,c,*_ in v):h='Coordinate format or range'
  elif r['hm']or len(v)<3:h='Line or incomplete extent'
  elif letters!='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[:len(v)]:h='Corner sequence unresolved'
  else:
   poly=sh.Polygon([(a,c)for _,a,c,*_ in v])
   if not poly.is_valid or len(set(poly.exterior.coords))!=len(v):h='Invalid perimeter'
   else:
    ha=round(abs(geod.geometry_area_perimeter(poly)[0])/1e4,5)
    p=poly.representative_point()
    x,y=round(p.x,8),round(p.y,8)
    assert poly.contains(sh.Point(x,y))
    pr=mark('BDI1',x,y);co=mark('BDI2',x,y)
    if not .9<=ha/float(r['ha'])<=1.10:h='Area differs by over 10%'
    elif pr.upper()!=r['province']:h='Province unresolved'
    elif co.upper()!=r['commune'].upper():h='Commune unresolved'
  rows.append(dict(key=key,country='Burundi',**r,page=g['page'],line=g['line'],letters=letters,rejected_lines=len(b),calculated_ha=ha,
    lon=x,lat=y,province_check=pr,commune_check=co,commodities=gloss(r['material']),hold=h,table_sha256=fingerprint(g)))
 assert not groups
 spatial(rows)
 print('Burundi',len(rows),Counter(t['hold']for t in rows),len(corners))
 save('burundi',rows);save('vertices',corners)

related=['RWA2.json','RWA3.json','BDI1.json','BDI2.json']
minefiles=[x+'.pdf'for x in issues+['rlo2','rup2','rak','bb4','rw18','rw24','bd18','bd24','gak']]+related+[x.replace('.json','.geojson')for x in related]
def position(t,shared):
 if t['key'].startswith('BAQ'):return 'Permit interior · working location unresolved'
 return 'Survey · east first despite headings'+(' · shared point'if t['key']in shared else '')+(' · check sector'if t['sector'].casefold()!=t['sector_check'].casefold()else '')
def occurrences_shared(rows):
 count=Counter((r['lon'],r['lat'])for r in rows)
 return {r['key'] for r in rows if count[r['lon'],r['lat']]>1}
def register(put,links):
 paths=urls()
 for key in minefiles:links['lode115/'+key]=paths[key]
 rows=read('rwanda');shared=occurrences_shared(rows)
 for t in rows+read('burundi'):
  if t['hold']:continue
  rw=t['key'].startswith('RMP')
  if rw:
   area=t['district'];name=t['name'];when='REMA · '+t['basin']+' · 2020';status='Mine list · 2020 plan';loc=t['annex']+' · no. '+t['serial']
  else:
   area=t['province'];name=t['name']+' · '+t['order'];when='Bulletin officiel du Burundi · '+t['issue'];status='Historical extraction permit · '+t['issue'][-4:];loc='Order '+t['order']
  put(t['key'],t['key'][:3],float(t['lon']),float(t['lat']),t['country'],area,name,status,t['commodities'],'','Mine listing'if rw else'Permit area',paths[t['file']]+'#page='+t['page'],t['mine_type']if rw else t['material'],
      file='lode115/'+t['file'],position=position(t,shared),locator='PDF '+t['page']+' · '+loc,dated=when)

def patterns():
 from itertools import combinations
 pairs=table('Karoo-pairs')
 q=[];windows=[];proof=[]
 trio='Microcline | Muscovite | Quartz'
 for a in table('Rutile-windows'):
  here=[];reps=defaultdict(list)
  for r in pairs:
   if r['area']!=a['key']:continue
   def parent(n):return n.split(', ',1)[1]
   left,right=map(parent,(r['left'],r['right']))
   same=left==right
   triples=[' | '.join(t)for t in combinations(sorted(r['shared'].split(' | ')),3)]
   assert len(triples)==math.comb(int(r['common']),3)
   t=dict(key=r['key'],area=r['area'],focus=a['focus'],metres=r['metres'],report=r['report'],left=r['left'],right=r['right'],left_parent=left,right_parent=right,
      within=int(same),shared=r['shared'],trio=int(trio in triples),gap=abs(int(r['a_only'])-int(r['b_only'])),extra=int(r['a_only'])+int(r['b_only']))
   if same and r['report']=='contrast':
    for k in triples:reps[k].append(t)
   here.append(t);q.append(t)
  def groups(rows):return sorted({r['left_parent']for r in rows})
  inside=[t for t in here if t['within']]
  x=[t for t in inside if t['report']=='contrast']
  exact=[t for t in x if not t['extra']]
  common=[t for t in inside if t['trio']]
  cx=[t for t in x if t['trio']]
  rank=sorted(reps,key=lambda k:(-len(groups(reps[k])),-len(reps[k]),k))
  repeat=[k for k in rank if len(groups(reps[k]))>1]
  for k in repeat:
   for p in groups(reps[k]):
    z=[t for t in reps[k]if t['left_parent']==p]
    proof.append(dict(key=a['key']+'-'+str(len(proof)+1),area=a['key'],focus=a['focus'],minerals=k,parent=p,pairs=len(z),examples='|'.join(t['key']for t in z)))
  windows.append(dict(key=a['key'],place=a['place'],focus=a['focus'],pairs=len(here),contrasts=a['contrasts'],within=len(inside),different=len(x),
      parents=len(groups(x)),combos=len(reps),repeated=len(repeat),top=rank[0]if rank else '',max_groups=len(groups(reps[rank[0]]))if rank else 0,
      both=sum(t['report']=='both listed'for t in common),neither=sum(t['report']=='both unlisted'for t in common),changed=len(cx),trio_parents=len(groups(cx)),exact=len(exact),
      examples='|'.join(t['key']for t in x),clean='|'.join(t['key']for t in exact)))
 assert len(q)==566 and len(windows)==54
 for k in ['within','different','repeated','both','neither','changed','exact']:print(k,sum(t[k]for t in windows))
 print('replicates',[(t['key'],t['repeated'],t['max_groups'],t['changed'],t['both'],t['neither'])for t in windows if t['repeated']],len(proof))
 save('pairs',q);save('windows',windows);save('repeat',proof)

def fluids():
 from decimal import Decimal as D
 def value(x):return D(x.replace(',','.'))
 data=[];samples=[]
 meta=json.loads((d/'ub.json').read_bytes())
 assert meta['checkSum']['value']=='8c3341d7ef350bff6ff429970c5cb9d7'
 print('Served PDF vs catalogue',hashlib.md5((d/'gak2.pdf').read_bytes()).hexdigest(),meta['checkSum']['value'])
 pages=textpages(d/'gak2.pdf')
 for page,spans in [(126,[(7,1,'P'),(8,2,'P'),(19,2,'S'),(22,3,'S')]),(127,[(3,1,'P'),(7,1,'PS'),(12,1,'S'),(15,2,'PS'),(19,2,'S'),(20,3,'PS'),(24,3,'S')])]:
  j=0
  for n,line in enumerate(pages[page-1].splitlines(),1):
   if not re.match(r'^\s*(GASH|GASA|GAKA|GOMV|MASE|NTOBO)\b',line):continue
   j+=1
   p=re.search(r'\b([LV]c(?:-w(?:-s)?)?)\s+',line)
   assert p,(page,n,line)
   name=clean(re.split(r'\s+(?:Type\b|PS?\b|S\b)',line[:p.start()])[0])
   vals=line[p.end():].split()
   a,b,c,e,f,g=vals
   z,kind,origin=next(t for t in spans if t[0]>=j)
   assert (g in ('⁎','*'))==(kind==1)
   gas=value(a)+value(b)
   bulk=sum(value(i)for i in vals[2:] if i not in ('⁎','*'))
   # Exact decimal sums. A final decimal per term allows 0.1 / 0.2 point rounding margins.
   note=[]
   if abs(gas-100)>value('0.1'):note.append('Check volatile sum')
   if kind==1:note.append('Starred salt · incomplete')
   elif abs(bulk-100)>value('0.2'):note.append('Check overall sum')
   if not value(b):note.append('N₂ printed zero')
   data.append(dict(key=f'G{page-121}-{j:02}',host='Bastnaesite'if page==126 else 'Quartz (Raman)',page=page,table=page-121,row=j,line=n,
      inclusion=name,kind=kind,origin=origin,subtype=p[1],gas_CO2=a,gas_N2=b,gas_sum=str(gas),total_H2O=c,total_CO2=e,total_N2=f,total_NaCl=g,shown_sum=str(bulk),
      audit=' · '.join(note),row_sha256=sha(line.encode())))
  assert j==spans[-1][0],(j,page)
 for n,line in enumerate(pages[119].splitlines(),1):
  if re.match(r'^\s*(GASA|MURA|KIVU)\b',line):
   parts=line.split()
   if len(parts)==5:parts.append('')
   a,b,c,e,f,g=parts
   samples.append(dict(key=a+'-'+b,sample=a+' '+b,host=c,carbon13_PDB=e,oxygen18_SMOW=f,difference=g,page=120,table=4,line=n,row_sha256=sha(line.encode())))
 assert len(samples)==7
 print('Raman',Counter(r['audit']for r in data))
 save('gas',data);save('isotopes',samples)
 pages=textpages(d/'mix.pdf')
 traces=[];thermal=[]
 for table_id,num,lo,hi in [(4,52,54,55),(5,63,55,56),(6,43,57,58),(7,41,58,59)]:
  j=0
  for page in range(lo,hi+1):
   for n,line in enumerate(pages[page-1].splitlines(),1):
    if not re.match(r'^\s*\d{1,2}\s+\d\d\s+',line):continue
    if page==lo and table_id in (5,7) and not j and int(line.split()[0])!=1:continue
    j+=1
    a,b,*v=line.split()
    assert int(a)==j,(table_id,j,n,line)
    fields='TmCO2 Tfm TmIce TmClath ThCO2 ThTot NaCl_mass_pct'if table_id<6 else 'Na_wt K_wt Li_ppm Rb_ppm Sr_ppm Sn_ppm Cs_ppm W_ppm'
    assert all(i in ('n.o.','n.d.')or re.fullmatch(r'<?-?\d+(?:\.\d+)?',i) for i in v),(table_id,j,v)
    row=dict(key=f'R{table_id}-{j:02}',host='Magmatic quartz'if table_id%2==0 else'Metamorphic quartz',page=page,table=table_id,name=a,line=n,
        **{('Vgas'if table_id<6 else'spot_um'):b},**dict(zip(fields.split(),v,strict=True)),row_sha256=sha(line.encode()))
    (thermal if table_id<6 else traces).append(row)
    if j==num:break
  assert j==num,(table_id,j)
 print('Rwanda fluids',len(thermal),len(traces),sum(v.startswith('<')for t in traces for v in map(str,t.values())))
 save('thermal',thermal);save('trace',traces)

def joint():
 # One vote per unordered pair, aligned across the three focus windows.
 groups=defaultdict(dict)
 src={r['key']:r for r in table('Karoo-pairs')}
 for r in read('pairs'):
  if r['within']==r['trio']=='1':
   area,i,j=r['key'].split('-')
   groups[tuple(sorted((i,j),key=int))][area]=r
 rows=[]
 for (i,j),ts in groups.items():
  assert sorted(ts)==['L01','L06','L34']
  signs=[];nonfocus=set();names={};sides={}
  for k in sorted(ts):
   t=ts[k];_,a,b=t['key'].split('-')
   names.update({a:t['left'],b:t['right']})
   signal={'both listed':'Both','both unlisted':'Neither','contrast':'A'if i==a else 'B'}[t['report']]
   signs.append(signal)
   r=src[t['key']]
   nonfocus.add(int(t['extra'])+int(t['report']=='contrast'))
   for label,count,code in [('a','a_only',a),('b','b_only',b)]:
    sides.setdefault(code,set()).add(int(r[count])+int(signal==('A'if code==i else'B')))
  assert len(nonfocus)==1 and all(len(h)==1 for h in sides.values())
  a,b=[sides[code].pop() for code in (i,j)]
  assert a+b==nonfocus.pop()
  left=signs.count('A');right=signs.count('B');n=left+right
  mode='Split'if left and right else 'Together'if n>1 else 'Single'if n else 'No contrast'
  rows.append(dict(key='D'+i+'-'+j,first=i,second=j,A=names[i],B=names[j],parent=t['left_parent'],metres=t['metres'],
    zircon=signs[0],monazite=signs[1],spessartine=signs[2],mode=mode,other_A=a-left,other_B=b-right,
    **{k:ts[k]['key']for k in sorted(ts)}))
 print('Aligned',Counter(t['mode']for t in rows),len({t['parent']for t in rows}),len({c for t in rows for c in [t['first'],t['second']]}))
 print('Clean',[(t['key'],t['mode'])for t in rows if t['mode']!='No contrast'and not t['other_A']+t['other_B']])
 save('aligned',rows)
def licence():
 pages=textpages(d/'bb4.pdf')
 rows=[]
 for n in (57,58):
  for h,l in enumerate(pages[n-1].splitlines(),1):
   for match in pointpat.finditer(l):
    t=clean(match[0])
    z,x,y,*_=vertices({'raw':[(n,h,t)]})[0][0]
    rows.append(dict(vertex=z,page=n,line=h,raw=t,lon=x,lat=y))
 assert ''.join(r['vertex']for r in rows)=='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
 poly=sh.Polygon([(r['lon'],r['lat'])for r in rows])
 assert poly.is_valid and abs(geod.geometry_area_perimeter(poly)[0]/1e6+39.10282)<.00001
 older={r['site']:r for r in table('Kafubu-africa')}
 def xy(r):return float(r['lon']),float(r['lat'])
 assert poly.contains(sh.Point(*xy(older[PLACE['BDI0024']])))
 assert distance(*xy(older[PLACE['RWA0036']]),*xy(next(t for t in read('rwanda')if t['key']=='RMP-L006')))==99.6
 save('gakara',rows)

def readings():
 rows=[]
 def entry(key,place,tag,file,page,locator,observed,interpret,limit):
  rows.append(dict(key=key,place=place,tag=tag,file=file,page=page,locator=locator,observed=observed,interpretation=interpret,limit=limit))
 def ga(key,place,locator,obs,guess,limit,page=11):entry(key,place,'Gakara','gaart.pdf',page,locator,obs,guess,limit)
 ga('GOMV','GOMV','Fig. 10A','Bastnaesite ore cuts an older quartz vein.','At least one quartz vein predates this ore.','The proposed age of that quartz is tentative. The vein is not automatically generation 1 in the ore chart.',10)
 ga('KIV','KIV','Fig. 10B and 11A','Quartz fills holes in deformed bastnaesite. Monazite and quartz veinlets cross the crystals.','A later fluid reached the earlier crystals.','The photographs do not identify a particular trapped fluid or date every quartz grain.')
 ga('GASH','GASH','Fig. 10D and 11B','The authors identify monazite replacing bastnaesite. A section also shows brecciated ore.','A replacement front provides relative timing.','A sample prefix alone cannot link the replacement to a particular inclusion.',10)
 ga('NYARU','NYARU','Fig. 11D · SEM','Monazite replaces bastnaesite beside a microvein with quartz and goethite.','The older substrate remains visible next to the product.','The micrograph does not order every accompanying mineral or identify the fluid composition.')
 ga('Rhabdophane','Rhabdophane','Fig. 11E and p. 12','Needles grow around quartz and replace both bastnaesite and monazite.','This requires pre-existing substrates.','The caption does not supply a locality code for E or order the two substrates.')
 ga('GASA','GASA','Fig. 11F and p. 12','Cerianite locally replaces bastnaesite or Ce-rich monazite. La-rich monazite occurs at the rim.','The authors allow La-rich growth during or after cerianite formation.','Do not impose a strict order on overlapping growth. No link to a specific GASA Raman row.')
 ga('Stages','Three proposed stages','Fig. 12 and p. 12','The authors distinguish early bastnaesite ore with quartz, a monazite and quartz alteration stage, then cerianite, La-rich monazite and rhabdophane.','They infer oxidation for the last assemblage and suggest lateritization as one possibility.','The chart combines samples. Dashed segments and overlapping stages cannot define one total sequence.')
 entry('Rainbow','Gakara project','Gakara','gak.pdf',47,'Plate 6 and accompanying text','Monazite occurs along margins and inside bastnaesite. Fractures contain quartz and monazite.','The 2020 technical report proposes secondary alteration.','This account may reuse the same evidence. Do not count it as an independent replication.')
 entry('Ljosland','Ljoslandsåsen','Iveland','lj.html','','NGU 597-3 · 1964 summary','Several small workings had become a contiguous excavation along roughly 200 m of visible vein. Håland was about 50 m away.','Openings can coalesce. The observer saw no direct connection with Håland.','The account does not assign MED numbers. Lack of a visible link does not establish separation underground.')
 entry('Ertveit','Ertveit II','Iveland','bv.pdf',38,'BV 429 · no. 25 and plan on PDF 39','A two-level working about 200 m southwest of the farm aligns with a roadside quartz quarry.','The survey saw no visible connection along strike.','Do not equate Ertveit II with Æretveit 4 or 5. Alignment alone does not identify a continuous vein.')
 entry('Gakara','Gakara Mine','Mine history','bb4.pdf',57,'2017 convention · A–Z across PDF 57–58','The 2018 USGS Rainbow point lies inside the official 26-corner perimeter. WGS84 gives 39.103 km² against 39 printed.','Link BDI0024 to AFR-BDI003 at project scale. The later table names the subsidiary and flags inactivity.','The 2020 report rounds coordinates to hundredths. Use the convention for this check. No pit assignment or present production inferred.')
 entry('Nyakabingo','Nyakabingo Mine','Mine history','rw24.pdf',9,'USGS 2024 · tungsten row','The same tungsten mine name and district occur in 2018. Nyakabingo 1 in the 2020 plan is 99.6 m from the older point in Shyorongi.','Link RWA0036 to AFR-RWA027 at operation scale. Keep Eurotrade and Trinity Metals under their own dates.','No transfer date inferred. Nyakabingo 2 in Gasabo reports cassiterite. Do not fold that record into this tungsten mine.')
 entry('Bukuka','Bukuka · galena','Source trail','bkc.pdf',10,'Litvinenko and Sotskaya · Russian references and English list on PDF 12','The references give Ontoev, Nissenbaum and Organova, Geokhimiya 5 (1960), pp. 414–426. The Russian title concerns Ag and Bi in galena.','This narrows retrieval of the original. The English list prints RbS where the Russian title has PbS.','Only the citation is verified. A galena article cannot identify Buk-4 quartz, accession 3/56 or pit 18 without a sample concordance.')
 save('evidence',rows)

def cell_check():
 # Re-read ruling lines and cells apart from the Poppler text parser.
 mix=read('thermal')+read('trace')
 n=0
 with pdfplumber.open(d/'mix.pdf',pages=list(range(54,60)))as pdf:
  for p in pdf.pages:
   for t in p.extract_tables():
    if len(t)<=10:continue
    for r in t:
     fields=[v.replace(' ','') for v in r if v]
     if not fields or not fields[0].isdigit():continue
     rec=mix[n];n+=1
     keys='name Vgas TmCO2 Tfm TmIce TmClath ThCO2 ThTot NaCl_mass_pct'if int(rec['table'])<6 else 'name spot_um Na_wt K_wt Li_ppm Rb_ppm Sr_ppm Sn_ppm Cs_ppm W_ppm'
     assert str(p.page_number)==rec['page'] and fields==[rec[k]for k in keys.split()],(rec['key'],fields)
 assert n==len(mix)
 gas=read('gas')
 with pdfplumber.open(d/'gak2.pdf',pages=[126,127])as pdf:
  n=0
  for p in pdf.pages:
   kind=origin=''
   for r in p.extract_table()[2:]:
    a,b,c,*z=map(clean,r)
    kind=b or kind;origin=c or origin
    item=gas[n];n+=1
    observed=[a,kind,origin,*z]
    expected=[item['inclusion'],'Type '+item['kind'],item['origin']]+[item[k]for k in 'subtype gas_CO2 gas_N2 total_H2O total_CO2 total_N2 total_NaCl'.split()]
    assert str(p.page_number)==item['page']and observed==expected,(item['key'],observed,expected)
 assert n==len(gas)
 print('Independent PDF cell check',len(mix),len(gas))

def sources():
 paths=urls()
 records=[];pages=[]
 def put(file,scope,ns=()):
  path=d/file
  b=path.read_bytes()
  records.append(dict(file=path.as_posix(),url=paths[file],bytes=len(b),sha256=sha(b),scope=scope))
  if ns:
   text=textpages(path)
   for n in sorted(set(ns)):
    s=text[n-1];pages.append(dict(file=file,page=n,chars=len(s),sha256=sha(s.encode())))
 for k in related:
  for file in (k,k.replace('.json','.geojson')):put(file,'geoBoundaries · administrative comparison')
 for src,a,b,basin,annex in RWA.values():put(src+'.pdf',basin+' · '+annex,[1,*range(a,b+1)])
 for k in issues:
  f=k+'.pdf'
  ns=[int(t['page'])for t in read('burundi')+read('vertices')if t['file']==f]
  put(f,'Bulletin officiel du Burundi · order and coordinates',[x for n in ns for x in range(max(1,n-2),n+1)])
 for k,ns,scope in [('bb4',[57,58],'Gakara perimeter'),('gak',[1,30,47],'2020 technical report'),('bd18',[3],'USGS Burundi'),('bd24',[6],'USGS Burundi'),('rw18',[4],'USGS Rwanda'),('rw24',[3,9],'USGS Rwanda'),
 ('gaart',[1,10,11,12],'Ntiharirizwa et al. · Minerals 8, 394 (2018)'),('bkc',[1,10,12],'Bukuka reference only'),('dob',[10],'Galena citation · check initials'),
 ('bv',[1,38,39],'Ertveit II · NGU 667'),('mix',[1,15,16,19,20,21,22,32,*range(54,60)],'Van Daele et al. · Glasgow manuscript')]:
  put(k+'.pdf',scope,ns)
 put('lj.html','NGU 597-3 · public summary')
 put('ub.json','Bitstream metadata · file fingerprint mismatch')
 def stable(b):return re.sub(rb'/ID\s*\[\s*<[A-Fa-f0-9]+>\s*<[A-Fa-f0-9]+>\s*\]',b'/ID[]',b)
 for f in ('gak2.pdf','ubcopy.pdf','ubalt.pdf'):
  put(f,'2019 dissertation · served copy · compare /ID',[1,2,68,69,115,119,120,123,124,125,126,127,128,130]if f=='gak2.pdf'else [])
  assert stable((d/f).read_bytes())==stable((d/'gak2.pdf').read_bytes())
 save('sources',records);save('pages',pages)
 print('Sources',len(records),len(pages))
counts={"windows":54,"aligned":52,"pairs":566,"evidence":13,"gas":46,"isotopes":7,"thermal":115,"trace":84,"rwanda":235,"burundi":133}

def balance():
 # Strip the focus before counting differences in each window. In the joint screen strip all three.
 rows=[]
 base={t['key']:t for t in table('Karoo-pairs')}
 pairs=read('pairs')
 for t in read('windows'):
  selected=[p for p in pairs if p['area']==t['key']and p['within']=='1']
  for n in (0,1,2,3,4,5):
   keep=[p for p in selected if abs(int(base[p['key']]['a_only'])-int(base[p['key']]['b_only']))<=n]
   matched=[p for p in keep if p['report']=='contrast']
   rows.append(dict(area=t['key'],excluded=t['focus'],max_difference=n,pairs=len(keep),contrasts=len(matched),together='',split='',examples='|'.join(p['key']for p in matched)))
 for n in range(1+max(abs(int(r['other_A'])-int(r['other_B'])) for r in read('aligned'))):
  keep=[r for r in read('aligned')if abs(int(r['other_A'])-int(r['other_B']))<=n]
  matched=[p for p in keep if p['mode']!='No contrast']
  rows.append(dict(area='Joint',excluded='Zircon, Monazite-(Ce), Spessartine',max_difference=n,pairs=len(keep),contrasts=len(matched),
   together=sum(r['mode']=='Together'for r in keep),split=sum(r['mode']=='Split'for r in keep),examples='|'.join(p['key']for p in matched)))
 save('balance',rows)
 print('Equal lists',sum(r['pairs']for r in rows if r['area']!='Joint'and not r['max_difference']),sum(r['contrasts']for r in rows if r['area']!='Joint'and not r['max_difference']))

def build(original=False):
 if original:
  rwanda();burundi();licence();fluids();cell_check();sources()
 readings();patterns();joint();balance()
 assert len(read('orders'))==133 and len(read('gakara'))==26
 assert len(read('repeat'))==132 and len(read('balance'))==338
 assert len(read('sources'))==34 and len(read('pages'))==287
 assert len(read('vertices'))==801 and sum(bool(t['vertex'])for t in read('vertices'))==709
 assert {r['key']:r['gas_sum']for r in read('gas')if 'Check' in r['audit']}=={'G5-09':'101.0','G6-05':'101.1','G6-06':'108.2'}
 assert Counter(r['mode']for r in read('aligned'))=={'Single':22,'Together':7,'Split':3,'No contrast':20}
 assert sum(t['site']!=''for t in read('rwanda'))==221 and sum(t['site']!=''for t in read('burundi'))==41
 assert {t['key']:int(t['max_groups'])for t in read('windows')if t['repeated']!='0'}=={'L01':8,'L06':8,'L34':6}
 files={Path(t['file']).name:t for t in read('sources')}
 assert set(minefiles)<=set(files)
 payload=dict(urls={name:t['url'] for name,t in files.items()})
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==len({t['key']for t in rows})==n,(k,len(rows),n)
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Tarn.json',b)
 print('Tarn',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Tarn*')if p.suffix in ('.csv','.json')}==manifest['tarn_audits']
 from study_pack import verify_register
 verify_register(root,'Tarn')
 sites=read('rwanda')+read('burundi')
 assert {k for k in rows if k.startswith(('RMP-','BAQ-'))}=={t['site']for t in sites if t['site']}
 for t in sites:
  if not t['site']:continue
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]==t['country'] and r[4]==t['commodities'],(k,r[3:5],t['commodities'])
  assert bool(r[4])==(k!='RMP-A031'),k
  v=data['regional'][k]
  assert v['source']==k[:3]and v.get('primary','')==t['commodities'],k
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

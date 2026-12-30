"""Rebuild the Pennine sample, mixing, figure, and historical location checks."""
from pathlib import Path
from decimal import Decimal as D
from fractions import Fraction as F
from collections import Counter,defaultdict
from fells import d,root,save,read,sha
import csv,hashlib,json,sys,io,math,re,gzip,subprocess,zipfile
import xml.etree.ElementTree as ET
import britpits
def table(k):
 with (root/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
scenario='reactivated_fluorite_vein'
def interval(v):
 half=D(5).scaleb(D(v).as_tuple().exponent-1)
 return D(v)-half,D(v)+half
def check(a,b,c):
 amin,amax=interval(a);bmin,bmax=interval(b);cmin,cmax=interval(c)
 return cmin<=amax/bmin and cmax>=amin/bmax
def model():
 rows=[r for r in table('broth-audit')if r['scenario']==scenario]
 assert len({r['revision']for r in rows})==1
 v={r['initial_field']:r['model_value']for r in rows}
 assert (v['K'],v['Cl'],v['Na'])==('15','200','80')
 return F(v['Cl'])/F(v['Na']),F(v['K'])/F(v['Na'])
def coords(t):
 return F(t['Cl'])/F(t['Na']),F(t['K'])/F(t['Na'])
def langdon_share(group,cx,ky):
 # A bounded optimum with three equality constraints has at most three positive weights.
 # Include zero weights so optima on an edge are also counted.
 from itertools import combinations
 def cross(x,y,u,v):return x*v-y*u
 ref=next(r for r in group if str(r['id'])=='39')
 x,y=coords(ref)
 feasible=[]
 for a,b in combinations([t for t in group if t is not ref],2):
  p,q=coords(a);u,v=coords(b)
  det=cross(p-x,q-y,u-x,v-y)
  if not det:continue
  s=cross(cx-x,ky-y,u-x,v-y)/det
  t=cross(p-x,q-y,cx-x,ky-y)/det
  w=1-s-t
  if min(s,t,w)<0:continue
  assert w*x+s*p+t*u==cx and w*y+s*q+t*v==ky
  feasible.append((w,int(a['id']),int(b['id']),s,t))
 return min(feasible),max(feasible),len(feasible)
def check_langdon(group,cx,ky):
 # After the omission test established that every feasible mixture needs row 39,
 # enumerate the possible three-row endpoints, then certify with two linear bounds.
 low,high,n=langdon_share(group,cx,ky)
 assert n==266 and low[:3]==(F(375448949,1747215064),21,45)
 assert high[:3]==(F(294006509,757596360),19,45)
 rows={int(r['id']):r for r in group}
 for bound,direction,(a,b,c) in [(low,-1,(-1044604,-68808,10210584)),(high,1,(10932,-117432,10251144))]:
  # The signed distance from the line through the two other endpoints, in
  # units of the Langdon distance. Derive directly from unrounded mass inputs.
  def height(row):
   na=F(row['Na'])
   return (a*na+b*F(row['Cl'])+c*F(row['K']))/na
  base=height(rows[39])
  assert (a+b*cx+c*ky)/base==bound[0]
  assert {i for i,r in rows.items()if height(r)==0}==set(bound[1:3])
  assert all(direction*height(r)/base>=0 for i,r in rows.items()if i!=39)
 print('Sodium share from Langdon barite',float(low[0]),float(high[0]))
def ratio_study():
 pts=table('Pennines')
 assert len(pts)==85
 cx,ky=model()
 old={(r['locator'],r['numerator']):r for r in table('broth-ratios') if r['scenario']==scenario}
 assert len(old)==68
 rows=[]
 for i,t in enumerate(pts,1):
  x,y=coords(t)
  for k in ('Na','Cl'):
   assert check(t[k],t['Br'],t[k+'_over_Br'])
  eligible=t['study']=='PennineAlston' and t['host']!='quartz'
  if eligible:
   for key,val in (('K',y),('Cl',x)):
    source=old.pop((t['locator'],key))
    assert source['host']==t['host'] and abs(float(val)-float(source['reported_ratio']))<1e-10
  # µg/kg as analysed. Standard atomic weights rounded for comparison to published graphics.
  def mol(k,mass):return round(float(t[k])/float(t['Br'])*79.904/mass,4)
  rows.append(dict(id=i,locator=t['locator'],sample=t['sample'],host=t['host'],grid=t['grid'],site=t['locality'],
    Na=t['Na'],K=t['K'],Cl=t['Cl'],Br=t['Br'],table_NaBr=t['Na_over_Br'],table_ClBr=t['Cl_over_Br'],
    molar_NaBr=mol('Na',22.98977),molar_ClBr=mol('Cl',35.45),
    mass_KNa=round(float(y),8),mass_ClNa=round(float(x),8),above_K=int(y>ky),eligible=int(eligible)))
 assert not old and [t['id']for t in rows if t['eligible'] and t['above_K']]==[39,45]
 save('ratios',rows)
 sets={'all':[t for t in rows if t['eligible']], 'fluorite':rows[:22],
       'without39':[t for t in rows if t['eligible']and t['id']!=39],
       'without45':[t for t in rows if t['eligible']and t['id']!=45],
       'noBarite':[t for t in rows if t['eligible']and t['host']!='barite'],
       'askrigg':rows[47:59]}
 assert [len(s)for s in sets.values()]==[34,22,33,33,24,12]
 def section(a):
  # Endpoints of a vertical section of a convex hull occur on vertices or chords.
  # Fractions are shares of the sodium budget, not the volume of each fluid.
  hits=[]
  for t in a:
   x,y=coords(t)
   if x==cx:hits.append((y,t['id'],t['id'],F(1)))
   if x>=cx:continue
   for w in a:
    u,v=coords(w)
    if u<=cx:continue
    h=(u-cx)/(u-x)
    assert 0<h<1 and h*x+(1-h)*u==cx
    hits.append((h*y+(1-h)*v,t['id'],w['id'],h))
  return hits
 out=[];sensitivity=[]
 for key,group in sets.items():
  hits=section(group)
  low=min(hits)[0] if hits else None
  high,a,b,h=max(hits) if hits else (None,'','','')
  lim=lambda t:round(float(t),8)if t is not None else ''
  out.append(dict(scope=key,ids=' '.join(str(t['id'])for t in group),n=len(group),crossings=len(hits),
      KNa_high=lim(max(coords(t)[1] for t in group)),at_ClNa=lim(cx),at_low=lim(low),at_high=lim(high),
      left=a,right=b,left_Na_fraction=lim(h) if hits else '',reaches=int(bool(hits)and low<=ky<=high)))
 assert [t['reaches']for t in out]==[1,0,0,1,0,0]
 for row in sets['all']:
  hits=section([t for t in sets['all']if t!=row])
  low,high=min(hits)[0],max(hits)[0]
  sensitivity.append(dict(omitted=row['id'],low=lim(low),high=lim(high),reaches=int(low<=ky<=high)))
 assert [r['omitted']for r in sensitivity if not r['reaches']]==[39]
 check_langdon(sets['all'],cx,ky)
 grouped=defaultdict(list)
 for t in sets['all']:grouped[t['site'],t['grid']].append(t)
 assert not any(hits and min(hits)[0]<=ky<=max(hits)[0] for hits in map(section,grouped.values()))
 save('mixtures',out);save('omissions',sensitivity)
 single=[t for t in table('Pennine-fluids')if t['host']=='Fluorite']
 assert len(single)==8 and all(t['basis_conflict']=='False'and F(t['K'])/F(t['Na_ppm'])<ky for t in single)
 print('Fluorite maxima',out[1]['KNa_high'],out[1]['at_high'],'without Langdon',out[2]['at_high'],'groups',len(grouped))
 return rows
# Manually read a selection of identifiable symbol centres on the two original JPEGs.
# Store from top left. No assignment to overlapping or unlabelled fluorite growth zones.
MARKS={1:(328,178),2:(243,188),3:(192,193),4:(199,241),5:(195,221),6:(270,291),
       7:(260,279),8:(249,288),13:(270,260),14:(219,160),15:(198,230),16:(185,188),
       51:(241,264),55:(207,262),56:(203,245)}
def diagram(rows,raw):
 out=[]
 if raw:
  import pdfplumber
  from PIL import Image
  with pdfplumber.open('literature/pennine19.pdf')as pdf:
   frames={j:pdf.pages[j-1].images[0]['stream'].get_rawdata()for j in (44,45)}
   assert sha(Path('literature/pennine19.pdf').read_bytes())==sha((d/'penn.pdf').read_bytes())
  imgs={k:Image.open(io.BytesIO(x)).convert('L') for k,x in frames.items()}
  assert [v.size for v in imgs.values()]==[(577,472),(577,452)]
 for i,(x,y) in MARKS.items():
  t=rows[i-1]
  left,right=72,547
  pg,top,bottom=(44,86,421)if i<48 else (45,52,389)
  def pixel(a,b):return left+float(a)*(right-left)/1500,bottom-float(b)*(bottom-top)/1500
  cx,cy=pixel(t['molar_NaBr'],t['molar_ClBr'])
  mx,my=pixel(t['table_NaBr'],t['table_ClBr'])
  er=round(math.hypot(cx-x,cy-y),3);mass=round(math.hypot(mx-x,my-y),3)
  assert er<=2 and mass>80,(i,er,mass)
  if raw:
   assert sum(imgs[pg].getpixel((x+a,y+b))<75 for a in range(-2,3)for b in range(-2,3))>=22
  out.append(dict(id=i,pdf=pg,object_no=95 if pg==44 else 98,left=left,right=right,top=top,bottom=bottom,
                  x=x,y=y,predicted_x=round(cx,3),predicted_y=round(cy,3),molar_error_px=er,mass_error_px=mass))
 save('figure',out)
def verified_cells():
 xml=zipfile.ZipFile('literature/orege1.docx').read('word/document.xml')
 tabs=ET.fromstring(xml).findall('.//{*}tbl')
 data=table('Pennines')
 assert {t['sha256']for t in data}=={sha(Path('literature/orege1.docx').read_bytes())}
 def asrows(tab):
  return [[''.join(t.text or ''for t in c.findall('.//{*}t')).strip()for c in row.findall('./{*}tc')]for row in tabs[tab-1].findall('./{*}tr')]
 for n in (1,2):
  tab=asrows(n)
  assert 'µg/kg'in tab[0][3]
  for j,row in enumerate(tab[2:],3):
   if not row[1]:host=row[0].lower();continue
   t=data.pop(0)
   assert t['host']==host and t['locator']==f'ESM Table {n} · tr {j}'
   assert row[:3]==[t[k]for k in ['sample','locality_printed','grid_printed']]
   assert row[3:]==[t[k]for k in ['Na','K','Li','Cl','Br']+(['SO4']if n==2 else [])+['Na_over_Br','Cl_over_Br']]
 assert not data
 fields='region mineral Te Thyd Tice Th wt_pct'.split()
 save('thermal',[dict(tr=i,**dict(zip(fields,row)))for i,row in enumerate(asrows(3)[2:],3)])
def index_cells():
 cells=defaultdict(list)
 with gzip.open(root/'Vugg-BritPits.csv.gz','rt',encoding='utf-8-sig') as f:
  for t in csv.DictReader(f):
   if t['site']and t['test_epsg']=='27700':
    x,y=int(t['easting']),int(t['northing'])
    if 260000<=x<500000 and 380000<=y<600000:
     for w in (10,100):cells[x//w*w,y//w*w,w].append(t['site'])
 return cells
def geographic(rows,cells,raw):
 samples=defaultdict(list)
 for t in rows:
  e,n=britpits.grid(*t['grid'].split())
  t.update(e=e,n=n,sites='|'.join(cells[e,n,100]))
  samples[e,n].append(str(t['id']))
 if raw:
  from lxml import html
  marks=[]
  for k in ('north','south'):
   s=' '.join(html.fromstring((d/(k+'.html')).read_bytes()).text_content().split())
   pattern=r'\[([A-Z]{2})\s+(\d{3,5})\s+(\d{3,5})\]'
   for j,t in enumerate(re.finditer(pattern,s),1):
    sq,a,b=t.groups()
    label=re.search(r'\b(mine|mines|colliery|quarry|quarries|shaft|shafts|adit|level|pit|workings|trial|drift|hush|hushes)(?: \(disused\))?(?: from)? $',s[:t.start()][-54:],re.I)
    x=y=w=pts=same=''
    if len(a)==len(b):
     x,y=britpits.grid(sq,a,b);w=10**(5-len(a))
     pts='|'.join(cells[x,y,w]);same='|'.join(samples.get((x//100*100,y//100*100),[]))
    marks.append(dict(volume=k,number=j,grid=t.group()[1:-1],offset=t.start(),
     context_sha256=sha(s[t.start()-80:t.end()+80].encode()),before=label[1].lower()if label else '',
     e=x,n=y,width=w,sites=pts,sample_cells=same))
  save('memoirs',marks)
 m=read('memoirs')
 assert Counter(t['volume']for t in m)=={'north':1843,'south':772}
 assert sum(not t['width'] for t in m)==7
 for t in m:
  if t['width']:
   x,y=britpits.grid(*t['grid'].split())
   assert (x,y)==(int(t['e']),int(t['n']))
   assert t['sites']=='|'.join(cells[x,y,int(t['width'])])
   assert t['sample_cells']=='|'.join(samples.get((x//100*100,y//100*100),[]))
 assert any(t['grid']=='NY 8900 4435' and t['sample_cells']=='10|11|12'for t in m)
 print('Grids',len(m),'work terms',sum(bool(t['before'])for t in m),'BritPits',sum(bool(t['sites'])for t in m),'ESM overlaps',sum(bool(t['sample_cells'])for t in m))
 save('positions',[dict(id=t['id'],grid=t['grid'],e=t['e'],n=t['n'],sites=t['sites'],
      memoir='|'.join(r['volume'][0]+r['number']for r in m if str(t['id'])in r['sample_cells'].split('|')))for t in rows])
 return m
def growth(raw):
 evidence=[
 ('north',1379,'Greencleugh','Lower Felltop Limestone','Limonitic ironstone','Replacement near the historic opencasts. This differs from the later mine drift reference.'),
 ('north',1380,"Frazer’s Hush",'Inclined drilling','Mine drift','Working history only. Five of eight holes intersected ore. NY 8900 4435 is the incline location.'),
 ('north',1382,'Red Vein','Vein fill','Movement','Fragmented fill near the triple junction is interpreted as movement after mineralisation.'),
 ('north',1383,'Groverake I','Early quartz','With massive chalcopyrite','Coexistence in the first phase. No internal order inferred.'),
 ('north',1383,'Groverake II','Galena near north wall','Ankerite, siderite and some fluorite','An association. Dunham discusses alternative timing relative to the main filling.'),
 ('north',1383,'Groverake III','Possible reopening','Coarse green and purple fluorite','Some quartz and chalcedony interbands. The author favours reopening but the timing of II is uncertain.'),
 ('north',1383,'Groverake IV','Main fluorite fill','Quartz, chalcedony and carbonates','Late material cuts across the earlier fill. No individual AL96 sample is identified.'),
 ('north',1385,'Groverake','Outer 25 cm of main fluorite','190 to below 140 °C','Previously reported formation temperatures across the mine. No conversion to a single cooling path.'),
 ('north',1458,'Yew Tree','Opencut at NY 9950 3550','Dump recovery and later working','The memoir places the cut in Yew Tree Mine. The BGS index says Bollihope L21 Quarry at the same coordinate. The common point cannot resolve naming or specimen origin.'),
 ('north',1658,'Langdon','West End opencuts','Langdon Shop Level','Separate working references NY 8501 3399 and NY 8504 3355. Neither lies inside NY 851 336.'),
 ('north',1660,'Langdon','1853–75 production','1949–50 investigation','242 tons of lead concentrates in the earlier interval. The later examination did not reopen the mine.'),
 ('penn',9,"Frazer’s Hushes",'Fluorite bands','Intermittent quartz','Multiple fluorite generations separated by quartz. The prose cites ESM 2, but the three leach rows occur in ESM 1. No row-to-band order.'),
 ('penn',10,'Preparation','Growth bands','Crush and leach','A dominant population was sought. Barite can also carry some less saline inclusions. Concentrations describe the extract.'),
 ('penn',15,'Alston','Fluorite groups','Distinct chemical paths','The authors consider halite dissolution and Na loss or mixing. These are hypotheses about fluid sources.'),
 ('penn',16,'Askrigg','Other sampled minerals','Later calcite','Relative order stated at block scale. No time assignment for individual leach rows.')]
 if raw:
  from lxml import html
  import pypdfium2 as pdf
  a=html.fromstring((d/'north.html').read_bytes()).xpath('//p')
  with pdf.PdfDocument('literature/pennine19.pdf') as book:
   get=lambda k,i:' '.join((a[i].text_content()if k=='north'else book[i-1].get_textpage().get_text_range()).split())
   save('events',[dict(file=k,locator=i+1 if k=='north'else i,site=s,first=x,second=y,note=z,sha256=sha(get(k,i).encode()))for k,i,s,x,y,z in evidence])
 assert [(t['site'],t['first'],t['second'],t['note'])for t in read('events')]==[v[2:]for v in evidence]
DIRECTORY='https://www.bgs.ac.uk/mineralsuk/download/directory-of-mines-and-quarries-2020/?wpdmdl=486'
ONS='https://www.arcgis.com/home/item.html?id=e0e00383f27d4437ae87d26e673c2d54'
def originals():
 import fells
 urls={t['file']:t['url']for t in read('sources')}
 assert urls['literature/orege1.docx']==table('Pennines')[0]['supplement']
 for t in read('sources'):
  b=Path(t['file']).read_bytes()
  assert len(b)==int(t['bytes']) and sha(b)==t['sha256'],t['file']
 assert json.loads((d/'pdoi.json').read_bytes())['message']['DOI']=='10.1016/j.oregeorev.2019.03.014'
 assert 'Mean High Water' in json.loads((d/'rights.json').read_bytes())['description']
 verified_cells()
 fells.run()
def build(raw=False):
 if raw:originals()
 rows=ratio_study();diagram(rows,raw);growth(raw)
 archive=geographic(rows,index_cells(),raw)
 onset=read('coast')
 link=read('links')
 keys={r['facility'] for r in link if r['ref']}
 assert len(keys)==245 and len(link)==449
 assert len(set(t['ref']for t in link if t['ref']))==245
 assert {t['facility']for t in link if t['change']=='Withdrawn'}=={'GBR0202','GBR0256','GBR0290','GBR0397','GBR0481'}
 assert Counter(r['change'] for r in link)=={'Added':166,'Withdrawn':5,'':278}
 assert {t['facility']for t in link if t['reason']=='Two IDs compete'}=={'GBR0340','GBR0343'}
 assert set(britpits.PLACED)==keys
 assert len(onset)==3022 and sum(r['extension']=='1' for r in onset)==2423
 assert len(read('trials'))==458
 # Keep compact keys for the full geographic index. Source and calculation sheets remain downloadable.
 sites=set()
 with gzip.open(root/'Vugg-BritPits.csv.gz','rt',encoding='utf-8-sig')as f:
  for t in csv.DictReader(f):
   if t['site']:sites.add(t['bgs_reference'])
 for t in onset:t['shown']=int(t['ref']in sites)
 assert sum(r['extension']=='1' and r['shown']for r in onset)==1293
 assert sum(r['common']=='GB'and not r['unit'] and r['shown']for r in onset)==30
 assert all('BGP-'+x in britpits.PLACED.values() for x in [r['ref']for r in link if r['ref']])
 def shorter(r,fields):return {k:r[k]for k in fields.split()}
 data=dict(coast=[shorter(t,'ref name area unit margin_m common reprojected extension shown')for t in onset],
     links=[shorter(t,'facility old_ref candidate ref change method division ons')for t in link],
     trials=[shorter(t,'facility page column y_pt grid ref town_match operator label')for t in read('trials')],
     marks=[shorter(t,'volume number grid before sites sample_cells offset')for t in archive if t['before'] or t['sample_cells'] or t['sites']],
     revision=next(r['revision']for r in table('broth-audit')if r['scenario']==scenario),
     urls=dict(directory=DIRECTORY,ons=ONS,article=next(t['url']for t in read('sources')if t['file']=='fells86/penn.pdf'),
       supplement=table('Pennines')[0]['supplement'],**{k:next(r['url']for r in read('sources') if r['file']=='fells86/'+k+'.html')for k in ['north','south']}),
     **{k:read(k)for k in ('ratios','positions','thermal','figure','mixtures','omissions','events')})
 payload=(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n').encode()
 out=root/'Vugg-Fells.json'
 if '--write'in sys.argv:out.write_bytes(payload)
 assert payload==out.read_bytes()
 print(len(data['marks']),'indexed references.',len(payload),'bytes.',len(data['coast']),'area contrasts.')
 return data
def verify(data,rows,manifest,original):
 docs=build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Fells*')if p.suffix in ('.csv','.json')}==manifest['fells_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-Fells.json').read_bytes().strip())==1
 for t in docs['coast']:
  k='BGP-'+t['ref']
  assert (k in rows)==bool(t['shown'])
  if t['extension']=='1'and t['shown']:assert k in data['pointChanges']
 for t in docs['links']:
  assert data['british']['book'][t['facility']]['site']==('BGP-'+t['ref'] if t['ref']else '')
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

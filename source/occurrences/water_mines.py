"""Screen native Maus polygons on selected JRC Water Occurrence tiles.

Source: EC JRC/Google. Maus et al. v2 derivative tables under CC BY-SA 4.0.
Coordinates of paper figures are controls only. No surveys or inventories edited.
Run from source/occurrences with the inputs named in Vugg-Water-sources.csv.
"""
from pathlib import Path
import csv, hashlib, json, re, subprocess
from collections import Counter
from functools import lru_cache
from lxml import etree
import numpy as np
import rasterio
from rasterio.features import geometry_window,geometry_mask
import shapely as sh
from pyproj import Transformer
import maus, footprints

D=Path('portal71')
ROOT=Path('../..')
TILES=["130E_70N","90E_40N","100W_20N","110E_60N","110E_40N","60W_0N","110W_30N","100E_30N","20E_20S","60W_10N","80W_50N","110E_30N"]
BACK='https://s3.waw4-1.cloudferro.com/swift/v1/global-surface-water/download2024/Aggregated/VER1-5/'
STUDY='10.3389/feart.2021.698229'
KCL='10.3390/min7040057'
AREA=44818
NAMES={
 'tpu.pdf':'Churakova · TPU · 2020 · pp. 19–23, 80, 86, 115',
 'bulletin.html':'Geoinformmark · Bulletin 5 of 2018 · Koro-Samyr',
 'a09.html':'Rosnedra · Most · Order 1310 of 22 December 2009',
 'outside.html':'NedraDV · Koro-Samyr outside YaKU 00962 BE · Order 112 of 1 March 2018',
 'dredges.html':'NedraDV · Drazhnik · separate holdings',
 'mar.pdf':'Yakutnedra · Order 45 of 9 March 2023 · Mar',
 'kav.pdf':'Yakutnedra · Order 46 of 9 March 2023 · Kaverzny',
 'kcl.pdf':'Qarhan solar evaporation · '+KCL+' · Tables 1, 2 and 5',
 'fe.xml':'Li et al. · '+STUDY+' · T1 XML',
 'fe.pdf':'Li et al. · '+STUDY+' · p. 6, Table 1',
 'wc.html':'EC JRC/Google · Global Surface Water · data access and revision notes',
 'jrc.xml':'EC JRC/Google · occurrence 2024 metadata'
}
def sha(b):return hashlib.sha256(b).hexdigest()
def url(f):return (D/(f+'.url')).read_text(encoding='utf8')
def sources():
 for f in [*NAMES,*(s+'.tif' for s in TILES)]:
  b=(D/f).read_bytes()
  if f.endswith('.tif'):assert url(f)==BACK+'occurrence/occurrence_'+f[:-4]+'_v1_5_2024.tif'
  yield dict(file=f,credit=NAMES.get(f,'EC JRC/Google · Global Surface Water v1.5 · 1984–2024'),
             source=url(f),bytes=len(b),sha256=sha(b),retrieved_utc=(D/(f+'.time')).read_text())

def rows(n):
 with (ROOT/('Vugg-'+n+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def table(n,entries):
 with (ROOT/('Vugg-'+n+'.csv')).open('w',encoding='utf8',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(entries)
def box_ii():
 # Redina et al. (2019) Figure 1 box II, existing measured pixels.
 r=rows('Kukulbey-mines')[0]
 assert r['site']=='KUK-1'and r['pixel_bounds']=='(297, 402, 371, 456)'
 return sh.box(116.5+170/1182,51+1/3-294/1884,116.5+244/1182,51+1/3-240/1884)

boundary=[]
def sample(f,p,label,unit,study,free,reverse):
 w=geometry_window(f,[p])
 transform=f.window_transform(w)
 z=f.read(1,window=w)
 # Use the exact centre on the nominal grid, independent of tiny float offsets in the tags.
 x=round(f.bounds.left)+(int(w.col_off)+np.arange(z.shape[1])+.5)/4000
 y=round(f.bounds.top)-(int(w.row_off)+np.arange(z.shape[0])+.5)/4000
 sh.prepare(p)
 mask=sh.contains_xy(p,x[None,:],y[:,None])
 other=geometry_mask([p],z.shape,transform,invert=True)
 if reverse:
  # Column/row traversal and GeoTIFF transforms give a second verification of both tally and ties.
  alt=sh.contains_xy(p,x[:,None],y[None,:]).T
  assert np.array_equal(mask,alt)
 rr,cc=np.nonzero(mask!=other)
 if len(rr):
  distance=sh.distance(sh.boundary(p),sh.points(x[cc],y[rr]))
  assert distance.max()<1e-8,(label,distance.max())
  for row,col in zip(rr,cc):
   boundary.append(dict(id=label,tile=study,col=int(w.col_off+col),row=int(w.row_off+row),
                longitude=x[col],latitude=y[row],occurrence=int(z[row,col]),included=int(mask[row,col])))
 n2=int((z[other]<=100).sum())
 h2=int(((z[other]<=100)&(z[other]>=50)).sum())
 v=z[mask]
 assert np.all((v<=100)|(v==255))
 ok=v[v<=100]
 n,anywater,half,often=[int(np.sum(ok>=i))for i in [0,1,50,90]]
 return dict(id=label,unit=unit,tile=study,open=free,col=int(w.col_off),row=int(w.row_off),width=int(w.width),
             height=int(w.height),cells=len(v),missing=len(v)-n,valid=n,positive=anywater,at_least_50=half,
             at_least_90=often,majority=int(n>0 and 2*half>=n),boundary_cells=len(rr),scan_valid=n2,scan_half=h2,resolution_flag='under 25 cells' if n<25 else '')

def screens(reverse=False):
 boundary.clear()
 areas=rows('Maus-areas')
 poly,ok,*_=maus.shapes()
 assert len(areas)==len(poly)
 out=[]
 seen=set()
 for tag in TILES:
  with rasterio.open(D/(tag+'.tif'))as f:
   assert f.crs.to_epsg()==4326 and f.shape==(40000,40000)and f.dtypes==('uint8',)
   bounds=sh.box(*f.bounds)
   indices=np.flatnonzero(ok & sh.contains(bounds,poly))
   for i in indices:
    t=areas[i]
    assert t['id']=='MV-'+str(i+1) and t['id'] not in seen
    seen.add(t['id'])
    free=int(t['positions']=='0'and t['tang_overlaps']=='0')
    out.append(sample(f,poly[i],t['id'],t['map_unit'],tag,free,reverse))
   if tag=='110E_60N':
    out.append(sample(f,box_ii(),'KUK-1 box II','RU',tag,'',reverse))
 return out

def compact(out):
 return {t['id'].split('-')[1]if t['id'].startswith('MV-')else 'Bukuka':
          [TILES.index(t['tile']),t['valid'],t['positive'],t['at_least_50'],t['at_least_90'],t['missing'],t['boundary_cells']]
          for t in out}
@lru_cache(None)
def pages(f):
 return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(D/f),'-']).decode().split('\f')

def qarhan():
 root=etree.fromstring((D/'fe.xml').read_bytes())
 tx=lambda el:''.join(el.itertext()).strip()
 t=root.find('.//table-wrap[@id="T1"]')
 h1,h2=t.findall('.//thead/tr')
 assert [int(v.get('colspan',1))for v in h1]==[1,1,1,1,3,5]
 assert [tx(v).split()[-1]for v in h1[-2:]]==['(g/L)','(mg/L)']
 elements=[tx(v) for v in h2]
 assert elements=='Mg K Ca Br Sr Li B Rb'.split()
 assert '141.62\xa0g/L' in tx(root)and '37°3′50″N, 94°43′41″E' in tx(root)
 cells=[]
 allrows=[]
 ref=pages('fe.pdf')[5].splitlines()
 for n,tr in enumerate(t.findall('.//tbody/tr'),1):
  row=[tx(c)for c in tr]
  sample,depth,age,count,*values=row
  assert sample==f'Q-{n}' and len(values)==8
  assert [v.split()for v in ref if v.split()[:1]==[sample]]==[row]
  inferred=(float(depth)+10.266)/1.2091
  # Q-3 departs by 0.014 ka from the printed regression. Retain the author's age.
  assert (abs(float(age)-inferred)>.01)==(sample=='Q-3')
  allrows.append(row)
  for i,(element,value)in enumerate(zip(elements,values)):
   cells.append(dict(core='ISL1A',host='Halite',sample=sample,depth_m=depth,age_ka=age,regression_ka=round(inferred,5),n=count,element=element,
       mean=value,unit='g/L' if i<3 else 'mg/L',basis='LA-ICP-MS · sample average',
       calibration='Assumed Na 141.62 g/L',locator=f'T1 · tbody/tr[{n}]/td[{5+i}] · PDF p. 6',
       source='https://doi.org/'+STUDY,printed_zero=int(float(value)==0)))
 assert len(cells)==96 and sum(int(r[3])for r in allrows)==171
 return cells,allrows
def ponds():
 p=pages('kcl.pdf')
 pools=[]
 for i in [3,4]:
  for line in p[i-1].splitlines():
   fields=re.split(r'\s{2,}',line.strip())
   if len(fields)>1 and fields[1] in ['Surface brine','Interstitial brine','Subsurface brine']:
    # Some cells have only one space between adjacent values.
    lake,water=fields[:2]
    ph,sal,mg,li,ratio=' '.join(fields[2:]).split()
    pools.append(dict(district=lake,water=water,pH=ph,salinity_g_L=sal,Mg_g_L=mg,Li_mg_L=li,printed_Mg_Li=ratio,
          locator='Table 1 · p. '+str(i)+' · compiled from Zheng et al. (2002), ref. 18',
          source=url('kcl.pdf')+'#page='+str(i)))
 assert len(pools)==13
 phases=[]
 for line in p[4].splitlines():
  match=re.fullmatch(r'\s*(1\.\d{4})\s+(\d+)\s+(\d+)\s+(\d+)\s*',line)
  if match:
   density,halite,bischofite,carnallite=match.groups()
   assert sum(map(int,[halite,bischofite,carnallite]))==100
   phases.append(dict(id=len(phases)+1,density_g_cm3=density,halite_pct=halite,bischofite_pct=bischofite,
        carnallite_pct=carnallite,locator='Table 2 · p. 5 · XRD · printed order',source=url('kcl.pdf')+'#page=5'))
 assert len(phases)==13 and phases[-1]['density_g_cm3']=='1.3692'
 chemicals=[]
 block=p[7].split('Table 5.')[-1]
 rows5=[line.split()[-6:]for line in block.splitlines()if re.match(r'\s*(Molality|Activity coefficient)',line)]
 assert len(rows5)==4
 for i,s in enumerate(['O','R']):
  for ion,m,g in zip(['Li+','Na+','K+','Mg2+','Cl−','SO4 2−'],*rows5[2*i:2*i+2],strict=True):
   chemicals.append(dict(state=s,ion=ion,mol_kg=m,activity_coefficient=g,
                 locator='Table 5 · p. 8 · 25 °C · coefficient calculated',source=url('kcl.pdf')+'#page=8'))
 return pools,phases,chemicals

def eastern():
 # Figure 2.3 corner table, page 20, 300 dpi, crop (548,1677,1560,679).
 koro=[(27,15,37,10),(26,27,37,19),(25,55,36,40),(25,2,36,0),
       (24,50,34,40),(25,25,35,45),(26,15,36,30),(26,30,36,40)]
 tpu=pages('tpu.pdf')
 assert 'Коро-Самыр' in tpu[18] and '1965' in tpu[18] and 'Джугджурзолото' in tpu[18]
 assert 'Самыр' in tpu[19] and 'Коро-Самыр' in ' '.join(tpu[114].split())
 def notice(f,n):
  points=re.findall(r'^\s*(\d+)\s+60\s+(\d+)\s+(\d+)\s+137\s+(\d+)\s+(\d+)\s*$','\n'.join(pages(f)[:2]),re.M)
  assert [int(v[0])for v in points]==list(range(1,n+1))
  return [tuple(map(int,v[1:]))for v in points]
 vertices=[]
 tests=[]
 target=maus.shapes()[0][AREA-1]
 project=Transformer.from_crs(4326,32653,always_xy=True)
 plane=lambda geom:sh.transform(geom,project.transform,interleaved=False)
 ground=plane(target)
 from shapely.affinity import translate
 for key,f,locator,expected,ring in [
    ('Koro-Samyr outside YaKU 00962 BE','tpu.pdf','Figure 2.3 · p. 20',2.06,koro),
    ('Mar','mar.pdf','Order 45 · pp. 1–2',1.41,notice('mar.pdf',19)),
    ('Kaverzny','kav.pdf','Order 46 · p. 1',.32,notice('kav.pdf',4))]:
  coords=[]
  for i,(a,b,c,d)in enumerate(ring,1):
   x,y=137+c/60+d/3600,60+a/60+b/3600
   coords.append((x,y))
   vertices.append(dict(parcel=key,corner=i,latitude=f'60 {a:02} {b:02}',longitude=f'137 {c:02} {d:02}',
        lon=round(x,8),lat=round(y,8),datum='Unspecified · nominal WGS84 test only',maus=maus.land(x,y),
        locator=locator,source=url(f)+'#page='+('20' if f=='tpu.pdf' else '1')))
  shape=plane(sh.Polygon(coords))
  assert shape.is_valid and abs(shape.area/1e6-expected)<.05
  for dx in (0,-250,250):
   for dy in (0,-250,250):
    p=translate(shape,xoff=dx,yoff=dy)
    m=p.intersection(ground).area
    tests.append(dict(parcel=key,reported_km2=expected,projected_km2=round(p.area/1e6,7),footprint='MV-44818',
              dx_m=dx,dy_m=dy,overlap_km2=round(m/1e6,7),parcel_pct=round(m*100/p.area,6),
              footprint_pct=round(m*100/ground.area,6),distance_m=round(p.distance(ground),1)))
 return vertices,tests
def intervals():
 return [
  dict(place='Koro-Samyr',time='1965',event='Dzhugdzhurzoloto · start of dredging and open working reported',page=19,
       limit='District history, not proof of work inside the outside parcel'),
  dict(place='Koro-Zvon',time='1969–1972',event='Dredge ground explored downstream of Koro-Samyr',page=19,
       limit='Exploration only for this interval'),
  dict(place='Koro-Samyr, Bayagantay-Zvon, Most, Mendzhel, Medvezhiy',time='Retrospective',event='Drazhnik is associated with study and exploitation',page=21,
       limit='No point assigned to an individual working'),
  dict(place='Most',time='Study observations',event='Modified gold grains with cavities and hydroxides · Figure 5.3',page=80,
       limit='Surface texture, not evidence of regrowth'),
  dict(place='Allakh-Yun',time='Study map',event='Koro-Samyr, Koro-Zvon, Bayagantay-Zvon and Most distinguished · Figure 5.11',page=86,
       limit='Schematic relation without geographic grid'),
  dict(place='Koro-Samyr',time='2018',event='Yakut geological information packet · bibliography 18',page=115,
       limit='Cited packet not retrieved'),
  dict(place='Koro-Samyr and Bayagantay-Zvon',time='2016',event='Drazhnik dredging project addendum · bibliography 21',page=115,
       limit='Cited addendum not retrieved')
 ]

def controls():
 mv=maus.shapes()[0]
 tw=footprints.geometry()[0]
 x,y=94+43/60+41/3600,37+3/60+50/3600
 tp=Transformer.from_crs(4326,6933,always_xy=True)
 out=[]
 for k,p,r in [('ISL1A',sh.Point(x,y),url('fe.xml')),('KUK-1 box II',box_ii(),rows('Kukulbey-mines')[0]['map_url'])]:
  assert not sh.intersects(mv,p).any()
  assert not sh.intersects(tw,sh.transform(p,tp.transform,interleaved=False)).any()
  a,b,c,d=p.bounds
  out.append(dict(name=k,west=a,south=b,east=c,north=d,maus_hits=0,tang_hits=0,source=r))
 return out
def products(s):
 cells,lab=qarhan()
 pools,phases,chem=ponds()
 corners,tests=eastern()
 acts=[dict(t,source=url('tpu.pdf')+'#page='+str(t['page'])) for t in intervals()]
 counts={}
 for t in s:
  if t['open']=='':continue
  d=counts.setdefault(t['unit'],Counter())
  d.update(dict(screened=1,under25=int(t['valid']<25),open=t['open'],
        eligible=int(t['open']and t['valid']>=25),water=int(t['open']and t['valid']>=25 and t['majority']),
        no_detection=int(t['open']and t['valid']>=25 and not t['positive'])))
 groups=[dict(code=t['code'],name=t['name'],open_world=t['open'],**counts[t['code']])
         for t in rows('Maus-coverage')if t['code'] in counts]
 files={'screen':s,'boundary':boundary,'coverage':groups,'corners':corners,'tests':tests,'history':acts,
        'controls':controls(),'inclusions':cells,'pools':pools,'solids':phases,'ions':chem,'sources':list(sources())}
 def first(v,n):return [list(r.values())[:n] for r in v]
 data=dict(tiles=TILES,base=BACK,water=compact(s),lab=lab,pools=first(pools,7),solids=first(phases,5),
           ions=first(chem,4),corners=first(corners,6),tests=first(tests,10),history=acts,
           refs={k:url(k)for k in NAMES})
 return files,data
def publish():
 s=screens()
 files,data=products(s)
 for name,values in files.items():table('Water-'+name,values)
 (ROOT/'Vugg-Water-study.json').write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n',encoding='utf8')
 print(len(s),len(boundary),len(data['lab']),len(data['water']))
if __name__=='__main__':publish()

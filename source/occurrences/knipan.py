"""Kartverket N50 mine entrances and open pits. Numbered workings at Iveland."""
from pathlib import Path
import csv,io,sys,math,json,re,zipfile,hashlib,zlib
from collections import defaultdict,Counter
from yukon import sha,blob,table
root=Path('../..')
d=Path('knipan99')
def read(k):return table('Knipan-'+k)
def save(k,rows):
 rows=list(rows)
 b=io.StringIO(newline='')
 w=csv.DictWriter(b,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Knipan-'+k+'.csv'),b.getvalue().encode('utf-8-sig'))
def digest(t):
 return sha(json.dumps(t,ensure_ascii=False,separators=(',',':'),default=str).encode())
def clean(s):return ' '.join(str(s).split())if str(s)not in ('NaT','None','nan')else ''
atlas='https://kartkatalog.geonorge.no/no/metadata/ea192681-d039-42ec-b1bc-f3ce04c189ac'
def national():
 from xml.etree import ElementTree as et
 return et.fromstring((d/'fg.xml').read_bytes()).find('{*}entry/{*}link').get('href')
def memberships():
 # End of the original ZIP. Compare each uncompressed member against its directory CRC.
 out=[]
 with zipfile.ZipFile(d/'fgtail.bin')as z:
  for t in z.infolist():
   k=Path(t.filename).name
   if not re.fullmatch(r'a[0-9a-f]{8}\.(gdbtable|gdbtablx|gdbindexes|spx)',k):continue
   if int(k[1:9],16)not in (*range(1,11),13,17):continue
   f=d/'kart.gdb'/k
   assert t.file_size==f.stat().st_size
   h=hashlib.sha256();crc=0
   with f.open('rb')as src:
    for b in iter(lambda:src.read(4*1024**2),b''):h.update(b);crc=zlib.crc32(b,crc)
   assert crc==t.CRC
   out.append(dict(file=f.as_posix(),member=t.filename,bytes=t.file_size,compressed=t.compress_size,offset=t.header_offset+4109002013,
                   crc32=f'{crc:08x}',sha256=h.hexdigest(),url=national()))
 save('members',out)
def municipal():
 import pyogrio,shapely as sh
 db='/vsizip/'+Path('ural54/nmunicipal.zip').resolve().as_posix()+'/Basisdata_0000_Norge_25833_Kommuner_FGDB.gdb'
 m,_,wkb,v=pyogrio.raw.read(db,layer='kommune')
 assert m['crs']=='EPSG:25833'and len(wkb)==357
 return dict(zip(m['fields'],v)),sh.STRtree(sh.from_wkb(wkb))
layers=[('P','Gruve','N50_BygningerOgAnlegg_posisjon','11'),('A','Steinbrudd','N50_Arealdekke_omrade','0d')]
def entries(db,epsg):
 import pyogrio,shapely as sh
 for prefix,obj,layer,code in layers:
  m,fids,wkb,v=pyogrio.raw.read(db,layer=layer,where="objtype = '"+obj+"'",return_fids=True)
  assert m['crs']==f'EPSG:{epsg}'
  print(layer,len(fids),flush=True)
  for i,fid in enumerate(fids):
   meta={key:clean(a[i])for key,a in zip(m['fields'],v)}
   assert meta['objtype']==obj
   yield prefix+str(fid),obj,layer,code,int(fid),meta,wkb[i],sh.from_wkb(wkb[i])
def survey():
 import pyproj,shapely as sh,yearbook
 areas,tree=municipal()
 pr=pyproj.Transformer.from_crs(25833,4326,always_xy=True).transform
 back=pyproj.Transformer.from_crs(4326,25833,always_xy=True).transform
 records=[]
 for ident,obj,layer,code,fid,m,wkb,g in entries(d/'kart.gdb',25833):
  assert not g.is_empty
  pit=ident[0]=='A'
  assert pit==(g.geom_type in ('MultiPolygon','Polygon'))
  pt=g.representative_point() if pit else g
  x,y=pt.x,pt.y
  lon,lat=[round(v,8)for v in pr(x,y)]
  p=sh.Point(back(lon,lat))
  ids=tree.query(pt,predicate='within')
  area=str(areas['kommunenavn'][ids[0]])if len(ids)==1 else ''
  unit=str(areas['kommunenummer'][ids[0]])if len(ids)==1 else ''
  reason='No unique municipality' if len(ids)!=1 else 'Invalid geometry' if not g.is_valid else 'Outside after rounding' if not tree.geometries[ids[0]].contains(p)or (pit and not g.contains(p))else ''
  stamp=m['oppdateringsdato'][:10];capture=m['datafangstdato'][:10]
  records.append(dict(id=ident,site='KNO-'+ident if not reason else '',type=obj,layer=layer,member='a000000'+code+'.gdbtable',fid=fid,
   municipality=area,code=unit,source_name=m['navn'],east=round(x,5),north=round(y,5),lon=lon,lat=lat,map='',captured=capture,updated=stamp,
   method=m.get('malemetode',''),accuracy=m.get('noyaktighet',''),area_m2=round(g.area,2)if pit else '',source_area=m.get('SHAPE_Area',''),
   edge_m=round(pt.distance(g.boundary),3)if pit else '',reason=reason,attrs_sha256=digest(m),wkb_sha256=sha(wkb)))
 _,codes,_=yearbook.spatial([[t['lon'],t['lat'],'','','','','',t['id']]for t in records],table('country-coverage'))
 for t in records:t['map']=codes.get(t['id'],'')
 print('decisions',Counter((t['type'],t['reason'])for t in records))
 print('maps',Counter(t['map']for t in records if t['site']))
 print('names',sum(bool(t['source_name'])for t in records),'distinct',len({(t['lon'],t['lat'])for t in records if t['site']}))
 print('held',[(t['id'],t['map'],t['lon'],t['lat'])for t in records if not t['site']][:6])
 print('Iveland',[(t['id'],t['east'],t['north'])for t in records if t['code']=='4218'])
 save('records',records)
def mapped():return [t for t in read('records')if t['site']]
def register(put,links):
 u=json.loads((d/'urls.json').read_bytes()) if (d/'urls.json').exists()else urls()
 for k in ['fg.xml','n50.json','n23.pdf','fgtail.bin']:
  links['knipan99/'+k]=national() if k=='fgtail.bin'else u[k]
 for r in mapped():
  key=r['id'];pit=key[0]=='A'
  name=r['source_name'] or r['municipality']+(' · Open pit 'if pit else ' · Mine entrance ')+key
  pos='Interior point of mapped pit' if pit else 'Entrance reference'
  if r['map']!='NO':pos+=' · local municipality confirmed, coarse map differs'
  put(r['site'],'KNO',float(r['lon']),float(r['lat']),'Norway',r['municipality'],name,'Status unknown','','',
      'Open pit or quarry' if pit else 'Mine entrance',atlas,r['type'],position=pos,file='knipan99/fg.xml',
      locator='Kartverket N50 · '+r['layer']+' · FID '+r['fid'],dated='National file · 25 Dec 2026')
def urls():
 if '--write'in sys.argv:return json.loads((d/'urls.json').read_bytes())
 return {Path(t['file']).name:t['url']for t in read('sources')}
def sources():
 u=urls()
 u.update({'fgtail.bin':national(),'b.pdf':'https://nva.sikt.no/registration/01993db5bb91-62183a45-4b3d-4409-8ef0-c44904b1bd1a',
   'mega.pdf':'https://nva.sikt.no/registration/019d86f157e1-ac946686-38ff-4f42-af76-7be6d0acbfaa'})
 src={d/k:u[k]for k in 'fg.xml n50.json n23.pdf iv.zip fgtail.bin nva.json b.pdf sc2.pdf sc3.pdf meg.json mega.pdf mmc1.xlsx'.split()}
 src[Path('alpi91/bj.pdf')]='https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf'
 src[Path('alpi91/peg.pdf')]='https://geologi.no/images/GeologiskeGuider/PEG2017_Excursion_Guide_NGF_Series_2017-6_red.pdf'
 src[Path('ural54/nmunicipal.zip')]=next(t['input_or_query']for t in table('regional-sources')if t['file']=='ural54/nmunicipal.zip')
 loc={'fgtail.bin':'bytes 4109002013–4110002012 inclusive','b.pdf':'NVA file 3bc315e0-075b-450b-aebf-965647af9c88',
      'mega.pdf':'NVA file 7a97cd16-25c8-4d5a-99fa-6ed194d69395','mmc1.xlsx':'10.1016/j.lithos.2026.108454 · SM1–4'}
 assert (d/'sc2.pdf').read_bytes()==(d/'sc3.pdf').read_bytes()
 save('sources',[dict(file=p.as_posix(),url=url,locator=loc.get(p.name,''),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))for p,url in src.items()])
def med():
 return {t['code']:t for t in table('Overprint-records')if t['candidate']=='L01'}
def xy32(t):
 from pyproj import Transformer
 return Transformer.from_crs(4326,25832,always_xy=True).transform(float(t['longitude']),float(t['latitude']))
def census():
 import shapely as sh,pyogrio,pyproj
 a=mapped()
 geoms={}
 for prefix,obj,layer,code in layers:
  ids={int(t['fid']):t for t in a if t['type']==obj}
  _,fids,wkb,_=pyogrio.raw.read(d/'kart.gdb',layer=layer,fids=list(ids),return_fids=True)
  for i,b in zip(fids,wkb):
   assert sha(b)==ids[i]['wkb_sha256']
   geoms[ids[i]['site']]=sh.from_wkb(b)
 assert len(geoms)==len(a)
 sites=list(geoms);tree=sh.STRtree(list(geoms.values()))
 pr=pyproj.Transformer.from_crs(4326,25833,always_xy=True).transform
 def pt(r):return sh.Point(pr(float(r['longitude']),float(r['latitude'])))
 xform=pyproj.Transformer.from_crs(25833,25832,always_xy=True).transform
 from shapely.ops import transform
 targets={t['site']:transform(xform,geoms[t['site']])for t in a if t['code']=='4218'}
 iv=d/'iv.zip'
 src='/vsizip/'+iv.resolve().as_posix()+'/'+zipfile.ZipFile(iv).namelist()[0].strip('/')
 replay=[]
 for k,obj,_,__,fid,m,wkb,g in entries(src,25832):
  err,key=min((g.hausdorff_distance(v),key)for key,v in targets.items() if key.startswith('KNO-'+k[0]))
  r=next(t for t in a if t['site']==key)
  assert r['updated']==m['oppdateringsdato'][:10]and r['captured']==m['datafangstdato'][:10]
  replay.append(dict(site=key,local=k,municipal_fid=fid,national_fid=r['fid'],kind=obj,hausdorff_m=round(err,5),
    east=round(g.representative_point().x,4),north=round(g.representative_point().y,4),wkb_sha256=sha(wkb)))
 print('Iveland',[(t['local'],t['site'],t['hausdorff_m'])for t in replay])
 assert set(t['site']for t in replay)==set(targets)
 save('iv',replay)
 ng=[]
 for t in table('NGU-records'):
  if not t['site']:continue
  p=pt(t)
  for i in sorted(tree.query(p,predicate='dwithin',distance=250)):
   key=sites[i];g=geoms[key];inside=g.geom_type!='Point'and g.contains(p)
   ng.append(dict(site=key,ngu=t['site'],source_row=t['key'],name=t['name'],material=t['material'],inside=int(inside),
                  grid_m=round(g.distance(p),3),edge_m=round(g.boundary.distance(p),3)if inside else ''))
 save('neighbours',ng)
 print('NGU',len(ng),sum(r['inside']for r in ng),len({t['site']for t in ng}),len({t['ngu']for t in ng}))
 # Distances worldwide refer to display points. Use native polygons separately for local screening.
 import numpy as np
 geod=pyproj.Geod(ellps='WGS84')
 xs=np.array([float(t['lon'])for t in a]);ys=np.array([float(t['lat'])for t in a])
 coords={};lists=defaultdict(dict)
 for t in table('Overprint-records'):
  k=t['position'];x,y=float(t['longitude']),float(t['latitude'])
  if k not in coords:
   ds=geod.inv(np.full_like(xs,x),np.full_like(ys,y),xs,ys)[2]
   dist=min(ds);near='|'.join(a[i]['site']for i in np.where(abs(ds-dist)<1e-6)[0])
   p=pt(t)if 3<=x<=33 and 57<=y<=72 else None
   hits=[] if p is None else sorted((p.distance(geoms[sites[i]]),sites[i])for i in tree.query(p,predicate='dwithin',distance=5000))
   coords[k]=dict(position=k,lon=x,lat=y,nearest=near,metres=round(dist,3),
     geometry=hits[0][1]if hits else '',grid_m=round(hits[0][0],3)if hits else '',
     within250='|'.join(key for m,key in hits if m<=250),inside='|'.join(key for m,key in hits if m==0 and key.startswith('KNO-A')and geoms[key].contains(p)))
  assert (coords[k]['lon'],coords[k]['lat'])==(x,y)
  lists[t['candidate']][k]=t
 save('positions',coords.values())
 cases=[]
 for k,t in sorted(lists.items()):
  v=min((coords[j]for j in t),key=lambda r:r['metres'])
  cases.append(dict(candidate=k,mineral=t[v['position']]['mineral'],positions=len(t),closest=v['position'],nearest=v['nearest'],metres=v['metres'],
   km5=sum(coords[j]['metres']<=5000 for j in t),geometry250=sum(bool(coords[j]['within250'])for j in t),inside=sum(bool(coords[j]['inside'])for j in t)))
 save('cases',cases)
 print('local',[(r['candidate'],r['km5'],r['geometry250'],r['inside'])for r in cases if r['km5']])
 pairs=[];records={(t['candidate'],t['code']):t for t in table('Overprint-records')}
 for r in table('NGU-pairs'):
  def get(k):
   t=records[r['candidate'],r[k]]
   assert t['original_row']==r[k+'_row']
   return coords[t['position']]
  y,n=get('listed'),get('unlisted')
  common=sorted(set(y['within250'].split('|'))&set(n['within250'].split('|'))-{''})
  pairs.append(dict(row=r['row'],candidate=r['candidate'],trial=r['trial'],listed=r['listed'],unlisted=r['unlisted'],
   y_site=y['geometry'],y_m=y['grid_m'],n_site=n['geometry'],n_m=n['grid_m'],shared250='|'.join(common)))
 save('pairs',pairs)
 print('shared',sum(bool(t['shared250'])for t in pairs))
# Bjørlykke, last map (PDF 102). pdftoppm -scale-to 4847, 2697 x 4847.
# Approximate centres of ink rings, origin upper left. Scale bar 1880–2229 at y 907.
marks="""1 Tveit 46537 1530 4441
2 Tveit 189611 1476 4196
3 Tveit 47825 1411 4225
4 Tveit 49629 1586 4225
9 Frøyså 189638 1337 4000
10 Frøyså 189640 1413 4015
11 Frøyså 144232 1436 3993
12 Frøyså 189641 1413 3992
20 Ivedal 189689 1831 3772
21 Ivedal 189690 1711 3634
22 Ivedal 189691 1711 3611
29 Ertveit 189632 1537 2850
30 Ertveit 189634 1520 2891
31 Ertveit 189635 1472 2857
32 Ertveit 189636 1435 2896
33 Ertveit 189637 1436 2875
52 Mølland 189701 1742 2369
53 Mølland 189702 1709 2343
66 Knipan 32427 2146 2410
67 Knipan 189645 2163 2421"""
def field():
 import numpy as np,pyproj
 from statistics import median
 a=med()
 rows={};scale=2000/349
 orig={t['code']:t['row']for t in table('NGU-field')}
 for s in marks.splitlines():
  i,f,c,x,y=s.split();t=a[c];e,n=xy32(t)
  rows[int(i)]=dict(no=i,district=f,code=c,name=t['name'],x=int(x),y=int(y),east=round(e,3),north=round(n,3),
   pair=orig.get(c,''),map_file='bj.pdf',pdf=102)
 # Similarity transform determined by all other districts, excluding all eight pair endpoints.
 # Screen scale and prediction residuals ONLY. Never assign an atlas coordinate from the fit.
 def z(r):return complex(r['x'],-r['y'])
 def g(r):return complex(r['east'],r['north'])
 for r in rows.values():
  ctrl=[t for t in rows.values()if not t['pair']and t['district']!=r['district']]
  x,y=[np.array([fn(t)for t in ctrl])for fn in [z,g]]
  u=x-x.mean()
  k=np.vdot(u,y-y.mean())/np.vdot(u,u)
  err=abs(y.mean()+k*(z(r)-x.mean())-g(r))
  r.update(controls='|'.join(t['no']for t in ctrl),fit_m_per_px=round(abs(k),4),residual_m=round(err,2))
 save('marks',rows.values())
 print('held out',median(r['residual_m']for r in rows.values()),max(r['residual_m']for r in rows.values()))
 vectors=[]
 geod=pyproj.Geod(ellps='WGS84')
 for i,j,m,bearing,page in [(10,11,20,90,220),(11,12,100,0,220),(29,30,400,180,224),(32,33,20,0,225),(66,67,100,135,233)]:
  x,y=rows[i],rows[j];v=(z(y)-z(x))*scale
  p,q=a[x['code']],a[y['code']]
  az,_,dist=geod.inv(float(p['longitude']),float(p['latitude']),float(q['longitude']),float(q['latitude']))
  vectors.append(dict(id=str(i)+'-'+str(j),district=x['district'],page=page,field_m=m,approx_deg=bearing,
   map_m=round(abs(v),1),map_grid_deg=round(math.degrees(math.atan2(v.real,v.imag))%360,1),
   med_m=round(dist,3),med_true_deg=round(az%360,2),from_code=x['code'],to_code=y['code']))
 save('vectors',vectors)
 print('vectors',[(t['id'],t['map_m'],t['med_m'],t['med_true_deg'])for t in vectors])
 # Manual reading of unnumbered oxide comparison p.245, decimal places preserved.
 ox=[]
 for label,gr,rd in [('K₂O','11.84','11.92'),('Na₂O','3.22','3.32'),('Kf.','70.16','70.64'),('Naf.','27.32','28.17')]:
  ox.append(dict(column=label,green_pct=gr,red_pct=rd,delta_pp=round(float(rd)-float(gr),2),
    basis='calculated'if label.endswith('.')else 'analysed',file='bj.pdf',pdf=35,page=245,locator='Unnumbered comparison below Fig. 9'))
 save('feldspar',ox)
 refs=table('Knipan-iv')
 grid={c:xy32(t)for c,t in a.items()}
 ngu={t['site']:xy32(t)for t in table('NGU-records')if t['site']in ('NGM-8085','NGM-37218')}
 tests=[]
 def check(label,origin,basis,target,xy,source):
  near=min(grid,key=lambda c:math.dist(grid[c],origin))
  tests.append(dict(id=len(tests)+1,locality=label,basis=basis,east=origin[0],north=origin[1],target=target,ref_x=round(xy[0],3),
   ref_y=round(xy[1],3),grid_m=round(math.dist(origin,xy),3),nearest=near,nearest_name=a[near]['name'],near_m=round(math.dist(origin,grid[near]),3),source=source))
 for s in read('sites'):
  loc=s['locality'];o=int(s['east']),int(s['north'])
  if s['row']not in ('4','16','18'):continue
  ref,page,c={'Landsverk 1':((433533,6495839),87,'2471'),'Steli':((434394,6474268),58,'47825'),'Solås':((437086,6483790),67,'32623')}[loc]
  for basis,point in [('SM1 row '+s['row'],o)]+([('Trial −10 km northing',(o[0],o[1]-10000))]if loc=='Steli'else []):
   check(loc,point,basis,'2017 excursion',ref,'peg.pdf#page='+str(page))
   for code in ([c,'189418','NGM-8085']if loc=='Steli'else [c]):
    check(loc,point,basis,code,ngu.get(code,grid.get(code)),'NGU-records'if code in ngu else 'Overprint-records')
 r=next(t for t in refs if t['local']=='P1024')
 for code in ('32427','189645','NGM-37218'):
  check('Knipan',(float(r['east']),float(r['north'])),'P1024',code,ngu.get(code,grid.get(code)),'NGU-records'if code in ngu else 'Overprint-records')
 save('tests',tests)
 print('sites',[(t['id'],t['target'],t['grid_m'],t['nearest'])for t in tests])
def chemistry():
 import openpyxl as xl,statistics as st
 from openpyxl.utils import get_column_letter
 book=xl.load_workbook(d/'mmc1.xlsx')
 cached=xl.load_workbook(d/'mmc1.xlsx',data_only=True)
 a,b,c,e,f=book.worksheets
 assert [s.title for s in book.worksheets]==['Table SM'+str(i)for i in range(1,6)]
 sites=[]
 for i in range(4,25):
  row=[clean(t.value)for t in a[i]]
  assert row[5]=='32V'
  sites.append(dict(row=i,**dict(zip('sample ngu locality mineral description zone east north analysis'.split(),row))))
 save('sites',sites)
 byid={r['sample']:r for r in sites}
 zones=[];iso=[]
 for j,sample in zip(range(2,19,2),['12070801']*5+['08091027','08091024','08091004','08091002']):
  col=get_column_letter(j)
  def included(i):
   func='AVERAGE'if i==47 else 'STDEV'
   formula=c.cell(i,j).value
   assert formula.startswith('='+func+'(')and formula.endswith(')')
   cells=[]
   for part in formula.split('(')[1][:-1].split(','):
    if ':'in part:cells.extend(x for row in c[part]for x in row)
    else:cells.append(c[part])
   assert all(x.column==j and 8<=x.row<=46 for x in cells)
   assert len(set(x.coordinate for x in cells))==len(cells)
   return {x.coordinate for x in cells}
  use=included(47)
  spread=included(48)
  assert spread==use|({'F8','F9'}if col=='F'else set())
  rows=[]
  for i in range(8,47):
   x=c.cell(i,j)
   if x.value is None:continue
   rows.append(dict(zone=col,sample=sample,cell=x.coordinate,ordinal=c.cell(i,1).value,permil=x.value,
     cl_cell=c.cell(i,j+1).coordinate,shade=clean(c.cell(i,j+1).value),italic=int(x.font.i),used=int(x.coordinate in use),sd_used=int(x.coordinate in spread)))
  iso.extend(rows)
  kept=[r['permil']for r in rows if r['used']]
  vals=[r['permil']for r in rows]
  fmt=[r['permil']for r in rows if not r['italic']]
  assert len(kept)==len(use)
  avg=st.mean(kept);sd=st.stdev(kept)
  sheet_sd=st.stdev(r['permil']for r in rows if r['sd_used'])
  for i,v in [(47,avg),(48,sheet_sd)]:assert abs(cached[c.title].cell(i,j).value-v)<1e-9
  zones.append(dict(zone=col,sample=sample,locality=byid[sample]['locality'],name=c.cell(5,j).value,reported_n=c.cell(6,j).value,
    total=len(vals),kept=len(kept),sd_n=len(spread),sheet_sd=round(sheet_sd,5),mean=round(avg,5),sd=round(sd,5),all_mean=round(st.mean(vals),5),all_sd=round(st.stdev(vals),5),
    nonitalic=round(st.mean(fmt),5),low=min(vals),high=max(vals),omitted='|'.join(r['cell']for r in rows if not r['used']),
    avg_formula=c.cell(47,j).value[1:],sd_formula=c.cell(48,j).value[1:]))
 save('isotopes',iso);save('zones',zones)
 print('SM3',len(iso),sum(t['used']for t in iso))
 diffs=[]
 for i,j in [(0,1),(1,2),(2,3),(3,4),(0,4),(6,5),(8,7)]:
  l,r=zones[i],zones[j]
  out=dict(id=l['zone']+'-'+r['zone'],locality=l['locality'],start=l['name'],end=r['name'])
  for label,test in [('kept',lambda t:t['used']),('all',lambda t:True),('nonitalic',lambda t:not t['italic'])]:
   x,y=[[t['permil']for t in iso if test(t)and t['zone']==z['zone']]for z in (l,r)]
   v=st.mean(y)-st.mean(x)
   # Remove one spot anywhere on either side. This is a sensitivity bound, not a confidence interval.
   shifts=[st.mean(y)-st.mean(x[:h]+x[h+1:])for h in range(len(x))]+[st.mean(y[:h]+y[h+1:])-st.mean(x)for h in range(len(y))]
   out.update({label:round(v,5),label+'_min':round(min(shifts),5),label+'_max':round(max(shifts),5)})
  diffs.append(out)
 save('shifts',diffs)
 spots=[]
 def one(s,i,j,axis,sample,analyte,lod,unit):
  x=s.cell(i,j);v=x.value
  assert sample.split('-')[0]in byid
  num=isinstance(v,(float,int))
  assert num or v.startswith('<')
  spots.append(dict(sheet=s.title,cell=x.coordinate,sample=sample,element=analyte,value=v,unit=unit,lod=lod.value,lod_cell=lod.coordinate,
   flag=('numeric below LOD'if v<lod.value else 'numeric')if num else 'less than',axis=axis))
 for i in range(6,38):
  for j in range(2,16):one(b,i,j,'quartz',b.cell(i,1).value,b.cell(4,j).value,b.cell(5,j),'µg/g')
 ree=[]
 for j in range(4,13):
  lab=e.cell(3,j).value
  for i in range(4,25):one(e,i,j,'fluorite',lab,e.cell(i,1).value,e.cell(i,2),'ppm')
  values=[e.cell(i,j).value for i in range(9,23)]
  total=sum(values)
  assert abs(total-cached[e.title].cell(25,j).value)<1e-9
  assert e.cell(25,j).value=='=SUM('+e.cell(9,j).coordinate+':'+e.cell(22,j).coordinate+')'
  ree.append(dict(spot=lab,cell=e.cell(25,j).coordinate,formula=e.cell(25,j).value[1:],sum_ppm=round(total,6),
    low=sum(v<e.cell(i,j).value for i,v in enumerate(values,9)),Y_ppm=round(e.cell(6,j).value,6)))
 assert abs(st.mean(r['sum_ppm']for r in ree)-cached[e.title]['M25'].value)<1e-6
 assert abs(st.stdev(r['sum_ppm']for r in ree)-cached[e.title]['N25'].value)<1e-6
 save('trace',spots);save('ree',ree)
 print('trace',Counter((t['axis'],t['flag'])for t in spots))
 print('Ti',Counter(t['flag']for t in spots if t['element']=='Ti'))
 assert f['A20'].value=='Sample: 25051701'and f['E20'].value==0.00810689
 heating=[]
 for i in range(24,51):
  step,power,rad,gas,ratio,error,age,sigma=[f.cell(i,col).value for col in (1,2,13,14,15,16,17,18)]
  replay=math.log1p(f['E20'].value*ratio)/5.5492e-4
  assert step==i-23 and abs(replay-age)<.00051
  heating.append(dict(step=step,row=i,power_pct=power,radiogenic_pct=rad,release_pct=gas,ratio=ratio,ratio_sigma=error,age=age,sigma=sigma,
     replay=round(replay,6),plateau=int(11<=step<=21)))
 save('heating',heating)
 plateaus=[]
 for end in range(21,28):
  sub=heating[10:end]
  W=sum(t['sigma']**-2 for t in sub)
  age=sum(t['age']/t['sigma']**2 for t in sub)/W
  mswd=sum(((t['age']-age)/t['sigma'])**2 for t in sub)/(len(sub)-1)
  largest=max(abs(t['age']-s['age'])/math.hypot(t['sigma'],s['sigma'])for s,t in zip(sub,sub[1:]))
  plateaus.append(dict(end=end,start=11,n=len(sub),released=round(sum(t['release_pct']for t in sub),3),weighted_ma=round(age,6),
    internal_se=round(W**-.5,6),mswd=round(mswd,6),max_adjacent_z=round(largest,5),interpretation='Text §3.5'if end==21 else 'Sensitivity only'))
 save('plateaus',plateaus)
def corridor():
 from itertools import combinations
 a=med()
 codes=['2471','263592','','','49716']
 names=['Landsverk 1','Gudmundsgruve','Haugen 1','Haugen 2','Storsynken']
 records={(t['candidate'],t['code']):t for t in table('Overprint-records')}
 # Approximate star centres in PDF 2 Fig 1b (pdftoppm -scale-to 4272, crop x1620 y1880).
 # Only relative offsets, 200 m from x505 to 696. Figure 1a southern site taken separately.
 stars=[(588,262),(451,529),(790,1150),(810,1283)]
 rows=[]
 xy=lambda code:complex(*xy32(a[code]))
 for i,(c,label)in enumerate(zip(codes,names)):
  v=xy(c)if c else None
  t=dict(id=i+1,locality=label,code=c,row=a[c]['original_row']if c else '',e=round(v.real,3)if c else '',n=round(v.imag,3)if c else '',
   x=stars[i][0]if i<4 else '',y=stars[i][1]if i<4 else '',context='MED locality name lead'if c else 'No numbered Haugen name in L01')
  for tag in ['L01','L06','L34']:t[tag]=records[tag,c]['evidence']if c else ''
  t['other']=a[c]['strict_mapped_list']if c else ''
  rows.append(t)
 save('corridor',rows)
 origins={'MED 2471':xy('2471'),'SM1 row 4':complex(433449,6495851),'Guide p87 PDF':complex(433533,6495839)}
 targets={'MED 49716':xy('49716'),'NGM-37223':complex(*xy32(next(r for r in table('NGU-records')if r['site']=='NGM-37223')))}
 strips=[];perp=[]
 for src,o in origins.items():
  for target,q in targets.items():
   for mode in ['Three names','Fig 1b offsets']:
    pts={1:o,5:q}
    if mode=='Three names':pts[2]=xy('263592')
    else:
     for i,(x,y)in enumerate(stars[1:],2):pts[i]=o+complex(x-stars[0][0],stars[0][1]-y)*200/191
    # Minimum straight strip width. A supporting edge of the convex hull contains two points.
    def offsets(i,j):return [((t-pts[i])*abs(pts[j]-pts[i])/(pts[j]-pts[i])).imag for t in pts.values()]
    def width(l):return max(l)-min(l)
    m,i,j=min((width(offsets(i,j)),i,j)for i,j in combinations(sorted(pts),2))
    n=len(strips)+1;v=q-o
    strips.append(dict(id=n,north=src,south=target,model=mode,baseline_m=round(abs(v),2),az_grid=round(math.degrees(math.atan2(v.real,v.imag)),2),
                       width_m=round(m,2),edge=f'{i}-{j}',shift_per_side_m=round(max(0,(m-250)/2),2)))
    for k,w in zip(pts,offsets(1,5)):
     perp.append(dict(id=n,site=k,name=names[k-1],along_m=round(((pts[k]-o)*abs(v)/v).real,2),across_m=round(w,2)))
 save('strips',strips);save('offsets',perp)
 print('strip widths',[(r['id'],r['width_m'])for r in strips])
 # Compare the same three candidates with identical membership, no circular refitting.
 for k in ('L06','L34'):assert set(a)=={r['code']for r in table('Overprint-records')if r['candidate']==k}
 baseline=targets['MED 49716']-origins['MED 2471']
 axis=[]
 for c,t in a.items():
  w=(xy(c)-origins['MED 2471'])*abs(baseline)/baseline
  axis.append(dict(code=c,name=t['name'],row=t['original_row'],along_m=round(w.real,2),across_m=round(w.imag,2),inside=int(0<=w.real<=abs(baseline)+.001 and abs(w.imag)<=125),
    **{k:records[k,c]['evidence']for k in ['L01','L06','L34']}))
 save('axis',axis)
 print('axis',[(t['code'],t['across_m'])for t in axis if t['inside']])
 support=[]
 for c,t in a.items():
  x=xy(c);s=[]
  for o in origins.values():
   for q in targets.values():
    v=q-o;w=(x-o)*abs(v)/v
    if -.001<=w.real<=abs(v)+.001:s.append(round(w.imag,2))
  if s and min(map(abs,s))<=125:
   support.append(dict(code=c,name=t['name'],row=t['original_row'],n=sum(abs(b)<=125 for b in s),on_segment=len(s),
    low=min(s),high=max(s),other=t['strict_mapped_list'],**{k:records[k,c]['evidence']for k in ['L01','L06','L34']}))
 save('leads',support)
 print('leads',[(r['code'],r['n'])for r in support])
def growth():
 # Observation, proposed order and remaining alternatives are separate. Wording paraphrased.
 observations="""Storsynken|mega|4|Fig. 3e–f, §3.1 p. 6|An open epidote framework and a loose, etched quartz fragment survive.|Quartz was present before dissolution. The framework survives removal.|A positive quartz report can survive substantial loss. No dissolved fraction or fluid composition follows.
Storsynken|mega|11|§4.2, continued p. 12|Quartz cement is scarce and voids are open. Epidote dominates in relative terms.|The authors consider a deeper exposure and regional fragmentation.|No measured increase in epidote mass or continuous mapped fault.
Landsverk 1|mega|7|Fig. 5, also Fig. 6 p. 8|Feldspar and mica fragments occur in cores of zoned cement quartz.|The authors place fragmentation before enclosure in early quartz.|These are solid fragments. Temperature and salinity of primary fluid inclusions could not be measured (§3.2 p. 6).
Landsverk 1|mega|9|Fig. 8 and §4.1 p. 11|A discordant zone truncates quartz growth in crystal 12070801.|Authors interpret dissolution during growth. Compare inner and outer margins.|A zone mean is neither a paired spot across the contact nor a measurement of water composition.
Landsverk 1|mega|6|Fig. 4 and §3.1|Epidote cements fragments and replaces primary minerals, especially feldspar.|A second role for feldspar appears in the cavity fill. Fine albite, clay and stilbite group minerals occur late.|Shared mineral names conceal generations. Cavity K-feldspar dates one part of the history.
Landsverk 1|mega|13|Fig. 13 and conclusions|The paper links brecciation, epidote, quartz sealing and later cavity fill.|Dissolution of older quartz could supply silica to the new cement.|The heavy rim alone does not prove an influx of magmatic water. The 5 wt% NaCl system on p. 11 illustrates solubility.
Kåbuland 1|bj|30|No. 99 pp. 240–241 and Fig. 9 p. 245|Veinlets cut amphibolite. Fine green perthite occurs inside coarser material.|The author infers coarsening. Small quantities of monazite and xenotime are also described.|No Ce dominance or age for this change. The texture does not demonstrate brecciation.
Iveland feldspar|bj|35|Fig. 9 and unnumbered table pp. 245–246|The two types have nearly the same K and Na oxide contents.|The author favours transformation with no detectable replacement.|The photograph is Kåbuland 1. No sample numbers tie both oxide analyses to that photograph. No numerical analytical uncertainty.
Frøyså 4|bj|10|No. 12 pp. 220–221|Altered garnet and green to pink feldspar occur in the same working.|Garnet predates its dark products. The two textures have no stated mutual order.|A common later water is unproven. A section through the same alteration boundary could test this.
Ertveit 1|b|11|No. 9, Fig. 27 p. 121|Marlow mapped three adit levels in plan and section.|Bjørlykke explicitly ties the plan to no. 29 on p. 224.|This cannot locate the monazite contrast in workings 4 and 5.
Ertveit 1|bj|14|No. 29 p. 224|Euxenite stands on ilmenite plates and also occurs enclosed in ilmenite.|Both substrate growth and enclosure are reported.|A single universal order would lose one observation. Neither texture dates Ertveit 4.
Ertveit 4 and 5|bj|15|Nos. 32–33 p. 225|Monazite occurs at 4. A few shots at 5 exposed a quartz-rich dike with magnetite.|Unequal exposure is a competing explanation for a list contrast.|Ce dominance and a continuous contact remain open.
Knipan|b|14|Nos. 18–21 pp. 124–125|Three northern workings and a fourth about 500 m to the south. IV carries thortveitite.|The mineral points to Bjørlykke’s Knipan I as a lead.|Numbering systems differ. The small test pit numbered 67 has no secure match to Barth IV.
Knipan I|bj|23|No. 66 p. 233, citing Schetelig|Euxenite is placed earlier than thortveitite. Beryl is commonly later.|The account distinguishes small early grains of monazite, alvite, ilmenorutile and xenotime from partly younger large masses.|Secondary account. The 1922 paper alone does not establish the size sequence. Keep no. 67 separate.
Ljosland and three others|sc2|2|Occurrence and paragenesis p. 234|The author groups four occurrences and notes partly concurrent quartz and feldspar growth.|Some growth overlaps. The mineral list alone cannot order the remaining phases.|No pit-level assignment of individual grains.
Thortveitite|sc2|6|Optical description p. 238|Narrow altered rims occur around minute inclusions of radioactive minerals such as euxenite and monazite.|Inclusions predate the surrounding alteration.|A local radiation-related explanation remains possible. No pit or hydrothermal fluid identified.
Ljosland 10|bj|24|No. 72 p. 234|Chalcopyrite occurs in euxenite. Monazite and xenotime were found in waste rock.|Both rare-earth minerals grew partly later than the euxenite minerals in this account.|The catalogue alias Storsynken is a name link. No crosscut links these grains to the modern boxwork specimen.
Ljosland 10|bj|24|No. 72 p. 234, apatite paragraph|Prismatic apatite intersects yttrotitanite.|The intersection is local. The author classifies apatite as primary in the dike.|Intersections alone cannot date the breccia or specify a hydrothermal origin.
Ljosland 10|bj|24|No. 72 p. 234, cleveite paragraph|Four visits did not relocate a mineral attributed tentatively from museum material.|The author considers loss of access to the relevant part of the working.|Even repeated searches can leave the original locality uncertain."""
 save('growth',[dict(id=i,**dict(zip('locality file pdf locator observation reading limit'.split(),line.split('|'),strict=True)))for i,line in enumerate(observations.splitlines(),1)])
counts=dict(axis=202,cases=54,corridor=5,feldspar=4,growth=19,heating=27,isotopes=203,iv=8,leads=9,marks=20,members=35,neighbours=4202,
 offsets=48,pairs=159,plateaus=7,positions=1896,records=4504,ree=9,shifts=7,sites=21,sources=15,strips=12,tests=15,trace=637,vectors=5,zones=9)
def build(original=False):
 if original:
  sources();memberships();survey();census();chemistry();field();corridor();growth()
 a=mapped()
 assert len({(r['lon'],r['lat'])for r in a})==4504 and all(r['code']and not r['source_name']for r in a)
 assert Counter(t['map']for t in a)=={'NO':4150,'':348,'SE':6}
 assert Counter(t['type']for t in a)=={'Gruve':364,'Steinbrudd':4140}
 assert sum(bool(r['inside'])for r in read('positions'))==29 and sum(bool(r['within250'])for r in read('positions'))==56
 assert sum(bool(r['y_site']and r['n_site'])for r in read('pairs'))==73
 assert sum(bool(r['y_site']or r['n_site'])for r in read('pairs'))==76
 assert sum(int(r['inside'])for r in read('neighbours'))==2467
 assert sum(int(r['km5'])>0 for r in read('cases'))==11 and not any(t['shared250']for t in read('pairs'))
 assert all(float(t['hausdorff_m'])<.001 for t in read('iv'))
 assert {r['cell']for r in read('isotopes')if r['used']!=r['sd_used']}=={'F8','F9'}
 assert sum(t['flag']=='numeric below LOD'for t in read('trace'))==29
 assert sum(t['flag']=='less than'for t in read('trace'))==258
 assert sum(int(t['low'])for t in read('ree'))==0
 assert {t['id']for t in read('shifts')if float(t['kept'])<0}=={'D-F','N-L','R-P'}
 for r in read('shifts'):
  for col in ('kept','all','nonitalic'):
   for end in ('_min','_max'):assert float(r['kept'])*float(r[col+end])>0
 assert sum(t['n']=='6'for t in read('leads'))==7
 assert all(abs(float(r['age'])-float(r['replay']))<.00051 for r in read('heating'))
 assert {t['nearest']for t in read('tests')if t['basis']=='P1024'}=={'189679'}
 payload={}
 for k,n in counts.items():
  rows=read(k);fields=list(rows[0])
  assert len(rows)==n,(k,n,len(rows))
  if k in ('sources','members','positions','axis'):continue
  if k=='records':fields='site municipality code map type fid east north area_m2 captured updated layer'.split()
  if k=='neighbours':fields='site ngu inside grid_m'.split()
  payload[k]=[fields,[[r[h]for h in fields]for r in rows]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Knipan.json',b)
 print('Norway',len(b),'bytes')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Knipan*')if p.suffix in ('.csv','.json')}==manifest['knipan_audits']
 from study_pack import verify_register
 verify_register(root,'Knipan')
 a=mapped()
 assert {k for k in rows if k.startswith('KNO-')}=={t['site']for t in a}
 for t in a:
  k=t['site'];r=rows[k]
  assert abs(float(t['lon'])-r[0])<1e-6 and abs(float(t['lat'])-r[1])<1e-6
  assert r[3]=='Norway'and not r[4],(k,r[3:5])
  assert data['regional'][k]['source']=='KNO'
 for t in read('neighbours'):assert t['site']in rows and t['ngu']in rows
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

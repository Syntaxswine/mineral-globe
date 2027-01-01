"""Read Barbados Map 14 at two scales. The input rasters stay local.
Run with --sources to repeat from the sources, with --write as well to rebuild.
The public audit and globe checks do not need GIS, PDF or image libraries.
"""
from pathlib import Path
import csv,json,io,hashlib,math,sys,zipfile
from collections import Counter
d=Path('bim27')
root=Path('../..')
def digest(x):return hashlib.sha256(x).hexdigest()
def path(k):return root/('Vugg-Landing-'+k+'.csv')
def read(k):
 with path(k).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def save(k,rows):
 f=io.StringIO(newline='')
 w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 data=f.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv:
  if not path(k).exists()or path(k).read_bytes()!=data:path(k).write_bytes(data)
 else:assert path(k).read_bytes()==data,k
urls={
 "partA.pdf": "https://www.barbadosparliament.com/uploads/sittings/attachments/Barbados%20Physical%20Development%20Plan%20Amendment%20October%202023%20-%20Part%20A.pdf",
 "coast.tif": "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N13_00_W060_00_DEM/Copernicus_DSM_COG_10_N13_00_W060_00_DEM.tif",
 "brb.json": "https://www.geoboundaries.org/api/current/gbOpen/BRB/ADM0/",
 "brb.geojson": "https://www.geoboundaries.org/data/snapshots/64c2d8ecd0fe8481558ab931dbeeb8a5f74353ee79406e3b10576d22fb4e03ed/gbOpen/BRB/ADM0/geoBoundaries-BRB-ADM0.geojson",
 "parish.json": "https://www.geoboundaries.org/api/current/gbOpen/BRB/ADM1/",
 "parish.geojson": "https://www.geoboundaries.org/data/snapshots/64c2d8ecd0fe8481558ab931dbeeb8a5f74353ee79406e3b10576d22fb4e03ed/gbOpen/BRB/ADM1/geoBoundaries-BRB-ADM1.geojson",
 "ICZM.pdf": "https://coastal.gov.bb/wp-content/uploads/2023/04/ICZM-Plan_Vol2_Seg2_Final.pdf",
 "donovan.pdf": "https://www.mona.uwi.edu/geoggeol/JamGeolSoc/CJES%20Web%20page/CJESpdf/CJES%2038-3%20-%20Donovan.pdf",
 "myb24.pdf": "https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-barbados.pdf",
 "boletin.pdf": "https://www.semineral.es/websem/PdfServlet?archivo=Bol_Soc_Esp_Min_23_EJ.pdf&mod=archivos&subMod=publicaciones",
 "lillo.pdf":"https://etheses.whiterose.ac.uk/id/eprint/12721/1/247977.pdf",
 "elcobre.pdf": "https://diposit.ub.edu/server/api/core/bitstreams/73261180-bea1-40fc-a0c7-19c539bf5c6d/content"
}
mrds='https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10062303'
def register(put,links):
 for file in list(urls)[:9]:links['bim27/'+file]=urls[file]
 for t in read('sites'):
  if t['hold']:continue
  k=t['site']
  put(k,'BBQ',float(t['lon']),float(t['lat']),'Barbados',t['parish'],t['name'],t['status'],t['commodity'],'',t['class'],urls['partA.pdf']+'#page=227',t['legend'],
      file='bim27/partA.pdf',locator='Map 14 · PDF 227 · '+t['box']+' px · '+k,position='Approximate map area · no surveyed point',dated='Hydroterra 2016 on October 2023 plan')
# Dependencies below are loaded only on source replay.
def coast(m):
 c=max(cv2.findContours(m.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)
 return c.reshape(-1,2)
def lines(a):
 b=np.max(abs(a-[122,183,202]),axis=2)>46
 u=coast(cv2.morphologyEx(b.astype('uint8'),cv2.MORPH_OPEN,np.ones((3,3),'uint8')))
 tr=pyproj.Transformer.from_crs(4326,32621,always_xy=True)
 with rasterio.open(d/'coast.tif') as f:
  w=coast(f.read(1)>0)
  v=np.column_stack(tr.transform(*f.xy(w[:,1],w[:,0])))
 import shapely
 g=shapely.from_geojson((d/'brb.geojson').read_bytes())
 geo=np.column_stack(tr.transform(*shapely.get_coordinates(g).T))
 arc=shapely.LineString(geo); t=shapely.get_coordinates(arc.interpolate(np.arange(0,arc.length,12)))
 return u,v,t
def loc(p,xy):
 x,y=(xy-[830,1070]).T
 a,b,c,e=p
 return np.column_stack((a+c*x+e*y,b+e*x-c*y))
def solve(u,v,start=None):
 if start is None:
  xy=(v.min(0)+v.max(0))/2-((u.min(0)+u.max(0))/2-[830,1070])*[16.93,-16.93]
  start=[*xy,16.93,0]
 tree=cKDTree(v)
 # fixed point iterations with robust outlier downweighting
 p=np.asarray(start)
 for k in range(110):
  world=loc(p,u);dist,index=tree.query(world)
  wt=np.minimum(1, (125 if k<15 else 42)/np.maximum(dist,1))
  x,y=(u-[830,1070]).T;o=np.ones(len(u));z=o*0
  X=np.vstack((np.column_stack([o,z,x,y]),np.column_stack([z,o,-y,x])))
  w=np.tile(np.sqrt(wt),2)
  p2=np.linalg.lstsq(X*w[:,None],v[index].T.flatten()*w,rcond=None)[0]
  if max(abs(p2-p))<1e-5:break
  p=p2
 return p

def samples(a):
 r,g,b=a.transpose(2,0,1)
 # Fixed 8-connected cores in the actual JPEG. Keep every reviewed small fragment.
 L=(g>163)&(g<229)&(g-r>18)&(r-b>54)
 C=(g>=161)&(g<=187)&(r>=150)&(r-g<4)&(g-b>9)&(g-b<26)&(b>141)
 S=(r>210)&(g>182)&(g-b>115)&(r-g>3)
 hatch=cv2.morphologyEx(S.astype('uint8'),cv2.MORPH_CLOSE,np.ones((6,6),'uint8'))
 for key,mask in [('L',L),('C',C),('S',hatch)]:
  n,labels,stats,centroids=cv2.connectedComponentsWithStats(mask.astype('uint8'))
  for i,(x,y,w,h,count) in enumerate(stats[1:].tolist(),1):
   if key=='L' and count<5:continue
   if key=='C' and (count<10 or w<3 or h<3):continue
   if key=='S' and not(count>155 and w>9 and h>11 and count>w*h*.33):continue
   yy,xx=np.where(labels[y:y+h,x:x+w]==i)
   if key=='S':
    keep=S[y+yy,x+xx]
    yy,xx=yy[keep],xx[keep]
   j=np.argmin((xx+x-centroids[i,0])**2+(yy+y-centroids[i,1])**2)
   yield dict(colour=key,box=f'{x} {y} {w} {h}',pixels=count,u=x+int(xx[j]),v=y+int(yy[j]))
def patches():
 doc=fitz.open(d/'partA.pdf')
 result=[]
 for p,w,h in [(227,1655,2144),(145,1280,1468)]:
  xref,=[r[0]for r in doc[p-1].get_images()if r[2:4]==(w,h)]
  raw=doc.extract_image(xref)['image']
  result.append(cv2.imdecode(np.frombuffer(raw,dtype='uint8'),cv2.IMREAD_COLOR)[:,:,::-1].astype(int))
 return result

# Keys use the upper left of the classified core, in native PDF 227 image pixels.
names={ (242,242):'Unnamed',(194,373):'Bromefield',(140,404):'Bourbon',(424,564):'Welchtown',(293,716):'Blackbess',
 (364,1006):'Blowers Plumtree',(208,1025):'Unknown',(1119,1228):'Victoria',(902,1274):'Ellesmere',(528,1342):'Lears',
 (1141,1439):'Chapel',(587,1441):'Foster Hall Estates',(648,1456):'Foster Hall Estates',(329,1484):'Unknown',(346,1487):'Unknown',
 (1037,1507):'Edgecumbe',(1096,1511):'Carrington',(1038,1544):'',(670,1619):'Unknown',(1213,1689):'Foursquare',
 (1304,1694):'St. Martins',(1290,1696):'St. Martins',(1135,1704):'Lowthers',
 (412,386):'',(410,649):'',(253,750):'',(776,1386):'Unknown',(414,1440):'Green Hill',(361,1514):'Green Hill',(1239,1765):'Gemswick',
 (656,624):'Walkers Sands',(569,658):''}
legend={'L':('Existing Limestone Quarry','Limestone','Quarry','Mapped as existing in the survey · present activity unknown'),
 'C':('Closed Quarry','','Quarry','Mapped as closed in the survey · material unspecified'),
 'S':('Sand / Clay Mine','Sand / clay','Mine','Survey category combines sand and clay · exact product unassigned')}
def area(x,y):
 return next((a for a,polygon in parishes.items() if polygon.contains(sh.Point(x,y))),'')
def geometry():
 a,b=patches()
 u,v,t=lines(a)
 fits=[];controls=[]
 for label,base in [('GLO30',v),('BRB-ADM0',t)]:
  p=solve(u,base)
  for sector in range(-1,8):
   k=np.floor((np.arctan2(*(u-[830,1070]).T)/np.pi+1)*4)%8==sector
   q=solve(u[~k],base,p)if sector>=0 else p
   sample=u[k]if sector>=0 else u
   dist=cKDTree(base).query(loc(q,sample))[0]
   fits.append(q)
   controls.append(dict(outline=label,omit=sector if sector>=0 else 'none',training=len(u)-int(k.sum()),tested=len(sample),
    east=round(q[0],5),north=round(q[1],5),c=round(q[2],8),e=round(q[3],8),median_m=round(float(np.median(dist)),2),
    p95_m=round(float(np.percentile(dist,95)),2),max_m=round(float(dist.max()),2)))
 save('fits',controls)
 marks=list(samples(a));other=list(samples(b))
 # One 5-pixel fragment is entirely enclosed by the 12×10 H5 core's box.
 extra=[x for x in other if x['box']=='504 1148 3 2']
 assert len(extra)==1 and extra[0]['pixels']==5
 other.remove(extra[0])
 assert len(marks)==len(names)
 pts=lambda z:np.array([[r['u'],r['v']]for r in z])
 xy=pts(marks);second=pts(other)
 primary=loc(fits[0],xy)
 diffs=np.linalg.norm(np.array([loc(f,xy)for f in fits])-primary,axis=2)
 tr=pyproj.Transformer.from_crs(32621,4326,always_xy=True)
 # Predict the second rendering from the extent of visible fills. Confirm by colour, unique match and leave-one-out fit.
 Y=second
 X=np.column_stack((xy,np.ones(len(xy))))
 pick=cKDTree(Y).query(xy*.707+[31,-5])[1]
 ok=np.array([r['box']!='329 1484 3 2' for r in marks])
 assert len(set(pick[ok]))==len(other)==len(marks)-1
 used=set()
 for i,r in enumerate(marks):
  x,y,w,h=map(int,r['box'].split())
  name=names[x,y]
  cut=ok.copy();cut[i]=False
  pred=X[i]@np.linalg.lstsq(X[cut],Y[pick[cut]],rcond=None)[0]
  dist,j=cKDTree(Y).query(pred)
  if ok[i]:
   assert j==pick[i] and r['colour']==other[j]['colour']and dist<7 and j not in used,(r,j,dist)
   used.add(j)
  lon,lat=tr.transform(*primary[i])
  at=area(lon,lat)
  assert at
  key='BBQ-'+str(i+1).zfill(2)
  raw,commodity,method,status=legend[r['colour']]
  note='Map label nearby · operating identity unverified' if name not in ('','Unknown','Unnamed')else 'No identifying name'
  title=name if name not in ('','Unknown','Unnamed')else raw
  hold='' if ok[i]else 'Five-pixel core lacks a separate match at the second scale'
  r.update(key=key,label=name,name=title+' · '+key,**{'class':method},legend=raw,commodity=commodity,status=status,identity=note,
     inset_box=other[j]['box']if not hold else '',check_px=round(float(dist),2)if not hold else '',
     parish=at,lon=round(lon,5),lat=round(lat,5),alt_m=round(float(diffs[9,i]),1),
     stress_m=round(float(max(diffs[:,i])),1),site=key if not hold else '',hold=hold)
 assert len(used)==len(other)
 save('sites',marks)
 return marks
def load():
 global cv2,fitz,np,rasterio,pyproj,cKDTree,sh,parishes
 import cv2,fitz,numpy as np,rasterio,pyproj,shapely as sh
 from scipy.spatial import cKDTree
 parishes={f['properties']['shapeName']:sh.from_geojson(json.dumps(f['geometry'])) for f in json.loads((d/'parish.geojson').read_bytes())['features']}
def checks(marks):
 # Printed coordinates do not identify excavation centroids. Preserve both roles.
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 with zipfile.ZipFile('mrds.zip')as f:
  rec=next(r for r in csv.DictReader(io.TextIOWrapper(f.open('mrds.csv'),'utf-8-sig'))if r['dep_id']=='10062303')
 assert (rec['state'],rec['country'],rec['longitude'],rec['latitude'],rec['dev_stat'])==('Saint Lucy','Barbados','-59.61988','13.12117','Producer')
 def dms(a,b,c):return a+b/60+c/3600
 plant=-dms(59,38,47),dms(13,17,6)
 def chk(key,title,x,y,note,source):
  dd=lambda a,b:round(g.inv(x,y,a,b)[2],1)
  distance,k=min((dd(r['lon'],r['lat']),r['key'])for r in marks if r['site'])
  return dict(key=key,name=title,lon=round(x,7),lat=round(y,7),parish=area(x,y),plant_m=dd(*plant),nearest=k,distance_m=distance,note=note,url=source)
 rows=[chk('10062303',rec['site_name'],float(rec['longitude']),float(rec['latitude']),
    'MRDS TC35640 · Saint Lucy · limestone · producer at entry · first production 1984. Withhold the conflicting position. No move to the plant or merge by proximity.',mrds),
  chk('Checker','Arawak plant approach',*plant,'Donovan p. 25, Stop 1. The directions lead to the cement plant, not the quarry face. Plan §3.10.3.1 separately identifies a supplying quarry in Checker Hall.',urls['donovan.pdf']+'#page=5'),
  chk('Chapel','Chapel Quarry',-dms(59,29,15),dms(13,8,8),'Donovan p. 28 describes cut limestone blocks. Compare the Chapel label on Map 14. The field coordinate is approximate. No additional map pin.',urls['donovan.pdf']+'#page=8')]
 for i,title,reported in [(4,'Black Bess','Saint Lucy'),(9,'Lears','Saint George')]:
  r=marks[i]
  rows.append(chk(r['key'],title,r['lon'],r['lat'],'ICZM p. 192 gives '+reported+'. Similar map label, different parish under the boundary test. The shared name cannot establish identity.',urls['ICZM.pdf']+'#page=106'))
 save('checks',rows)

def archive():
 doc=fitz.open('portal72/oz.pdf')
 x,=[r[0] for r in doc[12].get_images()if r[2:4]==(1832,2951)]
 a=np.frombuffer(fitz.Pixmap(doc,x).samples,'uint8').reshape(2951,1832)
 # No stitching across the tunnel. Count long runs before and after a one-pixel dropout test.
 def long(ink):
  ends=np.flatnonzero(np.diff(np.r_[0,ink*1,0])).reshape(-1,2)+510
  return ' '.join(f'{i}-{j-1}'for i,j in ends if j-i>=18)
 out=[]
 for y in [*range(1120,1153),*range(1194,1217)]:
  ink=a[y,510:808]<128
  first=long(ink)
  ink[1:-1]|=ink[:-2]&ink[2:]
  closed=long(ink)
  out.append(dict(y=y,side='above'if y<1153 else 'below',raw=first,bridged=closed,n=len(first.split()),m=len(closed.split()),scan_sha256=digest(a[y,510:808].tobytes())))
 save('section',out)

# Table 4, printed p. 9. Keep a count once per sample block. Never multiply by number of subtypes.
inc=[
 ('Co-06','Quartz',40,'Ia','Primary','-42 a -50','-3.4 a -3.8','-60 a -67','435-370','4.5–6','Aqueous and carbonic. The text also allows pseudosecondary trapping for type I.'),
 ('Co-06','Quartz','','IIa','Shared heading','-51 a -55','-6 a -8','','330-325','about 10','Aqueous with precipitates. Primary heading sits on Ia. No repeated timing printed for IIa.'),
 ('Co-06','Quartz','','IIIa','Secondary','-38 a -50','-3 a -0.5','','300-246','<5.7','Fracture planes. The prose groups quartz and calcite salinities.'),
 ('Co-08','Ankerite',6,'IV','Primary','','-8 a -10','','208-190','about 12','Central clusters. Sodium and potassium are suggested in the text. No Te printed here and no ion concentrations.'),
 ('Co-08','Ankerite','','IIIb','Secondary','-36 a -50','-7 a -10','','120-85','10.4 and 14','Two figures in the prose. No assignment of either figure to a specific inclusion.'),
 ('MT-01','Barite',42,'Ib','Primary','-52 a -50','-3 a -5','-55.6 a -61','','4.5–6','Aqueous and carbonic. Table 4 wraps the minus sign before 61. Text also allows pseudosecondary trapping.'),
 ('MT-01','Barite','','IIb','Primary','-51','-9.5 a -16','','','about 10','Aqueous with precipitates. Type-level estimate preserved despite the broad ice interval.'),
 ('MT-01','Barite','','IIId','Secondary','-38 a -50','-19 a -23','','','15–25','Fracture hosted. The printed salinity summary is not a conversion of these endpoints.'),
 ('Sph','Calcite',6,'IIIc','Primary','-38 a -50','-3.6 a -0.1','','180','<5.7','Isolated. Sph is the sample entry, not an identification of sphalerite as host.')]
def studies():
 fluids=[]
 for i,row in enumerate(inc,1):
  r=dict(zip('sample host block_n key timing Te Tm_ice Tm_CO2 Th prose_wt note'.split(),row))
  r.update(row=i,stage=1 if i<=5 else 3,prose='8' if row[3][0]=='I' and not row[3].startswith(('III','IV')) else '9',
   method='Microthermometry',location='El Cobre · Linares–La Carolina district · Spain',url=urls['boletin.pdf']+'#page=13')
  fluids.append(r)
 save('fluids',fluids)
 events=[
 ('ES1',7,'p. 3 · final paragraph','Early quartz, chalcopyrite and pyrite','Galena and ankerite','Stage 1. Early minerals enclosed in galena. No order within either set.','Ia IIa'),
 ('ES2',7,'p. 3 · final paragraph','Brecciation after stage 1','Clear quartz and chalcopyrite','Stage 2. Tiny inclusions prevent thermal characterization on p. 10.',''),
 ('ES3',8,'pp. 3–4 · Fig. 2 and continuation','Renewed brecciation','Barite, pyrite and calcite','Stage 3 incorporates earlier material. A mineral name can recur.',''),
 ('ES4',14,'p. 10 · items 3–4','Main-stage barite','Late calcite','Stage 3. The plot borrows a temperature for barite. Only the calcite has a printed Th here.','Ib IIb IIIc'),
 ('CU1',31,'p. 307 · Fig. 12C','Vein margins','Inward sulfide growth','Gitanilla. Comb texture tracks direction. No order between pyrite and chalcopyrite.',''),
 ('CU2',35,'p. 311 · Fig. 16D','Calcite','Sericite and pyrite','Replacement in the anhydritic stockwork.',''),
 ('CU3',39,'p. 315 · Fig. 19D','Anhydrite nodules','Quartz and sericite veins','Crosscutting in stratiform ore.',''),
 ('CU4',39,'p. 315 · Fig. 19E','Compacted nodular fabric','Kaolinite, quartz and pyrite vein','Vein cuts the fabric. No order among vein minerals.',''),
 ('CU5',39,'p. 315 · Fig. 19F','Tabular anhydrite','Pyrite and quartz','Replacement. Do not assume the same event as the adjacent panel.','')]
 save('growth',[dict(key=k,pdf_page=p,locator=loc,earlier=a,later=b,reading=text,compare=codes,url=urls['elcobre.pdf'if k.startswith('CU')else 'boletin.pdf']+'#page='+str(p))for k,p,loc,a,b,text,codes in events])
oz='https://pmi.spmi.ru/pmi/article/download/14861/14731'
# Manual transcription of selected fields on two quartz sheets, Appendix II.3.
# Type, L/V %, Te raw and corrected, Tmi raw and corrected, Th. Do not repair temperatures.
lc31="""s? 95 -51.8 -51.4 -23.5 -23.3 114.2
p? 95 -44.5 -44.2 -23.7 -23.5 83.1?
s 90 -48.6 -48.3 -24.0 -23.8 -
s 90 -54.3 -53.9 -23.8 -23.6 103.5
s 92 -54.1 -53.7 -24.0 -23.8 105.8
s 90 -53.6 -53.2 -24.2 -24.0 106.8
s 90 -53.5 -53.1 -24.1 -23.9 105.9
s 92 -54.7 -54.3 -24.1 -23.9 106.0
s 92 -55.7 -55.3 -24.2 -24.0 105.6
s 90 -55.2 -54.8 -24.1 -23.9 105.6
s 95 -54.8 -54.4 -23.4 -23.2 -
s 95 -52.4 -52.0 -23.8 -23.6 102.3
s? 95 -54.1 -53.7 -23.9 -23.7 105.2
s? 90 -52.5 -52.1 -23.7 -23.5 118.5
s? 95 -52.7 -52.3 -23.5 -23.3 -
s? 92 -53.9 -53.5 -23.7 -23.5 107.4
s 92 -52.8 -52.4 -23.8 -23.6 133.1
s? 95 -52.7 -52.3 -23.9 -23.7 -
s 90 -52.6 -52.2 -23.4 -23.2 110.4"""
lc10="""s 70 -30.0 -29.8 -12.6 -12.5 253.0
s 80 -27.0 -26.8 -11.1 -11.0 246.0
s 90 -28.0 -27.8 -13.0 -12.9 -
s 70 -28.5 -28.3 -11.0 -10.9 -
s 80 -30.0 -29.8 -10.7 -10.6 -
s 70 -26.0 -25.8 -11.4 -11.3 -
s 90 -29.0 -28.8 -7.9 -7.8 -
s 80 -27.5 -27.3 -13.1 -13.0 289.0
s 75 -27.0 -26.8 -11.5 -11.4 279.0
s 85 -26.5 -26.3 -11.0 -10.9 -
s 85 -47.0 -46.7 -23.2 -23.0 -
s? 90 -50.0 -49.7 -21.0 -20.9 106.0
s? 60 -51.0 -50.6 -27.9 -27.7 197.0
s? 70 -50.9 -50.5 -23.8 -23.6 -
s? 80 -50.0 -49.7 -23.5 -23.3 125.0
s? 80 -50.7 -50.3 -23.6 -23.4 253.0
s? 95 -50.0 -49.7 -23.5 -23.3 131.5
s? 90 -50.2 -49.8 -23.5 -23.3 115.5
s? 95 -49.0 -48.7 -19.2 -19.1 -
s? 95 -50.5 -50.1 -20.0 -19.9 -
s? 90 -49.6 -49.3 -23.6 -23.4 -
s? 90 -48.9 -48.6 -19.0 -18.9 -
s? 90 -49.5 -49.2 -24.4 -24.2 110.0
s 85 -27.0 -26.8 -6.0 -6.0 -
s 85 -26.0 -25.8 -5.2 -5.2 -
s? 65 -53.4 -53.0 -23.2 -23.0 -
s? 75 -52.5 -52.1 -20.2 -20.1 -
s? 95 -51.8 -51.4 -24.5 -24.3 -
s? 95 -50.5 -50.1 -24.0 -23.8 -
s? 85 -52.5 -52.1 -23.9 -23.7 -"""
# A pair gives the magnitudes of raw/corrected readings below zero, in the
# last printed digit (0.01 on sheet 52490, 0.1 elsewhere). Explicit + is
# positive. The dot marks a blank. Columns Te, Tmi only, in physical row order.
other_sheets=[
 (409,"52490","90174/3a","Renegadero","Q",""". 350/348
. 340/338
. 340/338
. .
. .
1830/1817 350/348
. .
1850/1837 330/328
. 420/417
. .
. .
980/973 580/576
1000/993 570/566
. .
. .
. .
930/923 300/298
1150/1142 410/407
1930/1916 510/506
1010/1003 570/566
1110/1102 460/457
1050/1043 490/487
. .
1050/1043 430/427
. .
1360/1350 360/357
. 490/487
1140/1132 620/616
. .
950/943 80/79
1030/1023 450/447
. .
1090/1082 470/467"""),
 (410,"53664","9098/6","Mylonite Sta. Elena","Q","""59/59 28/28
60/60 31/31
64/64 28/28
66/66 38/38
68/68 30/30
57/57 32/32
65/65 21/21
69/69 29/29
65/65 27/27
55/55 25/25
55/55 25/25
61/61 17/17
70/70 24/24
62/62 25/25
62/62 17/17
64/64 24/24"""),
 (411,"52509","90138/2","San Juan","Q","""522/518 246/244
518/514 250/248
518/514 255/253
520/516 245/243
508/504 249/247
518/514 250/248
518/514 251/249
531/527 249/247
515/511 249/247
505/501 251/249
505/501 247/245
505/501 248/246
495/492 245/243
507/503 251/249
505/501 250/248
493/490 249/247
489/486 250/248
501/497 251/249
521/517 252/250
505/501 252/250
497/494 248/246
498/495 248/246
520/516 252/250
493/490 250/248
501/497 238/236
504/500 243/241
508/504 240/238
485/482 245/243
519/515 242/240
517/513 248/246
505/501 247/245
496/493 248/246"""),
 (413,"53424","79/1","Fernandina","Bt","""257/255 21/21
255/253 53/53
305/303 66/66
290/288 75/74
265/263 31/31
260/258 56/56
286/284 65/65
275/273 40/40
260/258 46/46
277/275 60/60
276/274 53/53
285/283 40/40
307/305 102/101
305/303 104/103
662/657 134/133
635/631 146/145
638/634 154/153
520/516 73/72
670/665 204/203
680/675 188/187
550/546 44/44
580/576 100/99
540/536 55/55
102/101 27/27
100/99 21/21
634/630 166/165
8/8 5/5
629/625 142/141
400/397 114/113
638/634 167/166"""),
 (414,"53918","129/9","Cañada Incosa","Q","""125/124 10/10
121/120 +33/.
35/35 2/2
505/501 242/240
480/477 242/240
385/382 148/147
390/387 116/115
400/397 108/107
405/402 122/121
398/395 142/141
379/376 143/142
404/401 144/143
388/385 139/138
391/388 139/138
383/380 142/141
403/400 140/139
409/406 139/138
497/494 186/185
503/499 241/239
496/493 233/231
455/452 281/279
516/512 245/243
500/497 244/242
435/432 134/133
450/447 164/163
445/442 103/102
425/422 122/121
469/466 115/114
428/425 122/121
445/442 125/124"""),
 (416,"53425","288/1","Torrecillas","Bt","""235/233 15/15
230/228 7/7
225/223 7/7
25/25 15/15
10/10 6/6
10/10 5/5
20/20 13/13
261/259 49/49
30/30 8/8
55/55 8/8
285/283 100/99
290/288 101/100
630/626 313/311
629/625 265/263
640/636 312/310
50/50 19/19
376/373 41/41
400/397 61/61
670/665 308/306
440/437 31/31
630/626 314/312
65/65 23/23
660/655 265/263
657/652 334/332
660/655 281/279
380/377 68/68
420/417 128/127
480/477 226/224
490/487 229/227
489/486 230/228
490/487 230/228
290/288 93/92
300/298 92/91
310/308 200/199
400/397 66/66
400/397 69/69
400/397 66/66
659/654 288/286
683/678 334/332
450/447 121/120
535/531 142/141
665/660 188/187
665/660 215/213
553/549 154/153
674/669 184/183
515/511 203/202
670/665 165/164
685/680 185/184
685/680 186/185"""),
 (417,"51919","59/5","Ojo Vecino","Q","""33/31 21/21
35/33 7/7
38/35 22/22
70/65 22/22
45/42 25/25
22/21 10/10
43/40 11/11
25/23 10/10
14/13 6/6
50/47 28/28
40/37 13/13
37/35 28/28
80/75 31/31
42/39 22/22
34/32 18/18
36/34 17/17
35/33 17/17
34/32 16/16
35/33 14/14
32/30 12/12
34/32 12/12
. 29/29
. 27/27
. 28/28
. 30/30
. 33/33
. 25/25
40/37 20/20
35/33 13/13
35/33 22/22
49/46 23/23
42/39 21/21
100/93 35/35
45/42 25/25
43/40 22/22
60/56 31/31
63/59 31/31
21/20 13/13
65/61 35/35
59/55 33/33
45/42 34/34
45/42 30/30
25/23 11/11
41/38 28/28
43/40 10/10
29/27 9/9
26/24 10/10
25/23 7/7
35/33 20/20"""),
 (418,"53663","90148/2","Torrecillas","Q","""85/84 13/13
91/90 15/15
78/77 18/18
84/83 14/14
85/84 16/16
93/92 18/18
98/97 14/14
91/90 17/17
78/77 17/17
79/78 16/16
85/84 17/17
93/92 16/16
83/82 19/19
90/89 17/17
91/90 16/16
92/91 18/18
88/87 16/16
80/79 16/16
85/84 10/10""")
]
def compare_factors(rows):
 from decimal import Decimal as D,ROUND_HALF_UP
 tests=[];factors=[]
 def check(page,sheet,sample,site,host,vals):
  url=urls['lillo.pdf']+'#page='+str(page)
  for i,col in enumerate(('Te','Tmi')):
   key=sheet+'-'+col
   n=matches=trial=unchanged=0
   for j,pairs in enumerate(vals,1):
    raw,printed=pairs[i]
    result=dict(key=key,ordinal=j,raw=raw,reported=printed,factor_0933='',trial_0993='',matches='')
    if printed:
     assert D(raw)<0 and D(printed)<0
     n+=1
     a,b=[str((D(raw)*D(k)).quantize(D(printed),rounding=ROUND_HALF_UP)) for k in ('.933','.993')]
     result.update(factor_0933=a,trial_0993=b,matches=' '.join(label for value,label in [(a,'.933'),(b,'.993'),(raw,'1')]if value==printed))
     matches+=a==printed
     trial+=b==printed
     unchanged+=raw==printed
    tests.append(result)
   factors.append(dict(key=key,page=page,sheet=sheet,sample=sample,locality=site,host_mark=host,column=col,rows=len(vals),
    tested=n,match_0933=matches,match_0993=trial,unchanged=unchanged,url=url))
 for p,s,sample,site,host,text in other_sheets:
  def value(k):
   if k=='.':return ''
   return str(D(int(k) if k.startswith('+')else -int(k)).scaleb(-2 if p==409 else -1))
  check(p,s,sample,site,host,[[['','']if v=='.'else list(map(value,v.split('/')))for v in row.split()]for row in text.splitlines()])
 for sample in ('LC129-10','LC129-31'):
  sheet=[t for t in rows if t['sample']==sample]
  r=sheet[0]
  check(r['page'],r['sheet'],sample,r['locality'],'Q',[[[t[col+'_raw'],t[col+'_cor']]for col in ('Te','Tmi')]for t in sheet])
 save('controls',tests)
 save('factors',sorted(factors,key=lambda r:r['page']))
def check_factors():
 from decimal import Decimal as D,ROUND_HALF_UP
 groups=read('factors');tests=read('controls')
 assert len(groups)==20 and len(tests)==614
 assert Counter(t['page']for t in groups)=={str(p):2 for p in range(409,419)}
 assert Counter(t['matches']for t in tests)=={'.933':43,'.993':386,'.993 1':140,'.933 .993 1':9,'':36}
 assert [(t['key'],t['ordinal'],t['raw'])for t in tests if t['raw']and not t['reported']]==[('53918-Tmi','2','3.3')]
 paired={(t['key'],t['column']):t for t in read('correction')}
 linked={(t['sheet'],t['ordinal']):t['key']for t in read('quartz')}
 for r in groups:
  values=[t for t in tests if t['key']==r['key']]
  assert [int(t['ordinal'])for t in values]==list(range(1,int(r['rows'])+1))
  assert r['url']==urls['lillo.pdf']+'#page='+r['page']
  totals=Counter()
  for t in values:
   label=linked.get((r['sheet'],t['ordinal']))
   if label:
    ref=paired.pop((label,r['column']))
    assert all(t[k]==ref[k]for k in ('raw','reported','factor_0933','trial_0993'))
   if not t['reported']:
    assert not(t['matches']or t['factor_0933']or t['trial_0993'])
    continue
   totals['tested']+=1
   digits=D('0.01'if r['page']=='409'else '0.1')
   hit=[]
   for k,col,flag in (('.933','factor_0933','match_0933'),('.993','trial_0993','match_0993'),('1','raw','unchanged')):
    value=(D(k)*D(t['raw'])).quantize(digits,rounding=ROUND_HALF_UP)
    assert str(value)==t[col]
    if value==D(t['reported']):
     totals[flag]+=1;hit.append(k)
   assert hit and ' '.join(hit)==t['matches']
   assert (r['key']=='51919-Te')==('.993' not in hit)
  assert all(totals[k]==int(r[k]) for k in ('tested','match_0933','match_0993','unchanged'))
 assert not paired and sum(int(t['tested'])for t in groups)==578

def lillo():
 from decimal import Decimal as D,ROUND_HALF_UP
 def calc(v,k):
  return str((D(v)*D(k)).quantize(D('.1'),rounding=ROUND_HALF_UP))
 rows=[];tests=[]
 source=urls['lillo.pdf']+'#page='
 for sample,ref,site,page,raw in [('LC129-10','51914','Cañada Incosa',415,lc10),('LC129-31','53665','El Cobre',412,lc31)]:
  for n,row in enumerate(raw.splitlines(),1):
   tag,lv,te,ec,ti,ic,th=row.split()
   key=sample+'-'+str(n).zfill(2)
   rows.append(dict(key=key,sample=sample,locality=site,host='Quartz',sheet=ref,page=page,ordinal=n,
    type_mark=tag,lv_percent=lv,Te_raw=te,Te_cor=ec,Tmi_raw=ti,Tmi_cor=ic,Th_text=th if th!='-'else'',Th='' if th=='-'or '?'in th else th,
    review='Faint digit in scan. Reading tentative, excluded from numerical Th.'if '?'in th else '',url=source+str(page)))
   for col,value,reported in [('Te',te,ec),('Tmi',ti,ic)]:
    a,b=calc(value,'0.933'),calc(value,'0.993')
    tests.append(dict(key=key,column=col,raw=value,reported=reported,factor_0933=a,match_0933=int(a==reported),trial_0993=b,match_0993=int(b==reported)))
 save('quartz',rows);save('correction',tests)
 compare_factors(rows)
 save('edx',[dict(sample='LC129-10',locality='Cañada Incosa',host='Quartz',element=e,method='Frozen inclusion · SEM/EDX · Barcelona',
  result='Reported present',concentration='',individual_row='',scope='Fig. 6.17 · qualitative · type Ic discussion. No row key. Not the rejected type Ib analyses.',
  reading=source+'293',spectrum=source+'308',method_url=source+'377',appendix=source+'415')for e in ('Cl','Na','Ca','K')])
 print('Below zero pairs',len(tests),Counter((t['column'],t['match_0933'],t['match_0993'])for t in tests))

def sources():
 files={'bim27/'+k:v for k,v in urls.items()}
 files['portal72/oz.pdf']=oz
 files['mrds.zip']='https://mrdata.usgs.gov/mrds/'
 out=[];pages=[]
 for file,url in files.items():
  name=Path(file).name
  raw=Path(file).read_bytes()
  out.append(dict(file=file,url=url,bytes=len(raw),sha256=digest(raw)))
  page_list={'partA.pdf':[143,145,227],'ICZM.pdf':[106],'myb24.pdf':[4],'donovan.pdf':[5,8],
   'boletin.pdf':[5,7,8,9,11,12,13,14,15],'elcobre.pdf':[1,2,31,35,39],'oz.pdf':[13],'lillo.pdf':[1,264,265,289,291,293,296,308,309,377,*range(409,419)]}.get(name,[])
  if not page_list:continue
  pdf=fitz.open(file)
  for i in page_list:
   p=pdf[i-1]
   pages.append(dict(file=file,page=i,gray_sha256=digest(p.get_pixmap(colorspace=fitz.csGRAY,alpha=False).samples),url=url+'#page='+str(i)))
 save('sources',out)
 save('pages',pages)
def related(name):
 with (root/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def pack():
 with (root/'Vugg-Bukuka-trace.csv').open(encoding='utf-8-sig',newline='')as f:
  pin,=[s for s in csv.DictReader(f)if s['item']=='3/56']
 assert 'pit 18'in pin['evidence']
 modern=[{k:v for k,v in t.items()if k in 'sample host table_row timing phase wt_pct_NaCl_eq Th_C Raman_gas table_url qualification'.split()}for t in related('Kukulbey')if t['sample']=='Buk-4']
 assert [r['table_row']for r in modern]==['13','14','15']and all('No pit' in r['qualification']for r in modern)
 return dict(urls=urls,archive=oz+'#page=13',older=pin['page_url'],modern=modern,**{k:read(k)for k in ('checks','section','growth','fluids','sites','fits','quartz','edx','correction','terrain','controls','factors')})
def thermal_check():
 from decimal import Decimal as D,ROUND_HALF_UP
 E=read('edx')
 assert {r['element']for r in E}=={'Cl','K','Ca','Na'}and len(E)==4
 assert all(r['sample']=='LC129-10' and r['locality']=='Cañada Incosa'and not (r['concentration']or r['individual_row'])for r in E)
 rows=read('quartz');trials=read('correction')
 assert len(rows)==49 and len(trials)==98
 assert sum(bool(t['Th'])for t in rows)==25
 assert [t['key']for t in rows if t['review']]==['LC129-31-02']
 for sample,page,n in [('LC129-10','415',30),('LC129-31','412',19)]:
  keep=[r for r in rows if r['sample']==sample]
  assert [int(t['ordinal'])for t in keep]==list(range(1,n+1))
  assert all(r['host']=='Quartz'and r['page']==page and r['url']==urls['lillo.pdf']+'#page='+page for r in keep)
 pairs={(r['key'],col):(r[col+'_raw'],r[col+'_cor'])for r in rows for col in ('Te','Tmi')}
 lower=[];upper=[]
 for t in trials:
  raw,printed=pairs.pop((t['key'],t['column']))
  assert (raw,printed)==(t['raw'],t['reported'])
  a,b=abs(D(raw)),abs(D(printed))
  lower.append((b-D('.05'))/a);upper.append((b+D('.05'))/a)
  for k,flag in [('factor_0933','0'),('trial_0993','1')]:
   code=k.split('_')[1]
   v=(D('0.'+code[1:])*D(raw)).quantize(D('.1'),rounding=ROUND_HALF_UP)
   assert v==D(t[k]) and str(int(v==D(printed)))==t['match_'+code]==flag
 assert not pairs and max(lower)==D('.993')and min(upper)==D('49.85')/D('50.2')

def terrain(marks):
 import shapely as sh
 meta=json.loads((d/'brb.geojson').read_bytes())
 poly=sh.from_geojson(json.dumps(meta['features'][0]['geometry']))
 tr=pyproj.Transformer.from_crs(4326,32621,always_xy=True)
 outline=sh.transform(poly,tr.transform,interleaved=False)
 details=[]
 with rasterio.open(d/'coast.tif')as f:
  w=coast(f.read(1)>0)
  coords=np.column_stack(tr.transform(*f.xy(w[:,1],w[:,0])))
  for r in marks:
   pt=sh.Point(float(r['lon']),float(r['lat']))
   m=sh.transform(pt,tr.transform,interleaved=False)
   value=float(next(f.sample([(pt.x,pt.y)]))[0])
   assert poly.contains(pt) and value>0
   ref=parishes[r['parish']]
   margin=m.distance(sh.transform(ref.boundary,tr.transform,interleaved=False))
   details.append(dict(key=r['key'],dem_m=round(value,1),to_coastal_cell_m=round(float(cKDTree(coords).query([m.x,m.y])[0]),1),
    to_adm0_m=round(m.distance(outline.boundary),1),to_parish_boundary_m=round(margin,1),
    near_boundary=int(margin<=float(r['stress_m']))))
 save('terrain',details)

def audit():
 thermal_check();check_factors()
 land=read('terrain')
 assert len(land)==32 and all(float(t['dem_m'])>0 for t in land)
 assert land[29]['key']=='BBQ-30' and float(land[29]['to_coastal_cell_m'])>780
 marks=read('sites')
 assert len(marks)==32 and len({r['box']for r in marks})==32
 assert {r['key'] for r in marks if r['hold']}=={'BBQ-14'}
 assert Counter(r['colour']for r in marks if r['site'])==dict(L=22,C=7,S=2)
 assert len({r['inset_box'] for r in marks if r['site']})==31
 assert all((r['site']==r['key']and r['inset_box']and float(r['check_px'])<1.3)if not r['hold'] else not(r['site']or r['inset_box']) for r in marks)
 fits=read('fits')
 assert len(fits)==18 and max(float(x['stress_m'])for x in marks)<33
 assert sum(int(x['tested']) for x in fits[1:9])==int(fits[0]['tested'])==5819
 for r in marks:
  x,y,w,h=map(int,r['box'].split())
  assert x<=int(r['u'])<x+w and y<=int(r['v'])<y+h
  assert -59.7<float(r['lon'])<-59.4 and 13<float(r['lat'])<13.35
  assert bool(r['commodity'])==(r['colour']!='C')
 rows=read('checks')
 assert rows[0]['parish']=='Saint Michael'and float(rows[0]['plant_m'])>18000 and rows[1]['parish']=='Saint Lucy'
 assert rows[2]['nearest']=='BBQ-11'
 assert rows[3]['parish']=='Saint Peter'and rows[4]['parish']=='Saint Michael'
 cuts=read('section')
 assert len(cuts)==56 and sum(t['n']=='3'for t in cuts)==52 and [t['y']for t in cuts if t['m']!='3']==['1212']
 for t in cuts:
  for k,n in [('raw','n'),('bridged','m')]:
   assert int(t[n])==len(t[k].split())
   for piece in t[k].split():
    a,b=map(int,piece.split('-'))
    assert 510<=a<b<=807 and b-a>=17
 fluids=read('fluids')
 assert len(fluids)==9 and sum(int(r['block_n']or 0) for r in fluids)==94
 for i,r in enumerate(fluids):
  assert list(r.values())[:11]==[str(v)for v in inc[i]]
  assert bool(r['Th'])==(r['host']!='Barite')
 assert {r['key'] for r in fluids if r['Tm_CO2']}=={'Ia','Ib'}
 assert len(read('growth'))==9
 assert all(not x['compare']for x in read('growth')if x['key'].startswith('CU'))
 assert len(read('pages'))==42 and len(read('sources'))==14
 assert set(t['url']for t in read('sources'))>=set(urls.values())
 data=pack()
 p=root/'Vugg-Landing.json'
 if '--write'in sys.argv and '--sources'in sys.argv:
  p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Map 14, 31 matched areas and one held. Five checks. 56 section rows, nine thermal groups, 49 inclusion rows, four detections, 578 calibration comparisons and nine texture or stage records.')
def verify(data,rows,manifest,original):
 audit()
 assert {p.name:digest(p.read_bytes())for p in root.glob('Vugg-Landing*')if p.suffix in ('.csv','.json')}==manifest['landing_audits']
 assert '10062303' not in rows and 'BBQ-14'not in rows
 assert {k for k,r in rows.items()if r[3]=='Barbados'}=={r['site']for r in read('sites')if r['site']}
 for t in read('sites'):
  if not t['site']:continue
  k=t['site'];r=rows[k];v=data['regional'][k]
  assert r[:5]==[float(t['lon']),float(t['lat']),t['name'],'Barbados',t['commodity']]
  assert v['source']=='BBQ' and t['box']in v['locator']and v['url']==urls['partA.pdf']+'#page=227'
  assert (r[6],r[9])==(t['status'],t['parish'])
 world,=[t for t in data['world']if t['code']=='BB']
 assert (world['public_records'],world['no_commodity'])==(31,7)
if __name__=='__main__':
 if '--sources'in sys.argv:
  load();sources();archive();studies();lillo()
  marks=geometry(); checks(marks);terrain(marks)
 audit()

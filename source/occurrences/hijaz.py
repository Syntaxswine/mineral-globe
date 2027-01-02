"""Sources, printed grid, analytical checks and independent locality leads for Saudi Arabia.
Run in source/occurrences. The default is a read-only replay from public files.
"""
import sys,csv,io,hashlib,json,math,re
from pathlib import Path
from collections import Counter,defaultdict
import hijaz_table as raw
root=Path('../..')
cache=Path('atlas36')
sha=lambda b:hashlib.sha256(b).hexdigest()
prefix='Vugg-Hijaz'
def ref(k):
 with (root/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(k):return ref('Hijaz-'+k)
def emit(suffix,b):
 p=root/(prefix+suffix)
 if '--write'in sys.argv:p.write_bytes(b)
 assert p.read_bytes()==b,p
def table(k,values):
 a=list(values)
 assert a
 st=io.StringIO(newline='')
 out=csv.DictWriter(st,list(a[0]),lineterminator='\n')
 out.writeheader();out.writerows(a)
 emit('-'+k+'.csv',st.getvalue().encode('utf-8-sig'))
def dist(a,b):
 # Only for the neighbourhood screen, no survey-grade geodesy implied.
 x,y,u,v=map(math.radians,(*a,*b))
 h=math.sin((x-u)/2)**2*math.cos(y)*math.cos(v)+math.sin((y-v)/2)**2
 return round(12742.0176*math.asin(math.sqrt(h)),3)
def xy(v):return float(v['lon']),float(v['lat'])
def pos(deg):
 def dm(t):
  assert len(t)==4 and 0<=int(t[-2:])<60
  return round(int(t[:2])+int(t[-2:])/60,7)
 y,x=deg.split()
 return dm(x),dm(y)
def controls():
 # Inverse interpolation on four surrounding half-degree intersections.
 net={}
 for j,line in enumerate(raw.grid.splitlines()):
  z=list(map(float,line.split()))
  for i in range(7):net[i,j]=tuple(z[2*i:2*i+2])
 def locate(x,y):
  u=(x-180)/115;v=(y-45)/129
  for _ in range(10):
   i=max(0,min(5,int(u)));j=max(0,min(7,int(v)))
   a,b=u-i,v-j
   q=[sum(net[i+h,j+l][k]*p for (h,l),p in zip([(0,0),(1,0),(0,1),(1,1)],[(1-a)*(1-b),a*(1-b),(1-a)*b,a*b]))for k in range(2)]
   dx=(x-q[0])/115;dy=(y-q[1])/129
   u+=dx;v+=dy
  assert abs(dx)+abs(dy)<1e-7
  return 35.5+u*.5,28-v*.5
 def observations():
  for (i,j),(x,y)in net.items():
   lon,lat=35.5+i*.5,28-j*.5
   r,s=locate(x,y)
   assert max(abs(lon-r),abs(lat-s))<1e-6
   offset=''
   if 0<i<6 and 0<j<8:
    # Withhold centre and interpolate the diagonals. Tests grid smoothness only.
    x0,y0=[sum(net[i+di,j+dj][k]for di in [-1,1]for dj in [-1,1])/4 for k in range(2)]
    offset=round(math.hypot(x0-x,y0-y),2)
   yield dict(lon=lon,lat=lat,x=x,y=y,corner_residual=offset)
 table('controls',observations())
 return locate
def plate_controls(doc):
 import numpy as np,fitz
 scale=3*1210/doc[0].rect.width
 pix=doc[0].get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csGRAY)
 a=np.array(pix.samples_mv).reshape(pix.height,pix.width).astype('f')
 def peak(img,t,z):
  r=img[t-28:t+28,z-94:z+94]
  diff=np.minimum(np.roll(r,5,axis=0)-r,np.roll(r,-5,axis=0)-r)
  return round((t+int((diff>6).sum(axis=1).argmax())-28)/3,1)
 for j,line in enumerate(raw.grid.splitlines()):
  v=[]
  for col in range(1,8):
   x,y=round((521.6+(col-4)*(113+.46*j))*3),round((44+129*j)*3)
   v.extend((peak(a.T,x,y),peak(a,y,x)))
  assert v==list(map(float,line.split())),(j,v)
def historical():
 locate=controls()
 lines=raw.table.splitlines()
 records=[];marks=[]
 for i,line in enumerate(lines):
  cells=line.split('|')
  k,p,top,name,dm,source,kind,desc,n,au,ag,final,note=cells+['']*(13-len(cells))
  w=raw.widths[int(p)-1]
  nex=lines[i+1].split('|')if i+1<len(lines)else None
  end=int(nex[2]) if nex and nex[1]==p else (542 if p=='13'else int(.607*w))
  x,y=pos(dm)if dm else ('','')
  tag='HJ-'+k
  r=dict(key=tag,number=k if k.isdigit()else('37 cont.'if k=='37a'else ''),page=p,strip=f'{top} {end} / {w}',name=name,dm=dm,lon=x,lat=y,source=source,kind=kind,reading=desc,samples=n,Au_oz_ton=au,Ag_oz_ton=ag,element='Pb'if p=='13'else 'Cu',percent=final,qualifier=note)
  records.append(r)
  if k.isdigit():
   line=raw.symbols.splitlines()[int(k)-1].split()
   a,b=map(float,line[:2]);u,v=locate(a,b)
   assert 35.5<=u<=38.5 and 24<=v<=28
   delta=dist((u,v),(x,y))
   alt='2735 3543'if k=='1'else ''
   marks.append(dict(key=tag,x=a,y=b,symbol=line[2]if len(line)>2 else 'hammer',map_lon=round(u,5),map_lat=round(v,5),gap_km=delta,alternative=alt,alt_gap_km=dist((u,v),pos(alt))if alt else ''))
 table('marks',marks)
 by={r['key']:r for r in marks}
 for r in records:
  matches=[q['key']for q in records if q['dm']and q['dm']==r['dm']and q!=r]
  r['same_minute']=' '.join(matches)
  mark=by.get(r['key'])
  r['hold']=r['qualifier']or ('Plate discrepancy' if mark and mark['gap_km']>5 else '')
 table('workings',records)
 return records

# JICA 2001 Appendix 6. UTM numbers as typeset, removing thousands separators.
holes="""G 2617.501 708.478 955 245 -55 251.60
G 2617.686 708.524 958 245 -55 250.00
N 2619.288 709.596 957 225 -55 250.00
N 2619.582 709.167 958 260 -55 304.25
N 2619.738 709.148 963 260 -55 346.20
G 2617.812 708.555 964 245 -55 250.00
G 2618.171 708.792 956 245 -55 250.00
J 2620.623 707.196 955 25 -70 250.00
J 2620.800 707.175 966 155 -55 380.00
B 2618.813 709.022 954 300 -55 350.40
B 2618.582 710.015 963 150 -55 250.10
B 2617.557 709.947 965 270 -55 250.00
B 2617.122 709.841 966 330 -55 250.00
G 2617.723 708.560 964 245 -55 274.60
J 2620.601 707.371 944 335 -70 375.65
G 2617.598 708.566 960 245 -55 210.00"""
def drills():
 from pyproj import Transformer
 a,b=[Transformer.from_crs(i,4326,always_xy=True)for i in (32637,20437)]
 out=[]
 for i,line in enumerate(holes.splitlines(),1):
  k,n,e,z,az,dip,m=line.split()
  pt=round(1000*float(e)),round(1000*float(n))
  x,y=a.transform(*pt);u,v=b.transform(*pt)
  assert 'Ain el Abd to WGS 84 (2)'in b.get_last_used_operation().description
  area={'G':'4/6 Gossan','N':'UAD North','J':'Jabal Sujarah','B':'UAD N–S'}[k]
  out.append(dict(key='HJD-'+str(i),name='MJSU-'+str(i),area=area,N=n,E=e,elev_m=z,az_deg=az,dip_deg=dip,length_m=m,
    lon=round(x,7),lat=round(y,7),ain_lon=round(u,7),ain_lat=round(v,7),offset_m=round(dist((x,y),(u,v))*1000)))
 table('drills',out)
def anchors():
 marks=[]
 for i,(name,x,y,n,e)in enumerate([('SAMS 9',500,96,'23 30 18.67','40 51 43.75'),('MD 7',770,1075,'23 29 55.33','40 51 50.60'),('GFMAD portal',994,753,'23 30 07','40 51 57')],1):
  def dms(s):return round(sum(float(v)/60**j for j,v in enumerate(s.split())),7)
  marks.append(dict(key='HJM-'+str(i),name=name,x=x,y=y,N=n,E=e,lon=dms(e),lat=dms(n)))
 # Withhold each control in turn. Similarity fit in a local tangent plane.
 px=[complex(t['x'],-t['y'])for t in marks]
 def xy_m(t):return complex((t['lon']-40.86)*101990,(t['lat']-23.5)*110750)
 q=list(map(xy_m,marks));runs=[]
 for k,r in enumerate(marks):
  i,j=sorted(set(range(3))-{k})
  def transform(z):return q[i]+(z-px[i])*(q[j]-q[i])/(px[j]-px[i])
  r['omitted_m']=round(abs(q[k]-transform(px[k])),1)
  for name,z in [('SAMS main shaft',1009-273j),('SAMS quarry lettering',809-323j)]:
   w=transform(z)
   runs.append(dict(label=name,x=int(z.real),y=-int(z.imag),holdout=r['name'],east_m=round(w.real),north_m=round(w.imag)))
 table('anchors',marks);table('fits',runs)
def neighbours(obs):
 gaz=[r for r in ref('Cairn-names')if r['code']=='SA' and not r['hold']]
 clean=lambda s:re.sub('[^a-z]','',s.lower())
 leads=[]
 for z in obs:
  if not z['dm']:continue
  aliases={clean(n)for n in re.split('[(),]',z['name'])}-{''}
  for rank,(km,_,t)in enumerate(sorted((dist(xy(z),xy(t)),t['key'],t)for t in gaz),1):
   match=clean(t['ascii'])in aliases
   if rank==1 or km<=5 or match:
    leads.append(dict(key=z['key'],target=t['key'],label=t['ascii'],km=km,rank=rank,exact='yes'if match else '',held=z['hold']))
 assert len(gaz)==123
 table('leads',leads)
def inventory():
 locs={'SAU0013':'COM00017.00','SAU0036':'10086445 COM00586.00','SAU0051':'10086432','SAU0056':'10086431 10207238',
       'SAU0055':'GN-107327','SAU0053':'GN-108041','SAU0129':'GN-101994 GN-101995'}
 with (root/'Vugg-mines.csv').open(encoding='utf-8-sig',newline='')as f:
  points={v['id']:v for v in csv.DictReader(f)if v['country_as_published']=='Saudi Arabia'}
 out=[]
 for t in ref('Cairn-names'):
  if t['code']=='SA'and not t['hold']:points[t['key']]=dict(name=t['ascii'],longitude=t['lon'],latitude=t['lat'])
 for f,keys in locs.items():
  items=[v for v in ref('Yearbook')if v['facility']==f]
  for k in keys.split():
   t=points[k]
   out.append(dict(facility=f,name=items[0]['name'],entries=' '.join(r['entry']for r in items),candidate=k,label=t['name'],lon=t['longitude'],lat=t['latitude']))
 table('facilities',out)
 table('distances',[dict(id=v['candidate'],anchor=r['key'],km=dist(xy(v),xy(r)))for v in out if v['facility']=='SAU0056'for r in rows('anchors')])

catalog={
 'h72':('Johnson & Trent · USGS 72-195',[2,16,27,28]),
 'hijaz':('USGS 72-195 · Table 1',list(range(1,15))),
 'plate':('USGS 72-195 · Figure 1',[1]),
 'gold78':('Luce et al. · USGS 78-388',[1,27,29,31,34,42]),
 'gold79':('Luce et al. · USGS 79-1190',[1,28,29,32,35]),
 'mahd':('Rye et al. · USGS 83-291',[1,4,7,9,10,17,18,21,22,23,24,25]),
 'p11':('JICA / MMAJ 1999 · Phase I',[1]),
 'p12':('Phase I · pp. 82–86',[1,2,3,5]),
 'p13':('Phase I · Appendix 2',list(range(6,13))),
 'j1':('JICA / MMAJ 2001 · consolidated',[1,3]),
 'full2':('Consolidated · pp. 51–52',[21,22]),
 'jica':('Consolidated · Appendices 4 and 6',[2,23,41])}
def sources():
 import fitz
 files=[];pages=[];strips=[]
 for key,(label,nums)in catalog.items():
  path=cache/(key+'.pdf')
  url=path.with_suffix('.pdf.url').read_text(encoding='utf-8-sig').strip()
  doc=fitz.open(path)
  files.append(dict(source=key,title=label,url=url,bytes=path.stat().st_size,pages=len(doc),sha256=sha(path.read_bytes())))
  if key=='plate':plate_controls(doc)
  for n in nums:
   pg=doc[n-1]
   im=pg.get_pixmap(colorspace=fitz.csGRAY)
   pages.append(dict(source=key,page=n,width=im.width,height=im.height,gray72_sha256=sha(im.samples)))
   if key=='p13':
    for r in rows('inclusions'):
     if int(r['page'])!=n:continue
     x=int(r['x_pt'])
     box=fitz.Rect(x-7,150,x+7,725)
     img=pg.get_pixmap(clip=box,colorspace=fitz.csGRAY,matrix=fitz.Matrix(3,3).prerotate(90))
     strips.append(dict(sample=r['sample'],inclusion=r['inclusion'],page=n,box_pt=' '.join(str(int(k))for k in box),gray216_sha256=sha(img.samples)))
 table('sources',files);table('pages',pages);table('strips',strips)
 drills();inventory()
def audit():
 import hijaz_lab
 records=historical()
 anchors();neighbours(records)
 hijaz_lab.assay_tables(table);hijaz_lab.mahd(table)
 cc,=[r for r in ref('country-coverage')if r['code']=='SA']
 table('coverage',[dict(code='SA',inventory=cc['public_records'],no_commodity=cc['no_commodity'],yearbook_unplaced=cc['unplaced_ids'],
   descriptions=len(records),held=sum(bool(r['hold'])for r in records),positions=len({r['dm']for r in records if not r['hold']}),
   pit_descriptions=sum(r['kind']=='Pits'and not r['hold']for r in records),controls=len(rows('anchors')),holes=len(rows('drills')))])
 d={k:rows(k)for k in 'sources coverage workings marks anchors distances drills facilities leads samples inclusions checks editions growth bars oxygen thermal'.split()}
 def count(k,field):return Counter(r[field]for r in d[k])
 assert len(rows('controls'))==63 and len(d['marks'])==58 and len(d['workings'])==72
 assert len({r['key']for r in records})==72 and sum(not r['hold']for r in records)==58
 assert sum(float(r['gap_km'])<2.5 for r in d['marks'])==55
 assert len(d['leads'])==135 and sum(t['exact']=='yes'for t in d['leads'])==13
 assert len(d['drills'])==16 and sum(round(100*float(t['length_m']))for t in d['drills'])==449280
 for r,line in zip(d['drills'],holes.splitlines(),strict=True):
  assert [r[s]for s in 'N E elev_m az_deg dip_deg length_m'.split()]==line.split()[1:]
  assert 41< float(r['lon'])<41.1 and 23.6<float(r['lat'])<23.8 and r['offset_m']=='94'
 assert len(d['sources'])==12 and len(rows('pages'))==sum(len(v[1])for v in catalog.values())
 assert len(d['inclusions'])==154 and count('inclusions','pair')=={'yes':47,'bound':1,'':106}
 for row,x in zip(d['inclusions'],rows('strips'),strict=True):
  assert all(row[k]==x[k]for k in ['sample','inclusion','page'])and int(row['x_pt'])-7==int(x['box_pt'].split()[0])
 assert count('checks','status')=={'agrees':105,'check precision':4,'rounding tie':3,'range conflict':3}
 assert [x['inclusion']for x in d['inclusions']if x['sample']=='K9030307'and x['NaCl_eq_wt_pct']=='6.7']==['307-13']
 assert [x['sample']for x in d['editions']if x['changed']]==['64105']
 assert count('thermal','relation')['Explicit stage']==3 and len(d['oxygen'])==15 and len(d['bars'])==21
 assert len(d['facilities'])==10 and len(count('facilities','facility'))==7
 emit('.json',(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf8'))
 print('Hijaz · 72 descriptions, 77 references, 154 inclusions, 47 pairs plus one bound, 3 range conflicts.')
def verify(data,records,manifest,original):
 if original:sources()
 audit()
 assert manifest['hijaz_audits']=={f.name:sha(f.read_bytes())for f in root.glob(prefix+'*')if f.suffix in ('.csv','.json')}
 assert not any(t['key']in records for k in ('workings','anchors','drills')for t in rows(k))
 assert all(v['candidate']in records for v in rows('facilities')if not v['candidate'].startswith('GN-'))
if __name__=='__main__':
 if '--sources'in sys.argv:sources()
 audit()

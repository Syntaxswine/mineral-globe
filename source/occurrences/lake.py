"""Lake Victoria atlas. Printed ink, company pit references and laboratory evidence remain separate."""
import csv, hashlib, io, json, re, sys
from collections import Counter
from pathlib import Path

root=Path('../..')
cache=Path('lake34')
prefix='Vugg-Lake'
sha=lambda b:hashlib.sha256(b).hexdigest()
ATTR='Source: IPIS – International Peace Information Service vzw'
src={
 'portal76/tza-map.png':'https://ipisresearch.be/mapping/webmapping/resources/img_maps/190123_tza_dgd_mining_a0.png',
 'portal76/tzsurvey.pdf':'https://ipisresearch.be/wp-content/uploads/2019/01/1901-ASM-Tanzania_web%C2%AE.pdf',
 'portal77/geita.pdf':'https://researchonline.jcu.edu.au/63541/1/JCU_63541_Van_Ryt_2019_thesis.pdf',
 'portal77/districts.json':'https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/TZA/ADM2/geoBoundaries-TZA-ADM2.geojson',
 'portal77/tsip.pdf':'https://www.pureearth.org/wp-content/uploads/2021/04/Tanzania-TSIP-Report-UNIDO.pdf',
 'portal70/world.gpkg':'https://doi.org/10.1594/PANGAEA.942325',
 'lake34/may.pdf':'https://ipisresearch.be/wp-content/uploads/2019/01/1905-ASM-Tanzania_web.pdf',
 'lake34/june.pdf':'https://ipisresearch.be/wp-content/uploads/2019/01/1906-ASM-Tanzania-web.pdf',
 'lake34/overview.html':'https://ipisresearch.be/publication/mapping-artisanal-small-scale-mining-northwest-tanzania/',
 'lake34/geita25.pdf':'https://minedocs.com/32/Geita-TR-12312025.pdf',
}
urls={Path(k).name:v for k,v in src.items()}
urls['filing']='https://www.sec.gov/Archives/edgar/data/1973832/000197383226000062/geitatechnicalreportsumm.htm'
def get(k):
 with (root/('Vugg-'+k+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def rows(k):return get('Lake-'+k)
def table(k,values):
 a=list(values);assert a
 f=io.StringIO(newline='')
 w=csv.DictWriter(f,list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
 checkfile('-'+k+'.csv',f.getvalue().encode('utf-8-sig'))
def checkfile(suffix,content):
 dst=root/(prefix+suffix)
 if '--write'in sys.argv:dst.write_bytes(content)
 assert dst.read_bytes()==content,dst
def documents():
 import fitz
 sources=[];pages=[]
 indexes={'geita25.pdf':[13,20,23,29,30,37,38,48,58,59,65],
          'geita.pdf':[90,91,92,93,94,95,96,97,98,103,11,120,123,125,126,127,128,129,131,132,134,135,136,137,139,140,149,153],
          'tzsurvey.pdf':[6,21,24,25,32,33,35,66],'may.pdf':[24,25],'june.pdf':[24,25]}
 earlier={t['sha256'] for t in get('Tanzania-sources')}
 for name,url in src.items():
  p=Path(name);digest=sha(p.read_bytes())
  if name.startswith(('portal76','portal77')):assert digest in earlier
  sources.append(dict(file=name,bytes=p.stat().st_size,sha256=digest,url=url))
  if p.name in indexes:
   with fitz.open(p)as doc:
    for i in indexes[p.name]:
     page=doc[i-1]
     pages.append(dict(file=p.name,page=i,engine='PyMuPDF '+fitz.VersionBind,
        text_sha256=sha(' '.join(page.get_text().split()).encode()),gray144_sha256=sha(page.get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False).samples)))
 table('sources',sources);table('pages',pages)
 tables=[]
 for k in ['portal76/tzsurvey.pdf','lake34/may.pdf','lake34/june.pdf']:
  with fitz.open(k)as f:
   s=' '.join(f[24].get_text().split())
   assert '64,618' in f[23].get_text()
   found=[]
   for group,start,stop in [('Region','Regions','Minerals'),('Mineral','Minerals','Type'),('Activity','Type','Graph 2')]:
    part=s.split(start+' ')[1].split(' '+stop)[0].split()
    assert len(part)%6==0
    for j in range(0,len(part),6):
     found.append(dict(group=group,name=part[j],**dict(zip(['sites','rainy','rainy_average','dry','dry_average'],[int(v.replace(',',''))for v in part[j+1:j+6]],strict=True))))
   assert not tables or found==tables
   tables=found
 table('survey',tables)
 assert all(str(n)in (cache/'overview.html').read_text('utf-8')for n in [450,447])

def ink():
 import numpy as np,cv2
 from PIL import Image
 with Image.open('portal76/tza-map.png')as pic:
  assert pic.size==(14043,9933)and pic.mode=='RGBA'
  ys=[4280,4750,4830,5020,5322,5631,5834]
  colors=[pic.getpixel((10424,y)) for y in ys]
  assert [c[:3]for c in colors]==[(255,174,0),(255,103,0),(231,127,113),(73,186,143),(102,80,113),(160,44,47),(34,131,215)]
  m=np.zeros((9933,14043),np.uint8)
  for y in range(0,9933,400):
   a=np.asarray(pic.crop((0,y,14043,min(y+400,9933))))
   for i,k in enumerate(colors):m[y:y+400][cv2.inRange(a,k,k)>0]=i+1
 # Exclude the explanatory block, legend and inset maps. Counts include all remaining exact fill.
 before=np.bincount(m.ravel())
 m[920:4920,345:2260]=0;m[2740:9640,10220:13790]=0
 after=np.bincount(m.ravel())
 labels=['Gold','Gold · cyanide symbol','Gold · mercury symbol','Limestone','Diamond','Salt','Other']
 table('key',(dict(legend=labels[i],x=10424,y=y,rgb=' '.join(map(str,colors[i][:3])),sheet=before[i+1],field=after[i+1],credit=ATTR)for i,y in enumerate(ys)))
 return m

def extracts(m,k):
 import numpy as np,cv2
 # Join neighbouring visible ink only. Measure original coloured pixels, never the enlarged area.
 a=cv2.dilate((m>0).astype(np.uint8),np.ones((2*k+1,2*k+1),np.uint8))
 n,b,stats,_=cv2.connectedComponentsWithStats(a,connectivity=8)
 order=sorted(range(1,n),key=lambda j:(stats[j,1],stats[j,0]))
 out=[];remap=np.zeros(n,np.int32)
 for r,i in enumerate(order,1):
  x,y,w,h,_=map(int,stats[i])
  patch=b[y:y+h,x:x+w]==i
  t=np.where(patch,m[y:y+h,x:x+w],0)
  yy,xx=np.nonzero(t)
  assert (xx.min(),yy.min(),xx.max(),yy.max())==(k,k,w-1-k,h-1-k)
  sums=np.bincount(t.ravel(),minlength=8)[1:]
  out.append((x+k,y+k,w-2*k,h-2*k,*map(int,sums)));remap[i]=r
 return out,remap[b[m>0]]
def calibrate(plan,axis,values,px,controls):
 import numpy as np
 fit=np.polyfit(px,values,1)
 for i,(p,v)in enumerate(zip(px,values,strict=True)):
  omit=np.polyfit(np.delete(px,i),np.delete(values,i),1)
  controls.append(dict(plan=plan,axis=axis,pixel=p,tick=v,fit_error_px=round((np.polyval(fit,p)-v)/fit[0],5),
    omit_error_px=round((np.polyval(omit,p)-v)/fit[0],5)))
 return lambda u:float(np.polyval(fit,u))
def survey(m,controls):
 import numpy as np
 import tanzania_sites as tz
 from pyproj import Geod
 from shapely.geometry import box,Point
 from shapely.ops import nearest_points
 dist=Geod(ellps='WGS84').inv
 xgeo=calibrate('IPIS','E',range(30,36),tz.ticks[0],controls)
 ygeo=calibrate('IPIS','N',range(-2,-6,-1),tz.ticks[1],controls)
 fine,first=extracts(m,1);middle,labels=extracts(m,2);coarse,last=extracts(m,4)
 assert (len(fine),len(middle),len(coarse))==(131,123,117)
 geo=tz.geography()
 tsp=[(t['site'],Point(float(t['longitude']),float(t['latitude'])))for t in get('Tanzania-sites')if t['site']]
 assert len(tsp)==88
 cards=[];matches=[]
 for i,(x,y,w,h,g,c,r,l,d,s,o)in enumerate(middle,1):
  key=f'TZM-{i:03}'
  sel=labels==i
  small=np.unique(first[sel]);big,=np.unique(last[sel])
  others=np.unique(labels[last==big]);assert i in others
  lon,lat=tz.locate(x+(w-1)/2,y+(h-1)/2)
  lx=xgeo(x+(w-1)/2);ly=ygeo(y+(h-1)/2)
  raw,=geo(lx,ly);district,=geo(lon,lat)
  assert sum(bool(t) for t in [g+c+r,l,d,s,o])==1
  mineral=next(k for k,v in zip(['Gold','Limestone','Diamond','Salt','Other'],[g+c+r,l,d,s,o])if v)
  bounds=[xgeo(x-.5),ygeo(y+h-.5),xgeo(x+w-.5),ygeo(y-.5)]
  west,south,east,north=bounds
  rect=box(*bounds)
  size=dist(west,south,east,north)[2]
  hold='Shoreline · district screen failed' if not district or not raw else 'Partial star below Kukirango label' if min(w,h)<28 else ''
  fields=dict(zip('gold_plain gold_cyanide gold_mercury limestone diamond salt other'.split(),[g,c,r,l,d,s,o]))
  cards.append(dict(key=key,material=mineral,px=x,py=y,width=w,height=h,**fields,
    split_count=len(small),coarse_group=int(big),coarse_members=len(others),lon=lon,lat=lat,raw_district=raw,district=district,
    west=round(west,6),south=round(south,6),east=round(east,6),north=round(north,6),diagonal_m=round(size),
    hold=hold,credit=ATTR))
  for ref,point in tsp:
   pt=nearest_points(rect,point)[0]
   gap=dist(pt.x,pt.y,point.x,point.y)[2]
   if gap<=1000:matches.append(dict(key=key,record=ref,longitude=point.x,latitude=point.y,
      in_ink_box='yes'if rect.covers(point)else'no',edge_gap_m=round(gap),midpoint_m=round(dist(lx,ly,point.x,point.y)[2])))
 table('areas',cards);table('near',matches)
 print('Survey',Counter(t['material']for t in cards),[(t['key'],t['hold'])for t in cards if t['hold']],len(matches))

# Read on the native 2,047 × 1,447 plan. Select tan pit fill, never a portal or deposit point.
PITS=[
 ('Nyamulilima',226,1004,38,'Open pit from April 2021. The 2025 summary lists this as the operating open pit.'),
 ('Star and Comet · west',288,1018,38,'Group mined by open pit in 2007–14. Underground from 2016. Two patches share the group history.'),
 ('Star and Comet · east',313,1038,38,'Separate patch in the same group. No separate production history or numbered cut assigned.'),
 ('Ridge 8',346,1089,38,'The history includes Ridge 8 in the pre-1966 underground group. This surface mark cannot locate those workings.'),
 ('Chipaka vicinity',966,638,48,'Small pit fill west of the deposit symbol. The resource reference gives no separate production record here.'),
 ('Nyankanga',1126,968,48,'Open pit from 1999 to September 2020. Underground from 2017. Both methods overlapped.'),
 ('Lone Cone vicinity',1210,947,48,'The central district plan places Lone Cone between Nyankanga and Geita Hill West. One of three pits in the 2001–18 group.'),
 ('Geita Hill West',1289,913,48,'One of three pits in the 2001–18 group. Underground access through West from 2020.'),
 ('Geita Hill East',1345,865,48,'One of three pits in the 2001–18 group. The history provides no individual start or end year.'),
 ('Matandani',1726,580,58,'Oxide ore mined in 2002–07 with Kukuluma. District account describes the refractory ore encountered.'),
 ('Kukuluma',1774,602,58,'Oxide ore mined in 2002–07 with Matandani. No individual allocation of gold.'),
 ('Area 3 West vicinity',1850,606,58,'Unlabelled on the main plan. Figure 6.19 places Area 3 West east of Kukuluma. District history only.')]
def operation(controls):
 import fitz, numpy as np, maus
 from pyproj import Transformer,Geod
 from pyproj.transformer import TransformerGroup
 import tanzania_sites as tz
 g=Geod(ellps='WGS84')
 doc=fitz.open(cache/'geita25.pdf')
 annual=[]
 for i in [29,30]:
  s=' '.join(doc[i-1].get_text().split())
  for year,tonnes,grade,recovery,ounces in re.findall(r'(20[012]\d) (\d,\d{3},\d{3}) ([\d.]+) ([\d.]+) (\d{3},\d{3})',s):
   annual.append(dict(year=year,tonnes=tonnes.replace(',',''),grade_g_t=grade,recovery_pct=recovery,ounces=ounces.replace(',',''),page=i))
 assert '128,577,368 3.32 91.7 12,568,908' in s
 table('annual',annual)
 east=calibrate('3.2','E',range(395000,420001,5000),[331,634,936.5,1239,1542,1844.5],controls)
 north=calibrate('3.2','N',[9695000,9690000,9685000,9680000],[192,494.5,797,1100],controls)
 east2=calibrate('6.19','E',range(416000,423501,500),[32,91,151,210,269,329,388,448,507,566,626,685,744,804,863,923],controls)
 north2=calibrate('6.19','N',range(9691000,9685999,-500),[42,101,161,220,280,339,398,458,517,576,636],controls)
 arc,=[v for v in TransformerGroup(21036,4326,always_xy=True).transformers if v.area_of_use.name=='Tanzania - onshore.']
 assert '+x=-175 +y=-23 +z=-303' in arc.to_proj4()
 other=Transformer.from_crs(32736,4326,always_xy=True)
 px=fitz.Pixmap(doc,580)
 assert doc[22].get_images()[0][0]==580 and (px.width,px.height)==(2047,1447)
 assert doc[57].get_images()[0][0]==638
 ref=np.array(px.pixel(88,210))
 result=[];hits=[]
 geo=tz.geography()
 for i,(name,x,y,page,note)in enumerate(PITS,1):
  key=f'TZM-{200+i}'
  rgb=px.pixel(x,y)
  assert max(abs(np.array(rgb)-ref))<=13
  e,n=east(x),north(y)
  a,b=arc.transform(e,n);u,v=other.transform(e,n)
  district,=geo(a,b);assert district
  # Independently read corresponding marks inside three district outlines, not survey controls.
  check=[(268,328),(359,365),(518,377)][i-10]if i>=10 else None
  delta=round(((east2(check[0])-e)**2+(north2(check[1])-n)**2)**.5)if check else ''
  result.append(dict(key=key,name=name,material='Gold',px=x,py=y,rgb=' '.join(map(str,rgb)),
   easting=round(e),northing=round(n),lon=round(a,5),lat=round(b,5),district=district,
   alt_lon=round(u,5),alt_lat=round(v,5),shift_m=round(g.inv(a,b,u,v)[2]),page=page,
   confirm_x=check[0]if check else'',confirm_y=check[1]if check else'',plan_difference_m=delta,history=note))
  hits.append(dict(key=key,arc=maus.land(a,b),alternative=maus.land(u,v),source=maus.DOI,license=maus.LICENSE))
 table('pits',result);table('land',hits)
 table('controls',controls)
def assessment():
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 sites=[t for t in get('Tanzania-sites') if t['site']]
 assert len(sites)==88
 for t in rows('pits'):
  measures=[]
  for v in sites:
   gaps=[g.inv(float(t[k+'lon']),float(t[k+'lat']),float(v['longitude']),float(v['latitude']))[2]for k in ('','alt_')]
   measures.append((*gaps,v['site'],v['name'],v['source']))
  near=min(measures)
  assert near==min(measures,key=lambda x:x[1])
  yield dict(key=t['key'],arc_m=round(near[0]),alternative_m=round(near[1]),record=near[2],name=near[3],source=near[4])
def study():
 import lake_study
 lake_study.originals(table)
def audit():
 if '--sources'in sys.argv:table('assessment',assessment())
 keys='areas near assessment survey annual pits land fields statements bins sample assays growth'.split()
 data={k:rows(k) for k in keys};data.update(urls=urls,credit=ATTR)
 area={r['key']:r for r in data['areas']}
 pits={r['key']:r for r in data['pits']}
 assert len(area)==123 and len(pits)==12
 assert [k for k,r in area.items()if r['hold']]==['TZM-012','TZM-022']
 assert Counter(t['material']for t in area.values())==dict(Gold=97,Limestone=16,Diamond=2,Salt=2,Other=6)
 for k,row in zip('gold_plain gold_cyanide gold_mercury limestone diamond salt other'.split(),rows('key'),strict=True):
  assert sum(int(t[k]) for t in area.values())==int(row['field'])
 assert sum(int(r['split_count'])for r in area.values())==131
 assert len({r['coarse_group']for r in area.values()})==117
 for idx,old in zip(['TZM-091','TZM-081'],get('Tanzania-areas'),strict=True):
  assert (area[idx]['lon'],area[idx]['lat'])==(old['longitude'],old['latitude'])
 for dim in ['Region','Mineral','Activity']:
  assert [sum(int(t[k]) for t in data['survey']if t['group']==dim) for k in ['sites','rainy','dry']]==[447,70569,84902]
 assert [int(t['year'])for t in data['annual']]==list(range(2000,2026))
 assert [sum(int(r[k])for r in data['annual'])for k in ['tonnes','ounces']]==[128577368,12568908]
 assert len(data['near'])==38 and len({r['record']for r in data['near']})==33
 assert sum(t['in_ink_box']=='yes' for t in data['near'])==22
 assert len(rows('pages'))==51
 assert data['assessment'][0]['record']=='TSP-7038'and data['assessment'][0]['arc_m']=='155'
 for t in rows('sources'):
  p=Path(t['file'])
  if '--sources' in sys.argv or p.exists():assert sha(p.read_bytes())==t['sha256'],p
 import lake_study
 lake_study.check(data,rows)
 checkfile('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
 print('Lake · 123 symbol groups, 12 pit references, 26 production years and Geita Hill evidence checked')
def verify(data,records,manifest,original):
 audit()
 assert manifest['lake_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Lake*')if p.suffix in ('.csv','.json')}
 assert not any(k.startswith('TZM-')for k in records)
 assert all(r['record']in records for r in rows('near')+rows('assessment')) and 'AFR-TZA007'in records
 if original:
  documents();controls=[];survey(ink(),controls);operation(controls);study();table('assessment',assessment())
if __name__=='__main__':
 if '--sources'in sys.argv:
  documents();controls=[];survey(ink(),controls);operation(controls);study()
 audit()

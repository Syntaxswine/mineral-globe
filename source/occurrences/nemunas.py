"""Lithuania. One reference per selected cadastral polygon at this edition.
Use observed peat workings as point evidence, preserving conflicting older and newer labels.
"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from sary import ROOT,sha,tab
import json,hashlib,re
D=Path(__file__).resolve().parent/'nemunas67'
BOOK='https://www.geoportal.lt/geoportal/atviri-duomenys'
ZIP='https://www.geoportal.lt/download/opendata/GRPK/GRPK_Open_SHP.zip'
WET='https://www.geoportal.lt/mapproxy/LGF_pelkes_ir_durpynai/MapServer'
MUS=Path(__file__).resolve().parent/'literature/kukulbey/museum20.pdf'
def b(f):return (D/f).read_bytes()
def j(k):return json.loads(b(k+'.json'))
def url(f):return b(f+'.url').decode().strip()
def digest(f):
 with open(f,'rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def stamp(v):return sha(json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode())

import struct
def db(f):
 buf=b(f+'.dbf');ver,yy,mm,dd,n,offset,row=struct.unpack_from('<4BI2H',buf)
 fields=[];start=1
 for i in range(32,offset-1,32):
  name=buf[i:i+11].rstrip(b'\0').decode()
  size=buf[i+16]
  fields.append((name,start,start+size))
  start+=size

 assert start==row
 return fields,buf,offset,row,n
import shapely as sh
from shapely.geometry import Point,LineString,Polygon,MultiPolygon
from pyproj import Transformer
def shp(f,keys=None):
 fields,buf,s,h,n=db(f)
 if f=='PLOTAI_1':index=b(f+'.shx')
 with open(D/(f+'.shp'),'rb')as fp:
  head=fp.read(100)
  assert int.from_bytes(head[24:28],'big')*2==(D/(f+'.shp')).stat().st_size
  a=100
  for row in range(1,n+1):
   p=s+(row-1)*h
   top,gcode=(buf[p+i:p+k].strip().decode()for _,i,k in fields[:2])
   num,w=struct.unpack('>II',fp.read(8));assert num==row
   if f=='PLOTAI_1' and gcode in keys:
    assert struct.unpack_from('>II',index,100+8*(row-1))==(a//2,w)
   a+=w*2+8
   if keys and gcode not in keys:
    fp.seek(w*2,1)
    continue
   raw=fp.read(w*2)
   attr={name:buf[p+i:p+k].decode().strip()for name,i,k in fields}
   code=struct.unpack_from('<I',raw)[0]
   if code==1:g=Point(*struct.unpack_from('<dd',raw,4))
   elif code in [3,5]:
    parts,count=struct.unpack_from('<II',raw,36)
    start=struct.unpack_from('<%dI'%parts,raw,44)+(count,)
    pts=list(struct.iter_unpack('<dd',raw[44+parts*4:]))
    assert len(pts)==count
    rings=[pts[a:b]for a,b in zip(start,start[1:])]
    if code==3:g=sh.MultiLineString(rings)
    else:g=sh.build_area(sh.MultiLineString(rings))
   else:raise ValueError(code)
   yield row,attr,g
  assert not fp.read(1)

def groups(n=787):
 for k in range(29):
  yield 'r'+str(k),list(range(k*28,min(k*28+28,n)))
 for k in range(28):
  yield 'c'+str(k),list(range(k,n,28))

def ref(g):
 p=g.representative_point()
 q=Point(round(p.x,3),round(p.y,3))
 assert g.contains(q)
 return q
def parcels():
 return list(shp("PLOTAI_1",['ed0','ek0']))

def decisions(peat):
 from urllib.parse import parse_qs,urlsplit
 all_ids={}
 for key,code in [('used','kn'),('idle','ku')]:
  ids=sorted(j(key)['objectIds'])
  for a in range(0,len(ids),750):
   expected=ids[a:a+750]
   lines=j('p'+key+str(a))['features']
   assert sorted(r['attributes']['OBJECTID']for r in lines)==expected
   for v in lines:
    s=v['attributes'];num=s['OBJECTID']
    assert num not in all_ids and s['KARJERAS']==code
    all_ids[num]=s
 assert len(all_ids)==12124
 matches=defaultdict(list)
 evidence={}
 for key,idx in groups(len(peat)):
  f='check'+key
  expect=[[q.x,q.y]for q in (ref(peat[i][2])for i in idx)]
  request=json.loads(parse_qs(urlsplit(url(f+'.json')).query)['geometry'][0])
  assert request=={'points':expect,'spatialReference':{'wkid':3346}}
  z=j(f)
  assert not z.get('exceededTransferLimit')
  for v in z['features']:
   attr=v['attributes'];num=attr['OBJECTID']
   assert attr==evidence.setdefault(num,attr)
   if attr['KARJERAS']!='-':assert attr==all_ids[num]
   matches[num].append(key)
 by=defaultdict(list)
 for num,keys in matches.items():
  rr=[int(t[1:])for t in keys if t.startswith('r')]
  cc=[int(t[1:])for t in keys if t.startswith('c')]
  assert rr and cc
  for r in rr:
   for col in cc:
    if r*28+col<len(peat):by[r*28+col].append((num,len(rr)==1 or len(cc)==1))
 return by,evidence

def resolve(peat):
 from urllib.parse import parse_qs,urlsplit
 by,evidence=decisions(peat)
 checks={}
 for i,(n,t,g)in enumerate(peat):
  hits=by[i];keys={k for k,ok in hits}
  solo='solo'+str(n)
  proof='checkr'+str(i//28)+' checkc'+str(i%28)
  if (D/(solo+'.json')).exists():
   p=ref(g)
   assert parse_qs(urlsplit(url(solo+'.json')).query)['geometry']==[str(p.x)+','+str(p.y)]
   single={v['attributes']['OBJECTID']:v['attributes']for v in j(solo)['features']}
   assert single.keys()<=keys and {k for k,ok in hits if ok}<=single.keys()
   assert all(evidence[k]==a for k,a in single.items())
   keys=set(single)
   proof+=' '+solo
  else:assert all(ok for k,ok in hits) and len(keys)<2
  key=next(iter(keys))if len(keys)==1 else None
  target=evidence[key]if key else {}
  use=target.get('KARJERAS','')
  status={'kn':'Worked','ku':'Abandoned','-':'No pit code','':'Multiple returns' if keys else 'No return'}[use]
  checks[n]=dict(test=proof,older_id=' '.join(map(str,sorted(keys))),older=use,permit=target.get('KASYBOS_PL',''),review=status)
 return checks

def districts():
 # RIBOS holds lines. Exclude the as51 representation and require a unique municipality label per land area.
 boundaries=[g for _,t,g in shp('RIBOS')if t['GKODAS']!='as51']
 zones=sh.get_parts(sh.polygonize(boundaries))
 towns=list(shp('VIETOV_T',['uas3']))
 result=[]
 for g in zones:
  tags=[(i,t)for i,t,p in towns if g.contains(p)]
  if not tags:continue
  (i,t),=tags
  result.append((i,t['VARDAS'],g))
 assert len(zones)==61 and len(towns)==len(result)==len({i for i,v,g in result})==60
 return result

def names(areas):
 index=sh.STRtree([g for i,t,g in areas])
 joined=defaultdict(list)
 labels=[]
 for i,t,p in shp('VIETOV_T',['unk0']):
  label=t['VARDAS']
  if not re.search('karjer|durp',label,re.I):continue
  code='ek0'if 'karjer'in label.lower()else 'ed0'
  inside=index.query(p,predicate='within')
  assert len(inside)<=1
  match=''
  if len(inside):
   n,a,g=areas[inside[0]]
   assert a['GKODAS']==code
   match='L'+str(n)
   joined[n].append((i,label))
  labels.append(dict(id='N'+str(i),name=label,code=code,parent=match,status='Contained'if match else 'Outside',
    x=p.x,y=p.y,top_id=t['TOP_ID'],file='VIETOV_T.shp',locator='VIETOV_T · record '+str(i),source=BOOK))
 return joined,labels

def sketch(g):
 # North up. Scale the survey and its markers together for a 360 by 205 inset.
 a,b,c,d=g.bounds
 unit=max((c-a)/336,(d-b)/181)
 def xy(x,y):return [round((180+(x-(a+c)/2)/unit)*10),round((102.5+((b+d)/2-y)/unit)*10)]
 paths=[]
 for ring in sh.get_rings(g.simplify(unit*.45,preserve_topology=True)):
  pts=[]
  for x,y in ring.coords:
   X,Y=xy(x,y)
   pts.extend([X,Y])
  paths.append(pts)
 return json.dumps(paths,separators=(',',':')),xy,round(c-a,2)

def rock(name):
 for token,material in [('klinčių','Limestone'),('kalkakmenio','Limestone'),('dolomito','Dolomite rock'),('žvyro','Gravel')]:
  if token in name.lower():return material
 return ''

@lru_cache(None)
def survey():
 areas=parcels()
 assert len(areas)==2014==len({r['TOP_ID']for _,r,g in areas})
 peat=[r for r in areas if r[1]['GKODAS']=='ed0']
 assert len(peat)==787
 checks=resolve(peat)
 towns=districts()
 named,labels=names(areas)
 label_by_id={v['id']:v for v in labels}
 outlines=[]
 tr=Transformer.from_crs(3346,4326,always_xy=True)
 back=Transformer.from_crs(4326,3346,always_xy=True)
 sites=[]
 for i,t,g in areas:
  code=t['GKODAS']
  assert g.is_valid and g.geom_type=='Polygon'
  pt=ref(g)
  lon,lat=map(lambda v:round(v,7),tr.transform(pt.x,pt.y))
  actual=Point(*back.transform(lon,lat))
  assert g.contains(actual)and pt.distance(actual)<.02
  (town,name,geom),=[entry for entry in towns if entry[-1].contains(pt)]
  assert geom.contains(actual)
  labelset={text for seq,text in named[i]}
  assert len(labelset)<=1
  label=next(iter(labelset),'')
  audit=checks.get(i,dict(test='',older_id='',older='',permit='',review='Quarry'))
  if code=='ek0':
   src='LTQ'
   state='Quarry · activity unknown'
   material=rock(label)
  else:
   src='LTP'if audit['older']in ('kn','ku')else ''
   state={'kn':'Peat extraction · 2017–18 inventory','ku':'Abandoned peat working · 2017–18 inventory'}.get(audit['older'],'Peatland · withheld')
   material='Peat'if src else ''
  title=label or (('Quarry'if code=='ek0'else 'Peatland')+' · '+name+' · '+str(i))
  shape,xy,width=sketch(g)
  X,Y=xy(pt.x,pt.y)
  dots=[]
  for seq,_ in named[i]:
   r=label_by_id['N'+str(seq)]
   dots.append(xy(r['x'],r['y']))
  outlines.append(dict(id='L'+str(i),span_m=width,ref_x=X,ref_y=Y,labels=json.dumps(dots,separators=(',',':')),paths=shape))
  sites.append(dict(id='L'+str(i),site=src+'-'+str(i)if src else '',name=title,label=label,
    label_ids=' '.join('N'+str(seq)for seq,_ in named[i]),code=code,municipal=name,municipal_row=town,
    material=material,status=state,**audit,lon=lon,lat=lat,x=pt.x,y=pt.y,municipal_m=round(geom.boundary.distance(actual),2),
    area_m2=round(g.area,4),dbf_m2=t['SHAPE_Area'],holes=len(g.interiors),edge_m=round(g.boundary.distance(pt),3),
    top_id=t['TOP_ID'],created=t['Suk_DATA'],edited=t['Red_DATA'],revision=t['RED_PRIEZA'],origin=t['RED_SALTIN'],
    file='PLOTAI_1.shp',locator='PLOTAI_1 · record '+str(i),source=BOOK))
 return sites,labels,outlines

def register(put,links,table):
 for f in ('PLOTAI_1.dbf','PLOTAI_1.shp','PLOTAI_1.shx','VIETOV_T.shp','VIETOV_T.dbf','RIBOS.shp','RIBOS.dbf'):
  links['nemunas67/'+f]=ZIP
 for r in survey()[0]:
  if not r['site']:continue
  put(r['site'],r['site'][:3],r['lon'],r['lat'],'Lithuania',r['municipal'],r['name'],r['status'],r['material'],'',
      'GRPK · Lithuanian Ministry of Environment',BOOK,r['code'],file='nemunas67/PLOTAI_1.shp',locator=r['locator'],
      locality=r['municipal'],position='Interior of a mapped area. Separate polygons may belong to one working.')

def content(f):
 from lxml.html import fromstring
 tree=fromstring(b(f).decode())
 for node in tree.xpath('//script|//style'):node.drop_tree()
 return ' '.join(tree.text_content().split())

def history():
 # The district account gives history at quarry scale. It describes a larger operation than the current polygon.
 for i,(date,field,value,unit,anchor,note)in enumerate([
  ('1932','Extraction begins','1932','year','nuo 1932 eksploatuojama','Start of working in the deposit. The area extant in 1932 is unknown.'),
  ('1973','Limestone extracted','1000000','t','1973 iškasta 1 mln. t','Source precision is one million tonnes.'),
  ('1982','Operator','Naujosios Akmenės gamybinis kombinatas','','nuo 1982','Predecessor named in the district history.'),
  ('1985','Operator','Naujosios Akmenės statybinių medžiagų gamybinis susivienijimas','','nuo 1985','After the 1982 organisation.'),
  ('1993','Operator','AB Kalcitas','','nuo 1993','Former name in the operator sequence.'),
  ('1997','Operator','AB Naujasis kalcitas','','nuo 1997','Compare the modern company page and Yearbook LTU0024.'),
  ('1999','Limestone extracted','93000','t','1999 iškasta 93 tūkst. t','Source precision is thousands of tonnes.'),
  ('2000','Leased land','137','ha','2000 nuomojo 137 ha','A lease can include land outside the later mapped working.'),
  ('Undated','Worked area','200','ha','Išeksploatuotas 200 ha','Cumulative scope. Part was flooded. The account gives no inundation boundary.'),
  ('Undated','Reclaimed area','179','ha','179 ha plotas rekultivuotas','Do not subtract to infer the present quarry or lake area.')
 ],1):
  assert anchor in content('place.html')
  yield dict(id='H'+str(i),date=date,field=field,value=value,unit=unit,anchor=anchor,note=note,parent='L624849',
    file='place.html',locator='Akmenė district encyclopaedia · Menčių klinčių karjeras',source=url('place.html'))

def certificates():
 from lxml.html import fromstring
 from decimal import Decimal
 rows=fromstring(b('rpp.html').decode()).xpath('//tr')
 lines=[[' '.join(k.text_content().split())for k in t.xpath('./td')]for t in rows[4:-1]]
 def dec(s):return Decimal(s.replace('.','').replace(',','.')if ','in s else s)
 assert len({r[0]for r in lines})==len(lines)==164
 assert sum(dec(r[4]) for r in lines)==Decimal('36445.31')
 assert sum(dec(r[4]) for r in lines if r[-1])==Decimal('593.03')
 assert '36.445,12'in rows[-1].text_content() and '322,03'in rows[-1].text_content()
 for country in sorted({r[3]for r in lines}):
  group=[r for r in lines if r[3]==country]
  yield dict(id='P'+str(next(i for i,r in enumerate(lines,1)if r[3]==country)),country=country,
    listings=len(group),area_ha=sum(dec(r[4])for r in group),after_use=sum(bool(r[5])for r in group),
    ended_ha=sum(dec(r[4])for r in group if r[5]),entries=' '.join(r[0]for r in group),cells_sha256=stamp(group),
    file='rpp.html',locator='RPP · issued certificates · area column',source=url('rpp.html'))

def gap():
 dirs=content('durp.html')
 assert all(v in dirs for v in ('Kalniškių durpynas','Kretingos raj.','Tyrelio durpynas','Šiaulių raj.','Pabalvės durpynas','Telšių raj.'))
 assert 'Menčių klinčių karjere'in content('kar.html')
 assert 'Sulinkių durpyne'in content('bog.html')
 refs={
  6:('559569','durp.html','Kalniškių','Operator lists Kretinga. The survey label is in Kretinga. The Yearbook gives Akmenė.'),
  7:('543370 543635','durp.html','Listed units','Both Lebelių labels fall in Akmenė. The Yearbook gives Moletai. Do not swap it with another facility.'),
  8:('634943','durp.html','Pabalvės','Pabalvės in Telšiai. Two labels in one polygon agree with the operator directory.'),
  9:('620022 520204','durp.html','Šepetos','Multiple labelled polygons at Šepeta. No single boundary or location for this operation.'),
  10:('','durp.html','Tyrelio','The operator lists Šiauliai. The Yearbook gives Kretinga, also the region of Kalniškių.'),
  14:('','rpp.html','17/028','Šilutė is a district-level clue. The certificate gives no site coordinate.'),
  15:('538984 555923 635677 656681','rpp.html','17/027','Laukesos labels are in Tauragė. The Yearbook gives Zarasai. The certificate does not specify a boundary.'),
  16:('635771 675449 293766 598732','rpp.html','17/022','Several polygons share Ežerėlio labels. Ezerelis also appears in the company name for Paliai, 16/004.'),
  17:('635025','bog.html','Sulinkių durpynas','Radviliškis. Two labels agree in one polygon. The company describes extracting peat at Sulinkiai.'),
  24:('624849','kar.html','Menčių klinčių karjere','Company, material, named quarry and district agree. The register polygon is smaller than historical reported areas.')}
 for r in tab('Yearbook'):
  if r['country']!='Lithuania':continue
  fid=r['facility']
  nums,f,loc,note=refs.pop(int(fid[3:]))
  assert PLACE.get(fid,'')==r['site']
  yield dict(id=fid,name=r['name'],place=r['place'],company=r['operator'],entry=r['entry'],commodity=r['commodity'],
    site=r['site'],decision='Historical reference'if r['site']else 'Unplaced',note=note,candidates=' '.join('L'+n for n in nums.split()),
    yearbook=r['source'],file=f,locator=loc,source=url(f))
 assert not refs

PLACE={'LTU0008':'LTP-634943','LTU0017':'LTP-635025','LTU0024':'LTQ-624849'}

@lru_cache(None)
def texts(f):
 from gravel import pages
 return list(pages(MUS if f=='museum20.pdf'else D/f))
def cite(f,page,loc):
 return dict(file=f,page=page,locator=loc,page_sha256=sha(texts(f)[page-1].encode()),
  source=('https://fmm.ru/images/6/60/Kasatkin_1_2020-2_rus.pdf'if f=='museum20.pdf'else url(f))+'#page='+str(page))

def populations():
 # Section 5.1 reports ranges. Count samples only in the column for section 2.5.
 for key,fabric,samples,size,bubble,slo,shi,mode in [
  ('A','Inter- and intra-particle cement',2,'5–30','<5','0.35','23.18','70–75'),
  ('B','Spar in vugs',6,'5–35','5–10','0.71','23.18','90–100 and 120–140'),
  ('C','Fracture fill',6,'5–35','5–20','0.35','21.47','120–130')]:
  yield dict(id=key,host='Calcite',scope='Lithuania · Silurian carbonates',fabric=fabric,samples=samples,
     stage='Primary · authors’ interpretation',size_um=size,vapour_liquid_pct=bubble,
     salinity_low_wt_pct_eq=slo,salinity_high_wt_pct_eq=shi,peak_C=mode,method='Leica DM4P · LINKAM THMS600 · ice melting, binary NaCl–H₂O',
     method_source=url('sil.pdf')+'#page=6',method_sha256=sha(texts('sil.pdf')[5].encode()),
     **cite('sil.pdf',9,'Kaminskaite-Baranauskiene et al. · §5.1 and §2.5 on p. 6'))

def histogram():
 # Independent of PDF display scale. Read the column midpoint in the original embedded JPEG.
 import pypdf,numpy as np
 images=pypdf.PdfReader(D/'sil.pdf').pages[2].images
 pic,=[im for im in images if im.image.size==(2154,777)]
 rgb=np.asarray(pic.image.convert('RGB'),dtype=int)
 R,G,B=rgb[:470].transpose(2,0,1)
 panels=[('A',(R-G>47)&(B-G>15),131,636,10,438,25.25,55,5),
         ('B',(B-G>47)&(B-R>47),703,1347,11,441,13.45,60,10),
         ('C',(G-B>45)&(R-B>45),1431,2136,14,443,16.2,60,10)]
 for k,mask,left,right,n,zero,pitch,start,step in panels:
  for i in range(n):
   x=round(left+(right-left)*(i+.5)/n)
   y=int(np.flatnonzero(mask[:,x])[0])
   value=(zero-y)/pitch
   count=round(value)
   assert abs(value-count)<.25
   for off in [-5,5]:
    assert round((zero-int(np.flatnonzero(mask[:,x+off])[0]))/pitch)==count
   lo=start+i*step
   yield dict(id=k+str(i+1),parent=k,from_C=lo,to_C=lo+step,frequency=count,
    position='Below'if lo+step<=70 else 'Above'if lo>=140 else 'Within',
    x_px=x,top_px=y,base_px=zero,px_per_count=pitch,unrounded=round(value,5),jpeg_sha256=sha(pic.data),
    **cite('sil.pdf',3,'Figure 4'+k.lower()+' · coloured bar '+str(i+1)+' from left'))

WATER_COLS='pH solids_180C Cl Br J HCO3 SiO3 SO4 Fe_total Ca Mg NH4 Na K'.split()
WATER=[
 ('Bedugnis-1','6.4 99.3 60.128 0.533 0.003 0.327 0.095 1.292 0.189 8.247 2.858 0.01 27.8 1.01'),
 ('Vilkaviškis-135','6.7 74.1 45.309 0.191 0.003 0.375 0.029 0.652 0.364 4.673 2.019 0.048 20.07 0.525'),
 ('Bliūdžiai-156','6.5 106.2 60.607 0.33 - 0.085 - 0.603 - 9.05 2.648 - 24.49 0.427'),
 ('K. Naumiestis-43','- 76.2 46.458 0.194 0.0004 0.121 - 0.121 0.005 3.65 2.384 - 21.75 0.371'),
 ('Vilkaviškis-137','- 75.8 44.409 0.19 - 0.161 - 0.61 - 3.879 2.321 - 20.48 0.268'),
 ('Vilkaviškis-126','- 75.5 45.075 0.181 - 0.186 - 0.125 - 3.706 2.027 - 21.448 0.266')]

def waters():
 for n,(well,line)in enumerate(WATER,1):
  cells={k:v if v!='-'else ''for k,v in zip(WATER_COLS,line.split(),strict=True)}
  assert ' '.join(v for v in cells.values()if v)in texts('sil.pdf')[8]
  yield dict(id='W'+str(n),well=well,**cells,method='Formation water · analysis technique unspecified in Table 5',
    basis='§6.5 supports g/L for solids, Cl, SO₄, Ca and Mg. No units on the table itself. Other analytes as printed.',
    units_url=url('sil.pdf')+'#page=11',**cite('sil.pdf',9,'Table 5 · row '+str(n)+' · '+well))

def baltic():
 import antilles
 # Vertical entries in a shared cell deliberately stay together. No assignment by sequence.
 for n,z,host,th,te,ice,fi,note in [
  (1,'1770.80','Carbonate, ?anhydrite','92.6','-44','-6.3','','Host uncertain. The eutectic cautions against assuming pure NaCl.'),
  (2,'1837.35','Quartz with glauconite','96.4','-21.3','-4.2','AQ','Keep the mineral association with the reading.'),
  (3,'1863.05','Dolomite','103.3','','-3.3','AQ','Mineral as printed in Table 1. The abstract names quartz and calcite.'),
  (5,'1872.45','Quartz','120','','-3.2','','No FI code in this row.'),
  (6,'1879.00','Quartz','100','','-3.3','AQ','No eutectic reported here.'),
  (9,'1895.12','Quartz','74.5 | 163','','-4.2','','Two Th entries and one melting entry. Figure 3A shows pseudosecondary inclusions at this depth. Individual matches are unknown.'),
  (10,'1899.70','Quartz','139.8 | 29','','-4.2 -3.7','AQ | CO₂','Two Th entries, two FI codes and one ice range. No one-to-one pairing inferred.'),
  (11,'1901.65','Quartz','97.3','AQFI','-3.2','','AQFI appears under Te. Retain the text in its printed column.'),
  (12,'1902.50','Quartz','166.8','-21.3 | AQFI','-8.2 -4.8','','The Te cell also contains AQFI. Table 1 reads 166.8 while the abstract ends at 166.3 °C.')]:
  limits=sorted(antilles.salt(-float(v)) for v in ice.split())
  yield dict(id='F'+str(n),depth_m=z,host=host,Th_C=th,Te_cell=te,Tm_ice_C=ice,FI_cell=fi,
    conditional_wt_NaCl_eq=' to '.join(str(v)for v in limits),equation=antilles.EQUATION,
    note=note,method='Heating and freezing · reported cells',**cite('off.pdf',5,'Jarmołowicz-Szulc & Leśniak · p. 390 · Table 1 · sample '+str(n)))

def growth():
 obs=[
 (11,'Fig. 9d · §6.4','Echinoderm fragments','Syntaxial calcite overgrowth','Substrate','Grainstones. The authors report a decrease in primary pore space.'),
 (13,'Discussion · Fig. 18','Syntaxial cement','Inter- and intra-particle cement','Proposed order','Reconstruction of early cementation. The 70–75 °C peak belongs to the latter group.'),
 (13,'Discussion · temperature peaks','Particle cementation','Dissolution and vug formation','Proposed order','Pore opening is a separate episode in the reconstruction.'),
 (13,'Discussion · fractures and vugs','Dissolution cavities','Partial or complete spar fill','Proposed order','The two temperature peaks may record two generations. Individual inclusions are unassigned.'),
 (11,'Fig. 9b · §6.4','Scalenohedral spar','Rhombohedral spar','Growth order','Fracture and vug surfaces. Crystal habit distinguishes two generations.'),
 (10,'§6.1.1 · Figs. 5–6','Calcite cement','Siderite, pyrite and silica','Association only','Observed together. This does not establish a sequence among these minerals.'),
 (10,'§6.1.4','Calcite','Silica','Replacement','Observed in the micritic matrix in some samples.'),
 (11,'Fig. 10b–d','Pre-existing calcite','Authigenic quartz','Replacement','Local replacement near stylolites and fractures.'),
 (14,'Discussion · oil stains','Dolomitization','Oil inflow','Inferred order','Authors infer relative time from staining.'),
 (14,'Discussion · compaction','Dolomitization','Stylolites and tension gashes','Proposed order','The burial interpretation is tentative.'),
 (14,'Discussion · fluid pathways','Stylolite surfaces and enlarged pores','Pyrite and silica','Proposed order','Their timing relative to carbonate cementation remains tentative.'),
 (14,'Discussion · leaching','Continued leaching','Oil accumulation','Proposed order','Relative reconstruction for the studied rocks.'),
 (9,'§5 · last sentence','Vein calcite, dolomite','Gypsum, vug calcite','Isotope trend only','This list describes increasing carbon isotope values. It cannot be read as a clock.')]
 for i,(p,loc,a,b1,relation,note)in enumerate(obs,1):
  yield dict(id='G'+str(i),first=a,second=b1,relation=relation,note=note,**cite('sil.pdf',p,'p. '+str(p)+' · '+loc))

def museum():
 for i,(p,scope,title,note)in enumerate([
  (3,'Accession','56077 · several crystals','The museum received the crystals from K. A. Nenadkevich in 1953. That dates the transfer. The collecting date and working remain unknown.'),
  (4,'Label','Fig. 3 · locality','Bukuka. The illustrated label provides no pit number or modern sample ID.'),
  (4,'Overprint','Fig. 4 · iron hydroxide crusts','Brown crusts cover parts of the bismuthinite. The order relative to the sulfate veinlets is unresolved.'),
  (5,'Overprint','Fig. 5 · partial replacement','Cannonite and leguernite form intimate intergrowths after bismuthinite. Their relative growth order remains unknown.'),
  (5,'Solid analysis','Cannonite','Three analyses averaged. The authors calculated water from stoichiometry.'),
  (5,'Solid analysis','Leguernite','Four analyses averaged. The authors suspect the porous material polished poorly. No mass balance correction is applied.')
 ],1):
  comp={5:('82.51','13.41','3.10','99.02'),6:('79.59','10.80','','90.39')}.get(i,('','','',''))
  assert all(x in texts('museum20.pdf')[p-1] for x in comp)
  yield dict(id='M'+str(i),scope=scope,title=title,note=note,**dict(zip(['Bi2O3_wt','SO3_wt','calculated_H2O_wt','sum_wt'],comp)),
    **cite('museum20.pdf',p,'Kasatkin, Škoda & Chukanov · p. '+str(52+p)+(' · results'if p==5 else '')))
 from gravel import pages
 for i,(f,p,loc,anchor,title,note)in enumerate([
   ('ontoev64.pdf',2,'Ontoev · p. 135','карьер 18','Stockwork stringers','Bismuthinite occurs in quartz stringers in pit 18. The same mineral also occurs in ore veins elsewhere at Bukuka.'),
   ('ontoev64.pdf',4,'Ontoev · p. 137 · Fig. 2, column 11','3/56, карьер 18','3/56 · pit 18','Bismuthinite spectrum. No gas or ice measurement.'),
   ('redina19.pdf',5,'Redina et al. · p. 94','Buk\x1a4','Buk-4 · association IV','Quartz veins with bismuthinite, pyrite and wolframite. IV identifies an association. It does not identify a working.'),
   ('redina19.pdf',6,'Redina et al. · p. 95 · IV','В кварцевых жилах IV','Quartz fluid populations','The authors relate primary and pseudosecondary inclusions to bismuth mineralization. This is a timing interpretation.'),
   ('redina19.pdf',7,'Redina et al. · p. 96 · table','Buk\x1a4','Buk-4 · primary VL','The 340–350 °C row belongs to quartz. No specimen catalogue or mine plan here joins it to 3/56 or 56077.')],7):
  src=next(r for r in tab('regional-sources')if r['file']=='literature/kukulbey/'+f)
  excerpt=list(pages((D.parent/src['file']).resolve()))[p-1]
  assert anchor in excerpt
  yield dict(id='M'+str(i),scope='Pit comparison',title=title,note=note,Bi2O3_wt='',SO3_wt='',calculated_H2O_wt='',sum_wt='',
    file=f,page=p,locator=loc,page_sha256=sha(excerpt.encode()),source=src['input_or_query']+'#page='+str(p))

def sources():
 raw={'public.html':'Geoportal · open GRPK, SHP distribution and CC BY 4.0 terms',
   'grpk.json':'GRPK · classes on layer 24','grmeta.json':'GRPK · Ministry attribution',
   'wet.json':'GPF · wetland inventory · layer 0','wetmanual.pdf':'GPF · 2018 specification p. 4',
   'possible.json':'Potential use flag without a pit code · aggregate only',
   'sil.pdf':'Kaminskaite-Baranauskiene et al. (2025) · 10.1016/j.geoen.2025.213704',
   'off.pdf':'Jarmołowicz-Szulc & Leśniak (2025) · 10.7306/2025.40',
   'rpp.html':'RPP · snapshot of issued certificates','durp.html':'Durpeta · units',
   'bog.html':'Sulinkiai · production','kar.html':'Naujasis kalcitas · quarry',
   'place.html':'Akmenė district encyclopaedia · quarry history'}
 for k in ('used','idle'):
  raw[k+'.json']='GPF · control set of object IDs'
  for i in range(0,len(j(k)['objectIds']),750):raw['p'+k+str(i)+'.json']='GPF · object attributes'
 for k,a in groups():raw['check'+k+'.json']='GPF · point query group '+k
 for f in sorted(D.glob('solo*.json')):raw[f.name]='GPF · single point check'
 for f,credit in raw.items():
  p=D/f
  yield dict(file=f,path='nemunas67/'+f,bytes=p.stat().st_size,sha256=digest(p),accessed=b(f+'.time').decode().strip(),
    credit=credit,source=url(f),offset='',compressed_bytes='',crc32='')
 # The national archive is large. Retain the terminal directory and each used member, including the exact compressed offsets.
 z=b('zmeta.bin')
 footer=struct.unpack_from('<4s4H2IH',z,len(z)-22)
 assert footer[0]==b'PK\x05\x06' and footer[4]==159 and len(z)==65558
 members=dict(files(z,footer))
 for key in ('zmeta.bin','PLOTAI_1.cpg','PLOTAI_1.prj','PLOTAI_1.shx','PLOTAI_1.dbf','PLOTAI_1.shp','RIBOS.dbf','RIBOS.shp','VIETOV_T.dbf','VIETOV_T.shp'):
  p=D/key
  if key=='zmeta.bin':
   time='';offset=footer[-2]+footer[-3]+22-len(z);crc='';packed=''
  else:
   offset,packed,n,crc,method=members[key]
   assert p.stat().st_size==n and method in [0,8]
   time=b('area12.bin.time'if key=='PLOTAI_1.shp'else key+'.raw.time').decode().strip()
  yield dict(file=key,path='nemunas67/'+key,bytes=p.stat().st_size,sha256=digest(p),accessed=time,
   credit='GRPK © Lietuvos Respublikos aplinkos ministerija · SSVA · CC BY 4.0',source=ZIP,
   offset=offset,compressed_bytes=packed,crc32=crc)
 for t in tab('regional-sources'):
  if t['file']in ('literature/kukulbey/'+s for s in ['ontoev64.pdf','redina19.pdf','museum20.pdf']):
   yield dict(file=Path(t['file']).name,path=t['file'],bytes=t['bytes'],sha256=t['sha256'],accessed='',
      credit='Bukuka · see Vugg-regional-sources.csv',source=t['input_or_query'],offset='',compressed_bytes='',crc32='')

def files(z,footer):
 start=len(z)-22-footer[-3]
 for _ in range(footer[4]):
  a=struct.unpack_from('<4s6H3I5H2I',z,start)
  assert a[0]==b'PK\x01\x02'
  name=z[start+46:start+46+a[10]].decode()
  yield name.split('/')[-1],(a[-1],a[8],a[9],a[7],a[4])
  start+=46+sum(a[10:13])

NAMES='areas labels outlines yearbook history peat inclusions bars water baltic growth museum sources'.split()
def datasets():
 from kalba import stringify
 tables=(*survey(),gap(),history(),certificates(),populations(),histogram(),waters(),baltic(),growth(),museum(),sources())
 data={k:stringify(v)for k,v in zip(NAMES,tables,strict=True)}
 matches={v['id']:v['point_code'] for v in tab('point-review')}
 data['areas']=[dict(r,world_conflict=matches.get(r['site'],''))for r in data['areas']]
 return data

def compact(d):
 out={k:[{a:v for a,v in t.items()if v and not a.endswith('sha256')}for t in rows]for k,rows in d.items()if k not in ('sources','outlines')}
 plots={r['id']:r for r in out['areas']}
 for r in d['outlines']:
  plots[r['id']].update(width=r['span_m'],dot=[int(r['ref_x']),int(r['ref_y'])],dots=json.loads(r['labels']),rings=json.loads(r['paths']))
 return out
def build(table):
 d=datasets()
 for k,v in d.items():table('Vugg-Nemunas-'+k+'.csv',v)
 return compact(d)

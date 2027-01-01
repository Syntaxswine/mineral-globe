"""Marmora Asiatica and five additional working references in the Armenian RGF."""
from pathlib import Path
import csv,io,re,sys,math,json,hashlib
from collections import Counter,defaultdict
root=Path('../..')
d=Path('arch30')
def sha(b):return hashlib.sha256(b).hexdigest()
def path(k):return root/f'Vugg-Marble-{k}.csv'
def read(f):return json.loads((d/f).read_bytes())
def records(p):
 with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def rows(k):return records(path(k))
def table(k,a):
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,fieldnames=list(a[0]),lineterminator='\n')
 w.writeheader();w.writerows(a)
 raw=s.getvalue().encode('utf-8-sig')
 if '--write'in sys.argv and '--sources'in sys.argv:
  if not path(k).exists() or path(k).read_bytes()!=raw:path(k).write_bytes(raw)
 else:assert path(k).read_bytes()==raw,k
base='https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer'
urls={
 "uw.html": "https://marmoraasiatica.uw.edu.pl/fieldowork/",
 "marItem.json": "https://www.arcgis.com/sharing/rest/content/items/904ecfd545234c76adbf8943f13dba25?f=json",
 "mar.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer?f=json",
 "srv0_9.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/layers?f=json",
 "mar3.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/3/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg3.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/3/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc3.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/3/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar4.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/4/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar5.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/5/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar14.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/14/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg14.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/14/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc14.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/14/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar15.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/15/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar16.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/16/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar21.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/21/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg21.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/21/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc21.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/21/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar23.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/23/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar25.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/25/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar27.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/27/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar38.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/38/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg38.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/38/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc38.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/38/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar39.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/39/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar40.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/40/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar48.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/48/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg48.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/48/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc48.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/48/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar49.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/49/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar50.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/50/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar54.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/54/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "marg54.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/54/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&outSR=4326&f=json",
 "marc54.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/54/query?where=1%3D1&returnCountOnly=true&f=json",
 "mar55.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/55/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "mar56.json": "https://services3.arcgis.com/ZlNbIyhmDiDfsIBn/arcgis/rest/services/MARMORA_ASIATICA_2021_WFL1/FeatureServer/56/query?where=1%3D1&outFields=*&orderByFields=OBJECTID&f=json",
 "app.json": "https://www.arcgis.com/sharing/rest/content/items/cd5c2bc5051a41ed8935135aba0370a0/data?f=json",
 "webmap.json": "https://www.arcgis.com/sharing/rest/content/items/17f0b8d94f9d46ae95baf12aa993092a/data?f=json",
 "pr.html": "https://marmoraasiatica.uw.edu.pl/quarries/prokonnesos/",
 "summary.html": "https://marmoraasiatica.uw.edu.pl/project-summary/",
 "meth.html": "https://marmoraasiatica.uw.edu.pl/methodologies/",
 "geofund.html": "https://www.geo-fund.am/en"
}
districts={3:('Göktepe',4,5),14:('Aphrodisias',15,16),21:('Prokonnesos',27,23),38:('Ephesos',40,39),48:('Altıntaş',49,50),54:('Dokimeion',55,56)}
admitted={
 124:('Merdzavan · north','Basalt','2010 cover · field 001 reads 2008'),
 130:('Yerevan · Avan','Salt','1984'),
 136:('Erebuni','Tuff','1995'),
 150:('Lesnoye','Andesite','1983 form · accepted 1984'),
 290:('Ararat · Arlyu','Travertine','2007')}
def arm():return {int(r['id']):r for r in records(root/'Vugg-Armenia-map.csv')}
def register(put,links):
 for f,u in urls.items():links['arch30/'+f]=u
 for r in rows('quarries'):
  k=r['key']
  put(k,'MAQ',float(r['lon']),float(r['lat']),'Turkey',r['district'],r['district']+' · '+r['name'],r['status'],'Marble','','Quarry',r['url'],'Marble',
      file='arch30/mar'+r['layer']+'.json',locator=r['title']+' · OBJECTID '+r['oid']+' · map FID '+r['fid'],
      position='Survey reference. '+r['relation']+'. No current activity inferred.',dated='Marmora Asiatica · survey inventory')
 am=arm()
 for i,(name,product,year)in admitted.items():
  r=am[i];url=r['document'];f=f'arch30/arm{i}.pdf'
  links[f]=url
  put('HAP-'+str(i),'HAP',float(r['lon']),float(r['lat']),'Armenia',r['region'],name,year+' · passport reports working',product,'','Deposit reference',url+'#page=3',product,
      file=f,locator=f'RGF {i} · PDF 1 status, PDF 3 field 009',position='Geological Fund reference within half a minute on both axes. No precise working boundary or current operation inferred.',dated=year)
def featureurl(i,k):
 return f'{base}/{i}/query?where=OBJECTID%3D{k}&outFields=*&outSR=4326&f=json'
def query(i):return read('mar'+str(i)+'.json')['features']
def project():
 import pyproj as pp,shapely as sh
 xy=pp.Transformer.from_crs(3857,32635,always_xy=True).transform
 ll=pp.Transformer.from_crs(3857,4326,always_xy=True).transform
 assert read('marItem.json')['id']==read('mar.json')['serviceItemId']=='904ecfd545234c76adbf8943f13dba25'
 assert read('marItem.json')['url']==base and 'arcg.is/vyviO'in (d/'uw.html').read_text('utf8')
 assert read('app.json')['values']['webmap']=='17f0b8d94f9d46ae95baf12aa993092a'
 layers={r['id']:r['name']for r in read('srv0_9.json')['layers']}
 web={r['title']:r['featureCollection']['layers'][0]['featureSet']['features'] for r in read('webmap.json')['operationalLayers']if 'featureCollection'in r}
 def point(f):
  g=f['geometry'];return sh.Point(*xy(g['x'],g['y']))
 def angles(f):
  g=f['geometry'];return [round(z,7)for z in ll(g['x'],g['y'])]
 def polygon(f):
  rings=f['geometry']['rings']
  assert all(ring[0]==ring[-1]for ring in rings)
  shape=sh.build_area(sh.union_all([sh.LineString([xy(*p)for p in ring])for ring in rings]))
  assert shape.is_valid and not shape.is_empty
  return shape
 def pairs(i):
  v=read(f'mar{i}.json')
  assert not v.get('exceededTransferLimit') and v['spatialReference']['latestWkid']==3857
  for a,b in zip(v['features'],web[layers[i]],strict=True):
   assert (a['attributes']['NAME']or'').strip()==b['attributes']['NAME'].strip()
   assert a['attributes'].get('TYPE')==b['attributes'].get('TYPE')
   assert b['geometry']['spatialReference']['latestWkid']==3857
   yield a,b
 def coords(g,h):
  return dict(e=round(g.x,2),n=round(g.y,2),map_e=round(h.x,2),map_n=round(h.y,2))
 def sketch(shape):
  return json.dumps([[[round(x,2),round(y,2)]for x,y in r.coords]for r in sh.get_rings(sh.get_parts(shape))],separators=(',',':'))
 points=[];outlines={};tested=[];samples=[]
 for i,(city,sample,outline)in districts.items():
  polys={};mapped={}
  for layer in ([23,25]if i==21 else [outline]):
   for r,b in pairs(layer):
    k=r['attributes']['OBJECTID'];tag=f'P{layer}-{k}';label=r['attributes']['NAME']or''
    shape=polygon(r);polys[tag]=shape
    mapped[tag]=polygon(b);gap=sh.hausdorff_distance(shape,mapped[tag])
    assert gap<9
    outlines[tag]=dict(key=tag,district=city,layer=layer,oid=k,fid=b['attributes']['FID'],name=label,area_m2=round(shape.area,2),map_difference_m=round(gap,4),url=featureurl(layer,k),utm35=sketch(shape),map_utm35=sketch(mapped[tag]))
  native=list(pairs(i))
  geo={g['attributes']['OBJECTID']:g for g in query('g'+str(i))}
  assert len(native)==len(geo)==read(f'marc{i}.json')['count']
  for a,b in native:
   p=point(a);x,y=angles(a)
   r=a['attributes'];k=r['OBJECTID'];label=r['NAME'];typ=r.get('TYPE','');key=f'MAQ-{i}-{k}'
   same=geo[k];assert same['attributes']==r and [round(same['geometry'][j],7)for j in ('x','y')]==[x,y]
   gap=p.distance(point(b));assert gap<.54 and 26<x<32 and 36<y<42
   hits=[t for t,g in polys.items()if g.contains(p)]
   named=[t for t in polys if outlines[t]['name']==label]
   assert len(hits)<=1
   for t in dict.fromkeys(hits+named):
    tested.append(dict(quarry=key,outline=t,inside=int(t in hits),named=int(t in named),edge_m=round(p.distance(polys[t].boundary),4)))
   if hits:
    status='Inside same-code outline'if hits[0]in named else'Inside differently labelled outline'if outlines[hits[0]]['name']else'Inside unnamed outline'
   elif named:status='Outside same-code outline'
   else:status='No linked outline'
   if i==21:
    assert hits and outlines[hits[0]]['layer']=={'A':23,'M':25}[typ]
   points.append(dict(key=key,district=city,name=label,layer=i,title=layers[i],oid=k,fid=b['attributes']['FID'],kind=typ,
    status={'A':'Ancient quarry · survey class','M':'Modern quarry · survey class','':'Marble quarry · individual date unspecified'}[typ],
    lon=x,lat=y,**coords(p,point(b)),map_difference_m=round(gap,5),relation=status,inside=' '.join(hits),named=' '.join(named),url=featureurl(i,k)))
  for a,b in pairs(sample):
   attrs=a['attributes'];k=attrs['OBJECTID'];label=attrs['NAME']or''
   g=point(a);h=point(b);lon,lat=angles(a)
   def hits_at(p,shapes):return ' '.join(t for t,z in shapes.items() if z.contains(p))
   vals=list(attrs.items())[2:];mv=list(b['attributes'].items())[2:]
   assert len(vals)==len(mv)==10
   flag=lambda x:x if x in ('X','XX')else''
   assert [flag(s)for _,s in vals]==[flag(s)for _,s in mv]
   marks=' · '.join(f'{name} {s}'for name,s in vals if flag(s))
   samples.append(dict(key=f'S{sample}-{k}',district=city,layer=sample,oid=k,fid=b['attributes']['FID'],name=label,
    lon=lon,lat=lat,**coords(g,h),map_difference_m=round(g.distance(h),5),
    inside=hits_at(g,polys),other_outline=hits_at(g,mapped),map_point=hits_at(h,polys),map_both=hits_at(h,mapped),
    methods=marks,url=featureurl(sample,k)))
 table('samples',samples)
 print(Counter((bool(r['inside']),bool(r['map_both']))for r in samples),[ (r['name'],r['map_difference_m'],r['inside'],r['other_outline'],r['map_point'],r['map_both'])for r in samples if r['map_difference_m']>.54])
 table('quarries',points);table('outlines',list(outlines.values()));table('tests',tested)
 print(len(points),len(outlines),len(tested),Counter(r['relation'] for r in points))
# Manual reading of covers, then original fields 004 and 009 for worked deposits.
worked={
 124:('Merdzavan · north',40,10,44,23),130:('Yerevan · Avan',40,13,44,34),
 136:('Erebuni',40,8,44,32),150:('Lesnoye',40,10,44,32),290:('Ararat · Arlyu',39,53,44,43),
 254:('Ararat · clay and travertine',39,51,44,45),256:('Ararat · Gorovan',39,53,44,32),
 127:('Spandaryan',40,12,44,25),128:('Akhtanak',40,10,44,26),132:('Jrvezh',40,10,44,34),
 134:('Spandaryan',40,12,44,25),137:('Nork · Lilit-Gor',40,12,44,30),141:('Nork',40,15,44,45),
 143:('Nork · altered name',39,45,46,15),144:('Sari-Takh',40,9,44,32),
 145:('Sari-Takh · east',40,9,44,32),151:('Aragats',40,21,43,40)}
covers={'Explored':[271,276,142],'Reserve':[624,754,129,131,152],'Occurrence':[1280,1282],
 'Preparation':[655,116,117,118,119,121,122,123,149,135,138,139,140,146,148],
 'Conservation':[125,126,133,153],'Unclear · review scan':[147]}
def passports():
 from lxml import html
 data=arm();a=[];extra={}
 marks={int(u.xpath('.//*[@data-url]')[0].get('data-url').split('/')[-1]):u for u in html.fromstring((d/'geofund.html').read_text('utf8')).xpath('//*[@data-lat]')}
 states={i:k for k,v in covers.items() for i in v}
 assert not set(states)&set(worked)
 for i in sorted(set(states)|set(worked)):
  r=data[i];m=marks[i];extra[f'arm{i}.pdf']=r['document']
  assert (m.get('data-lng'),m.get('data-lat'))==(r['lon'],r['lat'])
  key='HAP-'+str(i)
  name=printed=dx=dy=year=page=''
  reason='No working established on cover'
  if i in worked:
   name,nd,nm,ed,em=worked[i];page=2 if i in (143,151)else 3
   printed=f'{nd}°{nm:02}′ N {ed}°{em:02}′ E'
   dx=round((float(r['lon'])-ed)*3600-em*60,5)
   dy=round((float(r['lat'])-nd)*3600-nm*60,5)
   reason='Basalt on scan, travertine on map'if i==145 else'Outside half-minute test'if max(abs(dx),abs(dy))>30 else'Released'
   if i in admitted:
    assert admitted[i][0]==name and r['match']=='Unique'
    year=admitted[i][2]
  assert (reason=='Released')==(i in admitted)
  a.append(dict(key=key,id=i,name=name,region=r['region'],map_class=r['map_class'],year=year,cover=states.get(i,'Working'),page=page,field009=printed,lon=r['lon'],lat=r['lat'],east_arcsec=dx,north_arcsec=dy,verdict=reason,url=r['document']))
 table('forms',a)
 return extra

def pack():
 data={k:rows(k)for k in 'quarries outlines samples forms fluids cells offsets thermal stages growth marks triangles tests'.split()}
 for r in data['outlines']:
  for k in ('utm35','map_utm35'):r[k]=json.loads(r[k])
 data['urls']={s['file']:s['url']for s in rows('sources')}
 return data

def audit():
 from marble_studies import test
 data=pack()
 for k,n in dict(quarries=363,outlines=316,samples=1036,forms=47,fluids=14,thermal=37,stages=16,growth=23,marks=197).items():
  assert len(data[k])==len({r['key']for r in data[k]})==n,k
 assert len(rows('pages'))==109 and len(data['urls'])==93
 for t in rows('sources'):
  p=Path(t['local'])
  if '--sources'in sys.argv or p.exists():
   assert sha(p.read_bytes())==t['sha256']and p.stat().st_size==int(t['bytes']),p
 q=data['quarries'];s=data['samples']
 assert Counter(r['kind']for r in q)=={'A':49,'M':77,'':237}
 assert sum(r['relation']=='Inside same-code outline'for r in q)==307
 assert {k for k,v in Counter(r['name']for r in q).items()if v>1}=={'PR59','PR88','PR96'}
 assert len(data['tests'])==321 and max(float(t['map_difference_m'])for t in q)<.54
 assert {t['name']for t in s if float(t['map_difference_m'])>.54}=={'AL1T1','AL1T2'}
 assert [sum(bool(r[k])for r in s)for k in ('inside','other_outline','map_point','map_both')]==[553,419,555,412]
 assert sum(r['inside']!=r['map_both']for r in s)==193
 assert sum(r['inside']==r['map_both']==r['map_point']==r['other_outline']!=''for r in s)==372
 assert Counter(t['verdict']for t in data['forms'])=={'Released':5,'No working established on cover':30,'Outside half-minute test':11,'Basalt on scan, travertine on map':1}
 assert {int(t['id'])for t in data['forms']if t['verdict']=='Released'}==set(admitted)
 assert {r['key']for r in data['fluids']if r['context']=='Host conflict'}=={'TK-53'}
 c=data['cells']
 assert len({(v['sample'],v['element'])for v in c})==len(c)==196
 na={v['sample']:v['ppm']for v in c if v['element']=='Na'}
 for v in c:
  if v['element']!='Na':assert test(na[v['sample']],v['ratio'],v['ppm'])==(v['test'],v['calc_ppm'])
 assert Counter(v['test']for v in c)=={'overlap':94,'blank':61,'reference':14,'qualified':11,'differs':16}
 assert [(v['sample'],v['element'],v['neighbour'])for v in data['offsets']if v['test']=='overlap']==[('TK-21','Ag','Sr'),('TK-61','Mn','Ca'),('TK-61','Fe','Mn'),('TK-61','Cu','Fe'),('TK-61','Zn','Cu')]
 assert sum(bool(t['warning'])for t in data['marks'])==20
 assert Counter(r['first_pass']for r in data['triangles'])=={'1':4,'2':1}
 p=root/'Vugg-Marble.json'
 if '--sources'in sys.argv and '--write'in sys.argv:p.write_bytes(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()+b'\n')
 assert json.loads(p.read_bytes())==data
 print('Marble · 363 quarry references, 1,036 samples, 47 passports, 196 chemistry tests and 197 figure readings')
def verify(data,records,manifest,original):
 audit()
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Marble*')if p.suffix in ('.csv','.json')}==manifest['marble_audits']
 published=rows('quarries')+[t for t in rows('forms')if t['verdict']=='Released']
 assert {k for k in records if k.startswith(('MAQ-','HAP-'))}=={t['key']for t in published}
 for t in published:
  k=t['key'];m=records[k];v=data['regional'][k]
  if k.startswith('MAQ-'):code='Turkey';name=t['district']+' · '+t['name'];product='Marble';url=t['url']
  else:code='Armenia';name,product,_=admitted[int(t['id'])];url=t['url']+'#page=3'
  assert m[:5]==[float(t['lon']),float(t['lat']),name,code,product],(k,m[:5])
  assert v['source']==k[:3]and v['url']==url
 for code,n,inside in [('TR',629,623),('AM',40,39)]:
  w,=[r for r in data['world']if r['code']==code]
  assert (w['public_records'],w['point_records'])==(n,inside)
if __name__=='__main__':
 if '--sources'in sys.argv:
  import marble_studies as study
  project();study.analysis(d,table);study.archive(d,table,{**urls,**passports()},sha)
 audit()

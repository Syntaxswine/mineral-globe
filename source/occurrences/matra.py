"""Hungary. Reconcile the two 1 December 2026 BATER exports.
A working reference leads to a mining plot, never a town or inferred mine entrance.
"""
from pathlib import Path
import re,json,zipfile,csv,hashlib,io,math,sys
from collections import Counter,defaultdict
from lxml import etree,html
import pyproj,shapely as sh
d=Path("matra93")
def km(k):
 with zipfile.ZipFile(d/(k+'.kmz'))as z:xml=z.read('doc.kml')
 assert xml.count(b'xsi:schemaLocation')==1 and b'xmlns:xsi='not in xml
 r=etree.fromstring(xml.replace(b'<kml ',b'<kml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" ',1))
 for t in r.iter('*'):t.tag=etree.QName(t).localname
 return r.findall('.//Placemark')
def values(v):
 t=html.fromstring(v.findtext('description')).xpath('//tr[count(td)=2]')
 fields={a[0].text_content():a[1].text_content() for a in t}
 assert len(t)==len(fields)
 return fields
def coords(v):return [t.text for t in v.iter("coordinates")]
def ring(k):
 c=[list(map(float,line.split(',')))for line in k.findtext('.//coordinates').split()]
 assert c[0]==c[-1]and all(len(t)==3 and t[2]==0 for t in c)
 return [t[:2]for t in c]
def polygons(v):
 return [sh.Polygon(ring(p.find("outerBoundaryIs")),[ring(t)for t in p.findall('innerBoundaryIs')])for p in v.iter('Polygon')]
to_grid=pyproj.Transformer.from_crs(4326,23700,always_xy=True)
def grid(g):return sh.transform(g,to_grid.transform,interleaved=False)

from yukon import table,blob,sha
root=Path('../..')
def read(k):return table('Matra-'+k)
def save(k,rows):
 s=io.StringIO(newline='')
 w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
 blob(root/('Vugg-Matra-'+k+'.csv'),s.getvalue().encode('utf-8-sig'))
def urls():
 if (d/'urls.json').is_file():return json.loads((d/'urls.json').read_bytes())
 return {Path(t['file']).name:t['url']for t in read('sources')}
def field(text):return [t.strip() for t in text.split(',')]
def translation():
 pairs="""agyag|Clay
agyagos törmelék|Clay-rich debris
alginit|Alginite
andezit|Andesite
anhidrit|Anhydrite
barnakőszén|Brown coal
barnaszén|Brown coal
bauxit|Bauxite
bazalt|Basalt
bazalttufa|Basalt tuff
bazalttufa (-tufit)|Basalt tuff or tuffite
bentonit|Bentonite
bentonitos agyag|Bentonitic clay
blokktégla agyag|Block brick clay
bányászati betonkavics|Concrete gravel
cementipari márga|Cement marl
cementipari mészkő|Cement limestone
dolomit|Dolomite
dolomit murva|Dolomite gravel
durva mészkő|Coarse limestone
dácittufa|Dacite tuff
dácittufa (-tufit)|Dacite tuff or tuffite
egyéb nyersanyag|Other material
falazó homok|Masonry sand
feketekőszén|Hard coal
feketeszén|Hard coal
festékföld agyag|Pigment clay
földpátos homok|Feldspathic sand
gipsz|Gypsum
gneisz|Gneiss
gránit|Granite
gránit murva|Granite gravel
gyógyiszap|Therapeutic mud
homok|Sand
homokkő|Sandstone
homokkő-konglomerátum|Sandstone and conglomerate
homokos kavics|Sandy gravel
horzsakőtufa|Pumice tuff
horzsakőtufa (pumicit)|Pumice tuff
ipari mészkő|Industrial limestone
kaolinos agyag|Kaolinitic clay
kaolinos homokkő-konglomerátum|Kaolinitic sandstone and conglomerate
kavics|Gravel
kavicsos homok|Gravelly sand
kevert ásványi nyersanyag I.|Mixed mineral raw material I
kevert ásványi nyersanyag II.|Mixed mineral raw material II
kevert ásványi nyersanyag III.|Mixed mineral raw material III
klinoptilolitos riolittufa|Clinoptilolite-bearing rhyolite tuff
kovaföld|Diatomite
kovaföld (diatomit)|Diatomite
kristályos mészkő|Crystalline limestone
kvarchomokkő|Quartz sandstone
kvarcit|Quartzite
kálitufa|Potassic tuff
képlékeny agyag II.|Plastic clay II
közlekedésépítési agyag|Transport construction clay
közlekedésépítési homok|Transport construction sand
közlekedésépítési kavics|Transport construction gravel
kőzetiszap|Rock sludge
kőzetliszt|Rock flour
leveles márga|Laminated marl
lignit|Lignite
lignit II. (ortholignit)|Lignite
lápföld|Bog soil
lösz|Loess
minőségi dolomit|Quality dolomite
márga|Marl
mészkő|Limestone
nemes homok|High-grade sand
perlit|Perlite
polimetallikus érc|Polymetallic ore
porlódó dolomit|Friable dolomite
puha mészkő|Soft limestone
radioaktív érc|Radioactive ore
riolit|Rhyolite
riolittufa|Rhyolite tuff
riolittufa (-tufit)|Rhyolite tuff or tuffite
rostos tőzeg|Fibrous peat
rézérc|Copper ore
szén|Coal
timsó|Alum
tömb kristályos mészkő|Crystalline limestone blocks
tömör téglaagyag|Solid brick clay
tőzeg|Peat
tőzeg-lápföld-lápimész|Peat and calcareous bog deposits
tűz- és saválló agyag|Refractory and acid-resistant clay
vakoló homok|Plaster sand
vegyes tőzeg|Mixed peat
vízépítési agyag|Hydraulic construction clay
vízépítési andezit|Hydraulic construction andesite
zeolitos riolittufa|Zeolitic rhyolite tuff
zeolitos riolittufa I.|Zeolitic rhyolite tuff I
zeolitos riolittufa II.|Zeolitic rhyolite tuff II
zeolitos riolittufa III.|Zeolitic rhyolite tuff III
zöldpala|Greenschist
építési homok|Construction sand
építési kavics|Construction gravel
építési mészkő|Construction limestone
érett tőzeg|Mature peat"""
 return dict(t.split('|')for t in pairs.splitlines())
def survey():
 en,hu=km('en'),km('hu')
 assert len(en)==len(hu)==1099 and en[0].getparent().findtext('name')=='Legend'
 out=[];screen=[];terms=Counter();tr=translation()
 plots={}
 types={'külfejtés':'Surface','mélyművelés':'Underground','külfejtés és mélyművelés':'Surface and underground'}
 for v,w in zip(hu[1:],en[1:],strict=True):
  name=v.findtext('name')
  assert v.get('id')==w.get('id')and name==w.findtext('name') and coords(v)==coords(w)
  t=values(v);e=values(w)
  assert tuple(k for k in t if k!='KITERMELES')==tuple('FID VEDNEV KM2 NYERSANYAG NYEA_KOD ZTIPUS FEDO_Z FEKU_Z CEG STATUS BATERSH_TX KEZDODATUM'.split())
  assert tuple(e)==tuple('FID|NAME|KM2|RAW MATERIAL|RM CODE|Z TYPE|TOP Z|BOTTOM Z|COMPANY NAME|STATUS|BATERSH_TX|START DATE'.split('|'))
  assert [t[k]for k in t if k!='KITERMELES']==list(e.values()) and name==t['VEDNEV']
  solid=v.getparent().findtext('name')=='Szilárd ásványi nyersanyag bányatelek'
  code=t['BATERSH_TX']
  why='Outside solid mining plot class' if not solid else 'No holder listed' if t['CEG']=='nincs jogosított' and code!='200500' else ''
  site=''if why else 'HUP-'+code
  screen.append(dict(key=v.get('id'),fid=t['FID'],plot=code,category=w.getparent().findtext('name'),site=site,reason=why,
    fields_sha=sha(json.dumps(e,ensure_ascii=False,sort_keys=True).encode()),geometry_sha=sha('\n'.join(coords(v)).encode())))
  if not solid:continue
  ps=polygons(v);g=sh.MultiPolygon(ps);gg=grid(g)
  assert g.is_valid and gg.is_valid and len(coords(v))==len(ps)+sum(len(p.interiors)for p in ps)
  biggest=max(ps,key=lambda p:grid(p).area)
  p=biggest.representative_point()
  x,y=round(p.x,9),round(p.y,9)
  pt=sh.Point(x,y)
  assert biggest.contains(pt)and gg.contains(grid(pt))and 16<x<23 and 45<y<49
  stated=float(t['KM2'].replace(',','.'))*1e6
  error=abs(gg.area-stated)*100/stated
  assert error<.4
  pieces=field(t['NYERSANYAG'])
  terms.update(pieces)
  materials=list(dict.fromkeys(tr[z]for z in pieces))
  assert re.fullmatch(r'\d{6}(?:_[BC])?',code)and code not in plots
  plots[code]=g
  out.append(dict(site=site,plot=code,key=v.get('id'),fid=t['FID'],name=name,reason=why,method=t['KITERMELES'],kind=types[t['KITERMELES']],
    raw=t['NYERSANYAG'],codes=t['NYEA_KOD'],primary=materials[0],secondary=', '.join(materials[1:]),holder=t['CEG'],status=t['STATUS'],start=t['KEZDODATUM'],
    z_type=t['ZTIPUS'],top=t['FEDO_Z'],bottom=t['FEKU_Z'],km2=t['KM2'],area_m2=round(gg.area,2),difference_pct=round(error,5),
    parts=len(ps),holes=sum(len(z.interiors)for z in ps),longitude=x,latitude=y,edge_m=round(grid(pt).distance(gg.boundary),3)))
 assert terms.keys()==tr.keys()and len(plots)==754
 save('records',out);save('screen',screen)
 save('terms',[dict(raw=k,label=tr[k],mentions=n)for k,n in sorted(terms.items())])
 print(Counter(t['reason']for t in screen),len(terms),max(v['difference_pct']for v in out))
 return plots
# Explicit joins. Even the numbered aliases in the USGS location footnotes
# are reviewed against the BATER title. No distance threshold assigns a name.
plotmap={5:'613140',8:'200520',9:'604850',43:'608060',45:'200610',15:'603200',56:'601940',57:'611080',59:'602310',72:'609230',58:'610120',14:'601330',19:'200220',20:'606250',74:'615810',26:'200660',27:'200190',60:'602910',61:'602960',69:'605670',34:'200130',46:'610360',47:'614480',48:'601680',51:'603370',52:'600820',53:'601730',55:'602400',73:'613650',38:'604370',76:'600900',71:'613190',44:'200590',41:'200600',39:'200570',40:'608070',68:'608510',49:'603050',50:'601350',54:'603430',42:'200500',36:'200490',65:'612460',62:'614530',63:'613560',64:'609290',67:'600980',70:'609950'}
PLACE={'HUN%04d'%k:'HUP-'+p for k,p in plotmap.items()}
PLACE['HUN0066']='HUG-08'
pages='nyekladhaza nyekladhaza nyekladhaza igrici lasbra yorks kunkavics bazalt vac tatabanya tatabanya pusztamiske puspokmolnari'.split()
def stops(plots):
 gs={k:grid(v) for k,v in plots.items()}
 out=[]
 ps=html.fromstring((d/'lb.html').read_text('utf8')).xpath('//p')[4:29:2]
 for i,p in enumerate(ps,1):
  y,x=re.findall(r'[0-9]+\.[0-9]+',p.getnext().text_content())[:2]
  pt=grid(sh.Point(float(x),float(y)))
  ds=sorted((g.distance(pt),k)for k,g in gs.items())
  (a,k),(b,l)=ds[:2]
  name=' '.join(p.text_content().split()).rstrip(':')
  why={3:'Second route point for pit II',11:'Mill'}.get(i,'')
  ref={1:61,2:60,3:60,5:62,6:63,7:64,8:66,10:67,13:70}.get(i)
  claim=plotmap.get(ref,'')
  out.append(dict(site=''if why else 'HUG-%02d'%i,row=i,name=name,latitude=y,longitude=x,page=pages[i-1]+'.html',reason=why,
    material='Limestone' if i==10 else ''if i==11 else 'Gravel',facility='HUN%04d'%ref if ref else '',
    plot=claim,offset_m=round(gs[claim].distance(pt),1)if claim else '',nearest=k,distance_m=round(a,1),next=l,next_m=round(b,1),
    inside=' | '.join(sorted(code for code,g in gs.items()if g.contains(pt)))))
 assert len(out)==13 and sum(bool(t['site'])for t in out)==11
 save('gps',out)

main=['hu.kmz','en.kmz','hu.html','lb.html']
def register(put,links):
 u=urls();links.update({'matra93/'+name:u[name]for name in main})
 for t in read('records'):
  if not t['site']:continue
  historic=t['plot']=='200500'
  note='Inside largest plot component. Position calculated from permit, no entrance or extraction implied. Start date belongs to register.'
  if historic:note+=' Historical USGS reference only. No holder in December 2026.'
  put(t['site'],'HUP',float(t['longitude']),float(t['latitude']),'Hungary','',t['name'],'Historical reference · no holder' if historic else 'Mining plot · holder on file',t['primary'],t['secondary'],t['kind'],u['hu.html'],t['raw'],
   position=note,file='matra93/hu.kmz',locator='SZTFH · BATER · '+t['key']+' · '+t['plot'])
 for t in read('gps'):
  if not t['site']:continue
  note='Operator GPS for routing. May be an access point. Separate reports can describe one quarry.'
  if t['plot']:note+=' Named plot '+t['plot']+' · '+t['offset_m']+' m to plot area.'
  if t['row']=='8':note+=' Bazalt is the name. No plot number inferred.'
  put(t['site'],'HUG',float(t['longitude']),float(t['latitude']),'Hungary','',t['name'],'Operator directions',t['material'],'','Quarry GPS',u[t['page']],t['name'],
   position=note,file='matra93/lb.html',locator='Lasselsberger · e-útdíj · GPS '+t['row'])
def crosswalk():
 import unicodedata
 def norm(s):return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',s).lower())
 f={t['site']:t for t in read('records')if t['site']}
 gps=read('gps')
 y=[t for t in table('Yearbook')if t['code']=='HU']
 assert len(y)==58 and {t['facility']for t in y}==set(PLACE)and len(set(PLACE.values()))==49
 rows=[]
 colas={48:1,55:2,53:3,76:4,52:5,49:6,50:7,54:8}
 cautions={
  5:'Zeolitic rock named. BATER does not independently confirm the bentonite line.',
  14:'The yearbook places the working at Felsőpetény. The review lists parcels on both sides, including 049/8 and Romhány 0112.',
  20:'The review includes Gyöngyöspata and Szurdokpüspöki parcels. Different holder now listed. Keep the separate USGS states for diatomite and pumice.',
  34:'Use the numbered working name despite the spelling Kincsesnanya in the place field.',
  38:'Same numbered limestone plot. The company differs. A transfer or continuity of production is unverified.',
  42:'Named historical working with zeolitic tuff. No holder listed in December. Do not substitute Mezőzombor II.',
  43:'USGS names quartzite under industrial sand and gravel. BATER lists quartzite among three materials.',
  50:'BATER omits the numeral. Operator, rock and Colas register support the link at Bercel.',
  51:'Name, operator and rock agree. No supporting row in the selected Colas register.',
  52:'The other Recsk II is a different underground metal plot. Use Colas and andesite to distinguish the quarry.',
  62:'Route point outside. The yearbook alias names XVIII regardless of distance.',
  65:'The 2017 refusal alone would not show operation. Two 2022 notices name the same company and plot.',
  66:'Bazalt is the gravel pit name. No numbered alias. Do not infer basalt or assign the nearest plot.',
  71:'BATER lists rhyolite and the USGS lists tuff. Do not infer an identical rock description.'}
 for code,site in sorted(PLACE.items()):
  a=[v for v in y if v['facility']==code];b=a[0];i=int(code[3:])
  assert all((v['name'],v['operator'],v['location_footnote'])==(b['name'],b['operator'],b['location_footnote'])for v in a)
  alias=b['location_footnote'].removeprefix('Also known as ')
  picked=norm(alias or b['name'].removesuffix(' Quarry'))
  t=f.get(site)
  same='';basis='Operator GPS';others=[]
  if t:
   same=norm(t['holder'])[:6]==norm(b['operator'])[:6]
   title=norm(t['name'].split(' - ')[0])
   assert title.startswith(picked)or (i==50 and title=='bercel'),(i,title,picked)
   assert same or i in (20,38,42),(code,b['operator'],t['holder'])
   basis='Numbered alias' if alias else 'Working name'
   others=[v['plot']for v in read('records')if v['site']!=site and norm(v['name'].split(' - ')[0])==title]
  else:assert i==66 and 'bazalt'in next(z['name']for z in gps if z['site']==site).lower()
  pts=' '.join(z['row']for z in gps if z['facility']==code)
  support,locator={14:('rom.pdf','p. 5'),20:('sz.pdf','pp. 1, 8'),38:('myz.pdf','p. 8'),42:('myz.pdf','pp. 3, 8'),65:('tk22.html','Taksony V · 083/14–20')}.get(i,('',''))
  if i in colas:support,locator='cola.pdf','p. 1 · quarry '+str(colas[i])
  if pts:support,locator='lb.html','GPS '+pts
  rows.append(dict(facility=code,site=site,records=' '.join(z['record']for z in a),entries=' '.join(z['entry']for z in a),name=b['name'],alias=alias,place=b['place'],operator=b['operator'],
   commodities=' | '.join(' · '.join(filter(None,[z['commodity'],z['form'],z['status']]))for z in a),basis=basis,other_titles=' '.join(others),
   company='Name stem agrees'if same else 'No holder'if i==42 else 'GPS from operator'if i==66 else 'Different names',gps=pts,source=support,locator=locator,note=cautions.get(i,''),url=b['source'],sha256=b['sha256']))
 save('links',rows)
def documents(original):
 if not original:return
 for k,j,checks in [('zones',17,['enargite','210','350','240','310']),('zones',18,['130','240','160','190','230']),('zones',19,['7-14','33%','1.67']),('zones',26,['110-150','160-200','210-300','less than 5']),
    ('graz',22,['Fürpaß','Zoisit','Symplektit']),('graz',92,['Marmor','Gupper']),('graz',94,['Zoisit','Hohl']),('walter',4,['Burgegg','Zoisit']),
    ('takacs',1,['245','170','9.5','0.5-2.5','goldfieldite']),('sz',8,['0289/2','0206/29']),('rom',5,['049/8','0112']),('myz',8,['Hang','Sümeg'])]:
  import subprocess
  raw=subprocess.check_output(['pdftotext','-enc','UTF-8','-f',str(j),'-l',str(j),'-layout',str(d/(k+'.pdf')),'-'],stderr=subprocess.DEVNULL)
  s=''.join(raw.decode().replace('\xad','').lower().split())
  for v in checks:assert v.lower().replace(' ','')in s,(k,j,v)
 for k in ['tk22','du']:
  assert 'Taksony V.' in html.fromstring((d/(k+'.html')).read_text('utf8')).text_content()
 for key,k in [('tech.html','us.html'),('i1908.html','inv.html')]:
  assert sha((d/k).read_bytes())==next(t['sha256']for t in table('Chita-sources')if t['file']==key)
def contexts():
 z=[t for t in table('Overprint-records')if t['candidate']=='L16']
 assert len(z)==15 and sum(t['evidence']=='listed'for t in z)==7
 a={'42330':('Burgegg','Fracture assemblage','Amphibolite quarry. Walter lists zoisite among fissure minerals, with albite on the walls. Heritsch also lists zoisite in this fissure assemblage.','No order among the fissure minerals. Do not borrow the terminal zeolites of Weinebene in the previous paragraph.','walter.pdf',4,'p. 215 · Schwemmhoisl','graz.pdf',94),
    '20210':('Gupper','Marble and calc-silicate layers','Zoisite in the layered marble and calc-silicate section. Beryl, spodumene and cassiterite are instead reported in the pegmatite remnant on the left.','One quarry list combines rock units. The section is a spatial traverse, not a time series.','graz.pdf',92,'p. 90 · stop 2','graz.pdf',36),
    '20214':('Fürpaß','Rock composition','Zoisite and hornblende are abundant in the rock. The crosscutting fracture contains oligoclase and brown epidote.','The fracture is younger. The passage does not identify zoisite as its fill. Water access during metamorphism is an interpretation.','graz.pdf',94,'p. 92 · stop 5','graz.pdf',22),
    '247509':('Mauthnereck','Locality only','Two table columns have the heading Mauthnereck. Both record zoisite.','The label alone cannot tie either to a face in the Polanz quarry. No stage assignment.','graz.pdf',22,'p. 20 · table 5','graz.pdf',24)}
 out=[]
 for t in z:
  k=t['code']
  name,style,text,note,file,j,loc,ref,h=a.get(k,('','Open','','','','','','',''))
  if k in a:assert t['evidence']=='listed'and name in t['name']
  out.append(dict(code=k,row=t['original_row'],name=t['name'],state=t['evidence'],companions=t['strict_mapped_list'],working=name,context=style,text=text,note=note,
    locator=loc,url=urls()[file]+'#page='+str(j) if file else '',second=urls()[ref]+'#page='+str(h) if ref else ''))
 save('koralpe',out)
 rows=[]
 for i,(place,code,a)in enumerate([('Hohl','',[32,27,27,7,6,1]),('Mauthnereck L','247509',[43,19,24,2,11,1]),('Mauthnereck R','247509',[41,22,28,2,5,2]),('Fürpaß','20214',[25,5,45,18,6,1])],1):
  assert sum(a)==100
  rows.append(dict(column=i,heading=place,compare=code,omphacite_plus_symplectite=a[0],garnet=a[1],hornblende=a[2],zoisite=a[3],quartz=a[4],accessories=a[5],total=sum(a),locator='Heritsch 1980 · p. 20 · table 5',url=urls()['graz.pdf']+'#page=22'))
 save('modes',rows)
def recsk():
 u=urls()
 def doc(k,j):return u[k+'.pdf']+'#page='+str(j)
 events=[
 ('Lahóca','Residual silica','Black matrix stockwork and breccia','Crosscuts and fragments','Massive enargite and luzonite assigned here provisionally.',13),
 ('Lahóca','Black matrix','Pale polymict breccia','Author sequence','The matrix changes to grey or green silica and clay.',13),
 ('Lahóca','Polymict breccia','Fault breccia','Author sequence','Thrusting is linked to stage 4. Diatreme timing spans alternatives.',14),
 ('Lahóca','Vug or vein quartz','Enargite','Direct coating','The quartz surface carries enargite. The relation orders this surface only.',17),
 ('Lahóca','Enargite I','Enargite II','Growth stages','Reflected light stages and infrared primary inclusion zones.',18),
 ('Lahóca','Enargite II','Enargite III','Growth stages','Common temperature intervals touch. The order comes from petrography.',18),
 ('Lahóca','High sulfidation ore','Possible weak low sulfidation event','Interpretation','Late banded veins with calcite are the clue. Illite and sphalerite-bearing veinlets share a zone on the north slope. Test a contact.',14),
 ('Parád South','Breccia dikes','Comb quartz veinlets','Direct crosscut','Some veinlets cut dikes. Other samples come from stockworks or openings. Do not pool them as one event.',26)]
 save('events',[dict(step=i,area=a,early=b,late=c,basis=q,limit=n,page=j+98,url=doc('zones',j))for i,(a,b,c,q,n,j)in enumerate(events,1)])
 # Empty endpoints are deliberately missing. No individual ice or Th pairs published here.
 obs=[
 ('Early quartz','210–350','240–310','','','Liquid-rich. Before enargite.',17),
 ('Enargite','130–240','','','','Primary inclusions in three zones, 10–20 vol% vapour. Full range pooled.',17),
 ('Enargite I','','190–230','','','First common interval.',18),
 ('Enargite II','','160–190','','','Second common interval.',18),
 ('Enargite III','','130–160','','','Third common interval.',18),
 ('Thrust quartz','','≈150','','','Quartz on the syn-mineralization thrust.',18),
 ('Hot end','','','≈300','≈1','System trend. No single host assigned.',19),
 ('Cool end','','','≈150','≈7–14','System trend. Do not assign this range to every late quartz and enargite.',19),
 ('Comb quartz','','210–300 / 160–200 / 110–150','','<5','Pooled limit across three common intervals. Primary and secondary inclusions described.',26),
 ('First assemblage','','','260 → 235','0.5–2.5','Host not isolated for the range. Stage estimate.',1),
 ('Main enargite','','','245 → 170','≈1 → 9.5','Host explicit. Reported cooling and salinity increase. No individual pairs.',1)]
 out=[]
 for i,(h,r,m,t,s,v,j) in enumerate(obs,1):
  k='takacs'if j==1 else 'zones'
  out.append(dict(id=i,report='Takács et al. · SEG 2014' if j==1 else 'Molnár et al. · 2008',area='Parád South'if j==26 else 'Lahóca',host_or_population=h,
    Th_C=r,common_Th_C=m,trend_or_stage_C=t,wt_pct_NaCl_eq=s,
    method='Inclusion study · conference abstract'if j==1 else 'Infrared · Linkam THM 600' if 2<=i<=5 else 'Conventional · Chaixmeca' if i in(1,6,9) else 'Combined trend',
    limit=v,locator='0393-000251 · abstract'if j==1 else 'p. '+str(j+98)+' · fig. '+('9' if j==26 else '6')+' & text',url=doc(k,j)))
 save('fluids',out)
 # Arithmetic sensitivity exercise only, treating 1 wt% equivalent as a literal salt mass fraction.
 save('balance',[dict(target=label,wt_pct=round(c,5),mass_loss_pct=round(loss,5),basis=reason,url=doc('zones',19))
  for label,c,loss,reason in [('Reported initial',1,0,'Hot end, approximate'),('33 percent example',100/67,33,'33 of 100 initial units removed, one unit conserved'),
    ('Paper illustration',1.67,100-100/1.67,'1.67 quoted, loss back-calculated'),('Cool low',7,100-100/7,'Lower endpoint'),('Cool high',14,100-100/14,'Upper endpoint')]])
def distances():
 import orphan
 a=[v for v in read('records')+read('gps')if v['site']]
 near=orphan.neighbours(a,pyproj.Geod(ellps='WGS84'))
 memo={};rows=[]
 for t in table('Overprint-records'):
  key=t['longitude'],t['latitude']
  if key not in memo:memo[key]=near(t)
  gap,sites,n25,n100,n500,n1,n5=memo[key]
  rows.append(dict(candidate=t['candidate'],code=t['code'],row=t['original_row'],name=t['name'],evidence=t['evidence'],
    distance_m=gap,ids=' '.join(v['site']for v in sites),within25=n25,within100=n100,within500=n500,within1000=n1,within5000=n5))
 save('nearest',rows)
def plans(plots):
 gps=read('gps')
 codes={k for v in gps for k in (v['nearest'],v['next'],v['plot']) if k}|{'600820','200480','200020'}
 out=[]
 for k in sorted(codes):
  g=grid(plots[k]);lines=[]
  for p in g.geoms:
   for r in (p.exterior,*p.interiors):
    lines.append([[round(x,1),round(y,1)]for x,y in r.coords])
  out.append(dict(plot=k,rings=json.dumps(lines,separators=(',',':'))))
 save('plans',out)
 save('stops',[dict(row=v['row'],east=round(pt.x,1),north=round(pt.y,1)) for v in gps for pt in [grid(sh.Point(float(v['longitude']),float(v['latitude'])))]] )
def sources_table():
 sources=[];u=urls()
 for k in sorted(set(main+[v+'.html'for v in pages]+
    'graz.pdf walter.pdf myz.pdf cola.pdf sz.pdf rom.pdf tak.pdf tk22.html du.html zones.pdf takacs.pdf paper.json us.html inv.html i246.html f246.html count.html council.html icouncil.html'.split())):
  b=(d/k).read_bytes()
  assert b and (not k.endswith('.pdf')or b.startswith(b'%PDF'))
  sources.append(dict(file='matra93/'+k,url=u[k],bytes=len(b),sha256=sha(b)))
 save('sources',sources)
def archival(original):
 u=urls()
 # Only catalogue descriptions. No inspection of personnel files.
 if original:
  def rows(k):
   doc=html.fromstring((d/(k+'.html')).read_text('utf8'))
   return [' '.join(t.text_content().split())for t in doc.xpath('//tr[td]')]
  assert len(rows('i246'))==sum('по личному составу'in t for t in rows('i246'))==21
  assert len(rows('icouncil'))==1 and '1949-1965'in rows('icouncil')[0]
  assert 'Технические проекты, отчеты.'in rows('inv')[1] and '1929-1961'in rows('inv')[1]
  assert (d/'count.html').read_text('utf8').strip()=='Единиц хранения(0)'
  assert u['count.html'].split('?')[1]==u['us.html'].split('?')[1]
 a=[('ГАЗК','Р-1908','2','1929–1961','Sherlovogorsk combine','Technical projects and reports','Public item counter returned 0. Request a finding aid or a plan with numbered pits.','inv','count'),
    ('ГАЗК','Р-2348','1','1949–1965','Bukuka council','Council minutes, budgets and plans','Potential local context only. No numbered pit or 2019 sample key identified.','council','icouncil'),
    ('ГАДЛС','Р-254','21 inventories','1935–1997','Sherlovogorsk enterprise','Personnel catalogue','All 21 headings concern personnel. Exclude from map and sample work.','f246','i246')]
 save('archive',[dict(archive=r,fond=f,inventory=i,period=y,subject=t,scope=s,decision=n,url=u[k+'.html'],check=u[j+'.html'])for r,f,i,y,t,s,n,k,j in a])
def borders(plots):
 import pyogrio,yearbook
 meta,_,wkb,columns=pyogrio.raw.read('/vsizip/'+Path(yearbook.units).resolve().as_posix(),columns=['ISO_A2_EH'])
 hu,=[sh.from_wkb(g)for g,k in zip(wkb,columns[0])if k=='HU']
 out=[]
 for t in table('point-review'):
  if not t['id'].startswith('HUP-'):continue
  k=t['id'][4:]
  p=sh.Point(float(t['longitude']),float(t['latitude']))
  assert plots[k].contains(p)and not hu.contains(p)
  clip=grid(plots[k].intersection(hu)).area
  out.append(dict(site=t['id'],name=t['name'],other=t['point_code'],units=t['units'],to_HU_m=round(grid(p).distance(grid(hu)),1),
    plot_inside_map_pct=round(100*clip/grid(plots[k]).area,3),source=yearbook.units))
 save('borders',out)
def build(original=False):
 import orphan
 if original:
  plots=survey();stops(plots);plans(plots);borders(plots);sources_table();distances()
 crosswalk();contexts();recsk();documents(original);archival(original);orphan.tests(read,save)
 print('nearest',min(float(t['nearest_m'])for t in read('windows')),len(read('plans')),len(read('sources')))
 counts=dict(borders=10,records=754,screen=1098,terms=99,gps=13,links=49,sources=33,archive=3,nearest=2851,pairs=159,windows=54,
    plans=20,stops=13,koralpe=15,modes=4,events=8,fluids=11,balance=5)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 assert min(float(t['nearest_m'])for t in read('windows'))==90030.144
 assert sum(bool(t['site'])for t in read('records'))==723
 assert sum(len(t['entries'].split())for t in read('links'))==58
 assert {t['facility']:t['other_titles']for t in read('links')if t['other_titles']}=={'HUN0052':'200480'}
 gps=read('gps')
 assert sum(bool(t['inside'])for t in gps)==6 and gps[2]['nearest']=='602960'and gps[2]['plot']=='602910'
 assert [v['mass_loss_pct']for v in read('balance')][-2:]==['85.71429','92.85714']
 payload={}
 for k in counts:
  if k in ('screen','terms','nearest','pairs','sources'):continue
  a=read(k);fields=list(a[0])
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['urls']={Path(t['file']).name:t['url']for t in read('sources')}
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-Matra.json',b)
 print('Mátra',len(b),'bytes',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-Matra*')if p.suffix in ('.csv','.json')}==manifest['matra_audits']
 from study_pack import verify_register
 verify_register(root,'Matra')
 items=[t for t in read('records')+read('gps')if t['site']]
 assert {k for k in rows if k.startswith(('HUP-','HUG-'))}=={t['site']for t in items}
 for t in items:
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Hungary']==r[2:4],(t['site'],r[2:4])
  assert [t['primary'],t['secondary']]==r[4:6] if 'primary'in t else [t['material'],'']==r[4:6]
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

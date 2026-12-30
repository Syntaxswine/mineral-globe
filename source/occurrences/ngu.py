"""NGU inventory replay. © NGU and Kartverket, NLOD. Translated and screened.
A resource point is not automatically a working. Keep physical file positions,
source activity codes, alternative coordinates and all unplotted rows.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,json,sys,re,math
from yukon import table,blob,sha
root=Path('../..')
d=Path('alpi91')
def read(name):return table('NGU-'+name)
def save(name,rows):
 buf=io.StringIO(newline='')
 out=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
 out.writeheader();out.writerows(rows)
 blob(root/('Vugg-NGU-'+name+'.csv'),buf.getvalue().encode('utf-8-sig'))
def get(k):return json.loads((d/(k+'.json')).read_bytes())
def urls():
 if (d/'urls.json').exists():return get('urls')
 return {Path(t['file']).name:t['url']for t in read('sources')}
def clean(s):return ' '.join(str(s).split()) if s!=None else ''
def num(v):return '' if v is None or str(v)=='nan'else str(int(v))
gp='a26e57bc-15bd-46db-8504-6c6ed1e7c501'
mr='5a887d78-07ef-44c6-8941-cb8017c6328c'
facts='https://geo.ngu.no/api/faktaark/mineralressurser2/visImiNasOreOmr.php?objid='
base='https://kartkatalog.geonorge.no/metadata/grus-og-pukk/'+gp
mainfiles='gp.json mr.json gp.xml mr.xml gps.zip gpg.zip mrs.zip mrg.zip f4662.html f8478.html'.split()
mat=dict(s.split('|')for s in """** Feil **|Unreliable subtype
Amfibolitt|Amphibolite
Andre|Other
Anortositt|Anorthosite
Antimon|Antimony
Apatitt|Apatite
Arkose|Arkose
Arsen|Arsenic
Asbest|Asbestos
Barytt|Barite
Basalt|Basalt
Beryll|Beryl
Beryllium|Beryllium
Bly|Lead
Breelvavsetning|Glaciofluvial deposit
Breksje|Breccia
Brucitt|Brucite
Båndgneis|Banded gneiss
Charnockitt|Charnockite
Dacitt|Dacite
Diabas|Diabase
Dioritt|Diorite
Dolomitt|Dolomite
Eklogitt|Eclogite
Elve-/bekkavset.,uspesifi|Stream deposit
Feltspat (uspes.)|Feldspar
Fenakitt|Phenakite
Flere bergartstyper|Multiple rock types
Flogopitt|Phlogopite
Flusspat|Fluorite
Fyllitt|Phyllite
Fyllittskifer|Phyllite slate
Gabbro|Gabbro
Gabbronoritt|Gabbronorite
Glimmergneis|Mica gneiss
Glimmerskifer|Mica schist
Gneis|Gneiss
Gneisgranitt|Gneissic granite
Grafitt|Graphite
Granat|Garnet
Granatglimmerskifer|Garnet mica schist
Granitt|Granite
Granodioritt|Granodiorite
Graphite omformet|Reworked graphite
Grus med andre løsmasser|Gravel with other sediment
Grus og andre løsmasser|Gravel and other sediment
Gråvakke|Greywacke
Grønnskifer|Greenschist
Grønnstein|Greenstone
Gull|Gold
Hornfels|Hornfels
Hydrotermal kvarts|Hydrothermal quartz
Hyperitt|Hyperite
Jaspis|Jasper
Jern|Iron
Jern-titan|Iron and titanium
K-feltspat|Potassium feldspar
Kalk|Calcareous material
Kalkskifer|Calcareous schist
Kalkstein|Limestone
Kaolin|Kaolin
Karbonat (uspes.)|Carbonate
Kiselgur|Diatomite
Kleberstein|Soapstone
Kobber|Copper
Kobolt|Cobalt
Konglomerat|Conglomerate
Krom|Chromium
Kvarts (uspes.)|Quartz
Kvartsdioritt|Quartz diorite
Kvartsitt|Quartzite
Kvartsittskifer|Flaggy quartzite
Kvartssand|Quartz sand
Kyanitt|Kyanite
Larvikitt|Larvikite
Leirskifer|Shale
Litium|Lithium
Magnesitt|Magnesite
Mangan|Manganese
Mangeritt|Mangerite
Marin strandavset.,tykt d|Marine beach deposit
Marmor|Marble
Migmatitt|Migmatite
Molybden|Molybdenum
Monsonitt|Monzonite
Monzodioritt|Monzodiorite
Monzonitt|Monzonite
Morenemateriale,uspesifis|Till
Muskovitt (uspes.)|Muscovite
Muskovittskifer|Muscovite schist
Mylonitt|Mylonite
Nefelinsyenitt|Nepheline syenite
Nikkel|Nickel
Niob|Niobium
Noritt|Norite
Olivin|Olivine
PGE-elementer|Platinum group elements
Pegmatitt|Pegmatite
Pegmatittisk feltspat|Pegmatitic feldspar
Pegmatittisk kvarts|Pegmatitic quartz
Pegmatittisk muskovitt|Pegmatitic muscovite
Porfyr|Porphyry
REE-metaller|Rare earth elements
Rombeporfyr|Rhomb porphyry
Ryolitt|Rhyolite
Sand og grus|Sand and gravel
Sandstein|Sandstone
Scandium|Scandium
Serpentin|Serpentine
Serpentinitt|Serpentinite
Sink|Zinc
Skifer|Slate or schist
Skred, forvitring|Slope or weathering debris
Sparagmitt|Sparagmite
Sulfider|Sulfides
Svartskifer|Black shale
Syenitt|Syenite
Sølv|Silver
Talk|Talc
Talk (Kleberstein)|Talc (soapstone)
Thorium|Thorium
Thulitt|Thulite
Tinn|Tin
Titan|Titanium
Tonalitt|Tonalite
Trondhjemitt|Trondhjemite
Tuff|Tuff
Ultramafitt (uspes.)|Ultramafic rock
Uran|Uranium
Uspesifisert|Unspecified
Vismut|Bismuth
Wolfram|Tungsten
Wollastonitt|Wollastonite
Zirkon|Zircon
Øyegneis|Augen gneiss""".splitlines())
activity={'1':'Prospecting','2':'Trenching','4':'Trial working','5':'Mining recorded','41':'Quarry recorded','61':'Gravel pit recorded','62':'Levelled or repurposed site','':'Activity unreported'}
withheld={
 '1180110100':'Survey describes extraction across the Swedish border and no evidence on the Norwegian side',
 '10320040500':'New extraction proposed','4320280200':'Stripped site, extraction had yet to start',
 '11300070100':'No extraction reported, future use ruled out','16360250100':'Road cut sample and no extraction reported',
 '5200070100':'Housing plan only in description','5280140100':'No extraction at the 2000 update, prior history unclear',
 '9295040100':'Material subtype flagged as erroneous',
 '10175060100':'Pit position explicitly uncertain','181':'Possible kilometre northing error',
 '37834':'Location explicitly uncertain','37840':'Uncertain coordinate','37841':'Unverified location',
 '9433':'Unconfirmed quarry in imagery','7504':'No working trace found in the 1993 visit',
 '7855':'Site unlocated on 2023 visit','6099':'Unlocated occurrence','6531':'Reported mine not identified on visit','9076':'Not found on follow-up',
 **{k:'Pit could not be relocated on follow-up'for k in '12350030100 15160060100 15200010100 15250030100 15250140100'.split()}}
pattern=re.compile(r"(?:ikke\s+(?:er |satt i |kommet i |startet |foretatt |utført |tatt |åpnet |funnet |registrert |påbegynt |foregått |noe |mulig |lenger |drift |vært ){0,3}(?:uttak|massetak|produksjon|tatt ut|påbegynt|gjenfunnet|uttaksvirk|åpnet)|ingen\s+(?:synlig |spor (?:til|etter|av) |tegn (?:på|til) )?(?:uttak|massetak|gruve|utvinning)|ikke\s+(?:etablert|startet|kommet i gang)|planlagt|aldri|ikke sikkert|ikke påvist|planlegges|påtenkt|ikke lokalisert|ikke stedfestet|feilplassert|feilregistr|feil koordinat|usikker (?:plassering|lokaliser|stedfesting)|ikke funnet|ingen spor|trolig feil|ikke befart|ikke verifisert|ikke registrert)",re.I)

def feed(k):
 from lxml import etree
 feed=etree.fromstring((d/(k+'.xml')).read_bytes())
 return [(x.findtext('{*}title'),x.find('{*}link').get('href'))for x in feed.findall('{*}entry')]

import zipfile
def zipfile91(k):return zipfile.ZipFile(d/(k+'.zip'))
def gis(k,kind=None):
 f='/vsizip/'+(d/(k+'.zip')).absolute().as_posix()+'/'
 if k.endswith('g'):return f+next(t for t in zipfile91(k).namelist() if '.gdb/' in t).split('.gdb')[0]+'.gdb'
 return f+next(u for u in zipfile91(k).namelist()if u.endswith(kind+'.shp'))
def gd(k,layer,limit=0):
 import pyogrio
 geo=k.endswith('g')
 name=next((t for t,typ in pyogrio.list_layers(gis(k)) if t==layer),None)if geo else None
 f=gis(k)if geo else gis(k,layer+('_20261228'if k=='gps'else '_20260330'))
 return pyogrio.raw.read(f,encoding=None if geo else 'latin1',layer=name,max_features=limit,return_fids=True)

def obj(id):
 from lxml import html
 t=html.fromstring((d/('f'+str(id)+'.html')).read_bytes().decode('utf8','replace'))
 for e in t.xpath('//script|//style'):e.drop_tree()
 return ' '.join(t.text_content().split())

def coords(i):
 # Some text farther down the sheet mixes encodings. Read only labelled
 # coordinates and fail on anything other than the seven decimal fields.
 s=obj(i)
 x,y=re.search(r'Grader øst (\d+\.\d{7}) Grader nord (\d+\.\d{7})',s).groups()
 return float(x),float(y)
def pairs():
 import pyproj,pyogrio,shapely as sh
 tr=pyproj.Transformer.from_crs(4258,25833,always_xy=True)
 for family in ('gp','mr'):
  for layer,typ in pyogrio.list_layers(gis(family+'g')):
   if typ!='Point' or (family=='gp'and not layer.endswith('Uttak')):continue
   geo,fid,b,cols=gd(family+'g',layer)
   m,sid,bs,cs=gd(family+'s',layer)
   assert geo['crs']=='EPSG:4258' and m['crs']=='EPSG:25833'
   points=sh.get_coordinates(sh.from_wkb(b));xy=sh.get_coordinates(sh.from_wkb(bs))
   assert len(fid)==len(points)==len(sid)==len(xy)
   east,north=tr.transform(points[:,0],points[:,1])
   spec=family=='mr'
   key='lokalid'if spec else 'identRastoffObj'
   other='LOKALID'if spec else 'FOREKOM_ID'
   r2=[dict(zip(m['fields'],v))for v in zip(*cs)]
   by=defaultdict(list)
   for j,r in enumerate(r2):by[num(r[other])].append(j)
   seen=set()
   for i,v in enumerate(zip(*cols)):
    r=dict(zip(geo['fields'],v));oid=num(r[key])
    candidates=[(j,math.dist((east[i],north[i]),xy[j]))for j in by[oid]]
    (j,diff),=[p for p in candidates if p[1]<.04]
    assert j not in seen
    seen.add(j)
    q=r2[j];act=num(r['typeRastoffVirksomhet'])
    assert act==num(q['VIRKSOMHET'])
    assert num(r['forekomstNummer'])==num(q['R_FNR'])
    assert num(r['identRastoffobj'if spec else 'identRastoffObj'])==num(q['FOREKOM_ID'])
    # The DBF memo may end mid-character. Match complete source labels
    # separately and use the geodatabase to screen and fingerprint notes.
    name=clean(r['navnRastoffobj']);raw=clean(r['ressursUndertype'if spec else 'materialUndertype'])
    def check(k,value):
     if oid=='5545'and k=='FOREKNAVN':
      assert q[k]==value=='VR\x8f'
      return
     text=(q[k]or'').encode('latin1').decode('cp1252'if spec else'utf8')
     wanted=value.encode('cp1252','replace').decode('cp1252')if spec else value
     assert clean(text)==wanted,(layer,i,clean(text),wanted)
    check('FOREKNAVN',name)
    check('RESSUNTYPE'if spec else 'MATRUNTYPE',raw)
    if oid=='5545':name=r'VR\x8f'
    yield family,layer,int(fid[i]),int(sid[j]),r,oid,act,name,raw,points[i],xy[j],diff
   assert len(seen)==len(r2)
def ingest():
 import fjord,pyogrio,shapely as sh,pyproj
 from pyproj import Geod
 for k in ('gp','mr'):
  for fmt,keyword,ext in [('SHAPE','UTM Sone 33','s'),('GEODATABASE_FILE','Geografiske','g')]:
   link,=[u for title,u in feed(k)if 'Landsdekkende'in title and title.endswith(fmt)and keyword in title]
   assert link==urls()[k+ext+'.zip']
 db='/vsizip/'+(fjord.D/'nmunicipal.zip').resolve().as_posix()+'/Basisdata_0000_Norge_25833_Kommuner_FGDB.gdb'
 m,_,wkb,v=pyogrio.raw.read(db,layer='kommune')
 assert m['crs']=='EPSG:25833'and len(wkb)==357
 grid=sh.STRtree(sh.from_wkb(wkb))
 areas=dict(zip(m['fields'],v))
 geod=Geod(ellps='GRS80')
 out=[];flags=[];dups=[];allterms=Counter()
 for family,layer,fid,sid,t,oid,act,name,raw,p,q,diff in pairs():
  spec=family=='mr';lon,lat=p
  key=('M'if spec else 'G')+oid
  k=key+'-'+str(fid)
  idx=grid.query(sh.Point(*q),predicate='within')
  area=str(areas['kommunenavn'][idx[0]])if len(idx)==1 else ''
  unit=str(areas['kommunenummer'][idx[0]])if len(idx)==1 else ''
  kind=clean(t.get('ressursType_tekst')if spec else t.get('materialType_navn'))
  if raw:allterms[raw]+=1
  material=mat[raw]if raw else ''
  if not material and not spec:material='Crushed rock'if layer=='PukkUttak'else 'Sand and gravel'
  if not material and spec:material={'Karbonatmineraler':'Carbonate minerals','Kleberstein og serpentinitt':'Soapstone and serpentinite group','Annen naturstein':'Natural stone'}.get(kind,'')
  reason=''if act in ('41','5','4','61','62')else activity[act]
  note=clean(t['geolBeskrivelse'])
  if not reason:
   assert area and material and name
   reason=withheld.get(oid,'')
  if oid in ('4662','8478'):
   x,y=coords(oid)
   gap=geod.inv(lon,lat,x,y)[2]
   assert 'Navn: '+name in obj(oid)
   if gap>.04:reason='Alternative coordinate disagrees with current NGU sheet'
   nx,ny=(9.65926,59.03460)if oid=='8478'else(None,None)
   if nx:assert '59.03460'in note and '9.65926'in note
   dups.append(dict(key=k,oid=oid,name=name,lon=round(lon,9),lat=round(lat,9),sheet_lon=x,sheet_lat=y,sheet_m=round(gap,4),
      note_lon=nx,note_lat=ny,note_m=round(geod.inv(lon,lat,nx,ny)[2],3)if nx else '',selected=int(not reason),sheet=urls()['f'+oid+'.html']))
  site='' if reason else ('NGM-'if spec else 'NGP-')+oid
  proposal=site
  if site in ('NGP-18560010100','NGP-18560030100','NGP-18560020100','NGP-18560020200'):
   # Preserve entries passed to the common country screen and its four rejections.
   assert unit=='1856'
   site='';reason='Røst. Outside the global 0.5 degree country screen. Local municipality matches. Review island and site names.'
  hit=pattern.search(note)
  if act in ('41','5','4','61','62')and (hit or reason):
   flags.append(dict(key=k,site=site,name=name,activity=act,hit=hit.group()if hit else '',reason=reason,note_sha256=sha(note.encode())))
  out.append(dict(key=k,site=site,proposal=proposal,oid=oid,layer=layer,gdb_fid=fid,shp_fid=sid,extracted=str(t['datauttaksdato'])[:10],deposit=num(t['forekomstNummer']),
    source_id=num(t['identRastoffobj'if spec else 'identRastoffObj']),local_number=num(t.get('lokalNummer')),name=name,class_label=kind,raw=raw,
    material=material,activity=act,status=activity[act],verified=clean(t['stedfestingVerifisert']),method=num(t['målemetode']),accuracy=num(t.get('nøyaktighet')),
    assays=num(t['antallAnalyser']),historical=clean(t.get('historiskViktig')),updated=str(t.get('oppdateringsdato',''))[:10].replace('NaT',''),
    longitude=round(lon,9),latitude=round(lat,9),east=q[0],north=q[1],residual_mm=round(diff*1000,4),municipality=area,code=unit,reason=reason,
    legacy_url=clean(t.get('faktaark_url')if spec else t.get('geolBeskrivelseURL')),note_length=len(note),note_sha256=sha(note.encode())))
 print('Rows',len(out),len(flags),Counter(t['site'][:3]for t in out),Counter(t['activity']for t in out if t['site']),max(t['residual_mm']for t in out))
 print('materials',len(allterms),'duplicates',[(r['key'],r['sheet_m'],r['selected'])for r in dups])
 assert len({t['site']for t in out if t['site']})==sum(bool(t['site'])for t in out)
 assert len(dups)==4 and sum(t['selected']for t in dups)==2
 assert all(t['reason']for t in out if t['oid']in withheld)
 save('records',out);save('screen',flags);save('positions',dups)
 save('terms',[dict(raw=r,label=mat[r],count=allterms[r])for r in sorted(allterms)])
def register(put,links):
 u=urls()
 links.update({'alpi91/'+name:u[name]for name in mainfiles})
 for t in read('records'):
  k=t['proposal']
  if not k:continue
  spec=k.startswith('NGM')
  f='mrg'if spec else 'gpg'
  site_url=facts+t['oid']if spec else base
  note='NGU activity class. Resource association only. No current production inference. Location and status can be historical.'
  if t['activity']=='4':note='Trial work only. Commercial extraction remains unconfirmed.'
  if t['activity']=='62':note='The survey labels the former pit levelled or repurposed.'
  put(k,k[:3],float(t['longitude']),float(t['latitude']),'Norway',t['municipality'],t['name'],t['status'],t['material'],'',t['layer'],site_url,t['raw']or t['class_label'],
      position=note,file='alpi91/'+f+'.zip',locator='NGU · '+t['layer']+' · FID '+t['gdb_fid']+' · '+t['oid'])

def maptests():
 import pyproj,numpy as np,shapely as sh
 from orphan import neighbours
 g=pyproj.Geod(ellps='WGS84')
 a=[r for r in read('records')if r['site']]
 near=neighbours(a,g)
 memo={};rows=[]
 for r in table('Overprint-records'):
  k=r['longitude'],r['latitude']
  if k not in memo:memo[k]=near(r)
  dist,nn,n25,n100,n500,n1000,n5000=memo[k]
  rows.append(dict(candidate=r['candidate'],code=r['code'],row=r['original_row'],name=r['name'],evidence=r['evidence'],
    distance_m=dist,ids=' '.join(t['site']for t in nn),within25=n25,within100=n100,within500=n500,within1000=n1000,within5000=n5000))
 save('nearest',rows)
 permits=[t for t in table('Fjord-permits')if t['relation']!='no polygon']
 polygons=sh.from_wkt([t['wkt']for t in permits])
 assert sh.is_valid(polygons).all()
 grid=sh.STRtree(polygons)
 dmf=[v for v in table('Fjord-workings')if v['site']]
 # Geodesic search for the 500 m screen. A conservative 2 km UTM
 # search box retains possible hits before the final WGS84 test.
 tr=pyproj.Transformer.from_crs(4326,25833,always_xy=True)
 east,north=tr.transform([float(t['lon'])for t in dmf],[float(t['lat'])for t in dmf])
 work=sh.STRtree(sh.points(east,north))
 ii,jj=work.query(sh.points([(float(t['east']),float(t['north']))for t in a]),predicate='dwithin',distance=2000)
 duos=defaultdict(list)
 for i,j in zip(ii,jj):
  t=a[i];r=dmf[j]
  gap=g.inv(float(t['longitude']),float(t['latitude']),float(r['lon']),float(r['lat']))[2]
  if gap<=500:duos[i].append((round(gap,3),r['site'],r['name']))
 out=[]
 for i,r in enumerate(a):
  pt=sh.Point(float(r['longitude']),float(r['latitude']))
  hits=[permits[j]for j in sorted(grid.query(pt,predicate='within'))]
  ids=sorted(set(t['site']for t in hits if t['site']))
  close=sorted(duos[i])
  name=sorted({k for m,k,n in close if n.strip().casefold()==r['name'].strip().casefold()})
  both=sorted({k for m,k,n in close if k in ids})
  out.append(dict(site=r['site'],permits=' '.join(t['id']for t in hits),dmf=' '.join(ids),within500=len(close),
       distances=' '.join(f'{k}={m}'for m,k,n in close),both=' '.join(both),same_name=' '.join(name)))
 print('Within permits',sum(bool(t['permits'])for t in out),'near',sum(bool(t['within500']) for t in out),
    'same name',sum(bool(t['same_name']) for t in out),'both',sum(bool(t['both']) for t in out))
 save('cross',out)
 # Field locality names repeated across five entries. No trial or
 # production status in the individual sheets. Preserve the ambiguity.
 local=[t for t in read('records')if t['name']=='Frikstad'and t['municipality']=='Iveland']
 print('Frikstad',[(t['key'],t['activity'])for t in local])
 compare=[]
 for t in local:
  oid=t['oid'];s=obj(oid)
  assert 'Aktivitet Driftsmetode'in s and 'Pegmatitt feltspat'in s and 'Operasjoner Ikke registrert'in s
  assert g.inv(float(t['longitude']),float(t['latitude']),*coords(oid))[2]<.04
  for v in table('Overprint-records'):
   if v['candidate']!='L01'or 'Frikstad'not in v['name']:continue
   dist=g.inv(float(t['longitude']),float(t['latitude']),float(v['longitude']),float(v['latitude']))[2]
   compare.append(dict(oid=oid,key=t['key'],med=v['code'],row=v['original_row'],name=v['name'],distance_m=round(dist,3),
     zircon=v['evidence'],source=facts+oid))
 save('frikstad',sorted(compare,key=lambda t:t['distance_m']))
def patterns():
 import orphan
 orphan.tests(read,save)
 for r in read('pairs'):
  if max(float(r['listed_m']),float(r['unlisted_m']))<=1000:print(r['candidate'],r['row'],r['listed_ids'],r['unlisted_ids'])

ids='40277 8127 8109 8110 37218 8101 8121 40596 12384 37385 5373 8115 37201 37206 8085 23401 7855 8427 4662 8478 8138 8139 8140 8141 8142 37199 8134 8118 40776 40280'.split()
def sheets():
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 seen={};out=[]
 for t in read('records'):
  oid=t['oid']
  if oid not in ids or (oid in ('4662','8478')and not t['site']):continue
  x,y=coords(oid)
  assert oid not in seen
  gap=g.inv(float(t['longitude']),float(t['latitude']),x,y)[2]
  assert gap<.04,(oid,gap)
  seen[oid]=t
  out.append(dict(oid=oid,key=t['key'],site=t['site'],name=t['name'],lon=x,lat=y,gap_m=round(gap,4),activity=t['status'],material=t['material'],source=facts+oid))
 assert set(seen)==set(ids)
 assert '40281 Gilderdalen 2'in obj('40280')and 'Gruvedrift'in obj('40281')
 assert '37386 Storvatnet VNR-101'in obj('37385')and '2012 - 2012 Kjerneboring'in obj('37385')and 'diamond drill hole Storvatnet VNR-101'in obj('37386')
 assert 'Rutil Malmmineral'in obj('12384')and 'beryll'in obj('40277').lower()
 save('sheets',out)
 hole=coords('37386')
 save('drill',[dict(parent=37385,child=37386,name='Storvatnet VNR-101',lon=hole[0],lat=hole[1],parent_m=round(g.inv(*coords('37385'),*hole)[2],3),
   source=urls()['f37386.html'],locator='NGU 37385 Lokaliteter and 37386 Beskrivelser. Paulsen Figs. 4–5, pp. 8–9',
   limit='Prospect only. Likely project match. No allocation of Table 2 groups to a drill hole.')])
 records={t['site']:t for t in read('records')if t['site']}
 med={(t['candidate'],t['original_row']):t for t in table('Overprint-records')}
 tests={
  '28':(('37218','Storemyrgruva is consistent with feldspar. The quarry number remains unlinked.'),
        ('8121','Kjetevatnet is a nickel trial working. The Mølland feldspar sheet lacks an activity code.')),
  '29':(('40277','Similar spelling, feldspar and a beryl report support a lead. No crosswalk to the quarry number.'),
        ('8101','Ivedal is a closer feldspar lead than the aggregate working. No activity code.')),
  '68':(('8109','The shared pit is gravel. This is one of several Æretveit field records, with no working code.'),
        ('8109','Sharing a feldspar locality does not link the two quarry faces or date monazite.')),
  '95':(('40280','The parent record serves several possible cuts. No automatic assignment to Frøyså 3.'),
        ('40280','The child locality is closer than its parent here. The name Gilderdalen 2 does not establish a quarry number.')),
  '88':(('40596','Feldspar pegmatite. Compare the host rock before interpreting the mica contrast.'),
        ('12384','Rutile in albitite. Similar name, different target and host. A later mica front is unproven.'))}
 out=[]
 for p in read('pairs'):
  if p['row']not in tests:continue
  for side,(oid,why)in zip(('listed','unlisted'),tests[p['row']]):
   v=med[p['candidate'],p[side+'_row']]
   assert v['code']==p[side]and v['evidence']==side
   m=records[p[side+'_ids']];t=seen[oid]
   def gap(r):return round(g.inv(*[float(a[b])for a in (v,r)for b in ('longitude','latitude')])[2],3)
   assert gap(m)==float(p[side+'_m'])
   out.append(dict(row=p['row'],candidate=p['candidate'],trial=p['trial'],code=v['code'],side=side,name=v['name'],site=m['site'],nearest=m['name'],material=m['material'],distance_m=gap(m),
      check=oid,field=t['name'],field_m=gap(t),status=t['status'],note=why,source=facts+oid))
 save('controls',out)
def pages(k):
 import subprocess
 return subprocess.check_output(['pdftotext','-layout',str(d/(k+'.pdf')),'-']).decode('utf8').split('\f')
ions='NH4 K Na Li Ca Mg Co Ni Zn Pb Cu Cl F NO3 HCO3 SO4 Acetate Propionate'.split()
gases='H2O N2_plus CH4 CO2 COS C2H4 C2H6_plus C3H6 H2O_yield'.split()
def leach():
 import hashlib
 bit=get('gbit')['_embedded']['bitstreams'][0]
 assert hashlib.md5((d/'got.pdf').read_bytes()).hexdigest()==bit['checkSum']['value']=='db85a1c2cf320f2d1156234c0edd639a'
 p=pages('got');q={};out=[]
 for pg,tab,fields,method in [(11,5,ions,'Crush leach, capillary ion analysis'),(13,6,gases,'Bulk extraction, gas chromatography')]:
  for line in p[pg].splitlines():
   if not line.startswith('Qz'):continue
   sample,*cells=line.split()
   assert len(fields)==len(cells)
   for i,(key,v)in enumerate(zip(fields,cells),1):
    unit='mol%'if tab==5 or i<=4 else 'molar ppm'if i<9 else 'µmol H2O/g quartz'
    code={'nd':'below detection','—':'dash, unspecified'}.get(v,'number')
    if code=='number':assert float(v)>=0
    r=q.setdefault(sample,{})
    assert key not in r
    r[key]=v
    out.append(dict(sample=sample,analyte=key,printed=v,unit=unit,status=code,method=method,limit={'N2_plus':'Maximum, possibly CO, Ar and O2','C2H6_plus':'Maximum, may include C2H2'}.get(key,''),
       table=tab,page=3741+pg,column=i,locator='Qz row, analyte columns from 1 after sample',file='alpi91/got.pdf',doi='10.1016/j.gca.2004.01.003'))
 save('cells',out)
 save('quartz',[dict(sample=s,**v)for s,v in q.items()])
def ratios():
 areas={1:'Frikstad',2:'Skavdalen',3:'Brattekleiv',4:'Våanne',5:'Steli near Dalane',6:'Li',7:'Drag',9:'Hittero, Hitra',15:'Rubicon Mine'}
 out=[]
 for r in read('quartz'):
  s=r['sample'];i=int(s[2:-1])
  assert list(r)==['sample',*ions,*gases]
  total=sum(float(r[k])for k in ions if r[k]not in ('—','nd'))
  def ratio(k,l):
   return round(float(r[k])/float(r[l]),5)if all(r[n]not in ('—','nd')for n in (k,l))and float(r[l])else ''
  out.append(dict(sample=s,area=areas[i],country='Namibia'if i==15 else 'Norway',host={'a':'Quartz','b':'Smoky quartz','c':'Rose quartz'}[s[-1]],
     printed_ions_sum=round(total,2),K_Na=ratio('K','Na'),F_Cl=ratio('F','Cl'),NH4_K=ratio('NH4','K'),
     context='Table 1, p. 3742, grouped locality. Tables 5–6, pp. 3752, 3754. Bulk extracts. No assignment to an inclusion generation.'))
 assert [v['sample']for v in out if v['NH4_K']!=''and v['NH4_K']<1]==['Qz15b']
 save('ratios',out)

# Paulsen et al. Table 2 is an image. Transcribed in reading order.
# Colon separates the endpoints. Keep printed stars, case and decimals.
vanna="""SPH QS 1 P -46.9:-38.1 -43±3.2 90:98 95±3 164:197 179±15.0 32.8:34.2 33.5±0.5 0.27:0.34 0.29±0.03 4
SPH QS 1 P -52* - 96:104 100±3 190:218 200±10.2 34.9:35.2 35.1±0.1 0.25:0.26 0.26±0.01 4
SPH QS 2a P -53.6:-36.2 -42.8±5.6 - - 155:186 164±11.0 27.3:31.4 29.3±1.4 0.06* - 7
QTZ QS 1 P -52.3:-39.9 -44.2±4.1 86:135 106±15 97:199 177±32.3 32.9:36.3 34.2±1.0 0.29:0.36 0.31±0.02 9
QTZ QS 1 P -52* - 70:137 120±19 70:198 171±38.9 34.1:36.4 35.8±0.7 0.21:0.32 0.29±0.03 15
QTZ QS 2b P -52.0:-30.0 -46.7±5.9 - - 125:205 155±29.5 25.0:31.4 30.2±1.7 0.06* - 10
QTZ QS 3 PS -48.2:-40.3 -45.9±2.6 - - 19:36 22±6.5 28.6:30.6 30.0±0.7 0.06* - 6
QTZ QCP 1 P -43.5:-37.5 -41.9±2.5 87:117 96±13 146:167 161±8.8 32.6:34.4 33.1±0.8 0.29:0.34 0.33±0.02 3
QTZ QCP 1 P -52* - 115:151 121±10 128:239 170±30.3 35.6:36.9 35.8±0.4 0.28:0.34 0.29±0.02 15
QTZ QCP 2b P -54.4:-23.9 -44.9±6.0 - - 35:218 127±41.6 22.5:31.4 29.8±1.7 0.06* - 51
QTZ QCP 2b P DNF** - - - 156:220 179±20.5 - - - - 15
CAL CA 1 P -47.5:-43 -45.3±2.3 75:130 103±28 146:175 161±14.4 33.0:35.5 24.1±1.3 0.27:0.33 0.30±0.03 2
CAL CA 2a P -19.8:-18.3 -19.7±0.7 - - 94:126 116±13.4 19.8:20.6 20.5±0.4 0.06* 0.06±0.00 3
CAL CA 2a p -50.3:-23.5 -44.8±8.3 - - 146:189 161±11.7 22.3:31.0 29.8±2.6 0.06* - 14"""
def groups():
 keys='host vein type origin ice ice_med halite halite_med Th Th_med salt salt_med ratio ratio_med n'.split()
 out=[];checks=[];bad=[]
 for i,line in enumerate(vanna.splitlines(),1):
  assert len(line.split())==len(keys)
  t=dict(zip(keys,line.split()))
  for k in keys[4:-1:2]:
   a=t[k];b=t[k+'_med']
   if ':'not in a:continue
   lo,hi=map(float,a.split(':'));mid,sd=map(float,b.split('±'))
   assert lo<=hi and sd>=0
   ok=lo<=mid<=hi
   if not ok:bad.append((i,k))
   checks.append(dict(row=i,field=k,lower=lo,upper=hi,median=mid,sd=sd,in_bounds=int(ok),n=t['n']))
  out.append(dict(row=i,**t,note={7:'PS called secondary in caption and pseudosecondary in text. One symbol appears above Th range.',11:'No freezing. Salinity unreported.',12:'Median outside range. Do not use it as a fluid estimate.'}.get(i,''),
    locator='Table 2, PDF p. 21, data row '+str(i),file='alpi91/paul.pdf',doi='10.17850/njg100-1-2'))
 assert bad==[(12,'salt')]and sum(int(t['n'])for t in out)==158
 save('vanna',out);save('bounds',checks)
def chart(original):
 if original:
  import pdfplumber,numpy as np
  from PIL import Image
  with pdfplumber.open(d/'paul.pdf')as pdf:
   raw=pdf.pages[19].images[0]['stream'].get_data()
   assert sha(raw)=='edeae6b91f669267788891f94c05f0dae79c96f3a132baf8ff6a60de5788c923',sha(raw)
   a=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'))
   assert a.shape==(3104,2470,3)
 out=[]
 for i,(x,y)in enumerate([(2011,2172),(2145,2284),(1886,2722),(1867,2661),(1859,2739),(1779,2778),(1823,2782),(1856,2789)],1):
  if original:
   r,g,b=map(int,a[y,x])
   assert (r>220 and g>220 and b<180)if i<=2 else (g>r and g>b and g<100)
  salt=10+30*(x-800.5)/(2385-800.5)
  th=250*(2862.5-y)/(2862.5-1876.5)
  out.append(dict(mark=i,symbol='Yellow square'if i<=2 else 'Green cross',row=12 if i<=2 else 7,x=x,y=y,salt_wt_pct=round(salt,1),Th_C=round(th,1),
   locator='Fig. 15B, p. 20. Hand-read symbol centres in embedded image, approximate ±4 px. Same data, no new measurements.'))
 assert sum(t['row']==7 and t['Th_C']>38 for t in out)==1
 save('plot',out)
def growth():
 out=[]
 for row in """Iveland|Frøyså 4|Garnet|Dark alteration products|Collected garnet was largely altered|Products unnamed. No tie to a dated fluid or feldspar front.|bj|10|No. 12, pp. 220–221
Iveland|Frøyså 4|Green fine perthite|Pink coarse perthite|Author interprets the microscopic texture as alteration|Historical interpretation. Check exsolution and replacement textures.|bj|10|No. 12, p. 220
Iveland|Frøyså 4|Molybdenite present|End of microcline growth|Author infers overlap from penetration of the surface by 3–4 mm|Relative to completion only. No requirement that molybdenite began first.|bj|11|No. 12, p. 221
Iveland|Frikstad 7, Slobrekka|Euhedral euxenite|Enclosing magnetite nodules|Inclusion relation supports earlier growth of enclosed grains|Local relative age inferred here. No sequence for all grains or for the Qz1 samples.|bj|30|No. 94, pp. 239–240
Iveland|Ivedal 1|Fergusonite, xenotime, alvite|Thalenite|Reported sequence attributed to Schetelig|Gadolinite associated with thalenite. Thortveitite tentative. Separate from Ivedal 3.|bj|13|No. 20, p. 223
Iveland|Ivedal 1|Thalenite|Orthite, pyrite and magnetite|Reported as later in the historical sequence|Order within the later group is unspecified.|bj|13|No. 20, p. 223
Evje-Iveland|Steli near Dalane|Mica|Garnet replacement|Pseudomorphs in the grouped Qz5 entry|Garnet species and quarry unresolved. No assignment to either extract.|got|2|Table 1, p. 3742
Pegmatite suite|Inclusion textures|Older assemblages|Type III trails|Trails cross earlier inclusion assemblages|Suite-level relationship. No dated ion cell.|got|11|§3.5, p. 3751 and Fig. 6
Vannareid|Core A1|Quartz and sphalerite · QS|Quartz and chalcopyrite · QCp|Truncation and fragments cemented by later veins|Several QCp networks remain unordered.|paul|15|Fig. 11A, H, J–L and p. 14
Vannareid|Core A1|Sphalerite|Late calcite infill|Jigsaw fractures filled by calcite|Calcite occurs in multiple generations.|paul|15|Fig. 11J–L and p. 14
Vannareid|Fault zone|QS and QCp veins|Calcite veins · Ca|Carbonate veins cut earlier generations|Placement of calcite cement at the top of A1 relative to QCp is uncertain.|paul|14|pp. 14–16 and Fig. 11B
Vannareid|Core A1|Earlier veins|Quartz, calcite, fluorite and sulphosalts · QCF|Youngest narrow veins observed locally|No QCF inclusion group in Table 2.|paul|16|Fig. 11J–L and p. 16
Vannareid|QS quartz|Primary fluid assemblage|Type 3 trails|Later trails, interpreted as pseudosecondary in the text|Caption calls PS secondary. See the temperature conflict in row 7.|paul|18|pp. 16, 18, 23 and Fig. 14K""".splitlines():
  out.append(dict(zip('district scope earlier later texture limit file page locator'.split(),row.split('|'))))
 save('growth',out)
def originals():
 ingest()
 maptests()
 sheets()
 leach()
 sources=[];u=urls()
 for k in dict.fromkeys(mainfiles+'gitem.json gbundle.json gbit.json got.pdf geth.json gcross.json pg2.json paul.pdf oj.pdf vana.pdf f37386.html bj.pdf f40281.html'.split()+['f'+oid+'.html'for oid in ids]):
  b=(d/k).read_bytes()
  assert b and (not k.endswith('.pdf')or b.startswith(b'%PDF'))
  sources.append(dict(file='alpi91/'+k,url=u[k],bytes=len(b),sha256=sha(b)))
 save('sources',sources)


# Harald Bjørlykke. The Mineral Paragenesis and Classification of the
# Granite Pegmatites of Iveland, Setesdal, Southern Norway. NGT 14.
def fieldwork():
 from pyproj import Geod
 g=Geod(ellps='WGS84')
 a={(t['candidate'],t['code']):t for t in table('Overprint-records')}
 sites={v['site']:v for v in read('records')if v['site']}
 def point(t):return float(t['longitude']),float(t['latitude'])
 out=[]
 for s in """28|listed|67|Ljosland 5, Knipan 2|233|Test pit with alvite, fergusonite and magnetite|Zircon family lead. The author distinguishes alvite from zircon. No grain-specific comparison.
28|unlisted|53|Mølland 2|230|Feldspar quarry with magnetite and euxenite on the dump|Sparse dump list. No test of zircon absence.
29|listed|2|Tveit 2|217|Small quarry with alvite, garnet, monazite and magnetite|Number and locality lead only. No link to the modern alias or specific working proven.
29|unlisted|22|Ivedal 3|223|Overgrown quarry in northern Rossedalen. Beryl and magnetite on the dump|No fresh exposure control. The sequence given for Ivedal 1 cannot be transferred here.
68|listed|32|Ertveit 4, Lille Øigard|225|Small feldspar quarry reporting monazite, euxenite and magnetite|Alias agrees. Monazite species and cerium dominance untested.
68|unlisted|33|Ertveit 5|225|Quartz-rich dyke opened by a few shots. Only magnetite noted among accessories|Different exposure and host. Position disagrees with the field offset. Missing monazite remains unknown.
95|listed|11|Frøyså 3|220|Garnet on dump. Table 1 column 1 labels a spessartite specimen from this dyke|A historical identification supported by X-ray work. The table records line intensities.
95|unlisted|12|Frøyså 4|220|Largely altered garnet. Green fine perthite interpreted as altered to pink coarse perthite|Garnet group present. No separate Table 1 column. Sequence relative to feldspar alteration unresolved.""".splitlines():
  row,side,num,name,page,obs,why=s.split('|')
  pair=read('pairs')[int(row)-1];c=pair['candidate'];k=pair[side];t=a[c,k]
  assert pair['row']==row and t['evidence']==side
  out.append(dict(row=row,candidate=c,trial=pair['trial'],side=side,code=k,name=t['name'],mineral=t['mineral'],field=name,no=num,page=page,pdf=int(page)-210,observation=obs,limit=why,
    material=sites[pair[side+'_ids']]['material'],source=urls()['bj.pdf']))
 assert {v['code']for v in out}<={v['code']for v in read('controls')}
 save('field',out)
 compare=[]
 for c,frm,to,n,angle,description,pg in [('L34','189640','144232',20,90,'Frøyså 2 → 3',220),('L34','144232','189641',100,0,'Frøyså 3 → 4',220),('L06','189636','189637',20,0,'Ertveit 4 → 5',225)]:
  az,_,m=g.inv(*point(a[c,frm]),*point(a[c,to]))
  x,y,_=g.fwd(*point(a[c,frm]),angle,n)
  delta=g.inv(x,y,*point(a[c,to]))[2]
  compare.append(dict(pair=description,candidate=c,start=frm,end=to,page=pg,approx_m=n,bearing=angle,med_m=round(m,3),med_bearing=round(az%360,2),residual_m=round(delta,3)))
 save('offsets',compare)
 out=[]
 for k in ('189640','144232','189641'):
  t=a['L34',k];x,y=point(t)
  for oid in ('40280','40281'):
   u,v=coords(oid)if (d/('f'+oid+'.html')).is_file()else (7.875347,58.412078)if oid=='40280'else (7.875187,58.412284)
   out.append(dict(code=k,name=t['name'],oid=oid,lon=u,lat=v,metres=round(g.inv(x,y,u,v)[2],3),source=urls()['f'+oid+'.html']))
 save('gilder',out)
 # All line intensities in Table 1, printed p. 248. Cp retained as printed.
 columns=[('11','Frøyså 3','Magmatic','3 10 6 0.1 3 0.1 0.5 - 4'),('73','Ljosland 11','Magmatic','0.2 10 10 - - - - - -'),('41','Landås 1','Cleavelandite–quartz','- 5 10 - - - - - -')]
 out=[]
 for j,(no,loc,host,values)in enumerate(columns,1):
  for i,(z,v)in enumerate(zip('Y Fe Mn Cp Yb Tu Er Ho Dy'.split(),values.split())):
   out.append(dict(column=j,no=no,locality=loc,group=host,element=z,line='Kα1'if i<3 else 'Lα1',intensity=v,coincidence={'Cp':'Dy Lβ2','Dy':'Mn Kβ1'}.get(z,''),
     locator='Table 1, p. 248 and paragraph p. 249. Spessartite, vacuum X-ray spectrograph. Estimated line intensities only.'))
 save('lines',out)
def compare_maps():
 rows=[]
 for t in table('point-review'):
  if t['id'].startswith(('NGP-','NGM-')):rows.append(dict(site=t['id'],reason=t['reason'],units=t['units']))
 assert Counter(t['reason']for t in rows)=={'no interior match':1030,'different label':28}
 save('coast',rows)
 out=[]
 for t in read('pairs'):
  if max(float(t['listed_m']),float(t['unlisted_m']))>1000:continue
  side=[t[k]for k in ('listed','unlisted')]
  rr={v['code']:v for v in table('Overprint-records')if v['candidate']==t['candidate']and v['code']in side}
  u,v=[set(rr[k]['strict_mapped_list'].split('|'))-{''}for k in side]
  out.append(dict(row=t['row'],candidate=t['candidate'],trial=t['trial'],common=t['common'],shared=' · '.join(sorted(u&v)),left=' · '.join(sorted(u-v)),right=' · '.join(sorted(v-u)),
    listed=rr[side[0]]['name'],unlisted=rr[side[1]]['name']))
 save('background',out)

def build(original=False):
 if original:originals()
 patterns()
 fieldwork()
 compare_maps()
 ratios()
 groups()
 chart(original)
 growth()
 counts=dict(records=17993,screen=403,positions=4,terms=135,cross=11951,nearest=2851,windows=54,pairs=159,frikstad=100,sheets=30,
   controls=10,drill=1,cells=486,quartz=18,ratios=18,vanna=14,bounds=51,plot=8,growth=13,sources=51,background=33,field=8,offsets=3,gilder=6,lines=27,coast=1058)
 for k,n in counts.items():assert len(read(k))==n,(k,n,len(read(k)))
 records=read('records')
 assert Counter(t['site'][:3]for t in records)=={'NGM':2830,'NGP':9121,'':6042}
 assert all(t['reason']and not t['site']or t['site']and not t['reason'] for t in records)
 assert sum(int(t['within5000'])>0 for t in read('windows'))==11
 assert sum(bool(t['same_name'])for t in read('cross'))==444
 assert sum(t['status']=='number'for t in read('cells'))==321
 assert [(r['row'],r['field'])for r in read('bounds')if not int(r['in_bounds'])]==[('12','salt')]
 payload={}
 omit={'records':set('legacy_url note_sha256 note_length verified updated historical local_number method accuracy source_id east north'.split())}
 for k in counts:
  if k in ('screen','nearest','sources','terms','cells','bounds'):continue
  a=read(k)
  fields=[h for h in a[0]if h not in omit.get(k,set())]
  payload[k]=[fields,[[r[h]for h in fields]for r in a]]
 payload['links']={Path(t['file']).name:t['url']for t in read('sources')}
 payload['links'].update(facts=facts,base=base,mr='https://kartkatalog.geonorge.no/metadata/mineralressurser-industrimineral-naturstein-og-metaller/'+mr)
 b=(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert b'</script'not in b.lower()
 blob(root/'Vugg-NGU.json',b)
 print('NGU reader',len(b),'bytes',len(counts),'tables')
def verify(data,rows,manifest,original):
 build(original)
 assert {p.name:sha(p.read_bytes())for p in root.glob('Vugg-NGU*')if p.suffix in ('.csv','.json')}==manifest['ngu_audits']
 assert (root/'index.html').read_bytes().count((root/'Vugg-NGU.json').read_bytes().strip())==1
 assert {k for k in rows if k.startswith(('NGM-','NGP-'))}=={t['site']for t in read('records')if t['site']}
 for t in read('records'):
  if not t['site']:continue
  r=rows[t['site']]
  assert abs(float(t['longitude'])-r[0])<1e-6 and abs(float(t['latitude'])-r[1])<1e-6
  assert [t['name'],'Norway']==r[2:4]
  assert t['material']==', '.join(v for v in r[4:6]if v),(t['oid'],r[4:6],t['material'])
if __name__=='__main__':build('--sources'in sys.argv or '--write'in sys.argv)

"""Historical register audit. No offset is applied to the map or the USGS source rows."""
import csv,hashlib,subprocess,math,re,json,functools
from pathlib import Path
from collections import defaultdict,Counter
D=Path(__file__).resolve().parent/'steppe57'
ROOT=D.parents[2]
NAMES='deposits trials surfaces reviews farms diamonds output gas leach ions inland thermal growth archive comparisons events sources'.split()
def tab(k):
    with (ROOT/f'Vugg-{k}.csv').open(encoding='utf-8-sig',newline='') as fp:return list(csv.DictReader(fp))
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode().strip()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def cat(ss):return ' | '.join(dict.fromkeys(str(x) for x in ss if x))
def fixed(v):return ''if v is None else str(v)
def rows(g):return [{k:fixed(v)for k,v in row.items()}for row in g]
def norm(s):return ' '.join(s.replace('\xad','').split())
@functools.lru_cache(None)
def page(file,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/file))as doc:
        pg=doc[n-1];t=pg.get_textpage()
        s=' '.join(t.get_text_bounded().split())
        t.close();pg.close()
    return s
def cite(file,n,at):
    return dict(file=file,page=n,locator=at,passage_sha256=sha(page(file,n).encode()),source=url(file)+'#page='+str(n))
def dist(lon,lat,u,v):
    import pyproj
    return pyproj.Geod(ellps='WGS84').inv(float(lon),float(lat),float(u),float(v))[2]
def depdata():
    from lxml import etree
    from bisect import bisect
    raw=subprocess.run(['pdftotext','-bbox','-f','143','-l','178',str(D/'of05.pdf'),'-'],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    data=[];wraps=0
    for n,pg in enumerate(etree.fromstring(raw).findall('.//{*}page'),143):
        lines=defaultdict(lambda:[[]for _ in range(6)])
        for word in pg.findall('.//{*}word'):
            x,y=[float(word.get(k+'Min'))for k in 'xy']
            if 94<y<550:lines[round(y)][bisect([120,280,327,376,469],x)].append((x,word.text or ''))
        records=[]
        for y,block in sorted(lines.items()):
            cells=[' '.join(t for _,t in sorted(group))for group in block]
            if cells[0]:
                assert all(cells)and abs(float(cells[2]))<50 and abs(float(cells[3]))<70
                if cells[0].startswith('Central African Republic'):
                    assert n==145 and y in (455,463)
                    cells[1]=cells[0][24:]+' '+cells[1]
                    cells[0]='Central African Republic'
                records.append((y,cells))
            else:
                assert records and not(cells[2]or cells[3]or cells[5])
                for i in [1,4]:
                    if cells[i]:records[-1][1][i]+=' '+cells[i]
                wraps+=1
        for ix,(y,r)in enumerate(records,1):
            c,name,lat,lon,products,kind=r
            data.append(dict(id=f'T{n}-{ix}',country=c,name=name,lat=lat,lon=lon,products=products,kind=kind,
                  y_pt=y,**cite('of05.pdf',n,f'Taylor et al. · Table 2 · p. {n-1} · row {ix}')))
    assert wraps==76 and len(data)==1084
    return data

import shapely as sh,pyproj as pj,numpy as np,pyogrio

t=pj.Transformer.from_crs('EPSG:4326','EPSG:6933',always_xy=True)
def geos():
 p=pyogrio.raw.read('tmp/footprints.shp',read_geometry=True,columns=['OBJECTID'],bbox=(*t.transform(-24,-39),*t.transform(56,40)))
 yield 'TW',sh.from_wkb(p[2]),p[3][0],True
 m,j,g,f=pyogrio.raw.read(D/'maus.gpkg',return_fids=True,bbox=(-24,-39,56,40))
 assert m['crs']=='EPSG:4326' and m['geometry_type']=='Polygon'
 yield 'M2',sh.from_wkb(g),j,False
def screen(polys,indices,projected,locs,extra=10000):
 tree=sh.STRtree(polys)
 geod=pj.Geod(ellps='WGS84')
 out={}
 xy=pj.Transformer.from_crs('EPSG:6933','EPSG:4326',always_xy=True)
 for lon,lat in locs:
  low,high=(lon-.16,lat-.12),(lon+.16,lat+.12)
  if projected:low,high=t.transform(*low),t.transform(*high)
  near=tree.query(sh.box(*low,*high))
  def local(X,Y):
   if projected:X,Y=xy.transform(X,Y)
   a,_,dist=geod.inv(np.full(len(X),lon),np.full(len(Y),lat),X,Y)
   return dist*np.sin(np.radians(a)),dist*np.cos(np.radians(a))
  nearby=[]
  if len(near):
   placed=sh.transform(polys[near],local,interleaved=False)
   distances=sh.distance(placed,sh.Point(0,0))
   nearby=sorted([(float(d),int(indices[h]))for d,h in zip(distances,near)if d<=extra])
  out[lon,lat]=nearby
 return out
def inputs(old):
 for r in old:
  if r['comparison']=='Missing decimal pair':continue
  for step in range(-4,5):
   yield r['position'],step,(float(r['lon_decimal'])+step/2,float(r['lat_decimal']))

def screens(old):
    locs=list(dict.fromkeys(a for _,_,a in inputs(old)))
    targets=defaultdict(list)
    for p,i,v in inputs(old):targets[p].append((i,v))
    registry={}
    for tag,polys,indices,pr in geos():
        assert len(polys)=={'TW':8440,'M2':6260}[tag]
        assert len(indices)==len(set(indices))
        res=screen(polys,indices,pr,locs)
        ledger=[]
        for r in old:
            k=r['position']
            for step,(x,y) in targets[k]:
                hit=res[x,y]
                ledger.append(dict(position=k,offset_deg=step/2,trial_lon=round(x,8),lat=y,
                     nearest=tag+'-'+str(hit[0][1])if hit else '',distance_m=round(hit[0][0],2)if hit else '',
                     within_1km=sum(d<=1000 for d,_ in hit),within_3km=sum(d<=3000 for d,_ in hit),
                     within_5km=sum(d<=5000 for d,_ in hit),within_10km=len(hit)))
        registry[tag]=ledger
    return registry['TW'],registry['M2']

# Numbers refer to survey identifiers in the contemporary government directory.
D7=[
 (31,'Blaauwbosch','Barkly West district',''),
 (31,'Bokang','Bellsbank 84',''),
 (32,'Cullinan','Beynespoort 335 JR, Elandsfontein 480 JR, Louwsbaken 476 JR','ZAC-315'),
 (33,'Finsch','Carter Block 458 · portion 26 (Britz)','ZAC-801'),
 (34,'Kimberley','Benaauwdheidfontein 124, Bultfontein K52, Dorsfontein K77, Vooruitzicht K53','ZAC-802'),
 (35,'Koffiefontein','Koffiefontein 733','ZAC-201'),
 (36,'The Oaks','The Oaks 153 MR',''),
 (36,'Venetia','Venetia 103 MS','ZAC-501'),
 (37,'Don Diamonds','Loxtondal 1610',''),
 (37,'Frank Smith','HV 37, Barkly West',''),
 (38,'Helam','Nooitgedacht 381 JP','ZAC-739'),
 (38,'Klipspringer','Rusland 93 KS',''),
 (39,'Newlands','Barkly West district',''),
 (40,'Palmietgat','Palmietgat 34 JR',''),
 (40,'Sedibeng','Bellsbank 48 NW',''),
 (41,'Simolotse','Doornkloof HV 36',''),
 (42,'So Ver','So Ver 90 and Spitskop 91 (3)',''),
 (42,'Star Diamonds','Wynandsfontein 53',''),
 (43,'Alexkor','Alexander Bay area',''),
 (44,'Bosluispan','Bosluis Pan 238',''),
 (44,'Buffels Inland and Marine','Buffels River and coast',''),
 (45,'Koingnaas','Koingnaas Farm, Namaqualand',''),
 (46,'Klipdam and HC Van Wyk','Klipdam 157 and Holpan 161',''),
 (46,'NDC West Coast','Namaqualand',''),
 (47,'Oena','Oenas PSL 105',''),
 (48,'Reho Mining','Schutsekama, Herbert district',''),
 (48,'Avontuur','Avontuur A 488 · portion 2',''),
 (48,'Tirisano','Ventersdorp area',''),
 (49,'Baken','South bank of Orange River',''),
 (50,'Bloeddrif','South bank of Orange River',''),
 (50,'Reuning','South bank of Orange River',''),
 (51,'Saxendrift / Brakfontein','Saxendrift area',''),
 (54,'Alexkor · marine','Atlantic concessions',''),
 (55,'De Beers Marine','Licence ML3/2003 and exploration areas',''),
 (55,'Namagroen','Sea concessions 8A, 8B and 9A',''),
 (55,'Trans Hex · north','Marine and surf-zone areas',''),
 (56,'Trans Hex · south','Marine and surf-zone areas','')]
def diamonds():
    for i,(n,name,place,site)in enumerate(D7,1):
        assert '('+str(i)+') 'in page('diamond.pdf',n),(n,i)
        yield dict(id='D'+str(i),name=name,place=place,commodity='Diamond',
         scope='Kimberlite'if i<19 else 'Alluvial directory'if i<33 else 'Marine directory',
         site=site,position={3:1082,4:1073,5:1074,6:1076,7:1083,8:1084,12:1075,14:1081,29:1072}.get(i,''),
         note={1:'Check the stated compass direction against the district.',3:'Compare the earlier name Premier.',
          5:'Several pipes and tailings sites. Production includes contractors.',
          19:'Keep separate from marine entry D33.',21:'The body prints 20 again before Marine. The index lists both under 21.',
          24:'The general index repeats 23 here. The directory body labels NDC as 24.',
          33:'Keep separate from alluvial entry D19.'}.get(i,''),
          **cite('diamond.pdf',n,f'DME D7/2005 · printed p. {n-4} · entry {i}'))
def output():
    body=page('diamond.pdf',27)
    for i,(name,k,tonnes,carats,grade)in enumerate([
       ('Finsch',4,5773,2108481,36.5),('Kimberley',5,9070,2050907,22.6),('Koffiefontein',6,1966,113481,5.8),
       ('Namaqualand',0,6385,909706,14.2),('Cullinan',3,4458,1304416,29.3),
       ('Venetia',8,5871,7187300,122.4),('The Oaks',7,290,68943,23.8)],1):
        assert f'{tonnes:,} {carats:,} {grade}'.replace(',',' ')in body
        yield dict(id='P'+str(i),name=name,entry='D'+str(k)if k else '',year=2004,
          origin='Alluvial'if not k else 'Kimberlite',treated_kt=tonnes,recovered_ct=carats,ct_per_100t=grade,
          recalculated=round(carats/(10*tonnes),4),**cite('diamond.pdf',27,'DME D7/2005 · p. 23 · Table 3 · row '+str(i)))

# Farm numbers and spellings are preserved, including competing name or number readings.
FARMS=[
('D3',1082,'ZAC-315',[15871,15915,16401],'Three JR farms. Premier is an earlier name.'),
('D4',1073,'ZAC-801',[23955],'Carter Block 458, also D1 10138. The parent farm does not isolate portion 26.'),
('D5',1074,'ZAC-802',[23804,23805,23991],'Benauwdheidfontein 124 has a spelling difference.'),
('D5',1074,'ZAC-802',[23806,23926],'Dorsfontein K77 compared with cadastral 77.'),
('D5',1074,'ZAC-802',[16878,23212,23957,23872],'Name only. K52 and K53 differ from 80 and 81. Not accepted by number.'),
('D6',1076,'ZAC-201',[72424,75576],'Two records for Koffiefontein 733 under one PRCL_KEY. D1 10135. Keep both parts.'),
('D7',1083,'',[83479],'The Oaks 153 MR. The older table has no coordinates.'),
('D8',1084,'ZAC-501',[77553],'Venetia 103 MS. Also D1 11211.'),
('D9',None,'',[68246],'Loxtons Dal differs in spelling from Loxtondal 1610.'),
('D11',None,'ZAC-739',[86858],'Nooitgedacht 381 JP.'),
('D14',1081,'',[76831],'Palmietgat 34 JR. The older table has no coordinates.'),
('D17',None,'',[23841],'Spitskop 91 only. No portion or So Ver boundary.'),
('D18',None,'',[62045],'Wynandsfontein 53.'),
('D20',None,'',[22126],'Bosluis differs from Bosluis Pan 238.'),
('D22',None,'',[23183],'Name only. No cadastral number given.'),
('D23',None,'',[21902,23833],'Klipdam 157 and Holpan 161.'),
('D27',None,'',[23315],'Avontuur 488. Parent only, letter A and portion 2 unresolved.'),
('D32',None,'',[23327],'Saxendrift 20 only. Other properties not located here.'),
('10587',1091,'ZAC-824',[23826,23822,22067,24032],'Four numbered D1 properties. Compare only these farm parts.'),
('10587',1091,'ZAC-824',[24034],'Sims 462 has one fewer m than Simms.'),
('10966',1146,'ZAC-805',[23700],'Wessels 227. Dibiaghomo not tested.'),
('10748',1173,'ZAC-715',[87948,85372],'Kroondal 304 JQ and Waterval 306 JQ. Shared farms can host other operations.'),
('Name only',1090,'',[81672,82239],'Mapochsgronde. D1 also lists quarries. No attribution to the iron operation.'),
('Name only',1077,'',[77342],'Marsfontein 91 KS. An independent operating record is needed.')]
def farms(old):
    oi={r['position']:r for r in old}
    loc={r['site']:r for r in tab('Veld-sites')}
    directory={r['code']:r for r in tab('Veld-directory')}
    features={}
    for f in ['farms.json','other.json','mines.json','cullinan.json']:
        m,_,g,fields=pyogrio.raw.read(D/f)
        assert m['crs']=='EPSG:4326'
        for geom,values in zip(sh.from_wkb(g),zip(*fields)):
            oid=values[0]
            if oid in features:assert features[oid][1].equals(geom)
            else:features[oid]=(f,geom,dict(zip(m['fields'],values)))
    geod=pj.Geod(ellps='WGS84')
    for ref,pos,site,ids,note in FARMS:
        for oid in ids:
            f,g,q=features[oid]
            assert g.is_valid,oid
            def gap(x,y):
                x,y=float(x),float(y)
                def project(X,Y):
                    a,_,d=geod.inv(np.full(len(X),x),np.full(len(Y),y),X,Y)
                    return d*np.sin(np.radians(a)),d*np.cos(np.radians(a))
                return round(sh.transform(g,project,interleaved=False).distance(sh.Point(0,0)),1)
            reported=west=survey=''
            if pos:
                oldrow=oi[str(pos)]
                if oldrow['comparison']!='Missing decimal pair':
                    reported=gap(oldrow['lon_decimal'],oldrow['lat_decimal'])
                    west=gap(float(oldrow['lon_decimal'])-1,oldrow['lat_decimal'])
            if site:survey=gap(loc[site]['lon'],loc[site]['lat'])
            yield dict(id='F'+str(oid),ref=ref,position=pos or '',site=site,oid=oid,parcel=q['PRCL_KEY'],
              name=q['FARMNAME'],number=q['PARCEL_NO'],region=q['MAJ_REGION'],province=q['PROVINCE'],
              area_km2=round(abs(geod.geometry_area_perimeter(g)[0])/1e6,5),
              linked=directory[ref]['farms']if ref in directory else '',reported_m=reported,west_m=west,
              survey_m=survey,note=note,file=f,source=url(f))


# Manually inspected comparisons. Do not transfer facility IDs across data vintages.
NOTES={
 308:'Gold in both editions. The earlier and later companies differ. Examine the contemporary Bibiani mine lease.',
 328:'The later feature describes an open pit. Ghana Manganese Company and the Nsuta manganese deposit are additional evidence.',
 669:'Magadi lake and works can be represented at different points. The deposit table gives two locations. Shares coordinates with 672.',
 672:'The halite reference is at lake scale. Salt and sodium ash have different source rows even at one point.',
 743:'Robins gives 13°56′ N, 11°40′ W. Longitude agrees to three decimals with the west test, latitude differs by about 9 km. Compare the SEMOS operation only.',
 746:'The later survey also reports gold. Check the historical Yatela permit separately from Sadiola.',
 760:'The barite reference has no nearby support in either footprint search. Seek the Argana workings plan.',
 794:'Cobalt in both editions. The deposit point is regional. No trace or fluid analysis is assigned to this operation coordinate.',
 799:'Compare the copper and sulfur deposit. The two surface inventories differ. No single pit chosen.',
 904:'The Taylor iron deposit falls at the trial coordinate. The surface search returns no polygon within 10 km there.',
 1073:'D7 entry 4, Carter Block 458. The west trial and the Cole reference both fall on the parent farm. Portion 26 and underground openings remain unresolved.',
 1074:'Kimberley comprises several pipes and dumps. The west trial falls in Bultfontein 80, which differs from K52 in D7. Do not infer a pipe.',
 1076:'D7 entry 6 and D1 10135. Two cadastral geometries share one parcel key. The west trial and the Cole reference both lie on feature 75576.',
 1084:'D7 entry 8. The west trial and the Cole reference both fall on Venetia 103 MS. The historical K1 pipe is a separate scale.',
 1090:'Mapochsgronde land can also host quarrying. The farm name alone cannot identify the Highveld iron operation.',
 1091:'Within mining land in both layers. Compare four D1 properties and the spelling of Sims. The trial point lies outside the four exact farm references.',
 1146:'D1 10966. Both the Cole survey and the west trial fall on Wessels 227. The 2005 deposit includes additional localities in parentheses.',
 1173:'Commodity conflict. The earlier platinum group operation and later chromite reference cannot be merged on a shared place name. The Cole platinum point is a separate lead.',
 1277:'Gold and a surface in both layers support this as a search area. One Geita complex can include several pits.',
 1082:'Premier and Cullinan are names of the same mine. Use the GIA name history and D7 entry 3. The trial falls outside the three listed farms. No old coordinate is replaced.'}
DEP={328:'T151-10',669:'T153-7 | T153-8',672:'T153-8',794:'T155-21',799:'T155-26',904:'T158-8',
    1073:'T162-12',1076:'T162-13',1082:'T162-16',1084:'T162-20',1090:'T167-10',1091:'T167-7',1146:'T168-3',1173:'T161-14'}
COLE={1073:801,1074:802,1076:201,1082:315,1084:501,1091:824,1146:805,1173:715}
SUPPORT={1073:23955,1076:75576,1084:77553,1146:23700}
def reviews(old,trial,surface,fields,deposits):
    def sheet(rr):return {(r['position'],float(r['offset_deg'])):r for r in rr}
    a,m=sheet(trial),sheet(surface)
    site={r['ref']:r for r in tab('Kafubu-africa')}
    survey={r['site']:r for r in tab('Veld-sites')}
    dep={r['id']:r for r in deposits}
    for r in old:
        k=r['position'];i=int(k)
        watch=r['offset']=='Near +1° longitude'
        assert watch==(i in NOTES and i!=1082)
        c=site.get(r['candidate'])
        raw=west=ref=observe=''
        twin=False
        if (k,0)in a:
            x,y=float(r['lon_decimal']),float(r['lat_decimal'])
            west=round(x-1,8)
            def hits(g,shift):return g[k,shift]['within_3km']>0
            twin=all(not hits(g,0)and hits(g,-1)for g in (a,m))
            if c:
                raw=round(dist(x,y,c['lon'],c['lat']))
                ref=round(dist(west,y,c['lon'],c['lat']))
            if i in DEP:
                observe=cat(t+' · '+str(round(dist(west,y,dep[t]['lon'],dep[t]['lat'])))+' m'for t in DEP[i].split(' | '))
        check=r['comparison']
        if i in SUPPORT:
            f,=[q for q in fields if q['oid']==SUPPORT[i]]
            assert f['west_m']==f['survey_m']==0 and f['reported_m']>0
            check='Same named farm'
        elif i==1173:check='Commodity conflict'
        elif watch:check='Other original lead'
        elif twin and r['comparison']=='Decimal only':check='Additional surface lead'
        name='ZAC-'+str(COLE[i])if i in COLE else ''
        z=survey.get(name)
        yield dict(position=k,focus=check,original='yes'if watch else '',near='yes'if twin else '',
          trial_lon=west,original_to_ref_m=raw,trial_to_ref_m=ref,deposit=DEP.get(i,''),trial_to_deposit=observe,
          site=name,trial_to_cole_m=round(dist(west,y,z['lon'],z['lat']))if z else '',
          farm='F'+str(SUPPORT[i])if i in SUPPORT else '',note=NOTES.get(i,''))


# Different search paths can select different operations. Keep the choices visible.
COMPARE={
 61:('', 'Same position as Yetwene. Compare Taylor’s Camafuca deposit separately.'),
 74:('', 'Nearby diamond operations can share river gravels. Locate the Tazua concession.'),
 75:('', 'Same position as Camafuca-Camazambo. A duplicate point cannot locate both concessions.'),
 309:('GHA008','The west test is nearer Damang than the Bogoso/Prestea group. Check the original name column.'),
 311:('GHA014','Damang is nearer the trial for Bogoso. No row swap applied.'),
 312:('', 'The west test falls near the Bogoso deposit reference. Seek the Bonte lease.'),
 313:('GHA022','Compare both Iduapriem rows. The two historical latitudes differ by 0.73°.'),
 314:('GHA022','Iduapriem and Teberebie are grouped here. Compare Bogoso and the other Iduapriem row.'),
 316:('', 'The Obuasi references are nearby. Obotan needs separate evidence.'),
 317:('GHA026','The trial lies nearer the Prestea reference. Compare the other Obuasi row at position 318.'),
 319:('GHA008','Tailings may be away from the source pit. Compare Tarkwa and Prestea.'),
 322:('GHA006','Bauxite and Awaso agree. Seek the historic lease and check the Birim Valley qualifier.'),
 338:('GIN010','The Lefa group includes distinct pits. Compare the mine plan. The latitude mismatch persists.'),
 345:('GIN001','Diamond in both surveys. A river operation may cover many sites.'),
 803:('MAR002','The later Ben Guerir reference is in the Gantour centre. The trial lies closer to Khouribga operations.'),
 804:('MAR031','The trial is near the Sidi Daoui deposit. Compare all three OCP rows.'),
 805:('MAR031','District comparison only. The later centre groups activities over a wide area.'),
 1038:('ZAF100','Whole degrees in the historical row. Check the mine plan and survey point ZAC-636.'),
 1056:('ZAF042','Both references describe chrome. The later name is plural.'),
 1061:('ZAF213','Three names share this point. Compare Waterval and Impala.'),
 1063:('ZAF270','Three names share this point. Compare Rustenburg Chrome and Impala.'),
 1066:('', 'Two names in one row. The O’Okiep deposit gives context for one of them.'),
 1082:('ZAF032','The name history supports this comparison. Check the lease boundary separately.'),
 1092:('ZAF245','The later iron operation and the andalusite site AFR-ZAF244 have the same name.'),
 1143:('ZAF109','Multiple nearby manganese mines. A grade or a lease boundary would help.'),
 1153:('ZAF013','Check the parenthetical names separately. This comparison is for Black Mountain.'),
 1162:('', 'Two platinum operations are grouped. Do not assign the nearer chromium operation.'),
 1170:('ZAF071','Three names share this point. Compare Rustenburg Chrome and Waterval.'),
 1173:('ZAF095','The platinum company agrees. Latitude 25.707186° N and division Al Wadi al Jadid conflict with South Africa. Compare the held record without changing its sign.'),
 1219:('', 'A nearby platinum operation cannot establish a vanadium source. Compare the named deposit.'),
 1220:('ZAF259','Vametco is a vanadium lead by commodity and location. The name needs checking.'),
 1221:('ZAF111','The later Mapochs lists iron and vanadium. Compare historical iron row 1090.')}
def comparisons(old,rr,deposits):
    prior={r['position']:r for r in old}
    later={r['ref']:r for r in tab('Kafubu-africa')}
    for r in rr:
        if not r['near'] and not r['original']:continue
        k=r['position']
        src=prior[k]
        code,note=COMPARE.get(int(k),('',''))
        key=('AFR-'+code if code else '')if int(k)in COMPARE else src['candidate']
        def delta(t,x=r['trial_lon']):return dist(x,src['lat_decimal'],t['lon'],t['lat'])
        a=min((v for v in later.values()if v['site']and v['country']==src['country']),key=delta)
        dep=min(deposits,key=delta)
        other=later.get(key)
        yield dict(id=k,country=src['country'],name=src['name'],filed_lon=src['lon_decimal'],trial_lon=r['trial_lon'],
            lat=src['lat_decimal'],nearest=a['ref'],nearest_m=round(delta(a)),deposit_ref=dep['id'],
            deposit_m=round(delta(dep)),reference=key,reference_status=other['map_status']if other else '',
            filed_to_ref_m=round(delta(other,src['lon_decimal']))if other else '',
            west_to_ref_m=round(delta(other))if other else '',note=note or r['note'])

# Operation chronology, without assigning pit coordinates or inferring present-day production.
def working_history():
    events=[
    (3,'Lero','April 1995','Operation commissioned'),
    (3,'Karta','January 1999','Open pit started adjacent to Lero'),
    (3,'Fayalala','1999','Production began. About 9 km east of the Lero facilities.'),
    (3,'Tambico','Mid-2000 to October 2000','Trial pit'),
    (3,'Kankarta','Last quarter of 2001','Saprolite production began'),
    (3,'Banko','Mid-2002','A shallow pit entered production'),
    (5,'Lero Cutback','2007','Oxide mining at Lero-Karta'),
    (5,'Lero South','2007','Oxide mining at Lero-Karta'),
    (5,'Karta','2007','Oxide mining at Lero-Karta'),
    (5,'Karta 4','2007','Oxide mining at Lero-Karta'),
    (5,'Camp de Base','2007','Oxide mining at Lero-Karta'),
    (5,'Kankarta West','2007','Transitional and fresh ore exposed'),
    (5,'Kankarta East','2007','Saprolite mined'),
    (5,'Bofeko','2007','Mining within the Fayalala resource'),
    (25,'Lero-Karta and Fayalala','2011 report','Two main mining areas. See Figure 1.3 for layout.'),
    (34,'Lero-Karta and Fayalala','2011 report','Approximately 8 km between pits. The earlier 9 km uses the Lero facilities as reference.')]
    for i,(p,name,date,note)in enumerate(events,1):
        yield dict(id='L'+str(i),position='338',operation='Lefa',name=name,date=date,commodity='Gold',note=note,
             **cite('lefa.pdf',p,f'Wardell Armstrong · Nord Gold CPR · January 2011 · Guinea · p. {144+p}'))
    for i,(name,date,note)in enumerate([
        ('First box cut','1992','Commissioned. Rights later ceded to Exxaro in 2006.'),
        ('OL','2013','Operational since this year according to the 2022 report.'),
        ('OI','2018','Operational since this year according to the 2022 report.'),
        ('OI western extension','2020','Operational since this year according to the 2022 report.'),
        ('Leeuwpan layout','2022 report','Mining right, mined-out areas and section through OI. Other mines are nearby.')],1):
        p=7 if i==5 else 6
        yield dict(id='E'+str(i),position='1038',operation='Leeuwpan',name=name,date=date,commodity='Coal',note=note,
             **cite('leeuw.pdf',p,'Exxaro · consolidated resources and reserves 2022 · '+('p. 28 · Figs. 10–11'if i==5 else 'p. 27 · Table 24')))

def snapshots():
    for f in ['of05.pdf','diamond.pdf','prem.pdf','arb.pdf','farms.json','other.json','mines.json','cullinan.json',
              'lefa.pdf','leeuw.pdf','brine.pdf','ait.pdf','leb.html','le19.html','pang.txt','maus.gpkg']:
        yield dict(file=f,accessed=b(f+'.time').decode(),bytes=len(b(f)),sha256=sha(b(f)),source=url(f),
         notes='Maus et al. · PANGAEA.942325 · CC BY-SA 4.0'if f in ('pang.txt','maus.gpkg')else '')
    import footprints
    for r in footprints.sources():
        yield dict(file=r['file'],accessed='',bytes=r['bytes'],sha256=r['sha256'],source=r['url'],
             notes='Tang & Werner · v2 · CC BY 4.0')
    for fname in ['Kafubu-earlier','Kafubu-africa','Veld-directory','Veld-sites']:
        path='Vugg-'+fname+'.csv'
        f=ROOT/path
        yield dict(file=path,accessed='',bytes=f.stat().st_size,sha256=sha(f.read_bytes()),source=path,notes='See corresponding source register')
def datasets():
    import azzer_studies as z
    old=tab('Kafubu-earlier')
    data=depdata()
    one,two=screens(old)
    fields=list(farms(old))
    audit=list(reviews(old,one,two,fields,data))
    return {k:rows(rr)for k,rr in dict(deposits=data,trials=one,surfaces=two,
            reviews=audit,farms=fields,diamonds=diamonds(),output=output(),gas=z.gas(),
            leach=z.leach(),ions=z.ions(),inland=z.inland(),thermal=z.thermal(),growth=z.growth(),
            archive=z.archive(),comparisons=comparisons(old,audit,data),events=working_history(),sources=snapshots()).items()}
def compact(d):
    # Only the first hit and distance per trial are needed to draw the wider shift comparison.
    out={k:[{c:x for c,x in r.items()if x and c!='passage_sha256'}for r in v]
              for k,v in d.items()if k not in ('sources','trials','surfaces')}
    for field in ['trials','surfaces']:
        by=defaultdict(list)
        for r in d[field]:
            assert float(r['offset_deg'])==len(by[r['position']])/2-2
            by[r['position']].append([r['nearest'],r['distance_m']])
        out[field]=dict(by)
    return out
def build(table):
    d=datasets()
    assert list(d)==NAMES
    for k in NAMES:table('Vugg-Azzer-'+k+'.csv',d[k])
    return compact(d)

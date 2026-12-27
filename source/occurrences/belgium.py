"""Belgian extraction evidence. Keep every dated survey separate from its map reference."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from sary import ROOT,sha,tab
import json,re,math
D=Path(__file__).resolve().parent/'daugava66'
def b(f):return (D/f).read_bytes()
def j(k):return json.loads(b(k+'.json'))
def url(f):return b(f+'.url').decode().strip()
def val(v):return ''if v is None else v
def digest(v):return sha(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
N='NOM_CARRIERE_ACTIVE'
M='MATIERES_EXTRAITES'
F='FAMILLES_DE_ROCHES'
WURL='https://geoportail.wallonie.be/catalogue/'
WALL={2020:WURL+'f8a238fd-d87b-456f-be48-d6f96f83b4fe.html',2022:WURL+'5194a4bb-ac6c-4371-9072-a30fd63308ae.html'}
DOV='https://www.dov.vlaanderen.be/page/ontginningenatlas'
ST={'In ontginning':'In extraction','Ontgonnen en afgewerkt':'Completed',
 'Ontginning beëindigd, afwerking in uitvoering':'Restoration underway',
 'Ontginning beëindigd < 5j; Afwerking in uitvoering':'Restoration underway',
 'Ontginning afgewerkt, met vrijgave FZ':'Finished · release',
 'Ontginning afgewerkt, zonder vrijgave FZ':'Finished · no release',
 'Ontginning beëindigd; bedrijfseconomische activiteiten':'Extraction ended'}
EX={'Nog niet in ontginning':'Not yet worked','Niet te ontginnen oppervlakte':'Excluded land',None:'Unknown'}
NAMES_FL={'Aalbeke Klei':'Aalbeke clay','Alluviale klei':'Alluvial clay','Boomse Klei':'Boom clay',
 'Ieper Klei':'Ypres clay','Klei van de Kempen':'Campine clay','Polderklei':'Polder clay','grind':'Gravel',
 'grof zand':'Coarse sand','kwartszand':'Quartz sand','leem':'Loam','overig zand':'Other sand'}
TRANSLATE={'argile':'clay','pour tuiles':'for tiles','pour briques':'for bricks','grès':'sandstone',
 'briques':'bricks','sable':'sand','marne':'marl','limons':'silt','silex':'flint','pierre ornementale':'dimension stone',
 'calcaire':'limestone','calcareux':'calcareous','gréseux':'sandy','à chaux':'for lime','porphyre':'porphyry',
 'craie':'chalk','dolomie':'dolomite rock','ardoises':'slate','marbre noir':'black marble','terre à':'earth for',
 'schistes':'schists','schiste':'schist','schisteux':'schistose','phyllades':'phyllite','et':'and',
 'quartzophyllades':'quartzophyllite','limon':'silt'}
def material(x):
    for f,t in TRANSLATE.items():x=re.sub(r'\b'+f+r'\b',t,x)
    return ' '.join(x.split()).capitalize()

# Only an historical reference to the site. No transferable licence or ownership.
LIFE={84:(8,'LES'),85:(22,'BIE'),87:(14,'LAN'),48:(27,'CAS/CDS'),53:(12,'FRA'),54:(34,'MOH'),
      57:(92,'LPT/PET'),58:(85,'BAI'),61:(49,'CLY'),62:(4,'MIL'),63:(104,'LEF'),80:(50,'CDH'),
      82:(97,'YVO'),86:(36,'TRO'),88:(121,'WAR')}
SAG={69:57,71:150}
PLACE={'BEL00'+str(k):'BEW-'+str(i)for k,i in {**{n:v[0]for n,v in LIFE.items()},**SAG}.items()}

def outline(g):
    import shapely as sh
    # Native orientation including any holes. Integral offsets in 10 cm units for the browser.
    rings=[]
    for p in sh.get_parts(g):
        for ring in sh.get_rings(p):
            coords=[(round(a*10),round(b*10))for a,b in ring.coords]
            last=(0,0)
            path=[]
            for x,y in coords:
                path.extend([x-last[0],y-last[1]])
                last=(x,y)
            rings.append(path)
    return rings
def esri(name):
    import shapely as sh
    z=j(name)
    assert z['spatialReference']['latestWkid']==3812 and not z.get('exceededTransferLimit')
    out={}
    for v in z['features']:
        r=v['attributes']
        rings=[sh.Polygon(p)for p in v['geometry']['rings']]
        outer=[p for p in rings if not sh.is_ccw(p.exterior)]
        holes=[p for p in rings if sh.is_ccw(p.exterior)]
        assert outer
        g=sh.MultiPolygon([sh.Polygon(p.exterior,[h.exterior for h in holes if p.contains(h)])for p in outer])
        assert g.is_valid and sum(len(p.interiors)for p in g.geoms)==len(holes)
        assert r['OBJECTID']not in out
        out[r['OBJECTID']]=(r,g)
    return out
def interior(g):
    import shapely as sh
    return max(sh.get_parts(g),key=lambda p:p.area).representative_point()
def townlookup(d):
    import shapely as sh
    items=list(d.values())
    tree=sh.STRtree([p for r,p in items])
    def hits(g):
        return [items[i]for i in sorted(tree.query(g,predicate='intersects'))]
    return hits

def south():
    import shapely as sh
    from pyproj import Transformer
    admin=esri('commune')
    assert len(admin)==261 and set(admin)==set(j('limids')['objectIds'])
    find=townlookup(admin)
    U=Transformer.from_crs(4326,3812,always_xy=True)
    T=Transformer.from_crs(3812,4326,always_xy=True)
    old={};latest=[];refs=[];districts=[];draw={}
    for i,year in enumerate(WALL):
        key='be'+str(i)
        native=esri(key)
        geo=j(key+'geo')['features']
        by={v['properties']['OBJECTID']:v for v in geo}
        assert len(geo)==len(by)==len(native)==154+i
        assert set(native)==set(by)==set(j('ids'+str(i))['objectIds'])
        assert len({v[0]['ID_POTY']for v in native.values()})==len(native)
        for oid,(r,g)in sorted(native.items()):
            id='W'+str(oid)
            v=by[oid];k=r['ID_POTY']
            assert r==v['properties']
            w=sh.geometry.shape(v['geometry'])
            assert w.is_valid and len(sh.get_coordinates(w))==len(sh.get_coordinates(g))
            error=sh.hausdorff_distance(g,sh.transform(w,U.transform,interleaved=False))
            assert error<.25
            if not i:old[k]=(oid,r,g)
            else:latest.append((k,id,oid,r,g,w))
            refs.append(dict(id='S'+str(year)+'-'+str(oid),year=year,oid=oid,poty=k,name=r[N],material=r[M],family=r[F],
                area_m2=round(g.area,3),vertices=len(sh.get_coordinates(g)),parts=len(g.geoms),
                boundary_check_m=round(error,6),native_wkb_sha256=sha(g.wkb),feature_sha256=digest(v),
                file=key+'.json',source=WALL[year]))
    assert set(old)<{r[0]for r in latest}
    sites=[]
    for k,id,oid,r,g,w in latest:
        ref=interior(g)
        lon,lat=map(lambda v:round(v,7),T.transform(ref.x,ref.y))
        assert w.contains(sh.Point(lon,lat))
        hits=[];town=None
        for a,area in find(g):
            portion=area.intersection(g).area
            if portion<=.01:continue
            inside=area.contains(ref)
            if inside:
                assert town is None
                town=a['NAMEFRE']
            hits.append(dict(id=id,municipal=a['NAMEFRE'],code=a['ADMUKEY'],oid=a['OBJECTID'],
                overlap_m2=round(portion,3),share_pct=round(100*portion/g.area,6),contains_reference=int(inside)))
        assert town
        districts.extend(sorted(hits,key=lambda a:-a['overlap_m2']))
        first=added=removed=overlap=earlier=''
        state='First in 2022'
        if k in old:
            first,o,h=old[k]
            assert all(o[f]==r[f]for f in (N,M,F))
            earlier=round(h.area,3)
            added=round(g.difference(h).area,3)
            removed=round(h.difference(g).area,3)
            overlap=round(g.intersection(h).area,3)
            state='Same outline'if g.equals(h)else 'Changed outline'
            draw[id]=[outline(h),outline(g)]
        else:draw[id]=[[],outline(g)]
        sites.append(dict(id=id,site='BEW-'+str(oid),name=r[N],poty=k,municipal=town,material=material(r[M]),
            raw=r[M],family=r[F],lon=lon,lat=lat,x=round(ref.x,3),y=round(ref.y,3),
            status='Reported active · 2022',change=state,oid20=first,oid22=oid,
            boundary_m=round(ref.distance(next(bnd for a,bnd in find(ref)if bnd.contains(ref)).boundary),3),
            area20_m2=earlier,area22_m2=round(g.area,3),added_m2=added,removed_m2=removed,shared_m2=overlap,
            file='be1.json',source=WALL[2022]))
    return sites,refs,districts,draw,latest

def north():
    import shapely as sh
    from pyproj import Transformer
    towns=j('vg')
    assert towns['crs']['properties']['name'].endswith('::31370')
    admin={v['id']:(v['properties'],sh.geometry.shape(v['geometry']))for v in towns['features']}
    assert len(admin)==len(towns['features'])==285 and all(g.is_valid for r,g in admin.values())
    find=townlookup(admin)
    tr=Transformer.from_crs(31370,4326,always_xy=True)
    ys=range(2013,2026)
    labels=sorted({v['properties']['naam']for y in ys for v in j('fn'+str(y))['features']if v['properties']['naam']})
    codes={name:'F'+str(i)for i,name in enumerate(labels,1)}
    candidates=defaultdict(list);history=[];groups=defaultdict(list);draw={}
    for y in ys:
        f='fn'+str(y)
        z=j(f)
        assert z['crs']['properties']['name'].endswith('::31370')
        assert len(z['features'])==z['totalFeatures']==len({v['id']for v in z['features']})
        for n,v in enumerate(z['features'],1):
            p=v['properties'];k=p['naam'];s=p['toestand'];a=p['opmerking']
            g=sh.geometry.shape(v['geometry'])if v['geometry']else None
            quality='Missing'if not g else 'Invalid'if not g.is_valid else 'Valid'
            state=ST[s]if s in ST else EX[s]
            if not k:reason='Unnamed'
            elif quality!='Valid':reason=quality
            elif s not in ST:reason=state
            elif a in ('test','werfweg','1','Valt nietmeer binnen de vergunning'):reason='Check note'
            else:reason='Eligible'
            r=dict(id='T'+str(y)+'-'+str(n),parent=codes.get(k,''),year=y,row=n,feature=v['id'],
                number=p['ontginningstoestand_id'],label=val(k),status=state,raw=val(s),
                resource=val(p['delfstof']),revision=val(p['delfstof_nieuw']),note=val(a),quality=quality,
                geometry_note=sh.is_valid_reason(g)if quality=='Invalid'else '',
                area_m2=round(g.area,3)if quality=='Valid'else '',decision=reason,
                file=f+'.json',feature_sha256=digest(v))
            history.append(r)
            if k:groups[k].append(r)
            if reason=='Eligible':candidates[k].append((r,g))
    places=[]
    for k,id in codes.items():
        matches=candidates[k]
        label=groups[k]
        code,name=k.split(' - ',1)
        assert len(set(v['revision']for v in label))==1
        raw=label[0]['revision']
        s=dict(id=id,site='',name=name,code=code,label=k,municipal='',nis='',material=NAMES_FL[raw],raw=raw,
            lon='',lat='',x='',y='',first=min(t['year']for t in label),last=max(t['year']for t in label),
            rows=len(label),eligible=len(matches),status='Withheld',year='',test='',file='',source=DOV)
        for t,g in sorted(matches,key=lambda u:(u[0]['year'],u[0]['status']=='In extraction',u[1].area,-u[0]['row']),reverse=True):
            pt=interior(g)
            hits=[r for r,bound in find(pt)if bound.contains(pt)]
            if len(hits)!=1:
                t['decision']='Outside'
                continue
            lon,lat=tr.transform(pt.x,pt.y)
            t['decision']='Selected'
            s.update(site='BEF-'+id[1:],municipal=hits[0]['NAAM'],nis=hits[0]['NISCODE'],
                lon=round(lon,7),lat=round(lat,7),x=round(pt.x,3),y=round(pt.y,3),status=t['status']+' · '+str(t['year']),
                boundary_m=round(pt.distance(next(bnd for ar,bnd in find(pt)if bnd.contains(pt)).boundary),3),
                year=t['year'],test=t['id'],file=t['file'])
            draw[id]=[[],outline(g)]
            break
        places.append(s)
    return places,history,draw
@lru_cache(None)
def surveys():return south(),north()
def register(put,links,table):
    (south_sites,*_), (north_sites,*_)=surveys()
    for key in ['be1','be0','commune','vg',*('fn'+str(y)for y in range(2013,2026))]:
        f=key+'.json'
        links['daugava66/'+f]=url(f)
    for r in south_sites+north_sites:
        if not r['site']:continue
        wall=r['id'].startswith('W')
        put(r['site'],r['site'][:3],r['lon'],r['lat'],'Belgium',r['municipal'],r['name'],r['status'],r['material'],'',
            'SPW · Wallonia'if wall else 'GDI-Vlaanderen · DOV',r['source'],r['raw'],
            file='daugava66/'+r['file'],locator='Poty '+r['poty']if wall else r['test']+' · '+r['label'],locality=r['municipal'],
            position='Interior site reference. The footprint includes ancillary land.'if wall else 'One worked parcel from a dated survey. See other parcels and statuses.')

# Darimont, Annales 109. Hand transcription from the scan. Dots are decimal commas.
# Table 4 by page half, including rows with no signal and repeat rows.
RAMAN="""QS17 .30 .70 nd 1 Dh
QS17 .26 .74 nd 1 Bu
QS17 .26 .74 nd 1 Bu
QS17 nd nd nd 1 Dh
QS17 nd nd nd 2 Bu
QS18 nd nd nd 2 Bu
QS19 .4 .6 nd 1 Dh
QS19 .92 .07 .004 1 Dh
QS19 nd nd nd 1 Dh
QS20 .25 .75 nd 1 Dh
QS20 .60 .40 nd 1 Dh
QS20 .80 .20 nd 1 Dh
QS20 .70 .30 nd 1 Dh
QS20 .38 .62 nd 1 Dh
QS20 nd nd nd 3 Dh
QS21 .78 .22 nd 1 Dh
QS21 .78 .22 nd 1 Dh
QS21 .79 .21 nd 1 Dh
QS21 .76 .24 nd 1 Dh
QS21 .76 .24 nd 1 Dh
QS21 nd nd nd 3 Dh
QS23 .58 .42 nd 1 Bu
QS23 .55 .45 nd 1 Bu
QS24A .58 .42 nd 1 Bu
QS24A .45 .55 nd 1 Bu
QS24A .51 .49 nd 1 Bu
QS24A .57 .43 nd 1 Bu
QS24A .58 .42 nd 1 Bu
QS24A nd nd nd 1 Bu
QS24B nd nd nd 3 Bu
QS26 .69 .31 nd 1 Bu
QS26 nd nd nd 2 Bu

QR1 nd nd nd 3 Dh
QR2 nd nd nd 3 Dh
QR3 nd nd nd 2 Dh
QR4 nd nd nd 2 Dh
QR7 .46 .54 nd 1 Dh
QR7 nd nd nd 1 Dh
QR8 nd nd nd 4 Dh
QR9 nd nd nd 6 Bu
QR12 .71 .26 .03 1 Dh
QR12 .57 .39 .04 1 Dh
QR12 .60 .34 .06 1 Bu
QR12 .03 .96 .01 1 Bu
QR12 .39 .56 .05 1 Bu
QR12 .44 .52 .04 1 Bu
QR12 .05 .93 .02 1 Bu
QR12 0 .99 .01 1 Bu
QR12 .03 .95 .02 1 Bu
QR12 0 .99 .01 1 Bu
QR12 0 .99 .01 1 Bu
QN13 nd 1 nd 5 Bu
QN13 .27 .73 nd 1 Bu
QN13 nd nd nd 2 Bu
QN13 nd nd nd 3 Dh
QN14 .21 .76 .03 1 Dh
QN14 .18 .82 nd 1 Dh
QN14 .27 .72 .01 1 Dh
QN14 .17 .76 .07 1 Bu
QN14 nd nd nd 3 Dh
QN15 .16 .82 .02 1 Dh
QN15 .15 .83 .02 1 Bu
QN15 nd nd nd 4 Dh
QN15 nd nd nd 3 Bu"""
# Table 5. Keep missing cells separate from printed zeroes, upper and lower case V and d distinct.
BULK="""QS17
-61 sub .60 .86 90.0 2.4 1.1 6.5 .14 .66 300 41
-61 -50G .40 .80 85.0 2.2 2.6 10.2 .12 .47 260 50
-60 sub .25 .83 79.9 2.1 3.0 15.0 .09 .32 375 83
-62.5 -62G .60 .85 89.2 2.3 1.3 7.2 .16 .66 210 35
-59 14L .50 .16 76.7 2.0 17.9 3.4 .61 .81 70 29
-65 -20L .30 .50 54.0 1.4 22.3 22.3 .59 .71 69 41
QS19
-58 21L .35 .12 67.9 1.4 27.0 3.7 .55 .71 75 35
-58 9L .50 .11 73.8 1.5 22.0 2.7 .76 .88 54 27
-58 21L .82 .12 93.2 1.9 4.4 .6 .55 .92 77 21
-58 21L .40 .12 72.7 .8 23.4 3.2 .55 .73 77 33
-58 21L .30 .12 63.1 1.0 31.6 4.3 .55 .69 77 39
QS20
-58 -8L .90 .088 95.0 1.0 3.7 .3 .90 .99 46 19
-60.5 sub .15 .85 64.3 6.4 4.4 24.9 .09 .23 320 106
QS21
-59 7L .50 .15 74.2 1.5 20.7 3.6 .73 .86 55 27
-59 12G .60 .23 89.3 1.8 6.9 2.0 .31 .72 134 28
-60 10L .60 .22 82.9 1.7 12.0 3.4 .58 .83 72 26
-58.5 12.5L .30 .13 58.6 1.2 35.0 5.2 .66 .76 60 35
-61 12L .33 .28 65.4 1.3 23.9 9.4 .51 .67 80 39
-58.5 10L .20 .12 43.9 .9 48.6 6.6 .71 .77 57 40
-59 10L .40 .15 67.7 1.3 26.2 4.6 .67 .80 60 31
-58.5 10L .50 .13 74.8 1.5 20.6 3.1 .71 .86 57 27
-59 10L .60 .15 82.1 1.3 14.1 2.5 .67 .87 60 25
-56.5 15L 0 0 - - 100.0 - .81 .81 54 54
-61 -45G 0 .76 - - 24.0 76.0 .13 .13 250 250
QS23
-60 -12L .15 .18 30.6 .6 56.4 12.4 .86 .88 46 37
-57 7L .50 .05 72.7 1.5 24.5 1.3 .84 .92 50 26
-62 -62L .60 .23 73.6 1.5 19.2 5.7 1.06 1.02 37 23
QS24
-59.5 9G .15 .285 52.8 .8 33.2 13.2 .31 .41 130 70
-59.5 4L .15 .175 34.4 .5 53.7 11.4 .73 .77 55 42
-60.5 11L .30 .27 63.2 1.0 26.1 9.6 .49 .64 80 40
-60 -5L .85 .19 92.6 1.5 4.8 1.1 .78 .97 52 20
-60.5 5G .15 .34 48.0 .7 33.8 17.5 .36 .46 103 61
-60 6L .15 .21 35.9 .6 50.2 13.3 .66 .71 61 45
-58 9L .40 .10 66.0 1.1 29.6 3.3 .76 .86 54 30
-58 15L .10 .11 27.9 .4 63.8 7.9 .65 .69 62 50
-60 15.5L .10 .20 32.0 .5 54.0 13.5 .50 .55 80 60
-60 15.5L .30 .20 64.0 1 28.0 7.0 .50 .65 80 50
-61 -20G .15 .58 58.4 .9 17.1 23.6 .19 .31 180 84
-60 -20G 0 .55 0 0 45.0 55.0 .15 .15 250 250
-60.5 -15G .10 .53 48.2 .8 24.0 27.0 .19 .27 180 101
-60.5 -15G .40 .53 83.9 1.3 6.9 7.9 .19 .51 180 42
-72 sub .20 .80 31.4 .5 13.6 54.5 .65 .72 45 36
-59.5 5L .23 .175 47.8 .8 42.5 8.9 .71 .78 58 38
-58 9L .30 .10 55.9 .9 38.9 4.3 .76 .83 54 34
-60.5 15L .15 .20 30.3 .5 55.4 13.8 .50 .58 80 61
-60 6L .20 .19 40.1 .7 48.0 11.2 .66 .73 61 43
-61 10L .20 .25 50.8 .8 36.3 12.1 .54 .63 80 48
QS25
-57 23L .85 .05 94.6 .9 4.3 .2 .64 .95 70 20
-57 19L .80 .047 92.3 .9 6.5 .3 .70 .94 60 21
-56.6 23L .85 0 94.2 .9 4.9 0 .72 .96 65 20
QR12
-59.5 -25G .25 .56 80.5 1.3 8.0 10.2 .12 .34 310 71"""
NITROGEN="""b -146 L -83.6 .96 .03 .01
c -150 L -80.5 .93 .06 .01
d -145 G - .99 0 .01
e -144 G - .96 .02 .02
f -145.5 - - .99 0 .01
g -145.4 L - .99 0 .01"""

@lru_cache(None)
def pagefingerprint(f,n):
    # Hash the actual embedded scan rather than the empty text layer.
    import pypdf
    page=pypdf.PdfReader(D/f).pages[n-1]
    x=page['/Resources']['/XObject']
    assert len(x)==1
    k=next(iter(x));obj=x[k]
    assert obj['/Subtype']=='/Image'
    return dict(scan=k,scan_sha256=sha(obj._data))
def evidence(f,n,loc):
    return dict(file=f,locator=loc,source=url(f)+'#page='+str(n),**pagefingerprint(f,n))
LOCAL={'QR1':'Fumay','QR2':'Revin','QR3':'Mairupt','QR4':'Nohan','QR7':'Ste Marie','QR8':'Serpont','QR9':'Remagne',
 'QR12':'Bastogne','QN13':'Poix St Hubert','QN14':'Ortho','QN15':'Nisramont','QS17':'Regné','QS18':'Colanhan',
 'QS19':'Bihain','QS20':'Ottré','QS21':'Salm','QS23':'Petit Thier','QS24A':'Recht','QS24B':'Recht','QS24':'Recht',
 'QS25':'Neidingen','QS26':'Lienne'}
def sample(key):
    return dict(sample=key,locality=LOCAL[key],host='Vein quartz',
        note='A/B unresolved in this table.'if key in ('QS21','QS24')else
             'Individual inclusions cannot be matched between tables.'if key=='QR12'else '')
def raman():
    for side,lines in zip('LR',RAMAN.split('\n\n')):
        for i,line in enumerate(lines.splitlines(),1):
            name,c,n,m,trials,operator=line.split()
            parts=[x for x in [c,n,m]if x!='nd']
            yield dict(id=side+str(i),**sample(name),Z_CO2=c,Z_N2=n,Z_CH4=m,trials=trials,operator=operator,
                laboratory='Lille'if operator=='Dh'else 'Amsterdam',detected_sum=round(sum(map(float,parts)),4)if parts else '',
                method='Raman microprobe · gas phase',**evidence('ardenne.pdf',8,
                'Darimont · p. 594 · Table 4 · '+('left'if side=='L'else 'right')+' · data row '+str(i)))
def fluids():
    def row(key,label,kind,gas,temp,melt,phase,zN,zC='',zM='',v='',components=('',)*4,phys=('',)*4):
        a,b,c,d=components
        low,high,V1,V2=phys
        return dict(id=key+label,**sample(key),suffix=label,kind=kind,method='Microthermometry · derived composition',
            Tf_CO2_C=melt,Th_species=gas,Th_C=temp,phase=phase,v_H2O=v,Z_N2=zN,Z_CO2=zC,Z_CH4=zM,
            X_H2O_pct=a,X_NaCl_pct=b,X_CO2_pct=c,X_N2_pct=d,d_lower=low,D_upper=high,v_lower=V1,V_upper=V2,
            printed_sum=round(sum(float(x)for x in components if x),3)if a or c else '',
            **evidence('ardenne.pdf',9 if kind=='A1'else 11,'Darimont · '+('p. 595 · Table 5'if kind=='A1'else 'p. 597 · Table 6')+' · '+key+' '+label))
    for line in BULK.splitlines():
        if line.startswith('Q'):
            key=line
            pos=0
            continue
        a=[x if x!='-'else ''for x in line.split()]
        assert len(a)==12
        t=a[1]
        th,phase=(t[:-1],t[-1])if t!='sub'else ('','sub')
        yield row(key,chr(97+pos),'A1','CO2',th,a[0],phase,a[3],v=a[2],components=a[4:8],phys=a[8:])
        pos+=1
    for line in NITROGEN.splitlines():
        label,t,phase,melt,n,c,m=[x if x!='-'else ''for x in line.split()]
        yield row('QR12',label,'C','N2',t,melt,phase,n,c,m)

def growth():
    for i,(p,loc,earlier,later,relation,note)in enumerate([
        (8,'Fig. 5 and paragraphs 2–3','Non-luminescent calcite (2)','Orange calcite (3)','Syntaxial rim','Bioherm cavities. Low-Mg calcite forms a rim on the previous cement.'),
        (8,'Fig. 5 and last paragraph of left column','Orange calcite (3)','Dull calcite (4)','Cement sequence','Bioherm cavities. Phase 4 is associated with burial.'),
        (8,'Fig. 5 and text across columns','Dull calcite (4)','Saddle dolomite (5)','Conditional sequence','Phase 5 appears in parentheses in the cavity sequences.'),
        (12,'Event 1–2','Ridge and small fault','Sediment with millimetre barite','Fills low ground','Both features predate the fill. Compare Figure 8 on p. 426.'),
        (12,'Events 2–3','Sediment with millimetre barite','Centimetre barite floor and crystal A','Interpreted succession','A exceeds 20 cm. The authors place growth in still water.'),
        (13,'Event 4 and Figure 8 on p. 426','Crystal A','Silicite bed','Partial burial','The bed leaves part of the large crystal exposed.'),
        (13,'Events 4–5','Silicite and laminae','Small barite then massive barite','Renewed mineralization','A second population of small crystals follows the large growth.'),
        (14,'Fig. 8 and text below','Crystal A and massive barite','Load structures and fractures in A','Deformation','The authors infer loading while sediment was soft.'),
        (11,'Relative growth § and observation 5','Decimetre barite','Small barite in cavities','Local infill','Where both occur in geopetal fabrics. Do not extend to all beds.'),
        (10,'Fig. 6 · discussion of hypotheses 1–4','Nuclei, crystallites or dissolved ions','','Competing interpretations','Late groundwater replacement is rejected for these fabrics. The authors favour the first model on p. 423.'),
    ],1):
        yield dict(id='G'+str(i),locality='Chaudfontaine',scope='Limestone cements'if i<4 else 'Core 134E396 · 206.32–206.55 m'if i<=8 else 'Barite fabrics',
            earlier=earlier,later=later,relation=relation,note=note,
            **evidence('chauf.pdf',p,'Dejonghe & Boulvain · p. '+str(412+p)+' · '+loc))

def archive():
    from lxml.html import fromstring
    texts={k:[' '.join(p.text_content().split())for p in fromstring(b(k+'.html')).xpath('//p')]for k in ('old','old2','tung')}
    cases=[
        (8,'1912–1960','Working history','Four quartz veins reported in the 1912 exploration. Surface mining from 1914, underground development in the 1930s and mothballing in 1960.'),
        (9,'1955-07-01','Inventory 7858','The title, two authors and reserve date match catalogue 309229. The numbering systems differ. Seek the plan annexes under both identifiers.'),
        (11,'1956-08-23','GKZ protocol 1344','Approval of a 1955 reserve calculation. A 1956 approval date alone cannot identify the working sampled as 3/56.'),
        (10,'1988–1990','Inventory 16329','Placer work. Distinct campaign from the 1986–1989 catalogue lead.'),
        (19,'Undated','Ore types','Quartz veins with wolframite and tungsten-bearing greisen in stockwork. No sample or age order inferred.'),
        (21,'Undated','About 120 ore veins','One deposit contains many possible sources. The summary cannot locate the 2019 quartz sample.')
    ]
    for n,year,label,note in cases:
        a=texts['old'][n-1]
        assert a==texts['old2'][n]==texts['tung'][n]
        if n==9:assert all(x in a for x in ('Щеголихин','Яцевило','7858','1344','23.08.1956'))
        if n==10:assert '16329'in a
        yield dict(id='B'+str(n),date=year,deposit='Bukuka',label=label,note=note,
            file='old.html',locator='NedraDV · HTML p element '+str(n),duplicate='old2.html and tung.html · p element '+str(n+1),
            source=url('old.html'),passage_sha256=sha(a.encode()))
    from gravel import pages
    page=list(pages(D/'usgs56.pdf'))[40]
    assert '20 Bukuka'in page
    for k,place,value,remark in [(20,'Bukuka','2,098','Wolframite-bearing quartz veins in granite.'),(21,'Belukha','1,776','Wolframite-bearing quartz veins. Separate locality.')]:
        yield dict(id='U'+str(k),date='1933 estimate',deposit=place,label=value+' tons of tungsten',note=remark+
            ' This is a locality number in a 1943 compilation. No pit number or modern resource category.',
            file='usgs56.pdf',locator='USGS · Special Report 80 · printed p. 35 · tungsten row '+str(k),duplicate='',
            source=url('usgs56.pdf')+'#page=41',passage_sha256=sha(page.encode()))

def permits(places):
    from collections import defaultdict
    labels={r['label']:r['id']for r in places}
    index=defaultdict(list)
    note='verg_nr inventaris_id einddatum datum_besluit besluit rubriek'.split()
    for active in [False,True]:
        key='fnvergunningen'+('_actief'if active else '')
        z=j(key)
        assert z['totalFeatures']==len(z['features'])
        for n,v in enumerate(z['features'],1):
            a=v['properties'];code=a['vergunningen_id']
            name=a['naam_ontginning'if active else 'ontginning']
            r=dict(id=('A'if active else 'P')+str(n),layer='Active list'if active else 'General list',
                parent=labels.get(name,''),label=name,number=code,feature=v['id'],line=n,
                **{k:val(a[k])for k in note},resource=val(a.get('delfstof')),kind=val(a.get('typevergunning')),
                type_code=val(a.get('typevergunning_id')),file=key+'.json',feature_sha256=digest(v))
            if active:
                group=index[code]
                matches=[s['id']for s in group]
                differences=[k for k in ['label']+note if group and all(s[k]!=r[k]for s in group)]
                r.update(matches=' '.join(matches),differences=' '.join(differences),review='Absent from general'if not matches else
                    'Fields differ'if differences else 'Repeated number'if len(matches)>1 else 'Fields agree')
            else:
                index[code].append(r)
                r.update(matches='',differences='',review='General register')
            yield r

# Candidate references are independent of accepted site links.
HOLDS={77:('F18','Only the Donk area is supported. Verify the Dutch operator and distinguish the restoration parcels.'),
 37:('','Multiple Lommel sand sites. The Yearbook gives no working.'),
 38:('','Multiple Maasmechelen areas share names or codes. Need the excavation plan.'),
 45:('','Merlemont has no distinct name match.'),
 46:('W150','Several Marches-les-Dames interests. LIFE lists Dolomies. Verify the Lhoist corporate and unit link.'),
 66:('','LIFE DWH/HER names Dumont-Wautier. Confirm the specific quarry and operator for both entries.'),
 91:('W90','Likely translation of Limites. Still need the operator tied to this site.'),
 49:('W58','Carmeuse and Sagrex entries overlap by name. Separate extraction from processing.'),
 51:('W154','Shared locality with another operator. Seek concession evidence.'),
 56:('W61','Seilles location plausible. Need site evidence beyond the company name.'),
 59:('W15','LIFE BRS lists Belle Roche Sablar. Verify the link to Colas.'),
 60:('','Gaurain appears in LIFE but an unambiguous SPW outline is missing.'),
 64:('','Rive Gauche could be a sector of a larger operation. No independent boundary.'),
 65:('W89','LIFE identifies Jemelle. Need a direct link to the Boverie footprint.'),
 67:('W58','Sagrex address near a shared site. Cannot separate extraction from processing.'),
 68:('W31','Antoing municipality covers several sites. LIFE does not identify the Cimescaut outline.'),
 70:('W154','Sagrex marker near a shared name. Verify the extraction unit.'),
 72:('W34','Moha operator point outside the outline. The LIFE row is for Carmeuse.'),
 73:('W24','Site straddles communes. Operator marker outside the outline.'),
 74:('W32','Name and area plausible. Check operator history.'),
 81:('W50','LIFE CDH supports a dimension stone business. Granulats is a separate Yearbook record.'),
 83:('W122','Fond des Vaulx matches the locality. Seek a dated site document.'),
 89:('','Do not substitute the Warche site for Vielsalm.')}
JUDGMENT={87:'LAN pairs Sablières Lannoy with Chatillon. The SPW Lannoy site reports sand.',
 84:'CUP and Lessines match across the three records.',85:'CUP and Bierghes match across the three records.',
 48:'Calcaires de la Sambre and Landelies agree.',53:'Frasnes and Carmeuse agree. The footprint falls in Couvin. Yearbook spells the place Frasnex.',
 54:'Moha and Carmeuse agree. The footprint falls in Wanze. Separate from BEL0072.',
 57:'The matching company and site extend into Walcourt.',58:'CUP and Baileux agree with Monts de Baileux.',
 61:'CCB and Clypot agree within Soignies.',62:'Holcim and Milieu agree. The footprint includes Tournai and Antoing.',
 63:'Holcim and Leffe agree within Dinant.',80:'Carrières du Hainaut and Soignies agree. Separate from BEL0081.',
 82:'SECY distinguishes this site from the different Yvoir operation MPY.',86:'Holcim and Trooz agree. A portion of Forêt-Trooz is in Trooz.',
 88:'Nelles and Warche agree in Malmedy. Different from Warchenne.',
 69:'Sagrex Beez point inside the Beez site. No pit inferred.',71:'Sagrex Marche-les-Dames point inside MLD. No ownership of the whole complex inferred.'}
def pins(latest):
    from lxml.html import fromstring
    import shapely as sh
    from pyproj import Transformer
    u=Transformer.from_crs(4326,3812,always_xy=True)
    text=b('hm.html').decode()
    names={'Beez':69,'Marche-les-Dames':71,'Aisemont':67,'Moha':72,'Tellier des Prés':73,'Engis':70}
    for i,m in enumerate(re.finditer(r'\{"type":"point","lat":',text),1):
        raw=json.JSONDecoder().raw_decode(text[m.start():])[0]
        plain=' '.join(fromstring(raw['popup']['value']).text_content().split())
        for name,key in names.items():
            if not plain.startswith('Sagrex '+name+' '):continue
            x,y=u.transform(raw['lon'],raw['lat'])
            pt=sh.Point(x,y)
            ref=SAG.get(key)or int(HOLDS[key][0][1:])
            target=next(g for _,_,oid,_,g,_ in latest if oid==ref)
            assert target.contains(pt)==(key in SAG)
            yield key,dict(pin_lat=raw['lat'],pin_lon=raw['lon'],offset_m=round(pt.distance(target),2),
                evidence_sha256=digest(raw),file='hm.html',source=url('hm.html'),locator='Heidelberg Materials · embedded point '+str(i)+' · Sagrex '+name)

def reviews(latest):
    from gravel import pages
    pts=dict(pins(latest))
    assert len(pts)==6
    text=list(pages(D/'life.pdf'))[11]
    groups=defaultdict(list)
    for r in tab('Yearbook'):
        if r['country']=='Belgium':groups[r['facility']].append(r)
    assert set(groups)==PLACE.keys()|{'BEL00'+str(n)for n in HOLDS}
    for fid,items in sorted(groups.items()):
        r=items[0];n=int(fid[3:])
        assert all(x['site']==PLACE.get(fid,'')for x in items)
        candidate,reason=(PLACE[fid].replace('BEW-','W'),JUDGMENT[n])if fid in PLACE else HOLDS[n]
        evidence=dict(pin_lat='',pin_lon='',offset_m='',evidence_sha256='',file='',source='',locator='')
        if n in LIFE:
            term=LIFE[n][1]
            assert ' '+term+' 'in text
            evidence.update(evidence_sha256=sha(text.encode()),file='life.pdf',source=url('life.pdf')+'#page=12',locator='LIFE in Quarries · p. 12 · Table 1 · '+term)
        elif n in pts:evidence.update(pts[n])
        yield dict(id=fid,name=r['name'],operator=r['operator'],location=r['place'],
            entries=' | '.join(v['entry']for v in items),product=' | '.join(v['commodity']for v in items),
            decision='Historical reference'if fid in PLACE else 'Unplaced',candidate=candidate,site=r['site'],reason=reason,
            yearbook=r['source'],**evidence)

def sources():
    files=dict.fromkeys('be0.json be1.json be0geo.json be1geo.json col0.json col1.json ids0.json ids1.json cap.json'.split(),
        'Service public de Wallonie · Surfaces occupées par les carrières en activité · 2010–2020 and 2010–2022 · CC BY 4.0')
    files.update(dict.fromkeys('commune.json comm.json lim.json limids.json'.split(),'SPW · Limites administratives wallonnes · CC BY 4.0'))
    files.update(dict.fromkeys('vg.json vk.xml vterms.html'.split(),'Digitaal Vlaanderen · VRBG2025 · Refgem'))
    credit='GDI-Vlaanderen · Databank Ondergrond Vlaanderen · Ontginningenatlas · 27/12/2026 · https://www.dov.vlaanderen.be/'
    files.update(dict.fromkeys('dov.html dovterms.html dovw.xml lic.pdf'.split(),credit))
    for k in [*range(2013,2026),'vergunningen','vergunningen_actief']:
        files['fn'+str(k)+'.json']=files['fm'+str(k)+'.xml']=credit
    files.update({'life.pdf':'LIFE14 NAT/BE/000364 · LIFE in Quarries · Table 1','hm.html':'Heidelberg Materials Benelux · production sites',
        'ardenne.pdf':'Darimont · Annales de la Société géologique de Belgique 109 · 587–601 · issue dated May 1987',
        'chauf.pdf':'Dejonghe & Boulvain · Chaudfontaine · pp. 420–426',
        'usgs56.pdf':'USGS 1943 · Terrain intelligence Chita Oblast · p. 35',
        'old.html':'NedraDV · Bukuka field','old2.html':'NedraDV · auction copy','tung.html':'NedraDV · auction copy'})
    for f,credit in files.items():
        yield dict(file=f,path='daugava66/'+f,bytes=len(b(f)),sha256=sha(b(f)),accessed=b(f+'.time').decode().strip(),credit=credit,source=url(f))

NAMES='wallonia surveys communes flanders history permits yearbook raman fluids growth archive shapes sources'.split()
def datasets():
    from kalba import stringify
    (w,s,c,g,latest),(f,h,l)=surveys()
    shapes=[dict(id=k,grid='EPSG:3812'if k.startswith('W')else 'EPSG:31370',
             rings_dm=json.dumps(v,separators=(',',':')))for k,v in {**g,**l}.items()]
    rows=(w,s,c,f,h,permits(f),reviews(latest),raman(),fluids(),growth(),archive(),shapes,sources())
    return {k:stringify(v)for k,v in zip(NAMES,rows,strict=True)}
def compact(d):
    out={k:[{c:x for c,x in r.items()if x and not c.endswith('sha256')}for r in rows]for k,rows in d.items()if k not in ('shapes','sources')}
    by={v['id']:v for v in out['wallonia']+out['flanders']}
    for r in d['shapes']:by[r['id']]['rings']=json.loads(r['rings_dm'])
    return out
def build(table):
    d=datasets()
    for k,v in d.items():table('Vugg-Belgium-'+k+'.csv',v)
    return compact(d)

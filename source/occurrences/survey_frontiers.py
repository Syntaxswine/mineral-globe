"""Field stops, historical grid squares and named saltworks. One decision per reference."""
from pathlib import Path
import hashlib,json,re,zipfile
import pyogrio,shapely as sh
from shapely.geometry import shape
import pypdfium2 as pdf
from pyproj import Geod, Transformer
from inventory_inputs import INPUTS

ROOT=Path('gaps26')
COUNTRY=dict(GM='Gambia',FK='Falkland Islands (Malvinas)',AI='Anguilla',BL='Saint Barthélemy',
             CW='Curaçao',SX='Sint Maarten (Dutch part)',BQ='Bonaire, Sint Eustatius and Saba',
             TC='Turks and Caicos Islands',VG='Virgin Islands, British',VI='Virgin Islands, U.S.')
INDEX={'coast':'https://nea.gm/wp-content/uploads/2024/07/9-Sand-Mine-Renaturation-Plans.pdf',
       'ramsar':'https://rsis.ramsar.org/RISapp/files/RISrep/NL2117RIS.pdf'}
def url(f):
    return INDEX[f] if f in INDEX else INPUTS['gaps26/'+f]
def digest(f):
    return hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
def page(f,i):
    with pdf.PdfDocument(ROOT/f) as d:
        return ' '.join(d[i-1].get_textpage().get_text_bounded().split())
def geo(cc):
    with zipfile.ZipFile(ROOT/(cc+'.zip')) as z:
        return {r[0]:r for r in (s.split('\t') for s in z.read(cc+'.txt').decode().splitlines())}
def point(r):return float(r[5]),float(r[4])
def metres(a,b):return round(Geod(ellps='WGS84').inv(*a,*b)[2])
def xy(p):return ', '.join(f'{v:.6f}' for v in p)
def locator(r):return f'GeoNames {r[0]} {r[1]} ({r[7]}, {r[-1]})'
def register(put,table):
    rows=[]; samples=[]
    meta,_,geom,attr=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    land={k:sh.union_all(sh.from_wkb(geom[attr[0]==k])) for k in COUNTRY}
    def add(k,cc,area,name,product,f,loc,raw,pt,pos,evidence,status='',method='',p=0,control='',links='',dated=''):
        src=k.split('-')[0]
        ref=url(f)+(f'#page={p}' if p else '')
        frozen=f not in INDEX
        f0=f if frozen else ('gmadmin.json' if cc=='GM' else cc+'.zip')
        x,y=(round(t,6) for t in pt) if pt else ('','')
        if status:
            assert method and pt and product and land[cc].distance(sh.Point(x,y))<0.015,(k,x,y)
            put(k,src,x,y,COUNTRY[cc],area,name,status,product,'',method,ref,product,file='gaps26/'+f0,
                locator=loc,position=pos,dated=dated,references=evidence,frontier=True)
        rows.append(dict(key=k,code=cc,area=area,name=name,material=product,decision='mapped' if status else 'held',
                         status=status,method=method,date_context=dated,original=raw,candidate_xy=xy(pt) if pt else '',
                         longitude=x if status else '',latitude=y if status else '',position=pos,check=control,
                         evidence=evidence,locator=loc,source=ref,sha256=digest(f) if frozen else '',
                         capture='file' if frozen else 'indexed text only · original unavailable for hashing',
                         context=links))
    gambia(add,samples)
    falklands(add,samples)
    islands(add)
    assert len(rows)==len({r['key'] for r in rows})
    table('Vugg-Frontier.csv',rows)
    table('Vugg-Frontier-samples.csv',samples)
    return dict(sites=rows,samples=samples)

def gambia(add,samples):
    assert digest('gmadmin.json') in (ROOT/'GMB.json').read_text()
    districts=[(a['properties']['shapeName'],shape(a['geometry'])) for a in json.loads((ROOT/'gmadmin.json').read_bytes())['features']]
    assert len(districts)==48
    def district(pt):return ', '.join(n for n,g in districts if g.covers(sh.Point(*pt)))
    places=geo('GM')
    def near(pt,id):
        r=places[str(id)]
        return f'{metres(pt,point(r))} m to {locator(r)}'
    f='gambia12.pdf'
    stops=list(re.finditer(r'N 13o *(\d+)’([\d.]+)” E 16o(\d+)’([\d.]+)”',page(f,8)+page(f,9)))
    assert len(stops)==8
    old=[]
    for i,(name,product,reference,state,note) in enumerate([
        ('Batu Kunku · Tujereng','Building sand',2413803,'Abandoned','Clayey building sand quarry.'),
        ('Tujereng beach','Heavy mineral sand',2411727,'','Unworked dune deposit.'),
        ('Sanyang North · tailings','Quartz sand',2412141,'Reworked','Construction sand from tailings, about 9,000 t/day reported at visit.'),
        ('Sanyang North · separators','Heavy mineral concentrate',2412141,'','Plant only. Ilmenite, rutile and zircon in concentrate are not credited to the tailings pit.'),
        ('Gamclay · Bafuloto','Brick clay',None,'','Plant assembly.'),
        ('Marisa Brick works','Bricks',None,'','Manufacture. Clay sourced from site 7.'),
        ('Faraba Bant · Marisa clay','Brick clay',2413519,'Worked','Partial flooding at visit. No inference about present water levels.'),
        ('Faraba Bant · gravel quarries','Lateritic gravel',2413519,'Worked','Coalesced pits with several operators. One area reference.')],1):
        a=stops[i-1]
        m,s,n,t=map(float,a.groups())
        pt=(-16-n/60-t/3600,13+m/60+s/3600);old.append(pt)
        d=district(pt)
        assert not district((-pt[0],pt[1])) and d
        if state:assert d==('Kombo South' if i<7 else 'Kombo East'),(i,d)
        check=d+' with W · no Gambian district with E'
        if reference:check+=' · '+near(pt,reference)
        if i==1:check+=' · '+near(pt,2411727)
        if i==4:check+=f' · {metres(old[2],pt)} m from site 3'
        add('GMS-'+str(i),'GM',d,name,product,f,'BGS OR/12/003 · site '+str(i),a.group(),pt,
            'Inferred W for printed E · field stop · datum unspecified',note,state,
            ('Tailings recovery' if i==3 else 'Quarry') if state else '',8 if i<=4 else 9,check,url('GM.zip'), 'Dec 2011')
    f='gambia25.pdf'
    a,b,c=[page(f,i) for i in (23,24,25)]
    stops=list(re.finditer(r'N (13\.\d+)o W (0\d+\.\d+)o',a+' '+b))
    tab=re.findall(r'(13\.\d+)o (016\.\d+)o',b+' '+c)
    assert len(stops)==10 and len(tab)==9
    pts=[]
    for i,(name,what,note,state) in enumerate([
        ('Batukunku A1 · north','Sand','Proposed offshore work. No sample.',False),
        ('Batukunku A1 · tailings','Sand','Sample 1 from tailings, no new working established.',False),
        ('Sambuya B1 · first','Sand','No sample per narrative, in conflict with list.',False),
        ('Sambuya B1 · second','Sand','Samples 2 and 3 per narrative. Proposed offshore work.',False),
        ('MoPE · Kanifing','Sand','Dredged sand stockpile in car park.',False),
        ('BB Mining · Marakissa','Sand','Samples 5 and 6 from one extraction site.',True),
        ('Fatajo · Busura','Sand','Sample 7 from active extraction area.',True),
        ('Colley & Sons · Bulok','Laterite','Manual extraction. Nearby village but printed Foni Brefet district disagrees.',False),
        ('Gopi Group · Bulok','Laterite','Mechanical crushing. Check both district and village against field notebook.',False),
        ('Dumbutu','Aggregate','Prospective hard rock only.',False)],1):
        m=stops[i-1];pt=(-float(m[2]),float(m[1]));pts.append(pt)
        d=district(pt)
        if state:assert d=='Kombo Central'
        ck=d or 'Outside district polygons'
        if i in [8,9]:ck+=' · '+near(pt,2413724)
        add(f'GMS-B{i}','GM',d,name,what,f,'BGS OR/25/004 · field log, stop '+str(i),m.group(),pt,
            'Field stop · datum unspecified',note,'Extraction documented' if state else '',
            'Sand extraction' if state else '',23 if i<=6 else 24,ck,url('GM.zip'),'27 Nov 2024' if i<6 else '28 Nov 2024')
    for j,(i,desc) in enumerate(zip([2,4,4,5,6,6,7,8,9],['Tailings','Beach','Beach','Stockpile','Channel 30 cm',
                 'Auger to 1 m','Active area','Manual fines','Mechanical fines']),1):
        y,x=tab[j-1]
        delta=metres(pts[i-1],(-float(x),float(y)))
        assert bool(delta)==(j in [1,2])
        samples.append(dict(key='GMS-B'+str(i),sample=j,observation=desc,unit='longitude, latitude',
                            field=xy(pts[i-1]),table=f'-{x}, {y}',difference_m=delta,
                            interpretation='Conflict' if delta else 'Same position',locator='OR/25/004 PDF 23–25 · sample '+str(j),url=url(f)+'#page=23'))
    # Table 1 as indexed. Preserve O and leading zeroes. Never assume polygons or tenures.
    for j,(name,m,s,n,t) in enumerate([
        ('Batokunku north',20,25,48,35),('Batokunku south',19,45,48,15),
        ('Gunjur Jujuba',10,5,47,0),('Fayaling',13,50,46,50),('Kachume',13,34,46,50),
        ('Kartong',5,15,45,58),('Sambuya north',12,0,46,48),('Sambuya south',10,57,46,50),
        ('Sanyang Banco east',15,55,46,53),('Sanyang Banco west',16,0,47,2),
        ('Sanyang How Ba',16,56,48,15),('Sanyang Samsanding',15,5,46,54),('Turejeng',17,34,48,10)],1):
        pt=(-16-n/60-t/3600,13+m/60+s/3600)
        d=district(pt)
        visit=j not in (5,12)
        nearest=min((metres(pt,old[i-1]),i) for i in (1,3,7,8))
        ck=f'{d} · nearest mapped 2011 stop {nearest[1]} at {nearest[0]} m · identity untested'
        add('GMS-C'+str(j),'GM',d,name,'Sand','coast','GCCA+ · I.1 table 1, row '+str(j),
            f'13°{m:02}′{s:02}″ N 16°{n:02}′{t:02}″ O',pt,
            'Approximate centroid · O read as west · perimeter unknown',
            ('Old mine survey. One record per visited part. Batokunku central exception cannot be assigned to either part.' if j<=2 else
             'Old mine survey. One record per visited part.' if visit else 'Double asterisk · planned visit did not take place.'),
            'Historical survey' if visit else '','Sand working' if visit else '',11,ck,url('mope.html'))

def falklands(add,samples):
    f='fk99.pdf'
    text=page(f,208)
    assert 'UTM Grid Zone 21' in page(f,29)
    tr=[Transformer.from_crs(i,4326,always_xy=True,allow_ballpark=False) for i in (29221,32721)]
    names=geo('FK')
    for j,(name,grid,product,note) in enumerate([
        ("Pony’s Pass",'VC 341 697','Stanley Quartzite','Compare western end on PDF 197 and the north face sample below.'),
        ('Frying Pan','VC 086 589','Fitzroy Tillite','Stanley supply.'),
        ('Pleasant Peak','UC 97 61','Stanley Quartzite','Airport construction.'),
        ('Mare Harbour','VC 00 49','Sandstone','Brenton Loch Formation · airport construction.'),
        ('Comoda Ditch','UC 97 57','Fitzroy Tillite','Airport construction.'),
        ('Canada Runde','UC 83 57','Road material','Borrow area. Regional preference for Fox Bay rocks does not specify this pit.')],1):
        assert '['+grid+']' in text
        sq,u,v=grid.split();step=10**(5-len(u))
        x=(400000 if sq=='VC' else 300000)+(int(u)+.5)*step
        y=4200000+(int(v)+.5)*step
        pt,alt=(t.transform(x,y) for t in tr)
        ck=f'Centre {x:.0f} E {y:.0f} N · EPSG:32721 alternative {xy(alt)} · {metres(pt,alt)} m difference'
        links=url('fk99.pdf')+'#page=29'
        if j==1:
            pony=pt
            near=names['3426691']
            ck+=f' · {metres(pt,point(near))} m from {locator(near)}'
            links+=' | '+url('fkquarry.html')
        elif j==6:
            near=names['3427173']
            ck+=f' · {metres(pt,point(near))} m from {locator(near)}'
            links+=' | '+url('fk14.pdf')+'#page=37'
        add('FKQ-'+str(j),'FK','East Falkland',name,product,f,'BGS WC/99/10 · §7.6.1 p.118',grid,pt,
            f'{step} m square centre · UTM 21S · Sapper Hill 1943 assumed',note,'Documented in 1999',
            'Borrow pits' if j==6 else 'Quarry',208,ck,links)
    for j,name in enumerate(['Power station vicinity','Sapper Hill','Moody Valley','Navy Point','Mary Hill'],7):
        add('FKQ-'+str(j),'FK','Stanley area',name,'Stanley Quartzite',f,'BGS WC/99/10 §7.6.1',name,None,
            'Named area only','No working grid given.',p=208)
    add('FKQ-12','FK','East Falkland','South of Salinas Beach','Road material',f,'BGS WC/99/10 PDF 165',
        'UC6120 5560',None,'Ambiguous referent','Confirm whether bracket locates beach or road quarry.',p=165)
    for i,(file,pg,id,coord,pt,what) in enumerate([
        ('fk13.pdf',15,'PS 505 / LX 1081','51° 43° S 57° 58° W',(-57-58/60,-51-43/60),'Dolerite · north face 2007'),
        ('fk14.pdf',37,'LX1038 / LX1039','51º 41’South, 57º 47’ West',(-57-47/60,-51-41/60),'Mudstones interbedded with quartzite')]):
        assert coord in page(file,pg)
        samples.append(dict(key='FKQ-1',sample=id,observation=what,unit='longitude, latitude',field=coord,
            table=xy(pt),difference_m=metres(pt,pony),interpretation='Location conflict · no relabelling' if i else
            'Degrees repeated · second pair interpreted as minutes · approximate',locator='PDF '+str(pg),url=url(file)+f'#page={pg}'))
    t=page('fk13.pdf',27)
    values=re.findall(r"PS 505 Pony's Pass Quarry (.*?) PS 713",t)
    analytes='SiO2 TiO2 Al2O3 Fe2O3t Mn3O4 MgO CaO Na2O K2O P2O5 LOI Total Sc V Cr Co Ni Cu Zn Rb Sr Y Zr Nb Ba'.split()
    for i,key in enumerate(analytes):
        val=' '.join(values).split()
        assert len(val)==25 and key in t
        samples.append(dict(key='FKQ-1',sample='PS 505',observation=key,unit='%' if i<12 else 'ppm',
            field='',table=val[i],difference_m='',interpretation='Whole-rock XRF · dyke, separate from aggregate and inclusion fluids',
            locator='OR/13/026 · Table 1 · PS 505 · '+key,url=url('fk13.pdf')+'#page=27'))

def islands(add):
    evidence=[
        ('AI',3573409,'The Valley','road.html',0,'Caribbean Birding Trail · opening description','Historic salt production. KBA 31360 also identifies the pump house.','kbaai.html'),
        ('BL',3579210,'Saint Barthélemy','bli.html',0,'Agence territoriale de l’environnement · Étang de Grande Saline','Former salt working.',''),
        ('SX',3513681,'Philipsburg','sx.html',0,'Great Salt Pond · extraction and storage','Salt pans at Philipsburg. Dutch to English name match.',''),
        *[('BQ',id,'Bonaire','wh.html',0,'Witte Pan · four-pan system','Historical component of one salt industry. Current use of each basin untested.','bn.html') for id in (3513080,3513427,3513890)],
        ('TC',11202370,'Grand Turk','govtc.pdf',187,'TCI ISWMP pp.187,225,501','Town Salina · part of historic pond network.','turk.html'),
        ('TC',3576918,'Grand Turk','govtc.pdf',187,'TCI ISWMP pp.187,501','Same name nearby. Do not count a second operation.','turk.html'),
        ('TC',11202395,'Salt Cay','govtc.pdf',188,'TCI ISWMP §7.2.5.4 · settlement saltpans','Area proxy for historic saltpans near Balfour Town. Exact basin assignment uncertain.','turkh.html'),
        ('VG',3577679,'Virgin Gorda','vgpark.html',0,'National Parks Trust · Copper Mine Point · history','Copper mine closed in 1865. No co-products inferred.',''),
        ('CW',3513222,'Sint Michiel','ramsar',10,'Ramsar 2117 · social and cultural values','Past salt extraction and surviving pans.',''),
        ('VI',4796563,'St John','vgvi.html',0,'Picking Salt','Suitable conditions near Drunk Bay. Recollections elsewhere do not identify local extraction here.','vi.pdf'),
        ('TC',3576942,'Grand Turk','turkh.html',0,'Salt industry · Red Salina photo caption','Historical salt raking, circa 1905. Same name on another island excluded.','turk.html')]
    for cc,id,area,f,p,loc,note,alt in evidence:
        r=geo(cc)[str(id)];pt=point(r)
        assert r[8]==cc
        ck=locator(r)
        if id in (11202370,3576918):
            mid=Transformer.from_crs(32619,4326,always_xy=True).transform(278221,2375676)
            dist=metres(pt,mid)
            ck+=f' · {dist} m from Town Salina middle #4 (UTM 19N assumed)'
            assert (dist<250)==(id==11202370)
        if id==3576942:assert pt[1]<21.5
        ok=id not in (3576918,4796563)
        links=[f'https://www.geonames.org/{id}/']
        if alt:links.append(url(alt))
        if cc=='CW':links.append('https://rsis.ramsar.org/RISapp/files/2670365/documents/NL2117_lit170208.pdf#page=1')
        if cc=='BQ':links.append(url('kba.html'))
        add('ISP-'+str(id),cc,area,r[1],'Copper' if cc=='VG' else 'Salt',f,loc,
            f'{r[5]}, {r[4]}',pt,'Named headland · not shaft' if cc=='VG' else 'Named feature · no pan boundary',
            note,'Historical' if ok else '',('Mine' if cc=='VG' else 'Solar salt') if ok else '',p,ck,' | '.join(links))
    add('ISP-Rode','BQ','Bonaire','Rode Pan','Salt','wh.html','Witte Pan · four-pan system',
        'Rode Pan',None,'No named point matched','Keep the fourth pan unlocated.')

"""German extraction records. Retain observed locations separately from reference maps and plan polygons."""
import hashlib,re,zipfile,json
from pathlib import Path
from collections import Counter,defaultdict
from lxml import etree
import numpy as np
import shapely as sh
import pyogrio
from pyproj import Transformer

D=Path(__file__).resolve().parent/'erz55'
BY='Bayerisches Landesamt für Umwelt, www.lfu.bayern.de · CC BY 4.0'
SN='Sächsisches Landesamt für Umwelt, Landwirtschaft und Geologie · dl-de/by-2-0'
NR='KRZN · Kreise Kleve, Viersen, Wesel · dl-de/zero-2-0'
BB='© Landesamt für Bergbau, Geologie und Rohstoffe Brandenburg · dl-de/by-2-0'
BKG='© BKG (2026) dl-de/by-2-0, Datenquellen: https://sgx.geodatenzentrum.de/web_public/gdz/datenquellen/datenquellen_vg_nuts.pdf · administrative overlay by Mineral Globe'
PLACE={'DEU0096':'SAX-179','DEU0097':'SAX-178'}
CREDITS={'BAY':BY,'SAX':SN,'KRN':NR,'LBG':BB}
FILES=['by.zip','snq.json','sncross.json','sncross.xml','snitem.json','snida.html','bb.xml','bbbgbetriebsst.xml',
       'nr.xml','deadmin.zip','bkgterms.pdf','vgsource.pdf']
NR_FILES=[k+'_abgrabung_'+s+'.xml'for k in ('kkle','kvie','kwes')for s in ('inbetrieb','abgeschlossen','genehmigt','beantragt')]
T32=Transformer.from_crs(25833,25832,always_xy=True)
T84={n:Transformer.from_crs(n,4326,always_xy=True) for n in (25832,25833)}
def b(f):return (D/f).read_bytes()
def j(f):return json.loads(b(f+'.json'))
def url(f):return b(f+'.url').decode()
def fp(f):return hashlib.sha256(b(f)).hexdigest()
def clean(k):return ' '.join(str(k or '').split())
def layer(f,key=None):
    meta,idx,geom,cols=pyogrio.raw.read(f,layer=key,return_fids=True)
    assert meta['crs']in ('EPSG:25832','EPSG:25833')
    return [(int(n),g,dict(zip(meta['fields'],v)))for n,g,v in zip(idx,sh.from_wkb(geom),zip(*cols),strict=True)]
def bavaria(key):
    with zipfile.ZipFile(D/'by.zip')as z:
        src=z.read('rohstoff_gewinnungsstellen.gpkg')
    dest=D/'by.gpkg'
    if not dest.exists():dest.write_bytes(src)
    assert dest.read_bytes()==src
    return layer(dest,'rohstoff_gwst_'+key)

GLOSS=dict(x.split('|')for x in """Metabasite (Amphibolit, Eklogit, Prasinit u.a.)|Metabasite
Diabas, Diabastuff, Schalstein|Diabase group
Kalkstein|Limestone
Kies|Gravel
Sand|Sand
Gneis|Gneiss
Dolomit|Dolomite
Ton|Clay
Lehme|Loam
Quarzsand|Quartz sand
Granit|Granite
Mergel|Marl
Seetone, Seekreiden, Bändermergel|Lake clays, chalks and banded marl
Feldspatsande|Feldspathic sand
Kaolin|Kaolin
Zersatzsande|Weathering sand
Serpentinit|Serpentinite
Quarz|Quartz
Baryt|Barite
Bentonit|Bentonite
Sandstein|Sandstone
Quarzit|Quartzite
Basalt|Basalt
Diorit (Redwitzit, Syenit)|Diorite group
Gips|Gypsum
Mylonit|Mylonite
Quarzporphyr|Quartz porphyry
Kalkmarmor, Dolomitmarmor|Calcitic or dolomitic marble
Konglomerat, Nagelfluh|Conglomerate
Lamprophyr|Lamprophyre
Kieselkreide|Siliceous chalk
Eisenerz|Iron ore
Phonolith|Phonolite
Braunkohle|Lignite
Dolomitische Arkose|Dolomitic arkose
Ganggranit|Vein granite
Glimmerschiefer|Mica schist
Kupfererz|Copper ore
Mergelstein, Zementmergelstein|Marlstone
Kalksilikatfels|Calc-silicate rock
Vulkanit|Volcanic rock
Schuttgestein|Rock debris
Feldspat|Feldspar
Pegmatit|Pegmatite
Kiese, Kiessande|Gravel and sandy gravel
Festgesteine außer Karbonate|Noncarbonate hard rock
Sande und Spezialsande|Sand and specialty sand
Lehme und Mergel|Loam and marl
Tone und Spezialtone|Clay and specialty clay
Karbonatgesteine|Carbonate rock
Sand, Kies, Quarzsand|Sand, gravel, quartz sand
Torf|Peat
Grauwacke|Greywacke
Braunkohlenbergbau aktiv|Lignite
Kupfer u.a. Erze|Copper and other ores
Kies/Sand|Gravel, sand
KIes/Sand|Gravel, sand
Sand, Kies|Sand, gravel
Ton u. Kies|Clay, gravel
Sand/Kies|Sand, gravel
Kies, Sand, Ton|Gravel, sand, clay
Sand, Kies, Ton|Sand, gravel, clay
Kies, Sand, Lehm|Gravel, sand, loam
Fliessand|Flowing sand""".splitlines())
def convert(vals):
    return ', '.join(dict.fromkeys(GLOSS[x]for x in vals if x and x not in ('KT','SU')))
def add(prefix,num,file,ref,name,pt,epsg,state,product,status,method,reading,*,year='',place='',hold='',local='',raw='',supplier='',kind='',area='',observed=''):
    x,y=pt.x,pt.y
    lon,lat=T84[epsg].transform(x,y)
    assert name and pt.is_valid and 5<lon<16 and 46<lat<56
    return dict(key=prefix+'-'+str(num),file=file,source_id=ref,name=clean(name),state=state,place=clean(place),
        source_type=clean(kind),source_status=clean(status),reading=reading,year=year,observation=observed,
        product=clean(raw)or ' | '.join(v for v in product if v),english=convert(product),
        method=clean(method),operator=clean(supplier),local_number=clean(local),area_ha=area,
        epsg=epsg,east=x,north=y,lon=lon,lat=lat,hold=hold,url=url(file),credit=CREDITS[prefix])
def by():
    for fid,g,r in bavaria('ag'):
        assert g.geom_type=='Point'
        name=r['name'];status=r['l_sl_betriebszustand'];year=int(r['aufnahmedatum'])
        hold=''
        if 'geplant'in name.lower():hold='Planned only'
        elif 'Aufschluss'in r['l_sl_art_aufs']or r['l_sl_art_aufs']in ('Baugrube','Fluß- oder Bachbett')or name.endswith(', Halde'):
            hold='Exposure, construction or disposal reference · working unconfirmed'
        products=[clean(r['rohst_rgs'+k])for k in ('','_2','_3')]
        label={'in Abbau befindlich':'Active','nicht in Abbau befindlich':'Inactive'}[status]
        yield add('BAY',r['objektid'],'by.zip',r['objektid'],name,g,25832,'BY',products,status,'Registry point',
            label+' · '+str(year),hold=hold,kind=r['l_sl_art_aufs'],year=year,local=fid,observed='Aerial image year')
def sn():
    q=j('snq')
    cross={int(f['id']):f for f in j('sncross')['features']}
    assert q['spatialReference']['wkid']==25833 and len(cross)==len(q['features'])==262
    for f in q['features']:
        p=f['attributes'];k=p['OBJECTID']
        assert all(p[t]==v for t,v in cross[k]['properties'].items())
        g=sh.Point(*[f['geometry'][t]for t in ('x','y')])
        assert g.distance(sh.Point(p['RECHTSWERT'],p['HOCHWERT_U']))<.02
        z=p['REF_STATUS']
        hold='Preparation' if z=='in Herrichtung'else 'Long-term priority area in name'if 'Vorranggebiet'in p['BST_NAME']else ''
        label={'in Betrieb':'Operating','zeitweise in Betrieb':'Periodically operating','in Herrichtung':'Preparation'}[z]
        r=add('SAX',k,'snq.json',k,p['BST_NAME'],g,25833,'SN',[p['REF_R_GRUP']],z,'Registry point',label+' · register',
              supplier=company(p['BETREIBER']),kind=p['REF_AUFSCH'],hold=hold,local=p['BST_NR'])
        assert max(abs(a-b)for a,b in zip([r['lon'],r['lat']],cross[k]['geometry']['coordinates']))<.00001
        yield r
def company(s):
    return clean(s) if re.search(r'\b(GmbH|AG|KG|mbH|Gmbh|eG|Gbr|GbR|OHG)\b',s or '',re.I)else ''
def nr():
    for fname in NR_FILES:
        count=int(etree.fromstring(b(fname)).get('numberOfFeatures'))
        if not count:continue
        feats=layer(D/fname)
        assert len(feats)==count
        for _,g,p in feats:
            z=p['STATUS']
            label={'in Betrieb':'Operating','abgeschlossen':'Completed','genehmigt':'Approved','beantragt':'Applied'}[z]
            hold='Application or approval only' if z in ('genehmigt','beantragt')else 'Invalid survey polygon'if not g.is_valid else ''
            pt=g.representative_point()
            if not hold:assert g.contains(pt)
            k=fname[1].upper()+z[0].upper()+str(p['GDO_GID'])
            name=p.get('BEZEICHNUNG')or f"{p['GEMEINDE']} · {k}"
            yield add('KRN',k,fname,p['gml_id'],name,pt,25832,'NW',[clean(p.get('ROHSTOFF'))],z,
             'Derived interior point'if not hold else 'Polygon reference only',label+' · register',
             place=p['GEMEINDE'],hold=hold,local=p.get('OBJEKTNUMMER'),supplier=company(p.get('FIRMA')),
             kind=p.get('ZUSTAND'),area=round(g.area/10000,5),observed=clean(p.get('STAND_DER_DATEN')))
def bb():
    for _,g,p in layer(D/'bbbgbetriebsst.xml'):
        k=p['gml_id'];prod=p['bodenschatz']
        assert g.geom_type=='MultiPoint'and len(g.geoms)==1
        excavation=prod=='Sanierungsbergbau'and re.search(r'Tagebau|Abbaugebiet',p['name'])
        values=[prod] if prod in GLOSS else []
        hold=''if excavation or values else 'Facility type does not identify a solid extraction site'
        if prod=='Kupfer u.a. Erze':hold='Copper project · extraction unconfirmed'
        yield add('LBG',k.split('.')[-1],'bbbgbetriebsst.xml',k,p['name'],g.geoms[0],25833,'BB',
           values,'','Registry point','Remediation · historical excavation'if excavation else 'Registered facility',
           kind=prod,place=p.get('landkreis'),hold=hold,supplier=company(p.get('unternehmer')),local=p['bts_nr'])
def admin(rows):
    units=layer('/vsizip/'+(D/'deadmin.zip').resolve().as_posix()+'/vg250_ebenen_0101','VG250_LAN')
    points=sh.points([(r['east'],r['north'])if r['epsg']==25832 else T32.transform(r['east'],r['north'])for r in rows])
    hits=defaultdict(list)
    for i,k in zip(*sh.STRtree([g for _,g,p in units]).query(points,predicate='within')):
        hits[i].append(units[k][2]['LKZ'])
    for i,r in enumerate(rows):
        r['vg250']=' | '.join(hits[i])
        if r['state']!=r['vg250']and not r['hold']:r['hold']='Different state or no single interior'
        r['site']=''if r['hold']else r['key']
        r['admin_credit']=BKG
def collect():
    rows=[*by(),*sn(),*nr(),*bb()]
    assert len(rows)==13074==len({r['key']for r in rows})
    admin(rows)
    return rows
def register(put,links,table):
    rows=collect()
    table('Vugg-Erz-workings.csv',rows)
    for f in FILES+NR_FILES:links['erz55/'+f]=url(f)
    for r in rows:
        if not r['site']:continue
        region={'BY':'Bavaria','BB':'Brandenburg','NW':'North Rhine-Westphalia','SN':'Saxony'}[r['state']]
        put(r['key'],r['key'][:3],r['lon'],r['lat'],'Germany',' · '.join(filter(None,(r['place'],region))),r['name'],
           r['reading'],r['english'],'',r['method'],r['url'],r['product'],file='erz55/'+r['file'],locator=str(r['source_id']))

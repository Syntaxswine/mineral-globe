"""Source coordinates, native grid, and deliberately separate comparisons, no network."""
from collections import Counter,defaultdict
import csv, datetime, hashlib, json, re, unicodedata
from pathlib import Path
import pyogrio
from pyproj import CRS, Transformer
import shapely as sh
from inventory_inputs import INPUTS

OUT=Path('../..')
BASE=Path('cores27')
YEAR={20:3,3:4,24:5,9:6,1:7,22:8,2:12,8:15,26:18,31:19,25:27}
MATCHES={f'NCL{j:04}':f'NCM-{i}' for i,j in YEAR.items()}
POINT_LAYERS={'M0':'NCM','M1':'NCP','Q0':'NCQ','R0':'NCR'}
LITH={'Basaltes':'Basalt','Calcaire':'Limestone','Schistes':'Schist','Cherts':'Chert','Gres':'Sandstone',
      'Flysch':'Flysch','Sable et galets':'Sand, Pebbles','Alluvions':'Alluvium','Basaltes altérés':'Weathered basalt',
      'Phtanites':'Phtanite','Sable':'Sand','Graves':'Gravel','Sable de mer':'Marine sand','Méta-basaltes':'Metabasalt',
      'Péridotite':'Peridotite','Sablons':'Fine sand'}
def doc(k):return json.loads((BASE/(k+'.json')).read_bytes())
def url(f):return INPUTS['cores27/'+f]
def day(ms):
    if ms is None:return ''
    return (datetime.datetime(1970,1,1)+datetime.timedelta(milliseconds=ms)).date().isoformat()
def fold(x):
    return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFD',x.upper()))
def csvout(name,rows):
    with (OUT/('Vugg-'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader(); w.writerows(rows)
def unit(code):
    _,_,g,c=pyogrio.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['ISO_A2_EH'])
    shape,=[f for f,k in zip(sh.from_wkb(g),c[0]) if k==code]
    return shape
def check_yb(data):
    import yearbook
    rows=defaultdict(list)
    for r in yearbook.entries():
        if r['facility'] in MATCHES:rows[r['facility']].append(r)
    for i,j in YEAR.items():
        ref=f'NCL{j:04}'
        a=data[i]['attributes']
        assert a['TYPE_AUTOR']=="Autorisation d'exploitation minière"
        assert sorted(x['commodity'] for x in rows[ref])==['Cobalt','Nickel']
        for r in rows[ref]:
            name='Goro Mine' if j==27 and r['name']=='Goro open pit mine (Goro complex)' else r['name']
            assert fold(a['SITE_MINIE']+' Mine')==fold(name)
            assert fold(r['operator']).startswith(fold(a['TITULAIRE']))
            assert a['TITULAIRE_'] in r['operator']
            assert a['PROVINCE']=={'North':'Province Nord','South':'Province Sud'}[r['division']]
    return rows
def layer(k):
    n=doc(k+'org');w=doc(k+'wgs');ids=doc(k+'ids');meta=doc(k+'def')
    key=n['objectIdFieldName']
    assert key==meta['objectIdField']==ids['objectIdFieldName']
    assert not n.get('exceededTransferLimit') and not w.get('exceededTransferLimit')
    assert w['spatialReference']['wkid']==4326
    sr=n['spatialReference']
    proj=CRS(sr.get('wkid') or sr['wkt'])
    assert proj.to_epsg()==3163 or (k[0]=='M' and 'RGNC_1991' in sr['wkt'])
    def byid(a):
        d={r['attributes'][key]:r for r in a['features']}
        assert len(d)==len(a['features'])==len(ids['objectIds']) and set(d)==set(ids['objectIds'])
        return d
    raw=byid(n);geo=byid(w)
    assert all(v['attributes']==geo[i]['attributes'] for i,v in raw.items())
    return raw,geo

def polygon(r):
    rings=r['geometry']['rings']
    assert all(len(t)>=4 and t[0]==t[-1] for t in rings)
    return sh.build_area(sh.MultiLineString(rings))

def title_index(points):
    rows=[];allgeo=[];links=defaultdict(list);detail={};paths=[];edges=defaultdict(list)
    tr=Transformer.from_crs(4326,3163,always_xy=True)
    pt=sh.points(list(points.values()))
    tree=sh.STRtree(pt)
    names=list(points)
    for k in ('C1','C2'):
        a,b=layer(k)
        for i,r in sorted(a.items()):
            key=f'{k}-{i}'
            t=r['attributes'];shape=polygon(r);geo=polygon(b[i])
            native=sh.MultiLineString(r['geometry']['rings'])
            other=sh.MultiLineString(b[i]['geometry']['rings'])
            delta=float(sh.hausdorff_distance(native,sh.transform(other,tr.transform,interleaved=False)))
            size=float(shape.area)
            flag='pass' if not (shape.is_empty or geo.is_empty) and native.is_simple and other.is_simple and shape.is_valid and geo.is_valid and delta<.01 and abs(size-t['Shape__Area'])<max(1,size*.00001) else 'review'
            # The service returns a separate geographic rendering of each straight grid edge.
            # Suppress near-edge assignment even when one numeric representation agrees.
            near=set(tree.query(native,predicate='dwithin',distance=1)) if flag=='pass' else set()
            for j in near:edges[names[j]].append(key)
            hits=sorted(names[j] for j in tree.query(shape,predicate='contains') if j not in near) if flag=='pass' else []
            for ref in hits:links[ref].append(key)
            row=dict(id=key,global_id=t['GlobalID'],layer=k,objectid=i,number=t['Numeros'],title=t['TitreMinier'],kind=t['TypeGeorep'],
                 province=t['Provinces'],region=t['Regions'],start_ms=t.get('DateInstitution',''),end_ms=t.get('DateEcheance',''),
                 start=day(t.get('DateInstitution')),end=day(t.get('DateEcheance')),legal_area_as_reported=t['SurfaceLegale'],
                 shape_m2=t['Shape__Area'],rebuilt_m2=round(size,4),grid_check_m=round(delta,6),decision=flag,point_refs='|'.join(hits),boundary_review='|'.join(sorted(names[j] for j in near)))
            rows.append(row)
            detail[key]=[row['title'],row['kind'],row['number'],row['region'],row['start'],row['end'],flag,hits]
            if flag=='pass':
                # Native metres for the sketch. No geometry is inferred for a working.
                paths.append([key,[[[round(x),round(y)] for x,y in ring] for ring in r['geometry']['rings']]])
                allgeo.append(dict(type='Feature',properties={'id':key},geometry=geo.__geo_interface__))
    print('cadastre',Counter(r['decision'] for r in rows),len(links),sum(map(len,links.values())))
    csvout('NC-titles',rows)
    (OUT/'Vugg-NC-titles.geojson').write_bytes(json.dumps(dict(type='FeatureCollection',features=allgeo),separators=(',',':')).encode()+b'\n')
    return detail,links,paths,edges

def caledonia(put):
    land=unit('NC');tr=Transformer.from_crs(3163,4326,always_xy=True)
    items={};points={};audit=[];sources={}
    for k,src in POINT_LAYERS.items():
        a,b=layer(k)
        if k=='M0':check_yb(a)
        sources[k]=url(k+'org.json').split('/query?')[0]
        for i,r in sorted(a.items()):
            code=src+'-'+str(i)
            t=r['attributes'];g=r['geometry'];v=b[i]['geometry']
            x,y=points[code]=(g['x'],g['y'])
            err=sh.Point(tr.transform(x,y)).distance(sh.Point(v['x'],v['y']))
            assert err<1e-8
            lon,lat=round(v['x'],8),round(v['y'],8)
            okay=land.contains(sh.Point(lon,lat))
            facility='';material='';primary='';secondary='';ref='';begin=end='';note=''
            if k=='M0':
                name=t['SITE_MINIE'];place=t['COMMUNE'];state=t['TYPE_AUTOR']
                ref=t['NUM_ARRETE'];begin=day(t['DATE_ARRET'])
                note=t['MASSIF_MIN']+' · '+t['TITULAIRE_']
                if i in YEAR:
                    facility=f'NCL{YEAR[i]:04}';primary='Nickel';secondary='Cobalt'
                    note+=' · metals from USGS yearbook only'
                method='Mining centre'
                action='mapped'
            elif k=='Q0':
                name=t['site'];place=t['commune'];material=t['lithologie']
                primary=LITH[material];state='Authorisation record'
                ref=t['arrete_aut'];begin=day(t['date_debut']);end=day(t['date_fin_a'])
                note='volume_max '+str(t['volume_max'])+' · unit unspecified, not output'
                method='Quarry';action='mapped'
            elif k=='R0':
                name=t['nom_site'];place=t['commune'];state=t['etat'];ref=str(t['fossile_id'])
                note='Fonds Nickel · rehabilitation class, not operating status'
                method='Old mining site'
                action='mapped' if re.search(r'\b(mines?|carri[èe]res?)\b',name,re.I) else 'context only'
            else:
                name=t['SITE'];place=t['SOCIETE'];state=t['ETAT'];ref=t['PROCEDE'];note=str(t['DATE_MISE_'])
                method='Metallurgical plant';action='plant only'
            if action=='mapped' and not okay:action='check shoreline'
            if action=='mapped':
                put(code,src,lon,lat,'New Caledonia',place,name.strip(),state,primary,secondary,method,
                    sources[k]+'/query?where='+doc_id(k)+'%3D'+str(i)+'&outFields=*&outSR=4326&f=pjson',
                    material or (primary+', '+secondary if primary else ''),file='cores27/'+k+'org.json',
                    locator=k+' · '+doc_id(k)+' '+str(i)+' · '+ref,dated=begin+(' – '+end if end else ''),
                    position='Published site point. '+note,nc={'facility':facility,'id':code})
            items[code]=[name,place,state,material or primary,ref,begin,end,note,facility,action,round(x),round(y)]
            audit.append(dict(id=code,layer=k,oid=i,local_id=t.get('OBJECTID',t.get('fossile_id','')),name=name,place=place,status=state,
                material=material,search_primary=primary,search_secondary=secondary,facility=facility,reference=ref,start=begin,end=end,note=note,
                x=x,y=y,longitude=lon,latitude=lat,position_delta_deg=err,land='inside' if okay else 'outside',decision=action))
    print('points',Counter((r['layer'],r['decision']) for r in audit))
    area,links,paths,edges=title_index(points)
    for r in audit:
        r['titles']='|'.join(links.get(r['id'],[]))
        r['boundary_review']='|'.join(edges.get(r['id'],[]))
    csvout('NC-sites',audit)
    sources.update({k:url(k+'org.json').split('/query?')[0] for k in ('C1','C2')})
    return dict(items=items,sources=sources,area=area,links=links,paths=paths,edges=edges)

def doc_id(k):return 'objectid' if k=='R0' else 'FID'

def page(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(BASE/f)) as doc:
        return ' '.join(doc[n-1].get_textpage().get_text_bounded().split())

def titano(put):
    source=(BASE/'sm-356.html').read_text('utf8')
    guide=url('sm-walk.pdf')
    assert 'antica funzione di cave' in page('sm-walk.pdf',13)
    rows=[]
    for no,name in ((6,'Cava Antica'),(7,'Cava degli Umbri')):
        raw,=[s for s in re.findall('<tr.*?</tr>',source,re.S) if name in s and 'P'+str(no) in s]
        lat,lon=re.search(r'Lat\.\s*(43\.\d+).*?Long\.\s*(12\.\d+)',raw,re.S).groups()
        assert name in page('sm-walk.pdf',12) and unit('SM').contains(sh.Point(float(lon),float(lat)))
        key=f'SMR-P{no}'
        rows.append(dict(id=key,name=name,lat=lat,lon=lon,work='Historical stone quarry',point='Reuse · parking reference',
                         locator='Guide pp. 12–13 · parking row P'+str(no),guide=guide+'#page=12',source=url('sm-356.html')))
        put(key,'SMR',float(lon),float(lat),'San Marino','Monte Titano',name,'Former quarry','Stone','','Building stone quarry',
            guide+'#page=13','Pietra',file='cores27/sm-walk.pdf',locator=rows[-1]['locator'],dated='Historic use',
            position='Position of present parking area. Assumed WGS84. No measured quarry boundary.',smr=no)
    assert 'XIX secolo' in page('sm-walk.pdf',59)
    rows.append(dict(id='SMR-B',name='Cava dei Balestrieri',lat='',lon='',work='Stone for the Palazzo Pubblico',
                    point='Held · no working coordinate',locator='Guide p. 59 §15',guide=guide+'#page=59',source=url('sm-377.html')))
    csvout('Titano',rows)
    return rows

def dzhida():
    clay='dzhida.pdf'
    extract=page(clay,22).split('Fe Ca Mg Na K Ca/Na ')[1].split(' 7. Discussion')[0].split()
    assert len(extract)==81 and '4100 MP' in page(clay,5)
    result=[]
    for i in range(9):
        j,sample,specimen,fe,ca,mg,na,k,ratio=extract[9*i:9*i+9]
        assert int(j)==i+1
        a,b,c=map(float,(ca,na,ratio))
        def interval(factor):
            return ((a-.005)/(b+.005)*factor,(a+.005)/(b-.005)*factor)
        def agrees(factor):
            lo,hi=interval(factor)
            half=.5*10**(-len(ratio.split('.')[1]))
            return lo<=c+half and hi>=c-half
        factor=22.98976928/40.078
        mass=a/b
        mol=mass*factor
        eq=2*mol
        low,high=interval(2*factor)
        result.append(dict(row=int(j),sample=sample,specimen=specimen,deposit='Inkur' if specimen.startswith('Ink') else 'Kholtoson',
            Fe=fe,Ca=ca,Mg=mg,Na=na,K=k,Ca_Na_printed=ratio,mass=round(mass,6),moles=round(mol,6),
            equivalents=round(eq,6),eq_low=round(low,6),eq_high=round(high,6),mass_ok=agrees(1),moles_ok=agrees(factor),eq_ok=agrees(2*factor)))
    assert all(r['eq_ok'] and not r['mass_ok'] and not r['moles_ok'] for r in result)
    csvout('Dzhida-extracts',result)
    rows=[]
    source=page(clay,18)
    for j,v in enumerate([
        ('Quartz','–','≥343…195','−4.2…−10.6','−52…−50…−49.2','−23.4…−23','','6.7–14.6','CaCl2-MgCl2-H2O | CaCl2-KCl-H2O | CaCl-H2O | NaCl-KCl-H2O'),
        ('Fluorite','–','≥265…195','−7…−3.8','‐55 … ‐49','−24…−23.2','184…187','6.2–10.5','CaCl2-NaCl-H2O | CaCl-H2O | NaCl-KCl-H2O'),
        ('Hubnerite','–','≥278…245','−3.2…−3.1','','','','5.1–5.3',''),
        ('Muscovite','–','≥202…167','−3.5','','','','5.7',''),
        ('Quartz','Homogenious','≥344…210','−7.2…−2.9','−38…−36 | −50…−49 | −55','','','4.8–10.7','MgCl-KCl-H2O | NaCl-FeCl2-H2O | FeCl3-H2O | CaCl2-KCl-H2O | CaCl-H2O | CaCl2-NaCl-H2O'),
        ('Quartz','Heterogenious a · vapor dominated','≥413…350','','','','','',''),
        ('Quartz','Heterogenious b · liquid dominated','≥400…370','~−4.4','−48…47?','','','~7','CaCl-H2O'),
        ('Fluorite','–','≥272…260','−3.9…−3.7','−49…−48','','','6‐6.3','CaCl-H2O'),
        ('Hubnerite','–','≥290…250','−6.5…−5.7','−55…54','','','8.8–9.9','CaCl2-NaCl-H2O')],1):
        item=dict(row=j,deposit='Inkur' if j<=4 else 'Kholtoson')
        item.update(zip('host type Th_C ice_C eutectic_C accelerated_C solid_C NaCl_eq_wt_pct salt_systems'.split(),v,strict=True))
        for x in v[2:8]:
            assert all(q in source for q in x.split(' | ')),x
        rows.append(item)
    csvout('Dzhida-thermal',rows)
    return result,rows

def growth():
    stages=[]
    for deposit,n,before,after,kind,key,obs in [
        ('Inkur',11,'Pyrite I','Galena','replacement','corroded grains','Fig. 3a and text. Do not extend this order to cubic pyrite II.'),
        ('Inkur',11,'Pyrite I','Sphalerite','replacement','sphalerite','Same corroded grains. No order between replacement minerals.'),
        ('Inkur',11,'Pyrite I','Tetrahedrite','replacement','tetrahedrite','Cubic pyrite II is also associated with tetrahedrite.'),
        ('Inkur',20,'Selvage muscovite','Central muscovite','tentative','most likely','The authors suggest later central growth. Table 6 does not date the selvage.'),
        ('Kholtoson',14,'Hübnerite','Scheelite','rim','rims on hubnerite','Scheelite rims are interpreted as replacement.'),
        ('Kholtoson',14,'Pyrite','Galena','replacement','earlier formation of pyrite','A relative sequence from replacement, without an absolute age.'),
        ('Kholtoson',14,'Pyrite','Chalcopyrite','inference','later than pyrite','The authors suggest this relative timing.'),
        ('Cagou',8,'Breccia clasts','White quartz rims','overgrowth','rims on the clasts','Cement coats the pre-existing clasts.'),
        ('Cagou',8,'Earlier quartz rims','Porous quartz','overgrowth','earlier quartz','SEM backscatter, Fig. 4c,f.'),
        ('Cagou',9,'Quartz rims','Pimelite','final fill','Pimelite formed','Figs. 3c,e and 4d,e and text. Nickel-bearing clasts also predate cement.')]:
        paper='ncPaper.pdf' if deposit=='Cagou' else 'dzhida.pdf'
        text=page(paper,n)
        assert key in text,key
        stages.append(dict(id='COAST-'+str(len(stages)+1),deposit=deposit,earlier=before,later=after,
                    evidence=kind,observation=obs,page=n,anchor=key,url=url(paper)+'#page='+str(n),
                    text_sha256=hashlib.sha256(text.encode()).hexdigest()))
    csvout('Cagou-Dzhida-growth',stages)
    return stages

def register(put):
    nc=caledonia(put)
    bulk,thermal=dzhida()
    return dict(nc=nc,titano=titano(put),dzhida=bulk,thermal=thermal,growth=growth(),
                dzhidaURL=url('dzhida.pdf'),cagouURL=url('ncPaper.pdf'))

"""Independent island maps and two GEUS Bulletin 9 studies. Never join samples to pits by proximity."""
import bisect, hashlib, json, math, re, subprocess as sp, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import pyogrio as pg
import pyproj
import shapely as sh
from inventory_inputs import INPUTS

BULLETIN='fo-geus.pdf'
TERMS=INPUTS['fo-terms.html']
CREDIT='Data from the Faroese Environment Agency, Umhvørvisstovan: Lendiskort, Bygdir, FO_DTM_2009_10m · downloaded 25 December 2026'
FIELDS=['areas','community','surface','cores','tests','growth','fluids','symbols']
FILES=['Faroes','Faroes-OSM','Faroes-sites','Faroes-depths','Faroes-tests','Faroes-growth','Lopra-fluids','Lopra-figure']
def url(page):
    return INPUTS[BULLETIN]+'#page='+str(page)
def source(name,layer):
    db='bygdir' if name=='bygdir' else 'lendiskort'
    path='/vsizip/'+Path('fo-'+name+'.zip').resolve().as_posix()+'/'+db+'.gdb'
    m,f,w,c=pg.raw.read(path,layer=layer,return_fids=True)
    assert m['crs']=='EPSG:5316'
    for fid,poly,values in zip(f,sh.from_wkb(w),zip(*c)):
        yield int(fid),poly,dict(zip(m['fields'],values))

def island_map():
    return [(i,p,r['name']) for i,p,r in source('land','oyggjar')]

def island(land,p):
    [(fid,area,name)]=[r for r in land if r[1].contains(p)]
    return name,fid

def community_review(current,changes):
    # An independent point check. Keep coarse exceptions for comparison.
    land=island_map()
    transform=pyproj.Transformer.from_crs(4326,5316,always_xy=True).transform
    quarries=[(int(r['feature_id']),z) for i,z,r in source('land','bruksoki') if r['area_type']=='Grotbrot']
    out=[]
    for key,f in current.items():
        p=f['properties']
        if p['extract']!='FO':continue
        name,fid=island(land,sh.Point(*transform(p['lon'],p['lat'])))
        shape=sh.transform(sh.geometry.shape(f['geometry']),transform,interleaved=False)
        pairs=[(no,shape.intersection(z).area,z.area) for no,z in quarries if z.intersects(shape)]
        assert len(pairs)<=1
        no,area,base=pairs[0] if pairs else (None,0,1)
        if key in changes:assert changes[key]==''
        out.append(dict(osm=key,interior=name,oyggjar_fid=fid,coarse='miss' if key in changes else 'FO',
            overlap='FOQ-'+str(no) if area>0 else '',m2=round(area,1),osm_pct=round(100*area/shape.area,1),
            agency_pct=round(100*area/base,1),osm_source=p['file'],credit=CREDIT,terms=TERMS,
            osm_credit='© OpenStreetMap contributors · https://www.openstreetmap.org/copyright · ODbL 1.0'))
    return out

def areas():
    import rasterio, rasterio.mask
    import yearbook
    land=island_map()
    to_wgs=pyproj.Transformer.from_crs(5316,4326,always_xy=True).transform
    villages={r['stad']:(fid,z) for fid,z,r in source('bygdir','bygdir')}
    out=[]; shapes={}
    items=list(source('land','bruksoki'))
    assert len(items)==7804
    with rasterio.open('fo-dtm.tif') as src:
        assert src.crs.to_epsg()==5316 and np.allclose(src.res,[10,10])
        for fid,z,t in items:
            if t['area_type']!='Grotbrot':continue
            no=int(t['feature_id'])
            assert z.is_valid and abs(z.area-t['Shape_Area'])<1 and no not in shapes
            shapes[no]=z
            p=z.representative_point()
            lon,lat=map(lambda x:round(x,6),to_wgs(p.x,p.y))
            assert z.contains(sh.Point(*pyproj.Transformer.from_crs(4326,5316,always_xy=True).transform(lon,lat)))
            name,isle_id=island(land,p)
            vals=rasterio.mask.mask(src,[z],crop=True,filled=False)[0].compressed()
            assert vals.size>0 and np.isfinite(vals).all()
            out.append(dict(site='FOQ-'+str(no),feature_id=no,fid=fid,area_type=t['area_type'],city=t['city'],
                municipality=t['municipality'],postal=int(t['zip']),island=name,oyggjar_fid=isle_id,
                epsg=5316,x=round(p.x,3),y=round(p.y,3),lon=lon,lat=lat,m2=round(z.area,1),
                cells=int(vals.size),low_m=round(float(vals.min()),1),median_m=round(float(np.median(vals)),1),
                high_m=round(float(vals.max()),1),map='fo-land.zip',terrain='fo-dtm.tif',credit=CREDIT,terms=TERMS))
    points=[[p['lon'],p['lat'],p['city'],'Faroe Islands','','','',p['site']] for p in out]
    _,changes,_=yearbook.spatial(points,[dict(code='FO',source_label='Faroe Islands')])
    for d in out:d['coarse']='miss' if d['site'] in changes else 'FO'
    # Explicit candidate tests. Distances to Bygdir map labels, not settlement edges.
    checks=[]
    for ref,no,place,note in [
        ('147.20',137,'Sørvágur','West component and height fit. The centroid is also north of the label.'),
        ('147.20',7120,'Sørvágur','East of the label and well above the reported height.'),
        ('150.08',9717,'Sund','Distance and height fit. The centroid lies almost due north, not clearly northwest.'),
        ('150.13',9716,'Tórshavn','Height close. Need the historic reservoir road end.'),
        ('151.14',140,'Oyri','Height and radial distance fit. The centroid is southeast of the label. Check the road and ownership.'),
        ('152.24',94,'Skálafjørður','Terrain falls below the reported range. Check the historical road junction.'),
        ('153.34',117,'Depil','The village-to-village line crosses the area. Height compatible. Seek a dated face plan.'),
        ('153.34',117,'Norðdepil','Same test from the northern label. Keep the sample attribution open.')]:
        d=next(r for r in out if r['feature_id']==no)
        z=shapes[no]
        vid,v=villages[place]
        c=z.centroid
        dx=c.x-v.x;dy=c.y-v.y
        checks.append(dict(row=ref,site=d['site'],label=place,bygdir_fid=vid,
            nearest_m=round(z.distance(v)),centroid_m=round(c.distance(v)),east_m=round(dx),north_m=round(dy),
            low_m=d['low_m'],high_m=d['high_m'],review=note,url=url(int(ref[:3])),credit=CREDIT,terms=TERMS))
    seg=sh.LineString([villages[v][1] for v in ('Depil','Norðdepil')])
    assert seg.crosses(shapes[117])
    return out,checks
def readings():
    s=sp.check_output(['pdftotext','-bbox','-f','145','-l','156',BULLETIN,'-'],stderr=sp.DEVNULL)
    doc=ET.fromstring(s)
    for i,p in enumerate(doc.findall('.//{*}page'),145):
        words=[(float(w.get('xMin')),float(w.get('yMin')),w.text) for w in p]
        if i==156:
            anchors=sorted((y,t) for x,y,t in words if x<190 and t.startswith('–'))
            limits=[213,280,450]
        else:
            anchors=sorted((y,t) for x,y,t in words if x<100 and 115<y<760 and re.fullmatch(r'[A-ZÁ]{2}\d+[WE]?',t))
            limits=[110,266,311,453,543]
        for n,(y,profile) in enumerate(anchors,1):
            end=anchors[n][0]-1 if n<len(anchors) else 760
            cells=[[] for _ in range(len(limits)+1)]
            for x,top,t in sorted(words,key=lambda t:(round((t[1]-y)/3),t[0])):
                if y-1<=top<end and not (i==156 and t=='Vestmanna-1'):
                    cells[bisect.bisect_right(limits,x)].append(t)
            vals=[' '.join(seq).strip() for seq in cells]
            assert vals[0]==profile, (i,n,vals)
            yield i,n,y,vals

# Table 1 (125). Contextual expansions St and Th are flagged. Leave uncertain codes alone.
CODES=dict(An='analcite',Ap='apophyllite',Ca='calcite',Ce='celadonite',Ch='chabazite',
    Cl='chlorite',Cld='chalcedony',Ed='epidote',Ep='epistilbite',Ga='garronite',Gi='gismondine',
    Gy='gyrolite',Ha='harmotome',He='heulandite',La='laumontite',Le='levyne',Me='mesolite (solid)',
    Mo='mordenite',Na='natrolite',Ok='okemite (as printed)',Op='opal',Ph='phillipsite',
    Pr='prehnite',Pu='pumpellyite',Qz='quartz',Sc='scolecite',Sm='smectites',St='stilbite (?)',
    Th='thomsonite (?)',**{'St*':'stellerite','Me*':'mesolite (hair-like)'})
QUARRIES={
 '146.05':'Sandvatn · north of Sandur','147.20':'West of Sørvágur','150.08':'NW of Sund',
 '150.11':'Lambafelli · high road','150.13':'Havnardalur · reservoir','150.17':'Djúpidalur · Eiði road',
 '150.22':'West of Funningur · fork','151.14':'South of Oyri','151.30':'Morskarnes · Nesá',
 '152.24':'Skálafjørður fork','153.03':'Klakkur · multiple quarries','153.34':'Norðdepil to Depil',
 '154.24':'North of Hvannasund','155.04':'South of Viðareiði'}
def names(text):
    tags=list(dict.fromkeys(re.findall(r'\b[A-Z][a-z]{1,2}\b\*?',text)))
    return ', '.join(CODES.get(t,t+' (?)') for t in tags if t not in {'As','No','To','All'})
def appendices():
    surface=[];cores=[]
    for i,n,y,cells in readings():
        ref=f'{i}.{n:02}'
        stamp=hashlib.sha256('|'.join(cells).encode()).hexdigest()
        loc=dict(row=ref,page=i,pdf_y=round(y,2),url=url(i),line_sha256=stamp)
        if i==156:
            start,end,ves,zone=cells
            cores.append(dict(**loc,well='Lopra-1/1A' if n<=18 else 'Vestmanna-1',
                base_m=int(start.replace('–','')),top_m=int(end.replace('–','')),vesicles=ves,
                codes=names(ves),zone=zone))
        else:
            profile,place,elevation,ves,frac,zone=cells
            assert ('quarr' in place.lower())==(ref in QUARRIES)
            surface.append(dict(**loc,profile=profile,quarry=QUARRIES.get(ref,''),height_m=elevation,
                vesicles=ves,fractures=frac,zone=zone,codes=names(ves+' '+frac)))
    return surface,cores

def figure():
    # Recover the printed symbols, not samples. Stroke and frame use the same PDF transform.
    from pypdf import PdfReader
    raw=PdfReader(BULLETIN).pages[119].get_contents().get_data()
    s=raw.decode('latin1').replace('\r','')
    if '\n' not in s:s=raw.decode('latin1').replace('\r','\n')
    assert '316.783 -149.63 -207.706 -125.408 re' in s and '179.618 -163.565 117.953 -34.144 re' in s
    out=[]
    for k,sub in enumerate(s.split('0.327 w')[1:],1):
        path=sub.split('\nh\n')[0]
        curves=[list(map(float,l.split()[:-1])) for l in path.splitlines() if l.endswith(' c')]
        assert len(curves)==4
        a,b,c,d=[v[-2:] for v in curves]
        x=(b[0]+d[0])/2
        y=-(a[1]+c[1])/2
        assert 6.0<d[0]-b[0]<6.3 and 6.0<a[1]-c[1]<6.3
        t=50+150*(x-109.077)/207.706
        salt=3*(y-149.630)/125.408
        box='A' if 165.249<x<205.31 and 157.469<y<214.563 else 'B' if 221.473<x<253.208 and 153.038<y<202.551 else ''
        out.append(dict(symbol=k,host='quartz',box=box,Th_C=round(t,1),NaCl_eq_wt_pct=round(salt,2),
            x_pt=round(x,4),y_up_pt=round(y,4),method='Fig. 2 vector centre estimate',
            locator='Konnerup-Madsen (2006) p. 120 Fig. 2 · stroke '+str(k),
            stroke_sha256=hashlib.sha256(path.encode()).hexdigest(),url=url(120)))
    assert len(out)==20
    return out

def fluid_summary():
    entries=[
        ('quartz','Aqueous · pooled','ice onset','≈ −32','°C',120,'Other ions suggested. No individual ion concentrations.'),
        ('quartz','Aqueous · pooled','final ice melt','−0.9 to −0.1','°C',120,'Two core levels combined.'),
        ('quartz','Aqueous · pooled','salinity','0.167–1.49','wt% NaCl equivalent',120,'Derived from final ice melting. Printed mean 0.62.'),
        ('quartz','Aqueous · pooled','homogenisation','94–150','°C',120,'Minimum temperatures under the paper’s interpretation.'),
        ('quartz','A','mean homogenisation','108','°C',120,'Proposed population. No assignment to a particular depth.'),
        ('quartz','B','mean homogenisation','141','°C',120,'Three clathrate indications. Volatile identity unconfirmed.'),
        ('calcite','Aqueous · few measurements','final ice melt','−0.7 to −0.2','°C',121,'Most inclusions on healed fractures, likely secondary.'),
        ('calcite','Aqueous · few measurements','salinity','0.33–1.16','wt% NaCl equivalent',121,'Derived. Figure 2 shows a field only.'),
        ('calcite','Aqueous · few measurements','homogenisation','101–186','°C',121,'Upper end possibly affected by stretching.'),
        ('both','Hydrocarbon','fluorescence','orange-yellow to green','',121,'No successful runs. No relative chronology resolved.'),
        ('both','Abstract','salinity','0.2–1.4','wt% NaCl equivalent',119,'Summary differs from the host-specific text.'),
        ('both','Abstract','liquid homogenisation','90–150','°C',119,'Summary excludes the high calcite tail.')]
    return [dict(host=h,population=g,property=a,value=v,unit=u,review=r,
        source='Konnerup-Madsen (2006)',page=p,url=url(p)) for h,g,a,v,u,p,r in entries]

def growth():
    chain=[
      ('Lopra-1 · 2380 m','Chlorite + calcite + quartz','apparently together','Vein rim in basalt. Relative timing tentative.',119),
      ('Lopra-1A · 3543 m','Calcite + quartz','apparently together','Irregular veins in lapilli tuff. Chlorite rim. Quartz rare.',119),
      ('Lopra · shallow','Chlorite, mesolite, scolecite','early set','No order among the three. A different first mineral below about 626 m describes depth zonation.',131),
      ('Lopra · branch A','Celadonite / chlorite → epistilbite → thomsonite → laumontite','order stated','Around 1200 m depth. Alternative to branch B.',131),
      ('Lopra · branch B','Celadonite / chlorite → epistilbite → laumontite → stilbite','order stated','Same interval. No single combined timeline.',131),
      ('Southern Sandoy','Stilbite or stellerite','late set','Regional account. No assignment to a particular quarry.',132)]
    return [dict(locality=w,minerals=a,relation=b,limit=c,page=p,url=url(p),
        study='Konnerup-Madsen' if p<123 else 'Jørgensen') for w,a,b,c,p in chain]

def outlines(parts):
    prop={t['feature_id']:t for t in parts}
    project=pyproj.Transformer.from_crs(5316,4326,always_xy=True).transform
    features=[]
    for _,poly,r in source('land','bruksoki'):
        if r['area_type']!='Grotbrot':continue
        p=prop[int(r['feature_id'])]
        shape=sh.transform(poly,project,interleaved=False)
        assert shape.is_valid and shape.contains(sh.Point(p['lon'],p['lat']))
        features.append(dict(type='Feature',id=p['site'],properties=p,geometry=sh.geometry.mapping(shape)))
    return dict(type='FeatureCollection',credit=CREDIT,terms=TERMS,features=features)

def build(put,table):
    parts,tests=areas()
    surface,cores=appendices()
    boundaries=outlines(parts)
    Path('../../Vugg-Faroes.geojson').write_bytes((json.dumps(boundaries,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    for d,f in zip(parts,boundaries['features'],strict=True):
        assert d['site']==f['id']
        put(d['site'],'FOQ',d['lon'],d['lat'],'Faroe Islands',d['island'],
            d['city']+' · quarry area '+str(d['feature_id']),'Mapped land use','','','Quarry',INPUTS['fo-gis.html'],'',
            file=d['map'],locator='Lendiskort · bruksoki · feature_id '+str(d['feature_id']),
            position='Interior point of a mapped area. Operating status, commodity and pit count unknown.',fo=d,foShape=f['geometry']['coordinates'])
    result=dict(terms=TERMS,credit=CREDIT,areas=parts,tests=tests,surface=surface,cores=cores,
        fluids=fluid_summary(),growth=growth(),symbols=figure(),well=INPUTS['fo-well.pdf']+'#page=7',east=url(92))
    for k,f in zip(FIELDS,FILES):
        if k!='community':table('Vugg-'+f+'.csv',result[k])
    del result['areas']
    return result

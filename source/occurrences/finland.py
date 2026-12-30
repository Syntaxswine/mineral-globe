"""Finland and Åland. Mine identity, extraction areas and the two distinct
scales of fluid chemistry have independent keys. No spatial identity joins.
"""
import json,math,re
from collections import defaultdict,Counter
from datetime import datetime,timezone
from pathlib import Path
from pyproj import Transformer,Geod
from shapely.geometry import Polygon,MultiPolygon
import xlrd
from inventory_inputs import INPUTS

P=Path('literature/finn')
def read(name):
    d=json.loads((P/name).read_bytes())
    assert 'error' not in d and not d.get('exceededTransferLimit')
    return d
def url(n,page=''):
    return INPUTS[(P/n).as_posix()]+(('#page='+str(page)) if page else '')
def xy(a):
    return (a['EASTING_EUREF'],a['NORTHING_EUREF'])
def clean(a):
    return {k:(v if v is not None else '') for k,v in a.items()}
def date(ms):
    return datetime.fromtimestamp(ms/1000,tz=timezone.utc).date().isoformat()
def position(f):
    return f['geometry']['x'],f['geometry']['y']
def inventory():
    # The commodity map omits whole classes. Reconcile both representations
    # against the unsplit mine service at the level of a full response feature.
    lookup=defaultdict(list)
    layers=read('layers.json')['layers']
    for group in layers:
        if not any(t['name']=='MINE_ID' for t in group.get('fields') or []):continue
        n=group['id']
        for f in read('mine%d.json'%n)['features']:
            a=f['attributes']
            lookup[(a['MINE_ID'],a['MINE_STATUS'])].append((n,group['name'],f))
    deposits=[]
    for f in read('fdrop.json')['features']:
        d=f['attributes']
        assert d['MINE_STATUS']
        deposits.append(dict(**clean(d),layer=2,query=url('fdrop.json')))
    DD={d['DEPOSIT_ID']:d for d in deposits}
    assert len(DD)==len(deposits)==225
    trans=Transformer.from_crs(4326,3067,always_xy=True)
    groups=defaultdict(list)
    rows=[]
    for n in (0,1):
        src='all%d.json'%n
        q=read(src)
        assert q['spatialReference']['latestWkid']==3067
        for f in q['features']:
            a=f['attributes']
            k=a['MINE_ID']
            status=a['MINE_STATUS']
            x,y=position(f)
            east,north=trans.transform(a['LON_WGS84'],a['LAT_WGS84'])
            offset=math.hypot(east-x,north-y)
            assert offset<.62 and math.dist(position(f),xy(a))<1
            refs=lookup.pop((k,status),[])
            assert all(feature==f for _,_,feature in refs)
            d=DD[a['DEPOSIT_ID']]
            assert d['NAME']==a['DEPOSIT_NAME']
            r=dict(**clean(a),region='Åland Islands' if k in ('168','230','242') else 'Finland',
                layer=n,query=url(src),thematic=' '.join(str(i) for i,_,_ in refs),
                service_x=x,service_y=y,utm_check_m=round(offset,3),deposit_offset_m=round(math.dist(xy(a),xy(d)),1),
                updated=date(a['DATE_UPDATED']),site='',decision='')
            groups[k].append(r)
            rows.append(r)
    assert not lookup and len(groups)==235 and len(rows)==238
    assert set(DD)=={r['DEPOSIT_ID'] for r in rows}
    for k,items in groups.items():
        done=[a for a in items if a['MINE_STATUS']!='Under development']
        assert len(done)<2
        if len(items)>1:
            assert {r['MINE_STATUS'] for r in items}=={'Closed','Under development'}
            for field in ['DEPOSIT_ID','LAT_WGS84','LON_WGS84','PRODUCTION','TOTAL_ORE_MINED']:
                assert len({a[field]for a in items})==1
        for r in items:
            if done:
                decision='Mine status' if r in done else 'Same mine ID · retain second status'
            elif r['PRODUCTION'] and float(r['TOTAL_ORE_MINED'].split()[0])>0:
                decision='Development · ore recorded · scale unresolved'
            else:
                r['decision']='Off map · development without demonstrated extraction'
                continue
            r['site']='GTK-'+k
            r['decision']=decision
    return rows,deposits

def heritage():
    # Geometry is that of the registered remains. A circle is often a
    # conventional symbol. Even multiple circles cannot locate the shafts.
    parts=read('axg7.json')['features']
    assert read('axterms.json')['licenseInfo']=='CC BY 4.0'
    base={257:('Grelsby · Lillö','Silver ore','Silver-ore workings over 80 m. Largest described trial cut about 10 × 5 m, water surface at about 3 m. No dated water level.'),
        1277:('Södö','Iron ore','Discovered 1835, operations from 1839. Four workings each summer in 1843–47. The powder cellar is a separate site, So 5.12.'),
        1648:('Haraldsby','Lime material','Approximately 50–100 extraction pits in two areas. Diameters about 4–10 m, depths up to 2 m. Mineral species unspecified.'),
        1827:('Söderby','','A cluster of lime pits. Extraction versus processing unresolved.'),
        676:('Önningeby','','Lime digging noted within a record describing other remains. No quarry boundary.'),
        1890:('Björsby','','Evidence of lime digging southwest of the recorded area. Do not locate it on that polygon.'),
        1542:('Österholmen','','Silver mine mentioned elsewhere on the island. The protected features are an oven and labyrinth. No tie to GTK-230.')}
    tr=Transformer.from_crs(3067,4326,always_xy=True)
    result=[]
    for f in parts:
        a=f['attributes'];oid=a['OBJECTID']
        label,material,note=base[oid]
        polygons=[Polygon(r) for r in f['geometry']['rings']]
        assert all(p.is_valid and not p.exterior.is_ccw for p in polygons)
        p=max(polygons,key=lambda p:p.area)
        point=p.centroid if p.contains(p.centroid) else p.representative_point()
        lon,lat=tr.transform(point.x,point.y)
        result.append(dict(site='AXH-'+str(oid) if material else '',record=oid,register=a['FornID'],label=label,
            material=material,observation=note,components=len(polygons),
            bounds=' | '.join(' '.join(f'{v:.2f}'for v in r.bounds)for r in polygons) if material else '',
            lat=round(lat,6) if material else '',lon=round(lon,6) if material else '',
            method='Interior of largest register component' if material else 'No extraction point assigned',
            source=url('axg7.json'),credit='Ålands landskapsregering · Fornminnen · CC BY 4.0'))
    return result

def leads():
    found=[]
    records=[]
    for n in ('axp0.json','axp1.json'):
        data=json.loads((P/n).read_bytes())
        for i,r in enumerate(data['features'],1):
            a=r['attributes']
            records.append(a['OBJECTID'])
            terms=sorted(set(re.findall(r'\b\w*(?:gruv|malmbryt|malmutvin|kalkgr|kalkutvin|täkt|stenbrott|stenbryt|kalkbrott)\w*',
                ' '.join(str(a[k] or '')for k in ('Text','Beskriv','Topografi')).lower())))
            if not terms:continue
            status='Context only · no independent location for extraction'
            if a['OBJECTID'] in (257,1277,1648):status='Mapped extraction area'
            elif a['OBJECTID'] in (1542,676,1827,1890):status='Reviewed separately · held'
            found.append(dict(register=a['FornID'],object_id=a['OBJECTID'],village=a['By_'] or '',
                matches=', '.join(terms),decision=status,feature_ordinal=i,source=url(n)))
    assert Counter(records)==Counter(read('axid.json')['objectIds'])
    assert len(records)==1870 and len(set(records))==1869
    return found

def nearest(rows,studies,table):
    geod=Geod(ellps='WGS84')
    original=[r for r in rows if r[3]=='Finland' and not r[7].startswith(('GTK-','NODD-','SYK-'))]  # NOTTO has its own distance table in suomi.py
    assert len(original)==92 and sum(r[7].startswith('EMD-')for r in original)==5
    pairs=[]
    for r in original:
        for a in studies['mines']:
            if not a['site'] or a['decision'].startswith('Same'):continue
            d=geod.inv(r[0],r[1],a['LON_WGS84'],a['LAT_WGS84'])[2]
            if d>2000:continue
            pairs.append(dict(site=a['site'],mine=a['MINE_NAME'],compare=r[7],other=r[2],distance_m=round(d,1),
                    note='Within 2 km · identity open · no merge or production sum'))
    studies['nearby']=sorted(pairs,key=lambda x:(x['distance_m'],x['site'],x['compare']))
    table('Vugg-Finland-nearby.csv',studies['nearby'])

def pampalo():
    book=xlrd.open_workbook(P/'pTable.xls')
    sheet=book.sheet_by_name('Summary of FI data')
    assert (sheet.nrows,sheet.ncols)==(489,31)
    names=sheet.row_values(4)
    assert names[:8]==['Sample','FIA','FI','Tm Ice','Tm Cla','T q3','Th carb','Salinity (FIA avg)']
    assert names[8:]==('Li B Na Mg S Cl K Ca Mn Fe Cu Zn As Br Rb Sr Ag Sb Cs Ba W Au Pb'.split())
    assert all(x=='(μg/g)'for x in sheet.row_values(5)[8:])
    groups=[]
    records=[]
    group=None
    sample=''
    for n in range(7,sheet.nrows+1):
        v=sheet.row_values(n-1)
        if all(t=='' for t in v):
            group=None
            continue
        if v[1]!='':
            if v[0]:
                assert v[0].startswith('PAM-')
                sample,sample_row=v[0],n
            assert sample and v[2]!='' and group is None
            fia=str(int(v[1])) if type(v[1])==float else v[1]
            group=dict(sample=sample,sample_row=sample_row,fia=fia,first_row=n,last_FI_row=n,count=0,
                mean_row='',sd_row='',salinities=[],salinity_review='')
            groups.append(group)
        assert group is not None
        if v[2]!='':
            assert type(v[2])==float and int(v[2])==v[2] and group['mean_row']==''
            assert all(type(t)==float or re.fullmatch(r'<\d+(?:\.\d+)?',t)for t in v[8:])
            group['count']+=1
            group['last_FI_row']=n
            if v[7] not in group['salinities']:group['salinities'].append(v[7])
            kind='FI'
        else:
            kind=v[0]
            assert kind in ('Average','SD') and not any(v[1:8])
            group['mean_row' if kind=='Average' else 'sd_row']=n
        records.append(dict(site='GTK-156',sheet=sheet.name,row=n,sample=sample,sample_row=sample_row,
            fia=fia,fia_row=group['first_row'],kind=kind,fi=int(v[2]) if v[2]!='' else '',
            **dict(zip(names[3:],v[3:])),element_units='μg/g',method='LA-ICPMS',source=url('pTable.xls'),
            doi='10.1016/j.chemgeo.2016.12.022'))
    for g in groups:
        z=g['salinities']
        g['salinity_review']='Different H values · hold' if len(z)>1 else 'One row' if g['count']==1 else 'Repeated H value'
        g['salinities']=' / '.join(map(str,z))
        assert bool(g['mean_row'])==bool(g['sd_row'])==(g['count']>1)
    assert len(groups)==58 and len(records)==418
    return records,groups

def thermal():
    # As printed. Strings preserve endpoint order and the single values.
    # Do not pair extremes across columns. Where two calibrations appear,
    # retain both rather than turning the two values into two populations.
    rows=[
     ('I','Breccia','P','57','22–48','-56.9 to -57.3','5.5–24.1','-30.5','','8.9–12.5','347–369',''),
     ('I','Breccia','PS','57','6–18','-57.1 to -57.8','19.6–29.7','-40.5 to -28.3','','16.1–19.2','160–252',''),
     ('I','Breccia','P-PS','59','5–30','-56.5 to -57.6','13.8–30.4','-42.0 to -27.3','9.3–15.2','8.1–15.8','205–335',''),
     ('I','Waning phase','P','61, 63','5–23','-56.7 to -59.7','19.4–28.3','-38.6 to -33.1','9.3–14.0','11.6–13.3','223–264',''),
     ('I','Young veins','P-PS','27, 28','7–25','-57.4 to -57.9','17.3–26.9','','17.7–19.8','16.4–17.1','181–233',''),
     ('II','Breccia','P-PS','57, 59','70–100','-56.4 to -57.3','-5.5 to 22.9','','','5.0–6.4','246–319',''),
     ('II','Waning phase','P','61, 63','80–90','-56.8 to -56.9','-3.5 to 3.6','','','','',''),
     ('IIIA','Breccia, waning phase, young veins','P-PS','27, 28, 57, 63','','','','-40.9 to -28.9','13.1–22.2','','145–252','189–248'),
     ('IIIB','Breccia, waning phase, young veins','S','27, 28, 57, 61, 63','','','','-45.2 to -32.2','19.8–22.5','','92–165','153–235')]
    names='type setting origin references CO2_vol_pct TmCO2_C ThCO2_C TmInitial_C ice_wt_pct_eq clathrate_wt_pct_eq ThLV_C ThTotal_C'.split()
    for i,vals in enumerate(rows,1):
        yield dict(area='Hirvilavanmaa',row=i,**dict(zip(names,vals,strict=True)),
            study='Hulkki & Keinänen · GTK Special Paper 44 (2007) · p. 147 Table 2',
            method='Fluid Inc. and Linkam THMS 600 stages · primarily vein quartz, no row-specific host key',
            limits='NaCl equivalent maxima per authors. ThTotal is halite dissolution. Parentheses retained as references.',
            source=url('g44.pdf',149),discussion=url('g44.pdf',150))

def observations():
    for site,form,what,reason,src,n,where in [
      ('GTK-156','Context','Euhedral quartz in low-strain boudin necks → later quartz veins',
       'The authors associate the earlier inclusions with mineralization. No crosswalk from these stages to individual PAM rows.',
       'pamp2.pdf',1,'Goldschmidt 2016 · 885'),
      ('GTK-156','Preliminary LA-ICPMS','Early Au about 300 ppb · late below 50 ppb',
       'Conference summaries cannot be assigned to particular cells or averaged together.','pamp2.pdf',1,'Goldschmidt 2016 · 885'),
      ('GTK-156','Preliminary LA-ICPMS','Oldest fluids up to 0.5 μg/g Au and 3,000 μg/g S',
       'A different summary. Higher individual values occur in the final workbook. The row selection is undocumented here.','pamp.pdf',1,'Nordic Geological Winter Meeting · S2.2.70'),
      ('AXH-1277','History','Trial mining in 1839 → summer operations in 1843–47',
       'The local history estimates about 1,700 tons of ore. Ton convention unspecified. No production per pit.','swe.pdf',20,'Swedish Finn Historical Society · vol. 13 no. 4'),
      ('AXH-1277','Texture','Pegmatites cut the ore zone',
       'Most crosscutting bodies lack magnetite. This contact alone cannot establish where the iron came from.','mag.pdf',3,'Laurén 1969 · p. 109'),
      ('AXH-1277','Preferred model','Earlier axial fabric → magnetite grains aligned with it',
       'An alternative has continuing deformation during pegmatite growth. Neither assigns a pit.','mag.pdf',6,'Laurén 1969 · p. 112'),
      ('AXH-1277','Interpretation','Biotite → magnetite in pegmatites',
       'The author favours a host-rock source for iron. This is distinct from the magnetite ore.','mag.pdf',8,'Laurén 1969 · conclusions 2–4'),
      ('Hirvilavanmaa','Replacement','Amphibole → talc and chlorite',
       'An early alteration stage. The products are unordered.','g44.pdf',145,'p. 143 · hydrothermal alteration'),
      ('Hirvilavanmaa','Crosscutting','Quartz breccias → late quartz veins',
       'The relative order does not date each inclusion.','g44.pdf',143,'p. 141 · intersecting veins'),
      ('Hirvilavanmaa','Replacement','Pyrite → hematite',
       'Local partial replacement. No deposit-wide ordering implied.','g44.pdf',146,'p. 144 · discussion of Fig. 4c'),
      ('Hirvilavanmaa','Unresolved','Late carbonate and late quartz veins',
       'The source leaves their relative timing open.','g44.pdf',146,'p. 144 · late carbonatization')]:
        yield dict(site=site,type=form,observation=what,limit=reason,locator=where,source=url(src,n))

def solids():
    for c,context,ti,v,cr in [
        (1,'Ore · western pit · west wall','0.03','0.001','<0.001'),
        (2,'Ore · western pit · north wall','0.02','0.002','<0.001'),
        (3,'Ore · middle pit · dump','0.10','0.016','<0.001'),
        (8,'Pegmatite · eastern pit · dump','0.24','0.037','<0.001')]:
        yield dict(site='AXH-1277',column=c,material=context,Ti_pct=ti,V_pct=v,Cr_pct=cr,
            basis='Solid magnetite separates · Table 1 selected elements · no fluid analysis',
            locator='Laurén 1969 · p. 109 · Södö',source=url('mag.pdf',3))

def boundaries(mines,areas):
    from shapely.geometry import shape,Point,LineString
    from shapely.strtree import STRtree
    layer=read('municipal.json')['features']
    shapes=[shape(f['geometry']) for f in layer]
    assert len(layer)==308
    tree=STRtree(shapes)
    sites=[(r['site'],Point(r['service_x'],r['service_y']))for r in mines if r['site']and not r['decision'].startswith('Same')]
    tr=Transformer.from_crs(4326,3067,always_xy=True)
    sites.extend((r['site'],Point(*tr.transform(r['lon'],r['lat'])))for r in areas if r['site'])
    assert read('hojd.json')['layers'][12]['name']=='5 m höjdkurva'
    for site,p in sites:
        idx=tree.query(p,predicate='within')
        assert len(idx)<=1
        j=idx[0] if len(idx) else tree.nearest(p)
        prop=layer[j]['properties']
        z=dict(site=site,relation='Inside' if len(idx) else 'Nearest only',municipality=prop['name'],code=prop['kunta'],
            boundary_m=round(p.distance(shapes[j].boundary),1),easting=round(p.x,3),northing=round(p.y,3),
            source=url('municipal.json'),contour_id='',ring_test='',contour_distance_m='',contour_query='',
            low_1m='',low_2m='',low_query='')
        k=site.split('-')[1]
        if site in ('GTK-242','GTK-230','GTK-168'):
            src='contour'+k+'.json'
            rings=[(LineString(path),f['attributes']['OBJECTID']) for f in read(src)['features']for path in f['geometry']['paths']]
            assert all(r.is_ring for r,_ in rings)
            line,oid=min(rings,key=lambda x:x[0].distance(p))
            low='low'+k+'.json'
            pixel={r['layerId']:r['attributes']['UniqueValue.Pixel Value']for r in read(low)['results']}
            z.update(contour_id=oid,ring_test='Inside' if Polygon(line).contains(p) else 'Outside',
                contour_distance_m=round(line.distance(p),1),contour_query=url(src),
                low_1m=pixel[0],low_2m=pixel[32],low_query=url(low))
        yield z

def build():
    m,d=inventory()
    r,g=pampalo()
    areas=heritage()
    return dict(mines=m,deposits=d,areas=areas,boundaries=list(boundaries(m,areas)),leads=leads(),pampalo=r,groups=g,
                lapland=list(thermal()),history=list(observations()),magnetite=list(solids()))

def register(put,table):
    data=build()
    for k,items in data.items():table('Vugg-Finland-'+k+'.csv',items)
    for a in data['mines']:
        site=a['site']
        if not site or a['decision'].startswith('Same'):continue
        name=a['MINE_NAME']
        products=[re.sub(r' [\d.]+ t$','',s.strip()).capitalize()for s in a['PRODUCTION'].split(',') if s]
        main=a['MAIN_COMMODITY_MINED'].capitalize()
        other=', '.join(p for p in products if p!=main)
        put(site,'GTK',a['LON_WGS84'],a['LAT_WGS84'],a['region'],a['DEPOSIT_NAME'],name,a['MINE_STATUS'],
            main,other,a['MINING_ACTIVITY_TYPE'],a['LINK_TO_DATABASE'],a['PRODUCTION'] or main,
            locator=f"MinesDepositsJS · layer {a['layer']} · OBJECTID {a['OBJECTID']} · MINE_ID {a['MINE_ID']}",
            file=(P/('all'+str(a['layer'])+'.json')).as_posix(),position='GTK mine point · WGS84',
            aliases=a['MINE_ALTERNATIVE_NAMES'],references='GTK Open License CC Attribution 4.0 · Mineral Deposits and Exploration',fi=site)
    for a in data['areas']:
        if not a['site']:continue
        put(a['site'],'AXH',a['lon'],a['lat'],'Åland Islands','Åland',a['label'],'Historic remains',
            a['material'],'','Extraction area',a['source'],a['material'],locator='Fornminnen · '+a['register'],
            position=a['method'],references=a['credit'],file=(P/'axg7.json').as_posix(),fi=a['site'])
    return data

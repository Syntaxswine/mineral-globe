"""Afghan survey records, imagery cells and pegmatite evidence. Never assign an ASM count to a named producer."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from inventory_inputs import INPUTS

OFR='af-of02-110.xls'
ASM='https://doi.org/10.5066/P9CCXO7R'
ROOT=Path('../..')
CODES=dict(x.split(':') for x in ('Au:Gold Ag:Silver Cu:Copper Be:Beryllium Ta:Tantalum Nb:Niobium Sn:Tin Li:Lithium '
    'Cs:Caesium Rb:Rubidium Zn:Zinc Fe:Iron Pb:Lead Hg:Mercury Mn:Manganese Mica:Mica Mbl:Marble Lst:Limestone '
    'Cly:Clay CLY:Clay COA:Coal Hal:Halite Gar:Garnet Gyp:Gypsum Qtz:Quartz GEM:Gemstones Bri:Brine Bri?:Brine? '
    'Arag:Aragonite Fld:Feldspar Serp:Serpentine Peat:Peat Ba:Barite Tlc:Talc COLL:Collectibles Dol:Dolomite').split())
CODES.update(SDG='Sand and gravel',Mg='Magnesium or magnesite')
PRODUCTION={746:('1940','24.5'),763:('1971','48')}

def dd(v,suffix):
    if not re.fullmatch(r'\d{2}-\d{2}(-\d{2})?'+suffix,v.strip()):return None
    parts=list(map(int,v.strip()[:-1].split('-')))
    if max(parts[1:])>=60:return None
    return sum(n/60**j for j,n in enumerate(parts))

def decision(i,r):
    # p. 4 notice. Extend the omission to unmarked rows citing only that book.
    if '*' in str(r[0]) or ('Bowersox and Chamberlin' in r[14] and ';' not in r[14]):
        return 'publication notice' if '*' in str(r[0]) else 'book only'
    if i==266:return 'cross-reference only'
    if i not in PRODUCTION:
        if i in (290,585):return 'activity label only'
        if not re.search('mine|mining|produc',r[8],re.I):return 'no explicit production status'
        if 'potential' in r[8].lower():return 'potential only'
        if '?' in r[8] and i!=344:return 'questioned by source'
    if 'field' in str(r[0]).lower():return 'field only'
    if any(k in r[4]+r[5] for k in (';', ' to ',',')):return 'range or multiple locations'
    if not r[4] or not r[5]:return 'no position'
    if not all(isinstance(n,float) for n in r[-2:]):return 'no decimal check'
    for val,suffix,n in zip(r[4:6],'NE',r[-2:]):
        check=dd(val,suffix)
        if check is None:return 'parse review'
        if abs(check-n)>.0005001:return 'coordinate conflict'
    return 'mapped'

def history(put,table):
    import xlrd
    import pyogrio
    import shapely as sh
    wb=xlrd.open_workbook(OFR)
    sheet=wb.sheet_by_name('Sheet1')
    assert sheet.nrows==1091 and sheet.ncols==17 and sheet.cell_value(1,8)=='Status'
    data=[]
    polygons=[]
    meta,_,geom,cols=pyogrio.raw.read('/vsizip/'+Path('ne-admin1.zip').resolve().as_posix(),columns=['iso_3166_2','name'])
    assert meta['crs']=='EPSG:4326'
    for b,(code,prov) in zip(geom,zip(*cols)):
        if code and code.startswith('AF-'):polygons.append((sh.from_wkb(b),prov))
    assert polygons
    for i in range(7,sheet.nrows+1):
        r=sheet.row_values(i-1)
        if not r[0] or i in [32,828]:continue
        d=decision(i,r)
        allowed=d not in ('publication notice','book only')
        name=str(int(r[0])) if isinstance(r[0],float) else re.sub(r' *[\r\n]+',' ',r[0]).strip()
        uid='AFG-'+str(i) if d=='mapped' else ''
        material=refs=region=''
        if uid:
            y,x=r[15:]
            point=sh.Point(x,y)
            region=next((label for p,label in polygons if p.contains(point)),'')
            if not region:
                uid=''
                d='outside generalized country'
        if uid:
            material=', '.join(CODES[k] for k in r[6].split())
            refs=r[14].strip()
            evidence=r[8].strip()
            if i in PRODUCTION:
                year,t=PRODUCTION[i]
                assert year in r[13] and t+' t of mica were mined' in r[13]
                evidence=f'{t} t mica mined in {year} · comment overrides occurrence-only screen'
            af=dict(row=i,reported=r[8],context=region,minerals=r[11].strip(),
                    bounds=r[4]+' / '+r[5],note=evidence if i in PRODUCTION else '')
            put(uid,'AFG',x,y,'Afghanistan',r[3],name,evidence,material,'','',INPUTS[OFR],r[6],
                file=OFR,locator='Orris & Bliss (2002) · Sheet1 row '+str(i),aliases=r[1].strip(),
                position='Regional reference only · accuracy unknown · 1:1,000,000 or smaller scale',
                locality=r[2],deposit=r[7],rocks=r[10],references=refs,af=af)
        a=r if allowed else ['']*17
        year,t=PRODUCTION.get(i,('',''))
        data.append(dict(row=i,decision=d,site=uid,name=name if allowed else '',district=a[2],province=a[3],
            latitude=a[4],longitude=a[5],decimal_latitude=a[15],decimal_longitude=a[16],
            status=a[8],codes=a[6],legend=material,year_mined=year,mica_tonnes=t,
            boundary_context=region,references=a[14],source=INPUTS[OFR]))
    assert len(data)==1079
    table('Vugg-Afghanistan.csv',data)
    return data

def imagery(table):
    import pyogrio,shapely as sh
    from pyproj import Transformer
    # File record number (one-based) is stable within this release. OBJECTID repeats even within districts.
    meta,ids,geo,cols=pyogrio.raw.read('afgrid.shp',return_fids=True)
    raw=json.loads(Path('af-wfs.json').read_bytes())
    fields='OBJECTID Commodity Confidence Year Province District Commodity2 Con2 Mine_Count'.split()
    assert list(meta['fields'])==fields and meta['crs']=='EPSG:32642'
    assert len(geo)==len(raw['features'])==1069
    to=Transformer.from_crs(32642,4326,always_xy=True)
    result=[]
    groups=defaultdict(list)
    for i,(blob,f,vals) in enumerate(zip(geo,raw['features'],zip(*cols)),1):
        assert ids[i-1]==i-1 and f['id'].endswith('_v4.'+str(i))
        attrs=f['properties']
        assert attrs==dict(zip(fields,('' if v is None else v for v in vals)))
        poly=sh.from_wkb(blob)
        assert poly.is_valid and abs(poly.area-1e6)<.01 and abs(poly.length-4000)<.01
        corners=[list(to.transform(*v)) for v in poly.exterior.coords]
        assert len(corners)==5 and len(f['geometry']['coordinates'])==1
        assert sh.hausdorff_distance(sh.Polygon(corners),sh.geometry.shape(f['geometry']))<1e-7
        x,y=poly.centroid.coords[0]
        record=dict(row=i,cell='',paired_row='',differences='',easting=x,northing=y,
                    **attrs,ring=json.dumps(corners,separators=(',',':')),feature=f['id'],source=ASM)
        result.append(record)
        groups[round(x),round(y)].append((record,poly))
    assert len(groups)==1013
    for g in groups.values():
        assert 1<=len(g)<=2
        for row,poly in g:
            row['cell']='ASM-'+str(g[0][0]['row'])
            if len(g)==1:continue
            other,shape=next(t for t in g if t[0]!=row)
            assert sh.hausdorff_distance(poly,shape)<.001
            row['paired_row']=other['row']
            row['differences']=' / '.join(f for f in fields if other[f]!=row[f]) or 'same attributes'
    table('Vugg-Afghanistan-grid.csv',result)
    with ZipFile(ROOT/'Afghanistan-grid.zip','w') as z:
        manifest='DeWitt et al. · USGS ASM version 4 · CC0 · '+ASM+'\nUnmodified shapefile and WFS response. Cell reference is derived.\n'
        for name in [f'afgrid.{ext}' for ext in ['shp','shx','dbf','prj','cpg','sbn','sbx']]+['af-wfs.json']:
            b=Path(name).read_bytes()
            z.writestr(ZipInfo(name,(2026,12,25,0,0,0)),b,compress_type=ZIP_DEFLATED)
            manifest+='\n'+name+'\n'+INPUTS[name]+'\nSHA-256 '+hashlib.sha256(b).hexdigest()+'\n'
        z.writestr(ZipInfo('SOURCES.txt',(2026,12,25,0,0,0)),manifest.encode())
    # The globe uses the first footprint only for coincident outlines. The CSV retains every original ring.
    return [[v['row'],v['cell'],round(v['easting'],3),round(v['northing'],3),v['Commodity'],v['Confidence'],v['Year'],
             v['Province'],v['District'],v['Commodity2'],v['Con2'],v['Mine_Count'],v['differences'],
             [[round(x,7),round(y,7)] for x,y in json.loads(v['ring'])[:4]]] for v in result]

NIL='https://www.pgi.gov.pl/images/stories/przeglad/2010rok/pg_2010_05_17.pdf'
LON='https://rruff.geo.arizona.edu/doclib/am/vol71/AM71_396.pdf'
RAMAN='https://doi.org/10.1016/j.saa.2010.08.054'
FIELDS=['CO2 Th (°C)','CO2 density (g/cm³)','Liquid Th (°C)','NaCl (wt%)','Liquid density (g/cm³)','Corrected T (°C)','Corrected P (kbar)']
RATIOS=['Vm (cm³/mol)','Density (g/cm³)','H2O','CO2','NaCl']

def nilaw():
    # Indexed table cells, decimal commas intact. Parenthesized minimum in T2 is a distinct observation.
    result=[]
    for k,(n,raw,mix) in enumerate([
        (10,'27,4 0,67 261 5,4 0,83 420 1,35','30,5 0,62 0,939704 0,028376 0,03192'),
        (15,'27,1 0,68 252 5,8 0,85 370 1,23','30,5 0,62 0,940583 0,027355 0,032062'),
        (2,'27,8 0,66 255 6,3 0,85 371 1,16','30,5 0,63 0,935336 0,036936 0,029528'),
        (17,'27,2 0,68 271 5,8 0,82 430 1,44','30,5 0,63 0,932863 0,037710 0,029428'),
        (3,'27,0 0,69 240–250 4,9 0,85 323/334 1,08/1,12','47,8 0,50 0,750731 0,225132 0,024138'),
        (12,'27,3 0,67 240–250 4,7 0,85 300/312 0,81/0,86','')
    ]):
        fia=['I','II','III','IV'][k%4]
        host='Green spodumene' if k<4 else 'Kunzite'
        for tn,labels,values in [(1+(k>=4),FIELDS,raw),(3+(k>=4),RATIOS,mix)]:
            if not values:continue
            page=422 if tn==1 else 423
            cells=values.split()
            assert len(cells)==len(labels)
            total=sum(Decimal(s.replace(',','.')) for s in cells[2:]) if tn>2 else ''
            for j,(label,value) in enumerate(zip(labels,cells)):
                note=''
                if tn>2 and j>=2:note='Calculated · header % mol, components sum near 1. Original scale retained.'
                if tn==2 and j==2 and fia=='II':
                    value+=' (minimalna 238)'
                    note='Range plus stated minimum.'
                if tn==2 and j==5:note='Paired values retained. Table maximum 334, p. 424 text gives 314.'
                if tn<=2 and j==3:note='Table header wt%. Prose discusses NaCl equivalent. Not a dissolved chloride assay.'
                kind=('calculated ratio' if j>=2 else 'derived property') if tn>2 else (
                    'corrected estimate' if j>=5 else 'microthermometry' if j in (0,2) else 'derived property')
                result.append(dict(host=host,FIA=fia,inclusions=n,table=tn,page=page,column=j+2,
                    field=label,value=value,kind=kind,component_sum=str(total),note=note,
                    access='Indexed table text · visual check pending',url=NIL+'#page='+str(page-415)))
    return result

def studies():
    facts=[
        ('Kulam','Material','Spodumene, beryl, quartz and tourmaline','p. 397 · samples','Museum and dealer material. No unique pocket or working assigned.',LON+'#page=2'),
        ('Kulam','Substrate','Early spodumene and microcline support later pocket kunzite','p. 397 · paragenesis','London cites Rossovskii et al. (1978). Kunzite is another generation of spodumene.',LON+'#page=2'),
        ('Kulam','Encrustation','Beryl, quartz and tourmaline overgrow kunzite','pp. 397, 400 · paragenesis and isochores','Reported by London after Rossovskii et al. Partial overlap possible. No order within the coatings.',LON+'#page=5'),
        ('Kulam','Freezing-point depression','0.9–7.9 wt% NaCl equivalent · mean 3.7','p. 398 · Fig. 3A and accompanying text','Most inclusions. Pooled result, no assignment to a particular grain.',LON+'#page=3'),
        ('Kulam','Opened cavities · EDS','Quartz, albite, cookeite, pollucite, cassiterite and a Ca–Ta oxide','pp. 398–399 · Fig. 4','Daughter solids in spodumene and beryl. Microlite versus rynersonite unresolved. No dissolved concentrations.',LON+'#page=4'),
        ('Kulam','Crosscutting','Planes with few or no crystals cut the crystal-rich inclusions','p. 400 · crystal-rich aqueous inclusions','Spodumene and beryl. Earlier inclusions modified, primary origin tentative.',LON+'#page=5'),
        ('Kulam','Inferred sequence','Quartz, albite and oxides → pollucite → cookeite and other phases','p. 400 · sequential populations','London infers a pocket sequence from changing daughter assemblages. Separate from the observed encrustations.',LON+'#page=5'),
        ('Kulam','Quartz textures','Low-salinity clusters at bases, more saline fractures towards tips','p. 399 · Fig. 4H–I','Fracture fluid need not represent growth at the tips.',LON+'#page=4'),
        ('Nilaw','Relative age','Primary two-phase groups and later inclusions in microfractures','pp. 421–422 · Figs. 5, 8 and text','No imposed sequence across FIA numbers. Halite tentative.',NIL+'#page=7'),
        ('Nilaw','Heating and freezing','Nikon ECLIPSE E600 with LINKAM THMSG600','p. 419 · instrumentation','Tables 1–4 summarize groups. No single-inclusion results reconstructed.',NIL+'#page=4'),
        ('Nilaw','Raman · published assignment','2350 cm⁻¹ · CO₂ / N₂','Abstract · PMID 20884283','Ambiguous assignment preserved. No ratio or FIA attribution.',RAMAN),
        ('Nilaw','Raman · published assignment','2550 cm⁻¹ · H₂S','Abstract · PMID 20884283','Qualitative, not evidence for a particular sulfate or sulfide concentration.',RAMAN),
        ('Nilaw','Raman · published assignment','2900 cm⁻¹ · C₂H₆–CH₃','Abstract · PMID 20884283','Organic or fluid inclusions. Do not assign to a numbered FIA.',RAMAN)
    ]
    return [dict(locality=loc,method=m,finding=f,locator=at,qualification=q,url=u,access=
        'Abstract' if u==RAMAN else 'Indexed text and captions · visual check pending') for loc,m,f,at,q,u in facts]

def register(put,table):
    decisions=history(put,table)
    cells=imagery(table)
    fluids=nilaw()
    events=studies()
    table('Vugg-Nilaw.csv',fluids)
    table('Vugg-Kulam-Nilaw.csv',events)
    return dict(grid=cells,fluids=fluids,events=events,decisions=Counter(t['decision'] for t in decisions))

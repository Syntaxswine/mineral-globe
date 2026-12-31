"""Independent labels, point containment and non-spatial yearbook evidence.
Run from source/occurrences. No town-centre geocoding or automatic same-name joins.
"""
import island_licences
import csv, hashlib, json, ivigtut, latvia
from collections import Counter, defaultdict
from pathlib import Path
from inventory_inputs import INPUTS
from kukulbey import aliases,base as country_folder

catalog='yb22.json'
metadata='2024_MYBv3_metadata.xml'
source='2024MYBv3_Facilities_table.csv'
units='ne-units.zip'
folder=Path('literature/greenland')
doi='https://doi.org/10.5066/P1KEQASH'
import survey_coasts, britpits
import druk,sava,adria,tatry,carpath,sary,turgai,veld,forge
import manto
import orebody
import tarn
import rutile
import naito,anas,paro,qin,kalba,baksan,waikato,kachin,fjord,erz,kafubu
import belgium,nemunas,maus,reef_sites,pipe_sites
import austrian
import wit
import tanami
import matra
import tanzania_sites
import grove
import rift
import ghat
import pamir
import terrace
import emirates
placements={**manto.PLACE,**orebody.PLACE,**tarn.PLACE,**rutile.PLACE,**grove.PLACE,**rift.PLACE,**ghat.PLACE,**pamir.PLACE,**terrace.PLACE,**emirates.PLACE,**wit.PLACE,**austrian.PLACE,**tanami.PLACE,**matra.PLACE,**tanzania_sites.PLACE,**pipe_sites.PLACE,**reef_sites.PLACE,**maus.PLACE,**nemunas.PLACE,**belgium.PLACE,**naito.PLACE,**anas.PLACE,**paro.PLACE,**qin.PLACE,**kalba.PLACEMENTS,**kafubu.PLACE,**erz.PLACE,**fjord.PLACE,**kachin.PLACE,**waikato.PLACE,**baksan.PLACEMENTS,**forge.PLACEMENTS,**veld.PLACEMENTS,**turgai.PLACEMENTS,**sary.PLACEMENTS,**carpath.PLACEMENTS,**tatry.PLACEMENTS,**adria.PLACEMENTS,**sava.PLACEMENTS,**druk.PLACEMENTS,**britpits.PLACED,**survey_coasts.MATCHES,'KGZ0018':'KTR-1','FJI0004':'PAC-7','SLB0002':'SB-1','GRL0001':'GL-1','GRL0003':'GL-2',**latvia.placements,**island_licences.PLACEMENTS}
# Local codes are deterministic and only link within this edition.
fields={
 'entry':'Global Entry','facility':'USGS Facility ID','country':'Country (Short Form) or Locality',
 'name':'Facility Name','status':'Facility Status','currentness':'Currentness Date',
 'group':'Level 1 (Commodity Group)','commodity':'Level 2 (Commodity)','type':'Level 3 (Type)',
 'phase':'Level 4 (Phase)','form':'Level 5 (Form)','descriptor':'Descriptor','note':'Commodity Footnote',
 'place':'Location Description','location_notes':'Location Notes','location_footnote':'Location Footnote',
 'division_type':'First-Level Administrative Division Type','division':'First-Level Administrative Division Name',
 'operator':'Major Operating Company'}
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def lookup():
    with (country_folder/'country-list.csv').open(encoding='utf-8-sig') as f:
        names={v['Name']:v['Code'] for v in csv.DictReader(f)}
    return {**names,**aliases,"Cote d'Ivoire":'CI','Republic of Korea':'KR','North Korea':'KP',
            'Reunion':'RE','Kosovo':'XK'}
def entries():
    meta=json.loads(Path(catalog).read_bytes())
    assert meta['id']=='6a8490171ba49b3133cd8055' and doi in meta['citation']
    for path in [source,metadata]:
        info,=[v for v in meta['files'] if v['name']==path]
        assert info['url']==INPUTS[path] and info['size']==Path(path).stat().st_size
        assert info['checksum']=={'type':'MD5','value':hashlib.md5(Path(path).read_bytes()).hexdigest()}
    codes=lookup()
    rows=[];snap=digest(source)
    groups=defaultdict(list)
    with open(source,encoding='utf-8-sig',newline='') as f:
        for i,v in enumerate(csv.DictReader(f),2):
            if v['Feature Type']!='Mines and Quarries':continue
            assert v['Publication Year']=='2024'
            row={k:v[key] for k,key in fields.items()}
            assert not any(val.lstrip().startswith(('=','+','@','-')) for val in row.values())
            id=row['facility']
            row.update(code=codes[row['country']],record=i,site=placements.get(id,''),source=doi,sha256=snap)
            rows.append(row)
            groups[id].append(row)
    assert len(rows)==len({r['entry'] for r in rows})==7964 and len(groups)==6380
    for group in groups.values():
        assert all(len({r[k].casefold() for r in group})==1 for k in ['country','name','place'])
    return rows

def link(file,page):
    return INPUTS[(folder/file).as_posix()]+'#page='+str(page)
def register(put,table):
    gl=[]
    by_facility=defaultdict(list)
    for r in entries():
        if r['site']:by_facility[r['facility']].append(r)
    def add(key,facility,name,file,page,locator,x,y,raw,product,position,evidence,other=''):
        data=by_facility[facility]
        assert [v['site'] for v in data]==[key]*len(data)
        status=data[0]['status']+' · 2024 yearbook' if data else 'Historical working'
        ref=link(file,page)
        item=dict(site=key,name=name,commodity=product,facility=facility,
                  yearbook_entries=' | '.join(v['entry'] for v in data),status=status,
                  longitude=x,latitude=y,as_published=raw,position=position,locator=locator,url=ref,
                  qualification=evidence,related=other,file=(folder/file).as_posix(),sha256=digest(folder/file))
        gl.append(item)
        put(key,'GL',x,y,'Greenland','',name,status,product,'','',ref,product,
            file=item['file'],locator=locator,position=position,sourceRow=page,gl=item)
    add('GL-1','GRL0001','White Mountain · Qaqortorsuaq','white.pdf',42,
        'Hudson Resources (2015) • EIA • White Mountain project • PDF pp. 10, 42',
        round(-(52+10/60),6),66+33/60,'66°33′N, 52°10′W','Feldspar',
        'Approximate anorthosite project position, rounded to minutes.',
        'USGS names Qaqortorsuaq and cites the Hudson project. Its Kujalleq label conflicts with the mapped west coast location. Keep both statements. No pit outline or current activity inferred.')
    add('GL-2','GRL0003','Aappaluttoq · ruby and pink sapphire','geus18.pdf',80,
        'GEUS 2018/25 • field account §4.2.1 • PDF p. 80, compare Table 1 p. 11',
        -50.32063,63.01067,'63,01067 N / 50,32063 W','Ruby, Pink sapphire',
        'Published field locality for Aappaluttoq. Several samples share it.',
        'The 2024 yearbook records two gemstone products under one ID. The project EIA links Aappaluttoq to Qeqertarsuatsiaat. Mineral chemistry in ruby does not establish fluid chemistry.',link('ruby.pdf',6))
    add('GL-3','','Ivigtut · Ivittuut','iv99.pdf',9,
        'Pauly & Bailey (1999) p. 8 • host granite. GGU 91/4 p. 4 • historic open pit',
        -48.183333,61.2,'61°12′N, 48°11′W','Cryolite',
        'Deposit area only. GGU 91/4 gives 61°14′N, 48°10′W for the pit, outside the mapped coastline. Pit location unresolved.',
        'Pauly & Bailey pp. 5 and 8 report 133 tons extracted in 1856 and galena recovered at the Copenhagen refinery in 1937–64. GGU dates regular mining from 1858 with interruptions until 1987.',link('iv91.pdf',6))
    import footprint_cases
    footprint_cases.register(put)
    latvia.register(put,table,entries())
    table('Vugg-Greenland.csv',gl)
    table('Vugg-Ivigtut.csv',ivigtut.groups())

def spatial(rows,world):
    import pyogrio,shapely as sh
    meta,_,geom,columns=pyogrio.raw.read('/vsizip/'+Path(units).resolve().as_posix(),
        columns=['GEOUNIT','GU_A3','ISO_A2_EH'])
    assert meta['crs']=='EPSG:4326' and len(geom)==298
    labels={r['source_label']:r['code'] for r in world if r['source_label']}
    targets={r['code'] for r in world}
    pts=sh.points([r[:2] for r in rows])
    tree=sh.STRtree(pts)
    hits=defaultdict(list)
    for shape,attr in zip(sh.from_wkb(geom),zip(*columns)):
        d=dict(zip(meta['fields'],attr))
        if not sh.is_valid(shape):shape=sh.make_valid(shape)
        for i in tree.query(shape,predicate='contains'):
            hits[int(i)].append((d['ISO_A2_EH'],d['GU_A3'],d['GEOUNIT']))
    changes={};review=[];counter=Counter()
    for i,r in enumerate(rows):
        match=hits.get(i,[])
        label=labels.get(r[3],'')
        iso=match[0][0] if len(match)==1 and match[0][0] in targets else ''
        counter[iso]+=1
        if iso and label==iso:continue
        changes[r[7]]=iso
        reason='no interior match' if not match else 'several units' if len(match)>1 else 'unlisted unit' if not iso else 'source has no single label' if not label else 'different label'
        review.append(dict(id=r[7],name=r[2],source_country=r[3],source_code=label,
                           longitude=r[0],latitude=r[1],point_code=iso,reason=reason,
                           units=' | '.join(' / '.join(h) for h in match)))
    return counter,changes,review

def build(rows,table):
    from kukulbey import coverage
    visible=[r for r in rows if not r[7].startswith(('BC-','ON-','NODD-'))]
    world=coverage(visible)
    assert world[-1]['code']=='XK'
    count,changes,review=spatial(visible,world)
    yb=entries()
    by_area=defaultdict(list)
    for d in yb:by_area[d['code']].append(d)
    for r in world:
        code=r['code'];blocks=by_area[code]
        ids={b['facility'] for b in blocks}
        placed={b['facility'] for b in blocks if b['site']}
        r.update(reference='Natural Earth supplemental unit' if code=='XK' else 'country-list',
                 point_records=count[code],yearbook_ids=len(ids),yearbook_rows=len(blocks),
                 placed_ids=len(placed),unplaced_ids=len(ids-placed))
    assert sum(r['point_records'] for r in world)+count['']==len(visible)
    assert sum(r['yearbook_ids'] for r in world)==6380
    table('Vugg-country-coverage.csv',world)
    table('Vugg-point-review.csv',review)
    table('Vugg-Yearbook.csv',yb)
    keys=[*fields,'code','record','site']
    return dict(islandReviews={r['facility']:r for r in island_licences.reviews()},ignExceptions=[t for t in review if t["id"].startswith("IGN-")],latvia=latvia.notes(),ivigtut=ivigtut.groups(),world=world,pointChanges=changes,pointUnassigned=count[''],
                yearbook=dict(keys=keys,rows=[[r[k] for k in keys] for r in yb],source=doi))

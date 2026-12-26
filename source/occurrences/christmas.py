"""Christmas Island. Keep published mine points, unsurveyed tenure and observed ground distinct."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

import pyogrio
from pyproj import CRS, Transformer
import shapely as sh
from inventory_inputs import INPUTS

FILES={'acker':'17c1b37e0a164e67','trueman':'d6397674fdb02a10','shire':'3ed72041394bf5b3',
       'south21':'9d409d62f15b6632','licence':'d90484f834053087','park':'6f9f6c671e94d0b4'}
TR='trueman'
UTM=Transformer.from_crs(4326,32748,always_xy=True).transform
# MGA94 zone inferred from island. Projected coordinates agree with WGS84/UTM48S
# within a millimetre in this pipeline. They do not imply survey accuracy.
MGA=Transformer.from_crs(4326,28348,always_xy=True).transform

def sha(b):
    return hashlib.sha256(b).hexdigest()

def get(name):
    return json.loads(Path(name).read_bytes())

def features(file,expected):
    src=get(file)
    assert not src.get('exceededTransferLimit') and src['spatialReference']['wkid']==4326
    assert len(src['features'])==expected
    return src['features']

def stamp(t):
    return datetime.fromtimestamp(t/1000,timezone.utc).date().isoformat()

def project(g,transform=UTM):
    return sh.transform(g,transform,interleaved=False)

@lru_cache(None)
def pdf(key):
    name='cx-'+key+'.pdf'
    checksum=sha(Path(name).read_bytes())
    assert checksum.startswith(FILES[key])
    raw=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',name,'-'],stderr=subprocess.DEVNULL)
    return name,checksum,[' '.join(page.split()) for page in raw.decode().split('\f')[:-1]]

def source(key,n):
    name,checksum,pp=pdf(key)
    return dict(file=name,pdf_page=n,page_url=INPUTS[name]+'#page='+str(n),pdf_sha256=checksum,
                page_text_sha256=sha(pp[n-1].encode()))

def mine_rows():
    # A repeat query includes ancillary entities. Account for all four.
    sites=[]
    for i,r in enumerate(features('cx-wa.json',4),1):
        a=r['attributes']
        k=a['site_code']
        assert a['point_conf']==a['confidenti']=='Public'
        x,y=a['longitude'],a['latitude']
        assert abs(x-r['geometry']['x'])<1e-9 and abs(y-r['geometry']['y'])<1e-9
        assert 105.5<x<105.76 and -10.6<y<-10.36
        site=product=earlier=old_digest=position=old_date=''
        decision='Administrative record only'
        if a['site_type_']=='Mine':
            assert a['site_stage']=='Operating' and a['site_sub_t']=='Openpit'
            earlier,position,product={'S0005831':('wa-0.json',2667,'Phosphate'),
                'S0018990':('wa-10000.json',4845,'Limestone')}[k]
            prev=get(earlier)['features'][position-1]['attributes']
            assert {**prev,'extract_da':a['extract_da']}==a
            old_date=stamp(prev['extract_da'])
            old_digest=sha(Path(earlier).read_bytes())
            site='CX-'+k
            decision='Retain original register position'
        else:
            assert a['site_type_']=='Other' and 'Environmental Group' in a['site_title']
        east,north=MGA(x,y)
        sites.append(dict(site=site,decision=decision,commodity=product,code=k,title=a['site_title'],
            kind=a['site_type_'],subtype=a['site_sub_t'],stage=a['site_stage'],listed=a['site_commo'],
            target=a['target_com'],project=a['proj_code'],project_title=a['proj_title'],lon=x,lat=y,
            mga_e=round(east,3),mga_n=round(north,3),register_url=a['web_link'],file='cx-wa.json',
            feature=i,extract=stamp(a['extract_da']),earlier_file=earlier,earlier_feature=position,
            earlier_extract=old_date,earlier_sha256=old_digest,query=INPUTS['cx-wa.json']))
    return sites

def leases():
    tenures=[]
    shapes={}
    for file,n,layer in [('cx-tenements.json',12,3),('cx-expired.json',14,15)]:
        for j,r in enumerate(features(file,n),1):
            a=r['attributes']
            name=a['fmt_tenid'].strip()
            assert name not in shapes
            rings=r['geometry']['rings']
            assert all(t[0]==t[-1] for t in rings)
            g=sh.build_area(sh.MultiLineString(rings))
            assert g.is_valid and not g.is_empty
            assert abs(g.area-a.get('st_area(the_geom)',g.area))<1e-8
            shapes[name]=project(g)
            key=a['oid' if layer==3 else 'objectid']
            extract=stamp(a['extract_da' if layer==3 else 'extract_date'])
            end=stamp(a['enddate'])
            grant=stamp(a['grantdate'])
            note=[]
            if '2999' in grant:note.append('Placeholder grant date')
            if '2999' in end:note.append('Placeholder end date')
            if a['tenstatus']=='LIVE' and end<extract:note.append('Listed live after stated end')
            tenures.append(dict(tenure=name,raw_id=a['tenid'].strip(),kind=a['type'],status=a['tenstatus'],
                reason=a.get('deathreason',''),survey=a['survstatus'],grant=grant,end=end,extract=extract,
                qualification=' · '.join(note),file=file,layer=layer,feature=j,objectid=key,
                rings=len(rings),grid_m2=round(shapes[name].area,3),query=INPUTS[file]))
    return tenures,shapes

def footprints():
    box=Transformer.from_crs(4326,6933,always_xy=True).transform_bounds(105.49,-10.61,105.77,-10.36)
    src,_,wkb,(raw,)=pyogrio.raw.read('tmp/footprints.shp',columns=['OBJECTID'],bbox=box)
    assert len(raw)==27 and CRS(src['crs']).equals(CRS.from_epsg(6933))
    transform=Transformer.from_crs(6933,32748,always_xy=True).transform
    valid={}
    excluded=[]
    for k,w in sorted(zip(raw,wkb)):
        poly=sh.from_wkb(w)
        if not poly.is_valid or poly.area<100:
            excluded.append(k)
            continue
        valid['TW-'+str(k)]=project(poly,transform)
    assert excluded==[16790]
    return valid

def screen(sites,shapes,land):
    # Full cross-product including negative results. No geometry as a proxy for mine identity.
    checks=[]
    points={r['site']:sh.Point(*UTM(r['lon'],r['lat'])) for r in sites if r['site']}
    for target,obj in {**points,**land}.items():
        for t,g in {**shapes,**({} if obj.area else land)}.items():
            area=obj.intersection(g).area if obj.area else 0
            checks.append(dict(subject=target,comparison=t,relation='inside' if g.contains(obj) else
              'intersects' if obj.intersects(g) else 'outside',gap_m=round(obj.distance(g),3),
              edge_m='' if obj.area else round(obj.distance(g.boundary),3),
              shared_m2=round(area,3) if obj.area else '',subject_m2=round(obj.area,3) if obj.area else '',
              share_pct=round(100*area/obj.area,5) if obj.area else '',crs='EPSG:32748'))
    return checks

def plan(sites):
    # Manually read from the raster at 1700 px. Axes have different pixel scales.
    # Fit only the four extreme grid lines. Interior lines are independent checks.
    rows=[]
    for axis,lines in [('E',[(244,575900),(571,576000),(897,576100),(1223,576200)]),
                       ('N',[(868,8847700),(595,8847800),(319,8847900)])]:
        (a,lo),(b,hi)=lines[0],lines[-1]
        for p,v in lines:
            diff=(p-a)*(hi-lo)/(b-a)+lo-v
            assert abs(diff)<.6
            rows.append(dict(axis=axis,grid_m=v,pixel=p,role='anchor' if p in (a,b) else 'holdout',
                residual_m=round(diff,4),**source('acker',9)))
    q=next(t for t in sites if t['code']=='S0018990')
    e,n=q['mga_e'],q['mga_n']
    x=244+(e-575900)*979/300
    y=868-(n-8847700)*549/200
    assert 728<x<730 and 450<y<452
    rows.extend(dict(axis=axis,grid_m=v,pixel=round(p,3),role='projected register point',residual_m='',
                     **source('acker',9))for axis,p,v in [('E',x,e),('N',y,n)])
    return rows

def drawing(shapes,land):
    # Draw separate layers with even-odd fill. Compute distances before simplification.
    result={}
    for n,g in {**{k:v for k,v in shapes.items() if k.startswith('MCI')},**land}.items():
        pieces=sh.get_parts(g.simplify(.25))
        result[n]=[[[round(x-570000,1),round(y-8830000,1)]for x,y in ring.coords[:-1]]
                   for part in pieces for ring in (part.exterior,*part.interiors)]
    return result
def evidence():
    # Each working name remains a lead unless there is a supported position.
    notes=[
        ('acker',7,'Quarry','Phosphate Hill · limestone','§§1–4','The proposal names MCI 70/2, Phosphate Hill and Lot 3039. The internal PDF title instead refers to M80/530. Use the printed project identifiers.'),
        ('acker',9,'Quarry','Historical face','Fig. 2 · excavation plan','The register point plots inside the earlier quarry outline. Green parcel lines are separate from the double face line. The drawing uses an MGA94 grid.'),
        ('acker',10,'Quarry','Proposed clearing','Fig. 3','Aerial image separates the open cut from the hatched area to the south. Hatching does not prove extraction.'),
        ('acker',11,'Quarry','Lot 111 and Lot 3039','§5','The proposal places earlier operations on Lot 111 and describes a southward extension. A second sentence also mentions the north of Lot 3039. Keep both descriptions.'),
        ('acker',12,'Quarry','Limestone chalk rock','§§6–7a','The applicant estimates 7,776 m³ or about 15,500 tonnes removed. No annual rate or independent weighbridge return.'),
        ('acker',14,'Quarry','Old operations','Printed p. 13 · closing paragraph','The applicant reports more than 15 years of activity on adjacent Lot 111. This does not date the start of extraction on the extension.'),
        ('licence',31,'Phosphate','MCI 70/1A and 70/10','§3','The report distinguishes stockpile recovery from in-place extraction. The register marker cannot locate each working or identify the activity in each satellite outline.'),
        ('south21',4,'Phosphate','South Point','Introduction','The report groups three regions under EPBC 2012/6653. Keep this approval separate from the island mine point.'),
        ('south21',11,'Phosphate','MCI 70/17, 70/18 and 70/19','Appendix 1 · approved areas','The site plan has an MGA zone 48S GDA94 grid. Approval boundaries alone cannot identify historical faces.'),
        ('park',46,'Phosphate','Rehabilitation','Fig. 4 · p. 35','The national park plan distinguishes rehabilitated fields from leases. The field labels are leads for historical work, with no transfer of identity to the present polygons.'),
        ('shire',29,'Archive','100 foot quarry','§2.6.6','Workers associated with this quarry are mentioned in the account of the cemetery. The quarry is placed north of the airport beacon. The cemetery is not a mine coordinate.'),
        ('shire',73,'Archive','100 foot quarry','Heritage corridor','The strategy identifies the heritage mining area. No equation to the modern limestone quarry or a numbered field.'),
        (TR,20,'Archive','Field 5A · Phosphate Hill','p. 15 §5.7.1','Phosphate. The western face was channel sampled over about 15 ft. PH1 is discussed in the pebble zone. P43 concerns phosphate replacement of the pinnacles.'),
        (TR,21,'Archive','Field 4 · Phosphate Hill','p. 16','Phosphate. Western and eastern sections were both channel sampled. Their different profiles are spatial sections, not a time series.'),
        (TR,21,'Archive','Field 5EF · Phosphate Hill','p. 16','Phosphate. The author distinguishes the shallow eastern workings from exploratory drilling north of the face in 1963.'),
        (TR,20,'Archive','Field 17 · Limestone Hill','p. 15 §5.7','Early development in September 1964. The field is discussed with phosphate workings. The hill name does not establish limestone production.'),
        (TR,22,'Archive','East Quarry · South Point','p. 17 §5.7.2','Phosphate. Two channel samples came from a face advancing west. The reported level is 770–780 ft.'),
        (TR,41,'Archive','North-West Quarry · South Point','p. 36 §7.8.2','Phosphate. The July 1963 inspection distinguishes a working face and an access cut about 150 yards away. Table 9 gives NW at 12 ft without an exact sampling point.'),
        (TR,22,'Archive','West Quarry · South Point','p. 17 §5.7.2','Phosphate. A face advancing east, banded rock and brecciation. SP4 and SP5 are field samples.'),
        (TR,23,'Archive','Old limestone quarry · South Point','p. 18','Phosphate in fractures below the adjacent phosphate workings. Do not relocate these observations to Phosphate Hill.'),
        (TR,41,'Archive','Nos. 8 and 9 · South Point','p. 36 §7.8.3','Samples from the two old phosphate workings were submitted before the July 1963 visit. The specimen discussed on p. 37 is assigned to No. 8.'),
        (TR,139,'Archive','East Quarry and Field 4','Plate 6 A–B','Field photographs illustrate a worked-out part of East Quarry and a phosphate profile at Field 4. No survey grid.'),
        (TR,140,'Archive','West Quarry · South Point','Plate 7 A–B','The photographs distinguish phosphate recovery beneath pinnacles from a phosphatized pinnacle. No sample coordinates.'),
    ]
    return [dict(section=group,area=area,locator=locator,observation=note,**source(k,p))
            for k,p,group,area,locator,note in notes]

def growth():
    items=[
        ('RL3','Central plateau',33,34,'pp. 28–29 · sequence 1–2','Fine calcite mud','Cloudy dolomite','Partial dolomitization','Author interpretation of textures in limestone. No mine assignment.'),
        ('RL3','Central plateau',34,33,'p. 29 · sequence 2–3','Cloudy dolomite','Coarse calcite II','Fracture and cavity fill','The second calcite is distinct from the original fine matrix.'),
        ('RL3','Central plateau',34,33,'p. 29 · sequence 3','Calcite II','Dolomite overgrowths','Same event','The author calls the phases contemporaneous. Do not order these as separate stages.'),
        ('PH1 context','Field 5A',20,0,'p. 15 §5.7.1','Banded apatite','Brown crandallite','Partial replacement','Described for pebbles. Stream transport is an interpretation.'),
        ('P43','Field 5A',20,0,'p. 15 §5.7.1','Carbonate pinnacles','Phosphate','Replacement','PH2 confirms dolomite separately. The pinnacle mineralogy is not transferred to P43.'),
        ('SP2B','Old limestone quarry',34,141,'p. 29 · compare Plate 8A','Dolomite','Vein apatite','Replacement','Irregular veins in the examined rock. Plate 8A locates SP2 and SP3, without the B suffix.'),
        ('7 / 7A / A7','No. 8 Quarry',42,144,'p. 37 · Plate 11A','Dolomite clasts','Dahllite','Cement','Blue breccia at 40 ft. No obvious replacement in this description. Compare the inconsistent identifiers on p. 44.'),
        ('7A','Plate 11A',144,49,'Plate 11A · ×25','Collophane','Dahllite','Later cement','The plate labels 7A, the prose says 7, and p. 44 refers to A7 in a discussion of replacement or contamination. Specimen identity unresolved.'),
        ('18A','Plate 11B',144,0,'Plate 11B · ×25','Collophane and dahllite','Crandallite','Later phase','The caption does not order the two earlier phases.'),
        ('Ce1a','Unworked area',43,145,'p. 38 · Plate 12','Barrandite matrix','Secondary barrandite','Crosscutting vein','Preserve the author’s historical mineral terminology.'),
        ('Ce1a','Unworked area',44,145,'p. 39 · Plate 12','Barrandite vein','Crandallite','Later central fill','Later needles resemble apatite but are too fine for a positive identification.'),
        ('Ce1a','Unworked area',44,43,'p. 39 · microprobe','Chromite-rich opaque grains','Titanium phosphate','Rim','Core and rim texture. No named titanium phosphate species.'),
        ('Ce2','Unworked area',44,0,'p. 39 · oolites','Barrandite','Crandallite','Overgrowth','Author sequence 1–2. The account does not fix the relative age of montgomeryite.'),
        ('Ce2','Unworked area',44,0,'p. 39 · cavities','Crandallite','Apatite','Cavity fill','Author sequence 2–3. Prismatic and sometimes radiating crystals. Distinct from uncertain needles at Ce1a.'),
    ]
    out=[]
    for j,(sample,area,page,p2,loc,a,b,relation,note) in enumerate(items,1):
        other=source(TR,p2) if p2 else {}
        out.append(dict(id='CXG-'+str(j),sample=sample,area=area,phase_a=a,relation=relation,phase_b=b,
            locator=loc,note=note,compare=other.get('page_url',''),compare_text_sha256=other.get('page_text_sha256',''),
            **source(TR,page)))
    return out

def assay():
    # Printed Chemical Analysis only. nd stays distinct from printed 0.00.
    fields='P₂O₅ CO₂ Al₂O₃ Fe₂O₃ CaO MgO MnO ZnO TiO₂ Na₂O K₂O Li₂O F Cl H₂O+ H₂O− Insoluble Total −O≡F TOTAL'.split()
    cells='38.3 2.70 0.64 0.28 52.8 0.17 0.00 0.01 0.01 0.30 0.03 nd 2.53 nd 2.22 0.88 0.18 101.11 1.07 100.04'.split()
    return [dict(sample='NW, 12 ft',medium='Solid phosphate',locator='Table 9 · Chemical Analysis %',
        row=j,field=name,printed=value,qualifier='not determined' if value=='nd' else 'as printed',
        context=source(TR,41)['page_url'],**source(TR,66))
        for j,(name,value) in enumerate(zip(fields,cells,strict=True),1)]

def build():
    sites=mine_rows()
    register,shapes=leases()
    ground=footprints()
    return dict(sites=sites,tenures=register,comparisons=screen(sites,shapes,ground),controls=plan(sites),
                notes=evidence(),growth=growth(),assay=assay(),map=drawing(shapes,ground))

def compare(rows,foot,table,d):
    # Keep the source geography for all five records. Compare across labels.
    selected={r[7]:r for r in rows if 105.49<r[0]<105.77 and -10.61<r[1]<-10.36}
    assert set(selected)=={'CX-S0005831','CX-S0018990','GA-0-586','60000707','10081081'},selected
    points={key:sh.Point(*UTM(*r[:2])) for key,r in selected.items()}
    keys={f'TW-{r[0]}':r[3] for r in foot if 'TW-'+str(r[0]) in d['map']}
    assert len(keys)==26 and list(keys.values()).count('CX')==14
    d['labels']=keys
    comparisons=[]
    for a in sorted(points):
        for b in sorted(points):
            if a>=b or not (a.startswith('CX-') or b.startswith('CX-')):continue
            pair={a,b}
            note='Different materials listed' if 'CX-S0018990' in pair else 'Project-scale overlap possible'
            comparisons.append(dict(record_a=a,name_a=selected[a][2],country_a=selected[a][3],
                commodity_a=selected[a][4],x_a=selected[a][0],y_a=selected[a][1],
                record_b=b,name_b=selected[b][2],country_b=selected[b][3],commodity_b=selected[b][4],
                x_b=selected[b][0],y_b=selected[b][1],distance_m=round(points[a].distance(points[b]),2),
                basis='EPSG:32748 · source points',decision=note+' · no identity merge'))
    assert len(comparisons)==7
    d['identity']=comparisons
    table('Vugg-Christmas-identity.csv',comparisons)

def register(put,table):
    data=build()
    for k,v in data.items():
        if k!='map':table('Vugg-Christmas-'+k+'.csv',v)
    for r in data['sites']:
        key=r['site']
        if not key:continue
        quarry=r['commodity']=='Limestone'
        put(key,'CX',r['lon'],r['lat'],'Christmas Island','Phosphate Hill' if quarry else 'Indian Ocean',
            r['title'],r['stage'],r['commodity'],'',r['subtype'],r['register_url'],r['listed'],
            file=r['file'],locator=r['code']+' · feature '+str(r['feature']),dated=r['extract'],
            project=r['project']+' · '+r['project_title'],target=r['target'],cx='quarry' if quarry else 'mine',
            position='MINEDEX reference point · operating status at extract only',
            references='Historical quarry · outside MCI 70/2' if quarry else 'Inside MCI 70/1A and TW-16786 · individual faces unresolved')
    return data

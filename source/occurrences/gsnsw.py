"""Geological Survey of New South Wales. EarthResourceML mine and resource views, CC BY 4.0."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from inventory_inputs import INPUTS

ROOT=Path('../..')
FILES={'mine':('mineview',13811),'occ':('mineraloccurrenceview',30710),'com':('commodityresourceview',33846)}
WORK={'closed','operating continuously','operating intermittently','care and maintenance'}
BASE='http://gs.geoscience.nsw.gov.au/resource/feature/gsnsw/'
CARR='https://doi.org/10.3749/canmin.46.1.73'
CACHED='https://rruff.info/uploads/CM46_73.pdf'
BULLETIN='https://nswdpe.intersearch.com.au/nswdpejspui/bitstream/1/13909/1/Bulletin%2B32-3%2BMetallogenic%2BBroken%2BHill%2BEuriowie.pdf#page=19'

def endpoint(view,code):
    return INPUTS['gs-'+view+'.json']+'&resourceID=erl.'+FILES[view][0]+'.'+code

def snapshot():
    assert 'CC-BY-4.0 International Attribution' in Path('gs-cap.xml').read_text(encoding='utf8')
    terms='Geological Survey of New South Wales · EarthResourceML · 25 December 2026 UTC\n'
    terms+='CC BY 4.0 · https://creativecommons.org/licenses/by/4.0/\n'+INPUTS['gs-terms.html']+'\n'
    terms+='Unmodified feature and count responses. Vugg-NSW.csv records the derived decisions.\n'
    with ZipFile(ROOT/'NSW-survey.zip','w') as z:
        def save(name,blob):
            z.writestr(ZipInfo(name,(2026,12,25,0,0,0)),blob,compress_type=ZIP_DEFLATED,compresslevel=7)
        for view in FILES:
            for suffix in ['-hits.xml','.json']:
                path='gs-'+view+suffix
                raw=Path(path).read_bytes()
                save(path,raw)
                terms+='\n'+path+'\n'+INPUTS[path]+'\nSHA-256 '+hashlib.sha256(raw).hexdigest()+'\n'
        save('SOURCES.txt',terms.encode())

def load(view):
    prefix,count=FILES[view]
    response=json.loads(Path('gs-'+view+'.json').read_bytes())
    n=int(ET.parse('gs-'+view+'-hits.xml').getroot().get('numberMatched'))
    assert count==n==response['numberMatched']==response['numberReturned']==len(response['features'])
    assert response['crs']['properties']['name']=='urn:ogc:def:crs:EPSG::4283'
    assert response['timeStamp'].startswith('2026-12-25')
    indexed={}
    for i,f in enumerate(response['features'],1):
        a=f['properties']
        key=f['id'].split('.',2)[2]
        assert f['id']=='erl.'+prefix+'.'+key and key not in indexed
        assert a['identifier']==BASE+'erl/'+prefix+'/'+key.replace('.','/')
        xy=f['geometry']
        if xy:
            assert xy['type']=='Point'
            xy=xy['coordinates']
            assert len(xy)==2 and 140<xy[0]<155 and -39<xy[1]<-26
        indexed[key]=dict(a,i=i,xy=xy)
    return indexed

def sources():
    mines,occ,items=(load(k) for k in FILES)
    by_uri={r['specification_uri']:k for k,r in mines.items()}
    linked={}
    ranked=defaultdict(list)
    missing=set()
    for k,o in occ.items():
        assert o['specification_uri']==BASE+'mineraloccurrence/'+k
        uri=o.get('mine_uri')
        if not uri:continue
        if uri not in by_uri:
            missing.add(k)
            continue
        assert by_uri[uri]==k and k not in linked
        linked[k]=o
    assert missing=={'180522'} and set(mines)-set(linked)=={'162719','181037','218735','220209'}
    for key,c in items.items():
        k,token=key.split('.')
        o=occ[k]
        assert c['mineralOccurrence_uri']==o['specification_uri']
        assert c.get('mine_uri')==o.get('mine_uri') and c['xy']==o['xy']
        if k in linked:
            ranked[k].append((int(c['commodityRank']),token,c))
    assert sum(map(len,ranked.values()))==16096
    return mines,linked,ranked

def screen(r):
    title=r.get('name') or ''
    if r.get('status') not in WORK:return 'status outside working set'
    if re.search(r'^Historic(al)? Production',title,re.I):return 'historical area total'
    if re.search(r'\b(proposal|proposed|prospects?)\b',title,re.I):return 'proposal or prospect in name'
    if not re.search(r'\b(pits?|mines?|quarr(?:y|ies))\b',title,re.I):
        if re.search(r'\b(project|test|trial|exploration)\b',title,re.I):return 'project name only'
        if re.search(r'\b(plant|brickworks|brick works|brick & tile|smelter|mill|tip|landfill|waste|stockpile|tailings|recycling|siding|refinery|crusher|disposal)\b',title,re.I):return 'check extraction versus facility'
    return 'mapped'

def map_units(work):
    # Simplified independent context, never assign a jurisdiction by proximity.
    import pyogrio,shapely as sh
    meta,_,geom,cols=pyogrio.raw.read('/vsizip/'+Path('ne-admin1.zip').resolve().as_posix(),columns=['iso_3166_2','name'])
    assert meta['crs']=='EPSG:4326'
    points=sh.points(list(work.values()))
    areas={}
    for blob,(iso,name) in zip(geom,zip(*cols)):
        if not iso or not iso.startswith('AU-'):continue
        poly=sh.from_wkb(blob)
        sh.prepare(poly)
        for k,ok in zip(work,sh.contains(poly,points)):
            if ok:
                assert k not in areas
                areas[k]=name
    return areas

def row(tag,d):
    d=d or {}
    x,y=d.get('xy') or ('','')
    return {tag+'_row':d.get('i',''),tag+'_name':d.get('name',''),tag+'_lon':x,tag+'_lat':y,
            tag+'_method':d.get('observationMethod',''),tag+'_accuracy':d.get('positionalAccuracy',''),
            tag+'_source':d.get('source','')}

def register(put,table):
    from pyproj import Geod,Transformer
    snapshot()
    mines,occ,ranking=sources()
    rows=[];products=[]
    work={}
    for k,r in mines.items():
        if screen(r)!='mapped':continue
        o=occ.get(k)
        if not r['xy']:
            assert o and o['mineName']==r['name'] and o['name']==r['name'] and o['xy']
        work[k]=r['xy'] or o['xy']
    transform=Transformer.from_crs(4283,4326,always_xy=True)
    pts={k:[round(t,7) for t in transform.transform(*p)] for k,p in work.items()}
    areas=map_units(pts)
    geod=Geod(ellps='GRS80')
    for k,m in sorted(mines.items()):
        site='NSW-'+k
        state=screen(m)
        o=occ.get(k,{})
        status=m.get('status') or ''
        gap=''
        if m['xy'] and o.get('xy') and m['xy']!=o['xy']:
            gap=round(geod.inv(*m['xy'],*o['xy'])[2])
        src=('mine' if m['xy'] else 'occ') if k in work else ''
        names=[]
        ranks=[]
        labels=[]
        for rank,token,c in sorted(ranking[k]):
            raw=c.get('commodity') or ''
            labels.append([rank,token,raw])
            if raw and raw not in names:names.append(raw)
            ranks.append(rank)
            products.append(dict(site=site,decision=state,commodity_row=c['i'],code=token,rank=rank,
                label=raw,occurrence=c.get('mineralOccurrenceName',''),classifier=c.get('commodityClassifier_uri',''),
                mine_uri=c['mine_uri'],occurrence_uri=c['mineralOccurrence_uri'],url=endpoint('com',k+'.'+token)))
        title=m.get('name') or ''
        flags=[]
        if not o:flags.append('No explicit occurrence link')
        if src=='occ':flags.append('Occurrence reference only')
        if gap:flags.append('Distinct positions')
        if o and title and title!=o.get('mineName'):flags.append('Different names')
        if not title or re.match('unnamed',title,re.I):flags.append('Unnamed')
        if re.search(r'\b(group|field|complex|workings|claims|pits|quarries)\b',title,re.I):flags.append('May group workings')
        if len(ranks)!=len(set(ranks)):flags.append('Tied commodity ranks')
        if labels and any(not item[2] for item in labels):flags.append('Unlabelled commodity code')
        if k in work and not names:flags.append('No labelled commodity')
        if k in work and areas.get(k)!='New South Wales':flags.append('Review state boundary')
        x,y=pts.get(k,('',''))
        rows.append(dict(site=site,status=status,decision=state,basis=src,longitude=x,latitude=y,
            map_interior=areas.get(k,''),difference_m=gap,flags=' | '.join(flags),
            **row('mine',m),**row('occ',o),occ_mine_name=o.get('mineName',''),summary=o.get('commodity',''),
            rank_labels=', '.join(names),mine_uri=m['specification_uri'],occ_mine_uri=o.get('mine_uri',''),
            mine_url=endpoint('mine',k),occ_url=endpoint('occ',k) if o else ''))
        if not src:continue
        method='Quarry' if re.search(r'\bquarr(y|ies)\b',title,re.I) else 'Pit' if re.search(r'\bpits?\b',title,re.I) else ''
        text='Occurrence reference · mine position absent' if src=='occ' else 'MineView reference'
        raw=', '.join(names)
        detail=dict(basis=src,distance=gap,notes=flags,products=labels,summary=o.get('commodity') or '',
            occurrence=o.get('name') or '',alt=o.get('mineName') or '',other=o.get('xy'),
            occUrl=endpoint('occ',k) if o else '',occRow=o.get('i',''),map=areas.get(k,''))
        ref=m if src=='mine' else o
        put(site,'NSW',x,y,'Australia','GSNSW survey',title or 'Unnamed · '+site,status,
            ', '.join(name.capitalize() for name in names),'',method,endpoint('mine',k),raw,
            locator='GSNSW · MineView '+k+' · feature '+str(m['i']),file='gs-mine.json',nsw=detail,
            position=text,accuracy=ref.get('positionalAccuracy') or '',references=ref.get('source') or '',
            nswMethod=ref.get('observationMethod') or '')
    table('Vugg-NSW.csv',rows)
    table('Vugg-Broken-Hill.csv',broken_hill())
    assert len(work)==9177
    assert sum(r['basis']=='occ' for r in rows)==143
    table('Vugg-NSW-commodities.csv',products)
    print('NSW',len(work),Counter(r['decision'] for r in rows),Counter(r['basis'] for r in rows))

def broken_hill():
    # The study reference resolves to the operation. Never use a shaft as a sample location.
    values=[
        ('Locality','NBHC · level 16','Cross-section','about 700','m below surface','p. 74 and Fig. 1 p. 75',
         'Vein rediscovered in 2004. The figure identifies Perilya Southern Operations. Only the operation is linked to this shaft record.'),
        ('Growth','Vein cuts pegmatite','Field relations','','','p. 74, above Vein Mineralogy',
         'Ore predates granitic pegmatites. The lead-bearing vein cuts a pegmatite and the local fabric. Keep this late event separate from main ore formation.'),
        ('Type 1','Quartz · daughter-free','Petrography','','','p. 77, Results',
         'Early arrays relative to other inclusions. The authors favour secondary trapping in quartz.'),
        ('Type 1','Homogenization','Heating stage','292–320','°C','p. 77, Results referencing Table 2',
         'Range for the population. The caption identifies one reading separately.'),
        ('Type 1','P7 · homogenization','Heating stage','309','°C','p. 78, Fig. 5A caption',
         'One caption value within that range.'),
        ('Type 1','Final ice melting','Freezing and warming','−22 to −19','°C','p. 77, Results',
         'Only three inclusions yielded a final melting observation. Anomalous freezing.'),
        ('Type 1','Salinity estimate','FLINCOR','about 19','wt% NaCl equivalent','p. 77, Results',
         'Authors consider a Ca–Na–K chloride brine. This equivalent cannot give separate ion concentrations.'),
        ('Type 1','Breached inclusions','SEM–EDS','Ca, K, Cl','elements','p. 79, SEM–EDS results',
         'Salt residue around cavities without daughters. Na interpreted as minor. No quantitative ion ratio.'),
        ('Type 2','Quartz · daughter-rich','Petrography','','','pp. 77–78, Results',
         'Arrays interpreted as fracture fill. Abundant solids obscure final ice melting.'),
        ('Type 2','Vapor homogenization','Heating stage','210','°C','p. 78, Fig. 5B caption',
         'One illustrated inclusion. This is vapor disappearance, not dissolution of all daughter crystals.'),
        *[('Type 2','Solid '+str(i)+' · reported Tm','Heating stage',v,'°C','p. 78, Fig. 5B caption',
           'Same illustrated inclusion. Solid labels do not assign species. Keep the last bound open.') for i,v in enumerate(['110','233','255','>300'],1)],
        ('Type 2','Salinity interpretation','Microthermometry','>25','wt% NaCl equivalent','p. 78, Results referencing Table 3',
         'Authors infer a lower bound from 12 inclusions. No individual salinities reconstructed.'),
        ('Type 2','Breached inclusion · spot','SEM–EDS','Ca, K, Cl, Pb, Si','elements','p. 79 and Fig. 6',
         'A neighbouring zone is rich in K and Cl. Exclude coating gold. The spot can mix host, salts and solids.'),
        ('Type 2','Bright daughter crystals','BSE and EDS','Pb, Cl','association','p. 79, discussion of Fig. 7',
         'Lead chloride or oxychloride proposed. The authors also suggest native lead in wiry material. Phase identifications remain tentative.'),
        ('Type 3','Vapor arrays','Cross-cutting trails','','','p. 78, Results and Fig. 5C',
         'Vapor-only trails cut daughter-rich arrays. Relative order applies to these trails.'),
        ('Type 3','Two liquids on cooling','Cooling stage','about −70','°C','p. 78, Results',
         'Consistent with CO₂. Comparison with another study does not establish methane in this sample.'),
        ('Interpretation','Vein conditions','Inclusion and mineral stability','270–300','°C','p. 73 abstract and discussion',
         'Combined interpretation for the vein. No trapping temperature assigned to any one inclusion or to the main ore.') ]
    return [dict(record='NSW-181600',line=n,event=a,observation=b,method=c,value=d,units=e,locator=f,
                 qualification=g,doi=CARR,access='Indexed text and captions only',reading=CACHED)
            for n,(a,b,c,d,e,f,g) in enumerate(values,1)]

"""USGS edition crosswalks. ID scope is local to a survey."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,hashlib,io,json,zipfile,math,re,unicodedata
D=Path(__file__).resolve().parent/'steppe56'
BOOK='MINFAC_LAC.csv'
XML='1 FINAL MINFAC_LAC.xml'
DOI='https://doi.org/10.5066/F7MG7MM6'
STATUS=dict(A='Active',CM='Care and maintenance',C='Closed',S='Suspended',UC='Under construction',U='Unknown',UD='Under development')
TYPE=dict(M='Mine class · can include a mill',MP='Mine and plant',B='Brine operation')
def clean(x):return ' '.join(str(x).split())
def b(f):return (D/f).read_bytes()
def url(f):return b(f+'.url').decode()
def fp(f):return hashlib.sha256(b(f)).hexdigest()
def j(f):return json.loads(b(f+'.json'))
def read(f):
    with (D.parents[2]/('Vugg-'+f+'.csv')).open(encoding='utf-8-sig',newline='')as stream:
        return list(csv.DictReader(stream))
def join(seq):return ' | '.join(dict.fromkeys(clean(z) for z in seq if z and clean(z)))
def distance(x,y,u,v):
    return 12742017.6*math.asin(math.sqrt(math.sin(math.radians((y-v)/2))**2+
            math.cos(math.radians(y))*math.cos(math.radians(v))*math.sin(math.radians((x-u)/2))**2))
def original():
    with zipfile.ZipFile(D/'lacdata.zip')as z:
        info={r['name']:r for r in j('lac')['files']}
        data=z.read(BOOK)
        assert len(data)==info[BOOK]['size']and hashlib.md5(data).hexdigest()==info[BOOK]['checksum']['value']
        assert z.read(XML)==b(XML)
    return list(csv.DictReader(io.StringIO(data.decode('cp1252'),newline='')))

def atlas():
    import yearbook
    # The country list is stable across editions. Do not infer country from the candidate point.
    from kukulbey import coverage
    allrows=original()
    groups=defaultdict(list)
    names={r['ISO_CC']:('Trinidad and Tobago'if r['ISO_CC']=='TT'else r['COUNTRY'].strip())for r in allrows if r['FACTYPE']in TYPE}
    world=coverage([])
    labels=names
    for w in world:w['source_label']=names.get(w['code'],'')
    for t in allrows:
        if t['FACTYPE']not in TYPE:continue
        k=t['FACID']
        if k=='CL226':k+='R'+t['ROWID']
        groups[k].append(t)
    assert len(allrows)==1557 and len(groups)==596
    def xy(r):return float(r['DDLONG']),float(r['DDLAT'])
    screen=[[*xy(r),r['LOCNAME'],labels[r['ISO_CC']],0,0,0,r['ROWID']]for v in groups.values()for r in v]
    changes=yearbook.spatial(screen,world)[1]
    refs=[];ledger={}
    for k,v in groups.items():
        t=v[0];x,y=xy(t);cc=t['ISO_CC'];key='LMF-'+k
        assert all(r['ISO_CC']==cc and r['COUNTRY'].strip().title()==labels[cc].title()for r in v)
        span=max(distance(*xy(r),*xy(s))for r in v for s in v)
        locs=len(set(map(xy,v)))
        reason=''
        if any(r['STATUS']in ('UD','UC')for r in v):reason='Construction or development'
        elif any(r['ROWID']in changes for r in v):reason='Land or country conflict'
        elif k in ('BO96','CL269','CL276','CL283','PE101','CL44','CL234'):reason='Plant name without an identified excavation'
        elif span>5000:reason='Different positions over 5 km apart'
        note=[]
        if k.startswith('CL226R'):note.append('CL226 reused for a copper mine and a salt pit. Separate row references.')
        if locs>1:note.append('Multiple positions. See each row. The first source coordinate represents the group only.')
        if len({r['STATUS']for r in v})>1:note.append('Different commodity statuses in this group.')
        if len({r['YEAR']for r in v})>1:note.append('Mixed reference years.')
        if any(r['COMBOCAP']for r in v):note.append('Combined capacity field present. Do not sum.')
        def vals(field):return join(r[field]for r in v)
        label=vals('LOCNAME')
        refs.append(dict(key=key,site=''if reason else key,facility=t['FACID'],code=cc,country=labels[cc],name=label,
            region=vals('ADM1'),location=vals('LOCDESC'),kind=join(TYPE[r['FACTYPE']]for r in v),
            years=vals('YEAR'),status=join(STATUS[r['STATUS']]for r in v),product=vals('COMMODITY'),
            form=vals('MIN_PROD'),company=vals('OPERATOR'),accuracy=vals('LOCACC'),ids=vals('ROWID'),
            ref_row=t['ROWID'],lon=t['DDLONG'],lat=t['DDLAT'],positions=locs,span_m=round(span,1),
            hold=reason,note=' '.join(note),source=DOI))
        for r in v:ledger[r['ROWID']]=[key,changes.get(r['ROWID'],cc)]
    evidence=[]
    for line,r in enumerate(allrows,2):
        key,interior=ledger.get(r['ROWID'],['',''])
        evidence.append(dict(record=line,key=key,interior=interior,**{c:clean(v)for c,v in r.items()}))
    return refs,evidence

def register(put,links,table):
    refs,rows=atlas()
    for file in ['lacdata.zip','lac.json',XML]:links['steppe56/'+file]=url(file)
    for z in refs:
        if not z['site']:continue
        put(z['site'],'LMF',float(z['lon']),float(z['lat']),z['country'],z['region'],z['name'],
            z['status']+' · '+z['years'],z['product'].replace(' | ',', '),'',z['kind'],DOI,z['product'],
            locator='MINFAC_LAC.csv · ROWID '+z['ids'],file='steppe56/lacdata.zip',locality=z['location'],
            position='USGS '+('approximate'if 'A'in z['accuracy']else 'exact')+' · source row '+z['ref_row'])
    table('Vugg-Kafubu-americas.csv',refs)
    table('Vugg-Kafubu-lines.csv',rows)

# Reviewed facility pairs. Never join the two numerical ID series.
PLACE={
    'AGO0012':'AFR-AGO048',
    'AGO0013':'AFR-AGO045',
    'AGO0016':'AFR-AGO036',
    'AGO0017':'AFR-AGO037',
    'BFA0008':'AFR-BFA005',
    'BFA0011':'AFR-BFA003',
    'BFA0016':'AFR-BFA002',
    'BFA0017':'AFR-BFA009',
    'BFA0019':'AFR-BFA007',
    'BWA0009':'AFR-BWA008',
    'BWA0010':'AFR-BWA015',
    'BWA0011':'AFR-BWA011',
    'BWA0012':'AFR-BWA002',
    'CIV0006':'AFR-CIV002',
    'CIV0008':'AFR-CIV013',
    'CIV0009':'AFR-CIV015',
    'CIV0012':'AFR-CIV014',
    'COD0011':'AFR-COD083',
    'COD0016':'AFR-COD019',
    'COD0017':'AFR-COD077',
    'COD0019':'AFR-COD004',
    'COD0068':'AFR-COD086',
    'COD0094':'AFR-COD057',
    'DZA0004':'AFR-DZA017',
    'DZA0005':'AFR-DZA053',
    'DZA0032':'AFR-DZA112',
    'EGY0068':'AFR-EGY048',
    'EGY0082':'AFR-EGY052',
    'ERI0002':'AFR-ERI001',
    'ERI0003':'AFR-ERI008',
    'ETH0030':'AFR-ETH003',
    'ETH0031':'AFR-ETH060',
    'GHA0022':'AFR-GHA010',
    'GIN0004':'AFR-GIN011',
    'GIN0006':'AFR-GIN004',
    'GIN0014':'AFR-GIN012',
    'GIN0015':'AFR-GIN010',
    'LSO0009':'AFR-LSO008',
    'MAR0055':'AFR-MAR006',
    'MAR0057':'AFR-MAR001',
    'MAR0060':'AFR-MAR061',
    'MAR0062':'AFR-MAR005',
    'MAR0064':'AFR-MAR015',
    'MAR0105':'AFR-MAR030',
    'MDG0027':'AFR-MDG007',
    'MLI0008':'AFR-MLI005',
    'MLI0010':'AFR-MLI006',
    'MLI0011':'AFR-MLI003',
    'MLI0012':'AFR-MLI004',
    'MLI0013':'AFR-MLI007',
    'MOZ0022':'AFR-MOZ005',
    'MOZ0033':'AFR-MOZ001',
    'MOZ0034':'AFR-MOZ002',
    'MRT0011':'AFR-MRT018',
    'NAM0037':'AFR-NAM011',
    'NAM0038':'AFR-NAM027',
    'NAM0039':'AFR-NAM008',
    'NAM0043':'AFR-NAM033',
    'NER0012':'AFR-NER002',
    'NER0013':'AFR-NER003',
    'NER0014':'AFR-NER004',
    'SEN0020':'AFR-SEN007',
    'SLE0006':'AFR-SLE006',
    'SLE0009':'AFR-SLE002',
    'TZA0014':'AFR-TZA029',
    'TZA0025':'AFR-TZA007',
    'TZA0026':'AFR-TZA016',
    'TZA0028':'AFR-TZA001',
    'TZA0036':'AFR-TZA019',
    'ZAF0018':'AFR-ZAF001',
    'ZAF0042':'AFR-ZAF147',
    'ZAF0128':'AFR-ZAF148',
    'ZAF0144':'AFR-ZAF085',
    'ZAF0145':'AFR-ZAF076',
    'ZAF0181':'AFR-ZAF024',
    'ZAF0191':'AFR-ZAF006',
    'ZAF0194':'AFR-ZAF088',
    'ZAF0195':'AFR-ZAF011',
    'ZAF0196':'AFR-ZAF038',
    'ZAF0197':'AFR-ZAF007',
    'ZAF0215':'AFR-ZAF214',
    'ZAF0241':'AFR-ZAF109',
    'ZAF0247':'AFR-ZAF096',
    'ZAF0249':'AFR-ZAF104',
    'ZAF0324':'AFR-ZAF259',
    'ZMB0013':'AFR-ZMB039',
    'ZMB0015':'AFR-ZMB001',
    'ZMB0022':'AFR-ZMB023',
    'ZMB0023':'AFR-ZMB016',
    'ZMB0025':'AFR-ZMB025',
    'ZMB0028':'AFR-ZMB004',
    'ZMB0029':'AFR-ZMB005',
    'ZMB0033':'AFR-ZMB020',
    'ZMB0038':'AFR-ZMB008',
    'ZMB0055':'AFR-ZMB018',
    'ZWE0028':'AFR-ZWE085',
    'ZWE0029':'AFR-ZWE076',
    'ZWE0042':'AFR-ZWE068',
    'ZWE0070':'AFR-ZWE089',
    'ZWE0071':'AFR-ZWE003',
    'ZWE0072':'AFR-ZWE031',
    'ZWE0073':'AFR-ZWE084',
    'ZWE0074':'AFR-ZWE033',
    'ZWE0077':'AFR-ZWE034',
    'ZWE0085':'AFR-ZWE009',
    'ZWE0086':'AFR-ZWE062',
    'ZWE0091':'AFR-ZWE065',
}

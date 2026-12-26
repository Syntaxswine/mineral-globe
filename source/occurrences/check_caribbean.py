"""Audit Caribbean field positions and keep primary chemistry separate from estimates."""
from collections import Counter
from pathlib import Path
import hashlib
import re
from decimal import Decimal
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]

def strings(a):
    return [{k:str(v) for k,v in r.items()} for r in a]

def verify(data,rows,table,manifest):
    d=data['caribbean']
    sizes=dict(sites=34,patches=32,shore=62,symbols=16,supply=13,evidence=17,populations=9,chemistry=57)
    register={t['file']:t for t in table('Vugg-regional-sources.csv')}
    assert d.keys()==sizes.keys()
    for k,count in sizes.items():
        f='Vugg-Caribbean-'+k+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
        assert len(d[k])==count and table(f)==strings(d[k])
        for r in d[k]:
            source=register[r['file']]
            assert r['file_sha256']==source['sha256']
            url=source['input_or_query']+('#page='+str(r['page']) if r['page'] else '')
            if r['file']=='ms21.xml':url='https://pmc.ncbi.nlm.nih.gov/articles/PMC8242841/#RSOS202192TB1'
            assert url==r['url']
            assert len(r['text_sha256'])==(0 if k=='shore' else 64)
    ids={r['site'] for r in d['sites']}
    assert ids=={k for k in rows if k.startswith(('SKN-','MSA-','CLQ-'))}
    assert ids.intersection(data['pointChanges'])=={'CLQ-4','CLQ-5','CLQ-9','SKN-1','SKN-3'}
    assert [(data['rows'][i][7],x,y) for i,x,y in data['extra'] if data['rows'][i][7] in ids]==[('SKN-10',-62.56196,17.11472)]
    world={r['code']:r for r in data['world']}
    for cc,n,m in [('GD',4,3),('LC',11,11),('VC',8,5),('KN',11,9),('MS',1,1)]:
        assert [world[cc][k] for k in ('public_records','point_records')]==[n,m]
    for r in d['sites']:
        k=r['site']
        assert rows[k][:5]==[r['lon'],r['lat'],r['name'],world[r['country']]['name'],r['material']]
        assert data['regional'][k]['caribbean']==k
    assert len([r for r in d['patches'] if r['site']])==22
    assert sum(bool(r['material']) for r in d['sites'])==13
    assert [r['rank'] for r in d['patches'] if r['decision'].startswith('Lake')]==[10,16]
    assert sum(not r['site'] for r in d['symbols'])==4
    assert max(r['mercator_offset_m'] for r in d['shore'])==423
    for r in d['shore']:
        assert r['metadata_sha256']==register['knmap.json']['sha256']
        assert r['map_sha256']==register['kn22.pdf']['sha256']
    assert [r['site'] for r in d['supply'] if r['yd3_yr']==3360]==['','SKN-10']
    assert [r['yd3_yr'] for r in d['supply']]==[40733,20415,3360,13185,25836,12006,4350,13708,9700,4321,3360,2800,6720]
    p=d['populations']
    assert (p[1]['sample'],p[1]['figure_label'])==('MSV01-HB','MSV01-B')
    assert all(r['s1_sha256']==register['msS1.png']['sha256'] and
               r['metadata_sha256']==register['ms21fig1.json']['sha256'] for r in p[:7])
    q=d['chemistry']
    assert Counter(r['kind'] for r in q)=={'LA-ICPMS summary':44,'Below detection':4,'Spacing unresolved':1,
                                           'Image estimate':2,'Recovered-fluid estimate':6}
    assert all(not r['ppm'] and not r['sd_ppm'] for r in q if r['kind']!='LA-ICPMS summary')
    assert [r['ppm'] for r in q if r['element']=='Cu']==['6.2','150','2700','1200','14.1','400','2500','','']
    assert all(r['place']=='Kakkonda' for r in q if r['span']==2)
    assert not any('site' in r for r in p+q)
    print('Caribbean · 34 sites, 35 positions, 13 supply cells, 57 compositional cells checked')

def sources(table):
    import caribbean as c
    for k,rows in c.build().items():assert strings(rows)==table('Vugg-Caribbean-'+k+'.csv')
    # Independent check of population membership and column headings in the source XML.
    paper=ET.parse('ms21.xml')
    paragraph=c.text(paper.find('.//sec[@id="s6c"]/p[2]'))
    assert c.sha(paragraph.encode())=='7d41db8b7f8ee66c322b243844bd884273638f05a8680e5db16f8ff243554eb1'
    limits=paragraph.split('At Montserrat,')[1].split('At Larderello,')[0]
    values={el:Decimal(v) for v,el in re.findall(r'(0\.\d+) wt% (Cu|Zn|Pb)',limits)}
    assert values==dict(Cu=Decimal('0.24'),Zn=Decimal('0.27'),Pb=Decimal('0.05'))
    peaks=table('Vugg-Caribbean-chemistry.csv')
    for el,difference in [('Cu',300),('Zn',-300),('Pb',100)]:
        top=max(Decimal(r['ppm']) for r in peaks if r['place']=='Montserrat' and r['element']==el)
        assert top-values[el]*10000==difference
    print('Confirmed Table 1 minus §6.3 ¶2 in ppm: Cu +300, Zn −300, Pb +100')
    rows=paper.findall('.//table-wrap[@id="RSOS202192TB1"]//tr')
    for j,h in enumerate(rows[1][1:8],1):
        cells=[r for r in table('Vugg-Caribbean-chemistry.csv') if r['sample']==h.text]
        assert [r['element'] for r in cells]==['Na','K','Ca','Fe','Cu','Zn','Pb']
        assert [r['raw_ppm'] for r in cells]==[' '.join(''.join(row[j].itertext()).split()) for row in rows[9:16]]
    print('Replayed Caribbean raster strips, coastal fits and inclusion groups from archived sources.')

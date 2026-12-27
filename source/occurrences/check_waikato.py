"""Independent checks for New Zealand and the Russian-language inclusion tables."""
from collections import Counter
import re, subprocess

def pdf_cells(w,t):
    def page(n):
        return subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),'-enc','UTF-8',str(w.D/'bor.pdf'),'-']).decode().splitlines()
    a=page(7)
    for i,r in enumerate(t['thermal']):
        assert a[i+6].split()==[r['sample'],*r['stage'].split(),*(r[k]for k in ('eutectic_c','th_c','ice_c','salinity_wt_pct_nacl_eq','co2_th_c'))]
    b=page(10)
    hdr=re.findall(r'(К-\d+) \((\d+)\)',b[2])
    for i,r in enumerate(t['chemistry']):
        row,col=divmod(i,4)
        assert hdr[col]==(r['sample'],r['n'])
        mid=7+3*row
        assert b[mid].split()[0].rstrip(',')==r['component']
        start,end=(24,46,65,89,113)[col:col+2]
        raw=[s[start:end].replace(' ','').strip('*')for s in b[mid-1:mid+2]]
        assert list(filter(None,raw))==list(filter(None,[r['interval'],r['result']])),(i,raw,r)
    material=' '.join(page(6))
    for adit,s in [(18,'К-197'),(20,'К-299'),(15,'К-371'),(19,'2-2014')]:
        assert s in material and 'шт. № '+str(adit) in material

def verify(data,rows,table,manifest,original):
    import waikato as w,waikato_studies as s
    t={}
    for k in s.NAMES:
        file='Vugg-Waikato-'+k+'.csv'
        t[k]=table(file)
        assert w.sha((w.ROOT/file).read_bytes())==manifest['audits'][file]
    assert s.public(t)==data['waikato']
    assert {k:len(v)for k,v in t.items()}==dict(zip(s.NAMES,[7300,28,1923,760,7,229,7,84,63,21,9,5,73]))
    sites={r['site']:r for r in t['quarries']if r['site']}
    assert set(sites)=={k for k in rows if k.startswith(('NZA-','NZG-'))}
    assert Counter(k[:3]for k in sites)=={'NZA':5132,'NZG':679}
    for k,v in sites.items():
        assert rows[k][:2]==[float(v['lon']),float(v['lat'])] and rows[k][3]=='New Zealand'
        assert data['regional'][k]['nzref']==v['ref'] and float(v['check_m'])<.02
    assert {r['id']for r in t['relations']if not r['from_ref']}=={'L3','L13','L16','L22'}
    assert all(r['to_ref']for r in t['relations'])
    assert {r['ref']for r in t['quarries']if r['layer']=='4'} <= {r['from_ref']for r in t['relations']}
    missing={r['child']for r in t['relations']if not r['from_ref']}
    assert missing=={'241','1549','2038','2431'} and not missing.intersection(r['q_index']for r in t['quarries'])
    assert len({v['number']for v in t['permits']})==1280
    assert Counter(r['edition']for r in t['inside'])=={'NZP&M':369,'Mirror':391}
    assert {r['facility']:r['site']for r in t['review']if r['facility']}==w.PLACE
    assert [r['edge_m']for r in t['review'][:3]]==['558.63','558.63','67.44']
    assert any(r['site']=='IPP-NZL041' and r['number']=='52661' and r['edge_m']=='53.93'for r in t['inside'])
    assert not any(r['site']=='IPP-NZL032'for r in t['inside'] if r['edition']=='NZP&M')
    assert Counter(r['commodity']for r in t['output']if not r['quantity'])=={'Coal':33,'Ironsand':9}
    assert t['output'][-26]['quantity']=='2691780' and t['output'][-1]['year']=='*2025'
    assert Counter(r['kind']for r in t['chemistry'])=={'Single':19,'Range and mean':56,'Upper limit':7,'Not determined':2}
    assert {(r['component'],r['primary'])for r in t['comparison']if r['later']=='0'}=={('Cu','<36.6'),('Mo','<9.2'),('Sn','<1.7')}
    assert all(r['locator'].startswith('2020 · Table 1 · HTML')for r in t['comparison']+t['gas'])
    assert t['gas'][14]['result']=='530–420' and t['gas'][14]['caution']
    if original:
        pdf_cells(w,t)
        q=w.quarries()
        assert s.strings(q)==t['quarries'] and s.strings(w.relations(q))==t['relations']
        for k,v in s.datasets(data['rows']).items():assert t[k]==v,k
        # Independent point-in-ring parity for all current titles, using original NZTM vertices.
        import shapely as sh
        nz=[r for r in data['rows']if r[3]=='New Zealand']
        pts=[sh.Point(w.TM.transform(*r[:2]))for r in nz]
        idx=sh.STRtree(pts)
        hits=set()
        active={r['number']for r in t['permits']if r['edition']=='NZP&M'and r['stage']=='Mining'}
        for file in s.BATCH:
            for d in w.j(file[:-5])['features']:
                key=d['attributes']['Permit_Number']
                if key not in active:continue
                for ring in d['geometry']['rings']:
                    hits.symmetric_difference_update((nz[i][7],key)for i in idx.query(sh.Polygon(ring),predicate='covers'))
        assert hits=={(r['site'],r['number'])for r in t['inside']if r['edition']=='NZP&M'}
    print('Verified New Zealand workings, title comparisons and production, Kalguty vein populations and primary cells.')

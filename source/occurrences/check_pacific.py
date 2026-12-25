"""Cross-check the Pacific registers against public data, then the local source archive."""
import hashlib
from collections import Counter
from pathlib import Path

def as_csv(entries):
    return [{k:str(v) for k,v in row.items()} for row in entries]

def verify(data,rows,table,manifest):
    def dataset(label):
        name='Vugg-'+label+'.csv'
        digest=hashlib.sha256((Path(__file__).resolve().parents[2]/name).read_bytes()).hexdigest()
        assert digest==manifest['audits'][name]
        return table(name)
    loc=dataset('Pacific-locations')
    reg=dataset('Pacific-register')
    geo=dataset('Tuvatu-stages')
    fluids=dataset('Tuvatu-inclusions')
    assert reg==as_csv(data['pacific'])
    assert Counter(r['code'] for r in reg)=={'WS':9,'TO':37,'NU':2,'CK':3}
    assert len(set(r['ref'] for r in reg))==51 and sum(not r['site'] for r in reg)==42
    assert len([r for r in reg if r['locator'].startswith('p. 176, Table 36')])==15
    assert not any(r['site'] for r in reg if r['code']=='WS' or 'Q2' in r['name'])
    assert {r['site'] for r in reg if r['site']}=={'PAC-'+str(i) for i in range(1,7)}
    extra=[(data['rows'][i][7],x,y) for i,x,y in data['extra'] if data['rows'][i][7].startswith('PAC-')]
    assert extra==[('PAC-6',-175.151,-21.213)]
    assert len(loc)==7
    for i in range(1,7):
        key='PAC-'+str(i)
        d=data['regional'][key]
        assert as_csv(d['pac'])==[x for x in loc if x['site']==key]
        assert rows[key][:2]==[d['pac'][0]['lon'],d['pac'][0]['lat']]
        assert rows[key][4]==('Hard rock' if i<3 else 'Limestone')
        assert key not in data['pointChanges']
    fj=data['regional']['PAC-7']['fj']
    assert rows['PAC-7'][3:6]==['Fiji','Gold','Silver']
    assert {r['entry'] for r in table('Vugg-Yearbook.csv') if r['site']=='PAC-7'}=={'FAC_FJI0004_01','FAC_FJI0004_02'}
    assert geo==as_csv(fj['timeline']) and fluids==as_csv(fj['fluids'])
    assert [s['stage'] for s in geo]==list('12345?')
    assert Counter(r['stage'] for r in fluids)=={'1':7,'2':10,'3':12,'4':30,'?':3}
    assert len({r['sample'] for r in fluids})==21
    assert [sum(bool(r[k]) for r in fluids) for k in ('Te_C','Tm_C','salinity_wt_pct_NaCl_equiv','Th_C')]==[21,47,46,61]
    assert fluids[5]['Th_C']=='498>499 (3)' and fluids[26]['Th_C']=='361–382 (3)' and not fluids[26]['type_origin']
    assert {r['host'] for r in fluids if r['stage']=='?'}=={'Fluorite'}
    assert len({r['line_sha256'] for r in fluids})==62
    print('Pacific · seven records, eight positions, 42 unplaced accounts and 62 Tuvatu lines checked.')

def sources(table):
    import pacific
    assert as_csv(pacific.coordinates())==table('Vugg-Pacific-locations.csv')
    assert as_csv(pacific.inclusions())==table('Vugg-Tuvatu-inclusions.csv')
    assert as_csv(pacific.journal())==table('Vugg-Pacific-register.csv')
    assert as_csv(pacific.stages())==table('Vugg-Tuvatu-stages.csv')
    import subprocess
    def page(name,i):
        return subprocess.check_output(['pdftotext','-raw','-enc','UTF-8','-f',str(i),'-l',str(i),name,'-']).decode()
    # Compare reading order without relying on the layout parser's column offsets.
    src=page('pac-tu.pdf',17)
    lines=src[src.index('99TV-Ap-a'):src.index('Notes:')].strip().splitlines()
    assert len(lines)==62
    for line,row in zip(lines,table('Vugg-Tuvatu-inclusions.csv')):
        fields=['sample','host','vein','stage'] if row['group_row']==row['row'] else []
        fields+=['type_origin','Te_C','Tm_C','salinity_wt_pct_NaCl_equiv','Th_C']
        assert ' '.join(row[k] for k in fields if row[k])==line,row['row']
    assert '561,599 East and 8,041,671 South' in page('pac-f24.pdf',18)
    assert 'commenced production in June 2023' in page('pac-f24.pdf',15)
    assert 'No quarrying has been undertaken' in page('pac-port.pdf',27)
    assert 'abandoned Quarry site Q1' in page('pac-final.pdf',18)
    assert '300m3/day' in page('pac-adb.pdf',35).replace('\n','')
    print('Reconciled 62 lines independently in PDF reading order and checked field-report anchors.')

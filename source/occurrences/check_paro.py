"""Recount the Paro screens, compare map payloads, recover individual readings."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import re,hashlib,json

def verify(data,rows,table,manifest,original):
    import paro as q
    d={}
    for key in q.NAMES:
        name='Vugg-Paro-'+key+'.csv'
        assert hashlib.sha256((q.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[key]=table(name)
    companion='Vugg-Paro-index.csv'
    assert q.sha((q.ROOT/companion).read_bytes())==manifest['audits'][companion]
    assert len(table(companion))==213
    assert data['paro']==q.compact(d)
    assert [len(v)for v in d.values()]==[270,123,17,10,175,37,444,111,256,10,6,19,11,5,28]
    src={r['file']:r for r in d['sources']}
    for k,v in d.items():
        if k=='sources':continue
        assert len(v)==len({r['id']for r in v})and all(re.fullmatch('[A-Za-z0-9-]+',r['id'])for r in v)
        for r in v:
            if 'pdf'in r:
                assert r['source']==src[r['file']]['source']+'#page='+r['pdf']
                assert re.fullmatch('[0-9a-f]{64}',r['passage_sha256'])
    portal=d['portal']
    assert Counter(r['decision']for r in portal)=={'Missing coordinates':95,'Zero pair':11,'Name unavailable':85,
        'Beyond degree limits':3,'Repeated coordinate':1,'Outside districts':2,'Possible transposition':2,'Portal reference':71}
    assert [r['id']for r in portal if r['country_screen']=='Miss']==['B26','B37','B62']
    assert [r['district']for r in portal[37:39]]==['Samtse','Dagana']
    controls={r['id']:r for r in d['comparisons']}
    assert {k for k in controls if k.startswith('B')and k[1].isdigit()}=={r['id']for r in portal if r['district']}
    assert [controls[k]['control_m']for k in ('B38','B39','B32','BTd43')]==['57828.75','185.09','189.75','209.95']
    assert controls['BTd43']['portal_m']=='37.92'and controls['BTd43']['portal']=='B32'
    assert {k for k,r in controls.items()if r['kind']=='USGS project'and float(r['nearest_m'])<=500}=={'BTd32','BTd43','BTd48'}
    placed={r['facility']:r['site']for r in table('Vugg-Yearbook.csv')if r['code']=='BT'}
    assert placed=={r['id']:r['site']for r in d['facilities']}and sum(map(bool,placed.values()))==10
    assert {k:v for k,v in placed.items()if v.startswith('BMA-')}==q.PLACE
    mon=d['deposits']
    assert {int(r['number'])for r in mon}==set(range(1,177))-{174}
    assert Counter(r['mine']for r in mon)=={'NA':156,'Inactive':2,'Active':17}
    assert [r['id']for r in mon if r['site']and r['mine']!=r['dbf_activity']]==['M23','M31']
    for r in mon:
        assert r['raw_lat']==r['raw_lon'] and float(r['offset_m'])<.16
    for records,prefix,country in [(portal,'BMA-','Bhutan'),(mon,'MCL-','Mongolia')]:
        assert {r['site']for r in records if r['site']}=={k for k in rows if k.startswith(prefix)}
        for r in records:
            if not r['site']:continue
            row=rows[r['site']]
            assert row[:4]==[float(r['lon']),float(r['lat']),r['name'],country]
            assert data['regional'][r['site']]['locator']==r['locator']
    assert [int(v['fund'])for v in d['archive']]==list(range(7570,7681))
    assert d['archive'][18]['tokens']=='17121А'
    assert sum(bool(v['topic'])for v in d['archive'])==19
    w={r['key']:r for r in table('Vugg-Coal-samples.csv')if r['country']=='Mongolia'}
    assert len(w)==37 and len(set(r['coincidence']for r in d['samples']))==19
    assert Counter(r['decision']for r in d['samples'])=={'Name compatible with symbol':24,'Symbol over another name':8,
        'No secure name link':4,'Workbook district conflict':1}
    s=d['samples'][30]
    assert s['lab']=='220962'and s['coincidence']=='M97'and s['symbol_area']==s['attribute_area']=='Delger'
    assert s['book_area']=="U'yench"and s['symbol_km']=='385.8'
    for s in d['samples']:
        rec=w.pop(s['workbook'])
        assert rec['lab_id']==s['lab']and rec['field']==s['field']and rec['site']==s['site']
        vals=[v for v in d['assays']if v['sample']==s['id']]
        assert len(vals)==12 and {v['parameter']for v in vals}==q.MEASURES.keys()
        for r in vals:
            assert r['original']==rec[r['parameter']]and (r['original']==r['gis']or D(r['original'])==D(r['gis']))and r['match']=='Yes'
    assert not w
    x=d['inclusions']
    assert {r['host']for r in x}=={'Quartz'}and sum(bool(r['wt'])for r in x)==252
    assert Counter(r['decision']for r in x)=={'Within 0.005':146,'Precision check':15,'No ice value':44,
      'No salinity reported':4,'Separate CO₂ calculation':47}
    assert sum(bool(r['transition2'])for r in x)==51 and len(set(r['row_sha256']for r in x))==249
    assert sum(int(r['n'])for r in d['populations'])==256
    assert [r['id']for r in d['populations']if not r['decision'].startswith('Within')]==['CaC','CaV','PrL']
    def estimate(t):
        a=-D(t)
        return a*(D('1.78')+a*(D('-0.0442')+D('0.000557')*a))
    for r in x:
        if r['ice_c']:
            v=estimate(r['ice_c'])
            assert abs(v-D(r['calculated']))<=D('0.00000051')
            assert (abs(D(r['wt'])-v)<=D('0.005'))==(r['decision']=='Within 0.005')
        else:assert not r['calculated']
    for r in d['urals']:
        for a,b in [('min','max'),('max','min')]:
            assert abs(estimate(r['tm_'+a+'_c'])-D(r['wt_'+b]))<=D('.05')
    assert sum(int(r['sample_n'])for r in d['urals'])==49
    if original:
        import openpyxl,zipfile,io,xlrd
        for v in src.values():
            p=q.D.parent/v['path']
            assert p.stat().st_size==int(v['bytes'])and q.sha(p.read_bytes())==v['sha256'],v['file']
        with zipfile.ZipFile(q.D/'x-s1.zip')as z:
            sheet=openpyxl.load_workbook(io.BytesIO(z.read('Supplementary File.xlsx')),read_only=True).active
            values=list(sheet.values)
        assert [n for n,v in enumerate(values,1)if v[2]=='Quartz']==[int(r['row'])for r in x]
        for r in x:
            row=int(r['row'])
            for v,k in zip(values[row-1],'stage type host distribution description shape size_um proportion ice_c transition th_c wt'.split()):
                assert (''if v is None else str(v))==r[k]
            if r['transition2']:assert values[row][9]==r['transition2']
        book=xlrd.open_workbook(str(q.D.parent/src['WoCQI_v1_1.xls']['path']))
        for r in d['assays']:
            letters,number=re.fullmatch(r'([A-Z]+)([0-9]+)',r['cell']).groups()
            col=0
            for c in letters:col=26*col+ord(c)-64
            cell=str(book.sheet_by_name(r['sheet']).cell_value(int(number)-1,col-1)).strip()
            assert cell==r['gis']or D(cell)==D(r['gis'])
        import paro_index
        assert paro_index.output()==(q.ROOT/companion).read_bytes()
        assert q.datasets()==d
    print('Checked Bhutan map, 17 facility decisions, 175 coal references, 444 assay comparisons, 111 funds, 256 Xianglin rows and five Sakmara sample ranges.')

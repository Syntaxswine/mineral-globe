"""Reconcile the Svalbard, Malta, Hong Kong and Trepča evidence with the shipped globe."""
import hashlib
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def strings(t):
    return {k:str(v) for k,v in t.items()}

def verify(data,rows,table,manifest):
    for name in ('Arctic','Arctic-history','Quarry-samples','Trepca','Trepca-growth'):
        f='Vugg-'+name+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
    world={r['code']:r for r in data['world']}
    assert len(world)==250 and world['XK']['reference']=='Natural Earth supplemental unit'
    assert {k:world[k]['public_records'] for k in ('SJ','MT','HK','QA','LB','XK')}==dict(
        SJ=126,MT=1,HK=30,QA=1,LB=6,XK=8)
    assert Counter(k.split('-')[0] for k,r in rows.items() if r[3]=='Svalbard and Jan Mayen')=={'NPI':27,'RAK':99}
    assert Counter(r[3]for k,r in rows.items()if k.startswith('PLY-')and r[3]in ('Lebanon','Kosovo'))=={'Lebanon':1,'Kosovo':5}
    assert sum(1 for k,t in world.items() if k!='XK' and t['point_records'])==237
    assert sum(1 for k,t in world.items() if k!='XK' and t['public_records'])==244
    assert {k for k,t in world.items() if not (t['point_records'] or t['public_records']) and t['yearbook_ids']}==set()
    gaz=table('Vugg-gazetteer.csv')
    assert Counter(g['country'] for g in gaz if g['site'] and g['country'] in ('MT','HK','QA','LB','XK'))==dict(
        LB=5,QA=1,HK=1,XK=2)
    assert [t['id'] for t in gaz if t['country']=='XK' and not t['site']]==['830463']
    coast=[t for t in gaz if t['country']=='MT']
    assert len(coast)==3 and len({(r['longitude'],r['latitude']) for r in coast})==2
    symbols=table('Vugg-Arctic.csv')
    assert len(symbols)==len({r['object_id'] for r in symbols})==208
    assert Counter(t['code'] for t in symbols if t['site'])=={'401':3,'402':24}
    assert all(bool(t['site'])==(t['kind'] in ('Mine','Mine abandoned')) for t in symbols)
    hist={r['site']:r for r in table('Vugg-Arctic-history.csv')}
    assert len(hist)==5
    assert {t['site'] for t in symbols if t['site']}=={k for k in rows if k.startswith('NPI-')}
    for r in symbols:
        k=r['site']
        if not k:
            assert not any(r[field] for field in ['longitude','latitude','material','east','north'])
            continue
        assert k=='NPI-'+r['object_id']
        assert rows[k][:5]==[round(float(r[v]),6) for v in ('longitude','latitude')]+[
            r['name'],'Svalbard and Jan Mayen',r['material']]
        v=data['regional'][k]
        assert v['archive']==hist.get(k) and v['references']==r['credit']=='© Norwegian Polar Institute'
        assert k not in data['pointChanges'] if r['decision']=='inside' else data['pointChanges'][k]==''
    assert rows['NPI-28'][2]=='Pyramiden' and 'NPI-29' not in rows
    assert rows['NPI-75'][2]=='Grumant' and 'NPI-74' not in rows
    assert rows['NPI-76'][2]==rows['NPI-78'][2] and rows['NPI-76'][:2]!=rows['NPI-78'][:2]
    u=data['followup']
    assert table('Vugg-Quarry-samples.csv')==list(map(strings,u['quarry']))
    assert {k for k in rows if k.startswith('QRY-')}=={'QRY-55','QRY-7'}
    for r in u['quarry']:
        if r['site']:
            k=r['site']
            assert rows[k][:5]==[r['trial_lon'],r['trial_lat'],r['name'],r['country'],r['rock']]
            assert data['regional'][k]['sampleSite']==r and 'quarry' not in data['regional'][k]
    assert all('mt-' not in t['file'] for t in u['quarry'])
    assert u['quarry'][1]['trial_lat']<33 and u['quarry'][1]['site']==''
    assert table('Vugg-Trepca.csv')==list(map(strings,u['fluid']))
    assert table('Vugg-Trepca-growth.csv')==list(map(strings,u['order']))
    assert [r['id'] for r in u['fluid']]==['TR-'+str(n) for n in range(1,16)]
    assert len(u['order'])==7
    assert [r['sample'] for r in u['order'][:5]]==['T6a-1','T6a-2','T6a-3','T6b-1','T6b-2']
    assert [r['sample'] for r in u['fluid'] if r['NaCl_fraction_pct_low']!='']==['KM7-1, KM8','T2a','T2a']
    assert all('duplicates' in r['qualification'] for r in u['fluid'] if r['sample']=='T2a')
    for r in u['fluid']:
        for field in ('th_C','ice_C','hydrohalite_C','wt_NaCl_eq','NaCl_fraction_pct'):
            lo,hi=r[field+'_low'],r[field+'_high']
            assert (lo==hi=='') or (type(lo) in (int,float) and type(hi) in (int,float) and lo<=hi)
    assert [rows[k][2] for k in ('10073167','10134225','10304138')]==['Stari Trg Mine','Trepca','Stari Trg']

def sources(table):
    from pypdf import PdfReader
    from pyproj import Transformer
    import survey_gaps as g
    sources={t['file']:t for t in table('Vugg-regional-sources.csv') if t['file'].startswith('mb-')}
    assert len(sources)==18
    for k,v in sources.items():
        p=Path(k)
        assert v['sha256']==hashlib.sha256(p.read_bytes()).hexdigest() and v['input_or_query']==g.INPUTS[k]
    region=g.nea.countries()
    assert table('Vugg-Arctic.csv')==list(map(strings,g.svalbard(region['SJ'])))
    assert table('Vugg-Arctic-history.csv')==list(map(strings,g.stories()))
    assert table('Vugg-Quarry-samples.csv')==list(map(strings,g.quarries(region)))
    for r in table('Vugg-Quarry-samples.csv'):
        convert=Transformer.from_crs(4326,int(r['assumed_epsg']),always_xy=True)
        e,n=convert.transform(float(r['trial_lon']),float(r['trial_lat']))
        assert abs(e-float(r['east']))<.15 and abs(n-float(r['north']))<.15
    def pages(name):
        doc=PdfReader('mb-'+name+'.pdf')
        return lambda i:' '.join(doc.pages[i-1].extract_text().split())
    mt=pages('quarry')
    assert '451481E, 3966547N' in mt(7) and '447091E, 3584992N' in mt(9) and '452223E, 3967432N' in mt(9)
    hk=pages('hk118')
    assert all(s in hk(55) for s in ('Mount Butler','8714','8717'))
    # Report 7 pp. 94/106/107 are image-only. Check the file, not an invented OCR transcript.
    assert len(PdfReader('mb-hk7.pdf').pages)==31
    tr=pages('trep')
    assert tr(6).count('T2 ')>=2 and 'T2a' in tr(13) and 'Linkam' in tr(7)
    for i,values in [(12,['19.8 to 20.6','2.6 and 4.2','25.8 and 26.2','26.3','11.0 to 12.9']),
                     (13,['4.5 to 6.6','21.7 to 23.1','2.2 and 4.8','2.6 to 5.1','12.9 and 14.0',
                          '22.8 to 23.1','3.4-7.1','6.0 to 8.5']),(16,['6.7 and 7.3'])]:
        page=tr(i).replace('  ',' ')
        for value in values:assert value in page,(i,value)
    for t in table('Vugg-Trepca-growth.csv')[:5]:
        assert t['sample']+' X' in tr(15)
        segment=tr(15).split(t['sample']+' X')[1][:105]
        assert 'after sph' in segment and t['carbonate_d13C_permil_VPDB']+' '+t['carbonate_d18O_permil_VSMOW'] in segment
    print('Replayed 208 polar features, district accounts, sampling grids, Trepča salinity ranges and carbonate isotope pairs.')

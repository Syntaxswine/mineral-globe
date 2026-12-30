"""Rebuild operating, cadastre, area, publication and chemistry decisions."""
from collections import Counter
import json, zipfile
def verify(data,rows,table,manifest,original):
    import veld as v,veld_studies as m
    t={}
    for k in m.NAMES:
        file='Vugg-Veld-'+k+'.csv'
        assert v.sha((v.ROOT/file).read_bytes())==manifest['audits'][file]
        t[k]=table(file)
    assert m.public(t)==data['veld']
    sites={r['site']:r for r in t['sites']}
    assert len(sites)==len(t['sites'])==242 and set(sites)=={k for k in rows if k.startswith(('ZAC-','ZAD-','KML-'))}
    assert v.PLACEMENTS=={r['facility']:k for k,r in sites.items()if r['facility']}
    for k,r in sites.items():
        assert r['commodity'] and rows[k][:2]==[float(r['lon']),float(r['lat'])]
    held={q['id']for q in t['operations']if q['decision']=='Hold'}
    assert len(held)==22 and not held.intersection(sites)
    assert {'ZAC-615','ZAC-318','ZAC-637','ZAC-663','ZAC-902'}<=held
    assert {'ZAC-639','ZAC-616'}<=sites.keys()
    assert len({r['code']for r in t['directory']})==2059
    assert len({(r['lat'],r['lon'])for r in t['operations']})==242
    assert Counter(r['state']for r in t['land'])=={'geometry checked':2192,'unmatched':1462,'ambiguous':137,'invalid geometry':12}
    for r in t['directory']:
        if r['site']:
            farms=[f for f in t['land']if f['series']=='D1'and f['code']==r['code']]
            assert len(farms)==1 and json.loads(farms[0]['intersections_ha']) and float(r['area_km2'])<=40
    assert len(t['facilities'])==174 and sum(bool(r['site'])for r in t['facilities'])==72
    import wit
    assert {r['facility']:r['site'] for r in t['facilities'] if r['site'].startswith('SZU-')}=={k:s for k,s in wit.PLACE.items() if k.startswith('ZAF')}
    assert sum(r['site'].startswith('AFR-')for r in t['facilities'])==16
    assert sum(r['site'].startswith('GIO-')for r in t['facilities'])==2
    assert sum(int(r['count'])for r in t['facilities']if r['site'].startswith('ZAC-'))==87
    assert {r['id']for r in t['licenses']if r['decision']=='Area check'}=={'ML-24','ML-26','ML-49'}
    assert [r['id']for r in t['licenses']if r['order']=='E,N']==['ML-3','ML-50']
    assert t['licenses'][5]['measured_km2']=='105.32544'
    for r in t['licenses']:
        p=v.sh.from_geojson(r['geometry'])
        assert p.is_valid and r['id']=='ML-'+str(int(r['row'])-1)
        if r['site']:assert p.contains(v.sh.Point(*rows[r['site']][:2]))
    a=t['extracts']
    assert len(a)==78 and sum(bool(x['value'])for x in a)==72
    assert [x['reported']for x in a if x['component']=='Cl⁻']==['34.39','17.93']
    assert all((x['reported']=='–')==(not x['value']) for x in a)
    assert {x['component'] for x in a if not x['value']}=={'SO₄²⁻','Ag','Co','Ni','Tl','Bi'}
    th={r['id']:r for r in t['ranges']}
    assert len(th)==37 and th['WT-2-4']['low']=='' and th['OG-6']['low']=='<40' and th['ZP-5']['high']=='≤8.5'
    assert 4<float(th['OG-1']['high'])/float(th['OG-5']['low'])*79.904/35.45<4.04
    assert Counter(r['scope']for r in t['growth'])=={'Order':13,'Association':2,'Hypothesis':1}
    src={r['file']:r for r in t['sources']}
    assert len(src)==162
    for r in t['growth']+t['extracts']+t['ranges']+t['sites']:assert r['sha256']==src[r['file']]['sha256']
    if original:
        rebuilt=m.datasets({k:m.strings(x)for k,x in v.ledger().items()})
        for k in t:assert t[k]==rebuilt[k],k
        assert v.fp('cole_alt.xlsx')==json.loads(v.read('cole.json'))[0]['content_details']['sha256_hash']
        with zipfile.ZipFile(v.D/'cole.zip')as z:
            assert z.read(z.namelist()[0])==v.read('cole_alt.xlsx')
        assert b'D1-2026' in v.read('dmpr.html')
        for n,count in [(1,207),(2,173)]:
            q=[r for r in v.getrows('dmpr',n) if any(r)]
            assert len(q)==count and {r[0]for r in q}<={r['code']for r in t['directory']}
        farms=[q['attributes']['OBJECTID']for f in src if f.startswith('farm/')for q in json.loads(v.read(f))['features']]
        assert len(set(farms))==len(farms)==json.loads(v.read('farmcount.json'))['count']==100866
        assert len(v.parceldata())==1361
        assert 'sample 20/02' in m.page('safo.pdf',21) and '349–263' in m.page('safo.pdf',24)
    print('Verified survey, directory, farm and license decisions, South African growth and chemistry')

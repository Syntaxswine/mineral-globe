"""Reproduce the Turgai survey decisions and the four Vasilkovskoye tables."""
from collections import Counter
def verify(data,rows,table,manifest,original):
    import turgai as a,turgai_studies as m,vasilkov
    t={}
    for k in m.NAMES:
        f='Vugg-Turgai-'+k+'.csv'
        assert a.sha((a.ROOT/f).read_bytes())==manifest['audits'][f]
        t[k]=table(f)
    assert data['turgai']==m.public(t)
    sites={r['site']:r for r in t['sites']}
    assert len(sites)==33 and set(sites)=={k for k in rows if k.startswith('KTG-')}
    assert a.PLACEMENTS=={r['facility']:r['site']for r in sites.values() if r['facility']}
    assert len(a.PLACEMENTS)==7 and 'KAZ0139' not in a.PLACEMENTS
    for k,v in sites.items():assert rows[k][:2]==[float(v['lon']),float(v['lat'])]
    inside={r['record']:r['footprint']for r in table('Vugg-footprint-points.csv')if r['record'] in sites}
    assert len(inside)==11 and [inside['KTG-'+str(i)]for i in (1,2,3,4,6,7)]==['TW-'+str(i)for i in (13942,13948,13952,13928,14218,13825)]
    assert len(t['boundaries'])==21
    for b in t['boundaries']:
        r=sites[b['site']];p=a.sh.from_geojson(b['geometry'])
        assert p.is_valid and p.contains(a.sh.Point(*rows[r['site']][:2]))
    assert [v['computed_km2']for v in t['variants']]==['105.32544','105.93314']
    assert t['conflicts'][2]['distance_m']=='95245.4'
    index={r['hearing']:r for r in t['plans']}
    assert len(index)==len(t['plans'])==3516 and len({x['title']for x in index.values()})==2852
    assert Counter(x['review']for x in index.values())=={'index only':2870,'detail scanned':600,'linked':38,'hold':8}
    assert index['33520']['sites']=='KTG-33520 | KTG-8'
    assert index['18354']['sites']=='KTG-18354' and not index['17729']['sites']
    assert all(x['registration'] and x['published'] and x['hearing_date'] for x in index.values())
    source={r['file']:r for r in t['sources']}
    assert len(source)==683 and all(r['url'].startswith('https://')for r in source.values())
    for r in t['plans']:
        if r['detail_file']:assert r['detail_sha256']==source[r['detail_file']]['sha256']
    assert len(t['specimens'])==28 and {r['sample']for r in t['specimens']if r['candidate']}=={'#9','#23'}
    assert len(t['growth'])==27
    th=t['thermal']
    assert len(th)==55 and sum(r['assignment'].startswith('Inferred')for r in th)==4
    assert [v['NaCl_eq_wt_pct']for v in th[-4:]]==['–3.0...–4.5','–8.0...–14.0','–8.0...–10.0','10.0...–11.0']
    assert len(t['elements'])==220 and sum(r['basis']=='reported element'for r in t['elements'])==150
    assert len(t['gas'])==44 and [(r['depth_m'],float(r['total_minus_sum']))for r in t['gas']if abs(float(r['total_minus_sum']))>.5]==[('424',-45),('497',-2),('614',-1),('90',-3)]
    gases={(r['depth_m'],r['inclusion']):r for r in t['raman']}
    assert len(gases)==83 and gases['710','4']['ch4_mol_pct']=='25.9' and gases['765.5','4']['n2_mol_pct']=='20.6'
    assert all(99.9<=float(r['sum_pct'])<=100.1 for r in gases.values())
    if original:
        rebuilt=m.datasets({k:m.strings(v)for k,v in a.sites().items()})
        for k in t:assert t[k]==rebuilt[k],k
        # The later bilingual filing bundles five previously indexed areas.
        # Count repetitions without inventing a sixth point or merging the five.
        import re
        values=[a.dms(*v) for v in re.findall(a.ANGLE,a.raw(35517))]
        for i,k in enumerate((29525,29095,29096,29097,29099)):
            target=[a.dms(*e)for pair in a.parse(k)[0]for e in pair]
            for start in (2+i*8,44+i*8):assert values[start:start+8]==target
        for r in th:
            s=''.join(list(r.values())[4:16])
            assert s in vasilkov.source(int(r['pdf'])).replace(' ',''),r['id']
    print('Checked Kazakhstan plan register, pit references, sample links and Vasilkovskoye Tables 1–4')

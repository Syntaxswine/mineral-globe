"""Independent cross-checks of published observations, source grids and matches."""
from collections import Counter
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def strings(t):
    return {k:str(v) for k,v in t.items()}


def verify(data,rows,table,manifest):
    registry={r['file']:r for r in table('Vugg-regional-sources.csv')}
    def read(label):
        name='Vugg-'+label+'.csv'
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        result=table(name)
        for r in result:
            src=registry[r['file']]
            assert r['sha256']==src['sha256']
            assert r['url']==src['input_or_query']+'#page='+r['page']
        return result
    tt=read('Trinidad-notices')
    tl=read('Timor-areas')
    mu,=read('St-Julien')
    reviews=read('Island-review')
    local={k:v for k,v in data['regional'].items() if v['source'] in ('TTM','TLM','MUS')}
    assert Counter(v['source'] for v in local.values())==dict(TTM=51,TLM=7,MUS=1)
    assert set(local)=={v['site'] for v in tt+tl+[mu] if v['site']}
    assert all(r['site'] not in data['pointChanges'] for r in tt+tl+[mu])
    assert Counter(v['decision'] for v in tt)==dict(application=51,repeat=2,held=6)
    assert [int(v['item']) for v in tt]==[*range(1,55),*range(1,6)]
    assert [r['item'] for r in tt if not r['site']]==['2','3','7','8','15','36']
    assert [r['item'] for r in tt if r['interior']=='False']==['2','3']
    assert sum(bool(r['comparison_url']) for r in tt)==20
    for r in tt:
        key=r['site']
        if not key:
            assert 'TTM-'+r['item'] not in rows and r['note']
            continue
        reg=local[key]
        assert rows[key][:2]==[float(r['trial_lon']),float(r['trial_lat'])]
        if r['decision']=='repeat':
            assert [strings(v) for v in reg['notices']]==[r]
            assert key in ('TTM-9','TTM-41')
            assert all(reg['tt'][c]==r[c] for c in ('material','operator','east_m','north_m'))
        else:assert strings(reg['tt'])==r
        assert rows[key][4]==r['material'] and rows[key][6].startswith('Mining application')
    assert rows['TTM-10'][:2]==[-61.258772,10.696634]
    assert rows['MUS-1'][:2]==[57.654192,-20.220997] and strings(local['MUS-1']['mu'])==mu
    assert len(tl)==7 and sum(int(r['vertices']) for r in tl)==64
    assert [r['panel'] for r in tl]==['217a','217b','218','219','220a','220b','221']
    for r in tl:
        k=r['site']
        assert strings(local[k]['tl'])==r
        assert rows[k][:2]==[float(r['longitude']),float(r['latitude'])]
        assert all(not rows[k][i] for i in (4,5,14))
        pairs=[tuple(map(float,s.split())) for s in r['east_north'].split(',')]
        assert len(pairs)==int(r['vertices'])
        if k=='TLM-7':assert pairs[3]==pairs[4]
        x,y=map(float,[r['point_e'],r['point_n']])
        # Even-odd test on the published vertex order, independent of GEOS.
        edges=list(zip(pairs,pairs[1:]+pairs[:1]))
        assert sum((b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b) for (a,b),(c,d) in edges)%2
        assert abs(abs(sum((a-x)*(d-y)-(c-x)*(b-y) for (a,b),(c,d) in edges))/2-float(r['area_m2']))<.001
    yb={r['facility']:r for r in table('Vugg-Yearbook.csv') if r['code'] in ('MU','TL','TT')}
    assert len(reviews)==len(yb)==14 and {r['facility'] for r in reviews}==set(yb)
    assert data['islandReviews'].keys()==yb.keys()
    for r in reviews:
        fid=r['facility']
        assert r==strings(data['islandReviews'][fid]) and r['site']==yb[fid]['site']
        if r['site']:
            assert yb[fid]['descriptor']=='Blue limestone'
            assert local[r['site']]['tt']['facility']==fid
    assert [t['facility'] for t in reviews if t['candidate']]==['MUS0015']
    assert len([v for v in reviews if v['site']])==4
    print('Checked 59 mining notices, seven area panels, survey centroid and 14 yearbook decisions.')


def sources(table):
    import island_licences as ic
    import nea
    import shapely as sh
    from pyproj import Transformer
    from pyproj.transformer import TransformerGroup
    land=nea.countries()
    for k,digest in ic.SHA.items():
        assert hashlib.sha256(Path(ic.file(k)).read_bytes()).hexdigest()==digest
    assert [strings(ic.gamma(land['MU']))]==table('Vugg-St-Julien.csv')
    assert list(map(strings,ic.trinidad(land['TT'])))==table('Vugg-Trinidad-notices.csv')
    assert list(map(strings,ic.timor(land['TL'])))==table('Vugg-Timor-areas.csv')
    assert list(map(strings,ic.reviews()))==table('Vugg-Island-review.csv')
    def pages(k):
        import subprocess
        return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',ic.file(k),'-']).decode().split('\f')
    report=pages('tteiti')
    gaz=pages('tt25')
    assert 'Bramsthan' in pages('mumyb')[4] and 'Laventure' in pages('mumyb')[4]
    assert 'Tumbason' in pages('ttmyb')[4]
    award=pages('tl22')[82]
    for num in range(1,11):assert f'{num:02d}/2022' in award
    t,=[tr for tr in TransformerGroup(4326,2067,always_xy=True).transformers if 'Naparima 1955 to WGS 84 (2)' in tr.description]
    for r in table('Vugg-Trinidad-notices.csv'):
        x,y=t.transform(float(r['trial_lon']),float(r['trial_lat']))
        assert abs(x-float(r['east_m']))<.12 and abs(y-float(r['north_m']))<.12
        if r['comparison']:
            p=int(r['comparison_url'].split('=')[-1])
            ha=r['comparison'].split(' · ')[-1].split()[0]
            assert ha in report[p-1]
        if r['file']=='icl-tt25.pdf':
            text=gaz[int(r['page'])-1].split('1520')[-1].replace(',','')
            assert r['east_m'] in text and r['north_m'] in text
    for r in table('Vugg-Timor-areas.csv'):
        poly=sh.Polygon([list(map(float,s.split())) for s in r['east_north'].split(',')])
        pt=Transformer.from_crs(4326,int(r['epsg_inferred']),always_xy=True).transform(float(r['longitude']),float(r['latitude']))
        assert poly.contains(sh.Point(pt))
    print('Replayed seven PDF fingerprints, grid and interior tests. Scanned tables require visual transcription review.')

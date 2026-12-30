"""Check the public study and, with --sources, the original evidence."""
from pathlib import Path
import sys,json,csv,hashlib,math,re
from collections import Counter

root=Path('../..')
manifest=json.loads((root/'provenance.json').read_bytes())
encoded=(root/'Vugg-Tanzania.json').read_bytes()
assert b'const tanzaniaData='+encoded.strip()+b';' in (root/'index.html').read_bytes()
assert set(manifest['tanzania_audits'])=={f.name for f in root.glob('Vugg-Tanzania*') if f.suffix in ('.json','.csv')}
for name,h in manifest['tanzania_audits'].items():
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h,name
tables={}
for name,(cols,*data) in json.loads(encoded).items():
    with (root/f'Vugg-Tanzania-{name}.csv').open(encoding='utf-8-sig',newline='')as fp:
        it=csv.reader(fp)
        assert next(it)==cols
        for actual,row in zip(it,data,strict=True):
            for field,v in zip(actual,row,strict=True):
                if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) and not re.fullmatch(r'[+-]\d+(?:\.\d+)?',v):
                    assert field.startswith("'")
                    field=field[1:]
                assert field==('' if v is None else str(v)),(name,field,v)
    tables[name]=[dict(zip(cols,r,strict=True))for r in data]
assert {n:len(t)for n,t in tables.items()}==dict(sites=135,areas=2,links=6,sources=12,spectra=4,stages=5,fluids=5)
sites=tables['sites']
assert len({r['key'] for r in sites})==135
assert sum(bool(r['repeat'])for r in sites)==78
assert all(r['gold']==('Gold' if 'gold'in r['name'].lower() else '')for r in sites)
assert Counter(r['decision'] for r in sites).most_common(4)==[('Assessment point',88),('Check district and date',27),('Shared coordinate',9),('River, gulf or village',6)]
assert len({(r['longitude'],r['latitude']) for r in sites if r['site']})==88
assert sum(bool(r['gold'])for r in sites if r['site'])==72
assert sum(r['survey_sites']for r in tables['areas'])==5
assert len({r['facility']for r in tables['links']})==4 and len({r['site']for r in tables['links']})==3
assert [(r['panel'],r['plot'],r['caption'])for r in tables['spectra'] if r['plot']!=r['caption']]==[('B','1','2a')]
assert all('GHDD0302-13A'==r['section'] for k in ('stages','spectra','fluids')for r in tables[k])
assert [(r['type'],r['NaCl_eq_low'],r['NaCl_eq_high'])for r in tables['fluids']if r['phase']=='Aqueous']==[('2b',2.9,25.3),('3b',0,29)]
def verify_map(rows):
    marked={r['site']:r for r in sites+tables['areas'] if r['site']}
    assert set(marked)=={k for k in rows if k.startswith(('TSP-','TDF-'))}
    for k,r in marked.items():
        row=rows[k]
        assert row[:4]==[float(r['longitude']),float(r['latitude']),r['name'],'Tanzania']
        assert (row[4] or '')==r.get('gold','Diamond'),row
    tz={k for k,r in rows.items() if r[3]=='Tanzania'}
    minex={k for k in tz if k.startswith('MXA-')}
    assert len(tz-minex)==141 and len(minex)==20 and len(tz)==161
    assert {'MXA-59953','TDF-2'}<=tz

if '--sources' in sys.argv:
    import tanzania_study as st
    from tanzania_sites import pdf,D,MAP,ticks,SURVEY
    import numpy as np
    from PIL import Image
    assert st.sources()==tables['sources']
    assert st.links()==tables['links'] and st.screen()==sites
    assert list(st.areas())==tables['areas']
    assert json.loads((D/'hdxshow.json').read_bytes())['result']['resources'][0]['broken_link']
    primary=pdf(D/'tsip.pdf')
    for r in sites:
        for p in [r['page'],r['repeat']]:
            if not p:continue
            raw=primary[p-1]
            assert r['latitude']+' '+r['longitude'] in ' '.join(raw.split())
            assert r['key'][3:] in (raw+primary[p])
    assert '174 active pits' in pdf(SURVEY)[32]
    Image.MAX_IMAGE_PIXELS=150000000
    with Image.open(MAP)as im:
        assert im.size==(14043,9933)
        for x in ticks[0]:
            a=np.array(im.crop((int(x)-2,231,int(x)+3,243)))[:,:,:3].mean((0,2))
            assert a[2]+60<max(a)
        for y in ticks[1]:
            a=np.array(im.crop((246,int(y)-2,258,int(y)+3)))[:,:,:3].mean((1,2))
            assert a[2]+60<max(a)
        for r in tables['areas']:
            x,y=r['left_px'],r['top_px']
            crop=np.array(im.crop((x-100,y-100,x+101,y+101)))
            ys,xs=np.where((crop==[102,80,113,255]).all(axis=2))
            assert min(xs)+max(xs)==200 and min(ys)+max(ys)==200
    t=pdf(st.thesis)
    assert 'GHDD0302-13A' in t[124] and '122 fluid inclusions' in t[126]
    assert 'Type 2a' in t[129] and '57.1' in t[129]
    assert all(s in t[133] for s in ('Appendix 7.1','2.9 – 25.3','0 – 29.0','0.55 – 1','0.45 – 1'))
    assert 'less than 0.45' in t[135] and 'less than 0.45' in t[139]
    assert all(s in t[i-1] for i,s in [(135,'-24.6'),(136,'120 and 244'),(140,'-30.5'),(140,'110 to 280')])
    assert st.geita()=={k:tables[k]for k in ['spectra','stages','fluids']}
print('Checked Tanzania assessments, groups, six commodity links and Geita Hill evidence.')

"""Replay the GSJ, Khajuu Ulaan and Japanese fluid review."""
from pathlib import Path
from collections import Counter
from decimal import Decimal as Dec
import json,re,hashlib

def verify(data,rows,table,manifest,original):
    import naito as n
    d={}
    for k in n.NAMES:
        name='Vugg-Naito-'+k+'.csv'
        assert n.sha((n.ROOT/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        if k!='sources':
            assert len(d[k])==len(set(r['id']for r in d[k]))
            assert all(re.fullmatch('[A-Za-z0-9-]+',r['id'])for r in d[k])
    assert list(map(len,d.values()))==[12981,13026,17,45,25,24,10,27,8,77]
    assert data['naito']==n.compact(d)
    cat={r['id']:r for r in d['catalogue']}
    placed=[r for r in cat.values()if r['site']]
    assert {k for k in rows if k.startswith('GSJ-')}=={r['site']for r in placed}
    assert Counter(r['decision']for r in cat.values())=={'Mapped':10411,'History unclear':1290,
        'No mining indicated':800,'Oil or gas group':419,'No single polygon':48,'Island attribution held':13}
    assert Counter(r['work_status']for r in placed)=={'2':9577,'1':834}
    assert len({r['region']for r in placed})==47 and sum(bool(r['printed'])for r in placed)==2324
    assert Counter(r['group']for r in placed)=={'1':6710,'2':2624,'3':1077}
    for r in placed:
        assert r['site']=='GSJ-'+r['original']and r['town']and r['unit']and r['kind']not in ('301','303')
        v=rows[r['site']]
        assert v[:5]==[float(r['lon']),float(r['lat']),r['name'],'Japan',r['material']]
        assert v[6]==r['history']and data['regional'][r['site']]['url']==r['map_uri']
    for k,(_,after,_)in n.ERRATA.items():assert cat['J'+k]['printed']==after
    changes={r['id']:r for r in d['editions']}
    assert Counter(v['decision']for v in changes.values())=={'Earlier only':45,'Later only':3521,'Same coordinates':4727,
        'Over 1 km':78,'Within 1 km':4655}
    assert {k for k,v in changes.items()if v['current']=='Outside'}=={'E2622'}
    assert changes['E2622']['prior']=='Inside'and not cat['J2622']['site']
    assert changes['E2014']['current']=='Inside'and changes['E2014']['prior']=='Outside'
    assert sum(int(r['count'])for r in d['sheets'])==2175
    assert Counter(v['bounds']for v in changes.values()if v['prior']=='Outside')=={'S2014':30}
    assert {r['id']:r['site']for r in d['facilities']if r['site']}==n.PLACE
    y={r['entry']:r for r in table('Vugg-Yearbook.csv')if r['code']=='JP'}
    assert len(y)==46 and sum(bool(r['site'])for r in y.values())==11
    for r in d['facilities']:
        for key in r['entries'].split(' | '):assert y[key]['site']==r['site']and y[key]['facility']==r['id']
        if r['reference']:assert cat[r['reference']]['site']==r['site']
    claims={r['id']:r for r in d['khajuu']}
    assert all('3'in claims[k]['body']and claims[k]['fund']=='10887'for k in ('K783','K785'))
    assert claims['K783']['codes']!=claims['K785']['codes']and claims['K784']['body']=='7a'
    assert claims['P2']['scope']=='Project'and not claims['P2']['body']
    for code in {v['code']for v in d['vertices']}:
        for year in ('2022','2024'):
            group=[v for v in d['vertices']if v['code']==code and v['year']==year]
            if year=='2024'and code in ('MV-006454','MV-012203'):assert not group;continue
            assert sorted(v['vertex']for v in group)==list('1234')
            for v in group:
                metres=float(v['metres'])
                if code=='MV-016879':assert .10<metres<.15
                else:assert 63.6<metres<64.1 and float(v['east'])>float(v['lon'])and float(v['north'])>float(v['lat'])
    for r in d['raman']:
        q=Dec(r['peak_cm1'])-Dec('2916.22')
        p=-(Dec('.1576586')*q**5+Dec('1.981869')*q**4+Dec('9.861147')*q**3+Dec('22.10879')*q**2+
            Dec('64.79783')*q+Dec('2.441317'))/10
        assert str(q)==r['shift_cm1']and round(p,5)==Dec(r['replay_MPa'])
        assert abs(p-Dec(r['published_MPa']))<Dec('.02')
        assert Dec(r['lower_MPa'])<=Dec(r['published_MPa'])<=Dec(r['upper_MPa'])
    fluids={v['id']:v for v in d['fluids']}
    for phase in ('Liquid','Bubble'):
        assert sum(Dec(v['low'])for v in fluids.values()if v['kind']=='Model'and v['scope']==phase)==1
    assert fluids['AS6']['host']=='Anhydrite'and fluids['AS7']['low']=='0.0'
    assert [v['id']for v in d['growth']if v['kind']=='Order unresolved']==['G6','G8']
    if not original:return
    for r in d['sources']:
        f=Path(r['path'])
        with f.open('rb')as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==r['sha256'],f
        assert f.stat().st_size==int(r['bytes'])
    import pyogrio as ogr,shapely as sh
    meta,_,geo,cols=ogr.raw.read('/vsizip/'+(n.D/'069_2015_SHP.zip').as_posix()+'/mine_jp.shp',return_fids=True)
    points=sh.get_coordinates(sh.from_wkb(geo))
    old=json.loads(n.unpack(n.OLD))['features']
    assert len(old)==len(points)==9505
    for i,t in enumerate(old):
        assert {k:str(v[i]or '')for k,v in zip(meta['fields'],cols)}=={a[:10]:str(x)for a,x in t['properties'].items()}
        assert list(points[i])==t['geometry']['coordinates']
    fresh=n.datasets()
    for k in d:assert d[k]==fresh[k],k
    print('GSJ · 9,505 paired features, 12,981 symbols, 45 facilities. Khajuu · 24 corners. Japan · 10 methane peaks.')

def inspect_earlier_inventory():
    """Compare ten named candidates against the original USGS DBF and published sheet rows.
    This separate diagnostic does not change positions, assignments or the packaged data.
    """
    import csv
    import pyogrio as ogr
    from pyproj import Geod
    root=Path(__file__).resolve().parents[2]
    def read(name):
        with (root/('Vugg-'+name+'.csv')).open(encoding='utf-8-sig',newline='')as fp:return list(csv.DictReader(fp))
    source=next(v for v in read('regional-sources')if v['file']=='asia22.zip')
    archive=Path(__file__).resolve().parent/'asia22.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==source['sha256']
    info,ids,_,columns=ogr.raw.read('/vsizip/'+archive.as_posix()+'/ASIA_DATA.shp',return_fids=True)
    data={int(i)+1:dict(zip(info['fields'],line))for i,line in zip(ids,zip(*columns))}
    cat={int(r['original']):r for r in read('Naito-catalogue')}
    positions=read('footprint-points')
    assert len({v['footprint']for v in positions if v['record'].startswith('GSJ-')})==14
    assert sum(v['record'].startswith('GSJ-')for v in positions)==17
    for key,expected in [('TW-41026',{'GSJ-12256','GSJ-1497'}),('TW-41114',{'ASI-978','GSJ-11946'})]:
        assert {r['record']for r in positions if r['footprint']==key}==expected
    geod=Geod(ellps='WGS84')
    def minutes(s):
        degrees,mins=map(int,re.findall(r'\d+',s))
        return degrees+mins/60
    # A printed name can recur. Compare both reported coordinate fields before proposing a repair.
    for i,k in [(932,10450),(968,8231),(972,1554),(977,8112),(978,11946),(981,1497),(982,1680),
                (983,11238),(979,596),(973,11532),(972,1497)]:
        a=data[i];r=cat[k]
        assert a['COUNTRY']=='Japan'and a['POSITION']==i and a['YEAR']==2007
        assert a['COMMODITY'].startswith('Gold'if i==932 else 'Limestone')
        p=a['DDLONG'],a['DDLAT']
        q=minutes(a['DMSLONG']),minutes(a['DMSLAT'])
        def distance(t):return geod.inv(*t,float(r['lon']),float(r['lat']))[-1]
        print('| ASI-%d | GSJ-%d | %s | %.1f | %.1f |'%(i,k,a['FAC_NAME'],distance(p),distance(q)))

if __name__=='__main__':inspect_earlier_inventory()

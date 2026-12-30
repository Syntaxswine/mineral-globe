"""Independent reconstruction of survey cards, chronology and omission decisions."""
import csv
import gzip
import json
import sys
from collections import Counter,defaultdict

def verify(data,rows,table):
    sources={r['file']:r for r in table('Vugg-regional-sources.csv')}
    reg=data['regional']
    assert table('Vugg-Bukuka-catalogue.csv')==data['findingAids'] and len(data['findingAids'])==21
    for aid in data['findingAids']:
        assert aid['sha256']==sources[aid['file']]['sha256'] and aid['url']==sources[aid['file']]['input_or_query']
    if '--sources' in sys.argv:
        import field_registers
        assert field_registers.bukuka_aids()==data['findingAids']
    ip={r['site']:r for r in table('Vugg-IPIS-sites.csv')}
    visits=table('Vugg-IPIS-visits.csv')
    groups=defaultdict(list)
    assert len(ip)==3829 and len(visits)==len({(r['file'],r['id']) for r in visits})==8333
    for v in visits:
        s=ip[v['site']]
        assert s['pcode']==v['pcode'] and s['sha256']==v['sha256']==sources[v['file']]['sha256']
        assert v['attribution']==s['attribution']=='Source: IPIS – International Peace Information Service vzw'
        groups[v['site']].append(v)
    assert set(groups)==set(ip)
    assert sum(sum(v['visit_onsite']=='1' for v in vs) for vs in groups.values())==7021
    assert sum(v['source']=='thirdparty' for v in visits)==1724
    assert len(visits)-len(set((v['pcode'],v['visit_date']) for v in visits))==38
    assert sum(v['location_origin']=='approx' for v in ip.values())==474
    for key,s in ip.items():
        items=groups[key]
        assert s['site']==s['pcode'][:3].upper()+'-'+s['pcode'][-5:]
        assert items==sorted(items,key=lambda a:(a['visit_date'],int(a['id'])),reverse=True)
        assert len(items)==int(s['observations']) and sum(int(r['visit_onsite']) for r in items)==int(s['onsite'])
        assert sum(r['source']=='thirdparty' for r in items)==int(s['third_party'])
        assert s['first_date']==items[-1]['visit_date'] and s['last_date']==items[0]['visit_date']
        assert (len({(a['m1'],a['m1_specify']) for a in items if a['m1']})>1)==bool(int(s['different_primary']))
        if key=='COD-02871':
            assert key not in rows and key not in reg and 'Burundi' in s['decision']
            continue
        assert s['decision']=='mapped'
        assert rows[key][:5]==[float(s['longitude']),float(s['latitude']),s['name'],s['country'],s['reported']]
        assert {k:str(v) for k,v in reg[key]['survey'].items()}==s
        for i,j in zip(items,reg[key]['observations'],strict=True):
            assert all(str(v)==i[k] for k,v in j.items())
    assert len({k for k in rows if k.startswith(('CAF-','COD-'))})==3828
    assert sum(int(s['different_primary']) for s in ip.values())==203
    assert [d['m1'] for d in groups['CAF-00051']]==['gold','diamond']
    assert rows['CAF-00004'][:2]==rows['CAF-00008'][:2]!=rows['CAF-00005'][:2]==rows['CAF-00002'][:2]
    ic=table('Vugg-ICPE.csv')
    assert len(ic)==len({(r['detail_row'],r['item']) for r in ic})==4697
    verdicts={a['s3ic']:a['decision'] for a in ic}
    assert len(verdicts)==4165 and Counter(verdicts.values())=={
        'mapped':2078,'insufficient precision':1175,'existing inventory ID candidate':583,
        'other or unspecified subdivision':188,'no matching point':126,'construction':8,
        'outside map interior':4,'identity check':3}
    grouped=defaultdict(list)
    for a in ic:
        assert a['geo_sha256']==sources['icpe-20190928.geojson.gz']['sha256']
        assert a['detail_sha256']==sources['icpe_detail.json.gz']['sha256']
        k='ICPE-'+a['s3ic'].replace('.','').zfill(10)
        assert verdicts[a['s3ic']]==a['decision']
        if a['candidate']:
            assert a['candidate'] in rows and int(k[5:])==int(a['candidate'][4:])
        if a['decision']!='mapped':
            assert k not in rows and not a['site']
            continue
        assert a['precision']=='Coordonnées précises' and a['name_comparison'] in ('exact','punctuation')
        assert a['site']==k and not a['candidate']
        assert rows[k][:2]==[float(a['longitude']),float(a['latitude'])]
        assert rows[k][3:6]==['France','','']
        p=reg[k]['icpe']
        assert p['id']==a['s3ic'] and (p['geo'],p['detail'])==(int(a['geo_row']),int(a['detail_row']))
        if a['section'] in ('1','1a','1b'):grouped[k].append(a)
    assert set(grouped)=={k for k in rows if k.startswith('ICPE-')}
    for k,values in grouped.items():
        for a,item in zip(values,reg[k]['icpe']['entries'],strict=True):
            assert all(('' if val is None else str(val))==a[name] for name,val in item.items())
    assert sum(len({v['status'] for v in group})>1 for group in grouped.values())==179
    yt=table('Vugg-Mayotte.csv')
    assert [r['material'] for r in yt]==['Basalt','Basalt','Phonolite']
    for a in yt:
        assert {k:str(v) for k,v in reg[a['site']]['mayotte'].items()}==a
        assert a['sha256']==sources['may-copil.pdf']['sha256']
        assert rows[a['site']][:2]==[float(a['longitude']),float(a['latitude'])]
        assert 4900<float(a['metres_per_pixel'])*78<5100
    if '--sources' in sys.argv:
        verify_raw(ip,visits,ic,yt,rows)
    print('Checked 8,333 observations, 4,697 ICPE items, 3 symbols and the off-map decisions.')

def verify_raw(ip,visits,ic,yt,rows):
    import shapely as sh
    import field_registers,mayotte
    land=field_registers.regions()
    for cc,iso in [('caf','CF'),('cod','CD')]:
        name=cc+'_mines_opendata.csv'
        with open(name,encoding='utf-8-sig',newline='') as f:
            orig=list(csv.DictReader(f))
        audit={int(r['record']):r for r in visits if r['file']==name}
        assert set(audit)==set(range(2,len(orig)+2))
        for j,raw in enumerate(orig,2):
            d=audit[j]
            for k in ['id','source','pcode','visit_date','visit_onsite','m1','m2','m3','m1_specify','m2_specify','m3_specify','mineral_origin','exploitation']:
                assert d[k]==raw.get(k,'')
            assert d['work_units']==raw.get('n_chantiers',raw.get('n_pits'))
            assert d['region']==raw.get('province',raw.get('prefecture')) and d['district']==raw.get('territoire',raw.get('sousprefecture'))
            site=ip[d['site']]
            for k in ('longitude','latitude','location_origin','name'):assert site[k]==raw[k]
            xy=sh.Point(float(raw['longitude']),float(raw['latitude']))
            assert xy.distance(sh.from_wkb(raw['geom']))<.0000071
            assert land[iso].contains(xy)==(site['decision']=='mapped')
    with gzip.open('icpe_detail.json.gz') as f:source=json.load(f)
    with gzip.open('icpe-20190928.geojson.gz') as f:geo=json.load(f)['features']
    keys={(i,j) for i,r in enumerate(source,1) for j,s in enumerate(r['details'] or [],1) if s['rubrique']=='2510'}
    for a in ic:
        i,j=int(a['detail_row']),int(a['item'])
        keys.remove((i,j))
        parent=source[i-1]
        assert a['s3ic']==parent['id'] and a['establishment']==parent['etat_activite']
        item=parent['details'][j-1]
        for k,b in [('section','ali'),('authorised','date_autorisation'),('status','etat_activite'),('volume','volume'),('unit','unite'),('regime','regime_autorise')]:
            assert a[k]==('' if item[b] is None else str(item[b]).strip())
        if a['geo_row']:
            feature=geo[int(a['geo_row'])-1]
            assert feature['properties']['code_s3ic']==a['s3ic']
            assert feature['geometry']['coordinates']==[float(a['longitude']),float(a['latitude'])]
    assert not keys
    def match(name,expected):
        def check(fn,new):
            assert fn==name and len(new)==len(expected)
            for r,v in zip(new,expected,strict=True):
                assert {k:'' if val is None else str(val) for k,val in r.items()}==v
        return check
    skip=lambda *args,**kwargs:None
    field_registers.icpe(skip,match('Vugg-ICPE.csv',ic),land,rows)
    mayotte.register(skip,match('Vugg-Mayotte.csv',yt),land['YT'])

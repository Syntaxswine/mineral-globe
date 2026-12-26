"""Recount the ČGS selections, both directions of spatial links, study cells and source hashes."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def verify(data, rows, table, manifest, original):
    def read(name):
        file = 'Vugg-'+name+'.csv'
        assert sha256((ROOT/file).read_bytes()).hexdigest()==manifest['audits'][file]
        return table(file)

    def stringify(items):
        return [{k:'' if v is None else str(v) for k,v in r.items()} for r in items]

    study = data['czech']
    deposits = study['deposits']
    controls = read('Czech-controls')
    drawings = read('Czech-deposits')
    observations = read('Czech-observations')
    districts = read('Czech-districts')
    compare = read('Czech-intersections')
    assert len(drawings)==len({r['cislo_gf'] for r in drawings})==len({r['check_objectid'] for r in drawings})==2245
    assert len({r['cis_loz'] for r in drawings})==1523
    assert Counter(r['excluded'] for r in drawings)=={'':1551,'borehole':113,'unmined':581}
    assert {r['site'] for r in drawings}-{''}=={'CZB-'+n for n in deposits}=={k for k in rows if k.startswith('CZB-')}
    assert len(deposits)==1012
    for r in drawings:
        k=r['site']
        if not k:
            assert r['tezba']=='dosud netěženo' or r['tezba'].endswith('z vrtu')
            continue
        assert rows[k][:4]==[float(r['marker_lon']),float(r['marker_lat']),r['nazev_loz'],'Czech Republic']
        assert data['regional'][k]['raw']==r['surovina']
        assert [r['cislo_gf'],int(r['objectid']),r['signatury'] or None,int(r['check_objectid'])] in deposits[k[4:]]['drawings']
    assert len(observations)==len({r['key'] for r in observations})==30966
    assert Counter(r['withheld'] for r in observations)=={
        '':30877,'missing geometry':54,'missing coordinate field':1,'geometry differs from fields':34}
    assert not any(k.startswith('CZO-') for k in rows)
    dd = {r[0]:r for r in study['dd']}
    assert len(dd)==len(study['dd'])==30877
    reverse = defaultdict(list)
    for r in observations:
        i=int(r['id_dd'])
        if r['withheld']:
            assert i not in dd and not r['latitude'] and not r['inside_B']
            continue
        a=dd[i]
        assert a[1:5]==[float(r['longitude']),float(r['latitude']),r['nazev_dila'],r['kategorie_dila']]
        assert (a[7] or '')==r['surovina'] and (a[12] or '')==r['signatury']
        assert ' | '.join(a[14])==r['inside_B']
        for n in a[14]:
            reverse[n].append(i)
    assert Counter(len(d[-1]) for d in dd.values())=={0:27862,1:2414,2:436,4:165}
    assert len(reverse)==202 and all(deposits[n]['dd']==reverse[n] for n in deposits)
    assert len(districts)==len(study['districts'])==969 and sum(not r['deposits'] for r in districts)==195
    assert len(compare)==1353 and len({r['site'] for r in compare})==1012
    assert sum(bool(r['district']) for r in compare)==1062
    edges = {(n, d['comparison'][0]) for n,d in deposits.items() if d['comparison'][0]!='CZ'}
    assert Counter(w for n,w in edges)=={'PL':8,'DE':6}
    assert len({r['site'] for r in compare if not r['inside_districts'] and r['district']})==99
    for r in compare:
        k=r['site']
        assert r['country']=='CZ' and float(r['inside_border_m'])>0
        assert r['world']==data['pointChanges'].get(k,'CZ')
        if r['district']:
            assert k in study['districts'][r['district']]['deposits'].split(' | ')
    assert read('Diego-Garcia')==stringify([study['diego']])
    assert rows['IOR-1'][:2]==[72.45161,-7.31264] and data['pointChanges']['IOR-1']==''
    t=study['trebic']
    assert read('Trebic-inclusions')==stringify(t['readings'])
    assert read('Trebic-evidence')==stringify(t['evidence'])
    assert len(t['evidence'])==6 and len(t['readings'])==8
    assert [d['Th_tot_C'] for d in t['readings']]==['251–377','265–333','162–234','250–382','303–393','248–365','208–397','']
    assert [d['host'] for d in t['readings']]==['Tourmaline','Quartz','Quartz','Tourmaline','Quartz','Tourmaline','Quartz','Quartz']
    assert t['readings'][-1]['decrepitation_C']=='317' and t['readings'][-1]['Tm_clathrate_C']=='15,2'
    if original:
        import czech
        assert czech.district_notes() in (ROOT/'Vugg-Czech.md').read_text(encoding='utf8')
        for r in controls:
            assert czech.digest(r['file'])==r['sha256'] and r['url']==czech.CONTROLS[r['file']]
        def match(name,items):
            assert table(name)==stringify(items),name
        fresh=czech.register(lambda *a,**kw:None,{},match)
        czech.augment({'czech':fresh},match)
        assert fresh==study
    print('Checked 1,012 deposits, 30,966 DD decisions, 969 districts, eight thermal groups and Diego Garcia.')

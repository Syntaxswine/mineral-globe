"""Replay INEGI symbols and separate the Mexican and South Georgia evidence streams."""
from collections import Counter,defaultdict
from pathlib import Path
from math import isclose

def verify(data,rows,table,manifest,original):
    import plata as g
    d={}
    for k in g.NAMES:
        name='Vugg-Plata-'+k+'.csv'
        assert g.sha((Path('../..')/name).read_bytes())==manifest['audits'][name]
        d[k]=table(name)
        key='file'if k=='sources'else 'id'
        assert len({r[key]for r in d[k]})==len(d[k])
    assert list(map(len,d.values()))==[8531,144,278,343,18,252,4,38,6,16,95,307]
    assert data['plata']==g.compact(d)
    sheets={r['id']:r for r in d['sheets']}
    assert len({s['sheet']for s in sheets.values()})==143
    assert sum(not s['layer']for s in sheets.values())==7
    assert sum(bool(int(s['mines'])+int(s['banks']))for s in sheets.values())==104
    assert len({(s['shp_sha256'],s['dbf_sha256'])for s in sheets.values()if s['sheet']=='F13-9'})==1
    positions=defaultdict(set)
    main={r['id']:r for r in d['symbols']if r['decision']=='Mapped'}
    ids={r['site']for r in main.values()}
    assert ids=={k for k in rows if k.startswith(('MXN-','MXD-','MXB-'))}
    assert Counter(k[:3]for k in ids)=={'MXN':4282,'MXD':1259,'MXB':685}
    assert len({r['state']for r in main.values()})==31
    assert sum(not r['material']for r in main.values())==718
    assert Counter(r['world_conflict']for r in main.values()if r['world_conflict'])=={'US':2,'unassigned':1}
    assert sum(r[3]=='Mexico'for r in rows.values())==14260
    for r in d['symbols']:
        assert r['sheet']==sheets[r['upc']]['sheet']
        assert r['sheet']!='E14-7'
        if r['decision']=='Context only':
            assert not r['site'] and r['kind'] in ('Volcanic centre','Geothermal zone')
            continue
        ref=main[r['site'][4:]]
        assert all(r[k]==ref[k]for k in ('kind','group','zone','x','y','fc','material','purpose'))
        assert r['id']in ref['group'].split()
        row=rows[r['site']]
        assert row[:2]==[float(r['lon']),float(r['lat'])]and row[3]=='Mexico'
        assert [row[4],row[5]]==[r['material'].partition(', ')[i]for i in (0,2)],(r['id'],row[4:6],r['material'])
        positions[r['zone'],r['x'],r['y']].add(r['site'])
    assert Counter(map(len,positions.values()))=={1:6095,2:61,3:3}
    ell=g.pyproj.Geod(ellps='WGS84')
    assert Counter(r['relation']for r in d['comparisons'])=={'Same set':124,'Shared label':103,'Different labels':36,'Missing label':15}
    for r in d['comparisons']:
        a,b=main[r['national']],main[r['detail']]
        assert not a['zone'] and b['zone']
        length=ell.inv(float(a['lon']),float(a['lat']),float(b['lon']),float(b['lat']))[2]
        assert length<=1000 and abs(length-float(r['metres']))<=.0051
    assert sum(int(r['n'])for r in d['directory'])==3380
    assert [r['example_m']for r in d['directory']if r['example_m']]==['0.499']
    groups={r['id']:r for r in d['groups']}
    assert sum(int(r['n'])for r in groups.values())==50
    assert sum(r['Th_C']=='N.D.#'for r in groups.values())==4
    assert Counter(v['basis']for v in d['elements'])=={'LA-ICP-MS mean':180,'Lowest detection limit':54,'Derived chloride standard':18}
    assert [v['Ag_ppm']for v in d['averages']]==['5.9444','6.1389','9.402','9.52']
    assert groups['F3']['figure_ids']=='A13–15'and groups['F3']['band']=='2'and groups['F3']['issue']
    assert [r['id']for r in groups.values()if float(r['partial_charge'])>1]==['F1','F4']
    for k,r in groups.items():
        v={t['element']:t['ppm']for t in d['elements']if t['group']==k}
        assert len(v)==14 and v['Ag']==r['Ag_ppm']
        assert float(r['reduced_charge'])<1
        assert isclose((float(v['K'])/39.0983+float(v['Ca'])/20.039)*35.45/float(v['Cl']),float(r['partial_charge']),abs_tol=.000005)
    co=d['coahuila']
    assert [sum(int(r['n'])for r in co[a:b])for a,b in [(0,10),(10,29),(29,38)]]==[958,555,350]
    assert [r['id']for r in co if r['salt_unit']=='wt% CaCl2']==['C32','C35','C36','C37']
    assert all(bool(r['salinity'])==bool(r['process'])==bool(r['salt_unit'])for r in co)
    assert co[37]['process']=='Halite dissolution'and co[37]['transition_C']=='180 to 230'
    assert sum(int(r['n'])for r in d['pilote'])==169
    assert d['pilote'][1]['KCl_wt_pct']=='11.3 to 12.9'and '4.1–4.9'in d['pilote'][1]['issue']
    assert d['harbour'][90]['feature']=='Quarry' and not d['harbour'][90]['gid']
    assert d['harbour'][55]['feature']==d['harbour'][37]['basberg']=='Cemetery'
    assert d['harbour'][72]['feature'].startswith('Brutus')and 'Brutus'in d['harbour'][36]['plan']
    if not original:return
    for f in d['sources']:
        assert Path(f['path']).stat().st_size==int(f['bytes']) and g.digest(f['file'])==f['sha256']
    assert d==g.datasets()

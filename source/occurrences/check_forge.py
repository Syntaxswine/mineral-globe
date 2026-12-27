"""Replay the project joins and the Norrbotten supplemental workbook with --sources."""
from collections import Counter,defaultdict
from statistics import mean

def verify(data,rows,table,manifest,original):
    import forge as f,forge_studies as m
    t={}
    for k in m.NAMES:
        file='Vugg-Forge-'+k+'.csv'
        assert f.sha((f.ROOT/file).read_bytes())==manifest['audits'][file]
        t[k]=table(file)
    assert m.public(t)==data['forge']
    p={r['project']:r for r in t['projects']}
    assert len(p)==len(t['projects'])==7894
    assert Counter(r['decision']for r in p.values())=={'Map':6809,'No working status':1061,'Competing positions':9,'Check country':13,'Country only':2}
    sites={k for k in rows if k.startswith(('GIO-','GCO-')) and k.count('-')==1}
    assert sites=={r['site'] for r in p.values()if r['site']}
    assert Counter(k[:3]for k in sites)=={'GIO':791,'GCO':6018}
    assert len({r['iso']for r in p.values()if r['site']})==88
    assert sum(r['shared']!=''for r in p.values())==322
    by=defaultdict(list)
    for r in t['events']:by[r['project']].append(r)
    assert set(p)==set(by) and len(t['checks'])==401
    assert Counter(r['layer']for r in t['events'])=={'GIOMT':980,'GCMT':7144,'SMP':292}
    for code,r in p.items():
        k=r['site']
        assert (r['decision']=='Map')==bool(k)
        g=by[code]
        if not k:
            assert not any(r[x]for x in ('chosen_row','lat','lon','facility'))
            continue
        h=[v for v in g if v['ordinal']==r['chosen_row']]
        assert len(h)==1 and h[0]['geometry']=='Point'
        assert h[0]['status'] in f.ORDER[:4] and h[0]['accuracy']!='country-level only'
        assert rows[k][:2]==[float(h[0]['lon']),float(h[0]['lat'])]==[float(r['lon']),float(r['lat'])]
        assert rows[k][3]==r['country'] and data['regional'][k]['project']==code
        if r['shared']:
            for other in r['shared'].split(' | '):assert k!=other and rows[k][:2]==rows[other][:2]
    assert p['M5576']['decision']==p['M0056']['decision']=='Check country'
    assert p['M3324']['decision']=='Competing positions'
    assert p['M3295']['status']=='mothballed | closed'
    for k,i in [('GCO-3295',8771),('GIO-100000129356',9133)]:
        z=data['nz']['shore'][k]
        assert z[0]=='inside'and z[2]==i
    links={r['facility']:r['site']for r in t['facilities']if r['project']}
    assert links==f.PLACEMENTS and len(set(links.values()))==len(links)==188
    assert Counter(r['decision']for r in t['facilities'])=={'Operation reference':188,'Prior placement':18,'Unplaced':187}
    # SWAsia locates the named operation without choosing one of its two tracker candidates.
    manoharpur,=[v for v in t['facilities']if v['facility']=='IND0793']
    assert manoharpur['site']=='SWA-IND275' and not manoharpur['project'] and len(manoharpur['other'].split(' | '))==2
    book=table('Vugg-Yearbook.csv')
    assert sum(r['facility']in links for r in book)==305
    assert {r['facility']:r['site']for r in book if r['site'].startswith('GIO-')}==links
    assert links['IND0771']!=links['IND1218'] and 'IND0801'not in links
    visits={r['inspection']:r for r in t['inspections']}
    assert len(visits)==157 and sum(bool(r['report'])for r in visits.values())==156
    assert len({r['code']for r in visits.values()if r['code']})==109
    assert Counter(r['date_check'] for r in visits.values())=={'Agrees':124,'Conflict':22,'Unresolved':11}
    assert len({r['sha256'] for r in visits.values() if r['report']})==155
    assert visits['o24-49']['sha256']==visits['o24-54']['sha256']
    assert visits['o24-49']['date_check']=='Conflict' and visits['o24-54']['date_check']=='Agrees'
    assert visits['o24-95']['code']=='30ORI13072' and visits['o24-96']['code']=='30ORI13073'
    assert visits['o25-1']['code']=='07ORI363001' and visits['o24-68']['facility']==''
    assert {k:r['facility']for k,r in visits.items()if r['facility']}==dict(m.india())
    assert visits['o24-35']['code']=='30ORI13028' and not visits['o25-50']['report']
    assert len(t['analyses'])==142 and len(t['thermal'])==52 and len(t['growth'])==8 and len(t['review'])==4
    matrix={(r['sheet'],r['cell']):r for r in t['readings']}
    assert len(matrix)==len(t['readings'])==1142
    assert Counter(r['state']for r in matrix.values())=={'Numeric':971,'Below detection':147,'Header missing':24}
    assert sum(r['state']=='Numeric' and r['unit']=='ppm'for r in matrix.values())==944
    assert ('Nautanen','AK51')not in matrix
    for n in '24':
        na,ca,ratio=[float(matrix['Nuktus',c+n]['value'])for c in 'DGH']
        assert abs(na/ca-ratio)<1e-10 and ('Nuktus','F'+n)not in matrix
    br=[float(matrix['Kiirunavaara','Q'+str(i)]['value'])for i in range(23,30)]
    assert round(mean(br))==2484 and round(max(br))==10856
    assert len(t['sources'])==176
    if original:
        rebuilt=m.datasets({k:m.strings(v)for k,v in f.ledger().items()})
        for k in t:assert t[k]==rebuilt[k],k
    print('Checked 7,894 projects, 393 iron IDs, 157 visits and 1,142 Swedish workbook cells.')

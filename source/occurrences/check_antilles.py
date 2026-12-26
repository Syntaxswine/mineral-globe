"""Audit the two island studies separately, including unassigned observations."""
import hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def verify(data,rows,table,manifest):
    d=data['antilles']
    assert {k:len(v) for k,v in d.items()}==dict(
        sites=14,maps=10,approvals=9,leads=4,samples=5,groups=10,gases=10,chlorite=6,history=8)
    for key,items in d.items():
        name='Vugg-Antilles-'+key+'.csv'
        assert manifest['audits'][name]==hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
        assert table(name)==[{k:str(v) for k,v in r.items()} for r in items]
    marks=d['sites'][:13]
    entrance=d['sites'][13]
    assert {r['site'] for r in d['sites']}=={f'DMQ-{i}' for i in range(1,15)}=={k for k in rows if k.startswith('DMQ-')}
    for s in d['sites']:
        k=s['site']
        assert rows[k][:2]==[s['lon'],s['lat']] and rows[k][3:6]==['Dominica',s['commodity'],'']
        assert data['regional'][k]['dm']==k
    assert (entrance['lat'],entrance['lon'],entrance['commodity'])==(15.390475,-61.31309,'Tarish')
    assert all(r['kind']=='Plan symbol' and not r['commodity'] for r in marks)
    assert [r['site'] for r in marks if not r['prior_check_m']]==['DMQ-11','DMQ-13']
    assert len({r['site'] for r in d['maps']})==9
    assert [r['sheet'] for r in d['maps'] if r['site']=='DMQ-7']==['1C','1D']
    for k,limits in [('offset_m',(1.5,10)),('literal_offset_m',(24,32.8))]:
        offsets=[r[k] for r in d['maps']]
        assert (min(offsets),max(offsets))==limits
    assert [a['row'] for a in d['approvals'] if a['material']=='Plant']==[7]
    assert all('404' in r['limit'] and r['closest_reference'] in rows for r in d['leads'])
    g=d['groups']
    assert {r['sample'] for r in g}=={'GEC 261'}
    assert [sum(r['number_of_FI'] for r in g if r['zone']==k) for k in ('Core','Rim')]==[57,41]
    assert [r['Th_C'] for r in g]==[268,256,271,240,267]+['']*5
    assert [r['row'] for r in g if 'hold' in r['review']]==[8]
    for r in g:
        if r['row']==8:
            assert (r['Tmi_C'],r['reported_wt_pct_NaCl_eq'],r['negative_sign_trial'])==(.7,1.2,1.22453)
            assert all(r[k]=='' for k in ('rounding_low','rounding_high','from_rounded_mean'))
        else:
            s=r['reported_wt_pct_NaCl_eq']
            assert r['rounding_low']<=s+.05 and r['rounding_high']>=s-.05
    assert {r['sample'] for r in d['gases']}=={'GEC 285'}
    assert [r['value_as_reported'] for r in d['gases'] if r['analyte']=='H₂S']==['3–4']
    assert [r['spot'] for r in d['chlorite']]==['z1','z2','z5','z6','z7','z9']
    assert [r['evidence'] for r in d['history'] if r['subject']=='Chlorite timing']==['Preferred interpretation','Alternative']

def sources(table):
    import math,re,subprocess
    import antilles as a
    from lxml import html
    records={r['file']:r for r in table('Vugg-regional-sources.csv') if r['file'].startswith('literature/antilles/')}
    assert len(records)==8
    for name,r in records.items():
        b=Path(name).read_bytes()
        assert len(b)==int(r['bytes']) and hashlib.sha256(b).hexdigest()==r['sha256']
        assert r['input_or_query']==a.INPUTS[name]
    d=a.build()
    for k,v in d.items():
        assert table('Vugg-Antilles-'+k+'.csv')==[{h:str(b) for h,b in r.items()} for r in v]
    def page(file,n,form='-layout'):
        b=subprocess.check_output(['pdftotext',form,'-f',str(n),'-l',str(n),str(a.P/(file+'.pdf')),'-'])
        return ' '.join(b.decode('utf8').split())
    # Independent Poppler positions in top-down coordinates. The two airfield
    # symbols share the backing, so 15 backings yield 13 quarry marks.
    raw=page('plan',9,'-bbox-layout')
    boxes=re.findall(r'<word xMin="([.\d]+)" yMin="([.\d]+)" xMax="([.\d]+)" yMax="([.\d]+)">\[</word>',raw)
    pts=[((x+r)/2,1224-(y+b)/2) for x,y,r,b in (map(float,s) for s in boxes) if y<1029 and r-x<10]
    assert len(pts)==15
    labels=page('plan',9)
    for s in d['sites'][:13]:
        assert s['label'] in labels,s['label']
        pos=(s['pdf_x'],s['pdf_y'])
        pt=min(pts,key=lambda p:math.dist(p,pos))
        assert math.dist(pt,pos)<.1,(pos,pt)
        pts.remove(pt)
    assert sorted(round(x) for x,y in pts)==[334,521],pts
    def separation(p,q):
        return a.distance((p['lat'],p['lon']),(q['lat'],q['lon']))
    assert round(separation(d['sites'][6],d['sites'][13]))==173
    for n in (56,60):
        txt=page('road',n)
        assert '15.390475N' in txt and '-61.31309W' in txt
    assert 'Excavated pit filled with water' in page('road',223)
    assert 'Working face of Bois Diable' in page('road',224)
    approved=html.fromstring((a.P/'approved.html').read_bytes()).xpath('//tr')[1:]
    assert [[' '.join(c.text_content().split()) for c in tr] for tr in approved]==[
        [r['operator'],r['material'],r['place']] for r in d['approvals']]
    company=(a.P/'rdr.html').read_text(encoding='utf8')
    assert 'Anse Cola' in company and 'dacite, andesite and basalt' in company
    gps=page('haut',8).replace('’','′').replace('”','″')
    for r in d['samples']:
        assert r['north']+'N '+r['west']+'O' in gps
    assert round(separation(*d['samples'][:2]))==176
    for file,n1,n2,n3 in [('haut',21,27,30),('thesis',158,163,165)]:
        solid=page(file,n1).replace(' ','')
        for line in a.OXIDES.splitlines():
            assert ''.join(line.split()[1:]) in solid,(file,line)
        groups=page(file,n2)
        for r in d['groups']:
            k=['fia','number_of_FI','Tmi_C','Tmi_sd_C','reported_wt_pct_NaCl_eq','Th_C','Th_sd_C']
            if r['row']>3:k.insert(0,'fragment')
            seq=' '.join(str(r[c]) for c in k if r[c]!='')
            assert seq in groups,(file,seq)
            groups=groups.split(seq,1)[1]
        gas,carbon=page(file,n3),page(file,n3+1)
        assert all(t in gas for t in ('-1.1','-2.3','75%','600','H2S','CH4','H2O'))
        assert '3 and 4 mol%' in carbon and '0.13' in carbon
    assert all(t in page('thesis',166) for t in ('1285.59','1388.38'))
    discussion=page('haut',42)
    assert all(t in discussion for t in ('270-240°C','120°C','< 50°C','chlorite episode was the first'))
    assert '70°C' in page('thesis',163) and '0 and -1.0°C' in page('haut',27)
    assert 'Terre-de-Haut' in page('field',1)

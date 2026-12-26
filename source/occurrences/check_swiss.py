"""Audit public features, candidate links and locality evidence. Optional raw replay."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent

def verify(data,rows,table,manifest):
    for f in ['Vugg-Swiss.csv','Vugg-Swiss-perimeters.csv','Vugg-Lengenbach.csv']:
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==manifest['audits'][f]
    a=data['alpine']
    raw=table('Vugg-Swiss.csv')
    assert len(raw)==len({(t['file'],t['feature']) for t in raw})==2562
    assert Counter(t['decision'] for t in raw)=={'working':1608,'no working evidence':902,
        'gas':36,'specimen quarry':1,'boundary review':2,'planned':4,'salt works':3,'prospection only':6}
    assert {t['name'] for t in raw if t['decision']=='boundary review'}=={'Besano 2','Hagenbuchen'}
    assert all(bool(t['site'])==(t['decision'] in ('working','specimen quarry')) for t in raw)
    reg={t['site']:t for t in raw if t['site']}
    assert len(reg)==1609 and set(reg)=={k for k in rows if k.startswith('CHQ-')}
    assert len({r['bfs'] for r in reg.values()})==753
    assert len({r['canton'] for r in reg.values()})==25
    assert len(a['layers'])==11
    assert Counter(r['theme'] for r in reg.values())=={t:n for t,_,n in a['layers']}
    assert Counter(r['theme'] for r in raw)=={t:n for t,n,_ in a['layers']}
    assert sum(bool(r['related']) for r in reg.values())==123
    assert sum(bool(r['coincident']) for r in reg.values())==43
    assert Counter(data['pointChanges'].get(k) for k in reg)=={None:1594,'DE':8,'IT':6,'FR':1}
    for k,r in reg.items():
        row=rows[k]
        detail=data['regional'][k]
        assert row[:5]==[float(r['lon']),float(r['lat']),r['name'].strip(),'Switzerland',r['label']]
        assert r['municipality']==row[9] and detail['url']==r['source'] and detail['references']==a['credit']
        for field in ['ed','ob','perimeter','related','coincident','minerals','group','theme']:
            assert detail['swiss'].get(field,'')==r[field]
        for key in r['related'].split():
            assert reg[key]['ob']==r['ob'] and r['ob'] and k in reg[key]['related'].split()
        for key in r['coincident'].split():
            assert all(round(float(reg[key][q]))==round(float(r[q])) for q in ('east','north'))
    assert rows['CHQ-80149'][4]=='Mineral specimens' and reg['CHQ-80149']['ob']=='515'
    areas=table('Vugg-Swiss-perimeters.csv')
    assert len(areas)==36 and Counter(t['test'] for t in areas)=={'inside':29,'unmatched ID':6,'no ID':1}
    for r in areas:
        if r['site']:
            t=reg[r['site']]
            assert t['ed']==r['ris_id'] and float(r['distance_m'])==0
            assert t['file'][:4]==r['file'][:4] and r['file'] in t['perimeter']
        else:assert not r['distance_m']
    obs=table('Vugg-Lengenbach.csv')
    assert obs==[{k:str(v) for k,v in r.items()} for r in a['readings']]
    assert len(obs)==10 and {t['host'] for t in obs}=={'Quartz'}
    assert [(t['population'],t['low'],t['high'],t['unit']) for t in obs if t['high']]==[
        ('1','5','22','wt% NaCl equivalent'),('1','','0.82','g/cm³'),
        ('3','6.5','9.5','NaCl equivalent'),('3','160','240','°C')]
    assert a['mt']['pairs']==a['mt']['valid']==63 and a['mt']['max_delta']<1e-6
    # The common point row carries geography even for compact inventories.
    malta=[t for k,t in data['regional'].items() if rows[k][3]=='Malta']
    assert malta and all(t['country']=='Malta' and t['url'].startswith('https://www.um.edu.mt/') for t in malta)

def sources(table):
    import shapely as sh
    from lxml import html
    from pyproj import Transformer
    from pypdf import PdfReader
    import swiss
    src={r['file']:r for r in table('Vugg-regional-sources.csv') if r['file'].startswith(('ch-','mt-'))}
    assert len(src)==51
    for f,r in src.items():
        b=(HERE/f).read_bytes()
        assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==int(r['bytes'])
    tr=Transformer.from_crs(4326,2056,always_xy=True)
    files={}
    for t in table('Vugg-Swiss.csv'):
        f=t['file']
        if f not in files:
            if t['member']:
                with ZipFile(HERE/f) as z:b=z.read(t['member'])
            else:b=(HERE/f).read_bytes()
            files[f]=json.loads(b)['features']
        obj=files[f][int(t['feature'])-1]
        p=obj['properties']
        assert p['ObName']==t['name'] and t['source']==src[f]['input_or_query']
        for field,key in [('ob','ObID'),('ed','EdID'),('status','StKind'),('method','EmKinds')]:
            value=p.get(key+'_EN',p.get(key,p.get(key+'_RIS')))
            assert t[field]==('' if value in (None,'-') else str(value))
        x,y=obj['geometry']['coordinates']
        assert (x,y)==(float(t['east']),float(t['north']))
        e,n=tr.transform(float(t['lon']),float(t['lat']))
        assert abs(e-x)<0.05 and abs(n-y)<0.05
    assert sum(map(len,files.values()))==2562
    raw=list(swiss.points())
    swiss.relate(raw)
    polys=list(swiss.boundaries(raw))
    for name,result in [('Vugg-Swiss.csv',raw),('Vugg-Swiss-perimeters.csv',polys)]:
        assert table(name)==[{k:'' if v is None else str(v) for k,v in t.items()} for t in result]
    assert swiss.malta()['max_delta']<1e-6
    assert '200 Jahre Abbau' in PdfReader(HERE/'ch-leng.pdf').pages[0].extract_text()
    article=' '.join(PdfReader(HERE/'ch-quarry.pdf').pages[1].extract_text().split())
    assert 'Metal extraction for economic purposes never occurred' in article and '1958' in article
    for t in table('Vugg-Lengenbach.csv'):
        d=html.fromstring((HERE/t['file']).read_bytes().decode())
        assert t['paragraph_sha256'] in {hashlib.sha256(' '.join(p.text_content().split()).encode()).hexdigest()
                                         for p in d.xpath('//p')}
    print('Swiss survey, Lengenbach passages and Malta joins checked against 51 files.')

"""Independent checks of the public working IDs, survey pages and source-table values."""
from pathlib import Path
import hashlib,subprocess,re
from collections import Counter
import fjord_studies as fs

def verify(data,rows,table,manifest,original):
    d={}
    for key in fs.NAMES:
        name=f'Vugg-Fjord-{key}.csv'
        assert hashlib.sha256((fs.ROOT/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[key]=table(name)
    assert list(map(len,d.values()))==[2301,1059,93,17,16850,14,14,22,20,22,119]
    site={w['number']:w for w in d['workings']}
    plotted={w['site']for w in site.values()if w['site']}
    assert len(site)==2301 and len(plotted)==2199 and plotted=={k for k in rows if k.startswith('DMF-')}
    assert Counter(w['status'][:2]for w in site.values())=={'01':1387,'04':14,'07':798,'06':100,'08':2}
    assert sum(not w['product'] for w in site.values())==206
    assert sum(not rows[k][4]for k in plotted)==176
    assert sum(int(q['rows'])for q in d['pages']if q['kind']=='product')==2193
    for w in site.values():
        if w['site']:
            row=rows[w['site']]
            assert row[:5]==[float(w['lon']),float(w['lat']),w['name'],'Norway',w['english']]
        else:assert w['status'][:2]in ('06','08')
        assert bool(w['product'])==bool(w['product_rows'])
    assert Counter(data['pointChanges'].get(k,'NO')for k in plotted)=={'NO':2020,'SE':2,'':177}
    assert {k for k in plotted if data['pointChanges'].get(k)=='SE'}=={'DMF-3350','DMF-5100'}
    assert len({r['report']for r in d['catalogue']})==16850
    assert sum(not r['geometry']for r in d['catalogue'])==287
    assert Counter(r['relation']for r in d['permits'])=={'inside':934,'outside':124,'no polygon':1}
    assert {(r['feature'],r['number'])for r in d['permits']if r['permit']=='KB-361/14'}=={('260','661'),('912','5050')}
    assert Counter(r['decision']for r in d['links'])=={'Operation link':11,'Prior link':1,'Held':5}
    assert {r['facility']:r['site']for r in d['links']if r['decision']=='Operation link'}==fs.PLACE
    assert [r['id']for r in d['gas']if r['sample']=='КТ-1/12a-2']==['R2','R4']
    assert [r['id']for r in d['gas']if r['sum_mol_pct']=='0.0']==['R2','R4','R9','R10']
    assert d['gas'][2]['sum_mol_pct']=='100.4' and d['gas'][18]['CO2']=='Н.о.'
    assert d['bulk'][6]['H2O_mg_kg']=='540' and d['bulk'][16]['release_C']=='800'
    assert d['thermal'][15]['wt_NaCl_eq']=='3.7' and d['thermal'][16]['wt_NaCl_eq']=='17.8–19.5'
    compact=fs.compact(d)
    for key,items in compact.items():
        assert items==[{k:v for k,v in r.items()if k!='plot'}for r in data['fjord'][key]],key
    if original:
        import shapely as sh
        from shapely.ops import transform
        from lxml.html import fromstring
        for r in d['sources']:
            if r['bytes']:assert r['sha256']==fs.fp(r['file']) and len(fs.b(r['file']))==int(r['bytes'])
            else:assert any(r['sha256']==t['pdf_sha256']for t in table('Vugg-Bukuka-trace.csv'))
        for feature in fs.j('nwfs')['features']:
            p=feature['properties'];w=site[str(p['Uttaksnummer'])]
            assert [float(w['api_lon']),float(w['api_lat'])]==feature['geometry']['coordinates']
            assert w['product']==(p['Produkt']or '') and w['name']==fs.normstr(p['Uttaksnavn'])
        for r in d['permits']:
            g=sh.from_wkt(r['wkt'])
            assert g.is_valid and sh.get_num_coordinates(g)==int(r['vertices'])
            if g.geom_type=='Point':assert r['number']=='3680'
            else:
                pt=sh.Point(float(r['lon']),float(r['lat']))
                assert pt.within(g)==(r['relation']=='inside')
                assert abs(transform(fs.T.transform,g.boundary).distance(transform(fs.T.transform,pt))-float(r['edge_m']))<.051
        def pdf(n):
            return ' '.join(subprocess.check_output(['pdftotext','-f',str(n),'-l',str(n),'-layout','-enc','UTF-8',str(fs.D/'ural.pdf'),'-']).decode().split())
        for key,n,cols in [('gas',10,['CO2','CH4','N2']),('bulk',9,list(d['bulk'][0])[6:16])]:
            text=pdf(n)
            for r in d[key]:
                s=' '.join(r[c]for c in cols)
                assert s in text,(key,r['id'],s)
                text=text.split(s,1)[1]
        museum=fs.normstr(fromstring(fs.b('fmm.html')).text_content())
        assert all(s in museum for s in ('№45305','Букука','Молибденит','30х19х12'))
        assert '/FMM_1_45305'in fromstring(fs.b('ark.html')).xpath('//a/@href')
        assert fs.compact(fs.datasets())==data['fjord']
    print('Checked 2,301 DMF IDs, 1,059 concession links, the Norwegian archive, Kola gases and growth evidence.')

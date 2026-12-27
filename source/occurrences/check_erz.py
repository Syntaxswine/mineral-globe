"""Verify the public German data and the linked literature cards."""
from collections import Counter
import base64,hashlib
from lxml import etree
import erz as e
import erz_studies as s


def verify(data,rows,table,manifest,original):
    d={}
    for k in s.NAMES:
        name=f'Vugg-Erz-{k}.csv'
        assert hashlib.sha256((e.D.parents[2]/name).read_bytes()).hexdigest()==manifest['audits'][name]
        d[k]=table(name)
    assert [len(v)for v in d.values()]==[13074,12177,30642,366,443,96,7,15,10,9,25,45]
    reg={w['key']:w for w in d['workings']}
    shown={k for k in rows if k.split('-')[0]in e.CREDITS}
    assert len(reg)==13074 and shown=={w['site']for w in reg.values()if w['site']}
    assert Counter(k[:3]for k in shown)==dict(BAY=12158,LBG=215,SAX=258,KRN=363)
    assert Counter(data['pointChanges'].get(k,'DE')for k in shown)==dict(DE=12984,AT=8,CZ=1,PL=1)
    for k,w in reg.items():
        if k in shown:
            assert w['state']==w['vg250'] and not w['hold']
            assert rows[k][:5]==[float(w['lon']),float(w['lat']),w['name'],'Germany',w['english']]
        else:assert w['hold']
    assert len({r['plan']for r in d['plans']})==366
    assert Counter(r['point_relation']for r in d['plans'])=={'inside':258,'outside':100,'':8}
    for r in d['plans']:
        if r['candidate']:assert r['number']==reg[r['candidate']]['local_number']
    assert sum(bool(r['interior_references'])for r in d['historic'])==18
    assert Counter(r['kind']for r in d['sheets']for _ in range(int(r['symbols'])))==dict(Single=4026,Cluster=275)
    assert {r['facility']:r['site']for r in d['links']if r['site']}==e.PLACE
    assert {r['site']for r in d['links']}=={'','SAX-178','SAX-179'}
    pts={r['key']:r for r in d['surfaces']}
    art=data['erz']['art']
    assert len(pts)==12177 and pts.keys()==art.keys()
    assert sum(r['water_covers_point']=='1'for k,r in pts.items()if k in shown)==701
    assert sum(int(r['water_parts'])>0 for k,r in pts.items()if k in shown)==1317
    assert sum(not r['outline_fid']for r in pts.values())==15
    assert sum(r['parts']=='0'for r in pts.values())==16
    assert sum(float(r['point_to_outline_m']or 0)>0 for r in pts.values())==336
    land={int(r['fid']):r for r in d['land']}
    used=set()
    for k,(outline,x,y,span,line,area,wet,parts)in art.items():
        v=pts[k]
        assert len(parts)==int(v['parts']) and str(outline)==v['outline_fid']
        assert str(wet)==v['water_covers_point'] and area==float(v['water_union_ha']or 0)
        assert 0<=x<=250 and 0<=y<=250 and span>0 and bool(line)==bool(outline)
        assert sum(i==4 for fid,i,ha,path in parts)==int(v['water_parts'])
        for fid,i,ha,path in parts:
            z=land[fid]
            assert fid not in used and z['key']==k and z['art']==s.ART[i]
            assert ha==float(z['area_ha'])and z['beginn']==v['year']
            used.add(fid)
        for path in [line]+[a[3]for a in parts]:
            if path:
                for ring in base64.b64decode(path,validate=True).split(bytes([255])):
                    assert len(ring)>=6 and len(ring)%2==0 and max(ring)<=250
    assert used==land.keys()
    f=d['fluorite']
    assert sum(int(r['n'])for r in f)==148 and f[-2]['shared_Th']==f[-1]['shared_Th']=='U-VL'
    assert f[-2]['wt_pct_NaCl_eq']=='14.5–16' and not f[-1]['wt_pct_NaCl_eq']and not f[-1]['gas']
    assert [r['H3BO3_g_kg']for r in d['quartz']]==['71','93–130','65–230','97–108','147–163','161–168','69–133','153–175','164','167–194']
    assert [r['NaCl_eq_g_kg']for r in d['quartz']]==['39','34–37','32–38','46','26–27','40','50–84','55–64','50','38–50']
    assert s.compact(d,art)==data['erz']
    if original:
        for r in d['sources']:
            assert e.fp(r['file'])==r['sha256'] and len(e.b(r['file']))==int(r['bytes'])
        assert [{k:str(v)for k,v in r.items()}for r in e.collect()]==d['workings']
        xml=etree.fromstring(e.b('sncross.xml'))
        assert len(xml)==262
        for feature in xml:
            p={etree.QName(t).localname:e.clean(t.text)for t in feature[0]}
            w=reg['SAX-'+p['OBJECTID']]
            assert (w['name'],w['local_number'],w['product'])==(p['BST_NAME'],p['BST_NR'],p['REF_R_GRUP'])
            assert abs(float(w['east'])-float(p['RECHTSWERT']))<.02
            assert abs(float(w['north'])-float(p['HOCHWERT_U']))<.02
        rebuilt,drawing=s.datasets()
        assert drawing==art
        for k,rr in rebuilt.items():
            assert [{c:str(v)for c,v in r.items()}for r in rr]==d[k],k
    print('Verified regional surveys, water coverage, operating plans, 48 federal sheets and inclusion tables.')

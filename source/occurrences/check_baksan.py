"""Replay the facility packages against the full USGS geodatabases and recover the Tyrnyauz tables."""
from collections import Counter
from decimal import Decimal
import zipfile,xml.etree.ElementTree as ET

def packages(b,k):
    import pyogrio.raw,shapely
    file=b.archive_file(k,'.gdb.zip')
    folder='/vsizip/'+(b.D/file).resolve().as_posix()+'/'+file[:-4]
    meta,ids,geo,values=pyogrio.raw.read(folder,layer=k+'_Mineral_Facilities',return_fids=True)
    ref=dict(b.source_rows(k))
    assert len(ids)==len(ref)==(2424 if k=='CHN'else 1573)
    for fid,geom,row in zip(ids,geo,zip(*values)):
        r=dict(zip(meta['fields'],row))
        assert ref[fid]==r
        pt=shapely.from_wkb(geom)
        assert abs(pt.x-r['Longitude'])<1e-6 and abs(pt.y-r['Latitude'])<1e-6
    with zipfile.ZipFile(b.D/b.archive_file(k,'Metadata.zip')) as z:
        name,=[f for f in z.namelist() if f.endswith('_Mineral_Facilities.xml')]
        t=ET.fromstring(z.read(name))
        assert t.findtext('.//timeperd//caldate')==b.SRC[k][1].replace('-','')
        a,=[x for x in t.iter('attr') if x.findtext('attrlabl','').startswith('LocConf')]
        assert {v.text.strip()for v in a.iter('edomv')}=={'A','E'}
def coast_review(features):
    """Replay both USGS coastline exceptions against Topo50 independently."""
    import qmap_shore
    from pyproj import Geod
    nz=[v for v in features if v['iso']=='NZ' and v['point_iso']!='NZ']
    assert {r['uid']:r['feature']for r in nz}=={'NZL032':'968','NZL041':'977'}
    rows=[[float(v['lon']),float(v['lat']),v['name'],v['country'],'','','',v['uid']] for v in nz]
    coast=qmap_shore.compare(rows,{v['uid']:v['point_iso']for v in nz},lambda *a:None)
    assert {k:(a[0],a[2])for k,a in coast.items()}=={'NZL032':('inside',9133),'NZL041':('inside',8771)}
    # Follow the cited point in InfSource, not the map camera centre after @.
    row,=[v for v in nz if v['uid']=='NZL032']
    assert '!3d-37.351784!4d174.733635' in row['references']
    assert round(Geod(ellps='WGS84').inv(float(row['lon']),float(row['lat']),174.733635,-37.351784)[2],2)==2045.66

def verify(data,rows,table,manifest,original):
    import baksan as b,baksan_studies as m
    t={}
    for k in m.NAMES:
        filename='Vugg-Baksan-'+k+'.csv'
        assert b.sha((b.ROOT/filename).read_bytes())==manifest['audits'][filename]
        t[k]=table(filename)
    assert m.public(t)==data['baksan']
    groups=m.by(t['features'],'uid')
    sites={r['uid']:r for r in t['sites']}
    assert len(groups)==len(sites)==1201 and set(groups)==set(sites)
    assert Counter(r['decision']for r in sites.values())=={'Map':1144,'Check country':27,'Map after review':2,'Competing positions':28}
    assert Counter(r['inventory']for r in t['features'])=={'CHN':811,'INDOPAC':754}
    assert sum(int(r['count'])for r in t['screen'])==3997
    assert {k for k in rows if k.startswith(('CNP-','IPP-'))}=={r['site']for r in sites.values()if r['site']}
    for uid,r in sites.items():
        g=groups[uid];points={(x['lon'],x['lat'])for x in g}
        assert int(r['positions'])==len(points) and int(r['rows'])==len(g)
        if len(points)>1:
            assert r['decision']=='Competing positions' and not r['site']
        elif g[0]['iso']!=g[0]['point_iso'] and uid not in ('NZL032','NZL041'):
            assert r['decision']=='Check country' and not r['site']
        else:
            k=r['site']
            assert rows[k][:2]==[float(r['lon']),float(r['lat'])] and (r['lon'],r['lat'])in points
            assert rows[k][3]==r['country'] and (k in data['pointChanges'])==(r['decision']=='Map after review')
    assert len(t['links'])==300 and len(t['legacy'])==24
    assert sum(r['decision']=='ID collision'for r in t['links'])==88
    mapped={r['facility']:r['site']for r in t['links']+t['legacy'] if r['decision']=='Reviewed reference'}
    assert len(mapped)==54 and mapped==b.PLACEMENTS
    assert rows['NEU-510'][:2]==rows['NEU-613'][:2]==[42.86,43.39]
    assert all(x['site']==mapped[x['facility']]for x in table('Vugg-Yearbook.csv') if x['facility']in mapped)
    assert len(t['timeline'])==11 and len(t['growth'])==18
    assert len(t['chemistry'])==28 and len(t['thermal'])==16
    assert all(Decimal(v['reported'])*1000==Decimal(v['mg_kg'])for v in t['chemistry'])
    assert Counter(r['signal']for r in t['chemistry'])=={'Solution escape':5,'Cavity opens':6,'No timing reported':17}
    assert len(t['ages'])==94 and Counter(x['age_error']for x in t['ages'])=={'1σ':71,'2σ':23}
    assert t['ages'][-1]['id']=='Z7-30' and t['ages'][-1]['note']
    if original:
        coast_review(t['features'])
        for k in b.SRC:packages(b,k)
        rebuilt=m.datasets({k:m.strings(v)for k,v in b.datasets().items()})
        for k in m.NAMES:assert t[k]==rebuilt[k],k
        import subprocess
        # A second PDF extractor and a fixed visual transcription of the paragraph.
        import re
        txt=subprocess.check_output(['pdftotext','-f','131','-l','131','-enc','UTF-8',str(b.D/'thermo.pdf'),'-']).decode()
        seen=re.findall(r'\b([A-Z][a-z]?)\s*\(([\d.]+)\)',txt)
        assert seen==[(v['element'],v['reported'])for v in t['chemistry']]
        assert [v for el,v in seen]=='140 76 2 7.7 0.02 0.5 29 0.4 12 13 0.0003 0.2 0.2 0.1 1.0 12 8 2 22.7 0.3 0.001 0.08 0.07 0.004 0.01 0.002 0.0003 0.002'.split()
    print('Baksan · 1,146 mapped, 55 held, 54 yearbook links, 28 brine fields, 18 growth relationships and 94 zircon spots.')

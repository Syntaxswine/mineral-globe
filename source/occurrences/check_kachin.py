"""Check two USGS deliveries, the tank join, PDF cells and the public routes' data."""
import subprocess,zipfile,hashlib,re,xml.etree.ElementTree as ET
from collections import Counter

def pdf_cells(s,t):
    def extract(p):
        return [' '.join(x.split())for x in subprocess.check_output(
            ['pdftotext','-layout','-f',str(p),'-l',str(p),'-enc','UTF-8',str(s.D/s.M),'-']).decode().splitlines()]
    lines=[x.split() for x in extract(66)+extract(67)if re.match(r'\S+ (cassiterite|quartz|tourmaline|wolframite|scheelite) ',x)]
    for tokens,r in zip(lines,t['isotopes'],strict=True):
        assert tokens[:4]==[r[k]for k in ('sample','mineral','d18o_mineral_smow','calculated_water_d18o')]
        assert tokens[4]in (r['temp_c'],r['temp_c']+r['footnote'])
        assert tokens[5:]==(' '.join(r[k]for k in ('dd_smow_per_mil','habit','rock','stage'))).split()
    lines=extract(65)
    for r in t['sulfur']:
        assert (' '.join(r[f]for f in ('sample','printed','d34s_cdt_per_mil','stage'))+' stage') in ' '.join(lines)
    raw=' '.join(extract(64))
    for r in t['assays']:
        assert ' '.join(r[k]for k in ('level','sn_pct','wo3_pct','total_pct'))in raw

def dual(s):
    import sw_asia as sw
    for name in (sw.SWA,'SWAsia_GIS.gdb.zip','SI_SWAsia_GIS_Data-Level_Metadata.zip'):
        sw.check('sw0',name,sw.b(name))
    path='/vsizip/'+(s.D/'SWAsia_GIS.gdb.zip').resolve().as_posix()+'/SWAsia_GIS.gdb'
    m,i,g,c=sw.pyogrio.raw.read(path,layer=sw.LAYER,return_fids=True)
    assert m['crs']=='EPSG:4326'
    for (fid,pt,row),x,y,z in zip(sw.rows(),i,g,zip(*c),strict=True):
        assert fid==x and pt.distance(sw.sh.from_wkb(y))<1e-7
        assert {k:str(v)for k,v in row.items()}==dict(zip(m['fields'],map(str,z)))
    with zipfile.ZipFile(s.D/'SI_SWAsia_GIS_Data-Level_Metadata.zip')as z:
        meta=ET.fromstring(z.read(sw.LAYER+'_metadata.xml'))
        assert meta.findtext('.//timeperd//caldate')=='20210915'
        assert {v.findtext('edomv'):v.findtext('edomvd')for f in meta.iter('attr')if f.findtext('attrlabl','').startswith('LocConf')
            for v in f.iter('edom')}=={'A':'Approximate location','E':'Exact location'}

def verify(data,rows,table,manifest,original):
    import kachin as k,kachin_studies as s,sw_asia as sw
    t={}
    for n in s.NAMES:
        file='Vugg-Kachin-'+n+'.csv'
        t[n]=table(file)
        assert sw.sha((sw.ROOT/file).read_bytes())==manifest['audits'][file]
    assert s.public(t)==data['kachin']
    assert [len(t[n])for n in s.NAMES]==[278,9744,719,752,7,36,51,45,35,7,28,16]
    book={r['facility']:r for r in table('Vugg-Yearbook.csv')}
    assert set(k.PLACE)=={i for i,r in book.items()if r['site'].startswith(('SWA-','KRE-'))}|k.CROSS.keys()
    assert all(book[f]['site']==site and site in rows for f,site in k.PLACE.items())
    assert {r['site'] for r in t['sites']+t['groups']if r['site']}=={i for i in rows if i.startswith(('SWA-','KRE-'))}
    assert sum(int(r['count'])for r in t['screen'])==2139
    assert Counter(r['decision']for r in t['sites'])=={'Map':710,'Check country':4,'Competing positions':3,'Attribute conflict':2}
    assert Counter(r['iso']for r in t['sites']if r['site'])==dict(IN=249,KP=120,IR=92,AF=75,ID=68,PK=38,TH=33,LA=23,KH=8,NP=4)
    a=t['groups']
    tanks={r['number']:r for r in t['tanks']}
    assert len(tanks)==9744 and len({(r['lon'],r['lat'])for r in tanks.values()})==9744
    assert Counter((r['iso'],r['natural_earth'])for r in tanks.values())=={('MMR','MM'):6115,('CHN','CN'):3089,('MMR','CN'):540}
    assert sum(r['fid_since']==r['since']for r in a)==251 and sum(int(r['fid_state'])for r in a)==277
    assert sum(int(r['later'])for r in a)==116 and sum(r['later']!='0'for r in a)==10
    assert [r['facility']for r in a if r['clusters']!=r['single25']]==['MMR0149','MMR0156']
    assert [r['facility']for r in a if r['single250']!='1']==['MMR0114']
    assert [r['facility']for r in a if r['mimu_conflicts']!='0' or r['gb_conflicts']!='0']==['MMR0341']
    used=set()
    for r in a:
        f=r['facility']
        nums=book[f]['location_footnote'].split('(sites ')[1].split(' based')[0].split(', ')
        assert not used.intersection(nums)and len(set(nums))==int(r['cited'])
        used.update(nums)
        assert all(tanks[i]['facility']==f and tanks[i]['state']==r['state']for i in nums)
        old=[tanks[i]for i in nums if tanks[i]['observed']<'2025']
        assert min(v['year']for v in old)==r['since'] and len(old)==int(r['pits'])
        refs=[v for v in old if v['confidence']=='High']
        assert bool(refs)==bool(r['site'])
        if refs:
            def cost(x):
                return sum(k.G.inv(float(x['lon']),float(x['lat']),float(z['lon']),float(z['lat']))[2] for z in old),int(x['number'])
            v=min(refs,key=cost)
            assert v['number']==r['ref']and v['reference']==r['site']
            assert r['mimu_conflicts']==r['gb_conflicts']=='0'
    assert len(used)==3614 and used=={i for i,r in tanks.items()if r['facility']}
    for r in a+t['sites']:
        if not r['site']:continue
        x,y=rows[r['site']][:2]
        assert max(abs(x-float(r['lon'])),abs(y-float(r['lat'])))<.00001
    assert Counter(r['hydrogen']for r in t['isotopes'])=={'Inclusion water':12,'Mineral':3,'Unreported':20}
    assert Counter(r['order']for r in t['growth'])=={'Sequence':24,'Open':4}
    if original:
        dual(s)
        pdf_cells(s,t)
        assert s.pages('my24.pdf')==k.j('my24-text')
        groups,obs=k.collect()
        base=dict(groups=groups,tanks=obs,**sw.collect())
        for key,records in base.items():
            assert [{f:str(v)for f,v in row.items()}for row in records]==t[key],key
        for key,records in s.datasets(t).items():assert records==t[key],key
    print('Verified 719 SWAsia IDs, 278 yearbook groups, 9,744 tank observations and both Myanmar studies.')

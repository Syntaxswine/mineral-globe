"""Rebuild the Cyprus comparisons. Run without switches to check public extracts.
--sources checks snapshots and page hashes. --write intentionally refreshes outputs.
"""
import csv,hashlib,io,json,math,re,sys,unicodedata
from pathlib import Path
from collections import Counter,defaultdict
import cyprus as c
from cyprus import D,features,point
import troodos_fluids as tf
import shapely as sh
import pyproj
ROOT=Path('../..')
P='Vugg-Cyprus'
OLD='https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/'
GSD='https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/'
U=dict(c.FILES)
U.update({
    "wms.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/layers?f=json",
    "mines.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/layers?f=json",
    "pangaea.html": "https://doi.pangaea.de/10.1594/PANGAEA.920681",
    "copper.pdf": "https://www.moa.gov.cy/moa/gsd/gsd.nsf/All/5C2C441F6945E8B6C2258394003574EA/%24file/COPPER%20AND%20COPPER%20MINES%20IN%20CYPRUS-2017%20En.pdf?OpenElement",
    "m3.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/3/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "m4.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/4/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "m5.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/5/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "m7.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/7/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "w2.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/2/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "w3.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/3/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "w5.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/5/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "p674.txt": "https://doi.pangaea.de/10.1594/PANGAEA.920674?format=textfile",
    "p675.txt": "https://doi.pangaea.de/10.1594/PANGAEA.920675?format=textfile",
    "p670.txt": "https://doi.pangaea.de/10.1594/PANGAEA.920670?format=textfile",
    "p677.txt": "https://doi.pangaea.de/10.1594/PANGAEA.920677?format=textfile",
    "p678.txt": "https://doi.pangaea.de/10.1594/PANGAEA.920678?format=textfile",
    "mw.json": "https://geoportal-gsd.moa.gov.cy/portal/sharing/rest/content/items/e1773d467f414e438796e1db52b7183b?f=json",
    "ww.json": "https://geoportal-gsd.moa.gov.cy/portal/sharing/rest/content/items/4863dd1e608c404ab02f0ab42ea9c0c6?f=json",
    "w6.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/6/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "o1.zip": "https://ars.els-cdn.com/content/image/1-s2.0-S0016703721006578-mmc4.zip",
    "metal.html": "https://data.gov.cy/index.php/en/dataset/285",
    "w6b.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/6/query?where=1%3D1&outFields=OBJECTID%2CExtractedMaterial%2CStatus&returnGeometry=true&f=json",
    "cy.csv": "https://data.gov.cy/sites/default/files/%CE%A7%CE%B1%CE%BB%CE%BA%CE%BF%CF%8D%CF%87%CE%B1%20%CE%A7%CF%81%CF%85%CF%83%CE%BF%CF%86%CF%8C%CF%81%CE%B1%20%CE%9C%CE%B5%CF%84%CE%B1%CE%BB%CE%BB%CE%B5%CE%AF%CE%B1%20%CF%84%CE%B7%CF%82%20%CE%9A%CF%8D%CF%80%CF%81%CE%BF%CF%85.csv",
    "cy.xlsx": "https://data.gov.cy/sites/default/files/%CE%A7%CE%B1%CE%BB%CE%BA%CE%BF%CF%8D%CF%87%CE%B1%20%CE%A7%CF%81%CF%85%CF%83%CE%BF%CF%86%CF%8C%CF%81%CE%B1%20%CE%9C%CE%B5%CF%84%CE%B1%CE%BB%CE%BB%CE%B5%CE%AF%CE%B1%20%CF%84%CE%B7%CF%82%20%CE%9A%CF%8D%CF%80%CF%81%CE%BF%CF%85.xlsx",
    "cy_annual.pdf": "https://www.data.gov.cy/sites/default/files/%CE%95%CF%84%CE%AE%CF%83%CE%B9%CE%B1%20%CE%88%CE%BA%CE%B8%CE%B5%CF%83%CE%B7%202023-%CE%A5%CF%80.%20%CE%9C%CE%B5%CF%84%CE%B1%CE%BB%CE%BB%CE%B5%CE%AF%CF%89%CE%BD%20%26%20%CE%9B%CE%B1%CF%84%CE%BF%CE%BC%CE%B5%CE%B9%CF%89%CE%BD.pdf",
    "w7.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/7/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "m2.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/Hosted/Mines2023/FeatureServer/2/query?where=1%3D1&outFields=*&returnGeometry=true&outSR=4326&f=json",
    "gsdMap.xml": "https://geoportal-gsd.moa.gov.cy/server/services/WMS_Mineral_Resources/MapServer/WMSServer?service=WMS&request=GetCapabilities",
    "w5b.json": "https://geoportal-gsd.moa.gov.cy/server/rest/services/WMS_Mineral_Resources/MapServer/5/query?where=1%3D1&outFields=*&returnGeometry=true&f=json",
    "quandt.pdf": "https://publikationen.bibliothek.kit.edu/1000117990/66038555",
    "paper2.pdf": "https://link.springer.com/content/pdf/10.1007%2Fs00531-020-01978-7.pdf",
    "cu.pdf": "https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-cyprus.pdf",
    "ign40b.pdf": "http://www.ginras.ru/library/pdf/ign53_1940.pdf",
    "ign40c.pdf": "http://ginras.ru/library/pdf/ign53_1940.pdf"
})
U.update({"gfz.pdf":"https://gfzpublic.gfz.de/pubman/item/item_5013792_1/component/file_5014250/STR_2208.pdf","bgs.pdf":"https://www.moa.gov.cy/moa/gsd/gsd.nsf/7D8AA8B4C6C20C1BC22583C200464C43/%24file/002_Chalkouha_Final_Report.pdf"})
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(name,b):
    p=ROOT/name
    if '--write' in sys.argv:p.write_bytes(b)
    assert p.read_bytes()==b,name
def sheet(tag,rows):
    f=io.StringIO(newline='')
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    save(P+'-'+tag+'.csv',f.getvalue().encode('utf-8-sig'))
def records(name):
    with (ROOT/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def read(tag):return records(P+'-'+tag+'.csv')
def sources():
    sheet('sources',[dict(file=k,bytes=(D/k).stat().st_size,sha256=sha((D/k).read_bytes()),url=u)for k,u in sorted(U.items())])
    import pypdfium2 as pdf
    assert (D/'ign40c.pdf').read_bytes()==(D/'ign40b.pdf').read_bytes()
    pages=[]
    for k,ns in [('ign40c',[2,192,193,194]),('cu',[5,6,7]),('copper',[1,2]),('quandt',[4,5,6,19]),('paper2',[6,9,10]),('cy_annual',[3,4]),('gfz',[36,37]),('bgs',[1,96,97,98,115,116,123,124,125,126])]:
        with pdf.PdfDocument(str(D/(k+'.pdf'))) as b:
            for n in ns:
                t=b[n-1]
                pix=t.render(grayscale=True).to_pil()
                body=' '.join(t.get_textpage().get_text_range().split())
                pages.append(dict(file=k+'.pdf',pdf=n,text_sha256=sha(body.encode()),gray_sha256=sha(pix.tobytes()),
                    width=pix.width,height=pix.height,url=U[k+'.pdf']+'#page='+str(n)))
    sheet('pages',pages)
    assert 'licenses/by/4.0/' in (D/'top.html').read_text('utf8')
    assert 'licenses/by/4.0/' in (D/'metal.html').read_text('utf8')
    for k in ('toprest','topjson'):
        assert 'Topography_GR/MapServer/5' in (D/(k+'.html')).read_text('utf8')

geod=pyproj.Geod(ellps='WGS84')
def metres(a,b):return round(geod.inv(*a,*b)[2],2)
def positions(k):
    t=features(k)
    assert len(t)==len({a['attributes'].get('OBJECTID',a['attributes'].get('objectid')) for a in t})
    return {a['attributes'].get('OBJECTID',a['attributes'].get('objectid')):a for a in t}
def polygons(layer):
    good={}
    report=[]
    for t in features(layer):
        a=t['attributes']
        i=a.get('objectid_1',a.get('OBJECTID'))
        [path]=t['geometry']['paths']
        shape=sh.Polygon(path)
        valid=path[0]==path[-1]and shape.is_valid
        assert i not in good
        if valid:good[i]=shape
        report.append(dict(layer=layer,id=i,vertices=len(path),eligible=int(valid),
           result='Closed and valid'if valid else 'Open line'if path[0]!=path[-1]else 'Invalid ring',
           url=(OLD+'5/' if layer=='m5' else GSD+'7/')+str(i)))
    return good,report
def geographic():
    # Catalogue item access alone cannot establish redistribution rights.
    assert all(c.get(k+'.json')['access']=='public' for k in ('mw','ww'))
    assert c.get('gr5.json')['name']=='Κορυφές βουνών'
    locate=c.communities()
    pts=list(c.sites(locate))
    links=defaultdict(list)
    for lid,f in [('TW','footprint'),('MV','Maus')]:
        for r in records('Vugg-'+f+'-points.csv'):
            if r['record'].startswith('CYD-'):links[int(r['record'][4:])].append(r['footprint'])
    byid={r['id']:r for r in records('Vugg-point-review.csv')}
    mines=positions('w5')
    quarries=positions('w6')
    old=positions('w3')
    assert len(mines)==35 and len(quarries)==293 and len(old)==292
    valid=lambda g:g and all(isinstance(v,(float,int))and math.isfinite(v)for v in g)
    assert [i for i,t in quarries.items() if not valid(point(t))]==[286]
    assert [i for i,t in old.items() if not valid(point(t))]==[285]
    assert positions('m4')[285]['geometry']is None
    assert all(t['attributes']['υλικό'] is None for t in features('m4'))
    assert all(t['attributes']['Υλικό'] is not None for t in old.values())
    hosted=positions('m2')
    boundaries=positions('w7')
    assert hosted.keys()==boundaries.keys() and len(hosted)==25
    changed=[]
    for i,t in boundaries.items():
        u=hosted[i]
        for k in ('ClassEN','ClassGR','LatomikEN','LatomikGR'):
            assert t['attributes'][k]==u['attributes'][k.lower()]
        [a]=t['geometry']['paths']
        [b]=u['geometry']['paths']
        for x,y in zip(a,b,strict=True):
            if x!=y:changed.append(i)
            assert geod.inv(*x,*y)[2]<1e-6
    assert sorted(changed)==[10,24]
    reverse={point(t):i for i,t in old.items()if valid(point(t))}
    assert len(reverse)==291
    q={i:t for i,t in quarries.items()if valid(point(t))}
    assert [i for i,t in q.items() if point(t)not in reverse]==[179]
    cross=[]
    for one,two,fields in [('w2','m3',['TypeEN','TypeGR','MaterialEN','MaterialGR','QuarryEN','QuarryGR']),
                ('w3','m4',['UseEN','UseGR']),('w5','m7',['Mineral','Orykta','MineNameEN','MineNameGR','StatusEN','StatusGR'])]:
        a=positions(one);b=positions(two)
        assert a.keys()==b.keys()
        for i,t in sorted(a.items()):
            change=[name for name in fields if t['attributes'][name]!=b[i]['attributes'][name.lower()]]
            u=b[i]['geometry']
            dist=metres(point(t),point(b[i]))if u else ''
            assert (not change) or (one=='w5'and i in (2,3)and change==['StatusGR'])
            cross.append(dict(map_layer=one,id=i,hosted=two,offset_m=dist,fields=len(fields),different=' '.join(change),
                 url=GSD+one[1]+'/'+str(i),parallel=OLD+two[1]+'/'+str(i)))
    assert [r['offset_m']for r in cross if r['offset_m']!=0]==['',1130.76]
    sheet('editions',cross)
    for layer,other in [('w6',q),('w5',mines)]:
        native=positions(layer+'b')
        tr=pyproj.Transformer.from_crs(32636,4326,always_xy=True)
        assert c.get(layer+'b.json')['spatialReference']['wkid']==32636
        assert all(metres(point(t),tr.transform(*point(native[i])))<=.02 for i,t in other.items())
    outlines,report=polygons('m5')
    zones,other=polygons('w7')
    assert len(outlines)==135 and len(zones)==21
    sheet('lines',report+other)
    inside=lambda p,shapes:' '.join(str(i)for i,t in shapes.items()if t.contains(sh.Point(p)))
    nearest=lambda p,items:min((metres(p,point(t)),i)for i,t in items.items())
    trace=[]
    for i,t in sorted(quarries.items()):
        p=point(t)
        oi=reverse.get(p)
        ok=valid(p)
        a=t['attributes']
        status='Missing coordinate' if not ok else 'No older point' if not oi else (
            'Exact label' if old[oi]['attributes']['UseEN']==a['ExtractedMaterial']else 'Wording differs')
        trace.append(dict(id=i,status=a['Status'],earlier=oi or '',check=status,outline=inside(p,outlines)if ok else '',
            zones=inside(p,zones)if ok else '',url=GSD+'6/'+str(i),older=GSD+'3/'+str(oi) if oi else ''))
    assert Counter(t['check']for t in trace)=={'Exact label':255,'Wording differs':36,'Missing coordinate':1,'No older point':1}
    sheet('quarries',trace)
    m=[r for r in pts if r['kind']=='Mine']
    for r in pts:
        i=r['id'];p=(r['lon'],r['lat'])
        items=mines if r['kind']=='Mine' else q
        dist,num=nearest(p,items)
        a=items[num]['attributes']
        miss=byid.get('CYD-'+str(i),{})
        others=sorted((metres(p,point(t)),j)for j,t in items.items() if j!=num)
        r.update(map_unit=miss.get('units','CY / CYP / Cyprus'),satellite=' '.join(links[i]),outlines=inside(p,outlines),
            zones=inside(p,zones),nearest=num,metres=dist,other=others[0][1],other_m=others[0][0],
            lead=a.get('MineNameEN',a.get('ExtractedMaterial')),material=a.get('Mineral',a.get('ExtractedMaterial')),
            gsd=GSD+('5/'if items is mines else '6/')+str(num))
    sheet('markers',pts)
    print('Topography',len(pts),Counter(r['kind']for r in pts if r['satellite']),sum(bool(t['outlines'])for t in pts))
    sheet('mines',[dict(id=i,name=t['attributes']['MineNameEN'],commodity=t['attributes']['Mineral'],
        status=t['attributes']['StatusEN'],nearest=min((metres(point(t),(r['lon'],r['lat'])),r['id'])for r in m)[1],
        metres=min(metres(point(t),(r['lon'],r['lat']))for r in m),url=GSD+'5/'+str(i))for i,t in sorted(mines.items())])
    yearbook(pts,q,mines,locate)

NAMES=['Mavrovouni','Phoukasa · Skouriotissa','Phoukasa · Skouriotissa','Phoenix · Skouriotissa',
 'Phoenix · Skouriotissa','Phoenix · Skouriotissa','Apliki','Apliki','Lefka A','Memi','Memi','Alestos',
 'Kokkinopezoula','Kokkinoyia','Agrokipia A','Agrokipia B','Kokkinonero','Peristerka and Pytharochoma',
 'Kapedes','Mathiatis','Sha','Troulloi','Kalavasos','Petra','Mousoullos','Mavridhia','Mavri Sykia',
 'Lantaria','Platies','Maghaleni','Limni','Kinousa','Kinousa','Evloymeni','Vretsia']
LEADS=['1','2','2','2','2','2','3','3','','5','5','4','7','6','23','22','11','10 13','12',
       '32 33','8','9','','30','31','28','27','','29','14','19','24 25','24 25','26','34']
def historical():
    import openpyxl
    rows=list(csv.reader((D/'cy.csv').read_text('utf-8-sig').splitlines()))[1:]
    excel=openpyxl.load_workbook(D/'cy.xlsx',read_only=True)
    assert rows==[[str(x)for x in t] for t in list(excel.worksheets[0].values)[1:]]
    excel.close()
    observations=[]
    for i,(r,name,lead)in enumerate(zip(rows,NAMES,LEADS,strict=True),2):
        observations.append(dict(row=i,label=name,greek=r[0],company=r[1],method=r[2],copper_pct=r[3],
            sulphur_pct=r[4],amount=r[5],period=r[6],district=r[7],gsd_lead=lead,url=U['metal.html']))
    sheet('history',observations)
    assert len(observations)==35

# A reproducible name screen only. Do not assign coordinates from a name or commodity.
HINTS={
 2:('', 'Drapia is not a separate match in the selected boundaries.'),
 3:('MONAGROULLI','Check the district in the yearbook before using this name match.'),
 4:('', 'Parsata remains a district search. The USGS row is inactive.'),
 5:('PENTAKOMO','Compare the bentonite labels and seek the individual licence.'),
 6:('ARADIPPOU, TROULLOI','The GSD massive sulphide mine here is a different commodity from bentonite.'),
 10:('AMATHOUNTA, ARMENOCHORI','Crushed stone needs a separate source for the quarry.'),
 12:('KALAVASOS','A historical ore district shares the locality. It cannot identify a stone quarry.'),
 13:('', 'Vassiliko is not independently resolved to a community here.'),
 14:('SKOURIOTISSA','Six commodity rows share this inactive site. Compare both topographic symbols and the operating periods.'),
 16:('ARADIPPOU,','Search the municipality broadly. Compare gypsum with the separate pigment entry.'),
 18:('MONI','Kato Moni is a different name. A material mismatch is not a site identification.'),
 19:('ARADIPPOU,','Umber is a pigment lead. Several points share the wider municipality.'),
 24:('', 'Poullas requires a site or permit plan.'),
 25:('KIVIDES','Pano and Kato Kivides are both tested. Separate the cutting plant from extraction.'),
 26:('KIVIDES','The listing concerns cutting. Do not count it as another mine.'),
 27:('MITSERO','Historic sulphide mines cannot locate a lime operation.')}
def yearbook(pts,q,mines,locate):
    entries=defaultdict(list)
    for t in records('Vugg-Yearbook.csv'):
        if t['country']=='Cyprus':entries[int(t['facility'][3:])].append(t)
    checks=[];leads=[]
    nearby=[]
    for layer,items in [(5,mines),(6,q)]:
        for i,t in items.items():
            [v]=locate(*point(t))
            a=t['attributes']
            nearby.append((layer,i,v['VIL_NM_E'],a.get('ExtractedMaterial',a.get('Mineral'))))
    assert entries.keys()==HINTS.keys()and sum(map(len,entries.values()))==21
    for i,(target,note)in HINTS.items():
        def match(area):
            if target=='ARADIPPOU,':return area.startswith(target)
            if target=='KIVIDES':return area in ('PANO KIVIDES','KATO KIVIDES')
            return bool(target)and area==target
        a=entries[i]
        x=a[0]
        marks=' '.join(str(r['id'])for r in pts if match(r['area']))
        checks.append(dict(id=x['facility'],name=x['name'],status=x['status'],district=x['division'],
            products=' / '.join(dict.fromkeys(t['commodity']for t in a)),rows=' '.join(t['entry']for t in a),
            target=target,markers=marks,note=note,url=x['source']))
        for layer,k,area,product in nearby:
            if match(area):leads.append(dict(id=x['facility'],area=area,layer=layer,object=k,material=product,url=GSD+str(layer)+'/'+str(k)))
    sheet('facilities',checks)
    sheet('locality',leads)
    historical()

def pangaea():
    data=[];labels=[]
    for k in (674,675,677,678,670):
        f=f'p{k}.txt'
        txt=(D/f).read_text('utf8')
        assert 'CC-BY-4.0'in txt
        header,*rows=[s.split('\t')for s in txt.split('*/')[1].strip().splitlines()]
        assert len(rows)=={674:78,675:252,677:107,678:40,670:20}[k]
        url=U[f].split('?')[0]
        for n,r in enumerate(rows,1):
            if not r[0].startswith('CY'):continue
            if k==674:
                data.append(dict(row=n,event=r[0],sample=r[1],host=r[2],vein=r[3],area=r[5],lat=r[6],lon=r[7],Th=r[8],url=url))
            else:
                twin=next((v for v in data if v['sample']==r[1]),None)
                labels.append(dict(dataset='920'+str(k),row=n,event=r[0],sample=r[1],context=r[3],
                     thermal_row=twin['row']if twin else '',host=twin['host']if twin else '',url=url))
    assert len(data)==78 and len(labels)==176
    assert Counter(t['dataset']for t in labels if t['thermal_row'])=={'920675':20,'920677':5}
    a,b=([float(t['Th'])for t in data if t['event']=='CY5_1'and t['host']==host] for host in ['Analcime','Calcite'])
    assert (len(a),len(b),min(a),max(b))==(6,3,183.5,172.3)
    sheet('troodos',data)
    sheet('labels',labels)

# CR/06/129 Table 15. Empty first melt fields and the last Th-only record stay empty.
T06="""-45.0 -11.5 -3.6 5.88 110.9
-34.9 _ -4.1 6.61 237.8
-44.2 -13.2 -2.3 3.92 207.6
-39.3 _ -1.6 2.81 170.1
-37.3 _ -2.3 3.92 248.9
-44.8 -13.2 -1.7 2.97 209.1
-43.4 _ -1.8 3.13 207.5
_ _ -1.9 3.29 217.3
-42.7 -13.4 -1.8 3.13 247.8
-56.4 -15.0 -1.6 2.81 231.6
-44.7 _ -1.9 3.29 211.5
_ _ _ _ 205.1"""
def tourounjia():
    import statistics
    rows=[]
    calc=lambda t:-1.78*t-.0442*t*t-.000557*t*t*t
    for i,line in enumerate(T06.splitlines(),1):
        freeze,first,last,reported,th=[x if x!='_'else ''for x in line.split()]
        v=round(calc(float(last)),6)if last else ''
        if last:
            assert round(v,2)!=float(reported)
            assert calc(float(last)+.05)-.005<=float(reported)<=calc(float(last)-.05)+.005
        rows.append(dict(inclusion=i,sample='T06',host='Quartz',Tfr=freeze,Tfm=first,Tm=last,
            wt_percent_NaCl_eq=reported,Th=th,replay=v,low=round(calc(float(last)+.05),6)if last else '',
            high=round(calc(float(last)-.05),6)if last else '',url=U['bgs.pdf']+'#page=97'))
    assert round(statistics.mean(float(t['Tm']) for t in rows if t['Tm']),3)==-2.236
    assert round(statistics.mean(float(t['Th']) for t in rows if t['inclusion'] not in (1,4)),2)==222.42
    sheet('T06',rows)

def bukuka():
    # Printed 191, columns 1 and 2. Preserve the original order and the dashes.
    names='SiO2 TiO2 SnO2 Al2O3 Fe2O3 TR FeO MnO CaO MgO K2O Na2O Li2O CO2 SO3 P2O5 WO3 (Ta+Nb)2O5 MoO3 Cu Bi Cl F H2O+ H2O- Insoluble'.split()
    columns=['0.34 0.05 0.011 0.20 - - 7.10 16.12 0.40 0.04 - - - - - - 76.15 0.035 0.001 0.015 0.001 - - - - -',
             '0.34 0.04 0.010 0.37 - - 11.38 11.63 0.33 0.07 - - - - - - 76.12 0.07 0.010 0.002 0.001 - - - - -']
    obs=[]
    for i,(label,values,total)in enumerate(zip(['Белуха, ж. С, шт. 31','Букука, шт. 3'],columns,[100.46,100.37]),1):
        vals=values.split()
        assert round(sum(float(v)for v in vals if v!='-'),2)==total
        for name,v in zip(names,vals,strict=True):
            obs.append(dict(column=i,label=label,host='Wolframite',component=name,printed=v,table_total=total,url=U['ign40c.pdf']+'#page=194'))
    sheet('wolframite',obs)
    gas=dict(zip(['CO','NH3','H2O','H2S','CO2','O2','Combustible total','N2'],['0.0','0.0','0.0','0.0','0.32','13.6','6.39','79.63']))
    assert round(sum(map(float,gas.values())),2)==99.94
    sheet('bulk',[dict(label='Belukha and Bukuka discussion',quartz_g=362,approximately_cm3=30,component=k,percent=v,
        url=U['ign40c.pdf']+'#page=193')for k,v in gas.items()])

def growth():
    rows=[
     ('Phoenix','Chalcopyrite','Digenite','Texture','Digenite along crystal edges and fractures.','bgs',125),
     ('Phoenix','Digenite','Chalcocite','Conflict','Alteration sentence implies this order. The arrow list reverses it. Keep both readings open.','bgs',125),
     ('Phoenix','Chalcocite','Digenite','Conflict','Printed arrow list. Figure 82 shows overlapping ranges and cannot settle this conflict.','bgs',125),
     ('Phoenix','Fractured pyrite','Chalcocite','Overgrowth','Surface coating on preserved pyrite. See also the interpretation on p. 125.','bgs',124),
     ('Phoenix','Chalcocite and digenite','Covellite in fractures','Crosscut','The authors describe later fractures. Do not impose a single sequence on all grains.','bgs',125),
     ('Troodos','Elongate quartz or analcime','Blocky calcite','Cavity fill','Incomplete sealing left room for calcite. No pairing to an individual fluid inclusion.','quandt',6),
     ('Troodos','Older blocky veins','Analcime veins','Model','The crosscutting veins are shown in the regional interpretation, Fig. 9d.','quandt',19),
     ('Semail','Earlier quartz','Syntaxial quartz','Workbook description','File 1, Semail F150:F151. LR-A-Ep17 Qz 3. Sample summary requires reconciliation.','o1',0),
     ('Belukha and Bukuka','Wolframite stage','Sulphide overprint','Author interpretation','Joint discussion. No particular working is assigned the sequence.','ign40c',193),
     ('Belukha and Bukuka','Octahedral or cube-octahedral fluorite','Cubic fluorite','Author interpretation','Habit applied to this discussion only. No general age rule for fluorite.','ign40c',193)]
    sheet('growth',[dict(site=s,early=a,later=b,level=q,note=v,file=f,pdf=p or '',url=U[f+'.pdf']+'#page='+str(p) if p else tf.ARCHIVE)
           for s,a,b,q,v,f,p in rows])
def run(raw=False):
    if raw:
        sources()
        geographic()
        pangaea()
        tf.replay(sheet)
    growth()
    tourounjia()
    bukuka()
    data={k:read(k)for k in ('markers','history','mines','facilities','locality','growth','troodos','T06',
        'wolframite','bulk','blocks','temperatures','analyses','laser','molal','totals')}
    data['urls']={k:U[k+'.pdf'] for k in ('bgs','gfz','copper','quandt','cu','paper2')}
    data['urls'].update(zip=tf.ARCHIVE,top=c.TOP,gsd=GSD,old=OLD)
    assets=data['markers']
    assert len(assets)==97 and sum(bool(r['satellite'])for r in assets)==34
    assert sum(bool(t['outlines'])for t in assets)==16
    assert all(r['satellite']=='TW-11920 MV-7223' and r['nearest']=='2' for r in assets[5:7])
    assert metres(*[(float(a['lon']),float(a['lat']))for a in assets[5:7]])==529.41
    assert sum('MV-'in r['satellite']for r in assets)==25
    assert sum('TW-'in r['satellite']for r in assets)==22
    assert len(data['history'])==35 and len(data['facilities'])==16
    assert len(data['analyses'])==116 and len(data['temperatures'])==196
    assert Counter(t['key'][0] for t in data['analyses'])==dict(B=57,E=27,S=28,V=4)
    assert Counter(t['block'][0] for t in data['temperatures'])==dict(S=164,T=32)
    assert sum(int(t['n']) for t in data['blocks'])==171
    assert {t['key'] for t in data['molal'] if t['match']=='0'}=={'VNa','EFe'}
    assert len(data['totals'])==24 and sum(t['agrees']=='0' for t in data['totals'])==15
    assert len(data['locality'])==72 and len(data['growth'])==10
    assert len(read('pages'))==30 and len(read('members'))==5
    assert Counter(t['status']for t in data['laser'])=={'Numeric':722,'Below limit':344,'n.a.':138,'Dash':114,'DEL flag':58,'Blank':16}
    numeric=[r for r in data['laser']if r['status']=='Numeric']
    for t in data['molal']:
        obs=[r for r in numeric if r['key'][0]==t['key'][0]and r['isotope']==t['isotope']]
        assert len(obs)==int(t['numeric'])
        if t['method']in ('Mean','Median'):
            import statistics
            calc=statistics.mean if t['method']=='Mean'else statistics.median
            tf.check(calc(float(v['reading'])for v in obs),float(t['summary']))
        if t['key']in ('VCa','VLi','VB','VBa','VBr'):assert [r['key'] for r in obs]==['V15']
    assert sum(int(t['match'])for t in data['molal'])==46
    assert len(data['troodos'])==78 and len(read('labels'))==176
    assert sum(len(r['rows'].split())for r in data['facilities'])==21
    assert len(read('sources'))==len(U)
    # The local overview uses Natural Earth map units. It is not the point assignment test.
    if raw:
        import pyogrio as og
        g=og.raw.read('/vsizip/'+Path('ne-units.zip').resolve().as_posix(),columns=['GU_A3'])
        shapes=[sh.make_valid(sh.from_wkb(p))for p,k in zip(g[2],g[3][0]) if k in ('CYP','CYN','ESB','WSB','CNM')]
        assert len(shapes)==5
        shape=sh.union_all(shapes).simplify(.004)
        save(P+'-outline.json',(sh.to_geojson(shape)+'\n').encode())
    shape=json.loads((ROOT/(P+'-outline.json')).read_bytes())
    data['outline']=shape['coordinates'] if shape['type']=='Polygon' else [p[0]for p in shape['coordinates']]
    save(P+'.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    print('Cyprus · 97 markers, 35 history rows, 34 satellite hits, 12 T06 entries, 78 Troodos temperatures, 1,392 laser fields')
    return data
def verify(data,rows,manifest,raw=False):
    study=run(raw)
    files={p.name:sha(p.read_bytes())for p in ROOT.glob(P+'*')if p.suffix in ('.json','.csv')}
    assert files==manifest['cyprus_audits']
    seen=set()
    for r in study['markers']:
        key='CYD-'+r['id']
        assert rows[key][:6]==[float(r['lon']),float(r['lat']),c.title(r),'Cyprus','','']
        assert data['regional'][key]['url']==r['url']
        assert (key in data['pointChanges'])==(r['map_unit'].startswith('-99'))
        seen.add(key)
    assert seen=={k for k in rows if k.startswith('CYD-')}
    assert sum(r[3]=='Cyprus'for r in rows.values())==124
    assert sum(k.startswith('PLY-')and r[3]=='Cyprus'for k,r in rows.items())==14
    assert (ROOT/'index.html').read_bytes().count((ROOT/(P+'.json')).read_bytes().strip())==1
if __name__=='__main__':run('--sources'in sys.argv or '--write'in sys.argv)

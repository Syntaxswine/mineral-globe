"""Follow-up to the unfilled source labels at 6ea4bc7. No Malta WFS coordinates."""
from pathlib import Path
import hashlib
import json
from collections import Counter
from inventory_inputs import INPUTS
import nea

CREDIT='© Norwegian Polar Institute'
DOI='https://doi.org/10.4154/gc.2016.10'
ARCHIVE={
    28:('pyr',[(2,'1926'),(3,'1946'),(6,'1998')],
        'The museum records the 1926 purchase, postwar Soviet coal operations and abandonment in 1998. The mine symbol is separate from settlement symbol 29.'),
    75:('grum',[(4,'1931'),(5,'1967')],
        'Trust Arktikugol resumed mining in 1931. Faults complicated access to the remaining coal. The museum dates final abandonment to 1967. Settlement symbol 74 is separate.'),
    89:('site',[(3,'1932'),(4,'Soviet')],
        'The museum records the sale to the Soviet Union in 1932. This abandoned symbol and the Grøndalen symbol are separate map observations. The sale does not date either opening.'),
    90:('history',[(2,'Arktikugol')],
        'The Soviet investment account covers Barentsburg as a district. The symbol gives no date for the Grøndalen working or proof of its present status.'),
    30:('skan',[(3,'gypsum mine'),(3,'1918'),(3,'anhydrite')],
        'The Polar Institute reports a 1918 venture and renewed trial working in the 1930s. Gypsum and anhydrite were left at the loading site. Here the target follows the history, not a reading of the code gps.'),
}

def read(f):
    return json.loads(Path(f).read_bytes())

def stories():
    from lxml import html
    for key,(short,anchors,note) in ARCHIVE.items():
        name='mb-sj-'+short+'.html'
        dom=html.fromstring(Path(name).read_bytes().decode())
        paragraphs=[' '.join(el.text_content().split()) for el in dom.xpath('//p')]
        for i,s in anchors:assert s in paragraphs[i-1],(name,i,s)
        selected=sorted({v for v,_ in anchors})
        passage='\n'.join(paragraphs[j-1] for j in selected)
        yield dict(site=f'NPI-{key}',scope='District history · no dated portal identification',
            source='Norwegian Polar Institute' if key==30 else 'Svalbard Museum',note=note,
            paragraphs=', '.join(map(str,selected)),file=name,url=INPUTS[name],
            paragraph_sha256=hashlib.sha256(passage.encode()).hexdigest())

def svalbard(land):
    from pyproj import Transformer
    import shapely as sh
    assert 'CC BY 4.0' in Path('mb-sj-license.html').read_text('utf8')
    assert read('mb-sj-meta.json')['copyrightText']=='Norwegian Polar Institute'
    assert read('mb-sj-points.json')['id']==0
    raw=read('mb-sj-raw.json')
    assert not raw.get('exceededTransferLimit') and raw['spatialReference']['wkid']==25833
    selected={}
    for short,pair,n in [('mines','count',3),('closed','former',24)]:
        file=f'mb-sj-{short}.json'
        r=read(file)
        assert not r.get('exceededTransferLimit') and r['spatialReference']['wkid']==4326
        assert read('mb-sj-'+pair+'.json')['count']==len(r['features'])==n
        for t in r['features']:
            selected[t['attributes']['OBJECTID']]=(file,t)
    assert len(selected)==27
    tr=Transformer.from_crs(25833,4326,always_xy=True)
    for index,r in enumerate(raw['features'],1):
        p=r['attributes']
        key=p['OBJECTID']
        k=p['GEO_CODE']
        site=reason=q=''
        x=y=material=basis=''
        if k in (401,402):
            assert p['TYPE']=={401:'Mine',402:'Mine abandoned'}[k]
            q,m=selected.pop(key)
            assert m['attributes']==p
            x,y=m['geometry']['x'],m['geometry']['y']
            xy=tr.transform(r['geometry']['x'],r['geometry']['y'])
            assert max(abs(a-b) for a,b in zip(xy,(x,y)))<1e-8
            point=sh.Point(x,y)
            assert land.distance(point)<.02
            reason='inside' if land.contains(point) else 'coastal review'
            site='NPI-'+str(key)
            code=p['REMARKS']
            material={'C':'Coal','Cu':'Copper','Zn':'Zinc','gps':'Gypsum'}[code]
            basis={'C':'C interpreted as coal · district context','gps':'Polar Institute history'}.get(code,
                   'Element symbol · product unverified')
        else:reason='excluded category'
        yield dict(site=site,decision=reason,feature=index,object_id=key,code=k,kind=p['TYPE'],
            name=p['NAME'].strip() if site else '',raw_remark=p['REMARKS'] if site else '',
            material=material,basis=basis,accuracy=p['ACCURACY'] if site else '',
            east=r['geometry']['x'] if site else '',north=r['geometry']['y'] if site else '',
            longitude=x,latitude=y,file=q,url=INPUTS[q] if q else '',credit=CREDIT)
    assert not selected

def quarries(land):
    from pyproj import Transformer
    import shapely as sh
    for site,name,code,e,n,file,locator,note in [
        ('QRY-55','Tal-Warda','MT',451481,3966547,'mb-quarry.pdf','Bianco (2021) · p. 7 §3.1 and Fig. 4',
         'Softstone Quarry 55 at Qrendi, near Mqabba. The author sampled Lower Globigerina Limestone in the open pit. UTM zone and datum inferred.'),
        ('','Piccolo Fewda','MT',447091,3584992,'mb-quarry.pdf','Bianco (2021) · p. 9 §3.1',
         'Softstone Quarry 32, Mqabba. The printed northing misses Malta. Held without repair.'),
        ('','Tal Balal','MT',452223,3967432,'mb-quarry.pdf','Bianco (2021) · p. 9 §3.1',
         'Area of traditional attribution. The author says the exact quarry is difficult to trace.'),
        ('QRY-7','Pioneer Quarry','HK',842310,821320,'mb-hk7.pdf','GEO Report 7 · section 5 pp. 94, 106–107 · tables 5–6',
         'Anderson Road. Granite from a stockpile on the 245 mPD platform. The face is unknown. Use table 5 for the position. Table 6 has an unclear first northing digit. HK80 inferred from the six-digit grid.'),
    ]:
        crs,area,country,rock,page=(32633,'Qrendi','Malta','Lower Globigerina Limestone',7 if site else 9) if code=='MT' else (
            2326,'Anderson Road','Hong Kong','Granite',16)
        x,y=Transformer.from_crs(crs,4326,always_xy=True).transform(e,n)
        assert land[code].contains(sh.Point(x,y))==(name!='Piccolo Fewda')
        yield dict(site=site,name=name,code=code,country=country,area=area if site else '',rock=rock,
            east=e,north=n,assumed_epsg=crs,trial_lon=round(x,6),trial_lat=round(y,6),note=note,
            locator=locator,file=file,url=INPUTS[file]+'#page='+str(page))

def populations():
    # Ranges are population bounds in ascending order, never fabricated analysis pairs.
    # Th vs ice and hydrohalite, wt% NaCl equivalent, salt mass ratio. None = unreported.
    groups={
        'T3a':('Calcite','Main pipe contact · X, 75 m asl','Fig. 8a–c suggest pseudosecondary textures. No per-inclusion origin.'),
        'T4, T7-4':('Calcite','Lateral branch contacts · X, 75 m asl','Only close to contact. Inclusions too small to measure at 5 cm and undetected at 10 cm.'),
        'KM7-1, KM8':('Calcite','Magnetite core and pyrite rim clasts · surface, 835 m asl','Pooled sample labels. Reported size unit on p. 133 is suspect.'),
        'T2a':('Recrystallized limestone','Main pipe fragment · X, 75 m asl','Text and Fig. 9 say T2a. Table 1 duplicates T2. Table 3 lists calcite T2a-1. Exact grain host unresolved.'),
        'T1':('Quartz','Carbonate clast · X, 75 m asl','Quartz occurs with dickite. No order inferred from association.'),
        'P1, P2':('Calcite','Pyroclastic deposits · surface, 835 m asl','Variable phase proportions. Authors infer boiling.'),
    }
    for i,(sample,pop,th,ice,hyd,sal,ratio,locator,note) in enumerate([
        ('T3a','1a · liquid rich',(343,370),(-17.5,-16.5),None,(19.8,20.6),None,'132 left','Near −50 °C eutectic. Authors suggest a Ca–Na–K chloride fluid.'),
        ('T3a','1b · liquid rich',(275,290),(-2.5,-1.5),None,(2.6,4.2),None,'132 left','Similar eutectic to 1a, much lower equivalent salinity.'),
        ('T3a','2 · coexisting phases, liquid-rich subset',(285,305),None,(-3.2,0),(25.8,26.2),None,'132 both columns','Hydrohalite final melting branch. Th covers the liquid-rich group. Other inclusions form halite near 0 °C, dissolving up to 7 °C for an inferred maximum 26.3 wt%. No vapour-rich transitions recorded.'),
        ('T3a','3 · vapour rich',None,None,None,None,None,'132 right','Ambiguous transitions. No assigned temperature or salinity.'),
        ('T4, T7-4','Liquid rich',(360,375),(-9,-7.4),None,(11,12.9),None,'132 right','Pseudosecondary texture in Fig. 8d.'),
        ('KM7-1, KM8','Primary · liquid rich',(315,335),(-4.1,-2.7),(-29.1,-27.7),(4.5,6.6),(34,41),'133 left','First melting near −52 °C. Ratio and salinity are thermal estimates.'),
        ('KM7-1, KM8','Primary · coexisting phases',(310,325),(-21,-19.1),None,(21.7,23.1),None,'133 left','Salinity refers to the liquid-rich members. Overlapping Th in both phases.'),
        ('KM7-1, KM8','Pseudosecondary · liquid rich',(265,285),(-2.9,-1.3),None,(2.2,4.8),None,'133 left','Mostly liquid rich.'),
        ('KM7-1, KM8','Pseudosecondary · coexisting phases',None,(-3.2,-1.5),None,(2.6,5.1),None,'133 left','Th mostly overlaps the preceding range. No numerical interval stated here.'),
        ('T2a','Pseudosecondary · majority',(330,340),(-10,-9),(-28.5,-27),(12.9,14),(37,45),'133 right','Hydrohalite interval and ratio cover pseudosecondary inclusions collectively.'),
        ('T2a','Pseudosecondary · high salinity',(360,380),(-21,-20.5),None,(22.8,23.1),None,'133 right','Only a few completely homogenized. Many decrepitated at 320–340 °C.'),
        ('T2a','Secondary',(295,310),(-4.5,-2),(-26,-22.1),(3.4,7.1),(52,89),'133 right','Overprints the pseudosecondary population.'),
        ('T1','Primary · liquid rich',(285,320),None,None,(6,8.5),None,'133 right','Secondary inclusions not observed. Authors note a size limitation.'),
        ('P1, P2','Vapour rich · dominant',None,None,None,None,None,'135 bottom','No phase change confirmed through heating to 400 °C. This is not Th.'),
        ('P1, P2','Two phases · liquid-rich subset',(320,340),(-4.6,-4.2),None,(6.7,7.3),None,'135–136','Liquid-rich ice melting. Both liquid- and vapour-rich members of the variable-fill assemblages homogenized over this interval.'),
    ],1):
        host,context,limit=groups[sample]
        t=dict(id='TR-'+str(i),sample=sample,host=host,setting=context,population=pop)
        for k,pair in zip(('th_C','ice_C','hydrohalite_C','wt_NaCl_eq','NaCl_fraction_pct'),(th,ice,hyd,sal,ratio)):
            t[k+'_low'],t[k+'_high']=pair or ('','')
        p=int(locator[:3])
        yield dict(t,note=note,qualification=limit,locator='§4.3 · p. '+locator,
             page=p-120,method='Linkam THMS 600 · p. 127',doi=DOI,url=INPUTS['mb-trep.pdf']+'#page='+str(p-120))

def growth():
    for sample,first,then,dc,do,locator,note in [
        ('T6a-1','Sphalerite','1 · pink carbonate',-4.6,14.4,'Table 3 p. 135','After sphalerite within the syn-ore group.'),
        ('T6a-2','1 · pink carbonate','2 · yellow carbonate',-0.1,11.2,'Table 3 p. 135','Table 2 calls T6a-2* post-ore. Table 3 groups this sequence under syn-ore. Retain relative order only.'),
        ('T6a-3','2 · yellow carbonate','3 · white carbonate',1,14,'Table 3 p. 135','Ordered by the numbered descriptions.'),
        ('T6b-1','Sphalerite','1 · pink carbonate',-4,14.1,'Table 3 p. 135','Separate series with two listed generations.'),
        ('T6b-2','1 · pink carbonate','2 · yellow carbonate',-0.2,9.9,'Table 3 p. 135','No third generation inferred from T6a.'),
        ('T2a','Pseudosecondary inclusions','Secondary overprint','','','§4.3 p. 133','Fluid sequence only. See TR-10 to TR-12 and the Table 1 conflict.'),
        ('Deposit','Pyroxene-rich skarn','Ore mineral overprint','','','§2 p. 125','Common relationship. Authors also describe exceptions in both directions.'),
    ]:
        page=int(locator[-3:])-120
        yield dict(sample=sample,earlier=first,later=then,carbonate_d13C_permil_VPDB=dc,
                   carbonate_d18O_permil_VSMOW=do,locator=locator,note=note,doi=DOI,
                   url=INPUTS['mb-trep.pdf']+'#page='+str(page))

def register(put,table):
    land=nea.countries()
    points=list(svalbard(land['SJ']))
    events=list(stories())
    q=list(quarries(land))
    fluid=list(populations())
    order=list(growth())
    assert len(points)==208 and Counter(p['decision'] for p in points)=={
        'inside':25,'coastal review':2,'excluded category':181}
    for t in points:
        if not t['site']:continue
        put(t['site'],'NPI',round(t['longitude'],6),round(t['latitude'],6),'Svalbard and Jan Mayen',
            'Svalbard',t['name'],t['kind']+' · map classification',t['material'],'','',t['url'],t['raw_remark'],
            file=t['file'],locator='Point symbols · layer 0 · OBJECTID '+str(t['object_id']),
            position='ETRS89 / UTM 33N · EPSG:25833 · survey symbol',references=CREDIT,
            arctic={k:t[k] for k in ('code','accuracy','basis','decision','east','north')},
            archive=next((s for s in events if s['site']==t['site']),None))
    for t in q:
        if t['site']:
            put(t['site'],'QRY',t['trial_lon'],t['trial_lat'],t['country'],t['area'],t['name'],
                'Published quarry sampling',t['rock'],'','open pit' if t['code']=='MT' else '',t['url'],t['rock'],
                file=t['file'],locator=t['locator'],position='Sampling locality · projection inferred',sampleSite=t)
    table('Vugg-Arctic.csv',points)
    table('Vugg-Arctic-history.csv',events)
    table('Vugg-Quarry-samples.csv',q)
    table('Vugg-Trepca.csv',fluid)
    table('Vugg-Trepca-growth.csv',order)
    return dict(fluid=fluid,order=order,quarry=q,credit=CREDIT,licence=INPUTS['mb-sj-license.html'],
                hk=INPUTS['mb-hk118.pdf']+'#page=55',grid=INPUTS['mb-hk-datum.pdf']+'#page=2')

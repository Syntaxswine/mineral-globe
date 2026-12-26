"""Bytíz Bt23C. Keep measured phase, modeled bulk and inferred chronology distinct."""
from hashlib import sha256
from xml.etree import ElementTree as ET
from czech_grid import DIR, URLS
import pypdfium2 as pdf


def extract(table):
    tree=ET.parse(DIR/'bt38.xml')
    file=URLS['bt38.pdf']
    pub=dict(doi='10.3390/min14010087',xml=URLS['bt38.xml'],
             xml_sha256=sha256((DIR/'bt38.xml').read_bytes()).hexdigest())
    def text(x):
        return ' '.join(''.join(x.itertext()).split())
    def page(n):
        return file+'#page='+str(n)
    def data(n,fields):
        t=tree.find(f'.//table-wrap[@id="minerals-14-00087-t00{n}"]')
        names=fields.split()
        assert len(names)==len(t.find('.//thead/tr'))
        for i,tr in enumerate(t.findall('.//tbody/tr'),1):
            assert len(tr)==len(names)
            yield dict(zip(names,map(text,tr)),table=n,row=i,url=page({3:15,4:16,5:17,6:21}[n]),**pub)
    with pdf.PdfDocument(DIR/'bt38.pdf') as d:
        p={n:' '.join(d[n-1].get_textpage().get_text_bounded().split()) for n in (5,6,8,15,16,17,20,21,27)}
    assert '900–950 m' in p[5] and 'shaft No. 19' in p[5] and '561 fluid inclusions' in p[6]
    assert '10 mW' in p[6] and 'peak areas' in p[6]
    assert 'Table 3.' in p[15] and 'Table 4.' in p[16] and 'Table 6.' in p[21]
    assert '43 contained' in p[16] and '58 mol.' in p[17] and 'invisible' in p[20]
    assert 'Pb-670' in p[8] and 'acid etching' in p[8] and 'Pb-756' in p[27]
    t3=list(data(3,'sample host trail generation type n F Th_total Th_carbonic Tm_CO2 Tm_ice Tm_clathrate salinity'))
    t4=list(data(4,'sample host generation type n Th_total Ti Tm_hydrohalite Tm_ice Tm_clathrate salinity'))
    t5=list(data(5,'sample mineral stage d13C_mineral d18O_mineral temp d13C_fluid_calc d18O_fluid_calc'))
    t6=list(data(6,'inclusion trail Th_carbonic Tm_CO2 vol_H2O X_H2O X_CO2 X_CH4 X_N2 density'))
    assert [len(t) for t in (t3,t4,t5,t6)]==[45,22,5,15]
    assert [sum(int(r['n']) for r in t) for t in (t3,t4)]==[130,431]
    for r in t6:
        total=sum(float(r['X_'+k]) for k in ['H2O','CO2','CH4','N2'])
        assert abs(total-1)<.00021
        r['sum_X']=f'{total:.4f}'
        # Diagnostic only. No sample IDs have been supplied in Table 6.
        r['candidate_rows']=' | '.join(str(t['row']) for t in t3 if t['trail']==r['trail'] and t['type']=='C')
    for n,rows in enumerate([t3,t4,t5,t6],3):
        table(f'Vugg-Bytiz-table{n}.csv',rows)
    gas=[]
    def group(host,kind,context,co2,n2,ch4,n,limit):
        gas.append(dict(host=host,type=kind,context=context,CO2=co2,N2=n2,CH4=ch4,reported_n=n,
            unit='mol% · non-aqueous phase',limit=limit,method='DXR Raman, 532 nm, 10 mW, calibrated peak areas · §3',
            locator='§4.2.3 and Fig. 7',url=page(16 if len(gas)<4 else 17),**pub))
    group('Quartz','AC and C','Combined population','95–100 plus 87 and 88','0–5','0–9',43,
          'Two CO₂ exceptions. No pairing of the gas ranges with an individual inclusion.')
    group('Quartz','Ac','Aqueous with carbonic component','86–98','0–3','1–11','','No individual analysis IDs in this passage.')
    group('Quartz','AL+V','Trails','96–98','1–2','1–2','','Separate from growth zones.')
    group('Dolomite','AL+V','Primary','99','0','1',1,'A single inclusion.')
    group('Quartz','AL+V','Centre of one crystal','11','68','21',1,'One inclusion. No sample code in the comparison.')
    group('Quartz','AL+V','Edge of that crystal','31','11','58',1,'One inclusion. Local contrast within a crystal.')
    group('Sphalerite','AL+V','Gas bubbles','59–99','0–20','1–36','','Small mobile bubbles hindered acquisition.')
    table('Vugg-Bytiz-Raman.csv',gas)
    growth=[]
    def edge(sample,earlier,later,process,loc,n=8,site='Bt23C'):
        growth.append(dict(locality=site,sample=sample,earlier=earlier,later=later,process=process,
                           locator=loc,url=page(n),**pub))
    edge('Level 20','Gold-bearing quartz–sulphide vein','Bt23C','Crosscutting at the archive sampling site','§3',5)
    edge('Pb-668','Siderite','Sphalerite, quartz and calcite','Replacement','Fig. 3a')
    edge('Pb-668','Siderite','Quartz and zoned dolomite–ankerite','Replacement','Fig. 3b')
    edge('Pb-668','Sphalerite','Dolomite–ankerite','Minor replacement','Fig. 3c')
    edge('Pb-670','Galena face','Chlorite lining','Coating','Fig. 3d')
    edge('Pb-670','Chlorite lining','Calcite','Overgrowth','Fig. 3d')
    edge('Pb-666','Fractured sphalerite','Calcite and V-rich chlorite','Cavity filling','Fig. 3e')
    edge('Pb-668','Sphalerite and galena band','Baryte','Overgrowth','Fig. 3f')
    edge('Pb-668','Dolomite–ankerite veinlets','Quartz veinlet','Successive fracture fills','Fig. 3f')
    edge('Pb-668','Baryte','Calcite','Druse fill removed during etching','Fig. 3f')
    edge('Pb-666','Sphalerite and galena','Quartz crystals','Overgrowth','Fig. 3g')
    edge('Pb-859','Dissolved siderite zone','Dolomite–ankerite and chlorite','Open-space growth','Fig. 13b',27,'Háje · H32A')
    edge('Pb-756','Corroded dolomite I','Dolomite II','Later zoning','Fig. 13d',27,'Brod · B117 · level 6')
    edge('Pb-756','Dolomite II','Calcite','Final space fill','Fig. 13d',27,'Brod · B117 · level 6')
    table('Vugg-Bytiz-growth.csv',growth)
    return dict(thermal=t3+t4,gas=gas,bulk=t6,stable=t5,growth=growth)


def archive(table):
    import re
    base='https://www.diamo.cz/storage/app/media/web/archiv-diamo/prilohy/'
    output=[]
    def add(file,url,page,number,title,locator,dates,year=''):
        output.append(dict(archive='640000010',series=locator,number=number,subject=title,span=dates,
            aid_year=year,source=base+url+'#page='+str(page),file='survey38/'+file,
            sha256=sha256((DIR/file).read_bytes()).hexdigest(),page=page,
            status='Catalogue only · underlying material unseen'))
    with pdf.PdfDocument(DIR/'fonds38.pdf') as f:
        for n,num,title,dates in [(1,2,'Czechoslovak uranium industry directorate, Příbram','(1931) 1967 - 1988 (1998)'),
                                  (1,4,'Western Bohemia uranium mines','(1778) 1946 - 1991 (1997)'),
                                  (1,5,'Příbram uranium mines','1948 - 1991 (1999)'),
                                  (2,47,'JD Bytíz, Dubenec','1960 - 1965')]:
            text=' '.join(f[n-1].get_textpage().get_text_bounded().split())
            assert re.search(r'\b'+str(num)+r' [^{}]+\{ '+re.escape(dates),text)
            add('fonds38.pdf','prehled-fondu-sbirek.pdf',n,num,title,'Fonds · 16 Aug 2024',dates)
    with pdf.PdfDocument(DIR/'aid38.pdf') as f:
        text=' '.join(f[0].get_textpage().get_text_bounded().split())
    assert '640000010' in text and '28. 3. 2023' in text
    subjects=['Příbram · primary records',*[f'Příbram · block maps {i}' for i in range(1,4)],
              'Příbram · projects and reports',*[f'Příbram · survey and geological drawings {i}' for i in range(1,4)],
              *[v+' · survey and geological drawings' for v in ('Okrouhlá Radouň','Zadní Chodov','Vítkov II','Dyleň')],
              'Western Bohemia and Okrouhlá Radouň · projects and reports','Liberec · exploration unit VIII Příbram']
    for num,topic in zip([*range(341,354),404],subjects):
        raw=text.split(str(num)+' Uranové' if num!=404 else '404 Uranový')[1].split(' 200')[0]
        span=re.search(r'\([\d\[\]]+\) \d{4} - \d{4}(?: \(\d{4}\))?',raw)[0]
        year=2002 if num==341 else 2005 if num==404 else 2000
        assert span+' '+str(year) in text
        add('aid38.pdf','arch-pomucky.pdf',1,num,topic,'Provisional inventory · 28 Mar 2023',span,year)
    table('Vugg-Bytiz-archive.csv',output)
    return output


def register(put,links,table):
    from czech_grid import references
    links.update({(DIR/f).as_posix():url for f,url in URLS.items()})
    result=references(put,table)
    result['bt']=extract(table)
    result['archive']=archive(table)
    return result

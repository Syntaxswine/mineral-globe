"""Extract three regional reference studies from local files. Never join fluid populations by row position."""
import re,zipfile,xml.etree.ElementTree as et
from pathlib import Path
import pdfplumber
import international as m
from followup import record,reading

ch='https://www.research-collection.ethz.ch/server/api/core/bitstreams/12c50af3-d096-48f4-9b1f-e9508173ae10/content'
uk='https://ars.els-cdn.com/content/image/1-s2.0-S0169136818308989-mmc1.docx'
article='https://eprints.whiterose.ac.uk/id/eprint/144563/2/Pennines%20-REE.pdf'
mx='https://www.garciaruiz.net/Naica/Naica/Literatura_files/supplementary.pdf'
def swiss():
    path='literature/swiss85.pdf'
    m.study('Gerstenegg','Gerstenegg fissure · Grimsel','Switzerland','Rauchenstein-Martinek (2014) · ETH Zürich · Gerstenegg fissure',
        'https://doi.org/10.3929/ethz-a-010342954','Appendix A pp. 141–143 · PDF 152–154 · FIA and element menu. Methods pp. 32–33, 67.',[path],ch)
    groups={'A':'KM-GE-6 chip 1 · core','B':'KM-GE-6 chip 2 · rim','C':'KM-GE-11 · west','D':'KM-GE 20.1 · centre'}
    def cells(words,fia,low,high,columns):
        label,=[w for w in words if w['text']==fia and low<w['top']<high]
        data={}
        for w in words:
            if w==label or abs(w['top']-label['top'])>2:continue
            col=min(columns,key=lambda k:abs(columns[k]-w['x1']))
            assert abs(columns[col]-w['x1'])<4 and col not in data,(fia,w,col)
            data[col]=w['text']
        return {k:data.get(k,'') for k in columns}
    major=dict(zip('Li Na K Rb Cs Mg Ca Sr Ba B Al Fe Mn Cu Zn Pb Ag As Sb Ti S'.split(),
                   [128,157,188,216,245,273,307,337,365,393,422,451,479,507,535,563,592,620,648,676,712],strict=True))
    # Skip the duplicate molar columns and all calculated thermometers to the right of Th.
    lower=dict(zip('Cl Br Tm Th'.split(),[134,195,322,358]))
    gold=dict(zip('Na Cs Sr Mn Cu Zn Pb Ag Au As S Tm Th'.split(),[117,149,177,205,234,262,290,319,347,376,404,447,490],strict=True))
    with pdfplumber.open(path) as doc:
        for n,menu,letters in [(153,'wide','ABC'),(154,'Au','BD')]:
            words=doc.pages[n-1].extract_words()
            for letter in letters:
                for num in range(1,7 if letter=='D' else 4):
                    fia=letter+str(num)
                    if n==153:
                        data=cells(words,fia,100,280,major)
                        data.update(cells([w for w in words if w['x1']<361 and all(abs(w['x1']-x)>4 for x in [166,227,280])],fia,330,460,lower))
                    else:data=cells(words,fia,200,350,gold)
                    th=data.pop('Th')
                    ice=data.pop('Tm')
                    assert ice and bool(th)==(fia not in (['B3','C2','C3'] if n==153 else ['B2']))
                    # The follow-up explicitly identifies only the A and B rows of its wide menu in Fig. 5B–C.
                    kind=({'A':'pseudosecondary','B':'secondary'}.get(letter) if n==153 else None)
                    row=record('quartz','Gerstenegg',f'Appendix A p. {n-11} · PDF {n} · {menu} · {fia}',groups[letter]+' · '+fia,
                        'Tm ice '+ice+' °C · '+menu+' menu · '+', '.join(f'{k} {v}' for k,v in data.items() if v)+' ppm',
                        'LA-ICP-MS',level='assemblage average',th=th,
                        kind=kind or 'unclassified',basis='Rauchenstein-Martinek et al. (2016) Fig. 5B–C and Table 4 · https://doi.org/10.1111/gfl.12194' if kind else '',
                        flag='Trail order only within each series. B labels recur across menus. Na used for standardization. Blanks unknown. Th excludes calculated thermometers.')
                    for key,raw in data.items():
                        reading(row,key,raw,'ppm','elemental analysis',qual='calibration' if key=='Na' else '')

def pennines(write):
    path='literature/orege1.docx'
    doc=et.fromstring(zipfile.ZipFile(path).read('word/document.xml'))
    tables=doc.findall('.//{*}tbl')
    def cells(n):
        return [[''.join(t.text or '' for t in c.findall('.//{*}t')).strip() for c in r.findall('{*}tc')] for r in tables[n-1].findall('{*}tr')]
    sites=[]
    for n,block in [(1,'Alston'),(2,'Askrigg')]:
        src='Pennine'+block
        m.study(src,block+' Block · North Pennines','United Kingdom',
            'Kraemer et al. (2019) · North Pennine Orefield · '+block+' Block',
            'https://doi.org/10.1016/j.oregeorev.2019.03.014',
            f'ESM Tables {n} and 3 · DOCX tr from 1 including headers and mineral labels. §3.1 · '+article,
            [path,'literature/pennine19.pdf'],uk)
        rows=cells(n)
        keys=rows[1][3:]
        assert 'µg/kg' in rows[0][3] and keys==['Na','K','Li','Cl','Br']+(['SO4'] if n==2 else [])+['Na/Br','Cl/Br']
        for j,(sample,loc,grid,*raw) in enumerate(rows[2:],3):
            if not loc:
                assert not any([grid,*raw])
                host=sample.lower()
                site=ref=''
                continue
            site=site if loc=='”' else loc
            ref=ref if grid=='”' else grid
            assert site and ref and host in ['fluorite','quartz','barite','calcite','sphalerite']
            pos=f'ESM Table {n} · tr {j}'
            row=record(host,src,pos,sample+' · '+site+' · '+ref,'Crush-leach · '+', '.join(f'{k} {v}' for k,v in zip(keys,raw) if v),
                'Crush-leach',level='bulk sample',flag='Extract as analysed. Multiple inclusions possible. Ratios as printed. Grid references uncorrected. Asterisk denotes isotope work.')
            for k,v in zip(keys,raw,strict=True):
                if '/' in k:reading(row,k,v,'ratio','reported ratio')
                else:reading(row,k,v,'µg/kg','crush leachate')
            sites.append([src,pos,host,sample,loc,grid,site,ref,*raw[:5],raw[5] if n==2 else '',*raw[-2:],uk,m.sources[src]['files'][0]['sha256']])
        for j,(region,host,te,hyd,ice,th,sal) in enumerate(cells(3)[2:],3):
            if region:current=region
            if current!=block+' Block':continue
            record(host.lower(),src,f'ESM Table 3 · tr {j}',current+' · '+host,
                f'Te {te} · Thyd {hyd or "—"} · Tice {ice} · Th {th} · {sal} wt% NaCl equiv.',
                'Microthermometry',th_text=th,salt_text=sal,level='regional range',
                flag='Block and host only. No per-sample match to ESM 1 or 2.')
    assert len(sites)==85
    write('Vugg-Pennines.csv','study locator host sample locality_printed grid_printed locality grid Na K Li Cl Br SO4 Na_over_Br Cl_over_Br supplement sha256'.split(),sites)

def naica(write):
    path='literature/naica07.pdf'
    src='Naica07'
    m.study(src,'Cave of Crystals · Naica mine','Mexico','García-Ruiz et al. (2007) · Formation of natural gypsum megacrystals in Naica, Mexico',
        'https://doi.org/10.1130/G23393A.1','Data Repository pp. 6–9 · DR7, DR9, DR2. DR4 p. 11 mine water separate.',[path],mx)
    with pdfplumber.open(path) as doc:
        body=doc.pages[8].extract_text().split('temperatures')[1].split('Solid inclusions')[0]
        temp=re.findall(r'\d+,\d+',body)
        assert len(temp)==31 and temp[0]=='54,1' and temp[-1]=='48,1'
        kw=dict(kind='primary',basis='§2.2 pp. 6–7 and Fig. DR7 · growth bands in cave gypsum (selenite). Biphasic subset.')
        for j,v in enumerate(temp,1):
            record('selenite',src,f'Table DR2 p. 9 · value {j}','Cave gypsum · heating',f'Th to liquid {v} °C',
                   'Microthermometry',th=v.replace(',','.'),th_text=v,level='individual inclusion',
                   flag='Ordinal only. Authors infer growth near 54 ± 7 °C on p. 6. No pairing to DR9.',**kw)
        record('selenite',src,'Fig. DR9a p. 8','Cave gypsum · freezing','Tm ice −0.1 to −1.1 °C · 0.31 to 1.9 mass % NaCl',
               'Cryometry',salt_text='0.31–1.9 mass % NaCl',n=33,flag='Separate fragments from DR2. Reported conversion retained.',**kw)
        lines=doc.pages[10].extract_text().splitlines()
        ids=next(l for l in lines if l.strip().startswith('290-1976')).split()
        assert ids==['290-1976','390-1976','430-1976','640-2002','530-2003']
        rows=[]
        for k in 'Temperature pH Alkalinity Cl SO4 F Ca Mg Sr Na K SiO2 Al Mn Fe'.split():
            line,=[l for l in lines if l.split()[:1]==[k.rstrip("24")]]
            vals=line.split()[-5:]
            for sample,v in zip(ids,vals,strict=True):
                float(v.lstrip('<'))
                rows.append([src,'Table DR4 p. 11',sample,k,v,'upper limit' if v.startswith('<') else 'reported',
                             {'Temperature':'°C','pH':'pH at 20 °C','Alkalinity':'mg/L CaCO3 at 20 °C'}.get(k,'mg/L'),mx,m.sources[src]['files'][0]['sha256']])
        write('Vugg-Naica-water.csv','study locator depth_m_year analyte printed qualifier unit supplement sha256'.split(),rows)

def machow(write):
    path='literature/machow25.pdf'
    src='Machow25'
    link='https://doi.org/10.24425/agp.2024.152664'
    download='https://journals.pan.pl/Content/134914/e42%20Parafiniuk%20et%20al.pdf'
    m.study(src,'Machów Mine · Tarnobrzeg','Poland','Parafiniuk, Gąsiński & Kozłowski (2025) · Celestine inclusions, Machów · CC BY 4.0',
        link,'Methods p. 4, Tables 1 and 2 pp. 7, 9 by MG sample and inclusion number. Text-fig. 13 intergrowths held separately.',[path],download)
    with pdfplumber.open(path) as pdf:
        tables=pdf.pages[6].extract_tables()
        gas_table,=pdf.pages[8].extract_tables()
    gases={}
    for name,num,ch4,n2 in gas_table[1:]:
        if name:sample=name
        assert int(ch4)+int(n2)==100
        gases[sample,num]=[ch4,n2]
    assert len(gases)==20
    audit=[]
    for t in tables:
        for name,num,sal,na,ca in t[1:]:
            if name:sample=name[::-1]  # rotated group labels in the PDF
            assert re.fullmatch(r'MG-\d+',sample)
            tag=sample+' · inclusion '+num
            mixed=sample in ('MG-6','MG-7','MG-8')
            conflict=int(na)+int(ca)!=100
            assert conflict==((sample,num)==('MG-9','5'))
            gas=gases.pop((sample,num),None)
            pos='Table 1 p. 7 · '+tag
            flag='Salt fractions inferred by freezing in a ternary system. '
            if conflict:flag+='Printed sum 110%. Both salt fractions excluded. '
            if gas:flag+='Gas volume from microsyringe and reagent tests. N2 assumed by difference. '
            if mixed:flag+='Text-fig. 13 intergrowth. Tables name celestine, dark areas indicate strontianite. Host not assigned.'
            audit.append([src,pos,sample,num,sal,na,ca,'check column sum' if conflict else 'model',
                          'Table 2 p. 9 · '+tag if gas else '',*(gas or ['','']),'held' if mixed else 'celestine',
                          flag.strip(),link,download,m.sources[src]['files'][0]['sha256']])
            if mixed:continue
            row=record('celestine',src,pos,tag,
                f'Salt concentration {sal} wt% NaCl eq. · salt fractions NaCl {na}, CaCl2 {ca} wt%'+
                (f' · Table 2 p. 9 · CH4 {gas[0]}, inferred N2 {gas[1]} vol%' if gas else ''),
                'Microthermometry',sal=sal,level='individual',flag=flag.strip())
            for key,raw in [('NaCl',na),('CaCl2',ca)]:
                reading(row,key,raw,'wt% of salt','salt model',qual='check column sum' if conflict else '')
            if gas:
                reading(row,'CH4',gas[0],'vol%','gas phase',method='Microsyringe · gas reaction')
                reading(row,'N2',gas[1],'vol%','gas phase',method='Residual gas',qual='assumed residual')
    assert len(audit)==len({(a[2],a[3]) for a in audit})==80 and not gases
    write('Vugg-Machow.csv','source locator sample inclusion salt_wt_pct_NaCl_eq NaCl_pct_of_salt CaCl2_pct_of_salt fraction_status gas_locator CH4_vol_pct assumed_N2_vol_pct host_decision note citation pdf sha256'.split(),audit)

def collect(write):
    machow(write)
    start=len(m.measurements)
    first=len(m.records)
    swiss()
    pennines(write)
    naica(write)
    def audit():
        for row in m.records[first:]:
            s=m.sources[row['source']]
            # Preserve thermometry even when an inclusion has no elemental analyses.
            fields=[a[6:11]+[a[12]] for a in m.measurements[start:] if a[1:3]==[row['source'],row['record']]]
            for k,unit in [('Th_as_printed','°C'),('salinity_as_printed','wt% NaCl equivalent')]:
                if row[k]:fields.append([k,unit,row[k],'as printed',row['Th_C'] if k=='Th_as_printed' else None,'thermal'])
            for data in fields:
                yield [*[row[k] for k in 'source record mineral sample classification method level'.split()],*data,row['flag'],s['url'],s['download'],s['files'][0]['sha256']]
    write('Vugg-anchor-chemistry.csv','study locator host sample classification method level field unit printed qualifier numeric_value type note citation input_url sha256'.split(),audit())
    import grimsel
    grimsel.collect()

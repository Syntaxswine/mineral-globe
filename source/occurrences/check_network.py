"""Cross-check the app against exports using independent record-set intersections."""
import csv,gzip,hashlib,itertools,json,math,re
from collections import Counter,defaultdict
from pathlib import Path
p=Path('../..')
def table(name):
    with (p/name).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
def check_pdf_pages(claims):
    """Recover the cited manuscript page from the locator independently of growth.py."""
    from pypdf import PdfReader
    readers={}
    pages={}
    checked=0
    for c in claims.values():
        path=c['input']
        if not path.endswith('.pdf'):continue
        if path not in readers:readers[path]=PdfReader(path)
        printed=int(re.search(r'\bp\. (\d+)',c['locator'])[1])
        page=printed-{'Taymet-Cu':77,'Sims-Erebus':234,'tsumeb':77,'Machow25':0,'Zingg25':0,'Gerstenegg':-11,'Rosia':0,'Ontoev64':133,'Bukuka19':89,'Belukha19':89,'Anton19':89,'Ivigtut99':-1}[c['linked_study']]
        assert 1<=page<=len(readers[path].pages)
        if (path,page) not in pages:
            if '/kukulbey/' in path or '/greenland/' in path:
                import subprocess
                content=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8','-f',str(page),'-l',str(page),path,'-'],
                                                stderr=subprocess.DEVNULL).decode().replace(chr(26),'-')
            else:content=readers[path].pages[page-1].extract_text()
            pages[path,page]=hashlib.sha256(' '.join(content.split()).encode()).hexdigest()
        assert pages[path,page]==c['passage_sha256'],c['claim']
        checked+=1
    assert checked==73
    print('PDF passage hashes',checked,'claims across',len(pages),'pages')

def check_vent_counts():
    vents={v['proxy']:v for v in table('Vugg-ingredients.csv') if v['source']=='Vent'}
    review=list(table('Vugg-vent-review.csv'))
    held=list(table('Vugg-vent-held.csv'))
    assert len(review)==len(vents)==44 and len(held)==27
    assert {v['proxy'] for v in review}==vents.keys()
    assert all(abs(float(h['raw_latitude']))>90 and h['field']=='Guaymas Basin' for h in held)
    for r in review:
        k=r['proxy']
        rows=[v['excel_row'] for v in held if k in v['positive_proxies'].split(' | ')]
        assert ' | '.join(rows)==r['excluded_excel_rows']
        assert len(rows)==int(r['invalid_coordinates'])
        assert int(r['positive_HF'])-int(r['missing_coordinate'])==int(r['numeric_coordinates'])
        assert int(r['numeric_coordinates'])-len(rows)==int(r['mapped_positive'])
        assert r['mapped_positive']==vents[k]['positive_records'] and r['reported_field_and_unit']==vents[k]['reported_field_and_unit'],k
    print('Reconciled MARHYS proxies',len(review),'with exclusions for',sum(bool(r['excluded_excel_rows']) for r in review))

def check_new_cells(ledger):
    """Read physical XML cells by table label, independent of the expansion parser."""
    from xml.etree import ElementTree as et
    docs={}
    seen=set()
    for r in ledger:
        k=r['study']
        if k not in ('min12040410','min14121224','min16010099'):continue
        if k not in docs:
            root=et.parse('literature/'+k+'.xml')
            docs[k]={el.findtext('label'):[[(''.join(td.itertext())).strip() for td in tr for _ in range(int(td.get("colspan",1)))] for tr in el.findall('.//tr')]
                     for el in root.findall('.//table-wrap')}
        title,where=r['locator'].split(' · ')
        t=docs[k][title]
        n=int(where.split()[-1])-1
        name=r['analyte']
        if k=='min16010099':
            assert title=='Table 2' and where.startswith('column ')
            assert t[1][n]=='Quartz' and r['sample']==t[0][n]+' · Stage '+t[2][n]
            assert r['host_stage']=='Stage '+t[2][n] and r['classification']=='bulk analysis'
            i,=[j for j,v in enumerate(t) if v[0]==name]
            assert r['unit']==('mol%' if 3<=i<=8 else '10⁻⁶ as printed')
            assert r['method']==('Gas chromatography' if i<9 else 'Ion chromatography')
            value=t[i][n]
        elif k=='min12040410':
            assert r['host']=='halite' and r['classification']=='primary' and r['unit']=='mg/L'
            assert t[n][1]==r['sample'] and name not in ('Na','Cl')
            assert len(t[1])==7 and len(t[n])==9
            value=t[n][2+t[1].index(name)]  # Sample and Number span both header rows.
        else:
            assert r['host']=='quartz' and not r['claims'] and r['unit']=='mol%'
            assert r['sample']==t[n][0]+' m · '+('Room temperature' if n<14 else 'Heated to 140 °C')
            value=t[n][t[0].index(name)]
        ident=k,title,n,name
        assert ident not in seen and r['printed']==value,ident
        seen.add(ident)
        if value in ('-','0.0'):assert not r['numeric_value']
        else:assert float(r['numeric_value'])==float(value.replace(',',''))
    assert len(seen)==470
    print('Matched new XML cells',len(seen))

def check_host_pass(obs,chemistry,ledger):
    from xml.etree import ElementTree as et
    from pyproj import Transformer
    from taymet import audit
    copper=list(table('Vugg-copper-audit.csv'))
    assert [list(r.values()) for r in copper]==[[str(x) for x in row] for row in audit()]
    assert len(copper)==19 and sum(not r['part_of'] for r in copper)==8
    assert all(v['host_stage']=='unresolved' for v in chemistry if v['study']=='Taymet-Cu')
    assert not any(v['source'].startswith(('Taymet-','MH-','min11020144','IR83')) for v in table('Vugg-broth-checks.csv'))
    chem={(v['source'],v['locator'],v['analyte']):v for v in table('Vugg-inclusion-chemistry.csv')}
    for r in copper:
        name=r['analyte']+(' ('+r['role']+')' if r['role']!='top level' else '')
        assert chem[r['study'],r['locator'],name]['reported_text']==r['printed']
    corrida=et.parse('literature/min11020144.xml')
    groups=list(table('Vugg-Corrida.csv'))
    original=next(t for t in corrida.findall('.//table-wrap') if t.findtext('label').rstrip('.')=='Table 6')
    assert len(original.findall('.//tr'))==17 and len(groups)==15
    for i,(tr,r) in enumerate(zip(original.findall('.//tr')[2:],groups),3):
        cells=[''.join(c.itertext()).strip() for c in tr]
        assert cells==list(r.values())[2:11][-len(cells):]
        row=obs[r['study'],r['locator']]
        assert row['Th_reported_C']==r['Th_C'] and row['salinity_reported']==r['NaCl_eq_wt_pct']
    gas=[v for v in ledger if v['study']=='min11020144']
    assert [r['analyte'] for r in gas]==['CO2','N2','CH4']
    assert '/'.join(r['printed'] for r in gas) in ''.join(corrida.findall('.//fig')[4].find('caption').itertext())
    assert {r['host_stage'] for r in gas}=={'Type 1'}
    with open('literature/ManningAndHofstra_NobleGasData_3.csv',encoding='utf-8-sig') as f:
        samples=list(csv.DictReader(f))
    noble=list(table('Vugg-noble-gases.csv'))
    assert len(noble)==248==len({(v['SampleID'],v['field']) for v in noble})
    for r in noble:
        sample=samples[int(r['locator'].split()[-1])-2]
        assert sample['SampleID']==r['SampleID'] and sample['MinSpec']==r['MinSpec']
        assert sample[r['field']]==r['raw'] and sample[r['uncertainty_field']]==r['uncertainty_raw']
        assert bool(r['numeric'])==(float(r['raw'])>=0) and bool(r['uncertainty_numeric'])==(float(r['uncertainty_raw'])>=0)
        k=(r['study'],r['locator'],r['field'])
        if r['single_host']:
            assert chem[k]['reported_text']==r['raw'] and chem[k]['vugg_id']==r['single_host']
        else:assert k not in chem
    assert Counter(r['result'] for r in table('Vugg-90-search.csv'))=={'host specific':2,'pooled only':3,'no linked study':85}
    for r in table('Vugg-screen-inputs.csv'):
        assert hashlib.sha256((Path('literature')/r['xml']).read_bytes()).hexdigest()==r['sha256']
    archived=json.loads(Path('gsi-2014.json').read_bytes())['features']
    ie=list(table('Vugg-Ireland.csv'))
    ref={str(f['attributes']['OBJECTID']):f['attributes'] for f in archived}
    sites={r['site_id']:r for r in table('Vugg-regional-mines.csv') if r['source']=='IEQ'}
    assert len(ie)==len(ref)==len({r['OBJECTID'] for r in ie})==234
    assert len(sites)==len({r['site_id'] for r in ie})==211
    tr=Transformer.from_crs(4326,2157,always_xy=True)
    for r in ie:
        a=ref[r['OBJECTID']]
        assert all(r[k]==('' if v is None else str(v)) for k,v in a.items())
        site=sites[r['site_id']]
        assert (r['QUARRYNAME'],r['SITECOUNTY'])==(site['site_name'],site['area'])
        itm=tr.transform(float(site['longitude']),float(site['latitude']))
        assert math.dist(itm,(a['X_ITM'],a['Y_ITM']))<2
    print('Checked 90-host screen, Taymet, Corrida, USGS gas extracts and Irish quarries')

def check_broths():
    import zipfile,xml.etree.ElementTree as et
    import pypdfium2 as pdf
    from pyproj import Transformer
    # Compare against the previous independent simulator export, including empty host lists,
    # authored zeros, nonchemical controls, and original JavaScript field names.
    audit=list(table('Vugg-broth-audit.csv'))
    entries={(r['scenario'],r['initial_field']):r for r in audit}
    assert len(entries)==len(audit)==858
    saved={v['scenario']:v for v in table('Vugg-broths.csv')}
    assert len(saved)==41
    for scenario,v in saved.items():
        fields=json.loads(v['initial_model_fluid_json'])
        fields.update(T_C=v['initial_T_C'],pressure_kbar=v['initial_pressure_kbar'])
        assert fields.keys()=={f for s,f in entries if s==scenario}
        for f,n in fields.items():
            entry=entries[scenario,f]
            assert entry['revision']==v['revision'] and entry['model_value']==str(n)
            if entry['example_host']:assert entry['example_host'] in v['target_minerals'].split(', ')
            if f=='salinity':assert math.isclose(float(entry['activity_proxy_wt_pct']),float(n)/10)
    assert {(s,k)for (s,k),a in entries.items()if a['finding']=='Consistent'}=={('naica_geothermal','T_C'),('naica_geothermal','salinity')}
    assert entries['grimsel_alpine_cleft','Na']['finding']=='Excluded'
    raw=list(table('Vugg-anchor-chemistry.csv'))
    cells={(c['study'],c['locator'],c['field']):c for c in raw}
    assert len(cells)==len(raw)==997
    assert sum(r['type']=='elemental analysis' and bool(r['numeric_value']) for r in raw)==254
    assert sum(r['type']=='crush leachate' and bool(r['numeric_value']) for r in raw)==443
    for v in raw:
        if v['type']!='thermal':assert bool(v['numeric_value'])==(v['qualifier']=='reported')
    paired=defaultdict(list)
    for v in table('Vugg-broth-ratios.csv'):
        s,k=v['scenario'],v['numerator']
        pair=[]
        for c,f in [('a',k),('b',v['denominator'])]:
            r=cells[v['study'],v['locator'],f]
            assert (r['host'],r['sample'],r['unit'],r['qualifier'],r['printed'])==(v['host'],v['sample'],v['common_unit'],'reported',v['reported_'+c])
            assert v['model_'+c]==entries[s,f]['model_value']
            pair.append(float(r['numeric_value']))
        assert float(v['reported_ratio'])==pair[0]/pair[1]
        assert float(v['model_ratio'])==float(v['model_a'])/float(v['model_b'])
        paired[s,k,float(v['model_ratio'])].append(pair[0]/pair[1])
    assert len(paired)==6 and sum(map(len,paired.values()))==103
    for (s,k,target),values in paired.items():
        inside=min(values)<=target<=max(values)
        assert entries[s,k]['finding']==('Ratio inside' if inside else 'Ratio outside')
    # Re-read the printed supplement independently of the tabular PDF parser.
    doc=pdf.PdfDocument('literature/machow25.pdf')
    raw_pl=list(table('Vugg-Machow.csv'))
    assert len(raw_pl)==80 and sum(v['host_decision']=='held' for v in raw_pl)==20
    assert sum(bool(v['gas_locator'])for v in raw_pl)==20
    for page,fields in [(7,['salt_wt_pct_NaCl_eq','NaCl_pct_of_salt','CaCl2_pct_of_salt']),(9,['CH4_vol_pct','assumed_N2_vol_pct'])]:
        words=' '.join(doc[page-1].get_textpage().get_text_range().split())
        series=defaultdict(list)
        for obs in raw_pl:
            if obs[fields[0]]:series[obs['sample']].extend([obs['inclusion'],*(obs[k] for k in fields)])
        for mg,values in series.items():assert ' '.join([mg,*values]) in words
    retained={v['locator'] for v in raw_pl if v['sample'] not in ('MG-6','MG-7','MG-8')}
    assert retained=={v['locator']for v in table('Vugg-inclusions.csv') if v['source']=='Machow25'}
    assert {v['sample'].split(' · ')[0] for v in table('Vugg-growth-chemistry.csv') if v['study']=='Machow25'}=={'MG-14'}
    chem_pl=[v for v in table('Vugg-inclusion-chemistry.csv') if v['source']=='Machow25']
    assert Counter(v['qualifier'] for v in chem_pl)=={'reported':135,'assumed residual':17,'check column sum':2}
    assert {v['reported_text'] for v in chem_pl if v['qualifier']=='check column sum'}=={'74','36'}
    assert not any(v['source']=='Machow25'for v in table('Vugg-broth-checks.csv'))
    doc=pdf.PdfDocument('literature/naica07.pdf')
    printed=doc[8].get_textpage().get_text_range().split('temperatures')[1].split('Solid inclusions')[0]
    assert [r['printed'] for r in raw if r['study']=='Naica07' and r['field']=='Th_as_printed']==re.findall(r'\d+,\d+',printed)
    water=list(table('Vugg-Naica-water.csv'))
    page=' '.join(doc[10].get_textpage().get_text_range().split())
    assert len(water)==75 and sum(r['qualifier']=='upper limit' for r in water)==4
    for i in range(0,len(water),5):
        batch=water[i:i+5]
        assert ' '.join(r['printed'] for r in batch) in page
        assert ' '.join(r['depth_m_year'] for r in batch) in page
    doc=pdf.PdfDocument('literature/swiss85.pdf')
    for page,menu in [(153,'wide'),(154,'Au')]:
        words=' '.join(doc[page-1].get_textpage().get_text_range().split())
        subset=[r for r in raw if r['study']=='Gerstenegg' and menu in r['locator'] and r['type']!='thermal']
        for pos in {r['locator']for r in subset}:
            # Compare the whole nonblank ppm sequence. The wide halogens are in another table.
            block=[r for r in subset if r['locator']==pos]
            seq=' '.join(r['printed']for r in block if r['printed'] and r['field'] not in ('Cl','Br'))
            assert pos.split()[-1]+' '+seq in words,pos
            if menu=='wide':
                assert re.search(pos.split()[-1]+' '+block[-2]['printed']+r' \d+ '+block[-1]['printed']+' ',words)
    tables=et.fromstring(zipfile.ZipFile('literature/orege1.docx').read('word/document.xml')).findall('.//{*}tbl')
    pennines=list(table('Vugg-Pennines.csv'))
    assert len(pennines)==85
    for v in pennines:
        n,j=map(int,re.findall(r'\d+',v['locator']))
        tr=tables[n-1].findall('{*}tr')[j-1]
        actual=[''.join(c.itertext()).strip() for c in tr.findall('{*}tc')]
        expected=list(v.values())[3:6]+list(v.values())[8:-2]
        if n==1:del expected[8]
        assert actual==expected,(n,j,actual,expected)
    nent=[v for v in table('Vugg-association-study-links.csv') if v['record_id']=='Nenthead']
    assert len(nent)==5 and all(v['sample'].endswith(' · Nenthead · NY 787 436') for v in nent)
    assert math.dist(Transformer.from_crs(27700,4326,always_xy=True).transform(378750,543650),(-2.33196,54.78729))<.0001
    aus={r['site_id']:r for r in table('Vugg-Australia.csv')}
    assert len(aus)==483
    for i,tag in [(0,'operating'),(2,'care')]:
        for feature in json.loads(Path('ga-'+tag+'.json').read_bytes())['features']:
            a=feature['attributes']
            site=aus[f"GA-{i}-{a['objectid']}"]
            assert all(str(v)==site[k] for k,v in a.items()) and site['map_status']=='mapped'
    assert {r['id'] for r in table('Vugg-mines.csv') if r['source']=='GA'}==set(aus)
    print('Checked 41 scenarios, 858 settings, 103 paired ratios, 997 source fields, 80 Machów rows, 75 mine-water cells and 483 GA entries')

def check_grimsel():
    import pdfplumber
    samples=list(table('Vugg-Grimsel-elements.csv'))
    paths={v['population']:v for v in table('Vugg-Grimsel-path.csv')}
    assert len(paths)==10 and len(samples)==64
    assert Counter(v['qualifier'] for v in samples)=={'reported':46,'below detection':14,'calibration':4}
    # Independent of the XML parser. Match the mean and SD sequences in the printed edition.
    with pdfplumber.open('literature/grimsel/gnos25.pdf') as d:
        means=d.pages[12].extract_text()
        formation=d.pages[15].extract_text()
        for pop in ['O1','O2','O3','O4']:
            block=[v for v in samples if v['population']==pop]
            assert ' '.join(v['element']for v in block)=='Li B Na Al Cl K Ca Mn Fe As Rb Sr Ba Pb Th U'
            seq='Pop. '+pop+' average '+' '.join(v['printed_mean'] for v in block)+'\nstdev '+' '.join(v['printed_sd'] for v in block)
            assert seq in means
        for pop,row in paths.items():
            key=row['site']+' '+(pop[:3] if pop.startswith('Z3b') else pop)+' '
            assert any(line.startswith(key) and row['T5_C']+' '+row['P5_MPa'] in line for line in formation.splitlines())
    chemistry={(v['locator'],v['analyte']):v for v in table('Vugg-inclusion-chemistry.csv') if v['source']=='Oberaar25'}
    assert len(chemistry)==64
    for v in samples:
        r=chemistry[v['locator'],v['element']]
        assert [r[k] for k in ['reported_text','absolute_uncertainty_as_printed','qualifier','numeric_value']]==[v[k] for k in ['printed_mean','printed_sd','qualifier','numeric_value']]
    expected={('Z1','0','29','True')}
    assert {(k,v['first_step'],v['last_step'],v['event_in_both_ranges']) for k,v in paths.items() if v['first_step']}==expected
    assert paths['Z2b']['Th_C']=='' and paths['Z2b']['Th_printed_C']=='228 (230 / 234 L)'
    assert (paths['O3']['P2_MPa'],paths['O3']['P5_MPa'])==('279 ± 18','271 ± 18')
    assert [k for k,v in paths.items()if v['classification']=='primary']==['Z3a']
    original={(v['locator'],v['numerator']):v for v in table('Vugg-broth-ratios.csv') if v['study']=='Gerstenegg'}
    assert len(original)==35
    combinations=list(table('Vugg-Grimsel-ratios.csv'))
    assert len({(v['population'],v['numerator']) for v in combinations})==len(combinations)==52
    assert Counter(v['group']for v in combinations if v['ratio'])=={'core':12,'rim':12,'west':11,'Oberaar':6}
    for v in combinations:
        k=v['numerator']
        if v['study']=='Oberaar25':
            assert v['printed_Ca']==chemistry[v['locator'],'Ca']['reported_text']
            if k!='Mg':assert v['printed_a']==chemistry[v['locator'],k]['reported_text']
            assert bool(v['ratio'])==(k!='Mg' and v['population'] in ('O1','O3'))
        elif v['ratio']:
            assert original[v['locator'],k]['reported_ratio']==v['ratio']
            assert math.isclose(float(v['check_ratio']),float(v['check_a'])/float(v['check_Ca']))
            assert (float(v['check_ratio'])<float(v['model_ratio']))==(k=='Mg')
        else:assert (v['population'],k)==('C3','Mg')
        if v['ratio']:
            q=float(v['printed_a'].replace(',',''))/float(v['printed_Ca'].replace(',',''))
            assert q==float(v['ratio']) and (q<float(v['model_ratio']))==(k=='Mg')
            assert math.isclose(q*float(v['Ca_needed_fixed_a']),float(v['model_a']))
        else:assert v['held_reason'] and not v['Ca_needed_fixed_a']
    print('Grimsel · 10 populations, 64 element and SD pairs, 41 ratios, 11 held comparisons')
def check():
    check_grimsel()
    check_broths()
    meta=json.loads(Path('network-manifest.json').read_bytes())
    for base,pairs in [(Path('.'),meta['input_sha256']),(p,meta['output_sha256'])]:
        for k,v in pairs.items():assert hashlib.sha256((base/k).read_bytes()).hexdigest()==v,k
    assert hashlib.sha256(Path('network.gz').read_bytes()).hexdigest()==meta['network_sha256']
    net=json.loads(gzip.decompress(Path('network.gz').read_bytes()))
    stats=meta['stats']
    assert stats==net['stats']
    lookup={}
    masks=defaultdict(int);strict=defaultdict(int)
    seen=defaultdict(set)
    mine=outside=0
    # Read members in source order. Track individual rows with integer bitsets.
    i=-1;previous=None
    for v in table('Vugg-association-members.csv'):
        key=(v['source'],v['record_id'])
        if key!=previous:
            assert key not in lookup
            i+=1;flag=1<<i;lookup[key]=i;previous=key
            if v['in_mine_overlay']=='1':mine|=flag
            if v['country'] not in ('United States','Unspecified','Unknown',''):outside|=flag
        k=v['mineral']
        assert not masks[k]&flag
        masks[k]|=flag
        if not v['caution']:strict[k]|=flag
        if key[0]=='VIC':assert v['field']=='Associated' and 'MIN_ASS' in v['field_locator'] and v['in_mine_overlay']=='1'
        if key[0] in ('BC','NODD','Paper','TAS'):assert v['field_locator']
        if key[0]=='TAS':assert v['field']=='Gangue' and 'GANGUE' in v['field_locator']
        assert key[0]!='WA' and v['field'] and v['record_url']
    assert len(lookup)==stats['records']==len(net['records'])
    assert sum(bits.bit_count() for bits in masks.values())==stats['members']
    actual={(r['mineral_a'],r['mineral_b']):r for r in table('Vugg-associations.csv')}
    assert len(actual)==stats['pairs']
    for a,b in itertools.combinations(sorted(masks),2):
        ab=masks[a]&masks[b]
        if not ab:
            assert (a,b) not in actual
            continue
        r=actual[a,b]
        for col,mask in [('shared_records',ab),('union_records',masks[a]|masks[b]),('all_a',masks[a]),('all_b',masks[b]),
                         ('mine_records',ab&mine),('non_US_records',ab&outside),('without_broad_or_element_labels',strict[a]&strict[b])]:
            assert mask.bit_count()==int(r[col]),(a,b,col)
        assert abs(float(r['jaccard'])-ab.bit_count()/(masks[a]|masks[b]).bit_count())<=5.1e-9
    obs={(v['source'],v['locator']):v for v in table('Vugg-inclusions.csv')}
    check_vent_counts()
    assert sum(v['country']=='Germany' for v in obs.values())==1441
    sources={v['source']:v for v in table('Vugg-sources.csv')}
    assert 'Morrison et al. (2023)' in sources['MED']['title']
    assert '(2021)' in sources['BlackForest']['title']
    assert sources['Ianapera']['citation_url']=='https://doi.org/10.3749/canmin.1700017'
    for v in table('Vugg-association-study-links.csv'):
        pos=lookup[v['site_source'],v['record_id']]
        assert masks[v['host']] & (1<<pos)
        src=obs[v['study'],v['locator']]
        assert src['reporting_level']!='pooled hosts'
        assert all(src[k]==v[q]for k,q in [('vugg_id','host'),('sample','sample'),('source_url','study_url'),('country','country')])
        seen[(pos,v['host'],v['study'])].add(v['locator'])
    assert sum(map(len,seen.values()))==stats['study_links']
    for i,leads in net['leads'].items():
        pos=next(n for n,r in enumerate(net['records']) if r[0]==int(i))
        for k,src,num,_,allowed in leads:
            assert len(seen[pos,k,src])==num and seen[pos,k,src]==set(allowed)
    assert net['checks']==list(table('Vugg-broth-checks.csv'))
    claims={v['claim']:v for v in table('Vugg-paragenesis.csv')}
    check_pdf_pages(claims)
    q4=claims['Paper/Bytiz-19/05']
    assert (q4['generation_b'],q4['order'],q4['evidence'])==('Q-4','unordered','Shared stage')
    assert all(c['order']=='unordered' for c in claims.values() if c['evidence'] in ('Enclosed grain','Conflicting descriptions','Shared stage'))
    assert all(claims['Paper/Bytiz-19/'+n]['locator'].startswith('§5.1 ¶2') for n in ('02','03'))
    assert claims['MED/68257/05']['locator'].startswith('ETH manuscript p. 23')
    growth=stats['growth']
    assert len(claims)==growth['claims']==sum(map(len,net['growth'].values()))
    assert len(net['growth'])==growth['sites']
    assert len({tuple(sorted((v['mineral_a'],v['mineral_b']))) for v in claims.values()})==growth['pairs']
    expected=set()
    staged=Counter()
    chemistry=list(table('Vugg-growth-chemistry.csv'))
    assert len(chemistry)==len({(v['study'],v['locator']) for v in chemistry})==growth['study_rows']
    for v in chemistry:
        src=obs[v['study'],v['locator']]
        assert (src['vugg_id'],src['sample'],src['classification'])==(v['host'],v['sample'],v['classification'])
        stage=v['host_stage']
        if stage!='unresolved':staged[src['classification']]+=1
        for claim in v['claims'].split(' | '):
            link=claims[claim]
            assert (link['site_source'],link['record_id'],link['linked_study'])==(v['site_source'],v['record_id'],v['study'])
            if stage!='unresolved':
                assert stage==link['generation_a' if v['host']==link['mineral_a'] else 'generation_b']
            expected.add((claim,v['host'],v['locator'],v['classification'],'' if stage=='unresolved' else stage))
    assert sum(staged.values())==growth['staged']
    assert staged=={'primary':65,'pseudosecondary':79,'secondary':17,'mixed':7,'unclassified':58,'bulk analysis':17,'primary or pseudosecondary':2}
    # Verify the public cell crosswalk against the complete chemical archive and claim graph.
    ledger=list(table('Vugg-fluid-audit.csv'))
    assert len(ledger)==1414
    check_new_cells(ledger)
    check_host_pass(obs,chemistry,ledger)
    new=[v for v in ledger if v['study'] not in ('min11020144','min10010037','min12040410','min16010099','min14121224')]
    assert len(new)==565 and sum(bool(v['numeric_value']) for v in new)==451
    assert len({(v['study'],v['locator']) for v in new})==74
    linked={(v['study'],v['locator']):v for v in chemistry}
    checks={(v['source'],v['locator']) for v in table('Vugg-broth-checks.csv')}
    raw={(v['source'],v['locator'],v['analyte']):v for v in table('Vugg-inclusion-chemistry.csv')}
    for v in ledger:
        key=(v['study'],v['locator'])
        c=raw[(*key,v['analyte'])]
        assert v['printed']==c['reported_text'] and v['host']==c['vugg_id']
        assert all(v[k]==c[k] for k in ('method','sample','qualifier','numeric_value','unit','evidence_type'))
        assert v['xml_sha256']==meta['input_sha256']['literature/'+key[0]+'.xml']
        if key in linked:assert v['claims']==linked[key]['claims']
        else:assert (key[0]=='min14121224' or v['sample'].startswith('KNM-3')) and not v['claims']
        if v['evidence_type']=='diluted leachate' or key[0]=='min9100572':assert key not in checks
        if v['qualifier']!='reported':assert not v['numeric_value']
    assert raw['min12060712','Table 4 · column 4','Na']['numeric_value']=='12.91'
    assert raw['min13010011','Table 2 · tr 36','N2']['qualifier']=='gas total conflict'
    assert raw['min9100572','Table 5 · tr 3 and 10','Mo']['qualifier']=='text conflict'
    assert linked['min14010086','Table 6 · column 4']['host_stage']=='Hydrothermal vein'
    assert linked['min14010086','Table 6 · column 3']['host_stage']=='Greisen'
    assert 'Paper/Ulug-Sair/08' not in linked['min12060712','Table 4 · column 4']['claims']
    # A commodity field does not make a facility a mineral association.
    facilities=list(table('Vugg-facilities.csv'))
    codes={v['site_id']for v in facilities if v['map_status']=='mapped'}
    held={v['site_id'] for v in facilities if v['map_status']!='mapped'}
    assert len(facilities)==3519 and len(codes)==3214 and {'LAC-288','NEU-258','ASI-968','ASI-979','ASI-980','ASI-981','ASI-982','ASI-995'}<=held and len(held)==12 and not codes&held
    assert len({(v['site_id'],v['row'])for v in facilities})==len(facilities)
    assert {v['id']for v in table('Vugg-mine-review.csv')}>=held
    assert {v['id']for v in table('Vugg-mines.csv')if v['source'] in ('AFR','NEU','ASI','EUR','MEA','LAC')}==codes
    assert not any(k in codes for _,k in lookup)
    assert {v['commodity']for v in facilities if v['site_id']=='AFR-COD004'}=={'Cobalt','Copper'}
    positions={r[0]:j for j,r in enumerate(net['records'])}
    for key,events in net['growth'].items():
        for e in events:
            c=claims[e['id']]
            pos=lookup[c['site_source'],c['record_id']]
            assert pos==positions[int(key)]
            assert (e['a'],e['b'],e['kind'],e['order'])==(c['mineral_a'],c['mineral_b'],c['evidence'],c['order'])
            assert masks[e['a']] & masks[e['b']] & (1<<pos)
            assert c['input_sha256']==meta['input_sha256'][c['input']] and len(c['passage_sha256'])==64 and c['locator']
            assert (e['early'],e['late'],e['pin'])==(c['generation_a'],c['generation_b'],c['locator'])
            assert c['citation']==e['url'] and e['url'].startswith('http')
            for host,loc,classification,stage in e.get('chemistry',[]):
                assert host in [e['a'],e['b']] and loc in seen[pos,host,e['study']]
                expected.remove((e['id'],host,loc,classification,stage))
    assert not expected
    extra=Path('supplement.gz').read_bytes()
    assert hashlib.sha256(extra).hexdigest()==meta['supplement_sha256']
    app=json.loads(gzip.decompress(extra))
    resolved=list(table('Vugg-growth-review.csv'))
    assert len(resolved)==8 and all(v['record_id']=='ZKN002' and v['status'].startswith('resolved') for v in resolved)
    assert Counter(v['vein_type'] for v in resolved)=={'a':3,'b':3,'c':2}
    assert sum(int(v['analyses']) for v in resolved)==65
    for v in resolved:
        a=app['pulang'][v['locator']]
        assert a['sample']==v['sample'] and a['vein']==v['vein_type']
        assert a['parent']=={'a':'N002-06','b':'N002-18','c':'N002-15'}[a['vein']]
        assert a['th']==obs['min14020176',v['locator']]['Th_reported_C']
        ch,=[c for c in chemistry if c['study']=='min14020176' and c['locator']==v['locator']]
        assert ch['host_stage']=='unresolved' and ch['vein_type']==a['vein']
        for claim in ch['claims'].split(' | '):
            assert claims[claim]['generation_a']=='Vein '+a['vein'] and claims[claim]['order']=='unordered'
    assert not any(v['record_id']=='142692' for v in claims.values())
    assert seen[lookup['Paper','ZKN002'],'quartz','min14020176']==set(app['pulang'])
    assert len({(v[4],v[5]) for v in app['family']})==len(app['family'])==8151
    assert sum(v[3]=='Antarctica' for v in app['family'])==18
    assert sum(v[5]=='Erebus'for v in app['papers'])==1
    assert sum(v['country']=='Antarctica' and v['mineral']=='fluorite' for v in table('Vugg-association-members.csv'))==2
    south=[v for v in table('Vugg-mines.csv') if float(v['latitude'])<-60]
    assert {v['id'] for v in south}=={f'AQP-{i}' for i in range(1,12)}
    assert all(v['source']=='AQP' and not v['primary_commodity'] and not v['secondary_or_facility_products'] for v in south)
    entries=list(table('Vugg-Peru-production.csv'))
    assert len(entries)==len({(v['site_id'],v['source_line'])for v in entries})==146
    assert len({v['site_id'] for v in entries})==68
    original={r['attributes']['COD_UNICO']:r['attributes']['PRODUCCION'] for r in json.loads(Path('peru-1.json').read_bytes())['features']}
    for v in entries:
        assert v['printed_record']==original[v['site_id'][3:]].splitlines()[int(v['source_line'])-1]
    assert not any(k in ('PE','ON','QLD') for k,_ in lookup)
    print('Checked growth observations',growth['claims'],'with host stages',staged,'and Peru entries',len(entries))
    bc=list(table('Vugg-BC-production.csv'))
    assert len(bc)==len({(r['table'],r['row_id'],r['measure'])for r in bc})==42991
    assert all((r['measure']=='Recovered')==(r['unit'] in ('kg','g')) for r in bc)
    print('Verified',len(actual),'pairs,',stats['study_links'],'study references and',len(bc),'BC fields')
    return meta
if __name__=='__main__':check()

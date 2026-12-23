"""Grimsel clefts. Preserve site, population, table, analytical basis and model revision."""
import json, re, xml.etree.ElementTree as et
from pathlib import Path

doi='https://doi.org/10.1186/s00015-025-00484-9'
xml='https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12162807/fullTextXML'
pdf='https://d-nb.info/137407666X/34'
geo='https://www.research-collection.ethz.ch/server/api/core/bitstreams/390fdf7a-28cd-479c-b564-092b7943e8d9/content'
supp='https://onlinelibrary.wiley.com/action/downloadSupplement?doi=10.1111%2Fgfl.12194&file=gfl12194-sup-0001-SupInfo.xls'
files=['literature/grimsel/gnos25.xml','literature/grimsel/gnos25.pdf']
def tables():
    root=et.parse(files[0]).getroot()
    assert root.findtext('.//article-id[@pub-id-type="doi"]')==doi.split('org/')[1]
    def tx(c):return ' '.join(''.join(c.itertext()).split())
    def table(i):
        t=root.find(f'.//table-wrap[@id="Tab{i}"]')
        return [[tx(c) for c in r] for r in t.iter('tr')]
    t2,t3,t5=table(2),table(3),table(5)
    assert t2[0][18]=='NaCl wt% (1)' and t5[0][5]=='Formation pressure(MPa)'
    chem={}
    for avg,sd in zip(t3[2::2],t3[3::2],strict=True):
        assert avg[1]=='average' and sd[1]=='stdev' and len(avg)==18
        chem[avg[0].split()[-1]]={re.sub('[^A-Za-z]','',k):(m,s) for k,m,s in zip(t3[0][2:],avg[2:],sd[2:],strict=True)}
    assert set(chem)=={'O1','O2','O3','O4'}
    formation={r[1]:r for r in t5[1:]}
    assert len(formation)==len(t2)-1==10
    for v in t2[1:]:
        site,pop,it,n=v[:4]
        r=formation[pop]
        assert r[0]==site and (site=='Oberaar')==(pop in chem)
        # XML line breaks between central values and ranges disappear on flattening.
        th=re.fullmatch(r'(\d{3}) *(\d{3}) / (\d{3}) L',v[9])
        avg,a,b=map(int,th.groups())
        hold=not min(a,b)<=avg<=max(a,b)
        assert hold==(pop=='Z2b')
        sal=v[18][:4] if pop in chem else ''
        if sal:assert re.fullmatch(r'\d\.\d\d',sal)
        note={'O1':'Table 2 says psII. The prose describes secondary trails. Classification withheld.',
              'O3':'Pressure differs between Tables 2 and 5. Retain both.',
              'O4':'Pressure uncertainty differs between Tables 2 and 5.',
              'Z2b':'Printed central Th outside printed range. Scalar withheld.'}.get(pop,'')
        kind='unclassified' if pop=='O1' else {'I':'primary','psII':'pseudosecondary','II':'secondary'}[it]
        code='Oberaar25' if pop in chem else 'Zingg25'
        yield dict(code=code,pop=pop,site=site,locator=('Tables 2, 3, 5' if pop in chem else 'Tables 2, 5')+' · '+pop,
            it=it,kind=kind,n=n,th='' if hold else avg,thText=f'{avg} ({a} / {b} L)',ice=v[7],clathrate=v[8],
            H2O=v[10],NaCl=v[11],CO2=v[12],T2=v[13],P2=v[14],salt=sal,
            saltRange=v[18][4:].strip() if sal else '',saltLA=v[19] if sal else '',
            minerals=r[3],T=r[4],P=r[5],age=r[6],event=r[7],note=note),chem.get(pop,{})

def collect():
    from followup import record,reading
    import international as m
    for code,site in [('Zingg25','Zinggenstock · ZINGG 2'),('Oberaar25','Oberaar · GRIM 3 + 4')]:
        m.study(code,site,'Switzerland','Gnos et al. (2025) · Grimsel · '+site,doi,
            'Fig. 1 and Tables 2, 3 (Oberaar only), 5 · pp. 12, 13, 16 · '+pdf,files,xml)
    m.study('Gerstenegg16','Gerstenegg · Grimsel','Switzerland','Rauchenstein-Martinek et al. (2016) · Geofluids',
        'https://doi.org/10.1111/gfl.12194','Tables 1, 4 · pp. 880, 890–891. Entrapment p. 895. Check on thesis values only.',
        ['literature/grimsel/gfl16.pdf'],geo)
    for d,chem in tables():
        note=d['note']+' Table 2 n counts thermometry. '
        note+=('Table 3 population means ± SD. NaCl equivalent used for quantification. Na held out.' if chem else
               'No elemental Table 3 results here. Much of Table 2 comes from Mullis (1996).')
        obs=(f"Table 2 · Th {d['thText']} °C · H₂O / NaCl / CO₂ in mol% {d['H2O']} / {d['NaCl']} / {d['CO2']}. "
             f"Table 5 · formation {d['T']} °C, {d['P']} MPa · {d['event'] or 'event unspecified'}.")
        row=record('quartz',d['code'],d['locator'],d['pop']+' · n='+d['n'],obs,
            'Microthermometry + LA-ICP-MS' if chem else 'Microthermometry',level='population summary',
            kind=d['kind'],th=d['th'],th_text=d['thText'],sal=d['salt'],
            salt_text=d['salt']+' ('+d['saltRange']+')' if chem else '',
            basis='Table 2 IT · '+d['it'],flag=note.strip())
        for key,(raw,sd) in chem.items():
            assert (raw=='b.d')==(sd=='b.d')
            reading(row,key,raw,'µg/g','elemental analysis','LA-ICP-MS',
                    qual='below detection' if raw=='b.d' else 'calibration' if key=='Na' else '',
                    value=None if raw=='b.d' else float(raw.replace(',','')),error=sd,detail='Table 3 · '+d['pop']+' · average and stdev.')

def published():
    """Recover both facing pages by baseline. C3 lacks Mg, so never split on whitespace."""
    import pdfplumber
    with pdfplumber.open('literature/grimsel/gfl16.pdf') as doc:
        left,right=[doc.pages[n].extract_words() for n in [13,14]]
        start,=[w['top'] for w in left if w['text']=='Gerstenegg']
        stop,=[w['top'] for w in left if w['text']=='Tiefengletscher']
        for w in left:
            if w['x1']>80 or not start<w['top']<stop:continue
            def cell(page,x):
                found=[v['text'] for v in page if abs(v['top']-w['top'])<2 and abs(v['x1']-x)<(8 if x==305 else 3)]
                if not found:return ''
                token,=found
                return token
            yield w['text'],dict(type=cell(left,97),n=cell(left,127),K=cell(left,218),Mg=cell(left,305),
                                 Ca=cell(left,336),Sr=cell(left,362),Cl=cell(right,355))

def build(catalog,registry,rows,write):
    source=json.loads(Path('scenario-source.json').read_bytes())
    recipe=source['scenarios']['grimsel_alpine_cleft']
    rev=source['rev']
    assert recipe['initial']==catalog['scenarios']['grimsel_alpine_cleft']['initial']
    base='https://github.com/Syntaxswine/Vugg-Simulator/blob/'+rev+'/'
    scenario=base+'data/scenarios.json5#L3121-L3220'
    trend=base+'js/85j-movements.ts#L966-L970'
    model=recipe['initial']['fluid']
    assert (model['salinity'],model['Ca'])==(2,200) and '~1-3 wt%' in recipe['description']
    moves={m['field']:m for m in recipe['movements']}
    def setpoint(key,j):
        m=moves[key]
        op,=m['ops']
        assert op['kind']=='trend' and op['ease'] and (m['startStep'],m['endStep'])==(0,200)
        u=j/200
        return m['base']+op['amp']*u*u*(3-2*u)
    path=[[setpoint('temperature',j),100*setpoint('pressure',j)] for j in range(200)]
    events={e['step']:e['name'] for e in recipe['events']}
    named={event:j for event in ('D1','D2','D3') for j,name in events.items() if '('+event+')' in name}
    assert named==dict(D1=15,D2=65,D3=135)
    ge16=dict(published())
    assert list(ge16)==[k+str(i) for k in 'ABC' for i in range(1,4)]
    data=[];comparison=[];trace=[];elements=[]
    def pair(code,loc,pop,vals,sd,group,unit,check=None):
        doc=registry[code]
        result=dict(code=code,pop=pop,loc=loc,group=group,unit=unit,values=vals,sd=sd,check=check)
        comparison.append(result)
        for k in ('K','Mg','Cl','Sr'):
            a,b=vals.get(k,''),vals['Ca']
            reason=('Ca below detection' if b=='b.d' else 'No Mg column' if k not in vals else 'Blank cell' if not a else '')
            q=float(a.replace(',',''))/float(b.replace(',','')) if not reason else None
            target=model[k]/model['Ca']
            if check:
                # Require agreement across all five fields, preserving the blank cell.
                for col in [k,'Ca']:
                    x,y=vals[col],check[col]
                    assert (not x and not y) or (x and y and abs(float(x)/float(y)-1)<.02),(pop,col,x,y)
            rep=float(check[k])/float(check['Ca']) if q and check else None
            if rep:assert (q<target)==(rep<target)
            trace.append([code,pop,group,loc,k,a,sd.get(k,''),b,sd.get('Ca',''),unit,reason,q,model[k],model['Ca'],target,
                          q/target if q else '',model[k]/q if q else '',doc['url'],doc['files'][0]['sha256'],rev,scenario,
                          *[(check or {}).get(f,'') for f in ['type','n',k,'Ca']],rep,
                          'Table 4 pp. 890–891 · '+pop if check else '',registry['Gerstenegg16']['url'] if check else '',
                          registry['Gerstenegg16']['files'][0]['sha256'] if check else ''])
    wide={}
    for r in rows('Vugg-anchor-chemistry.csv'):
        if r['study']=='Gerstenegg' and 'wide' in r['locator']:
            wide.setdefault(r['locator'],{})[r['field']]=r['printed']
    assert len(wide)==9
    for loc,cells in wide.items():
        pop=loc.split()[-1]
        pair('Gerstenegg',loc,pop,{k:cells[k] for k in ['Ca','K','Cl','Mg','Sr']},{},
             {'A':'core','B':'rim','C':'west'}[pop[0]],'ppm',ge16[pop])
    for d,chem in tables():
        if chem:
            for key,(raw,sd) in chem.items():
                flag='below detection' if raw=='b.d' else 'calibration' if key=='Na' else 'reported'
                elements.append([d['code'],d['locator'],d['pop'],'quartz',d['kind'],'Table 3 p. 13 · Pop. '+d['pop'],key,'µg/g',raw,sd,
                                 flag,float(raw.replace(',','')) if flag=='reported' else '',doi,xml,pdf])
            vals={k:raw for k,(raw,sd) in chem.items() if k in ['Ca','K','Cl','Sr']}
            pair(d['code'],d['locator'],d['pop'],vals,{k:chem[k][1] for k in vals},'Oberaar','µg/g')
        t,dt=map(int,d['T'].split(' ± '))
        p,dp=map(int,d['P'].split(' ± '))
        windows=[j for j,(temp,pressure) in enumerate(path) if abs(t-temp)<=dt and abs(p-pressure)<=dp]
        step=named.get(d['event'])
        d.update(start=windows[0] if windows else '',stop=windows[-1] if windows else '',
                 step=step if step is not None else '',eventT=path[step][0] if step is not None else '',
                 eventP=path[step][1] if step is not None else '',inside=step in windows if step is not None else '')
        data.append(d)
    assert len(trace)==52 and sum(bool(v[11]) for v in trace)==41
    header='study population group locator numerator printed_a sd_a printed_Ca sd_Ca unit held_reason ratio model_a model_Ca model_ratio observed_over_model Ca_needed_fixed_a citation sha256 revision scenario check_type check_n check_a check_Ca check_ratio check_locator check_citation check_sha256'
    write('Vugg-Grimsel-ratios.csv',header,trace)
    info=registry['Zingg25']['files']
    assert len(elements)==64
    write('Vugg-Grimsel-elements.csv','study locator population host classification table_row element unit printed_mean printed_sd qualifier numeric_value citation xml pdf xml_sha256 pdf_sha256',
          [d+[info[0]['sha256'],info[1]['sha256']] for d in elements])
    header='study population site locator IT classification n_thermal Th_C Th_printed_C Tm_ice_C Td_clathrate_C water_mol_pct NaCl_mol_pct CO2_mol_pct T2_C P2_MPa salt_wt_pct salt_range salt_LA assemblage T5_C P5_MPa age_Ma event caution first_step last_step event_step model_T_C model_P_MPa event_in_both_ranges'
    assert len(header.split())==len(data[0])
    write('Vugg-Grimsel-path.csv',header+' citation xml_sha256 pdf_sha256 revision scenario trend',
          [list(d.values())+[doi,info[0]['sha256'],info[1]['sha256'],rev,scenario,trend] for d in data])
    return dict(populations=data,ratios=comparison,path=path,events=events,pdf=pdf,scenario=scenario,trend=trend,supp=supp)

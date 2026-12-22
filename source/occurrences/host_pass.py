"""Open-host follow-up. Keep mineral-mixture measurements outside single-mineral chemistry."""
from pathlib import Path
import csv,json,hashlib
from scan import tables,text,base
from followup import register,record,reading
from fluid_tables import table
import international as m
import taymet

ir='https://cms.eas.ualberta.ca/pacrofi/wp-content/uploads/sites/29/2024/06/Pacrofi_Vol16_1983c.pdf'
usgs='https://doi.org/10.5066/F7ST7N2F'
corr='min11020144'
nf='literature/tonopah.json'

def noble(write):
    meta=json.loads(Path(nf).read_bytes())
    files=[base/f['name'] for f in meta['files'][:2]]
    for f,p in zip(meta['files'],files):
        assert p.stat().st_size==f['size'] and hashlib.md5(p.read_bytes()).hexdigest()==f['checksum']['value']
    def read(p):
        with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
    rows,defs=map(read,files)
    fields=list(rows[0])
    assert [d['Field Name'] for d in defs]==fields and len(rows)==31
    single=dict(en='enargite',py='pyrite',qtz='quartz',alunite='alunite')
    single['k-spar']='feldspar'
    targets=dict(bi='bismuthinite',mc='marcasite',cc='chalcocite')
    units=['vol. fraction × 10⁶','R/RA','vol. fraction × 10⁶','ratio','ratio','vol. fraction × 10⁸','ratio','ratio']
    history=[];pointers=[]
    for i,r in enumerate(rows,2):
        where=r['Deposit'];key='MH-'+where
        loc='NobleGasData_3.csv · line '+str(i)
        sample=r['SampleID'];spec=r['MinSpec']
        method={'bake':'Thermal decrepitation','crush':'Mechanical decrepitation'}[r['Extraction']]
        if key not in m.sources:
            m.study(key,where,'United States','Manning & Hofstra (2017) · Fluid inclusion noble gas data · USGS',
                usgs,'ManningAndHofstra_NobleGasData_3.csv · line including header · SampleID and MinSpec',
                [nf,*files],meta['files'][0]['url'])
        detail=f"{r['SampTyp']} · MinSpec {spec} · {r['Weight_g']} g · extracted gas including water {r['TotGas_cc']} cm³ STP"
        host=single.get(spec)
        links=[targets[t] for t in spec.split('-') if t in targets]
        assert len(links)<=1
        if host:
            obs=record(host,key,loc,sample,detail,method,kind='bulk analysis',level='bulk sample',
                flag='Single listed mineral. Bulk gas, trapping time unresolved. Volumes retain the source multipliers.')
        if links:
            pointers.append(sample)
            record(links[0],key,loc,sample,detail,method,kind='bulk analysis',level='pooled hosts',
                flag='Mixed fraction. No individual host assignment. Compare SampleID in Vugg-noble-gases.csv.')
        for j,unit in enumerate(units):
            a,u=fields[8+2*j:10+2*j]
            x,y=r[a],r[u]
            qual={'-1':'below detection','-3':'uncertainty exceeds result'}.get(x,'')
            assert bool(qual)==(y=='-2') and (qual or (float(x)>=0 and float(y)>=0))
            if host:reading(obs,a,x,unit,'bulk gas',qual=qual,error='' if qual else y)
            history.append([key,loc,sample,r['SampTyp'],spec,r['Extraction'],r['Weight_g'],r['TotGas_cc'],
                            host or '',links[0] if links else '',a,x,qual or 'reported','' if qual else x,
                            unit,u,y,'' if qual else y,usgs])
    assert pointers==['GF87-22','GF92D','M2280','CL-480']
    write('Vugg-noble-gases.csv','study locator SampleID SampTyp MinSpec Extraction Weight_g TotGas_cc_STP single_host mixed_lead_only field raw qualifier numeric unit uncertainty_field uncertainty_raw uncertainty_numeric citation'.split(),history)

def corrida(write):
    register(corr,'Corrida, Chukotka','Russia','Table 6 pp. 10–11 · Figures 5b and 6 · §4.2 and §5 ¶2',[base/'corrida.pdf'])
    t=table(corr,6)
    assert len(t)==17 and sum(int(v[1]) for v in t[2:])==58
    flag='Table groups sum to 58 measurements. §4.2 reports 55 inclusions. No reconciliation or per-inclusion expansion.'
    source=m.sources[corr]
    rows=[]
    for i,v in enumerate(t[2:],3):
        name,n,th,te,tm,ff,sal,d,p=v
        sample,stage=name.split('Quartz ')
        assert stage=='Type '+str(1 if i<=10 else 2 if i<=14 else 3)
        loc=f'Table 6 · tr {i}'
        record('quartz',corr,loc,sample+' · '+stage,
               f'n={n} · eutectic {te or "blank"} °C · ice melt {tm} °C · fill {ff}% · calculated density {d} g/cm³ and pressure {p} bar',
               'Microthermometry',kind='unclassified',level='table group',th=th,sal=sal,flag=flag,
               basis='Authors report primary and primary-secondary inclusions collectively. No row-level timing.')
        rows.append([corr,loc,*v,flag,source['url'],source['files'][0]['sha256']])
    write('Vugg-Corrida.csv','study locator printed_sample_and_type n Th_C Teut_C Tice_C fill_pct NaCl_eq_wt_pct density_g_cm3 pressure_bar caveat citation xml_sha256'.split(),rows)
    root=tables(corr)[0]
    caption=text(root.findall('.//fig')[4].find('caption'))
    assert '16С_2fi' in caption and '0.92/0.07/0.01' in caption
    row=record('quartz',corr,'Fig. 5b caption · p. 11','16С_2fi · Type 1',
        'Raman gas ratio CO₂/N₂/CH₄. Caption gives CO₂ density ≤0.05 g/cm³.',
        'Raman',level='individual',flag='Fig. 6 plots an additional HS slot. Only the three caption ratios are used. No individual Table 6 match.',
        basis='§5 ¶2 restricts these gases to Type 1. Individual trapping class unspecified.')
    for key,x in zip(['CO2','N2','CH4'],['0.92','0.07','0.01']):
        reading(row,key,x,'ratio','gas phase')

def collect(write):
    taymet.collect(write)
    noble(write)
    corrida(write)
    m.study('IR83','Locality unreported','Unspecified','Plumlee, Hackbarth & Campbell (1983) · Applications of infra-red microscopy to ore deposit research',
            ir+'#page=61','GSA Abstracts with Programs 15 p. 662 via Fluid Inclusion Research 16 · PDF p. 61',
            [base/'tennantite83.pdf'],ir)
    record('tennantite','IR83','PDF p. 61 · Plumlee et al. abstract','Tennantite',
           'The authors report measuring inclusion homogenization in tennantite and tetrahedrite.',
           'Infrared microscopy',level='summary',flag='No temperatures, site, timing or chemistry in the abstract.')

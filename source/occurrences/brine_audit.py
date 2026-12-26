"""Separate halite LA-ICP-MS, reference fluids and sound-speed inversions."""
import csv, json, hashlib, re
from pathlib import Path

ROOT=Path('../..')
FILES={
    "west30/elmeta.xml": "https://api.elsevier.com/content/article/PII:S0009254120303016?httpAccept=text/xml",
    "west30/chemref.json": "https://api.crossref.org/works/10.1016/j.chemgeo.2020.119762",
    "west30/deadreg.html": "https://doi.pangaea.de/10.1594/PANGAEA.969418",
    "west30/deadtab.tab": "https://doi.pangaea.de/10.1594/PANGAEA.969418?format=textfile"
}
DOI="https://doi.org/10.1016/j.chemgeo.2020.119762"
PDF="https://www.researchgate.net/profile/Mebrahtu-Weldeghebriel/publication/342421959_Combined_LA-ICP-MS_and_cryo-SEM-EDS_An_improved_technique_for_quantitative_analysis_of_major_minor_and_trace_elements_in_fluid_inclusions_in_halite/links/62e7fc7f9d410c5ff37b1885/Combined-LA-ICP-MS-and-cryo-SEM-EDS-An-improved-technique-for-quantitative-analysis-of-major-minor-and-trace-elements-in-fluid-inclusions-in-halite.pdf"
CORE="https://doi.org/10.1594/PANGAEA.969418"
PAPER="https://doi.org/10.1016/j.quascirev.2023.107964"
DATA=Path("west30/deadtab.tab")
GROUPS=[
 ('DS-MS','Dead Sea · Mishmar Wadi','Modern · 40 m water depth',12,2250,'ICP-OES · same-site brine, 3 replicates',
  'A submerged block accumulated halite over 42 days. Two crystals contain rectangular and tabular inclusions on growth zones. The team selected single-phase inclusions and excluded the rare ones with trapped aragonite or gypsum.','§2, Fig. 1A–C'),
 ('ZBZ-69','Slovakia · EP-2','Badenian · 191.8–195.5 m',12,860,'cryo-SEM-EDS · 5 inclusions',
  'In one chevron crystal, successive bands alternate between abundant and sparse inclusions. Interbedded sediment and anhydrite provide formation context. The table does not assign analyses to individual bands.','§2, Fig. 1E'),
 ('WJ-3','Poland · Wojnicz','Badenian · 1,154.5 m',8,740,'cryo-SEM-EDS · 9 inclusions',
  'Two halite crystals contain primary growth zones with cubic negative crystals. Some inclusions trapped elongate anhydrite. Which analysed cavities contain it is unresolved.','§2, Fig. 1D'),
 ('DN-6','Ukraine · Dnipro–Donets','Early Permian · Slovyans’k group',23,1540,'cryo-SEM-EDS · 4 inclusions',
  'One chevron crystal records inclusions along growth zones. The surrounding sequence includes interbedded anhydrite, carbonates and clay. No individual layer or mine has been assigned.','§2, Fig. 1F')]
BAND='stage depth_m age_ka_BP velocity_m_s density_g_cm3 Na_mmol_L Mg_mmol_L relative_volume halite_calc_m sigma_minus_m sigma_plus_m halite_observed_m'.split()

def write(name,rows):
    with (ROOT/f'Vugg-Halite-{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def export():
    with (ROOT/'Vugg-Halite-laser.csv').open(encoding='utf-8-sig') as f:
        tab=csv.reader(f)
        header=next(tab)
        rows=list(tab)
    fields=header[5:]
    groups=[dict(zip('key site period reported Mg calibration growth locator'.split(),z),source=DOI) for z in GROUPS]
    cells=[]
    for j,r in enumerate(rows,1):
        sample,num=r[:2]
        group=next(g for g in groups if g['key']==sample)
        assert r[5]==str(group['Mg']) and len(r)==17
        page=41 if sample in ('DS-MS','ZBZ-69') else 42
        for field,raw in zip(fields,r[5:]):
            assert re.fullmatch(r'<?\d+(?:\.\d+)?',raw)
            var,unit=field.rsplit('_',1)
            status='Mg standard' if var=='ref_Mg' else 'upper limit' if raw.startswith('<') else 'sulfur as sulfate' if var=='SO4' else 'laser result'
            cells.append(dict(transcript=j,sample=sample,inclusion=num,field=var,value=raw,
                              unit=unit+'/kg H2O',role=status,doi=DOI,
                              locator='Table 3 · '+sample+'_'+num+' · '+var.removeprefix('ref_'),
                              page=PDF+'#page='+str(page)))
    data=DATA.read_text('utf8').split('*/',1)[1].strip().splitlines()
    assert data[0].split('\t')[3]=='SV [m/s]'
    values=[s.split('\t') for s in data[1:]]
    assert all(len(v)==len(BAND) for v in values)
    # Row order is identity. Some complete rows repeat and lack independent IDs.
    lake=[dict(row=j,**dict(zip(BAND,v)),source=CORE) for j,v in enumerate(values,1)]
    write('cells',cells)
    write('growth',groups)
    write('core',lake)
    write('inputs',[dict(file=f,source=u,sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest(),
                        bytes=Path(f).stat().st_size) for f,u in FILES.items()])
    result=dict(groups=groups,columns=fields,laser=rows,core=values,paper=PAPER,doi=DOI,pdf=PDF,pangaea=CORE,
                ICP={'K':180,'Ca':520,'Li':3.2,'B':5.3,'Sr':4.4,'Ba':32})
    (ROOT/'Vugg-Halite-study.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
    print(len(rows),len(cells),len(lake))

if __name__=='__main__':
    export()

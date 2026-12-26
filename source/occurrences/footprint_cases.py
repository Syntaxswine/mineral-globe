"""Deposit evidence, ordered events and surface water. No fluid transfer by proximity."""
from pathlib import Path
import hashlib

from pyproj import Transformer
from inventory_inputs import INPUTS

def pin():
    # WGS84 and metres as reported. Zone and hemisphere follow from 160°10'E, 9°30'S.
    return tuple(round(v,7) for v in Transformer.from_crs(32757,4326,always_xy=True).transform(624400,8942000))

def register(put):
    put('SB-1','SB',*pin(),'Solomon Islands','Guadalcanal','Gold Ridge Mine · plant reference',
        'Assumed active · USGS 2024 yearbook','Gold','Silver','Plant reference for mine complex',
        INPUTS['allied11.pdf']+'#page=490','Gold, Silver',file='allied11.pdf',sb=dict(facility='SLB0002'),
        locator='Allied Gold prospectus (2011), Golder report p. 488, PDF 490 · plant WGS84 UTM 624400 E, 8942000 N · zone 57S inferred',
        position='Plant site only. The report describes four deposits. No surveyed pit location or present activity inferred.')

def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def context():
    rows=[]
    def add(site,file,page,locator,theme,entry,limit):
        rows.append(dict(site=site,theme=theme,observation=entry,qualification=limit,file=file,
            pdf_page=page,locator=locator,url=INPUTS[file]+('#page='+str(page) if page else ''),sha256=digest(file)))
    a='allied11.pdf'
    add('SB-1',a,490,'Golder • property description • p. 488','Plant reference',
        'Plant 624400 E, 8942000 N in WGS84 UTM. Zone 57S inferred from the property near 160°10′E, 9°30′S.',
        'Use the plant as the complex reference. The coarser property centre is a separate point.')
    add('SB-1',a,495,'Gold Ridge • p. 493','Mining history',
        'Mining began in August 1998. About 210,000 oz of gold were produced in 22 months before shutdown in June 2000.',
        'USGS SLB0002 lists gold and silver concentrates for the named Guadalcanal operation. This does not confirm silver recovery. The two nearby Turarana placer IDs stay separate.')
    add('SB-1',a,589,'Gold Ridge • p. 587','Restart',
        'A new first gold pour is reported for 8 March 2011.','The 2024 yearbook status is qualified as assumed active.')
    for late in ['carbonate with base-metal sulfides and gold','epithermal quartz with gold and arsenic']:
        add('SB-1',a,499,'§9 • paragraph 1 • p. 497','Overprint',
            'Early quartz, pyrite and gold are overprinted by '+late+'.',
            'Relative to the early assemblage. The passage does not order the two overprints or identify an arsenic mineral for this event.')
    add('TW-17386',a,490,'Gold Ridge • p. 488','Nearby operation',
        'The surveyed Gold Ridge plant point lies 494 m outside this outline in WGS84 UTM 57S.',
        'No position from this atlas lies inside. The named facility has a separate pin. Its identity cannot be assigned to the outline.')
    add('COM01195.00',a,334,'Simberi • Sorowar • p. 332','Quartz inclusions',
        'The Sorowar summary gives a homogenization temperature of 207 °C. The authors infer a relatively shallow epithermal environment.',
        'Deposit context for Simberi only. No individual measurements, pressure correction, salinity or analytical recipe here.')
    add('TW-57521','farim23.pdf',71,'Farim • Table 4-1 • p. 42','Lease lead',
        'The marker converts to about 470372 E, 1380720 N in WGS84 UTM 28N. The Farim phosphate lease table gives 460000–477500 E and 1370000–1387500 N in Bissau UTM 28N.',
        'Numerical comparison only. Different datum labels, and neither lease nor footprint establishes a producing mine.')
    add('TW-57521','farim23.pdf',117,'Farim • before Table 12-2 • p. 88','Grid conflict',
        'The drill survey text specifies WGS84 zone 29N. Compare SE5 at 471708 E, 1380159 N with the licence grid one zone west.',
        'Do not shift the drill collars into zone 28 or assign them to this feature without the original field grid.')
    add('TW-57521','farim23.pdf',64,'Farim • site visit • p. 35','What to verify',
        'The site visit separates planned pits from a test pit, stockpiles and other infrastructure.',
        'The 2015 water survey locates a trial cut within this outline. Check the dated plans before attributing the wider land or the later excavation.')
    add('KUK-1','chechel21.pdf',8,'Chechel (2021) • Fig. 2а, key 2а','Two mapped pits',
        'The Bukuka panel marks К.1 and К.2 as pits, distinct from the adit symbols. К.1 appears to the right and slightly higher on the page than К.2.',
        'No coordinate grid, pit 18 key or Buk-4 sample ID. These labels cannot yet be matched to the 2018 lake samples or the 1964 numbering.')
    add('KUK-1','buk-pits.html','','Chechel (2018) • after Table 1','Two pit lakes',
        'Sample 1-В is from the east slope, 1-С from the north. The author attributes the lower dissolved load in the northern water to its watershed position and precipitation supply.',
        'Surface water after mining. Neither sample establishes the pit that held 3/56, the origin of Buk-4 or the chemistry of a growth fluid.')
    b='indo11.pdf'
    for n,(clock,text) in enumerate([
        ('Early prograde','Clinopyroxene with optional garnet, wollastonite and quartz.'),
        ('Late prograde','Garnet and magnetite with optional apatite and quartz.'),
        ('Early retrograde','Magnetite, amphibole, epidote and quartz. Amphibole, epidote and chlorite can replace earlier skarn minerals.'),
        ('Late retrograde','Hematite with optional calcite and quartz.')],1):
        add('COM00104.00',b,2,'Aye et al. (2011) • both columns','Stage '+str(n)+' · '+clock,text,
            'Selected minerals. No order inferred within this substage. The inclusion results resolve two broad stages only.')
    add('COM00104.00',b,7,'Fig. 3A–B • photographs','Quartz textures',
        'SBD226 at 694 m shows a multiphase inclusion with probable halite. SBD 273 at 930 m shows a vapor-rich inclusion.',
        'No numerical reading assigned to either photograph. The skarn and the broader Batu Hijau operation differ in scale.')
    return rows

def batu():
    rows=[]
    for place,stage,temps,salts,page in [
        ('Abstract','Prograde',(340,515),(25,49),1),
        ('Abstract','Retrograde',(200,396),(3,10),1),
        ('Results • column 1','Prograde',(340,515),(25,48),3),
        ('Results • column 1','Retrograde',(200,396),(3,10),3)]:
        rows.append(dict(record='COM00104.00',site='Batu Hijau skarn',host='Quartz',timing='Primary as classified by authors',
           stage=stage,Th_min_C=temps[0],Th_max_C=temps[1],wt_pct_NaCl_eq_min=salts[0],wt_pct_NaCl_eq_max=salts[1],
           method='Microthermometry • USGS heating and Linkam L-K-600PM freezing-heating stages, PDF 2',
           locator=place,pdf_page=page,url=INPUTS['indo11.pdf']+'#page='+str(page),
           note='Repeated account of same population. Temperature and salinity ranges are unpaired. Check Figs 5–6, PDF 8–9.',
           sha256=digest('indo11.pdf')))
    return rows

def lakes():
    # Preserve printed decimal commas, including trailing zeros. No inferred values for Eh.
    keys='pH Eh CO2 HCO3 SO4 Cl F Ca Mg Na K sum_ions Si P_total Sr Mn Fe Zn Cu Pb Ni Cd Co Al'.split()
    east='2,06 – 722,1 12,0 300,0 0,8 31,5 36,1 9,1 1,7 0,7 510,4 8,6 0,069 0,08 1780 75900 14510 5940 10,7 170,0 160,0 70,0 26300'.split()
    north='5,40 – 17,4 3,8 25,0 0,4 4,35 6,9 0,9 0,5 1,1 38,6 3,0 0,065 0,04 110,0 350,0 180,0 700,0 0,15 6,5 3,02 1,3 1420'.split()
    return [dict(site='KUK-1',sample=sample,slope=slope,medium='Pit lake',field=key,printed=value,
                 units=unit,reading='not determined' if value=='–' else value.replace(',','.'),
                 locator='Chechel 2018 Table 1 • parameter row '+str(i)+' • sample '+sample,
                 doi='10.23670/IRJ.2018.77.11.019',image=INPUTS['buk-pits.jpg'],sha256=digest('buk-pits.jpg'))
            for sample,slope,values in [('1-В','East',east),('1-С','North',north)]
            for i,(key,value,unit) in enumerate(zip(keys,values,['','mV']+['mg/L']*13+['µg/L']*9,strict=True),1)]

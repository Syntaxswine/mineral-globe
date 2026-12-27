"""Direct observations, inferred salinities, model fractions and vein extracts have separate scopes."""
from naito import url
from decimal import Decimal as D

def pressure(d):
    # Nishimura et al., p. 97 Eq. 1, in bar. The table is in MPa.
    p=D('0')
    for a in '-0.1576586 -1.981869 -9.861147 -22.10879 -64.79783 -2.441317'.split():
        p=p*d+D(a)
    return p/10
def raman():
    for i,line in enumerate("""01a 2915.36 -0.86 4.23
01b 2915.70 -0.52 2.66
01c 2915.40 -0.82 4.05
01d 2915.46 -0.76 3.79
01e 2915.40 -0.82 4.03
01f 2915.21 -1.01 4.86
03a 2915.16 -1.06 5.07
03b 2915.15 -1.07 5.11
03c 2915.32 -0.90 4.38
03d 2915.25 -0.97 4.68""".splitlines(),1):
        k,n,d,p=line.split()
        d0=D(d);calc=pressure(d0)
        assert D(n)-D('2916.22')==d0
        lo=pressure(d0+D('.005'));hi=pressure(d0-D('.005'))
        yield dict(id='Saga'+k,locality='Saganoseki',host='Quartz',phase='Isolated inclusion · bubble',
            method='Micro-Raman · methane ν₁',temperature_C=22,standard_cm1='2916.22',peak_cm1=n,shift_cm1=d,
            published_MPa=p,replay_MPa=round(calc,5),residual_MPa=round(calc-D(p),5),
            lower_MPa=round(lo,5),upper_MPa=round(hi,5),file='san.pdf',
            locator='p. 97 · Table 1 · data column %d · Eq. 1'%i,source=url('san.pdf')+'#page=4')
def fluids():
    def emit(code,sample,host,scope,kind,method,measure,lo,hi,unit,loc,note=''):
        f,place,page={'S':('san','Saganoseki',int(loc[:2])-93),'A':('gifu','Hijiori',int(loc[:3])-216),
                      'H':('faure','Hishikari',int(loc[:2])-24)}[code[0]]
        return dict(id=code,locality=place,sample=sample,host=host,scope=scope,kind=kind,method=method,measure=measure,
            low=lo,high=hi,unit=unit,file=f+'.pdf',locator='p. '+loc,note=note,source=url(f+'.pdf')+'#page='+str(page))
    for i,(sample,temp,salt)in enumerate([('Isolated',(320,450),('13.07','18.13')),('Aligned',(330,370),('13.62','17.43'))]):
        def pop(n,kind,method,label,lo,hi,unit,note=''):
            return emit('S'+str(i*3+n),sample,'Quartz','Population',kind,method,label,lo,hi,unit,'96 · Fig. 2 and text',note)
        yield pop(1,'Measured','Linkam LK-600','Homogenization',*temp,'°C','Mode 350 °C.'if not i else '')
        yield pop(2,'Inferred','Ice melting · Bodnar 1993','Salinity',*salt,'wt% NaCl equivalent','Mode 15 for both groups. No per-bubble pairing.')
        if not i:yield pop(3,'Measured','Linkam LK-600','Freezing temperature','-14.5','-9.2','°C')
    yield emit('S6','Isolated','Quartz','Population','Inferred','Microthermometry and CH₄ Raman','Trapping pressure','3.7','6.5','kbar','94 · abstract','Combined estimate. The bubble pressures at 22 °C are a different quantity.')
    yield emit('S7','Vein','Quartz','Bulk','Detected','Crush leach · preliminary ion chromatography','Dominant salt','NaCl','','','97 · Chemical characteristics','No individual ion concentrations reported here.')
    for i,gas in enumerate(['CO₂','H₂S','N₂'],8):
        yield emit('S'+str(i),'Isolated','Quartz','Bubble','Not detected','Micro-Raman at 22 °C',gas,'','','','97 · left column','No numeric detection limit here. Do not use zero.')
    for i,(phase,name,x)in enumerate([('Liquid','H₂O','0.954743'),('Liquid','NaCl','0.044719'),('Liquid','CH₄','0.000538'),
                                       ('Bubble','H₂O','0.000530'),('Bubble','CH₄','0.99947')],11):
        yield emit('S'+str(i),'Representative', 'Quartz',phase,'Model','Duan and Mao 2006',name,x,'','mole fraction','97 · right column',
            'Authors use 51 bar, 22 °C and 15 wt% NaCl. The highest bubble pressure and modal salinity are combined assumptions.')
    for i,(sample,host,scope,t,lim,salt)in enumerate([
        ('Gd-Su','Quartz','Surface 88081802',(180,260),'Range',None),
        ('Gd1641','Quartz','HDR-3 · 1,641 m',(280,290),'Cluster',None),
        ('Gd2253','Quartz','HDR-3 · 2,253 m',(280,290),'Cluster',None),
        ('Anh1641','Anhydrite','HDR-3 · 1,641 m',(230,280),'Paired range',None),
        ('Anh2253','Anhydrite','HDR-3 · 2,253 m',(300,370),'Range',None),
        ('Cc-Anh1641','Anhydrite','HDR-3 · 1,641 m',(230,280),'Paired range',('0.9','2.4')),
        ('Adu2183','Adularia','HDR-3 · 2,183 m',None,'',('0.0','2.9'))],1):
        note='Only anhydrite could be measured in the calcite–anhydrite vein.'if i==6 else ''
        note+=(' ' if note else '')+(' Primary and secondary combined.'if i in [4,5]else ' Secondary inclusions.').strip()
        if t:yield emit('AT'+str(i),sample,host,scope,'Measured','Fluid Inc. USGS stage','Homogenization · '+lim,*t,'°C','220 · §3 · Fig. 4',note)
        if salt:yield emit('AS'+str(i),sample,host,scope,'Inferred','Ice melting · Bodnar 1993','Salinity',*salt,'wt% NaCl equivalent','223 · Fig. 5 and text',note)
    yield emit('AS1','Gd-Su, Gd1641, Gd2253','Quartz','Pooled','Inferred','Ice melting · Bodnar 1993','Salinity','2.2','7.9','wt% NaCl equivalent','220 · §3 · Fig. 5','Cluster 3.5–5.0. Do not copy these endpoints to the anhydrite veins.')
    yield emit('AC1','Five successful samples','Unallocated','Group','Minimum','Crushing stage · bubble expansion','CO₂ in liquid','0.14','','mol%','223 · above Fig. 5','Authors report five and exclude Cc-Anh1641. Seven samples are listed overall. No per-host assignment.')
    for i,(sample,lo,hi)in enumerate([('Early · adularia rich','-115','-95'),('Later · quartz rich','-75','')],1):
        yield emit('H'+str(i),sample,'Quartz and adularia','Honko · Ryosen 5 series','Bulk extract','Powder <80 µm · vacuum heating to 1,200 °C','δD',lo,hi,'‰ V-SMOW','27 · §2.4, see Fig. 6',
        'Crushing removes larger inclusions. Possible precursor silica fractionation. Unsuitable as a direct estimate of deposition water.')
def growth():
    rows=[
    ('Hishikari','Simple vein','Outer sulfide, gold and silver bands','Central clear drusy quartz','Typical order','Adularia proportion falls inward. A typical pattern, not universal.','faure',2,'26 · §2.1 after Fig. 1'),
    ('Hishikari','Ryosen series','Adularia-rich material','Quartz-rich material','Stage assignment','Authors pool early and later extracts. The text lists 4, 10, 37 and 70 m levels. The sketch is Keisen 40 m.','faure',3,'27 · Fig. 3 and §2.4'),
    ('Hishikari','Fine-grained veins','Hydrous silica precursor','Quartz','Hypothesis','The authors propose trapping of residual water during crystallization. No surviving precursor identified by XRD.','faure',3,'27 · §2.3'),
    ('Hijiori','HDR-3 · 1,641 m','Granodiorite','Anhydrite vein Anh1641','Crosscut','Independent of the mixed calcite–anhydrite vein at this depth.','gifu',4,'220 · §3'),
    ('Hijiori','HDR-3 · 2,253 m','Granodiorite','Anhydrite vein Anh2253','Crosscut','Includes primary and secondary inclusions.','gifu',4,'220 · §3'),
    ('Hijiori','HDR-3 · 1,641 m','Calcite','Anhydrite','Order unresolved','Coexistence in Cc-Anh1641. Only the coarse anhydrite yielded microthermometry.','gifu',4,'220 · §3'),
    ('Hijiori','Fracture history','Healed cracks in quartz and earlier anhydrite','Late anhydrite and adularia','Interpretation','Two fluid episodes proposed. Miocene and Holocene associations are hypotheses. No order within either group.','gifu',1,'217 · abstract and pp. 224–225'),
    ('Saganoseki','Foliation-parallel veins','Isolated inclusions','Aligned inclusions','Order unresolved','Similar thermal populations. Alignment may record early exhumation. Isolation does not prove primary trapping.','san',2,'95 · Sample')]
    for i,(place,sample,a,z,kind,note,f,p,loc)in enumerate(rows,1):
        yield dict(id='G'+str(i),locality=place,sample=sample,first=a,second=z,kind=kind,note=note,
            file=f+'.pdf',locator='p. '+loc,source=url(f+'.pdf')+'#page='+str(p))

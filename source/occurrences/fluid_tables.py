"""Transcription rules for four new CC BY studies and two further Krupka tables.
Run collect() after the earlier passes in direct.refresh(). Row and column
numbers count XML tr and expanded cells from one, including headers."""
import re
from scan import grid,tables,base,url
import international as m
from followup import register,record,reading

papers={
 'min13010011':('Dobroe, Yenisei Ridge','13-00011','Table 2 p. 10 and Table 3 · gas phase and separate crushed samples'),
 'min15030278':('Konduyak, Yenisei Ridge','15-00278','Table 1 · GC–MS after impact, §§3.1, 3.3 and 4'),
 'min9100572':('Pervomaiskoe, Dzhida','09-00572','Table 5 p. 13 · two vein grades, compare §7 with §9(5)'),
 'min12060712':('Ulug-Sair, Tuva','12-00712','Tables 3–4 pp. 14–19 · §§3 and 4.2, quartz separates')}
kr='min14010086'
def table(k,n):
    # Some JATS exports put the isotope table before Tables 1 and 2.
    t,=[el for el in tables(k)[1] if el.findtext('label').strip('. ')==f'Table {n}']
    return grid(t)
def num(r,key,v,unit,role,**kw):
    reading(r,key,v,unit,role,value=float(v.replace(',','')) if ',' in v and not kw.get('qual') else None,**kw)
def collect():
    for k,(name,d,locator) in papers.items():
        register(k,name,'Russia',locator,[base/('map'+d+'.pdf')])
    assert kr in m.sources
    pdf=base/'map14-00086.pdf'
    import hashlib
    m.sources[kr]['files'].append(dict(file=str(pdf),bytes=pdf.stat().st_size,sha256=hashlib.sha256(pdf.read_bytes()).hexdigest()))
    m.sources[kr]['lookup']+=' · Tables 5–6 p. 19 · §4.4–5'
    dobroe()
    bulk_gas()
    krupka()
    ulug()
    pervomaiskoe()
    import kukulbey
    kukulbey.collect()
    import ivigtut
    ivigtut.collect()
    shulu()
    kola()
    hadamengou()
def shulu():
    k='min12040410'
    register(k,'Shulu Sag · S1 core','China','Tables 3–4 · Number · §§3.1–3.2 and 5.1 · no link to Table 2 temperatures')
    for n,size in [(3,18),(4,25)]:
        t=table(k,n)
        assert len(t)==size and t[1][2:]==['Li','B','Mg','K','Ca','Rb','Sr']
        for j,line in enumerate(t[2:],3):
            assert len(line)==9 and line[1].startswith(str(n-2)+'-')
            row=record('halite',k,f'Table {n} · tr {j}',line[1],'Primary halite · sample '+str(n-2)+' · calculated ion contents in mg/L',
                       'LA-ICP-MS',kind='primary',level='individual',basis='§5.1 ¶1 · banded or chevron crystals',
                       flag='§3.2 ¶3 uses Na at 68 g/L as the internal standard. Neither Na nor Cl is an independent result here. Dashes lack a numerical limit. Table 2 is a separate thermal summary.')
            for name,x in zip(t[1][2:],line[2:]):
                num(row,name,x,'mg/L','elemental analysis',qual='unresolved dash' if x=='-' else '')
def kola():
    k='min14121224'
    register(k,'Kola Superdeep Borehole · SD-3','Russia','Table 1 · depth and tr · §2 ¶5 and §3 ¶1–2')
    t=table(k,1)
    assert len(t)==22 and t[0][1:]==['CO2','N2','H2O'] and '140' in t[14][2]
    for j,line in enumerate(t,1):
        if j in (1,2,15):continue
        mode='Room temperature' if j<15 else 'Heated to 140 °C'
        assert abs(sum(map(float,line[1:]))-100)<0.21
        row=record('quartz',k,f'Table 1 · tr {j}',line[0]+' m · '+mode,
                   'Dense carbon dioxide inclusion · gas phase at analysis · mol%', 'Raman · gas phase',level='individual',
                   flag='Heating is an analytical treatment. Depth can repeat and does not identify a grain. Do not pair rows between treatments or reconstruct an aqueous fluid. Zero as printed, detection limit unassigned.')
        for name,x in zip(t[0][1:],line[1:]):
            reading(row,name,x,'mol%','gas phase',qual='zero as printed' if x=='0.0' else '')
def hadamengou():
    k='min16010099'
    register(k,'Hadamengou · Wulashan','China','Table 2 · XML t002 · §4.1 ¶2 and §5.1.3')
    t=table(k,2)
    assert len(t)==23 and [r[0] for r in t[3:9]]==['H2O','CH4','CO2','O2','N2','CO']
    assert [r[0] for r in t[11:19]]==['Na+','K+','Mg2+','Ca2+','F−','Cl−','NO3−','SO42−']
    for col in range(1,11):
        assert t[1][col]=='Quartz' and t[2][col] in ('I','II','III')
        assert abs(sum(float(r[col]) for r in t[3:9])-100)<.02
        row=record('quartz',k,f'Table 2 · column {col+1}',t[0][col]+' · Stage '+t[2][col],
                   'Thermal decrepitation · gas mol% and diluted aqueous extract ×10⁻⁶ as printed',
                   'Gas and ion chromatography',level='bulk sample',kind='bulk analysis',
                   flag='§4.1 ¶2 describes pooled release and dilution. Retain the published scale without converting to fluid concentrations. Derived ratios, pH, Eh and fugacity omitted.')
        for j in (*range(3,9),*range(11,19)):
            gas=j<9
            x=t[j][col]
            reading(row,t[j][0],x,'mol%' if gas else '10⁻⁶ as printed','bulk gas' if gas else 'diluted leachate',
                    method='Gas chromatography' if gas else 'Ion chromatography',qual='unresolved dash' if x=='-' else '',detail=f'tr {j+1}')
def dobroe():
    k='min13010011'
    t=table(k,2)
    assert len(t)==50 and t[1][4:7]==['CO2','CH4','N2']
    for j,v in enumerate(t,1):
        if j in (1,2,3,32):continue
        typ='A' if j<32 else 'B'
        total=sum(float(x) for x in v[4:7] if x!='–')
        bad=abs(total-100)>.16
        assert bad==(v[0]=='D–2–5/3')
        flag='Table 2 combines primary and pseudosecondary inclusions. No individual quartz generation assigned. Temperatures refer to the carbonic phase.'
        if bad:flag+=' Gas sum 85.4 mol%. Held as printed, no normalization.'
        if j==4:flag+=' Printed CO₂/CH₄ ratio 48 conflicts with the component values. Ratios excluded.'
        row=record('quartz',k,f'Table 2 · tr {j}',v[0]+' · type '+typ,
            'Gas phase · '+', '.join(a+' '+b for a,b in zip(t[1][4:7],v[4:7]))+' mol% · Tm '+v[1]+' · Th '+v[2]+' °C · '+v[3],
            'Raman · gas phase',level='individual',kind='primary or pseudosecondary',flag=flag,basis='Table 2 caption and §4.1')
        for a,b in zip(t[1][4:7],v[4:7]):
            reading(row,a,b,'mol%','gas phase',qual='unreported' if b=='–' else 'gas total conflict' if bad else '')
def bulk_gas():
    for k,n,first,last,cols in [('min13010011',3,5,23,range(1,8)),('min15030278',1,3,22,range(2,9))]:
        t=table(k,n)
        for c in cols:
            if n==3:
                sample=t[1][c]+' · '+t[2][c]
                host=t[2][c].split()[0].lower()
                zone=t[0][c]
            else:
                sample=t[0][c]
                host=sample.split()[-1].lower()
                zone='Quartz and pyrite separates · §3.1'
            assert host in ('quartz','pyrite','arsenopyrite')
            row=record(host,k,f'Table {n} · column {c+1}',sample,zone+' · '+t[last][c]+' components',
              'GC–MS · shock crushing',level='bulk sample',kind='bulk analysis',
              flag='Relative chromatographic response of pooled volatiles. Parentheses give compound counts. Groups can contain multiple species. No aqueous concentrations or individual trapping ages.'+
                   (' Table 1 gives 510/88.7. Figs. 6–7 give 510/88.5. No chromatogram join.' if sample.startswith('510/') else ''))
            for j in range(first-1,last):
                line=t[j]
                if len(set(line))==1:continue
                token=line[c]
                name=line[0].split(' (')[0] if n==1 else line[0]
                main=token.split(' ')[0]
                reading(row,name,token,'rel.%','bulk gas',value=float(main) if main not in ('–','<0.01') else None,
                        qual='unreported' if main=='–' else '',detail=f'tr {j+1} · '+line[0])
def krupka():
    t=table(kr,5)
    assert t[0][3:]==['CH4','CO2','N2']
    for j,(name,host,code,*v) in enumerate(t[2:],3):
        assert host=='qtz' and code in ('PFI1','PFI2/PSFI1')
        primary=code=='PFI1'
        r=record('quartz',kr,f'Table 5 · tr {j}',name+' · '+('Greisen' if primary else 'Hydrothermal vein')+' · '+code,
          'Non-aqueous phase · '+', '.join(a+' '+b for a,b in zip(t[0][3:],v))+' mol%', 'Raman · gas phase',
          kind='primary' if primary else 'primary or pseudosecondary',level='individual',basis='§4.4 and Table 5',
          flag='KR-12 greisen and KNM-3 vein are separate localities. Gas phase only. Printed zeros carry no analytical limit.')
        for key,x in zip(t[0][3:],v):
            reading(r,key,x,'mol%','gas phase',qual='zero as printed' if x=='0' else '')
    t=table(kr,6)
    assert t[0][1:]==['KR-11 (Greisen)','KR-12 (Greisen)','KR-12 (Vein)'] and t[18][1:]==['2.3','1.2','1.0']
    assert [v[0] for v in t[1:12]]==['Li+','Na+','K+','Mg2+','Ca2+','F−','Cl−','Br−','I−','NO3−','SO42−']
    for c in range(1,4):
        flag='Pooled leachate in ppb. Dilution and mixed trapping histories prevent use as original fluid concentrations.'
        if c==1:flag+=' Charge imbalance. §4.5 discusses missing anions or dissolved solids. Held from broth checks.'
        r=record('quartz',kr,f'Table 6 · column {c+1}',t[0][c].split()[0]+' · '+('Greisen' if c<3 else 'Hydrothermal vein'),
          'Leachate · Q+/Q− '+t[18][c], 'Crush–leach · ion chromatography',level='bulk sample',kind='bulk analysis',flag=flag)
        for j,key in enumerate('Li Na K Mg Ca F Cl Br I NO3 SO4'.split(),1):
            num(r,key,t[j][c],'ppb leachate','diluted leachate',limit={'Cl':'10','Br':'2','F':'5','I':'0.1','SO4':'10'}.get(key,''),qual='charge imbalance' if c==1 else '',detail=f'tr {j+1} · '+t[j][0])
def ulug():
    k='min12060712'
    t=table(k,3)
    assert len(t)==18
    for j in [9,10,11,12,14,15,16,17,18]:
        v=t[j-1]
        stage='I' if j<13 else 'II'
        kind={'P':'primary','Ps':'pseudosecondary','P, Ps':'primary or pseudosecondary'}[v[1]]
        flag='Table 3 quartz FIA summary. Salt systems are interpretations. No join to individual chemical analyses.'
        if j==16:flag+=' Table 3 prints 230–250 °C but §4.2 ¶9 reports decrepitation before total homogenization. Withheld as Th.'
        if j==15:flag+=' Table 3 Ps row only. §4.2 ¶8 discusses both primary and pseudosecondary populations.'
        if j in (12,16,17):flag+=' Multiple vein IDs share a row. Preserved as one summary.'
        sample={12:'US-4 / AL-5',16:'US-40 / US-41',17:'US-40 / US-41'}.get(j,v[0])
        record('quartz',k,f'Table 3 · tr {j}',sample+' · '+stage+' · '+v[1],
            v[2]+' · carbonic Th '+v[4]+' °C · Teut '+v[5]+' °C · ice '+v[6]+' °C','Microthermometry',
            kind=kind,th_text=v[3] if v[3]!='–' and j!=16 else '',salt_text=v[7] if v[7]!='–' else '',flag=flag,basis='Table 3 FIA and §4.2 ¶1')
    t=table(k,4)
    assert t[2][1:5]==['US-18','AM-13','ALR-Py','AM-14-2'] and t[39][0]=='U' and t[40][0]=='Na/K'
    for c in range(1,5):
        r=record('quartz',k,f'Table 4 · column {c+1}',t[2][c]+' · '+t[0][c],
          'Na '+t[8][c]+' · K '+t[9][c]+' · Cl '+t[6][c]+' g/kg H₂O','Bulk extraction · GC, IC and ICP-MS',
          kind='bulk analysis',level='bulk sample',basis='§4.2 ¶11–12 identify quartz powder, including vein ID ALR-Py.',
          flag='Table 4 water basis retained. No inclusion-level match. Printed zeros and bicarbonate held. §3 refers to a balance calculation with an unclear formula.')
        for j in [*range(4,12),*range(13,40)]:
            a,b=t[j][0],t[j][c]
            method='GC' if j<6 else 'IC' if j<8 else 'ICP-MS'
            q='zero as printed' if b in ('0.00','0,00') else 'possible balance calculation' if j==7 else ''
            reading(r,a.rstrip('−'),b,'g/kg H₂O' if j<12 else '10⁻³ g/kg H₂O','bulk gas' if j<6 else 'bulk ions' if j<12 else 'elemental analysis',
                    method='Pooled extract · '+('see §3' if j==7 else method),qual=q,detail=f'tr {j+1} · '+a)
def pervomaiskoe():
    k='min9100572'
    t=table(k,5)
    assert len(t)==14 and t[7][3]=='Mo' and t[9][3]=='228' and t[12][3]=='25'
    for grade,n,j in [('High-grade',10,2),('Low-grade',15,5)]:
        row=record('quartz',k,f'Table 5 · tr {j+1} and {j+8}',grade+' · n = '+str(n),
          'Inclusions analyzed individually, published as means and scatter. Mo '+t[j+7][3]+' ppm per §7 and Table 5.',
          'LA-ICP-MS · means',level='summary',kind='primary',basis='§6 ¶1, Fig. 8 and §7 · quartz inclusions away from healed cracks.',
          flag='Grades are not stages. §9(5) gives 28 instead of 228 ppm for the rich mean and 212 instead of 85 ppm for the poor maximum. Mo held. Only Mo units are explicit in §7. Other units require confirmation.')
        for offset,start in [(0,2),(7,1)]:
            for col in range(start,len(t[offset])):
                key=t[offset][col];v=t[j+offset][col]
                why='not determined' if v=='-' else 'text conflict' if key=='Mo' else 'unit unconfirmed'
                reading(row,key,v,'ppm' if key=='Mo' else 'unit unstated','elemental analysis',qual=why,
                        error=t[j+offset+1][col],detail=f'column {col+1} · tr {j+offset+1} · range '+t[j+offset-1][col]+' · σ '+t[j+offset+1][col])

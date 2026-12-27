"""Read explicitly labelled inclusion tables, preserving host, generation and detection qualifiers."""
from collections import defaultdict,Counter
from functools import lru_cache
import json,re,math
from qin import D,pack,sha
T='legros.pdf'
J='jxc.pdf'
@lru_cache(None)
def pages(f,n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(D/f)as file:
        p=file[n-1]
        tp=p.get_textpage()
        s=' '.join(tp.get_text_bounded().split())
        tp.close();p.close()
        return s
def cite(n,location,f=T):
    return dict(file=f,pdf=n,locator=location,passage_sha256=sha(pages(f,n).encode()),
        source=(D/(f+'.url')).read_text(encoding='utf8')+'#page='+str(n))
# Printed body rows, ordinal labels only. No assumption of laboratory IDs.
HOSTS=[
    ('Maoping','Quartz','2-III',6),('Maoping','Cassiterite','1-III',7),
    ('Maoping','Quartz','4-IV',5),('Maoping','Fluorite','1-VI',4),('Maoping','Topaz','4-VI',10),
    ('Piaotang','Quartz','1-I',8),('Piaotang','Cassiterite','1-I',11),('Piaotang','Fluorite','1-II',10)]
FIELDS='Salinity Li Na Mg K Ca Mn Rb Sr Y Nb Mo Sn Cs Ba Ta W Na/Li K/Na K/Rb'.split()
CENTRES=[150.4,183.2,215.3,245.6,276.3,310.3,343.3,374.0,404.6,433.9,461.5,489.1,519.3,550.9,579.9,607.7,635.3,664.6,695.7,726.7]
def table7():
    import pdfplumber
    with pdfplumber.open(D/T)as doc:
        page=doc.pages[241]
        w=page.extract_words(x_tolerance=1,y_tolerance=1)
    # Join the subscript to the host using its vertical position in a merged label.
    pts=[q for q in w if 112<q['top']<523 and not 324<q['top']<329]
    labels=[q for q in pts if q['x0']<132]
    assert [q['text']for q in labels]==[v for _,h,gen,_ in HOSTS for v in (h,gen)]
    starts=[q['top']for q in pts if 133<q['x0']<166]
    assert len(starts)==61
    lines=[]
    for t in starts:
        group=sorted([q for q in pts if q['x0']>=132 and abs(q['top']-t)<1.25],key=lambda q:q['x0'])
        assert len(group)==len(CENTRES),(t,len(group))
        assert max(abs(c-(q['x0']+q['x1'])/2) for c,q in zip(CENTRES,group))<3.5
        lines.append([q['text']for q in group])
    # Independent extraction order from PDFium. The place header may be interleaved.
    text=pages(T,242).split('(mass ratio) ')[1].split(' Cassiterite1-I')[0]
    assert text.replace('PIAOTANG ','').split()==sum(lines,[])
    analyses=[];cells=[];checks=[]
    for j,(area,host,generation,n)in enumerate(HOSTS):
        i=len(analyses)
        assert abs(labels[2*j]['top']-(starts[i]+starts[i+n-1])/2)<1.25
        for pos in range(n):
            line=len(analyses)+1
            name='L'+str(line)
            data=lines[line-1]
            ref=cite(242,'Legros · printed p. 241 Table 7 · data line '+str(line))
            vals={}
            for col,(field,v)in enumerate(zip(FIELDS,data),1):
                assert re.fullmatch(r'<?[0-9]+(?:[.][0-9]+)?|-',v),v
                role='NaCl equivalent'if col==1 else 'Element' if col<=17 else 'Molar ratio' if col<20 else 'Mass ratio'
                flag='Dash'if v=='-'else 'Below limit'if v.startswith('<')else 'Reported'
                unit='wt% NaCl equivalent'if col==1 else 'ppm'if col<=17 else 'mol/mol'if col<20 else 'mass/mass'
                val=v if flag=='Reported'else ''
                vals[field]=val
                cells.append(dict(id=f'{name}-{col}',analysis=name,deposit=area,host=host,generation=generation,
                  column=col,field=field,role=role,unit=unit,printed=v,flag=flag,value=val,limit=v[1:]if flag=='Below limit'else '',
                  x_pt=CENTRES[col-1],top_pt=round(starts[line-1],3),**ref))
            analyses.append(dict(id=name,deposit=area,host=host,generation=generation,
              line=line,within_host=pos+1,salinity=data[0],detected=sum(not x.startswith('<') for x in data[1:17]),
              note='Two-phase aqueous inclusion. ID is a table ordinal. Na derives from salinity and charge balance. No spot temperature inferred.',**ref))
            for key,factor in [('Na/Li',6.94/22.98976928),('K/Na',22.98976928/39.0983),('K/Rb',1)]:
                a,b=key.split('/')
                actual=float(vals[a])/float(vals[b])*factor if vals[a]and vals[b]else None
                shown=vals[key]
                if not shown:why='No printed ratio'
                elif actual is None:why='Censored input'
                else:why='Recalculated from rounded inputs'
                checks.append(dict(id=name+'-'+a+b,analysis=name,field=key,printed=shown or '-',basis='mass'if key=='K/Rb'else 'molar',
                   multiplier=round(factor,10),computed=round(actual,6)if actual is not None else '',
                   difference=round(actual-float(shown),6)if shown and actual is not None else '',note=why,**ref))
    return analyses,cells,checks
FACTOR={'Na/Li':6.94/22.98976928,'K/Na':22.98976928/39.0983,'K/Rb':1}
def within(shown,value,margin):
    # Display half-unit plus an explicit stress allowance for the rounded inputs.
    # An agreement screen, not a confidence interval. Preserve printed zeros.
    if value is None or shown=='-':return None
    step=10**(-len(shown.split('.')[1]))if '.'in shown else 1
    return abs(float(shown)-value)<=step/2+margin*value+1e-10
def comparison(molar,mass):
    if molar is None:return 'No comparison'
    return ('Both' if mass else 'Molar only')if molar else ('Mass only' if mass else 'Neither')
def ratios(rows,cells,checks):
    data=defaultdict(dict)
    for c in cells:data[c['analysis']][c['field']]=c['value']
    def compute(i,key):
        a,b=key.split('/')
        q=data[rows[i]['id']]
        if q[a]and q[b]:return float(q[a])/float(q[b])
    for r in checks:
        key=r['field']
        i=int(r['analysis'][1:])-1
        v=compute(i,key)
        r['mass_ratio']=round(v,6)if v is not None else ''
        r['generation']=rows[i]['generation']
        r['deposit']=rows[i]['deposit']
        r['host']=rows[i]['host']
        for pct in [5,10,15]:
            match=within(r['printed'],v,pct/100)
            if key=='K/Rb':
                test='No comparison'if match is None else 'Mass fits'if match else 'Outside'
            else:
                test=comparison(within(r['printed'],None if v is None else v*FACTOR[key],pct/100),match)
            r['test'+str(pct)]=test
        # Adjacent alternatives are always restricted to one host block in this test.
        for label,j in [('previous',i-1),('next',i+1)]:
            same=(0<=j<len(rows)and all(rows[j][k]==r[k] for k in ['deposit','host','generation']))
            alt=compute(j,key)if same else None
            printed=r['printed']
            r[label+'_line']=rows[j]['id']if same else ''
            r[label+'_mass']=round(alt,6)if alt is not None else ''
            r[label+'_test']=('Outside block'if not same else
               'Both blank or censored'if alt is None and printed=='-'else
               'No comparison'if alt is None or printed=='-'else
               'Mass fits'if within(printed,alt,.1)else 'Outside')
        if r['id']=='L57-KRb':
            r['note']='Rb <69 ppm. K 5,200 ppm implies K/Rb above 75 using the displayed values. The printed 25 conflicts.'
    return checks
# Table 6 has merged labels, superscripts and three visually distinct gas and melting columns.
# Retain qualifiers a, b and c, explicit dashes and parenthesized modes.
def populations():
    for i,(place,host,gen,phases,share,fabric,shape,size,gas,n,ice,cla,co,th,salt,caveat) in enumerate([
     ('Maoping','Quartz','2-III','Aqueous L + V · CO₂, CH₄, N (printed)',85,'Intragranular plane or isolated','Irregular','5–30','20–50','96','−4.5 to −0.2 (−0.7)','-','-','157 to 287 (220)','0.4 to 9.0 (1.3)','Gas label ends at N. See text for nitrogen.'),
     ('Maoping','Quartz','2-III','Aqueous L + liquid and vapor CO₂',5,'Isolated or cluster','Irregular','10–20','85–95','6','−1.7 to −0.9 (−1.2)','7.7 to 8.1 (8.0)','29.4 to 30.6 (30.3)','200 to 252 (230)','0.4 to 0.5 (0.4)','CO₂ transition to vapor. Total homogenization to liquid.'),
     ('Maoping','Quartz','2-III','Aqueous L',10,'Intragranular plane or isolated','Irregular','5–30','20–50','c','-','-','-','-','-','Footnote c. No observed transition in single-phase liquid. The percentage column is preserved.'),
     ('Maoping','Wolframite','1-III','Aqueous L + V · a',100,'Growth zone or intragranular plane','Regular','5–25','20–50','30','−5.2 to −3.7 (−4.4)','-','-','284 to 346 (340)','7.2 to 10.5 (8.7)','Footnote a. Opaque to Raman. Infrared microthermometry.'),
     ('Maoping','Cassiterite','1-III','Aqueous L + V · CO₂, CH₄, N (printed)',100,'Growth zone or isolated','Irregular','10–20','30–60','25','−5.5 to −3.0 (−3.8)','-','-','299 to 338 (340)','5.8 to 11.2 (7.5)','The printed mode 340 exceeds the maximum 338. Gas text clipped.'),
     ('Maoping','Quartz','4-IV','Aqueous L + V · trace CO₂',100,'Intragranular plane','Regular','5–15','20–30','41','−6.1 to −1.3 (−4.2)','-','-','148 to 291 (240)','7.7 to 12.6 (9.0)','The text also discusses ice melting. No conversion applied here.'),
     ('Maoping','Fluorite','1-VI','Aqueous L + V · b',100,'Growth zone or intragranular plane','Regular','5–15','30–60','20','−5.4 to −4.3 (−4.5)','-','-','195 to 325 (340)','8.1 to 11.1 (9.0)','The mode 340 exceeds 325. Fluorescence obscures Raman peaks.'),
     ('Maoping','Topaz','4-VI','Aqueous L + V · CO₂, CH₄, N (printed)',100,'Growth zone or clusters','Irregular','5–30','10–50','46','−4.2 to −3.3 (−3.9)','-','-','307 to 346 (340)','5.6 to 7.0 (6.1)','Gas text clipped. The topaz chemistry rows all print 6.4.'),
     ('Maoping','Fluorite','2-VI','Aqueous L + V · b',100,'Growth zone','Regular','5–20','10–20','15','−0.9 to −0.1 (−0.1)','-','-','136 to 292 (230)','0 to 1.6 (0.1)','Later generation. No separate series assigned to it in Table 7. Fluorescence obscures Raman peaks.'),
     ('Piaotang','Quartz','1-I','Aqueous L + V',100,'Intragranular plane or isolated','Irregular','5–15','10–30','20','−2.2 to −0.2 (−2.2)','-','-','144 to 175 (160)','0.4 to 3.8 (2.2)','The adjacent liquid row adds 10% to the printed 100%. No normalization.'),
     ('Piaotang','Quartz','1-I','Aqueous L',10,'Intragranular plane or isolated','Irregular','5–15','10–30','c','-','-','-','-','-','Footnote c. No observed phase transition. Check the two percentages.'),
     ('Piaotang','Wolframite','1-I','Aqueous L + V · a',100,'Growth zone','Regular','5–15','10–40','18','−5.3 to −3.1 (−4.2)','-','-','173 to 222 (210)','5.6 to 8.3 (6.5)','Footnote a. Opaque to Raman. No separate laser series in Table 7.'),
     ('Piaotang','Cassiterite','1-I','Aqueous L + V · CO₂, CH₄, N (printed)',100,'Growth zone or intragranular plane','Irregular','5–20','10–40','24','−3.7 to −1.4 (−3.5)','-','-','283 to 349 (340)','2.4 to 6.2 (5.8)','Gas text clipped. Compare the much higher salinities in Table 7.'),
     ('Piaotang','Fluorite','1-II','Aqueous L + V · b',100,'Intragranular plane or isolated','Regular','15–40','10–30','23','−5.0 to 0.0 (0)','-','-','142 to 185 (170)','0 to 7.7','Footnote b. Fluorescence obscures Raman peaks. The minimum is zero in this table.')
    ],1):
        yield dict(id='T'+str(i),deposit=place,host=host,generation=gen,phases=phases,visual_pct=share,
         arrangement=fabric,morphology=shape,size_um=size,alpha_pct=gas,N=n,ice_c=ice,clathrate_c=cla,CO2_c=co,
         total_c=th,salinity_wt_pct=salt,note=caveat,**cite(238,f'Legros · printed p. 237 Table 6 · row {i}'))
def ranges(analyses,thermal):
    for i,(host,pop)in enumerate(zip(HOSTS,[1,5,6,7,8,10,13,14]),1):
        place,h,g,n=host
        a=[r for r in analyses if (r['deposit'],r['host'],r['generation'])==host[:3]]
        t=thermal[pop-1]
        assert len(a)==n and (t['deposit'],t['host'],t['generation'])==host[:3]
        lo,hi=map(float,t['salinity_wt_pct'].split(' (')[0].split(' to '))
        v=[float(r['salinity'])for r in a]
        out=[r['id']for r in a if not lo<=float(r['salinity'])<=hi]
        yield dict(id='S'+str(i),deposit=place,host=h,generation=g,population=t['id'],thermal_low=lo,
          thermal_high=hi,laser_min=min(v),laser_max=max(v),lines=len(a),outside=len(out),
          affected=' '.join(out),note='Range comparison in wt% NaCl equivalent. The tables supply no common spot identifiers.',
          **cite(242,'Legros · p. 241 Table 7 vs p. 237 Table 6 · matching aqueous group'))
def growth():
    f='floors.pdf'
    data=[
     ('Maoping','IIIa','Quartz 2–3','Topaz 2','Sequence',223,'pp. 221–222 across page break'),
     ('Maoping','IIIa','Topaz 2','Wolframite 1','Sequence',223,'pp. 221–222 across page break'),
     ('Maoping','IIIa','Wolframite 1','Cassiterite 1','Sequence',223,'p. 222 above Fig. 47'),
     ('Maoping','IIIa to IIIb','Ore minerals of IIIa','Plastic deformation','Stage boundary',223,'p. 222 Fig. 47'),
     ('Maoping','IIIb','Plastic deformation','Undeformed Li-Fe muscovite and Fe-Mn hydroxides','Stage boundary',223,'p. 222 above Fig. 47'),
     ('Maoping','IV','Quartz corrosion','Relict accumulation with Nb-Ta and REE minerals and quartz 4a','Repeated band',224,'p. 223 · IV (1–2)'),
     ('Maoping','IV','Quartz 4a','Quartz 4b','Repeated band',224,'p. 223 · IV (2–3)'),
     ('Maoping','IV','Quartz 4b','Laminated quartz 4c','Repeated band',224,'p. 223 · IV (3–4)'),
     ('Maoping','IV','Banded quartz','Subhedral quartz 4d','Overprint',224,'p. 223 · IV, Fig. 48F'),
     ('Maoping','III to VI','Topaz 2 dissolution','Topaz 4 on cavity rims','Overgrowth',224,'p. 223 · VI, Fig. 48H'),
     ('Maoping','VI','Fluorite 1','Kaolinite','Coeval',224,'p. 223 · VI · coeval statement'),
     ('Maoping','VI','Kaolinite','Porous fluorite 2','Inclusion and succession',224,'p. 223 · VI, Fig. 48G'),
     ('Piaotang','I to II','Wolframite 1','Scheelite 1','Replacement',228,'p. 227 · II'),
     ('Piaotang','I','Topaz','Clay minerals','Alteration',228,'p. 227 · I · timing of alteration unspecified'),
     ('Piaotang','I to II','First ore stage','Calcic stage with fluorite 1','Stage boundary',226,'p. 225 Fig. 49, p. 227'),
     ('Piaotang','II to III','Calcic assemblage','Base metal sulfides','Stage boundary',226,'p. 225 Fig. 49'),
     ('Piaotang','III to IV','Base metal sulfide stage','Later sulfide stage','Stage boundary',226,'p. 225 Fig. 49'),
     ('Piaotang','PT17-5 · 268 m','CL-bright quartz','CL-dark quartz','Crosscut',11,'Liu et al. · Fig. 10'),
     ('Piaotang','PT17-32 · 328 m','CL-bright quartz Q1','CL-dark quartz','Crosscut',11,'Liu et al. · Fig. 11a'),
     ('Piaotang','PT17-33 · 328 m','Quartz Q1','CL-bright quartz Q3 partly in microfractures','Crosscut',11,'Liu et al. · Fig. 11b'),
     ('Piaotang','PT17-12 · 448 m','CL-bright quartz Q1','CL-dark quartz Q2','Crosscut',12,'Liu et al. · Fig. 12a'),
     ('Piaotang','PT17-26 · 448 m','CL-bright quartz assigned to Q1','CL-dark quartz Q2','Interpreted crosscut',12,'Liu et al. · Fig. 12b, especially b2')]
    for i,(where,stage,left,right,role,p,at)in enumerate(data,1):
        yield dict(id='G'+str(i),deposit=where,stage=stage,first=left,second=right,evidence=role,
          ordered='no'if role=='Coeval'else 'yes',
          note=('SEM cathodoluminescence. Independent sample scheme. Q1 cannot be equated to Legros quartz 1-I from its number.'if p<20 else
             'The first fluorite and kaolinite overlap. No sequence edge.'if role=='Coeval' else
             'Legros · Chapter 4. Stage-level evidence gives no individual inclusion age.'),
          **cite(p,at,f if p<20 else T))
def galleries():
    for i,(level,sample,location,n)in enumerate([
      (448,7,'Line 15',55),(448,12,'30 m west of line 15',110),(448,17,'Line 19',45),
      (448,23,'Line 19',18),(448,25,'Line 19',16),(448,26,'Line 19',21),
      (328,32,'Line 15',18),(328,33,'Line 13',15),(268,3,'7 m west of line 15',33),
      (268,4,'15 m west of line 15',12),(268,5,'1 m west of line 15',9),(268,6,'7 m east of line 7',18)
    ],1):
        sample='PT17-'+str(sample)
        assert sample in pages('floors.pdf',9)
        yield dict(id=sample,deposit='Piaotang',level_m=level,vein='III',line=location,images=n,
          note='SEM–CL image count. No field coordinate or inclusion identity inferred from the gallery level.',
          **cite(9,f'Liu et al. · p. 9 Table 2 · row {i}','floors.pdf'))
def output():
    # Product is contained copper in concentrates. Avoid substituting gross ore tonnage.
    for k,(name,design,actual,rate,ids)in enumerate([
        ('Dexing Copper Mine','14.24','15.48','108.71','0158 1042'),
        ('Yongping Copper Mine','0.76','0.66','85.84','1046'),
        ('Wushan Copper Mine','1','1.22','122','1045'),
        ('Chengmenshan Copper Mine','1.62','1.25','77.16','1044'),
        ('JCC Yinshan Mining Company Limited','1.98','1.36','68.69','1043 1062')
    ],1):
        assert f'{name} {design} – – {actual} {rate}'in pages(J,40)
        yield dict(id='J'+str(k),operation=name,design=design,volume=actual,unit='10,000 t of Cu in concentrates',
            tonnes=round(float(actual)*10000),reported_pct=rate,recomputed_pct=round(100*float(actual)/float(design),3),
            compare=' '.join('CHN'+j for j in ids.split()),note='2024 production by operation. Count each line once. Displayed inputs may not reproduce the published utilization.',
            **cite(40,f'Jiangxi Copper · 2024 annual report p. 38 §3 · mine row {k}',J))
def archive():
    data=[
     (221,'Sampling levels','Fig. 46','Maoping gallery −5 (about −200 m in Fig. 47) and Piaotang −268, −388 and −556 m. Schematics provide no individual assay coordinates.'),
     (228,'Stage limit','p. 227','Piaotang topaz was altered. Stage III–IV crystals were too small for the inclusion study.'),
     (229,'Microthermometry','p. 228 §3.1','Linkam THMSG600 and FTIR 600 for opaque wolframite. About ±0.1 °C for melting, ±1 °C for homogenization.'),
     (230,'Equivalent salinity','p. 229 §3.1','Archer binary H₂O–NaCl model for aqueous fluids. No hydrohalite observed. Potassium could make higher salinities read up to about 1 wt% low by the author’s estimate.'),
     (230,'Vapor spectroscopy','pp. 229–230 §3.2','LabRAM, 514.53 nm. Relative trace-gas evidence. No absolute concentration or detection limit.'),
     (231,'Single inclusions','p. 230 §3.3','GeoLas ArF 193 nm, Agilent 7500c, 44 μm spots, NIST610 standard and NIST612 check. SILLS integration.'),
     (232,'Calibration','pp. 230–231 §3.3','Na modelled from salinity with charge-balance corrections. Absolute concentrations depend on it. Sn and Ca matrix corrections for cassiterite and fluorite respectively. Three-sigma detection limits.'),
     (234,'Origin','p. 233 §4.1','Pseudosecondary and presumably primary inclusions were pooled. The paper identifies no optical or compositional distinction between them.'),
     (236,'Trace gases','p. 235 §4.2','The text reports traces of CO₂, CH₄ and N₂ across some two-phase groups. The authors disregard these volatiles in salinity and isochore reconstruction.'),
     (237,'Summary conflict','p. 236','The text gives Piaotang 0.4–8.3 wt% NaCl equivalent. Table 6 includes zero, and Table 7 reaches 10.3. Compare within host and stage.'),
     (241,'Selection','p. 240 §4.3','32 Maoping and 29 Piaotang inclusions. Previously characterized, two-phase aqueous, 10–30 μm, within 15 μm of the surface. The tables do not name a shared sample or individual inclusion key.'),
     (243,'Values versus limits','p. 242','Use less-than signs in Table 7. The text rounds some ranges and discusses lithophile elements together. A limit provides no measured abundance.'),
     (248,'End members','p. 247','The four possible end members are an interpretation of temperature and salinity distributions. No numerical recipe can be assigned to a particular laser row.'),
    ]
    for i,(p,k,at,what)in enumerate(data,1):
        yield dict(id='A'+str(i),subject=k,note=what,**cite(p,'Legros · '+at))

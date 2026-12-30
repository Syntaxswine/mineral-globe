"""Ophiolite study after Richter & Diamond (2022), CC BY 4.0, recoded.
Numerical transcript of the publisher HTML, tables 2–5. No local HTML body.
See troodos_fluids.py for the separate workbook replay. A caret records continuation of a merged cell.
Scharf et al. (2025) Wadi Bani Awf is an entirely separate calcite study.
"""
from collections import Counter
from pathlib import Path
import csv,json,hashlib
from bahrain import FILES,OUT
from mine_surveys import table
article='https://www.sciencedirect.com/science/article/pii/S0016703721006578'
reference='https://doi.org/10.1016/j.gca.2021.11.012'
archive='https://ars.els-cdn.com/content/image/1-s2.0-S0016703721006578-mmc4.zip'
paper=FILES['gulf29/jabal.pdf']
sample='LR17-BUN-Ta'

# Mineral presence keyed to original column, not a reconstruction of a single vein.
PHASES="""2|Plagioclase|1|present
2|Albite|23|present
2|K-feldspar|1|rare
2|Amphibole|1|melt
2|Ilmenite|1|present
2|Apatite|123|present
2|White Qz*|1|melt
2|Med.-grey Qz*|2|brine
2|Dark Qz*|3|LV
2|Dark Qz*|4|LV
2|Twinned Qz*|5|LV
2|Dark Qz*|6|LV
2|Dark Qz*|7|LV
2|Epidote|34|LV4
2|Titanite|34|LV3
2|Rutile|3|present
2|Magnetite|13|present
2|Hematite|3467|present
2|Actinolite|3|LV
2|Chlorite|6|present
2|Prehnite|5|present
2|Pyrite|6|present
3|Plagioclase|1|present
3|Albite|3|present
3|K-feldspar|1|rare
3|Amphibole|1|present
3|Ilmenite|1|present
3|Apatite|123|present
3|White Qz*|1|melt
3|Med. grey Qz*|2|brine
3|Dark Qz*|3|LV
3|Dark Qz*|4|LV
3|Epidote|4|LV
3|Hematite|34|present
3|Actinolite|3|present
3|Chlorite|3|present"""
HEAT="""Magmatic–Hydrothermal|PC|LR17-BUN-Ta|Qz|P|Hom|LV+ solids|0.4|-|-|-
^|^|^|Qz|PS|Het|LVH|0.3|355–373^{1}|48–50|263–273^{2}
^|^|^|^|^|^|LV|0.9|-1.6 to -1.4|2.6–2.9|-
^|CP|LR18-WH-T02|Qz|P|Het|LVH|0.3|210–223^{1}|32–33|380–410
^|^|LR18-Tr06*|Qz|PS|Het|LVH|0.3|290–330|39|340–375
^|^|^|^|^|^|LV|0.9|n.d.|-|n.d.
^|^|LR-TT06|Qz|P|Het|LVH|0.3|340–365|43|422–453
^|^|^|^|^|^|LV|0.9|-2.5 to -2.2|4.0|n.d.
Spilite|CP|LR17-BUN-Ta|Qz|P|Hom|LV|0.6|-2.4 to -2.2|3.8–4.0|380–390
^|^|LR18-Tr06b*|Qz|P|Hom|LV|0.2|-3.5 to -2.9|4.8–5.7|318–323
^|AL|LR17-BU-Sp02|Qz|P|Hom|LV|0.1|-1.9 to -1.8|3.1–3.2|160–180
^|^|AB16-4233|Qz|P|Hom|LV|0.2|-2.0 to -1.8|3.2–3.4|265–275
^|CL|LR17-F-Ep03b|Qz|P|Hom|LV|0.06|-1.5 to -1.4|2.4–2.6|130–140
Epidosite|MS|LR17-WH-SD-Ep03|Qz|?|PEM/Het?|LV|0.15|-3.1 to -2.8|4.7–5.1|200
^|^|^|^|^|^|V|0.8|-0.9|1.6|-
^|^|^|Qz|S|Hom|LV|0.2|-1.8|3.1|250–260
^|^|Co-51*|Qz|P|Hom|LV|0.3|-1.9|3.2|277
^|DC|LR-A-Ep15-Qz2|Qz|PS|Hom|LV|0.25|-1.7 to -1.5|2.6–2.9|280–295
^|^|LR-A-Ep15-Qz7|Qz|PS|Hom|LV|0.25|-1.8|3.1|275–285
^|^|LR-A-Ep02a|Qz|PS|Hom|LV|0.25|-1.9 to -1.8|3.1–3.2|275–280
^|^|SG13-20-2-Qz2|Qz|PS|Hom|LV|0.25|-1.5|2.6|280–290
^|^|SG13-20-2-Qz3|Qz|PS|Hom|LV|0.3|-1.7 to -1.5|2.6–2.9|295–305
^|^|LR17-F-Ep03b Qz3|Qz|PS|Hom|LV|0.25|-2.2 to -2.0|3.4–3.7|270–295
^|^|LR17-F-Ep03b Qz4|Qz|P|Hom|LV|0.15|-2.3 to -2.0|3.4–3.9|220–240
^|^|LR18-Tr06*|Qz|P|Hom|LV|0.3|-3.1 to -3.0|5.0–5.1|380–390
^|EQ|LR17-WH-SD-Ep03|Ep|P|Hom|LV|0.2|-1.9 to -1.7|2.9–3.2|250–260
^|^|SG13-41|Ep|P|Hom|LV|0.3|-2.3 to -2.1|3.6–3.9|300–315
^|EC|LR17-AB-T07b|Ep|P|Hom|LV|0.25|-2.4 to -2.3|3.9–4.0|365–370
^|^|LR18-Tr15*|Ep|P|Hom|LV|0.2|-2.3 to -2.2|3.6–3.9|358–369
^|^|LR18-Tr-T06*|Ep|P|Hom|LV|0.2|-3.1 to -3.0|5.0–5.1|275–280
^|^|LR17-BUN-Ta|Qz|P|Hom|LV|0.2|-1.9 to -1.8|3.1–3.2|252–256
^|LC|LR-AM-Ep06|Ep|P|Hom|LV|0.25|-1.9 to -1.8|3.1–3.2|275–280
Quartz–hematite–pyrite|V|260112-11A|Qz|P|Hom|LV|0.1|-1.6 to -1.5|2.4–2.7|144–145
^|^|LR-A-Ep17|Cal|P|Hom|LV|0.05|-1.1 to -1|1.7–1.9|75–81
Prehnite–quartz|V|LR17-AH-03|Qz|P? (Isolated)|?|LV|??|-2.2 to -2.0|3.4–3.7|220
Calcite|V|LR17-A-Cal02|Cal|S|Hom|LV (or mono-phase L)|0.05|-0.3 (mostly metastable)|0.21|62–78
^|^|LR17-WH-SD-Ep03|Qz|P|Hom|LV|0.07|-0.4 to -0.2|0.4–0.7|56–72"""
# Epidosite, spilite, brine, vapour. Each central estimate followed by 1 SD.
ELEMENTS="""Li|0.005|0.004|3.1E-4|4.7E-5|0.003|0.003|2.3E-4|–
B|6.6E-4|2.5E-4|9.3E-4|3.3E-4|0.002|0.001|8.9E-5|–
Na|0.439|–|0.396|–|4.195|–|0.231|–
Mg|9.8eE-4|–|0.001|0.001|0.003|0.002|0.008|3.9E−6
Cl|0.599 *|–|0.727 *|–|8.20|–|0.525 *|–
K|0.012|0.004|0.056|0.035|1.68|0.305|0.075|0.014
Ca|0.069|0.021|0.094|0.072|0.245|0.079|0.009|–
Fe|4.0E-6 ^{(Calc.)}|–|0.029|0.023|0.989|0.376|0.082|0.022
Rb|1.3E-5|7.6E-6|7.6E-5|3.9E-5|0.002|0.001|2.0E-4|1.8E-4
Sr|1.3E-4|6.0E-5|9.0E-5|4.1E-5|0.001|0.001|4.2E-5|3.6E-5
Br|0.002|0.001|0.002|0.002|0.032|–|0.004|–
Ba|4.9E-5|2.1E-5|5.8E-5|3.2E-5|0.034|0.025|4.7E-5|–
CO_{2}|n.d.|–|trace|–|trace|–|trace|–"""
ENV={'PC':'Intrusive rock and pockets','CP':'Intrusive pockets','AL':'Lava amygdales',
     'CL':'Lava opening','MS':'Sheeted dikes','DC':'Altered lava voids',
     'EQ':'Epidote and quartz vein','EC':'Altered intrusive pockets','LC':'Lava channel','V':'Vein'}
# Data rows only. Page totals and methods are outside the row count.
GROUPS=[
 ('Magmatic brine',57,'40.7','430–300',2),('Coexisting vapour',4,'2.9','430–300',3),
 ('Spilite fluid',28,'4.2','401–438',9),('Epidosite fluid',27,'3.2','274–294',31)]
LOC={2:'Oman',3:'Cyprus'}
titles=['Melt','Magmatic–hydrothermal','Spilite','Epidosite','Prehnite and quartz',
        'Quartz and hematite ± pyrite','Calcite and quartz']
def thermal():
    prior=[]
    for i,line in enumerate(HEAT.splitlines(),1):
        raw=line.split('|')
        vals=[prior[j] if s=='^' else s for j,s in enumerate(raw)]
        g,k,s,h,o,t,p,v,tm,sal,th=prior=vals
        note={1:'Solid-rich. Compare melt inclusions in Fig. 9D. No salinity.',
              5:'LVH without the printed halite footnote. Retain the unmarked melting field.',
              7:'LVH without the printed halite footnote. Retain the unmarked melting field.',
              9:'§5.3 uses a broader ice-melting interval for chemical reconstruction.',
              14:'Origin and trapping history uncertain. §5.2 reports a broader Th interval.',
              15:'Origin and trapping history uncertain.',
              29:'Keep the Table 4 range. §5.2 also quotes 3.7–3.9 for Platanistasa.',
              36:'Retain 0.21 and the metastability warning. No independent salinity conversion.'}.get(i,'')
        yield dict(row=i,region='Cyprus' if s.endswith('*') else 'Oman',stage=g,context=ENV[k],sample=s,
          host=dict(Qz='Quartz',Cal='Calcite',Ep='Epidote')[h],origin=o,trapping=t,phases=p,vapour_fraction=v,
          melting_C=tm,transition='halite' if '^{1}' in tm else 'unset' if tm=='-' else 'unspecified' if p=='LVH' else 'ice',
          salinity_wt_NaCl_eq=sal,Th_C=th,mode='LVH → LH' if '^{2}' in th else 'LV → L' if th not in ('n.d.','-') else 'unset',
          continued_columns=' '.join(str(j+1) for j,w in enumerate(raw) if w=='^'),note=note,
          source=article+'#t0020',locator=f'Table 4 · data line {i}')

def chemistry():
    for group,(label,n,tds,temp,idx) in enumerate(GROUPS):
        col=(5,7,3,1)[group]
        for j,line in enumerate(ELEMENTS.splitlines(),1):
            parts=line.split('|')
            key=parts[0].replace('CO_{2}','CO2')
            v,sd=parts[col:col+2]
            flag='Reconstructed from inclusion ratios and thermal data'
            if v=='9.8eE-4': flag='Malformed exponent in HTML. Withheld'
            elif key=='Fe' and group==3:flag='Equilibrium at 300 °C. Lowest reported detection limit 7.0E−4'
            elif key=='Cl':flag='Charge balance · starred' if '*' in v else 'Brine chloride · unstarred, see §4.3.6 balance'
            elif key=='CO2':flag='Raman · not detected' if group==3 else 'Raman · trace'
            elif group==1 and key in ('Li','B','Ca','Br','Ba'):flag='Only one vapour inclusion detected this element'
            yield dict(sample=sample,host='Quartz',group=label,count=n,TDS_wt_pct=tds,temperature_C=temp,
               element=key,central=v,one_sd=sd,unit='qualitative' if key=='CO2' else 'mol/kg H2O',
               basis=flag,thermal_context=idx,locator=f'Table 5 · {key} · columns {col+2} and {col+3}',
               source=article+'#t0025')
def stages():
    # The mineral-specific mark on epidote and titanite only applies to one column.
    for line in PHASES.splitlines():
        num,mineral,indices,mark=line.split('|')
        for index in map(int,indices):
            role=mark
            if mark in ('LV4','LV3'):role='LV' if index==int(mark[-1]) else 'present'
            yield dict(region=LOC[int(num)],order_column=index,stage=titles[index-1],mineral=mineral,mark=role,
                locator='Table '+num+' · '+mineral+' · generation '+str(index),
                source=article+('#t0010' if num=='2' else '#t0015'))
def bins():
    # Centre of each stacked segment, original Figure 8 image, 1439 x 667.
    for lo,samples in [(120,[20]),(130,[20,20]),(150,[15,17]),(160,[15]),(200,[15,15]),
                        (210,[20]),(220,[15]),(240,[15,17]),(260,[15])]:
        for s,count in Counter(samples).items():
            yield dict(origin='Primary' if lo<200 else 'Secondary',sample='AS_20_'+str(s),
                bin_start_C=lo,bin_end_C=lo+10,count=count,
                x=round(124+(lo+5)*1286/300),y_first=round(542-(samples.index(s)+.5)*174),
                locator='Fig. 8 · printed p. 11 · PDF 12 · object 2625',source=paper+'#page=12')
def growth():
    descriptions=[
      ('Bani Umar North',sample,'Igneous quartz','Magmatic–hydrothermal quartz','Growth and fracture fills. Melt inclusions precede the brine and vapour pair.','Fig. 9A–E and §5.3','f0045'),
      ('Bani Umar North',sample,'Brine and vapour in quartz','Spilite quartz','The two fluids coexist. Their columns do not represent two successive events.','Fig. 9 and §5.3','f0045'),
      ('Bani Umar North',sample,'Spilite quartz','Epidosite quartz','Generation assignments follow §5.3. Both hydrothermal quartz populations can look dark in cathodoluminescence.','Table 2, Fig. 9 and §5.3','t0010'),
      ('Semail','LR17-WH-SD-Ep03','Quartz in an epidote vein','Calcite overgrowth','The overgrowth has cooler, less saline inclusions. Do not move the quartz-hosted measurements to calcite.','§5.2 · syn-epidosite inclusions',''),
      ('Troodos','Regional scheme','Plagiogranite melt','Magmatic–hydrothermal quartz','The source places brine and vapour in the next generation.','Table 3','t0015'),
      ('Troodos','Regional scheme','Magmatic–hydrothermal quartz','Spilite quartz','Dark quartz follows the brine and vapour stage.','Table 3','t0015'),
      ('Troodos','Regional scheme','Spilite quartz','Epidosite generation','Quartz and epidote share this column. It does not order their growth.','Table 3','t0015'),
      ('Wadi Bani Awf','AS-20-14','Blocky calcite','Calcite in small veins','The veinlets cut the coarser crystals.','Fig. 5a',8),
      ('Wadi Bani Awf','AS-20-20','Twinned blocky calcite','Thin calcite vein network','A local crosscutting order. Same sample number as in Fig. 8 does not assign droplets to this network.','Fig. 5c',8),
      ('Wadi Bani Awf','JA-24-3','Fractured calcite','Opaque iron oxide cement','Fragment cement as described in the caption.','Fig. 5e',8),
      ('Wadi Bani Awf','Interpretation','Calcite 1','Calcite 2','Two mineralizing episodes in the authors’ model. The older attribution is uncertain.','Fig. 9a–b',14),
      ('Wadi Bani Awf','Interpretation','Primary inclusions in calcite 2','Secondary inclusion trails','The younger population was hotter. These are homogenization data.','Figs. 8–9 and §4.7',14)]
    for site,s,a,b,n,loc,t in descriptions:
        yield dict(site=site,sample=s,earlier=a,later=b,limit=n,locator=loc,
            source=paper+'#page='+str(t) if isinstance(t,int) else article+('#'+t if t else ''))
def make():
    parts={k:list(v()) for k,v in dict(thermal=thermal,chemistry=chemistry,stages=stages,bins=bins,growth=growth).items()}
    assert len(parts['thermal'])==37 and len(parts['chemistry'])==52 and sum(r['count'] for r in parts['bins'])==13
    for k,v in parts.items():table('Vugg-Oman-'+k+'.csv',v)
    details=dict(reference=reference,archive=archive,article=article,paper=paper,**parts)
    (OUT/'Vugg-Oman-study.json').write_text(json.dumps(details,indent=1,ensure_ascii=False)+'\n','utf8')
    print({k:len(v) for k,v in parts.items()})
if __name__=='__main__':make()

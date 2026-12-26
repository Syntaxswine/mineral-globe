"""Reconstruct East Slovakian comparison in AGH 225, p. 258. Run from source/occurrences."""
from pathlib import Path
import json,hashlib,statistics
from collections import Counter
from inventory_inputs import INPUTS

FILE='Vugg-Zbudza.json'
# Visual transcription of the scan. Borehole, sample, depth, K/Mg/SO4 g/L(count),
# followed by printed Jänecke percentages. Separate author blocks retain repeated labels.
T1="""P-2 3 513.8 5.3(2) 21.2(4) 11.0(3) 6.4 82.7 10.9
P-2 1 540.3 3.5(2) 16.2(3) 11.9(1) 5.4 79.8 14.8
P-3 6 550.0 8.5(2) 24.5(2) 13.3(2) 8.7 80.3 11.0
P-3 5 571.3 9.8(4) 29.9(2) 14.2(3) 8.3 81.8 9.8
P-3 4 591.6 9.2(3) 27.1(3) 13.6(2) 8.6 81.1 10.3
P-6 12 543.3 9.6(4) 21.8(3) 18.3(4) 10.1 74.1 15.7
P-6 10 546.5 15.1(5) 37.0(2) 16.7(3) 10.2 80.6 9.2
P-6 9 549.8 19.9(4) 37.1(1) 25.1(4) 12.5 74.7 12.8
P-6 8 559.4 8.8(4) 22.0(5) 18.3(3) 9.3 74.9 15.8
P-7 28 539.7 16.7(4) 40.9(3) 26.4(4) 9.8 77.5 12.7
P-7 14 591.0 12.5(4) 24.9(4) 21.2(3) 11.4 72.9 15.7
P-8 18 544.9 9.7(2) 28.0(2) 16.7(3) 8.5 79.5 12.0
P-8 15 590.0 7.6(2) 28.4(2) 13.3(3) 6.9 83.2 9.9
P-8 13 646.4 10.2(3) 29.4(2) 12.3(4) 8.9 82.4 8.7
Ep-2 71 189.5 5.1(2) 13.9(3) 8.7(3) 9.0 78.6 12.4
Ep-2 70 191.8 4.8(2) 13.4(3) 8.8(2) 8.7 78.3 13.0
Ep-2 68 195.5 3.9(2) 13.0(3) 8.5(3) 7.4 79.4 13.1
Ep-2 65 204.5 5.5(2) 16.7(3) 9.1(3) 8.3 80.6 11.1
Ep-2 63 211.5 5.2(2) 12.9(3) 9.4(3) 9.6 76.4 14.1
Ep-2 61 217.5 4.5(3) 11.4(2) 8.3(2) 9.4 76.5 14.1
Ep-2 59 225.8 4.4(3) 13.5(3) 8.6(2) 7.9 79.4 12.8
Ep-2 57 232.0 4.8(2) 12.8(2) 9.0(3) 9.0 77.3 13.7
Ep-2 56 236.4 5.1(2) 12.4(2) 8.8(3) 9.8 76.5 13.7
Ep-2 55 238.4 5.2(2) 13.0(2) 9.8(2) 9.5 76.0 14.5
Ep-2 54 239.2 4.7(2) 12.1(3) 8.6(3) 9.3 76.9 13.8
Ep-2 53 241.0 4.5(2) 13.3(2) 9.7(3) 8.2 77.5 14.3
Ep-2 52 243.5 4.5(3) 12,6(2) 9.6(3) 8.5 76.7 14.8
Ep-2 50 246.0 3.3(2) 11.0(2) 8.2(2) 7.3 78.0 14.7
Ep-2 56 236.4 4.4(3) 17.6(2) 11.7(3) 6.2 80.3 13.5
Ep-2 55 238.4 5.4(3) 17.7(3) 14.0(3) 7.3 77.2 15.5
Ep-2 54 239.2 5.2(4) 17.3(3) 13.7 7.2 77.3 15.5
Zb-1 — 132.0 6.2(3) 22.8(2) 10.3(4) 7.1 83.4 9.5"""
T2="""P-6 29 459.1 5.8-18.2(4) 13.3 11.6
P-6 25 473.5 5.0-15.0(6) 37.8 13.6
P-6 24 480.7 5.8-13.7(5) 40.8 14.2
P-6 20 505.3 9.7-11.4(3) 12.9-17.9(3) 12.8
P-6 12 534.3 5.4-6.1(2) 18.0 4.1-10.2(3)
P-6 10 546.5 4.8-8.9(2) 24.3 7.0-8.6(3)
P-6 9 549.8 3.9-9.4(11) 12.7-25.1(5) 11.3-15.5(5)
P-6 8 559.4 4.7-19.2(3) 17.0 9.7
P-7 34 502.2 10.5-18.8(5) 10.9-33.7(5) 3.2-26.0(4)
P-7 32 526.9 6.1-10.7(3) 30.4 12.4-15.3(2)
P-7 31 533.5 9.6-12.6(3) 26.0 6.1
P-7 29 536.2 3.6 18.9 8.7
P-7 28 539.75 5.4-10.9(9) 19.4-21.5(3) 7.8-14.5(4)
P-7 14 591.0 6.7 33.1 13.2
P-7 13 599.7 3.8-5.5(3) 22.5 12.4"""
T3="""71 169.5 19.0 19.5 19.5 20.0 21.5 21.5 22.0 23.0 23.0 23.5 24.0 24.5 24.5 25.5 25.5 26.0 26.0
70 191.8 16.0 17.5 17.5 18.5 19.0 19.0 19.5
68 195.5 20.5 21.0 21.0 21.0 21.0 22.0 22.0 22.0 23.0 23.0
65 204.5 18.0 19.0 19.0 19.5 19.5 19.5 20.0 20.0 20.0 20.5
63 211.5 17.0 17.0 18.0 18.0 19.5 20.0 20.0 20.5
61 217.5 19.5 20.2 20.0 21.5 21.5 22.0 22,5 22.5 23.0 23.0 23.0 23.0 23.5 23.5 24.0 25.0 25.0 25.0 25.0
59 225.8 18.5 21.0 22.5 22.5 23.0 23.0 23.0
56 236.4 17.5 18.0 18.0 18.0 18.0 19.0 19.0
54 239.2 15.0 15.5 15.5 15.5 16.0 16.0 17.5 17.5 17.5 18.0 18.0 18.5 18.5 19.0 19.0
53 241.0 19.0 19.5 19.5 20.0 20.5 21.0 21.0 21.0 21.5 21.5 22.5 23.0 23.0 23.0 23.5 23.5
52 243.5 19.5 21.5 22.0 22.0 23.5 23.5 23.5 23.5 23.5 24.0 24.0 24.0 24.0
50 246.0 17.5 18.5 18.5 18.5 20.5 20.5 21.5 21.5 21.5 21.5 21.5 22.0 22.5 22.5 22.5 22.5 23.5 24.0"""
AUTHORS=['Galamay et al. (2004)','Galamay & Karoli (1997) via Table 1','Kovalevich & Petrichenko (1997) via Table 1']
def num(s):return float(s.replace(',','.'))
def cell(s):
    field,_,n=s.partition('(')
    values=list(map(num,field.split('-')))
    assert 0<min(values)<=max(values) and values==sorted(values)
    return dict(printed=s,n=int(n[:-1]) if n else None,values=values)
def data():
    from survey_frontiers import digest,url
    sha=digest('sk04.pdf')
    assert sha=='06881f9c25e3ed27e87cac1dd2215fa10c813fc2cd03bdab08417f63044bff70'
    rows=[];thermal=[]
    for t,lines in [(1,T1),(2,T2)]:
        for j,line in enumerate(lines.splitlines(),1):
            well,number,depth,*s=line.split()
            ions=list(map(cell,s[:3]))
            ref=0 if t==2 or j<=14 else (1 if j<=28 else 2)
            rows.append(dict(table=t,row=j,borehole=well,sample=number,depth=depth,authors=AUTHORS[ref],
                             ions=ions,jaenecke=list(map(num,s[3:]))))
    for line in T3.splitlines():
        n,d,*s=line.split()
        thermal.append(dict(sample=n,depth=d,cells=s))
    primary=rows[:32]
    def average(group):
        values=[[c['values'][0] for c in r['ions']]+r['jaenecke'] for r in group]
        return [round(statistics.mean(v),6) for v in zip(*values)]
    scenarios={'All rows':average(primary),'Exclude later block 56–54':average(primary[:28]+primary[-1:]),
               'Exclude first block 56–54':average(primary[:22]+primary[25:])}
    amounts=[x/m for x,m in zip(scenarios['All rows'],[78.1966,24.305,96.06])]
    normalized=[round(x/sum(amounts)*100,6) for x in amounts]
    growth=[
        ['P-8 · 561.6–561.8 m','Fig. 2A','Milky chevron halite','Overlying halite arenites','Superposition. The upper grains could be reworked.'],
        ['P-6 · 559.4 m','Fig. 2B','Chevron axis','Outward growth zones','Cubic inclusions increase in size away from the axis. Compare primary and secondary #8 by depth only.'],
        ['P-6 · 543.3 m','Fig. 2C','Growth bands','Tectonic bending','The figure depth agrees with Table 1. The secondary table gives another depth for #12.'],
        ['P-8 · 636.3 m','Fig. 2D','Zoned chevron','Cross-cutting cracks','Authors connect large irregular secondary inclusions to the cracks.'],
        ['P-6 · 480.7 m','Fig. 2E and p. 271','Primary cubic zoning','Irregular secondary overprint','Compare Table 2 #24 by depth. The figure has no sample ID.'],
        ['Transformed chevrons','p. 271','Cracks or secondary cavities','Gypsum and anhydrite','Association only. No order between the two sulfates or assignment to a specific ion cell.']]
    return dict(rows=rows,thermal=thermal,growth=growth,scenarios=scenarios,normalized=normalized,
        ionOrder=['K⁺','Mg²⁺','SO₄²⁻'],basis='g/L solution · separate primary inclusions · secondary ranges or individual results',
        normalizedBasis='2K, Mg, SO4 (%) · divide unrounded all-row mean by 78.1966, 24.305, 96.06 respectively and close to 100',
        thermalBasis='Ep-2 Table 3, °C, 10 columns per printed line, artificial bubble nucleation',
        later=[7.3,20.2,12.7,8.8,78.6,12.6],sha256=sha,source=url('sk04.pdf'),
        target=INPUTS['poland/agh225.pdf']+'#page=14',target_sha256=hashlib.sha256(Path('poland/agh225.pdf').read_bytes()).hexdigest())
def verify(d):
    assert len(d['rows'])==47 and len(d['thermal'])==12
    assert Counter(t['table'] for t in d['rows'])=={1:32,2:15}
    assert sum(len(t['cells']) for t in d['thermal'])==147
    rr=d['rows'][:32]
    assert len(set((r['borehole'],r['sample'],r['depth']) for r in rr))==29
    assert sum(c['n']==None for r in rr for c in r['ions'])==1 and rr[30]['ions'][2]['n']==None
    assert all(abs(sum(r['jaenecke'])-100)<0.15 for r in rr)
    assert all(len(c['values'])==1 for r in rr for c in r['ions'])
    assert [k for k,v in d['scenarios'].items() if [round(x,1) for x in v[:3]]==d['later'][:3]]==['All rows']
    assert [round(x,1) for x in d['normalized']]==[8.8,78.6,12.5]
    assert [r['sample'] for r in d['thermal'] if not any(t['borehole']=='Ep-2' and t['sample']==r['sample']
                   and t['depth']==r['depth'] for t in rr)]==['71']
    low=[r for r in d['thermal'] if max(map(num,r['cells']))<=20.5]
    # Fig. 3 gives 48/99, without identifying samples. This explicit split gives 47/100.
    assert len(low)==5 and sum(len(r['cells']) for r in low)==47
def sources(d):
    from solotvyno import page
    assert 'Zbudza (32) 7.3 20.2 12.7 8.8 78.6 12.6' in page('agh225.pdf',14)
    assert d==data()
if __name__=='__main__':
    d=data()
    verify(d);sources(d)
    Path('../../'+FILE).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    print(d['scenarios'],d['normalized'])

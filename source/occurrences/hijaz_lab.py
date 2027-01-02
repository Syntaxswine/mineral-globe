"""Two readings of JICA's Saudi Arabia study. Rows here follow the scans including conflicts.
Inclusion numbers locally duplicated, so the host sample, PDF page and row must travel with them.
"""
from statistics import mean,stdev
import math
# Phase 1 Appendix 2. Each token is size, shape (i/e/r), optional phase (l/g),
# then Th in Celsius, positive depression and reported salinity as available.
# The table prints mm in its size header. Do not use these as scaled lengths.
phase="""6 9022006 006- 1 5il:-:13.3:14.4 5il:-:11.6:12.3
6 9030102 102- 1 5il:-:11.8:12.5 5il:-:11.7:12.4 4el:-:11.1:11.7
6 9030103 102- 1 3il:-:7.6:6.8 5il:-:7.7:7.0 3e:183:6.4:4.9 3i:190:6.4:4.9 4i:220:7.7:7.0 5e:179:7.6:6.8 3i:240:7.1:6.0 5i:243:8.0:7.3 4e:139:6.7:5.4 4e:172 2i:174 4i:184:7.6:6.8 5i:202:6.9:5.7
7 9022501 501- 1 8il:-:12.6:13.5 5il:-:12.5:13.4 5il:-:12.3:13.1 2e:175 3e:147
7 9022505 505.1.1- 1 4i:171:17.2:18.4 3i:181:12.0:12.8 4i:147:11.7:12.4 4i:150:14.2:15.3 3e:164 3i:158 8i:191 3i:165 3i:156 4i:158
7 9022402 402.1.1- 1 8i:154:0.9:1.5 3e:150 3i:150 5i:152 4e:173 4i:167
7 9022402 402.1.2- 1 8i:172:5.3:3.1
8 9022402 402.1.2- 2 3e:150 3e:150 3e:152 5i:152 4i:179
8 9022402 402.1. 3 9il:-:5.5:3.4
8 9022402 402.1.4- 1 6i:152:5.9:4.1 5i:180:5.7:3.8 3i:152 4e:150 3i:150 4i:175 5i:156 5i:181
8 9022403 403.1.1- 1 6i:162:6.1:4.4 6i:176:5.9:4.1 5e:149 5i:149 3e:156 3i:157 3e:158 8i:176
8 9022403 403.1.2- 1 9i:167:6.1:4.4 4i:164:6.4:4.9
9 9022403 403.1.2- 3 4i:191:5.8:3.9 3i:156 3i:179 3i:163
9 9022403 403.1.3- 1 5i:154 3i:152 5i:184 4i:159 5i:163
9 9022406 406.1.1- 1 8e:150:6.7:5.4 4i:138:6.6:5.2 4e:135:6.7:5.4 7i:139:6.5:5.1 3i:134 4e:139 5i:138 5i:134
9 9022406 406.1.2- 1 4e:147:6.8:5.6 5e:132:5.6:3.6 4i:148 5i:156 3i:132 4i:147
9 9022406 406.1.3- 1 5e:152
10 9022406 406.1.3- 2 4i:175 5i:157 7i:153 3e:159 3i:150 10i:153 3i:156 5i:175
10 9021402 402- 1 10il:-:3.8:0.5
10 9021404 404- 1 3e:81 3e:90
10 9030309 309-1- 1 100r:-:0.0:0.1 12rg:-:0.1:0.3 14i:-:0.0:0.1 11i:-:0.3:0.4 20i:-:0.0:0.1
10 9030309 309-1-6. 1 8i:220 8i:213 5i:192 5i:198
11 9030309 309-1-6. 5 6i:196 7i:219 4i:185 3i:174 3i:174
11 9030309 309-1-7. 1 5i:198 4i:177 4i:233
11 9030308 308- 1 15i:183:0.5:0.8 20i:181:0.4:0.6 10i:147 20i:276:0.5:0.8 10i:275:0.6:1 10i:154:0.6:1 20i:203:0.5:0.8 20i:196:0.5:0.8 10i:233:0.6:1 10i:235:0.7:1.2 15i:275:0.6:1 10i:202:0.6:1 10i:276:0.7:1.2 10i:272:0.7:1.2 15i:210:0.6:1
12 9030307 307- 1 10i:264 7i:308 10e:309 5i:309 7i:228:5.0:7.9 6i:216:4.5:7.1 20i:282:7.3:10.9 15i:300:5.7:8.8 4i:228 10i:224 6i:111 2e:189 13i:290:4.2:6.7 10i:293 12i:294 10i:265 4i:261 18i:262 10i:256 9i:257 7e:283 5e:285
12 9030301 301- 1 10e:>430:3.7:6"""
# 2001 Appendix 4. Numbers transcribed independently from the consolidated table.
summary="""9030307|Jabal Sayid · stockpile|Silicified ore|22 111 309 260 47|5 0.7 10.9 8.3 1.7
9030308|Mahd adh Dhahab|988mL chalcopyrite–sphalerite quartz vein|15 147 276 221 46|14 0.6 1.2 0.9 0.2
9030309|Mahd adh Dhahab|Quartz vein|12 174 233 198 19|5 0.1 0.4 0.2 0.2
9022006|Umm ad Damar|Quartz vein|0|2 12.3 14.4 13.3 1.5
9030102|North · West Hill|Gossan|0|3 11.7 12.5 12.2 0.4
9030103|North · West Hill|Quartz vein|11 172 240 193 31|11 4.9 7.3 6.2 0.9
9030301|North · Southeast Hill|Sulfide veinlet, UAD-6 no. 17|1 >430|1 6.0
9022501|North · Southeast Extension|Quartz vein|2 147 175 161 20|3 13.1 13.5 13.4 0.2
9022505|North · Southeast Extension|Silicified ore|10 147 191 164 14|4 12.4 18.4 14.7 2.8
9022402|South|Silicified rock|20 150 181 160 12|5 1.5 4.1 3.2 1.0
9022403|South|Quartz and hematite veinlet rock|19 149 191 164 12|5 3.9 4.9 4.4 0.4
9022406|South|Silicified ore|23 132 175 148 12|6 3.6 5.6 5.0 0.7
9021402|South · Southeast Extension|Quartz vein|0|1 0.5
9021404|South · Southeast Extension|Quartz vein|2 81 90 85 6|0"""

# Row centre in PDF points along the printed table, upright after rotating 90°.
# Initial x of each inclusion group in native page coordinates, then row pitch.
centres=[121,177,246,146,242,409,492,89,158,171,310,420,141,196,293,403,486,92,234,280,336,405,138,207,276,116,445]
def assay_tables(table):
 from collections import Counter
 import re
 a=[];counts=Counter()
 for x,line in zip(centres,phase.splitlines(),strict=True):
  page,k,pre,start,*tokens=line.split()
  for j,t in enumerate(tokens):
   value,th,*ice=t.split(':')
   num=pre+str(int(start)+j)
   sample='K'+k
   counts[page]+=1
   size,s,kind=re.fullmatch(r'(\d+)([ier])([lg]?)',value).groups()
   remark={'9030301':'Necking down?', '9021404':'Liquid CO₂?', '9030309':'Gas disappeared after cooling' if ice else 'Too small for salinity (see continuation p. 11)'}.get(k,'')
   a.append(dict(sample=sample,inclusion=num,page=page,row=counts[page],x_pt=round(x+13.8*j),
    host='quartz',size_as_printed=size,shape={'i':'irregular','e':'elliptical','r':'rectangular'}[s],
    fluid={'l':'liquid only','g':'gas-rich two-phase','':'liquid-rich two-phase'}[kind],
    Th_C=th if th!='-'else '',ice_below_0_C=ice[0]if ice else '',NaCl_eq_wt_pct=ice[1]if ice else '',
    pair='bound'if th.startswith('>')else 'yes'if ice and th.isdigit()else '',remark=remark))
 assert len(set((r['sample'],r['inclusion'])for r in a))==len(a)
 table('inclusions',a)
 b=[];checks=[]
 for i,line in enumerate(summary.splitlines(),1):
  k,locality,matrix,ts,ss=line.split('|')
  sample='K'+k
  group=[r for r in a if r['sample']==sample]
  assert group
  note={'9030307':'Stockpile. The five rows give 6.7–10.9. Both summary tables start at 0.7.',
   '9030103':'102-8 and 102-9 extend both ends of the reported temperature interval. The prefix 102 also occurs in the gossan.',
   '9030301':'Possible necking. UAD-6 no. 17 is not linked to MJSU-6.',
   '9030308':'988 m level. The two Mahd sample means in the tables differ from the narrative.',
   '9030309':'No pair. Cooling removed the gas phase in one set and the other set lacks salinities.',
   '9021404':'Liquid CO₂ is a question in the source.',
   '9022006':'Only Umm ad Damar in this table. No subarea assigned.'}.get(k,'')
  b.append(dict(sample=sample,area=locality,matrix=matrix,summary_row=i,th=ts,salt=ss,
   readings=len(group),pairs=sum(r['pair']=='yes'for r in group),note=note))
  for col,printed,eps in [('Th_C',ts,.5),('NaCl_eq_wt_pct',ss,.05)]:
   arr=[r[col]for r in group if r[col]]
   report=printed.split()
   assert len(arr)==int(report[0])
   if len(arr)<2:
    assert report[1:]==arr or (len(arr)==1 and float(arr[0])==float(report[1]))
    calc=[len(arr)]+arr
   else:
    z=list(map(float,arr))
    calc=[len(z),min(z),max(z),mean(z),stdev(z)]
   for label,value,stated in zip(('n','low','high','mean','sd'),calc,report):
    status='agrees'
    if str(value)!=stated:
     e=abs(float(value)-float(stated))
     if label in ('mean','sd'):
      if e>eps+1e-8:status='check precision'
      elif abs(e-eps)<1e-8:status='rounding tie'
     elif e>1e-8:status='range conflict'
    checks.append(dict(sample=sample,column=col,stat=label,summary=stated,
      appendix=round(value,6)if isinstance(value,float)else value,status=status))
 assert sum(r['readings']for r in b)==len(a)
 table('samples',b);table('checks',checks)
 return a,b,checks

# Table 3, physical order. A dash means no value. Duplicate 69122 is intentional.
first="""97896 9.96 8.26 -6.67 -
105177 11.66 - - -
105426 11.15 11.83 -7.08 -
110286 8.91 9.36 -6.56 -
110356 8.85 19.60 -5.66 -
69079 10.19 15.24 -6.99 -
64026 10.31 - - -
69070 9.36 - - -
69026 2.59 - - -65
97668 7.22 - - -66
69169 - 11.95 -6.46 -
69122 - 14.45 -6.27 -
64033 - 15.74 -7.43 -
69122 - 16.42 -6.48 -
64032 - 14.34 -6.41 -
64105 - 15.66 -7.58 -75
64120 - - - -39"""
second="""97896 9.96 8.26 -6.67 -
105177 11.66 - - -
105426 11.15 11.83 -7.08 -
110286 8.91 9.36 -6.56 -
110356 8.85 19.60 -5.66 -
69079 10.19 15.24 -6.99 -
64026 10.31 - - -
69070 9.36 - - -
69026 2.59 - - -65
97668 7.22 - - -66
69169 - 11.95 -6.46 -
69122 - 14.45 -6.27 -
64033 - 15.74 -7.43 -
69122 - 16.42 -6.48 -
64032 - 14.34 -6.41 -
64105 15.66 - -7.58 -75
64120 - - - -39"""
stages="""SA-1|4|10.3|Barren N-trending quartz on ridge
SA-2|2 or 3|11.1|Hill above mill, large vein with Cu sulfides and secondary minerals
S-1-A|3|8.5|150 ft level, brecciated second assemblage cut by stage 3
S-4-A|2|9.7|Dump, chlorite–chalcopyrite–sphalerite with quartz
S-4-A|3|10.0|Dump, transition to vuggy quartz and calcite
C-14-A|1|10.7|Drive 1, milky quartz with minor chlorite and sulfides
C-14-B|4|9.4|Drive 1, crosscutting quartz
R-1-81A|1|9.5|Vein 6, multiple generations
R-1-81A|2|9.4|Vein 6, multiple generations
R-1-81B|2|10.1|Vein 6, white quartz, chlorite selvage and sulfides
R-1-81B|3|11.0|Vein 6, late pink crystals
R-2-81|2|10.5|Vein 6, hematite-rich quartz
R-2-81|3|10.0|Vein 6, cutting quartz
R-5-81|4|10.0|Decline, barren quartz
R-6-81|2 or 3|9.0|Decline, sulfide-bearing quartz"""
thermal="""SA-1 - 110–125
SA-2 - 125–154
R-1-81B 2 160
R-1-81A 1 208
R-1-81A 2 195–238
R-2-81 - 135
R-5-81 - none
R-6-81 - 171–180"""
bars="""Quartz|250 378 410 459 656
Red K-feldspar|281 441 470
Chlorite|317 378 406 503 541
Pyrite|349 373 409 507 576
Chalcopyrite|382 480 530 587 634
Sphalerite|415 475 505 560 599
Galena|447 478 508 558 599
Tetrahedrite|496 569 599
Argentite|529 583 606
Pyrargyrite? or polybasite?|560 576 594
Carbonates|593 619 678
Native gold|624 413 426 592 625
Native silver|657 593 626
Telluride|692 608 626"""
def mahd(table):
 edits=[]
 for i,(a,b)in enumerate(zip(first.splitlines(),second.splitlines(),strict=True),1):
  k,*s=a.split();key,*t=b.split()
  assert k==key and len(s)==len(t)==4
  diff=[col for j,col in enumerate(['δ18O q','δ18O c','δ13C c','δD'])if s[j]!=t[j]]
  kind=('Vein quartz and carbonate'if i<=6 else 'Microcline'if i<=8 else 'Chlorite'if i<=10 else 'Carbonate'if i<=15 else 'Quartz · inclusion water δD')
  edits.append(dict(row=i,sample=k,material=kind,of78=' '.join(s),of79=' '.join(t),changed=', '.join(diff),
    water_D_per_mil=t[3]if i>15 else '',Th_C={'64105':'171–278','64120':'151'}.get(k,'')))
 table('editions',edits)
 oxygen=[];links=[]
 for i,line in enumerate(stages.splitlines(),1):
  k,stage,v,n=line.split('|')
  oxygen.append(dict(ordinal=i,sample=k,stage=stage,quartz_O18_SMOW_per_mil=v,context=n))
 for i,line in enumerate(thermal.splitlines(),1):
  k,s,v=line.split()
  candidates=[x for x in oxygen if x['sample']==k and s in ('-',x['stage'])]
  assert candidates
  verdict='No workable inclusions'if v=='none'else 'Two possible stages'if len(candidates)>1 else 'Same sample only'if s=='-'else 'Explicit stage'
  links.append(dict(row=i,sample=k,stage=s,Th_C=v,ordinals=' '.join(str(x['ordinal'])for x in candidates),relation=verdict))
 table('oxygen',oxygen);table('thermal',links)
 traces=[]
 for i,line in enumerate(bars.splitlines(),1):
  name,loc=line.split('|')
  y,*xs=loc.split()
  for j in range(0,len(xs),2):traces.append(dict(row=i,name=name,y=y,segment=j//2+1,left=xs[j],right=xs[j+1]))
 table('bars',traces)
 table('growth',[dict(source=s,page=p,locator=k,reading=t)for s,p,k,t in [
 ('gold78',27,'Fractures','Chalcopyrite replaces fractured early pyrite locally.'),
 ('gold78',27,'Alteration','Covellite and malachite occur as alteration products of chalcopyrite and tetrahedrite.'),
 ('gold78',31,'Carbonates','Authors place carbonate after most quartz. Coexistence alone cannot establish equilibrium.'),
 ('mahd',17,'Veinlet','Gold-bearing quartz cuts an earlier quartz–chlorite assemblage.'),
 ('mahd',17,'Interpretation','The authors infer free gold later than tellurides here. The inference does not date all gold.'),
 ('mahd',18,'Supergene','Bornite, chalcocite and covellite coat chalcopyrite.'),
 ('mahd',21,'Table 4 · S-1-A','Stage 3 quartz cuts a brecciated stage 2 assemblage.'),
 ('mahd',21,'Table 4 · S-4-A','Stage 2 grades into vuggy stage 3 quartz and calcite in a dump specimen.'),
 ('mahd',21,'Table 4 · C-14','Stage 4 quartz cuts milky quartz.'),
 ('mahd',21,'Table 4 · R-2-81','Stage 3 quartz cuts hematite-rich stage 2 material. The 135 °C entry has no stage.')]])

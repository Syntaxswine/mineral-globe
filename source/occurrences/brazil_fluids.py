"""Separate summary panels, statistics and leachates. Source order is preserved."""
import re
from pathlib import Path

import pypdfium2 as pdf

from inventory_inputs import INPUTS

LD='10.1016/j.oregeorev.2015.08.009'
CD='10.1007/s00126-019-00941-0'
L='SGB-70835'
C='SGB-12331'

# UFMG Kresse thesis PDF p.53 ESM_5. Original table is a 1202 x 820 raster.
# Spaces within sample IDs encoded as "~". FIA / N / salinity carry a unique
# span key when the drawing merges rows. Do not add N across those rows.
COLS='Na Mg K Ca Mn Fe Cu Zn Sr Ag Ba Pb'.split()
ESM5="""009_7~2a 16100 5480 8440 535 34 670 669 - 75 17 25 173
009_7~2b 16600 4260 7980 4620 54 482 1630 746 88 10 19 261
009_7~2c 19500 4920 6900 2940 - 314 1060 637 178 30 16 208
009_7~2d 18400 2640 7590 5720 111 788 644 427 168 34 38 166
009_7~3b 9800 1630 4300 3520 34 590 294 793 60 8 24 154
009_7~3c 9130 1080 6340 2660 33 762 451 472 91 15 28 147
009_7~3e 4250 900 3020 1440 61 218 312 292 11 9 11 62
007_2~1a 13200 11300 - - 334 - - - 508 - 226 -
007_2~1 13800 7500 3730 - 140 - - - 345 - 209 -
007_2~1b 10200 3900 4240 7060 194 - - - 143 - 79 -
007_2~3a 10400 4670 3940 5470 74 210 382 - 199 - 122 403
007_2~3b 7800 5230 6970 4810 124 - 621 - 58 10 73 348
007_2~3c 10600 4890 4890 4740 181 - - - 63 18 60 575
FICU1~4a 10400 3480 4040 5700 190 731 642 1630 40 64 45 361
FICU1~4b 19000 2300 7060 3890 103 1330 1100 - 67 31 47 1120
FICU1~4c 9260 2490 4880 8060 116 277 350 1450 69 38 34 323
FICU1~3a 5400 650 3030 1270 28 385 256 463 17 12 11 287
FICU1~3b 5230 667 3640 1050 33 526 281 - 13 12 9 347
FICU1~3c 16300 2660 8110 5840 107 1130 948 - 40 27 46 829
FICU1~4d 8420 2780 6300 3860 204 - 534 - 6 - 7 -
FICU1~4e 9630 3230 4410 3720 90 599 414 - 218 7 48 286
FICU1~2a 8470 1420 4700 4050 39 280 355 36 81 25 62 2
FICU1~2b 8710 1620 3670 3820 75 464 599 - 148 14 73 318
FICU1~2c 9500 1330 3180 3970 179 - 673 - 98 - 85 496
FICU1~1a 8520 2290 4660 2380 327 55 488 350 179 - 107 153
FICU1~1b 8180 1610 4840 3210 211 - 339 608 243 39 78 154
FICU1~1c 9760 2730 3190 1870 109 670 228 581 140 - 41 188
FICU1~1d 11800 2730 3920 3220 232 686 646 142 228 34 76 312
FICU1~1e 10600 2410 4920 4710 335 286 - 235 191 32 64 185
FICU1~1 21500 9400 6310 5930 387 - 1020 588 456 49 327 314
FICU1~1f 20600 6040 10800 6570 526 - 441 851 259 31 249 192
QZL~1a 15900 1390 3550 2540 113 112 280 173 150 21 36 298
QZL~1b 16800 1540 3260 1740 63 106 286 375 169 19 40 152
QZL_2a 19100 1790 4310 3950 139 348 503 714 295 24 115 209
QZL~3a 25800 1910 1670 1000 17 232 - 242 342 9 93 68
QZL~3b 17700 1650 3790 6450 153 - 112 865 150 22 52 483
QZL_3c 19700 329 6720 2750 243 618 - 573 105 25 66 302
QZL~3d 21000 1090 2940 4890 118 285 452 242 191 12 38 142
QZL~3 5500 698 2090 1750 64 733 434 977 83 9 41 163
QZL_3f 5140 645 2670 2080 83 852 545 190 78 22 30 214"""

def expand(blocks):
    """Expand printed cells for lookup, retaining the original row span."""
    result=[]
    for token in blocks.split():
        v,_,n=token.partition('*')
        n=int(n or '1')
        i=len(result)+1
        result.extend([(v,str(i) if n==1 else f'{i}-{i+n-1}')]*n)
    assert len(result)==40
    return result

def page(file,n):
    with pdf.PdfDocument(Path('brazil')/file) as doc:
        return doc[n-1].get_textpage().get_text_bounded().splitlines()

def source(file,n):
    f='brazil/'+file
    return dict(file=f,page=n,url=INPUTS[f]+'#page='+str(n),article_doi=LD if file=='lamego.pdf' else CD)

def assays():
    data=[]
    def add(site,file,p,table,row,sample,vein,host,kind,method,stat,cols,values,
            fia='',count='',salt='',spans='',context=''):
        a=dict(key=f'{table}-{row:02}',site=site,table=table,row_or_col=row,sample=sample,
               vein=vein,quartz=host,fluid=kind,fia=fia,n=count,salinity_wt_pct_NaCl_eq=salt,
               shared_rows=spans,method=method,statistic=stat,context=context,**source(file,p))
        assert len(cols)==len(values)
        data.append((a,dict(zip(cols,values))))
    fia=expand('8C*4 8B*2 8A 9 11A 11B 11C 11D 11E 4A 4C 4D 5A*2 5B 3*2 2A 2B 2C 2D 2E 2F 2G1 2G2 1*2 12A 14 16B 18*4 19*2')
    nn=expand('4*4 3*2 3 4 5 2 4 6 5 3 4 3 3*2 3 7*2 2 4 4 2 4 4 3 4 4 3 5 8 5 2 3 3 2 2*2')
    sal=expand('9.3*4 5.4*2 2.7 5.0–8.5 4.5–6.6*2 4.8–8.0 6.6*2 6.6 9.2 6.5–10.1 3.0–3.6*2 9.2 5.5–8.5*2 4.9 6.2 5.0 6.1 6.1 4.9–5.7 6.1*2 11.8*2 6.2 6.2 8.2 6.4–9.6*4 2.5–3.6*2')
    laser='LA-ICP-MS'
    for i,line in enumerate(ESM5.splitlines()):
        sample,*values=line.split()
        vein='V1' if i<7 else 'V2' if i<13 else 'V3' if i<31 else 'V4'
        host='Qz1' if i<7 or 29<=i<31 else 'Qz2' if i<13 or 19<=i<29 else 'Qz3' if i<19 else 'Qz5'
        fluid='aqueous–carbonic' if i<4 or i in (14,15) else 'aqueous'
        spans=' · '.join(k+' '+arr[i][1] for k,arr in [('FIA',fia),('N',nn),('salinity',sal)] if '-' in arr[i][1])
        add(C,'kressephd.pdf',53,'ESM5',i+1,sample.replace('~',' '),vein,host,fluid,laser,
            'average',COLS,values,fia[i][0],nn[i][0],sal[i][0],spans,'VQZ · andesite')
    for line in page('kressephd.pdf',52):
        t=line.split()
        if len(t)==5 and t[1].startswith('V'):
            sample,vein,host,group,n=t
        elif len(t)==6 and t[0] in ('Min','Max','Mean','Median'):
            add(C,'kressephd.pdf',52,'ESM4',len(data)-39,sample,vein,host,'aqueous',laser,
                t[0],['Na','K','Fe','As','Au'],t[1:],group,n[3:-1],context='VQZ · separate As/Au panel')
    assert len(data)==52
    def extract(file,p):
        return [s.split() for s in page(file,p) if re.match(r'^(?:\d+-\d+ )?I[AB] \d+ ',s)]
    journal=extract('lamego.pdf',14)
    proof=extract('lamegoms.pdf',63)
    assert len(journal)==len(proof)==17
    for row,(tokens,other) in enumerate(zip(journal,proof),1):
        t=[v.replace(',','').replace('–','-') for v in tokens]
        assert t==[v.replace(',','.') for v in other]
        if t[0] not in ('IA','IB'):sample=t.pop(0)
        kind,n,salt,*v=t
        vein={'9-8':'V1','11-3':'V2','11-7':'V2','9-7':'V3','11-2':'V3'}[sample]
        wall='banded iron formation' if sample in ('9-8','11-3') else 'carbonaceous phyllite'
        args=[row,sample,vein,'Qtz I' if kind=='IA' else 'Qtz II',kind+' · pseudosecondary',laser,'panel summary']
        add(L,'lamego.pdf',14,'T4A',*args,'Na K Ca Mg Mn Fe Cu Zn Sr Ag Ba Pb Li'.split(),v[:13],
            count=n,salt=salt,context=wall)
        if len(v)==18:
            add(L,'lamego.pdf',14,'T4B',*args,['As','Ag','Sb','Au'],v[14:],count=v[13],salt=salt,context=wall)
        else:assert v[13:]==['-']*4
    assert len(data)==78
    # Table 6 leachate columns. The paper includes duplicates without identifying pairs.
    keys=['Na','K','Li','Cl','Br','SO4']
    cols={}
    for line in page('cuiaba.pdf',34):
        t=line.split()
        if len(t)==10 and t[0] in keys:cols[t[0]]=t[1:]
    for i in range(9):
        vein,host=(
            ('V1','Qz1') if i<3 else ('V2','Qz2') if i<5 else ('V3','Qz3') if i<7 else ('V4','Qz5'))
        add(C,'cuiaba.pdf',34,'T6',i+1,'',vein,host,'mixed populations possible',
            'crush leach · IC anions / AES cations','extract',keys,[cols[k][i] for k in keys],
            context='7 mL extraction · unknown fluid volume')
    return data

def history():
    events=[
      (L,8,'§5 · sulfide sequence','pyrrhotite','pyrite','relict cores','Pyrrhotite survives inside pyrite in mineralized veins.'),
      (L,8,'§5 · sulfide sequence','pyrite','arsenical pyrite','rim development','The authors describe As enrichment and alteration rims.'),
      (L,8,'§5 · sulfide sequence','arsenical pyrite','arsenopyrite','author sequence','Euhedral arsenopyrite ends the reported succession.'),
      (L,8,'§5 · Fig. 5C discussion','arsenical pyrite','gold','pore fill','Gold occupies pores. This local texture leaves its order against arsenopyrite open.'),
      (L,15,'§9.1 · see also p. 8 §6.1','smoky Qtz I','milky Qtz II','recrystallization','Progressive deformation transforms existing quartz. Compare IA in Qtz I and IB in Qtz II.'),
      (C,8,'lines 215–220','V1 shear veins','V2 extension veins','mutual crosscutting','Both orders occur. Keep the two families unordered.'),
      (C,9,'lines 230–234','Qz1','Qz2','replacement','Finer Qz2 consumes smoky Qz1 at grain boundaries.'),
      (C,9,'lines 234–236','Qz3','Qz4','local transformation','Clear euhedral Qz3 locally changes to granoblastic Qz4. No Qz4 assay assigned.'),
      (C,9,'lines 224–228','V4 · Qz5','carbonate and local sulfides','late assemblage','The authors group ankerite, calcite and locally pyrrhotite and pyrite with Qz5. Internal order unknown.')]
    return [dict(site=site,locator=loc,a=a,b=b,relation=rel,ordered='yes' if i<5 or i in (6,7) else 'no',
            reading=note,**source('lamego.pdf' if site==L else 'cuiaba.pdf',p))
            for i,(site,p,loc,a,b,rel,note) in enumerate(events)]

def studies(table):
    groups=assays()
    growth=history()
    rows=[]
    for meta,cells in groups:
        t=meta['table']
        for k,value in cells.items():
            unit='ppb extract' if t=='T6' else 'wt%' if t=='ESM4' and k in ('Na','K','Fe') else 'ppm'
            flag=''
            if value=='-':flag='below detection or unmeasured' if t.startswith('T4') else 'dash unexplained'
            elif value=='n.d.':flag='not detected'
            elif k=='Na' and t!='T6':flag='salinity dependent'
            rows.append(dict(**meta,element=k,reported=value,unit=unit,
                numeric='' if value in ('-','n.d.') else value.replace(',','.'),qualifier=flag))
    table('Vugg-Brazil-inclusions.csv',rows)
    table('Vugg-Brazil-growth.csv',growth)
    return dict(groups=groups,growth=growth)

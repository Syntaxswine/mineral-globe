"""Vasilkovskoye • Khomenko et al. 2016, DOI 10.15372/GiG20161206."""
from turgai import D,sha,page,url,pack,fingerprint
import re
def evidence(n,locator):
    return dict(site='KTG-6',pdf=n,locator='p.'+str(2191+n)+' · '+locator,
        file='vas.pdf',url=url('vas.pdf')+'#page='+str(n),sha256=fingerprint('vas.pdf'),
        text_sha256=sha(page('vas.pdf',n).encode()))
def source(n):return page('vas.pdf',n)
def host(color):return 'Grey quartz IIa' if color=='g' else 'White quartz IIb'
def icp():
    t=source(9).split('Элемент ')[1]
    depths=re.findall(r'\(([\d.]+)\)',t[:t.index(' La ')])
    assert len(depths)==10 and 'мг/т' in source(9)
    labels='La Ce Pr Nd Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Th Eu* Eu/Eu* La/Yb Eu/Sm La-Nd Sm-Ho Er-Lu'.split()
    cells=t[t.index(' La '):].split(' П р и')[0].replace(', %','').split()
    for i,k in enumerate(labels):
        assert cells.pop(0)==k
        for j,d in enumerate(depths):
            raw=cells.pop(0);float(raw)
            yield dict(id=f'V2-{i+1}-{j+1}',well=1673,depth_m=d,host=host('g' if j<5 else 'w'),
                method='ICP-MS · fluid by depth',field=k,value=raw,unit='mg/t' if i<16 else ('ratio' if i<19 else '%'),
                basis='reported element' if i<15 else 'calculated field',**evidence(9,f'T2 · {k} · column {j+1} ({d} m)'))
    assert not cells
def gas():
    t=source(10).split(' П р и')[0].split('Скв. ')[1:]
    assert len(t)==3
    i=0
    for block,well,c,count in zip(t,(1673,1673,1524),'gww',(28,9,7)):
        header,rows=block.split('II-'+('а' if c=='g' else 'б')+' ')
        assert header.startswith(str(well)) and len(rows.split())==8*count
        a=rows.split()
        for j in range(count):
            i+=1
            d,co,h2o,ch,total,fraction,ratio,au=a[j*8:j*8+8]
            delta=round(float(total)-sum(map(float,(co,h2o,ch))),2)
            yield dict(id=f'V3-{i}',well=well,depth_m=d,host=host(c),method='Gas chromatography · 300 mg charge · 600 °C',
                co2_mg_kg=co,h2o_mg_kg=h2o,ch4_mg_kg=ch,reported_total_mg_kg=total,total_minus_sum=delta,
                co2_fraction=fraction,co2_ch4=ratio,fire_assay_Au_g_t=au,**evidence(10,f'T3 · {well} · row {j+1} in block · {d} m'))
def raman():
    blocks=[(11,'g','424:5 425:5 550:5 588:4 607:5 645:6 695:5 705.2:4 710:6 719:6 730.3:5'),
        (12,'g','730.5:6 733.7:4 744.4:5 765.5:7'),(12,'w','93:2 246:3')]
    i=0
    for n,c,index in blocks:
        text=source(n).split(' П р и')[0]
        if n==11:text=text.split('кварц II-а ')[1]
        elif c=='g':text=text.split('N2 730.5')[1].split('Скв.')[0];text='730.5'+text
        else:text=text.split('кварц II-б ')[1]
        a=text.split()
        phase=''
        for group in index.split():
            d,count=group.split(':')
            assert a.pop(0)==d
            for seq in range(1,int(count)+1):
                i+=1
                id_,melt,th,symbol,co,ch,n2,ratio=a[:8];a=a[8:]
                assert int(id_)==seq
                if symbol!='»':phase={'Ж':'Liquid','Г':'Gas','ГЖ':'Critical','—':''}[symbol]
                else:assert phase
                total=round(sum(map(float,(co,ch,n2))),2)
                yield dict(id=f'V4-{i}',well=1673,depth_m=d,host=host(c),inclusion=seq,
                    method='Raman · individual gas',co2_mol_pct=co,ch4_mol_pct=ch,n2_mol_pct=n2,
                    sum_pct=total,co2_ch4=ratio,co2_melt_C=melt,co2_hom_C=th,phase=phase,symbol=symbol,
                    **evidence(n,f'T4 · {d} m · inclusion {seq}'))
        assert not a
def grid(n):
 import pypdfium2 as pdf
 with pdf.PdfDocument(str(D/'vas.pdf'))as p:
  pg=p[n-1];txt=pg.get_textpage();data=[]
  for i in range(txt.count_chars()):
   c=txt.get_text_range(i,1)
   if c.strip():
    l,b,r,t=txt.get_charbox(i)
    data.append((round((l+r)/2,1),round((b+t)/2,1),c))
  txt.close();pg.close()
 return data

def thermal():
    # Table 1 rotates 90 degrees. Group the original glyphs by depth baseline
    # before splitting columns. PDF text alone fuses pressure and next depth.
    from bisect import bisect
    edges=[95,146,200,262,326,387,446,509,572,629,692]
    fields='depth_m total_hom_C mode crystal_C eutectic_C ice_melt_C NaCl_eq_wt_pct gas_melt_C gas_hom_C gas_mode density_g_cm3 pressure_kbar'.split()
    i=0
    for n in (7,8):
        glyphs=grid(n)
        lines=sorted({round(x) for x,y,c in glyphs if 58<y<91 and c.isdigit() and x>(125 if n==7 else 54)})
        centers=[x for j,x in enumerate(lines)if not j or x-lines[j-1]>5]
        assert len(centers)==(28 if n==7 else 27),centers
        for j,x in enumerate(centers,1):
            i+=1; cells=['']*12
            for x1,y,c in sorted(glyphs,key=lambda v:v[1]):
                if abs(x1-x)<=4.7 and 56<y<750:cells[bisect(edges,y)]+=c
            assert all(cells),cells
            if n==7 or j<=4:well,mineral=1673,host('g')
            elif j<=8:well,mineral=1673,host('w')
            elif j<=15:well,mineral=1524,host('w')
            elif j<=18:well,mineral=1673,'Quartz III'
            elif j<=23:well,mineral=1524,'Fluorite'
            else:well,mineral=(1673 if j<=25 else 1524),'Calcite'
            yield dict(id=f'V1-{i}',well=well,host=mineral,
                assignment='Inferred from depth reset and pp.2197,2200. Missing block heading.' if n==8 and 5<=j<=8 else 'Table heading or continuation',
                **dict(zip(fields,cells)),**evidence(n,'T1 · page data row '+str(j)))

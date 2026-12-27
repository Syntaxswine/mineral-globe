"""Xianglin supplement, Raman and growth chart. Sakmara ranges stay at sample level."""
from paro import D,sha,pack,cite,url
from collections import Counter
import io,zipfile,statistics
import openpyxl
X='xiang.pdf'
U='ur.pdf'
B='x-s1.zip'
def bodnar(ice):
    # Kuandykov et al. Appendix, PDF 22, after Bodnar (1993).
    a=abs(ice)
    return 1.78*a-.0442*a**2+.000557*a**3
def workbook():
    with zipfile.ZipFile(D/B)as z:content=z.read('Supplementary File.xlsx')
    sheet=openpyxl.load_workbook(io.BytesIO(content),data_only=True).active
    merged={str(r)for r in sheet.merged_cells.ranges}
    data=list(sheet.values)
    assert sheet.title=='Sheet1'and len(data)==320
    start=0
    groups=Counter(data)
    for i,row in enumerate(data,1):
        if row==data[0]:start=i;continue
        stage,t,host,dist,desc,morph,size,ratio,tm,phase,th,salt=row
        if not stage:
            assert data[i-2][1]in ('C','S')and phase and sum(v is not None for v in row)==1
            continue
        end=i+int(t in ('C','S'))
        if end>i:
            for c in 'ABCDEFGHIKL':merged.remove(f'{c}{i}:{c}{end}')
        mode2=data[i][9]if end>i else ''
        assert host=='Quartz' and isinstance(th,(float,int))
        assert (salt is None)==(t=='S')
        if tm is not None:
            assert t in 'LV'and tm<0
            pred=round(bodnar(tm),6);delta=round(salt-pred,6)
            check='Within 0.005'if abs(delta)<=.005 else 'Precision check'
            if check=='Precision check':
                # Sensitivity only. We do not know the instrument rounding history.
                assert bodnar(abs(tm)-.005)-.005<=salt<=bodnar(abs(tm)+.005)+.005
        else:
            pred=delta=''
            check={'C':'Separate CO₂ calculation','S':'No salinity reported'}.get(t,'No ice value')
        yield dict(id='X'+str(i),group=stage[:2]+t,stage=stage,type=t,host=host,distribution=dist,description=desc,
            shape=morph,size_um=size,proportion=ratio,ice_c=tm if tm is not None else '',transition=phase,
            transition2=mode2,th_c=th,wt=salt if salt is not None else '',calculated=pred,reported_minus_calc=delta,
            decision=check,repeats=groups[row],header=start,row=i,end=end,file='Supplementary File.xlsx',
            locator=f'Sheet1!A{i}:L{end}',method='LINKAM THMS600 · laboratory 7035 · PDF 9–10',source=url(B),
            row_sha256=sha(pack(data[i-1:end]).encode()),book_sha256=sha(content))
    assert not merged

# Transcribed from the table, not estimated from histograms. Blank pressure is unreported.
SUMMARY=[
 ('CaC',38,326,369,343,'2.8','6.8','5.10','174.6–300.1','236.23'),
 ('CaL',32,340,399,370,'4.8','10.5','7.07','',''),
 ('CaV',35,343,389,368,'2.4','7.4','5.07','',''),
 ('PrS',4,284,339,307,'','','','',''),
 ('PrC',2,292,340,316,'8.3','8.3','8.26','209–225.2','217.1'),
 ('PrL',48,280,338,315,'2.4','9.6','6.29','',''),
 ('PrV',4,315,361,348,'2.4','8.8','4.29','',''),
 ('DiL',14,252,295,266,'3.4','6.6','4.25','',''),
 ('DiC',7,195,208,200,'10.5','10.7','10.61','233.1–253','244.94'),
 ('FlL',72,180,191,185,'1.4','2.6','1.92','','')]
def populations(data):
    for k,n,lo,hi,mean,a,b,s,pressure,pmean in SUMMARY:
        rows=[v for v in data if v['group']==k]
        temps=[r['th_c']for r in rows]
        sal=[r['wt']for r in rows if r['wt']!='']
        th=statistics.mean(temps)
        wt=statistics.mean(sal)if sal else None
        assert len(rows)==n
        flags=[]
        if (min(temps),max(temps))!=(lo,hi):flags.append('Th range')
        if abs(th-mean)>.5000001:flags.append('Th mean')
        if sal:
            if abs(wt-float(s))>.0050001:flags.append('Salinity mean')
            if max(abs(float(a)-min(sal)),abs(float(b)-max(sal)))>.0500001:flags.append('Salinity range')
        yield dict(id=k,stage=rows[0]['stage'],host='Quartz',type=k[-1],n=n,rows=len(rows),
            th_low=lo,th_high=hi,th_mean=mean,book_min=min(temps),book_max=max(temps),book_mean=round(th,5),
            wt_low=a,wt_high=b,wt_mean=s,book_wt_min=min(sal)if sal else '',book_wt_max=max(sal)if sal else '',
            book_wt_mean=round(wt,5)if sal else '',pressure_mpa=pressure,pressure_mean=pmean,
            decision=' | '.join(flags)or 'Within printed precision',
            note={'CaC':'X101 gives 382 °C. Retain it and the printed maximum of 369 °C.',
              'PrL':'Neither published mean follows from the 48 workbook rows.',
              'PrV':'4.295 is exactly at the 4.29 rounding boundary.',
              'CaV':'368.63 °C differs from 368 by more than half a degree. Truncation could explain this.',
              'DiC':'Table 1, PDF 15 and workbook agree on distal assignment. PDF 13 also discusses C inclusions in fluorite. No specimen key connects them.',
              'PrC':'Single displayed range value of 8.3, repeated here for both endpoints.',
              'PrS':'No NaCl calculation for the carbonate-bearing class.'}.get(k,'Population only. No individual specimen identifiers.'),
            **cite(X,10,'Table 1 · '+rows[0]['stage']+' · '+k[-1]))

def raman():
    for n,(panel,formula,shifts)in enumerate([
       ('Upper','CO₂','1282.21 | 1385.58'),('Middle','CaCO₃','1087.93'),('Lower','CO₂','1282.21 | 1385.58'),
       ('Lower','N₂','2327.16'),('Lower','H₂S','2607.47'),('Lower','CH₄','2914.29')],1):
        yield dict(id='R'+str(n),panel=panel,species=formula,shift_cm_1=shifts,phase='Daughter mineral'if n==2 else 'Volatile',
            method='LabRAM HR800 · 532 nm · PDF 10',note=('Prose on PDF 17 gives 1084–1087. Preserve the plot label separately.'if n==2 else
            'Representative spectrum. No amount or join to a workbook row.'),
            **cite(X,16,'Fig. 8 · '+panel.lower()+' trace'))
# Stage occupancy from visible bars, left to right. Gaps are meaningful.
STAGES=['Skarn','Cassiterite–sulfide','Proximal vein','Distal vein','Fluorite–quartz']
BARS={
 'Cassiterite':'1234','Scheelite':'1234','Wolframite':'2','Beryl':'1234',
 'Arsenopyrite':'235','Pyrite':'235','Sphalerite':'23','Chalcopyrite':'23','Quartz':'12345',
 'Fluorite':'12345','Calcite':'245','Muscovite':'1234','Tourmaline':'23','Garnet':'1','Diopside':'1',
 'Vesuvianite':'1','Tremolite':'1','Chlorite':'12','Epidote':'1'}
def growth():
    for i,(mineral,mask)in enumerate(BARS.items(),1):
        yield dict(id='G'+str(i),mineral=mineral,stages=mask,intervals=' | '.join(s for k,s in enumerate(STAGES,1)if str(k)in mask),
         note='Figure reading. No abundance, uninterrupted growth or exact pairwise order inferred.',
         **cite(X,8,'Figure 5 · row '+str(i)+' · '+mineral))
def relations():
    for i,(doc,n,loc,subject,kind,interpretation)in enumerate([
      (X,7,'§2.4 paragraph 1','Cassiterite and sulfide veinlets','Local order','Some veinlets crosscut cassiterite. Locally the minerals also intergrow. No single order for all grains.'),
      (X,7,'Fig. 4D and §2.4','Cassiterite','Zoning','Weak zoning suggests changing growth conditions. No assignment of individual measurements to bands.'),
      (X,7,'Fig. 4D caption','Cassiterite, quartz and beryl','Association','Together in the section. The caption gives no growth order.'),
      (X,7,'Fig. 4E–F caption','Cassiterite, quartz and plagioclase','Association','Use the minerals named by the caption. The adjacent text describes a broader assemblage.'),
      (X,8,'§2.5 and PDF 9','Skarn','Missing data','First stage in the authors’ sequence. No detailed fluid inclusion sample from this stage.'),
      (X,8,'§2.5','Proximal and distal veins','Interpretation','The sequence also reflects distance from the detachment. Position alone cannot date individual crystals.'),
      (X,8,'§2.5 final lines','Fluorite–quartz veins','Interpretation','Late fracture filling in the authors’ scheme. Figure 5 also shows earlier fluorite.'),
      (X,13,'§4.1.4','C inclusions in fluorite','Host caution','The text describes fluorite hosts too. Every populated supplement row says quartz. No reassignment.'),
      (U,10,'Akai host description','Akai basalt and quartz','Local order','Quartz follows fracturing of the basalt it cuts. The fractures do not order the two E14 populations.'),
      (U,12,'E17 opening paragraph','E17 quartz','Texture','Brecciation and healing, with subparallel veinlets. No order assigned to separate temperature bands.'),
      (U,13,'§4.2','S10 calcite','Cavity filling','Amygdale filling requires a pre-existing cavity. Relative age of the two fluid populations is unknown.')],1):
        yield dict(id='T'+str(i),locality='Xianglin'if doc==X else 'Sakmara',subject=subject,kind=kind,note=interpretation,**cite(doc,n,loc))
def urals():
    for k,form,rock,host,mode,th,n,te,low,high,mn,mx,vap in [
       ('S14','Lushnikov','Chloritized metabasalt','Quartz','Quartz','95–119',10,'',-4,-2,3.4,6.4,'15–20'),
       ('E14','Akai','Massive basalt','Quartz','Fracture','165–178 | 240–280',9,'−37 to −28',-9.5,-8.2,11.9,13.4,'10–20'),
       ('E15','Akai','Pillow basalt','Quartz','Vein','190–200',9,'−36 to −32',-5.6,-3,5.0,8.7,'10–20'),
       ('E17','Akai','Pillow basalt','Quartz','Vein','235–250',9,'−35 to −33',-6.4,-3.3,5.4,9.7,'15–20'),
       ('S10','Sugralin','Pillow basalt','Calcite','Amygdale','231–240 | 340–357',12,'',-6,-4,6.4,9.2,'25–30')]:
        p,q=bodnar(high),bodnar(low)
        yield dict(id=k,formation=form,rock=rock,host=host,mode=mode,groups_c=th,sample_n=n,te_c=te,tm_min_c=low,tm_max_c=high,
          wt_min=mn,wt_max=mx,recalc_min=round(p,5),recalc_max=round(q,5),vapour_vol_pct=vap,method='Linkam THMS600 · PDF 9',
          decision='Within 0.05'if max(abs(p-mn),abs(q-mx))<=.0500001 else 'Check endpoints',
          note='Ranges describe the sample. No pairing of endpoints or allocation of counts to temperature groups. Raw data by request.',
          hosts=url(U)+'#page=8',calculation=url(U)+'#page=22',**cite(U,15,'Table 2 · '+k))

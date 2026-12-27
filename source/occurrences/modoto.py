"""Schmidt, Kempe & Dandar (2003), Lidernaya vein, Modoto.
Visual transcription from the journal scan. PDF p. 6 is sideways. Rotate 270°
clockwise there and 90° on p. 7. Preserve printed signs, method labels,
different sample counts on the same line and the two distinct quartz hosts.
"""
from functools import lru_cache
from eruu import D,url,sha

@lru_cache(None)
def scans():
    from pypdf import PdfReader
    reader=PdfReader(str(D/'mod.pdf'))
    assert len(reader.pages)==21
    digests=[]
    for p in reader.pages:
        images=p['/Resources']['/XObject'].get_object()
        streams=[o.get_object().get_data()for k,o in sorted(images.items())if o.get_object()['/Subtype']=='/Image']
        assert streams
        digests.append(sha(b''.join(streams)))
    return digests
def scan(n,loc):
    return dict(file='mod.pdf',pdf=n,page=n+15,locator=loc+' · p. '+str(n+15),
        image_sha256=scans()[n-1],source=url('mod.pdf')+'#page='+str(n))

HOSTS={'1A':('Quartz','Massive vein quartz','Probable primary. Necking and later modification in the quartz populations limit interpretation.'),
       '1B':('Cassiterite','Euhedral crystal','Primary and pseudosecondary groups occur. Use the primary table only.'),
       '1C':('Quartz','Corroded grain enclosed in cassiterite','One inclusion large enough. Critical homogenization. Quartz is the immediate host.'),
       '2':('Quartz','Vug crystal','Probable primary. Selected groups avoid obvious necking.'),
       '3':('Fluorite','Cavity crystal with purple growth bands','Strong fluorescence prevented Raman measurement.'),
       '4':('Wolframite','Euhedral tabular crystal','Infrared work. The starred observations do not imply liquid CO₂.'),
       '5':('Cassiterite','With muscovite and quartz','Keep separate from 39/1B.'),
       '6':('Topaz','Zoned pale yellow crystal','Table 2 gives a single composition row despite the two populations here.')}
def host(k):return dict(sample='39/'+k,host=HOSTS[k][0],context=HOSTS[k][1])
def inclusions():
    # Temperature strings contain mean, observed limits and n only where printed.
    # CAR = carbonic component. CLA = clathrate. Vf = volume fraction at Th(CAR).
    entries=[
      ('1A','−57.0 (−57.5 to −56.8) n7','−4.6 (−4.9 to −4.1) n7','8.6 (8.5 to 8.8) n7','3–4 est. · >2.8 (2.4–3.0) [2] · <7.3 [1]','15.0 V to 22.5 L n7','0.2–0.4',279,263,294,7),
      ('1B','n.o.','−2.7 (−2.8 to −2.6) n5','n.o.','4.5 (4.3–4.6) [1]','n.o.','—',332,328,334,10),
      ('1B','n.o.','−2.7 n1','−1.6* n1','—','n.o.','—',328,'','',1),
      ('1C','n.o.','−6.5 n1','n.o.','9.9 [1]','n.o.','—',465,'','',1),
      ('2','−57.4 (−57.7 to −56.8) n14','−3.7 (−4.7 to −3.0) n14','10.3 (9.4 to 10.8) n14','2–4 est. · <6.0 [1]','5.0 V to 26.3 L n14','0.2–0.4',271,243,302,14),
      ('3','n.o.','−0.6 (−1.6 to −0.2) n7','n.o.','1.0 (0.4–2.7) [1]','n.o.','—',160,144,176,7),
      ('4','n.o.','−6.1 (−6.2 to −6.0) n3','n.o.','9.3 (9.2–9.5) [1]','n.o.','—',320,314,327,11),
      ('4','(−106 to −76)* n3','(−10.1 to −7.2) n3','(−3.1 to −2.5)* n3','—','n.o.','—',323,318,325,3),
      ('5','n.o.','−2.6 (−2.7 to −2.5) n6','n.o.','4.3 (4.2–4.5) [1]','n.o.','—',334,331,336,15),
      ('6','n.o.','−2.6 (−2.9 to −2.3) n6','n.o.','4.3 (3.9–4.8) [1]','n.o.','—',330,329,331,6),
      ('6','(−56.6 to −56.9) n3','(−2.0 to −1.8) n3','8.8 (8.7 to 9.1) n3','2.4 (1.8–2.6) [2]','13.0 V to 14.0 V n3','0.3',326,324,327,4)]
    for i,(k,co,ice,cl,s,car,vf,mean,lo,hi,n)in enumerate(entries,1):
        yield dict(id='I'+str(i),**host(k),tm_co2_c=co,tm_ice_c=ice,tm_cla_c=cl,
           salinity=s,basis='Equivalent wt% NaCl relative to H₂O · Table 1 note p. 22',
           th_car_c=car,vf_car=vf,th_mean_c=mean,th_min_c=lo,th_max_c=hi,th_n=n,
           mode='Critical'if k=='1C'else 'To liquid',note=HOSTS[k][2]+(' CO₂ endpoints in printed order.'if i==11 else ''),
           **scan(6,'Table 1 · line '+str(i)))
def compositions():
    # Published calculated bulk compositions. Bounds apply to each column separately.
    entries=[
       ('1A','0.82–0.97','0.02–0.16','0.008–0.013','0.001–0.003'),
       ('1B','0.986 (0.97–0.987)','0 to <0.02','0.014 ±0.001','n.d.'),
       ('1C','0.967','n.d.','0.033','n.d.'),
       ('2','0.85–0.97','0.02–0.14','0.005–0.013','0.001–0.004'),
       ('3','0.997 (0.992–0.999)','n.d.','0.003 (0.001–0.008)','n.d.'),
       ('4','0.969 (0.95–0.97)','0 to <0.02','0.031 ±0.001','n.d.'),
       ('5','0.987 (0.985–0.989)','n.d.','0.013 ±0.002','n.d.'),
       ('6','0.966 (0.953–0.977)','0.027 (0.015–0.039)','0.007 (0.005–0.008)','0 to <0.001')]
    for k,water,co2,salt,methane in entries:
        for j,(label,value)in enumerate(zip(['H₂O','CO₂','NaCl*','CH₄'],[water,co2,salt,methane]),1):
            note=('Electrolytes other than NaCl included.'if j==3 else
                  'CH₄ entry includes N₂.'if j==4 and k=='2'else 'Not detected. Do not substitute zero.'if value=='n.d.'else '')
            yield dict(id='X'+k+'-'+str(j),**host(k),analyte=label,value=value,unit='Calculated bulk mole fraction',
                note=note,**scan(17,'Table 2 · 39/'+k+' · column '+str(j+1)))
def formation():
    rows=[('1B',332,93,2,400,500,671,1522,3),('1C',465,463,1,500,600,612,1039,3),
        ('1C',465,463,1,650,650,1253,1253,3),('3',160,5,2,200,200,694,694,3),
        ('3',160,5,2,180,250,349,1555,3),('4',320,80,2,350,400,384,890,3),
        ('5',334,96,2,400,500,647,1481,3),('6',326,227,4,400,500,705,1454,4)]
    models={1:'Knight & Bodnar 1989',2:'MacFlinCor',3:'Bodnar & Vityk 1994',4:'Duan et al. 1995'}
    for i,(k,t,p,m,a,b,lo,hi,q)in enumerate(rows,1):
        yield dict(id='F'+str(i),**host(k),min_c=t,min_bar=p,min_method=models[m],
          assumed_low_c=a,assumed_high_c=b,calculated_low_bar=lo,calculated_high_bar=hi,method=models[q],
          note='650 °C case tabulated. Compare p. 29, where the authors discuss an upper bound near 600 °C.'if i==3 else
               'Conditional pressure from assumed formation temperature. No independent pressure measurement.',
          **scan(19,'Table 4 · 39/'+k+' · case '+str(i)))
def gases():
    rows=[('1A / 39/2','Raman','CH₄','Detected in quartz. Text groups both specimens.'),
      ('1A / 39/2','Raman','N₂','Occasional traces. The calculated 39/2 CH₄ field includes N₂.'),
      ('6','Raman','CH₄','Occasional. CO₂ to CH₄ ratio varies.'),
      ('1B / 39/5','Raman','CO₂','Occasional pair at about 1388 and 1285 cm⁻¹. Cassiterites discussed together.'),
      ('3','Raman','Unmeasured','Strong fluorite fluorescence. Volatiles below microthermometric detection if present.'),
      ('4','Freezing','Unresolved','Minor CO₂ or another volatile suggested. No positive Raman identification.')]
    for i,((sample,method,gas,note),page)in enumerate(zip(rows,[5,5,8,9,9,5]),1):
        yield dict(id='R'+str(i),sample='39/'+sample,host=HOSTS[sample.split()[0]][0],method=method,gas=gas,note=note,
          **scan(page,'Inclusion characteristics · 39/'+sample))
def growth():
    rows=[
      (5,'4','Wolframite','Quartz','Fracture fill','Quartz fills fractures in wolframite.'),
      (5,'4','Wolframite','Muscovite','Fracture fill','Mica fills fractures. No order between the fills.'),
      (10,'1A','Wolframite','Massive quartz','Proposed order','The authors separate these pulses. Compare pp. 29–30 for competing fluid histories.'),
      (10,'2','Wolframite','Vug quartz','Proposed order','Clear terminated crystals assigned to the first assemblage after wolframite.'),
      (10,'1C','Quartz–wolframite vein','Hot corroded quartz','Tentative','An early greisen phase or a separate event could account for the relicts.'),
      (10,'1C','Hot corroded quartz','Cassiterite','Enclosure','Quartz survives as grains within cassiterite. Raman confirms the solid, Table 3 p. 33.'),
      (10,'5','Quartz–wolframite vein','Greisen veinlets','Crosscut','The cutting veinlets carry muscovite, topaz and cassiterite.'),
      (10,'6','Some muscovite','Topaz','Enclosure','Mica occurs in topaz. Table 3 reports Si, Al and K.'),
      (10,'1B','Some topaz','Cassiterite','Enclosure','Euhedral topaz confirmed by Raman in cassiterite. Similar deposition conditions do not erase this relation.'),
      (9,'1B','Cassiterite','Fracture Ti oxide','Fracture fill','Rutile identification tentative. Isolated grains admit other histories.'),
      (10,'5','Greisen','Sulfide stage','Unconfirmed','An older sequence includes sulfides. None confirmed in the sampled surface outcrop.'),
      (12,'3','Greisen veinlets','Cavity fluorite','Late cavity growth','Dilution or later reactivation could explain the fluid. No decisive isotope data.')]
    for i,(n,k,early,late,kind,note)in enumerate(rows,1):
        yield dict(id='G'+str(i),**host(k),early=early,late=late,kind=kind,note=note,
          **scan(n,'Lidernaya · '+('host textures'if n in (5,9)else 'paragenesis')))

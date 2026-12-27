"""Source-located observations. Retain author's units and computation level."""
import re,functools
from lxml.html import fromstring
from azzer import b,sha,url,norm,page,cite
F='brine.pdf'
def gas():
    stage=''
    lines=page(F,7).split('Table 2 Summary')[1].split('S. Essarraj')[0]
    records=re.findall(r'(B[ZO]\d+\s*-\d+) (\d+) (\x01[\d.]+) ([VCL]) (\d+) (\d+)',lines)
    assert len(records)==15
    for i,(code,num,temp,mode,methane,nitrogen)in enumerate(records,1):
        sample=code.replace(' ','')
        assert sample.startswith('BZ'if i<=5 else 'BO')
        assert int(methane)+int(nitrogen)==100
        yield dict(id=f'R{i}',sample=sample,inclusion=num,stage='Co–As'if i<=5 else 'Ag–Hg',kind='Vm-n'if i<=5 else 'Lm-n',
           th_C=temp.replace('\x01','-'),mode=mode,CH4_mol_pct=methane,N2_mol_pct=nitrogen,
           method='DILOR LABRAM micro-Raman and Chaix-Meca heating/freezing · §4.1',
           note=('Vapour homogenization. Minor CO₂ discussed separately. 'if mode=='V'else
             'Table code C retained. §4.1 defines L and V, §4.2.3 describes liquid homogenization. Do not relabel. 'if mode=='C'else
             'Liquid homogenization. ')+('First identifier has a lowered 3 and space before -10. 'if i==6 else '')+
             'No per-cavity host column. Preserve printed gas pair, including reported zeros.',
           **cite(F,7,f'Essarraj et al. 2005 · Table 2 · p. 31 · data row {i}'))
def span(s):
    a=float(s);epsilon=.5*10**(-len(s.partition('.')[2]))
    return a-epsilon,a+epsilon
def leach():
    s=page(F,11).split('Table 3 Reconstructed')[1].split('Qz: quartz')[0]
    pairs=[('Na','K',1),('Na','Li',1),('Na','Ca',1),('Cl','Br',1),('Cl','SO4',1),('Br','Cl',1),('I','Cl',100000)]
    cols=['Na','K','Ca','Mg','Ba','Li','Cl','Br','SO4','I']+[a+'/'+b for a,b,q in pairs]
    for i,part in enumerate(re.split(r'(?=BZ-)',s)[1:],1):
        sample,*raw=part.split()
        assert sample==['BZ-Qz','BZ-Cal','BZ-Ca2'][i-1] and len(raw)==17
        cells=dict(zip(cols,[x.replace(',','.')for x in raw]))
        for col,(key,f)in enumerate(cells.items(),1):
            ratio=col>10
            number=f if f not in ('nd','–')else ''
            recomputed=test=''
            method=('Reconstructed molar ratio'if ratio else 'Ion chromatography'if key in ['Cl','Br','I','SO4']else
                'Flame emission and ICP-AES'if key in ('Na','K','Li')else 'ICP-AES')
            if ratio and number:
                x,y,scale=pairs[col-11]
                xl,xh=span(cells[x]);yl,yh=span(cells[y]);lo,hi=span(number)
                recomputed=round(scale*float(cells[x])/float(cells[y]),7)
                test='Outside rounding'if xl*scale/yh>hi or xh*scale/yl<lo else 'Compatible with rounding'
            yield dict(id=f'L{i}-{col}',sample=sample,host='Quartz'if i==1 else 'Calcite',field=key,reported=raw[col-1],
                 numeric=number,unit='ratio × 10⁵'if col==17 else 'molar ratio'if ratio else 'mmol/L',
                 recalculated=recomputed,comparison=test,method=method+' · bulk crush-leach · §4.1',
                 note=('Printed BZ-Cal label retained. 'if i==2 else '')+
                 ('Not determined. 'if f=='nd'else 'No published ratio. 'if f=='–'else '')+
                 ('I/Cl interpreted from header and Fig. 12. 'if col==17 else '')+
                 'These are reconstructions on pooled material. §6 and the table differ on the absolute halogen concentrations.',
                 **cite(F,11,f'Essarraj et al. · Table 3 · p. 35 · row {i}, numeric column {col}'))
def thermal():
    for i,(sample,kind,phase,th,ice,salt,counts)in enumerate([
      ('AB2101','Primary','L + V','219 ± 0.5 | 254 ± 0.5 | 311 ± 1.2','−4.5 to −7.5','7.2–11.1','7, 10, 4'),
      ('AB2101','Secondary','L + V','205 ± 1.5 | 263 ± 0.5','−4.1 to −7.1','6.7–10.6','10, 6'),
      ('AB2101','Secondary','V >> L','309 ± 1.2','','','9'),
      ('AB2102','Secondary','L + V','132 ± 2.5 | 244 ± 0.5 | 275 ± 0.5','−3.5 to −7.6','5.7–11.22','20, 3, 6'),
      ('AB2103','Secondary','L + V','174 ± 1.5 | 195 ± 0.5 | 208 ± 2.5','−21.1','23.2','22, 13, 8')],1):
        s=page('ait.pdf',19)
        assert all(t in s for t in th.split(' | '))and counts in s and salt in s and ice.replace(' to ','–')in s
        yield dict(id='H'+str(i),sample=sample,host='Quartz',setting='Quartz–calcite vein'if i==5 else 'Host rock',
         kind=kind,phase=phase,th_C=th,tm_ice_C=ice,wt_pct_NaCl_eq=salt,N=counts,
         method='Linkam THMSG-600 · microthermometry · p. 9',
         note=('Homogenized to gas. Neither Tm nor salinity is given.'if i==3 else
             'Text p. 18 gives 23.16, consistent with rounding. No CO₂ or N₂ detected in these bubbles. No zero concentration assigned.'if i==5 else
             'Keep intervals at the level of the entire source row. Each temperature does not have its own assigned salinity.'),
         **cite('ait.pdf',19,f'Jabbour et al. 2025 · Aït Abdellah · Table 3 · group {i}'))
@functools.lru_cache(None)
def paras(file):return [norm(t.text_content())for t in fromstring(b(file).decode('utf8')).xpath('//p')]
def ref(f,i,memo):
    a=paras(f)[i]
    return dict(file=f,page='',locator=memo+' · HTML p['+str(i)+']',passage_sha256=sha(a.encode()),source=url(f))
def ions():
    methods={
     'Extract':'Quartz inclusion water extract · Central Bou Azzer',
     'LA':'LA-ICP-MS · Na and K internal standards · Central Bou Azzer',
     'Thermal':'Cryometry · district fluid populations',
     'Residue':'Microanalysis of inclusion salt residues · Ni–Co arsenide stage',
     'Laser':'Individual inclusion laser spectroscopy · Ni–Co arsenide stage'}
    for i,(test,host,rows)in enumerate([
      ('Extract','Quartz','Na⁺|major;Ca²⁺|major;Cl⁻|major;HCO₃⁻|major;NH₄⁺|major'),
      ('LA','Quartz or calcite','Co|0.03|%;Ni|≤0.2|%;As|≤0.15|%;Mn|≤1|%;Fe|8.6–1.8|%;Cu|≤700|ppm;Zn|0.9|%;Ag|300|ppm'),
      ('Thermal','Unsplit','Salinity|39–15|wt% NaCl equivalent;NaCl|12–26|wt%;CaCl₂|5–25|wt%'),
      ('Residue','Unsplit','NaCl|8–18|wt%;CaCl₂|15–30|wt%;KCl|1–5|wt%;BaCl₂|1.8|wt%;MnCl₂|≤1.4|wt%;Fe|present;Mg|present;Br|present'),
      ('Laser','Unsplit','Ni|≤0.87|ppm;Cu|≤1.2|ppm;As|≤1.3|ppm;Co|present;Mg|present;Au|undetermined')],1):
        j=38 if i<3 else 39
        text=paras('leb.html')[j]
        for n,line in enumerate(rows.split(';'),1):
            k,value,*unit=line.split('|')
            if unit:assert value.strip('≤')in text
            yield dict(id=f'I{i}-{n}',series=test,method=methods[test],host=host,component=k,reported=value,
             unit=unit[0]if unit else '',note=(
              'No concentration or sample label.'if i==1 else
              'Three-phase inclusions from cobalt-bearing associations. Hosts pooled. Values summarized from Lebedev and Maacha 2018. No individual spot IDs.'if i==2 else
              'Author summary. Retain the descending range order where printed. The salt endpoints may describe different fluids.'if i==3 else
              'Residues and bulk fluid concentrations have different bases.'if i==4 else
              'Reported ppm retained. No host, sample numbers or basis for merging with the much higher LA results. Undetermined Au is not zero.'),
             **ref('leb.html',j,'Lebedev & Kalinin 2020 · fluid inclusions · methods p[37]'))
def growth():
    for i,(f,p,at,before,after,mode,note)in enumerate([
        (F,3,'§3.2 · pp. 27–29','Cobaltite','Safflorite','Reported succession','Rare early cobaltite in the Co–Fe arsenide stage.'),
        (F,5,'§3.2 · p. 29','Sphalerite','Tennantite','Reported succession','Base-metal assemblage of the first stage.'),
        (F,5,'§3.2 · p. 29','Tennantite','Chalcopyrite','Reported succession','Relative order in the listed succession.'),
        (F,5,'§3.2 · p. 29','Chalcopyrite','Bornite','Reported succession','The final galena is listed alongside bornite. No separate ordering between them asserted.'),
        (F,5,'§3.2 · p. 29','Quartz dissolution','Silver minerals in cavities','Filling','Altered quartz diorite. The authors also describe clear quartz overgrowths near silver minerals.'),
        (F,5,'§3.2 · p. 29','Euhedral albite or adularia surfaces','Silver minerals on those surfaces','Overgrowth','Bounded to the surfaces. Continued growth together remains possible.'),
        (F,5,'§3.2 · p. 29','Early arsenides and sulfides','Silver in corrosion zones','Corrosion','See also Fig. 4. Keep the silver group together.'),
        ('leb.html',26,'Vein assemblages','Early skutterudite fragments','Second association cement','Brecciation','New carbonate contains chalcopyrite, cobaltite II and skutterudite II among other phases.'),
        ('leb.html',26,'Vein assemblages','Cobaltite II','Enclosure in skutterudite II','Enclosure','Timing applies to the enclosed crystals only.'),
        ('leb.html',27,'After association II','Association II disrupted','Later molybdenite and calcite III cement','Brecciation','Tectonic break and renewed filling.'),
        ('leb.html',27,'After association II','Brannerite and uraninite','Enclosure in molybdenite','Enclosure','No relative order inferred between the two included phases.')],1):
        evidence=cite(f,p,'Essarraj et al. 2005 · '+at)if f==F else ref(f,p,'Lebedev & Kalinin 2020 · '+at)
        yield dict(id='G'+str(i),area='Silver ore zone'if f==F else 'Bou Azzer district',earlier=before,later=after,mode=mode,note=note,**evidence)

def inland():
    f='le19.html'
    # The HTML puts four places and four salinity paragraphs against only two Th paragraphs.
    row=fromstring(b(f).decode('utf8')).xpath('//table')[3].xpath('.//tr')[2]
    names,th,salts,refs=[[norm(t.text_content())for t in cell.xpath('./p')]for cell in row.xpath('./td')]
    assert len(names)==len(salts)==4 and th==['250–50','250–50']
    assert 'NH4+' in paras(f)[271]
    for i,(name,raw)in enumerate(zip(names,salts),1):
        s,g=map(str.strip,raw.split(';'))
        yield dict(id='B'+str(i),area=name,host='Unspecified',temperature_C='',salt=s,unit='wt% NaCl equivalent',
          chemistry=g+(' · NH₄⁺ footnote'if '*' in name else ''),method='Table synthesis · positional alignment',
          note='Four places and four salt and gas groups in order. Only two temperatures. Both 250–50 °C intervals stay unassigned. Check the original typeset table before using this population.',
          file=f,page='',locator='Lebedev et al. 2019 · Table 4 · Ni–Co–As first group · paragraph '+str(i),
          passage_sha256=sha(norm(row.text_content()).encode()),source=url(f))
    for i,(area,material,thermal,salt,chem,which,note)in enumerate([
      ('Akdzhelga · Акджилга','Coarse calcite','200–325','','',196,'Cavities in broken skarn.'),
      ('Akdzhelga · Акджилга','Later quartz and calcite','280–50','','',196,'Sulfoarsenide association. Hosts grouped.'),
      ('Akdzhelga · Акджилга','Quartz','165–50','','',197,'Cobalt arsenide veins. Two phases or three including a halite cube.'),
      ('Kara-Kul · Кара-Куль','Quartz','280–180','','',197,'Same inclusion classes as the preceding description.'),
      ('Vladimirovka','Unspecified','','27–18','CaCl₂/NaCl = 1/1',197,'Use prose for locality. Table 4 groups three deposit names with only two salinity rows.'),
      ('Akdzhelga · Акджилга','Unspecified','','32.5–20','CaCl₂/NaCl = 1/1',197,'The authors give no ratio basis. The associated 226 ppm Au figure describes ore.')],5):
        assert (thermal or salt)in paras(f)[which].replace(" до ","–")
        yield dict(id='B'+str(i),area=area,host=material,temperature_C=thermal,salt=salt,unit='wt%'if salt else '',
           chemistry=chem,method='Inclusion summary · authors’ text',note=note,
           **ref(f,which,'Lebedev et al. 2019 · cobalt skarns · before Fig. 8'))

def archive():
    for i,area,title,note,evidence in [
     ('D','Africa and Middle East','Shared ancestry of the deposit references','Taylor et al. drew on MRDS and MAS/MILS and checked other compilations. Agreement with MRDS can repeat the same evidence.',cite('of05.pdf',28,'Taylor et al. · Table 2 sources')),
     ('F','South Africa','Premier became Cullinan','This name change opens an extra comparison outside the original 19 rows. Consult the three farms listed in D7.',cite('prem.pdf',1,'GIA · p. 120 · name history')),
     ('S','Mali','Sadiola Hill coordinates','Robins (2006) gives 13°56′ N, 11°40′ W. The west test nearly reproduces the longitude. Check the difference in latitude and SEMOS boundary.',cite('arb.pdf',15,'Printed p. 14 · §1 and Fig. 1.1')),
     ('R','South Africa','Recovered carats in 2004','The seven De Beers lines sum to 13,743,234 carats from 33,813 thousand tonnes treated. Table 4 has a national total of 14,291,010 carats, with an exclusion for diggers. Do not add these overlapping totals.',cite('diamond.pdf',27,'DME D7/2005 · printed p. 23 · Tables 3–4')),
     ('M','Bou Azzer','Measurements and normalization','Gas mole fractions came from individual Raman measurements. The aqueous values came from bulk leaches. Table 3 supplies no single-cavity chemistry.',cite(F,5,'Essarraj et al. · §4.1')),
     ('H','Bou Azzer','Which halogen concentration?','Section 6 uses 5.5 mol/L Cl. Table 3 has 6,754–6,786 mmol/L. Text gives Br 15–18 and I 0.2–0.4 mmol/L. The table gives 19.1–21.9 and 0.2–0.5. Keep absolute concentrations under review.',cite(F,11,'Essarraj et al. · §6 and Table 3')),
     ('P','Bou Azzer','Calibration for the cobalt populations','Sodium and potassium obtained through microthermometry and cryometry are described as LA-ICP-MS internal standards. The paper cites the Lebedev and Maacha 2018 book, 279 pages. Seek the individual spot records.',ref('leb.html',37,'Lebedev & Kalinin 2020 · methods and p[38]')),
     ('X','Bou Azzer','Avoid counting the same observation twice','The 2019 and 2020 descriptions repeat the same salt ranges and laser ppm limits. They are compared as one evidence family. Their publication dates do not give the sample collection dates.',ref('le19.html',309,'Lebedev et al. 2019 · compare 2020 p[39]')),
     ('A','Aït Abdellah','Signals in gas bubbles','The text reports CO₂ and N₂ near Fig. 12, with a CO₂ density estimate of 0.135 g/cm³. AB2103 is discussed separately and neither gas was detected there. Keep the positive observation at figure scope.',cite('ait.pdf',18,'Jabbour et al. · Fig. 12 and discussion')),
     ('T','Tuva and Central Asia','Misaligned temperatures','The HTML Table 4 has fewer temperature entries than place labels. Preserve the grouped evidence. Consult the printed table and the cited Soviet studies including Borisenko et al. 1971.',ref('le19.html',209,'Lebedev et al. · Table 4 heading and note p[271]'))
     ]:
        yield dict(id=i,area=area,title=title,note=note,**evidence)

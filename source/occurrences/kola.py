"""Reconcile Kola bulk-inclusion chemistry with related editions and Tuva ranges.
Run from source/occurrences. No regional mine or scenario join.
"""
import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path
import pypdfium2 as pdf

BASE = Path('gaps-shore')
OUT = Path('../..')
URLS = {
    'ksc.pdf':'https://rio.ksc.ru/data/documents/6_mineralogia_2021.pdf',
    'igem.pdf':'https://www.spsl.nsc.ru/FullText/konfe/%D0%98%D0%93%D0%95%D0%9C%D0%A0%D0%90%D0%9D2020.pdf',
    **{key+'.'+ext:f'https://mdpi-res.com/d_attachment/minerals/minerals-{number}/article_deploy/minerals-{number}.{ext}'
       for key,number in [('kola','11-00139'),('tuva','13-01529')] for ext in ('pdf','xml')}
}
SAMPLES=['AK-707','AK-710A','AK-711','AK-721','107-23.6']
COLUMNS=['АК-707','АК-710А','АК-711','АК-721','107-23.6']
SITES=['Oleninskoe · lens 2']*3+['Pellapahk','Nyalm-1']
ROCKS=['Tourmaline–arsenopyrite–quartz metasomatite','Albite–muscovite–quartz metasomatite',
       'Quartz metasomatite','Kyanite–muscovite schist (Table 7) · conflicting rock labels',
       'Carbonate–quartz veinlet']
FIELDS='CO2 CH4 Cl SO4 HCO3 F Na K Ca Mg Salinity Li B V Cr Mn Fe Co Ni Cu Zn As Rb Sr Mo Ag Cd Sn Sb Cs Ba W Au Hg Tl Pb Bi U'.split()
METHODS={'Cl':'Ion chromatography','SO4':'Ion chromatography','F':'Ion chromatography',
         'HCO3':'No specific method stated','Salinity':'Reported total',
         'CO2':'Gas analysis','CH4':'Gas analysis'}
METHODS.update({e:'ICP-MS · aqueous extract' for e in ['Na','K','Ca','Mg']})
GROWTH=[
 ('Pellapahk','Ilmenite','Rutile','Replacement','Altered granite porphyry. No assigned sample code.',9,'replaces ilmenite'),
 ('Oleninskoe','Ilmenite','Rutile','Replacement','Rims to complete replacement in two metasomatic rock types.',15,'replaced by rutile'),
 ('Pellapahk','Andalusite','Kyanite','Replacement','Authors describe replacement while discussing metamorphism.',22,'replaces andalusite'),
 ('Pellapahk','Kyanite cleavage','Chalcopyrite deposition','Structural constraint','Chalcopyrite was redeposited on cleavage. Initial sulfide age unknown.',22,'deposition along cleavage in kyanite'),
 ('Pellapahk','Muscovite cleavage','Molybdenite recrystallization','Structural constraint','The cleavage guided recrystallization. Initial sulfide age unknown.',22,'along cleavage in muscovite'),
 ('Biche-Kadyr-Oos','Gold–sulfide–quartz veins','Gold–polysulfide–carbonate–quartz veins','Vein stages','Authors give early and late generations. Page 4 calls the carbonate veins crosscutting without specifying every contact.',13,'early gold-sulfide'),
]
def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def page(file,n):
    with pdf.PdfDocument(BASE/file) as d:
        return d[n-1].get_textpage().get_text_bounded().replace('\r','')

def numeric(file,n):
    # Read the five data columns from the right. Ignore the 1–6 running column key.
    rows=[]
    for line in page(file,n).splitlines():
        nums=re.search(r'(\d+(?:,\d+)?(?: +\d+(?:,\d+)?){4}) *$',line)
        if not nums or line.strip()=='1 2 3 4 5 6':
            continue
        rows.append((line[:nums.start()].strip(),nums[1].split()))
    return rows

def article(name,doi,num):
    root=ET.parse(BASE/(name+'.xml')).getroot()
    assert root.find('.//article-id').text==doi
    table=root.findall('.//table-wrap')[num-1]
    assert table.get('id').endswith('t%03d'%num)
    return [[' '.join(''.join(td.itertext()).split()) for td in tr] for tr in table.findall('.//tr')]

def receipts():
    a,b=numeric('ksc.pdf',89),numeric('ksc.pdf',90)
    original=numeric('igem.pdf',130)
    assert len(a)==24 and len(b)==14 and len(original)==38
    assert page('ksc.pdf',89).count(' '.join(COLUMNS))==2
    assert [r[0] for r in (a+b)[11:]]==[r[0] for r in original[11:]]==FIELDS[11:]
    assert [r[1] for r in a+b]==[r[1] for r in original]
    assert '408308' in page('ksc.pdf',89) and 'свыше 400 г/кг' in page('ksc.pdf',91)
    assert '500 ºС' in page('ksc.pdf',10) and '0,5 г' in page('igem.pdf',129)
    assert 'slightly altered granite porphyry (AK-721)' in page('kola.pdf',9)
    assert 'мусковит-кварцевый сланец' in page('ksc.pdf',88)
    t8=article('kola','10.3390/min11020139',8)
    assert t8[1][1:]==SAMPLES[:4]
    assert t8[0]==['Deposit','Oleninskoe','Pellapahk']
    assert [r[0] for r in t8[2:]]==['Cl−','SO42−','HCO3−','F¯','Na+','K+','Ca2+','Mg2+','Total salinity','CO2','CH4']
    t8page=page('kola.pdf',20)
    assert all(' '.join(r[1:]) in t8page for r in t8[2:])
    cells=[]
    for i,(_,values) in enumerate(a+b):
        k=FIELDS[i]
        section=6 if i<11 else 7
        p=89 if i<24 else 90
        for j,(v,sample) in enumerate(zip(values,SAMPLES)):
            enrow=2+(i-2)%11 if i<11 and j<4 else None
            v2=t8[enrow][j+1] if enrow else ''
            assert not enrow or Decimal(v.replace(',','.'))==Decimal(v2)
            cells.append(dict(sample=sample,printed_column=COLUMNS[j],site=SITES[j],rock=ROCKS[j],host='Quartz',
                field=k,printed=v,unit='g/kg H2O' if i<11 else 'mg/kg H2O',
                method=METHODS.get(k,'Trace panel · individual method unspecified'),
                table=section,page=p-1,row=i+1 if i<11 else i-10,column=j+2,
                book=URLS['ksc.pdf']+'#page='+str(p),proceedings=URLS['igem.pdf']+'#page=130',
                proceedings_row=i+1,proceedings_value=original[i][1][j],journal_value=v2,
                journal_row=enrow-1 if enrow else '',journal=URLS['kola.pdf']+'#page=20' if enrow else ''))
    closure=[]
    for sample in SAMPLES:
        v={r['field']:Decimal(r['printed'].replace(',','.')) for r in cells if r['sample']==sample}
        total=sum(v[k] for k in FIELDS[2:10])
        closure.append(dict(sample=sample,ions=str(total),salinity=str(v['Salinity']),
                            residual=str(total-v['Salinity']),arsenic_g_per_kg=str(v['As']/1000)))
    tuva=[]
    t3=article('tuva','10.3390/min13121529',3)
    lines=' '.join(page('tuva.pdf',13).split())
    for i in (2,4,5):
        s,phase,n,th,te,tm,sal,composition=t3[i]
        assert ' '.join(t3[i]) in lines
        early=i==2
        tuva.append(dict(sample=s,host='Quartz',generation='Early' if early else 'Late',phase=phase,
                       n=int(n),Th_C=th,Teut_C=te,Tice_C=tm,wt_NaCl_eq=sal,fluid=composition,
                       text_Th_C='250–292' if early else '225–258',text_salinity='4.9–8.6' if early else '8.2–9.3',
                       locator='Table 3 · data row '+str(len(tuva)+1),source=URLS['tuva.pdf']+'#page=13'))
    assert all(r[f] in lines for r in tuva for f in ['text_Th_C','text_salinity'])
    assert sum(r['n'] for r in tuva)==151 and 'Raman spectroscopy data' in lines
    growth=[]
    for site,early,late,kind,note,p,needle in GROWTH:
        f='tuva.pdf' if site=='Biche-Kadyr-Oos' else 'kola.pdf'
        assert needle in ' '.join(page(f,p).split())
        growth.append(dict(site=site,earlier=early,later=late,relation=kind,limit=note,page=p,
                           anchor=needle,source=URLS[f]+'#page='+str(p)))
    return dict(cells=cells,checks=closure,tuva=tuva,growth=growth,
                sources=[dict(file=f,url=url,bytes=(BASE/f).stat().st_size,sha256=sha((BASE/f).read_bytes())) for f,url in URLS.items()])

def generate():
    output=receipts()
    for name,rows in output.items():
        with (OUT/('Vugg-Kola-'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    (OUT/'Vugg-Kola.json').write_bytes((json.dumps(output,ensure_ascii=False,indent=1)+'\n').encode())
    print(output['checks'])

if __name__=='__main__':
    generate()

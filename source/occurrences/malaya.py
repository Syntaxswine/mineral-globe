"""Independent reads of a published gas table, original XLS and two thermal tables.

Run in source/occurrences after restoring gaps-bn/ from Vugg-Brunei-sources.csv.
Keep the ordinal of a thermal row distinct from a Raman analysis identifier.
"""
import csv
import io
import json
import re
import string
import xml.etree.ElementTree as ET
from decimal import Decimal as D
from hashlib import sha256
from zipfile import ZipFile

import pypdfium2 as pdf
import xlrd

from brooketon import ROOT, BASE, table, sources, verify_files, placement

MA = '10.3390/min10020111'
BAU = '10.11456/shigenchishitsu1951.40.1'
REG = sources()
SHEET = 'GASRATIO'
SITES = {'TER': 'Tersang', 'SEL': 'Selinsing', 'PEN': 'Penjom'}
GASES = 'SO2 CO2 N2 H2S C3H8 CH4 C2H6 NH3 H2'.split()
BASE_NAME = 'Vugg-Malaysia-'


def text(el):
    return ' '.join(''.join(el.itertext()).split())


def source(file, page):
    return REG[file]['url'] + '#page=' + str(page)


def gas(doc, scan):
    t = doc.find('.//table-wrap[@id="minerals-10-00111-t003"]')
    assert 'Type I' in text(t.find('caption'))
    rows = [[text(c) for c in r] for r in t.iter('tr')]
    assert rows[0][1:] == GASES and rows[1][1:] == ['mol %']*9
    member = 'minerals-659768-supplementary.xls'
    with ZipFile(BASE/'file.zip') as bundle:
        assert bundle.namelist() == [member]
        data = bundle.read(member)
    book = xlrd.open_workbook(file_contents=data)
    assert book.sheet_names() == [SHEET]
    s = book.sheet_by_name(SHEET)
    assert (s.nrows,s.ncols) == (35,23)
    assert s.cell_value(2,0).strip() == 'Date: 16/11/2010'
    assert s.cell_value(4,0).strip() == 'nd = not detected'
    assert s.row_values(6,13,22) == GASES
    assert s.row_values(7,13,22) == ['mol %']*9
    assert s.row_values(6,3,13) == GASES[:2] + GASES[1:]
    xrows = {s.cell_value(i,0).strip():i for i in range(8,35) if s.cell_value(i,0)}
    assert len(xrows) == len(rows)-2 == len({r[0] for r in rows[2:]}) == 25
    assert {i for i in range(8,35) if not any(s.row_values(i))} == {14,25}
    spectra = [a.split(' ')[0] for a in s.row_values(7,3,13)]
    result, peaks, cells = [], [], []
    for ordinal, row in enumerate(rows[2:],1):
        sample = row[0]
        i = xrows[sample]
        assert ' '.join(row) in scan
        site = SITES[sample.split('-')[0]]
        assert sum(map(int,row[1:])) == 100
        coords = dict(site=site,sample=sample)
        for j, w in enumerate(spectra,3):
            signal = s.cell_value(i,j)
            col = string.ascii_uppercase[j]
            peaks.append(dict(**coords,cell=f'{SHEET}!{col}{i+1}',gas=s.cell_value(6,j),
                              band_cm_1=w,entry=signal,kind='blank' if signal=='' else 'number',
                              source=REG['file.zip']['url']))
        for j, g in enumerate(GASES):
            value = s.cell_value(i,13+j)
            printed = int(row[j+1])
            flag = 'same'
            if value == 'nd':
                flag = 'not detected in S1'
                assert (sample,g,printed)==('PEN-1','CO2',0)
            elif value != printed:
                assert abs(value-printed)<1e-10
                flag = 'floating precision'
            cells.append(dict(**coords,gas=g,table3_row=ordinal,table3_mol_pct=printed,
                              cell=f'{SHEET}!{string.ascii_uppercase[13+j]}{i+1}',
                              s1_mol_pct=value,comparison=flag,pdf=source('pen.pdf',13),
                              workbook=REG['file.zip']['url']))
        result.append(dict(**coords,row=ordinal,xls=i+1,printed=list(map(int,row[1:])),
                           workbook=s.row_values(i,13,22),signals=s.row_values(i,3,13)))
    return result, peaks, cells, dict(archive=REG['file.zip']['url'],sheet=SHEET,
              member=member,sha256=sha256(data).hexdigest(),channels=s.row_values(6,3,13),
              shifts=spectra,gases=GASES)


def thermal(doc, scans):
    data = []
    for n in (1,2):
        grid = doc.find(f'.//table-wrap[@id="minerals-10-00111-t00{n}"]')
        block = scans[n+9]
        offset = block.index('NaCl Equiv.')
        for i, tr in enumerate(list(grid.iter('tr'))[1:],1):
            columns = [text(c) for c in tr]
            if len(columns) == 5 and columns[0]:
                site = columns[0].split()[0]
                kind = re.search(r'Type (I+)',columns[0])[1]
            offset = block.index(' '.join(columns[-4:]),offset) + len(' '.join(columns[-4:]))
            tf,fpd,th,salt = [c.replace('−','-') for c in columns[-4:]]
            calc,delta = '',''
            if fpd!='nd':
                x = abs(D(fpd))
                calc = str(round(D('1.78')*x - D('.0442')*x**2 + D('.000557')*x**3, 6))
                if salt!='nd':
                    delta = str(D(calc)-D(salt))
            note = ''
            if site=='Tersang' and i<=20:
                note = 'Th repeats after ten rows'
            if site=='Penjom' and fpd!='nd':
                note = 'No reported salt' if kind=='III' else 'Type conflicts with §5 freezing statement'
            data.append(dict(site=site,table=n,row=i,type=kind,Tf_C=tf,FPD_C=fpd,Th_C=th,
                reported_wt_pct=salt,calculated_wt_pct=calc,calc_minus_reported=delta,
                caution=note,source=source('pen.pdf',n+9)))
    assert len(data)==58
    return data


def textures():
    # Each observation has its own scope. Do not take a transitive closure
    # across veins, and never borrow a specimen ID from a neighbouring figure.
    rows = []
    def add(place, page, where, before, after, how, limit):
        bau = place=='Bau'
        file = 'bau.pdf' if bau else 'pen.pdf'
        rows.append(dict(id='MY-'+str(len(rows)+1).zfill(2),site=place,earlier=before,later=after,
                         observation=how,limit=limit,locator=where,doi=BAU if bau else MA,
                         source=source(file,page)))
    add('Tersang',7,'Fig. 4A','Zoned quartz','Quartz veinlets','Veinlets cut the growth bands in CL.',
        'The caption gives no sample number for A. TER-R029 belongs to C and D.')
    add('Tersang',7,'Fig. 4B','Zoned quartz','Fracture','Fracturing disrupts the growth bands.',
        'Order relative to the veinlets in A is unresolved.')
    add('Selinsing',8,'§4 and Fig. 5D · SEL-R032','Earlier inclusion generation','Sealed cracks with secondary inclusions',
        'The cracks cross the earlier generation. §4 discusses Type III here.',
        'The caption also mentions vapour inclusions. No one-to-one Raman assignment.')
    add('Bau',7,'p. 7 left · above Table 1 discussion','Massive skarn','Calc-silicate veins',
        'Veins bearing arsenopyrite, sphalerite and stibnite cut skarn.',
        'No internal order of these three minerals is stated.')
    add('Bau',8,'p. 8 left · Type 2','Recrystallized limestone','Type 2 veins',
        'Marble is cut by calc-silicate veins containing microcrystalline quartz and calcite.',
        'This is a district relationship. Vein types are descriptive.')
    add('Bau',8,'p. 8 right · silicified breccias','Silicified breccia','Quartz veins',
        'Stockwork quartz cuts the breccia.','Do not assign every quartz generation to that stockwork.')
    add('Bau',10,'p. 10 left · native arsenic paragraph','Native arsenic','Arsenolite',
        'Arsenolite is reported as a secondary alteration product.','Other secondary As phases are unnamed.')
    for early in ('Native arsenic','Arsenopyrite'):
        add('Bau',10,'p. 10 left · end of native arsenic paragraph',early,'Stibnite',
            'Stibnite overgrows this substrate.','The two substrates are not ordered against one another.')
    for host in ('Calcic skarn','Type 2 veins'):
        add('Bau',13,'p. 13 left · Fluid Inclusion Measurements',host,'Later microcrystalline quartz',
            'Quartz cuts the earlier material. It contains submicron liquid and vapour inclusions.',
            'Do not give it the earlier halite-bearing ranges or the carbonate-replacement values.')
    return rows


def assemble():
    doc=ET.parse(BASE/'pen.xml')
    assert text(doc.find('.//article-id')) == MA
    with pdf.PdfDocument(str(BASE/'pen.pdf')) as f:
        scans={p:' '.join(f[p-1].get_textpage().get_text_bounded().split()) for p in (10,11,13)}
    samples,peaks,cells,meta=gas(doc,scans[13])
    heating=thermal(doc,scans)
    growth=textures()
    study=dict(samples=samples,meta=meta,heating=heating,growth=growth,doi=MA,bau=BAU,
               links={k:v['url'] for k,v in REG.items()},area=placement(),
               trade=table('-trade'),coal=table(''))
    return study, {'Raman': cells,'spectra': peaks,'thermal': heating,'growth': growth}


def csv_bytes(rows):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8-sig')


def products():
    verify_files()
    study, files=assemble()
    generated={BASE_NAME+key+'.csv':csv_bytes(rows) for key,rows in files.items()}
    generated[BASE_NAME+'study.json']=(json.dumps(study,ensure_ascii=False,indent=2)+'\n').encode()
    return generated


if __name__=='__main__':
    for name,content in products().items():
        print(name,len(content))
        (ROOT/name).write_bytes(content)

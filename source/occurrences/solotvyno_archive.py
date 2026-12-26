"""Replay a separate historical and sample-level audit. Run here, add --write to issue it."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from collections import Counter
import csv
import hashlib
import json
import re
import sys

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
FILE='Vugg-Solotvyno-archive.json'
URL='https://transactions.igs-nas.org.ua/pdf2015/2015_st_233-250_Shekhunova.pdf'
SOURCES={
    'Lviv':('poland/lnu2021.pdf','https://publications.lnu.edu.ua/bulletins/index.php/geology/article/viewFile/11473/11825',
            'e3f03b0d7b17431ed2e91ca66005ee9173e690faaf8339ddfc212edf2cf5bd88'),
    '2015':('poland/igs2015.pdf',URL,'68101d13f9f3e1f4ce7b063bfa02234e1c1484419b5ec154c2a78ec7f12d50bd'),
    '2011':('poland/agh225.pdf','https://journals.agh.edu.pl/geol/article/download/225/151',
            '98bd26dfaca4e6fcd1b45e3023a847e3da546cbd93ecc5810a1d9d62e6864bb0')
}
# Printed Heoinform numbers in the bilingual references, not reports in hand.
LEADS=[
    (16,'5572','Ivanov',1947,44,'1946 exploration · gas at mine 7, above chamber I (p. 246)'),
    (16,'14676','Elizarov',1955,71,'1948–49 exploration · structure and early drilling'),
    (16,'18253/1','Vasilyev',1957,258,'1954–56 exploration · borehole records'),
    (16,'18253/2','Korostashovets',1957,251,'Hydrogeology · companion report'),
    (16,'28255','Ivanchenko',1967,212,'Mine 8 · further exploration of the working field in 1966–67'),
    (18,'32263','Shupikov',1970,120,'1967–70 exploration · check borehole codes against Table 1'),
    (17,'35329','Frolov',1973,83,'1971–73 natural brines · keep separate from inclusions'),
    (16,'37578/5','Zaets',1975,37,'Regional rock salt history · issue 40, volume 6'),
    (17,'44825','Soloshenko',1982,49,'Engineering survey for extension of mine 9'),
    (17,'49345','Selyanchin',1986,210,'1977–86 northern sector exploration'),
    (17,'55852','Selyanchin',1995,328,'1992–95 deep horizons of mine 8')
]
# Operational years and liquidation are separate columns. Paired entries for 7
# remain unassigned to individual levels. Blank cells do not imply ongoing work.
DATES=[
    ('1778-1781','',''),('1781-1789','1870','1'),('1790-1905','1908','1'),
    ('1799-1905','1908',''),('1804-1850','1895','2'),('1804-1810','1930','1'),
    ('1809-1953 1923-1953','1955','2+1*'),('1886-2006','2007','4+1*'),('1963-2008','2010','1')
]
IONS=['K','Mg','SO4']
def spans(rows):
    return [[str(min(v)),str(max(v))] for v in rows]
def recount():
    with (ROOT/'Vugg-Carpathian-fluids.csv').open(encoding='utf-8-sig') as f:
        chem=list(csv.DictReader(f))
    assert len(chem)==85 and {r['sha256'] for r in chem}=={SOURCES['2011'][2]}
    series=[[],[],[]]
    units=[[],[],[]]
    for n in ('14','15','18','27','28','1'):
        for i,ion in enumerate(IONS):
            data=[r for r in chem if r['source']=='Table 3' and r['sample']==n and r['ion']==ion]
            values=[D(r['g_L']) for r in data if r['category']=='primary determination']
            means=[D(r['g_L']) for r in data if r['category']=='printed mean']
            assert len(values)==(3 if n=='1' else 1 if n=='28' and i==1 else 2)
            avg=(sum(values)/len(values)).quantize(D('0.1'),rounding=ROUND_HALF_UP)
            assert means==([avg] if len(values)>1 else []),(n,ion,means,avg)
            series[i].extend(values)
            units[i].append(avg)
    return dict(ions=IONS,unit='g/L',individual=spans(series),by_sample=spans(units),
                mine9_equal_weight=[str(sum(v[:5])/5) for v in units],
                abstract_245_summary_267=[['10.6','17.6'],['31.4','58.3'],['22.4','39.0']],
                text_257=[['11.6','17.8'],['31.4','58.3'],['22.4','39.0']])
def replay():
    import pypdfium2 as pdf
    raw={}
    for year,(file,url,sha) in SOURCES.items():
        assert hashlib.sha256((BASE/file).read_bytes()).hexdigest()==sha
        with pdf.PdfDocument(BASE/file) as doc:
            raw[year]=['']+[' '.join(p.get_textpage().get_text_bounded().replace('\x02','').split()) for p in doc]
    b,a=raw['2015'],raw['2011']
    refs=[]
    for n,num,name,year,pages,subject in LEADS:
        part=next(s for s in b[n].split(name+' ')[1:] if str(year)+'.' in s[:75])
        assert re.match(r'.{0,74}'+str(year)+r'\..{0,260}inv\. No '+re.escape(num)+
                        r', vol\. ?[16], '+str(pages)+r' p\.',part),(num,part[:231])
        refs.append(dict(number=num,lead=name,year=year,pages=pages,subject=subject,
                         page=232+n,url=URL+'#page='+str(n)))
    assert 'Kityk W.I.' in b[16] and '1983. Halogenic' in b[16] and '168 p.' in b[16]
    assert 'Kityk V.I.' in a[20] and 'Zakarpatskii progib.' in a[20]
    assert 'Solotvyno (7) 15.5 28.5 36.5 11.3 67.0 21.7 Kityk et al. 1983' in a[14]
    assert '1:500' in b[16] and 'Korolchuk L., 2009.' in b[16]
    assert '1001/1979- 1043/1979 8 8' in b[5] and '57/1970-64/1970 43 15' in b[5]
    assert '1953' in b[11] and '1850' in b[13] and '1955' in b[13]
    assert 'No 9 1963-2008 2010 1 -81 18 55-315 15-20 68 30-35' in b[12]
    l=raw['Lviv']
    assert 'діяла з 1975 р.' in l[4] and '430 м' in l[4]
    assert '583,5' in l[5] and '–146 м, а покрівля – на –81 м' in l[5]
    assert 'висота 68 м' in l[5] and '90–165 м' in l[5]
    assert 'грудні 2008 р. насоси були затоплені' in l[5]
    assert '2010 р.' in l[2] and 'повністю затоплено' in l[2]
    section=dict(working='SLT-9',unit='m',
                 igs_2015_table2=dict(floor=-81,height=68,length=[55,315],width=[15,20],chambers=18),
                 lviv_2021_pp75_76=dict(floor=-146,roof=-81,height=68,length=[90,165],width=20,
                                      shaft_depths=dict(main=430,ventilation=430,skip=583.5)))
    history=[]
    for i,(years,end,levels) in enumerate(DATES,1):
        period=' '.join(s for s in (years,end,levels) if s)
        assert re.search('No ?'+str(i)+r'.{0,35}'+re.escape(period),b[12]),period
        history.append(dict(mine=i,operations=years,liquidation=end,levels=levels))
    samples=[]
    section=a[6].split('Solotvyno, mine no. 8 ')[1]+' '+a[7].split('251 ')[1].split('Fig. 4.')[0]
    for site,s in zip(['SLT-8','SLT-9','Mukachevo 6-T'],
                      re.split(r'Solotvyno, mine no. 9 |Mukachevo, borehole 6-T ',section),strict=True):
        for m in re.finditer(r'(\d+) (?:Sól|Niestandardowa).{0,168}?(?:\(hopper\)|szewron \(([ABCD, ]+)\))',s):
            n=m[1];tab=7 if n in ('29','30','34','116','1') else 6
            why=('hopper excluded p. 257' if not m[2] else 'ions in Table 3' if n in
                 ('14','15','18','27','28','1') else 'no Table 3 values')
            samples.append(dict(site=site,sample=n,habit='chevron' if m[2] else 'hopper remnant',
                fabric=m[2] or '',evidence=why,page=244+tab,url=SOURCES['2011'][1]+'#page='+str(tab)))
    assert '3, 8, 34, 116' in a[13]
    assert all('10.6 g/l to 17.6 g/l' in a[n] and '31.4 g/l to 58.3 g/l' in a[n] and
               re.search(r'22.4 (?:g/l )?to 39.0 g/l',a[n]) for n in [1,23])
    assert all(s+' g/l' in a[13] for s in ['11.6–17.8','31.4–58.3','22.4–39.0'])
    result=dict(sources={k:dict(file=f,url=u,sha256=h) for k,(f,u,h) in SOURCES.items()},
                mine9=section,reports_cited_only=refs,table2_p244=history,table1_pp250_251=samples,range_audit=recount())
    verify(result)
    return result
def verify(d):
    assert d['range_audit']==recount()
    assert len({r['number'] for r in d['reports_cited_only']})==11
    assert len(d['table2_p244'])==9
    samples=d['table1_pp250_251']
    assert Counter(r['site'] for r in samples)=={'SLT-8':1,'SLT-9':15,'Mukachevo 6-T':1}
    assert [r['sample'] for r in samples if r['habit']=='hopper remnant']==['3','8','34','116']
    assert [r['sample'] for r in samples if r['evidence']=='ions in Table 3']==['14','15','18','27','28','1']
    assert len({r['sample'] for r in samples})==17

if __name__=='__main__':
    d=replay()
    if '--write' in sys.argv:
        (ROOT/FILE).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    assert d==json.loads((ROOT/FILE).read_bytes())
    print('Replayed 11 archive leads, 9 histories and 17 samples.',d['range_audit'])

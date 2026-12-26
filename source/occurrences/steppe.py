"""Kumtor location audit and separate Kyrgyz map-sheet index."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,json,re
import pyogrio,shapely as sh
from pyproj import Transformer
from survey_frontiers import page,metres,url,digest
from inventory_inputs import INPUTS

def concession():
    p=page('kum21.pdf',63)
    assert '41º 52’ N and 78º 11’ E' in p
    location=(78+11/60,41+52/60)
    old=(76.68,42.78)
    text=page('kum21.pdf',67)
    assert 'Pulkovo 1942' in text
    corners=[[int(a.replace(',','')),int(b.replace(',',''))] for a,b in
             re.findall(r'Corner \d ([\d,]+) ([\d,]+)',text)]
    assert len(corners)==5
    border=sh.Polygon([(e,n) for n,e in corners])
    convert=Transformer.from_crs(4326,28414,always_xy=True)
    here,there=(sh.Point(convert.transform(*p)) for p in [location,old])
    assert border.contains(here) and border.distance(there)>150000
    return dict(corners_NE=corners,old=list(old),point=list(location),grid_EN=list(map(round,here.coords[0])),
      inside_m=round(border.boundary.distance(here)),outside_m=round(border.distance(there)),
      apart_m=metres(location,old),facility='KGZ0018')
def place(put):
    c=concession()
    put('KTR-1','KTR',*c['point'],'Kyrgyzstan','Issyk-Kul · Jeti-Oguz','Kumtor Mine',
        'Assumed active · 2024 yearbook','Gold','Silver','Mine area',url('kum21.pdf')+'#page=63',
        'Gold and silver · KGZ0018',file='gaps26/kum21.pdf',locator='Centerra §4, pp. 4-1 and 4-5',
        dated='Effective July 2020',position='Rounded to arcminutes. Checked in Pulkovo 1942, zone 14.',
        kg=c)
def chemistry():
    labels=[
      ['Zarm900-2','pyrite','Pit 10 · +900 m',2,'Quartz and sulphides in altered granosyenite'],
      ['Zarm900-3','pyrite','Pit 10 · +900 m',2,'Quartz and sulphides in altered granosyenite'],
      ['Zarm900-4','pyrite','Pit 10 · +900 m',2,'Disseminated sulphides in altered granosyenite'],
      ['Zarm900-7','pyrite','Pit 10 · +900 m',2,'Quartz and pyrite breccia in altered granosyenite'],
      ['Zarm720-12','pyrite with Pb sulphosalts ± arsenopyrite','Shaft · +720 m',3,'Brecciated veinlets in granosyenite'],
      ['Zarm720-13','sphalerite','Shaft · +720 m',3,'Polysulphide vein in granosyenite'],
      ['Zarm720-13','galena','Shaft · +720 m',3,'Polysulphide vein in granosyenite'],
      ['Zarm A','pyrite','Pit 11',2,'Quartz, sulphides and scheelite in metasediment'],
      ['Zarm A','arsenopyrite','Pit 11',2,'Quartz, sulphides and scheelite in metasediment'],
      ['Kt3994-3','pyrite','3,994 m bench · southern ore body',None,'Carbonate, quartz and K-feldspar breccia'],
      ['Kt3994-7','pyrite','3,994 m bench',None,'High-grade sulphide ore'],
      ['Am 10','pyrite (comparison text, p. 675)','Severny · shaft',None,'Pyrite vein with possible carbonate in metasediment']]
    txt=page('charm.pdf',10)
    assert 'VG5400' in page('charm.pdf',6)
    records=[]
    for j,(sample,host,where,stage,context) in enumerate(labels,1):
        _,txt=txt.split(sample+(' '+host.split()[0] if j!=12 else ''),1)
        part=re.search(r'((?:[\d,.]+±[\d,.]+ ){7}[\d.]+ [\d.]+)',txt)
        raw=part[1].split()
        assert len(raw)==9 and (f'Stage {stage}' in txt[:part.start()] if stage else 'Stage' not in txt[:part.start()])
        v=[float(t.split('±')[0].replace(',','')) for t in raw]
        txt=txt[part.end():]
        # Approximate recalculation from displayed values, using the paper's atmospheric references.
        gas=v[0]*v[5]*1.4e-6*v[6]/v[2]*10000
        star=v[2]*(1-295.5/v[6])/v[0]
        records.append(dict(row=j,site=('Charmitan' if j<10 else 'Kumtor' if j<12 else 'Amantaitau'),sample=sample,
              host=host,location=where,stage=stage,context=context,cells=raw,helium_check=round(gas,5),argon_check=round(star,5),lab_check=round(gas*21.66/15.58/1.4,5)))
    assert '21.66±0.24' in page('charm.pdf',6) and '15.58±0.17 Ra' in page('charm.pdf',6)
    return dict(source=url('charm.pdf'),sha256=digest('charm.pdf'),doi='10.1007/s00126-010-0299-2',
      gas=records,units=['⁴He · 10⁻⁸','²⁰Ne · 10⁻¹²','⁴⁰Ar · 10⁻⁸','⁸⁴Kr · 10⁻¹²','¹³²Xe · 10⁻¹²',
             '³He / ⁴He · Ra','⁴⁰Ar / ³⁶Ar','³He / ³⁶Ar · 10⁻⁴','⁴⁰Ar* / ⁴He'],
      stages=[
      [1,'Quartz, feldspar, scheelite','Deformed quartz I contains early scheelite. Later recrystallization complicates the age of sparse gold grains.',7],
      [2,'Quartz, pyrite, arsenopyrite, gold','Sulphide veinlets cut quartz I. Scheelite II replaces and cements broken scheelite I. Gold and pyrite inclusions occur in II. Its exact stage remains interpretive.',6],
      [3,'Polysulphides and electrum','Quartz III intergrows with sulphides. Lower-silver electrum cuts earlier silver-rich grains. The reported silver ranges overlap.',9],
      [4,'Quartz, carbonate, fluorite','Pyrite is tentative. Quartz IV was excluded from the cathodoluminescence study. No Table 3 gas row assigned.',7]],
      alloys=alloys())
def alloys():
    # Table 2 transcribed by column. Preserve dashes, parentheses and question marks.
    cols=[
     ['1/2','Gold in quartz I','81.2-83.3 17.5-18.0 <0.07-0.13 <0.05-0.21 <0.03 <0.05-0.10 <0.04 <0.03 5/2'],
     ['2','Gold with arsenopyrite','75.8-92.5 7.8-23.7 <0.07-0.71 <0.05-0.14 <0.03-0.10 <0.05-0.13 −_(0.60?) - 134/34'],
     ['2','Gold with pyrite and scheelite II','76.0-77.3_(86.3) 22.7-24.4_(15.4) 0.89-0.99_(0.37) <0.07 ≤0.05 <0.02 - <0.05 13/7'],
     ['2','Gold with Bi telluride or aurostibite in quartz I','86.8-95.8 3.6-9.0 0.16-0.27 <0.07-0.77? <0.05-0.10? <0.02-0.07 <0.03 <0.06 13/4'],
     ['3','Electrum with galena and sulphosalts','28.1-58.3 37.6-69.5 0.48-0.77 - <0.05-3.00 <0.02 <0.03-1.29? <0.06-0.38? 44/15'],
     ['3','Later electrum veinlets','48.5-58.3 37.6-49.6 0.50-0.71 - <0.05-0.33 <0.02 <0.03-0.56? <0.06-0.12? 5/5']]
    return [dict(stage=s,name=n,cells=[v.replace('_',' ') for v in raw.split()]) for s,n,raw in cols]
EDITIONS={
 '26':('Licence list · 3 Dec 2026','Лицензии',3,11),
 'all':('General · 3 Dec 2026','Лист1',2,9),
 '25':('General · 29 Dec 2025','Лист1',2,9),
 'cancel':('Cancellation register · 3 Dec 2026','Аннулированные',2,9),
 'issued':('Issued in 2024','Лист1',2,None)}
def provinces():
    meta,_,w,c=pyogrio.raw.read('/vsizip/'+Path('ne-admin1.zip').resolve().as_posix(),columns=['iso_3166_2'])
    return {k[3:]:sh.from_wkb(g) for k,g in zip(c[0],w) if k and k.startswith('KG-')}
def sheet(s):
    # Lebedev, Kartografia, §3.8, figs. 21 and 22. Accept complete single-sheet labels only.
    m=re.fullmatch(r'([JK])-([4][1-4])-(\d{1,3})',s.upper().replace('К','K').replace(' ','').replace('–','-'))
    if not m:return None
    band,col,n=m.groups()
    if not 1<=int(n)<=144:return None
    row,i=divmod(int(n)-1,12)
    x=6*(int(col)-31)+.5*i
    y=4*(ord(band)-64)-row/3
    return f'{band}-{col}-{int(n)}',[x,y-1/3,x+.5,y]
def province(s):
    s=s.casefold()
    return next((k for k,pat in [
        ('C','чуйск'),('Y','(?:иссык|ыссык)'),('J','(?:джалал|жалал)'),('O','ошск'),
        ('T','таласск'),('B','баткен'),('N','нарынск'),('GB',r'(?:г\.?\s*|город )?бишкек')] if re.match(pat,s)),'')
def category(s):
    s=s.strip().lower()
    # Search aids only. Keep the untranslated description and mixtures.
    return next((b for a,b in [
     ('вода|воды|^ппв$','Water / ППВ'),('золот','Gold'),('уголь|угля','Coal'),('пгс|песчан[ао]-?грав','Sand and gravel'),
     ('известняк','Limestone'),('суглин','Loam'),('нефт|газ','Oil and gas'),('песок|песк','Sand'),
     ('мрамор','Marble'),('гранит','Granite'),('гипс','Gypsum'),('глин','Clay'),('ртуть|ртутн','Mercury'),
     ('медь|медн','Copper'),('вол[ь]?фрам','Tungsten'),('сурьм','Antimony'),('соль|соли','Salt'),
     ('уран','Uranium'),('плавик|флюорит','Fluorite'),('свинец|свинц','Lead')] if re.search(a,s)),'Other / unclassified')
def source_rows(k):
    import openpyxl
    info,title,start,g=EDITIONS[k]
    wb=openpyxl.load_workbook('gaps26/kg'+k+'.xlsx',read_only=True,data_only=True)
    try:
        ws=wb[title]
        for i,r in enumerate(ws.iter_rows(min_row=start,max_col=12,values_only=True),start):
            if not any(v is not None and str(v).strip() for v in (r[1],r[2],r[6])):continue
            yield i,['' if v is None else ' '.join(str(v).split()) for v in r]
    finally:wb.close()
def register(read=source_rows):
    shapes=provinces()
    rows=[];sheets={};groups=defaultdict(lambda:defaultdict(list))
    for k,(_,_,start,g) in EDITIONS.items():
        for i,r in read(k):
            raw=r[g] if g else ''
            candidate=sheet(raw)
            code=province(r[4])
            label=''
            outcome='no sheet' if not raw else 'unparsed / multiple'
            if not r[1]:outcome="licence missing"
            elif candidate:
                key,rect=candidate
                tile=sh.box(*rect)
                if not code:outcome='region unresolved'
                elif not shapes[code].intersection(tile).area:outcome='province disagreement'
                else:
                    label=key
                    sheets[label]=[round(v,7) for v in rect]
                    outcome='sheet only'
            work=r[7] if g and re.fullmatch('[а-яА-Я]{1,2}',r[7]) else ''
            row=[k,i,r[1],r[2],r[4],r[6],category(r[6]),work,raw,label,outcome,code]
            for v in row[2:]:
                assert not re.search(r'\d{10,}|@',v),(k,i)
            rows.append(row)
            signature=(r[1],r[2],r[6])
            if all(signature):groups[signature][k].append(i)
    for row in rows:
        k,i,lic,name,_,mat=row[:6]
        other=groups.get((lic,name,mat),{})
        row.append({d:a[0] for d,a in other.items() if d!=k and len(a)==len(other[k])==1})
    return dict(rows=rows,sheets=sheets,editions={k:[title,sheetname,url('kg'+k+'.xlsx')] for k,(title,sheetname,_,_) in EDITIONS.items()},
        location=concession(),ministry=url('kgm.html'),grid=url('kgleb.pdf'),study=chemistry())

def export(d):
    with Path('../../Vugg-Kyrgyzstan.csv').open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow('edition row licence object region commodity search_class purpose_as_printed raw_sheet sheet decision region_test exact_text_links'.split())
        for r in d['rows']:w.writerow(r[:-1]+[' | '.join(f'{k}/{v}' for k,v in r[-1].items())])
    Path('../../Vugg-Tien-Shan.json').write_bytes((json.dumps({k:v for k,v in d.items() if k!='rows'},ensure_ascii=False,indent=2)+'\n').encode())
if __name__=='__main__':export(register())

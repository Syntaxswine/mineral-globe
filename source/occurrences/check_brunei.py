"""Check the original coal data and the later landmark, trade and fluid registers."""
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re

import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent / "gaps-bn"


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def page(name, p):
    with pdf.PdfDocument(str(BASE / name)) as doc:
        return doc[p-1].get_textpage().get_text_bounded()


def verify():
    inputs = rows("Vugg-Brunei-inputs.csv")
    assert {r["file"] for r in inputs} == {
        "1945.pdf", "ms.pdf", "heritage.html", "jogmec.pdf", "brooketon.pdf"}
    for row in inputs:
        content = (BASE / row["file"]).read_bytes()
        assert len(content) == int(row["bytes"]) and sha256(content).hexdigest() == row["sha256"], row
    # The position of the place name, piers and map symbols still requires a visual review.
    schedule = " ".join(page("ms.pdf", 3).split())
    listing = " ".join(re.sub("<[^>]*>", " ", (BASE / "heritage.html").read_text("utf8")).split())
    for text in (schedule, listing):
        assert "Lombong Arang Batu" in text and "62.205 ekar" in text
        assert "2.4km dari barat Pelabuhan Muara" in text.replace("2.4 km", "2.4km")
    assert "12 Tapak Lombong Arang Batu" in listing and "Daerah Brunei Muara 1888" in listing
    traffic = page("brooketon.pdf", 16)
    a, b = (int(s.replace(",", "")) for s in re.findall(r"([0-9]{3},[0-9]{3}) tons", traffic))
    assert b == 582412 and f"{a+b:,} tons" in page("brooketon.pdf", 17)
    assert "exclusive of coal consumed on the mines" in traffic
    text = {i: re.sub(r"\s+", "", page("jogmec.pdf", i)) for i in (29,166,167,168,170)}
    assert "65万トンを生産" in text[29] and "65万トンが輸出" in text[166]
    for phrase in ("Brooketon", "1.6km", "4.8m、7.2m、0.9m、1.2m、0.5m", "63°"):
        assert phrase in text[167], phrase
    for phrase in ("11.48%", "1.58%", "40.24%", "46.7%", "0.36%", "分析のベースは不明",
                   "BuangTawar", "Berambang", "1.5m、0.6m、0.48m"):
        assert phrase in text[168], phrase
    printed = page("jogmec.pdf", 170)
    # Select by the printed table boundaries, independent of the hand-entered rows.
    lines = [s.split() for s in printed.splitlines() if s.strip()]
    start = next(i for i, line in enumerate(lines) if line[0] == "Brooketon")
    end = next(i for i in range(start, len(lines)) if lines[i][0].startswith("図"))
    data = rows("Vugg-Brunei.csv")
    assert len(data) == end - start == 10
    counts = Counter()
    for n, (source, row) in enumerate(zip(lines[start:end], data), 1):
        _, _, _, field, zone, *rest = row.values()
        assert (row["pdf_page"], row["figure"], row["row"]) == ("170", "3.6-5", str(n))
        assert source[:-6] == field.split() + zone.split() and source[-6:] == rest[:6], n
        parts = source[-6:-2]
        if "n.a." in parts:
            assert not row["proximate_sum_pct"]
            flag = "incomplete"
        else:
            total = sum(map(Decimal, parts))
            assert total == Decimal(row["proximate_sum_pct"]), n
            flag = "closes" if total == 100 else "review"
        assert row["check"] == flag
        counts[flag] += 1
    assert counts == {"closes": 5, "incomplete": 2, "review": 3}
    print("Five source fingerprints, schedule, production distinction and 60 coal fields replayed.", counts)




def public(data, mines, read, manifest):
    import json
    keys = ['Brunei.md','Brunei.csv','Brunei-inputs.csv','Brunei-trade.csv','Brunei-area.csv',
            'Brunei-sources.csv','Malaysia-Raman.csv','Malaysia-spectra.csv',
            'Malaysia-growth.csv','Malaysia-thermal.csv','Malaysia-study.json']
    for part in keys:
        name = 'Vugg-' + part
        assert sha256((ROOT/name).read_bytes()).hexdigest() == manifest['audits'][name]
    study = json.loads((ROOT/'Vugg-Malaysia-study.json').read_bytes())
    blob = (ROOT/'index.html').read_bytes().split(b'const borneoStudy=',1)[1]
    assert json.JSONDecoder().raw_decode(blob[:160000].decode('utf8',errors='ignore'))[0] == study
    area = study['area']
    assert read('Vugg-Brunei-area.csv') == [{k:str(v) for k,v in area.items()}]
    assert area['candidate_GR'] == 6057 and area['other_GR'] == 2066
    assert area['gap_m'] == 13.71 and area['other_gap_m'] == 1225.19
    key = 'BNC-Brooketon'
    assert {k for k,v in mines.items() if v[3]=='Brunei Darussalam'} == {key}
    r=mines[key]
    assert r[:5]==[115.057,5.036,'Brooketon Colliery','Brunei Darussalam','Coal']
    assert r[6]=='Past Producer' and key not in data['details']
    assert data['regional'][key]['source']=='BNC'
    bn, = (row for row in data['world'] if row['code']=='BN')
    assert bn['by_inventory']=='BNC 1' and bn['point_records']==bn['public_records']==1
    assert study['coal']==read('Vugg-Brunei.csv')
    assert study['trade']==read('Vugg-Brunei-trade.csv')
    assert [{k:str(v) for k,v in r.items()} for r in study['heating']]==read('Vugg-Malaysia-thermal.csv')
    assert study['growth']==read('Vugg-Malaysia-growth.csv')
    assert len(study['growth'])==11 and sum(v['site']=='Bau' for v in study['growth'])==8
    raw = {r['file']:r for r in read('Vugg-regional-sources.csv')}
    for row in read('Vugg-Brunei-inputs.csv')+read('Vugg-Brunei-sources.csv'):
        registered = raw['gaps-bn/'+row['file']]
        assert registered['input_or_query']==study['links'][row['file']]==row['url']
        for key in ('sha256','bytes'):
            assert registered[key]==row[key]
    check_values(study,read)


def check_values(study,read):
    trade=study['trade']
    assert [int(r['year']) for r in trade]==list(range(1883,1942))
    assert [int(r['year']) for r in trade if '(a)' in r['exports_long_tons']]==list(range(1906,1912))
    for field,expected in zip(('sales_long_tons','exports_long_tons','export_Straits_dollars'),
                              (597176,315396,2688120)):
        vals=[re.match(r'^([\d,]+)',r[field]) for r in trade]
        assert sum(int(m[1].replace(',','')) for m in vals if m)==expected
    by_sample={r['sample']:r for r in study['samples']}
    assert len(by_sample)==25 and Counter(s['site'] for s in by_sample.values())==dict(Tersang=6,Selinsing=10,Penjom=9)
    cells=read('Vugg-Malaysia-Raman.csv')
    peaks=read('Vugg-Malaysia-spectra.csv')
    assert len(cells)==len({r['cell'] for r in cells})==225
    assert len(peaks)==len({r['cell'] for r in peaks})==250
    assert sum(bool(r['entry']) for r in peaks)==54
    for row in cells:
        s=by_sample[row['sample']]
        index=study['meta']['gases'].index(row['gas'])
        assert row['cell']=='GASRATIO!'+chr(78+index)+str(s['xls'])
        assert row['s1_mol_pct']==str(s['workbook'][index])
        assert int(row['table3_mol_pct'])==s['printed'][index]
    for row in peaks:
        s=by_sample[row['sample']]
        index=study['meta']['shifts'].index(row['band_cm_1'])
        assert row['cell']=='GASRATIO!'+chr(68+index)+str(s['xls'])
        assert row['entry']==str(s['signals'][index])
    assert [r['cell'] for r in cells if r['s1_mol_pct']=='nd']==['GASRATIO!O27']
    assert by_sample['PEN-1']['signals'][1:4]==[635,'',6300]
    assert by_sample['PEN-1']['printed'][1:3]==[0,100]
    heat=study['heating']
    assert len(heat)==58 and [r['Th_C'] for r in heat[:10]]==[r['Th_C'] for r in heat[10:20]]
    printed=[r for r in heat if r['reported_wt_pct']!='nd']
    assert len(printed)==22 and all(r['type']=='I' for r in printed)
    assert len([r for r in printed if r['site']=='Penjom'])==9
    for r in heat:
        if r['FPD_C']=='nd':
            assert r['calculated_wt_pct']==''
            continue
        x=abs(float(r['FPD_C']))
        assert abs(x*(1.78+x*(.000557*x-.0442))-float(r['calculated_wt_pct']))<=.00000051
    assert [(r['table'],r['row']) for r in printed if abs(float(r['calc_minus_reported']))>.005]==[(1,27),(2,19)]


def sources():
    import malaya
    import brooketon
    verify()
    for name,content in malaya.products().items():
        assert (ROOT/name).read_bytes()==content,name
    assert brooketon.table('-area')==[{k:str(v) for k,v in brooketon.placement().items()}]
    fragments={
        ('mmn18.pdf',209):['Lombong Arang Batu di Pekan Muara'],
        ('mmn18.pdf',210):['62 ekar ataupun 25.7 hektar'],
        ('str.pdf',1):['Brooketon Colliery'],
        ('pen.pdf',7):['growth zones crosscut by quartz veinlets','disrupted by fracturation'],
        ('pen.pdf',8):['SEL-R032'],
        ('bau.pdf',7):['stibnite crosscut massive skarn'],
        ('bau.pdf',8):['cross cut recrystallized limestone','quartz veining cut the silicified breccias'],
        ('bau.pdf',10):['arsenolite','overgrown upon both native arsenic and arsenopyrite'],
        ('bau.pdf',13):['daughter mineral is halite','cross cuts the calcic skarn and Type 2 veins'],
    }
    for (file,p),phrases in fragments.items():
        raw=' '.join(page(file,p).replace('\x02','').split())
        for phrase in phrases:
            assert phrase in raw,(file,p,phrase)
    for name,phrase in [('history','big roundabout is at the end'),('tunnel','bulatan pusing keliling'),
                        ('er','north of the roundabout where Jalan Muara meets the Muara Tutong Highway')]:
        raw=re.sub('<[^>]*>', ' ', (BASE/(name+'.html')).read_text('utf8'))
        assert phrase in ' '.join(raw.split())
    print('Replayed two reserves, junction, 225 gas comparisons, 250 channel cells, 58 thermal rows and text anchors.')


if __name__=='__main__':
    import json
    sources()
    check_values(json.loads((ROOT/'Vugg-Malaysia-study.json').read_bytes()),rows)

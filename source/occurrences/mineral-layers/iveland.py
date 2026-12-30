"""Check the page addresses behind the Iveland reading. Run from source/occurrences."""
import csv,hashlib,io,sys
from pathlib import Path
import pypdfium2 as pdf
root=Path(__file__).resolve().parents[3]
url='https://njg.geologi.no/images/NJG_articles/NGT_14_3_4_211-311.pdf'
fingerprint='6d4ab84b3dcd71fffa89123f192bd16ea281db0162180e36055ae5632e5b6688'
# Case, catalogue ID, PDF page, printed locator, anchors, observation, scope.
notes=[
('L01','189645',23,'67 · Ljosland 5 / Knipan 2',['67. Ljosland 5','alvite','magnetite'],
 'Small test pit. The list includes fergusonite and alvite.','Compare historical zircon terminology on p. 286.'),
('L01','189702',20,'53 · Mølland 2',['53. Mølland 2','dump','euxenite'],
 'Magnetite and euxenite on the dump.','Different accessory list and sampling context.'),
('L01','189611',7,'2 · Tveit 2',['2. Tveit 2','alvite, garnet, monazite'],
 'Entry names alvite, garnet, monazite and magnetite.','Number match only. Check the correspondence to Varmekrekken.'),
('L01','189691',13,'22 · Ivedal 3',['22.', 'overgrown','beryl and magnetite'],
 'Beryl and magnetite on an overgrown quarry dump.','A dump sample cannot locate a growth zone.'),
('L06','189636',15,'32 · Ertveit 4 / Lille Øigard',['32. Ertveit 4','euxenite, monazite and magnetite'],
 'Euxenite as well as monazite and magnetite.','The paper does not specify the dominant rare earth in that monazite.'),
('L06','189637',15,'33 · Ertveit 5',['33. Ertveit 5','20 m north','few shots','rich in quartz'],
 'About 20 m north of no. 4. Little blasting. Quartz-rich dike with magnetite.','Map separation about 57 m. Exposure differs. No absence inference.'),
('L01','49632',16,'39 · Skripeland 1',['39. Skripeland','tantalite and zircon','blades of cleavelandite'],
 'Zircon is named. Cleavelandite blades cut microlite.','Same numbered working. MED row lacks zircon.'),
('L01','189452',17,'41 · Landås 1',['41. Landås','intersected by a younger dike','cleavelandite and quartz'],
 'Younger cleavelandite–quartz dike cuts microcline–quartz pegmatite.','A local relative age. No date on an individual zircon.'),
('L01','189452',18,'41 · Landås 1 continued',['muscovite, zircon, garnet'],
 'Zircon is listed with the younger dike.','An inclusion or inherited grain can predate its host.'),
('L34','189452',40,'Figure 11 · Landås 1',['Fig. Il.','partly replaced','spessartite'],
 'Etched beryl partly replaced by cleavelandite and historical spessartite.','Test the modern garnet label separately from the observation.'),
('L34','49632',41,'Figure 12 · Skripeland 1',['Fig. 12.','inner part','outer part'],
 'Beryl rim preserved around an interior partly replaced by cleavelandite.','The caption does not identify the replacement as garnet.'),
('L01','',76,'Sequence §5',['zircon or alvite','earliest'],
 'Author groups alvite with early zircon.','District interpretation. No new identification.'),
('L06','',95,'Summary §§1 and 5',['monazite and xenotime','zircon and alvite'],
 'Author places monazite and zircon minerals early in crystallisation.','District interpretation. Do not date individual grains from a list.')]
def check():
    path=Path('iveland.pdf')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==fingerprint
    with (root/'Vugg-Overprint-records.csv').open(encoding='utf8')as f:
        lookup={(r['candidate'],r['code']):r for r in csv.DictReader(f) if r['source']=='MED'}
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow('candidate med_code med_row med_status printed_page pdf_page locator observation scope url pdf_sha256'.split())
    with pdf.PdfDocument(str(path))as doc:
        assert len(doc)==103
        for tag,code,page,loc,terms,reading,scope in notes:
            text=' '.join(doc[page-1].get_textpage().get_text_range().split())
            assert all(t in text for t in terms),(page,terms)
            rec=lookup[tag,code] if code else {}
            w.writerow([tag,code,rec.get('original_row',''),rec.get('evidence',''),page+210,page,loc,reading,scope,url+'#page='+str(page),fingerprint])
    target=root/'Vugg-Overprint-Iveland.csv'
    if '--write' in sys.argv:target.write_bytes(out.getvalue().encode())
    else:assert target.read_bytes()==out.getvalue().encode()
    print('Checked 13 Iveland references including both replacement figures and the original page numbers.')
if __name__=='__main__':check()

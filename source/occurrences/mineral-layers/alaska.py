"""Run from source/occurrences with mount.pdf and juneau.pdf, optionally --write."""
import csv,io,sys,hashlib,re,math
from pathlib import Path
import pypdfium2 as pdf
root=Path(__file__).resolve().parents[3]
def sha(data):return hashlib.sha256(data).hexdigest()
spec={
 'L02':('mount','https://pubs.usgs.gov/of/2004/1266/of2004-1266.pdf','3dddd11e090c93485460afe885df9b6f65751358aefd564682413d94c02b2129'),
 'L13':('juneau','https://pubs.usgs.gov/of/2003/0456/pdf/of03-456.pdf','37b7dc61bd786551e7f636866a4e436f23005a6890cec5784ff36e8fe3d152fd')}
qualification={
 'MH129':'Ore field renders pentlandlte in extracted text. Geological description names pentlandite. Marcasite interpreted as probably retrograde after pyrrhotite.',
 'MH150':'Question mark on pentlandite. Description reports partly altered pyrrhotite in hornfels near gabbro.',
 'MH144':'Fault hanging wall. Marcasite interpreted as probable alteration of pyrrhotite.',
 'JU156':'Pyrrhotite in schist-hosted veins. Pyrite in veins within an altered diorite sill.',
 'JU160':'Pyrite in three quartz veins in biotite gneiss.'}
def review():
    out=io.StringIO()
    w=csv.writer(out,lineterminator='\n')
    w.writerow('candidate med_code med_row target med_status ardf_id match offset_m pdf_page ore_field locator interpretation source pdf_sha256'.split())
    with (root/'Vugg-Overprint-records.csv').open(encoding='utf8')as f:records=list(csv.DictReader(f))
    counts=[]
    for key,(file,url,expected) in spec.items():
        f=Path(file+'.pdf')
        assert sha(f.read_bytes())==expected
        pages=[]
        with pdf.PdfDocument(str(f)) as doc:
            for j,page in enumerate(doc,1):
                text=' '.join(page.get_textpage().get_text_range().split())
                m=re.search(r'ARDF no.: (\w+) Latitude: ([0-9.]+).*?Longitude: ([0-9.]+)',text)
                if m:pages.append((m[1],j,float(m[2]),-float(m[3]),text))
        n=0
        for r in records:
            if r['candidate']!=key or r['evidence']!='listed' and r['code'] not in ['201230','196692','197105','196190']:continue
            lat,lon=float(r['latitude']),float(r['longitude'])
            name=r['name'].lower()
            matches=[]
            for code,page,y,x,text in pages:
                dist=111195*math.hypot(y-lat,(x-lon)*math.cos(math.radians(lat)))
                label=text.partition('Site name(s):')[2].partition('Site type:')[0].strip().lower()
                prefix=re.split('[;(,]',label)[0].strip()
                if dist>=50:continue
                if code.lower() in name:method='ARDF ID'
                elif prefix and prefix!='unnamed' and name.startswith(prefix):method='name prefix'
                else:continue
                matches.append((code,page,dist,text,method))
            assert len(matches)==1,(name,len(matches))
            code,page,distance,t,method=matches[0]
            ore=t.partition('Ore minerals:')[2].partition('Gangue minerals:')[0].strip()
            assert ore and len(ore)<420
            status='named' if r['mineral'].casefold()in ore.casefold() else 'unlisted'
            if code=='MH129':
                assert 'pentlandlte' in ore and 'pentlandite' in t.partition('Geologic description:')[2]
                status='check spelling'
            if code=='MH150':
                assert 'pentlandite (?)'in ore
                status='tentative'
            assert (status!='unlisted')==(r['evidence']=='listed')
            w.writerow([key,r['code'],r['original_row'],r['mineral'],r['evidence'],code,method,round(distance,1),page,status,
                'Ore minerals'+(' and Geologic description' if code in qualification else ''),qualification.get(code,''),url+'#page='+str(page),expected])
            n+=1
        counts.append(n)
    assert counts==[20,31]
    target=root/'Vugg-Overprint-Alaska.csv'
    if '--write'in sys.argv:target.write_bytes(out.getvalue().encode())
    else:assert target.read_bytes()==out.getvalue().encode()
    print('47 listed records and four unlisted comparisons traced to two USGS reports.')
if __name__=='__main__':review()

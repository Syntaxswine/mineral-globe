"""Read the three official producer indexes, retrieve public KMZs only when requested."""
import sys, re, zipfile
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

indexes=[["https://www.geologyontario.mndm.gov.on.ca/mines/data/google/MDI/files/PRODUCING%20MINE/doc.kml","ont0.kml"],["https://www.geologyontario.mndm.gov.on.ca/mines/data/google/MDI/files/PAST%20PRODUCING%20MINE/doc.kml","ont1.kml"],["https://www.geologyontario.mndm.gov.on.ca/mines/data/google/MDI/files/PAST%20PRODUCING%20MINE%20(LOW%20TONNAGE)/doc.kml","ont2.kml"]]
def tiles():
    for j,(base,name) in enumerate(indexes):
        text=Path(name).read_text(encoding='utf-8-sig')
        refs=re.findall(r'<href>(files/[-0-9._]+\.kmz)</href>',text)
        assert len(refs)==text.count('<NetworkLink>') and refs
        for ref in refs:
            yield j,base.rsplit('/',1)[0]+'/'+ref,'ontario/'+str(j)+'_'+ref[6:]
def get(tile):
    _,url,f=tile
    if Path(f).exists():return
    try:
        with urlopen(Request(url,headers={'User-Agent':'VuggAtlas/1.0 geological research'}),timeout=16) as r:data=r.read()
        with zipfile.ZipFile(BytesIO(data)) as z:assert b'Placemark' in z.read('doc.kml')
        Path(f).write_bytes(data)
    except Exception as exc:print(f,str(exc)[:90])
if __name__=='__main__' and '--download' in sys.argv:
    Path('ontario').mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(get,tiles()))
    print('Ontario KMZs',sum(Path(f).exists()for _,_,f in tiles()))

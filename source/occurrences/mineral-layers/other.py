"""Build the optional, role-specific check. Never modify the catalogue or membership table."""
import base64, csv, gzip, hashlib, io, json, re, sys, zipfile
from pathlib import Path

directory=Path(__file__).resolve().parent
root=directory.parents[2]
archive=directory.parent/'mrds.zip'
target=directory/'other.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
digest=sha(archive.read_bytes())
assert digest=='31be4baaa86b082787bc74989146183db21badf7157db39b3f0a6fe0b38a5477'
html=(root/'index.html').read_bytes()
catalog=gzip.decompress(base64.b64decode(html.split(b'const bytes=Uint8Array.from(atob("')[1].split(b'"')[0]))
keys={k for k in json.loads(catalog)['items'] if re.fullmatch('[a-z]+',k)}
hits={}
with zipfile.ZipFile(archive)as z,io.TextIOWrapper(z.open('mrds.csv'),encoding='latin1',newline='')as f:
    for i,r in enumerate(csv.DictReader(f),2):
        names={s.strip().lower() for s in r['other_matl'].split(',')}
        keep=keys&names
        if keep:
            assert r['dep_id'] not in hits
            hits[r['dep_id']]=[i,*sorted(keep)]
assert hits['10014906']==[14700,'pyrite'] and hits['10101915']==[99335,'pyrite']
result=dict(archive='mrds.zip',sha256=digest,field='mrds.csv · other_matl',keys=sorted(keys),rows=hits)
data=(json.dumps(result,separators=(',',':'),sort_keys=True)+'\n').encode()
if '--write' in sys.argv:target.write_bytes(data)
assert target.read_bytes()==data
print('Verified',len(hits),'MRDS additional-material rows and',len(keys),'single-word keys.')

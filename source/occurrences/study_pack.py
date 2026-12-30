"""Compare exact public JSON bytes after decompressing one embedded register."""
from pathlib import Path
import base64,gzip

def verify_register(root,name):
 html=(root/'index.html').read_bytes()
 marker=f'/*register:{name}*/"'.encode()
 assert html.count(marker)==1,name
 start=html.index(marker)+len(marker)
 raw=base64.b64decode(html[start:html.index(b'"',start)],validate=True)
 expected=(root/('Vugg-'+name+'.json')).read_bytes()
 assert gzip.decompress(raw)==expected,name
 assert expected.strip()not in html,name

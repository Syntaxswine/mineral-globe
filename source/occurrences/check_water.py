"""Content and source checks for public water and archive panels."""
from pathlib import Path
from collections import Counter
import hashlib,json,csv,base64
from decimal import Decimal

root=Path('../..')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(name):
 with (root/f'Vugg-Water-{name}.csv').open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def verify(original=False):
 m=json.loads((root/'provenance.json').read_bytes())
 assert len(m['water_audits'])==13
 for f,h in m['water_audits'].items():assert sha(root/f)==h
 raw=(root/'Vugg-Water-study.json').read_bytes().strip()
 page=(root/'index.html').read_bytes()
 assert b'const waterStudy='+raw+b';' in page
 for tag in ('Koro','Qarhan'):
  assert base64.b64encode((root/('Vugg-'+tag+'.svg')).read_bytes()) in page
 d=json.loads(raw)
 s=read('screen')
 assert len(s)==len(d['water'])==11185
 assert len(d['tiles'])==12
 boundary=read('boundary')
 hits=Counter(t['id']for t in boundary)
 assert len(hits)==1271 and len(boundary)==2328
 delta=Counter()
 wet=Counter()
 for t in boundary:
  change=1 if t['included']=='1' else -1
  delta[t['id']]+=change
  if 0<int(t['occurrence'])<=100:wet[t['id']]+=change
 for t in s:
  label=t['id']
  i,n,k,h,u,missing,ties=d['water']['Bukuka' if label=='KUK-1 box II' else label[3:]]
  assert d['tiles'][i]==t['tile']
  assert [n,k,h,u,missing,ties]==[int(t[f])for f in ('valid','positive','at_least_50','at_least_90','missing','boundary_cells')]
  assert n>=k>=h>=u>=0 and n+missing==int(t['cells'])
  assert ties==hits[label] and n-int(t['scan_valid'])==delta[label]
  n2=int(t['scan_valid'])
  assert (2*h>=n and n>0)==(int(t['scan_half'])*2>=n2 and n2>0)
  assert (n>=25)==(n2>=25)
  assert (k>0)==(k-wet[label]>0)
 summary=read('coverage')
 assert len(summary)==17
 assert [sum(int(t[k])for t in summary)for k in ['screened','open','eligible','water','no_detection']]==[11184,5522,5072,12,2756]
 with (root/'Vugg-Maus-areas.csv').open(encoding='utf-8-sig')as f:
  leads={t['id']for t in csv.DictReader(f)if t['positions']=='0' and t['tang_overlaps']=='0'}
 assert len(leads)==20417
 assert {t['id']for t in s if t['id']=='MV-42490' and t['open']=='0' and t['valid']=='13487'}=={'MV-42490'}
 assert [(t['open'],t['valid'],t['positive'])for t in s if t['id']=='MV-3391']==[('0','13815','0')]
 assert all((t['id']in leads)==(t['open']=='1')for t in s)
 for r in summary:
  items=[t for t in s if t['unit']==r['code']and t['id'].startswith('MV-')]
  assert len(items)==int(r['screened'])
  ok=[t for t in items if t['id']in leads and int(t['valid'])>=25]
  assert len(ok)==int(r['eligible']) and sum(int(t['majority'])for t in ok)==int(r['water'])
  assert sum(int(t['positive'])==0 for t in ok)==int(r['no_detection'])
 cells=read('inclusions')
 assert len(cells)==96 and len(d['lab'])==12 and sum(int(row[3])for row in d['lab'])==171
 for i,c in enumerate(cells):
  line=d['lab'][i//8]
  assert line[:4]==[c[k]for k in ['sample','depth_m','age_ka','n']]
  assert c['mean']==line[4+i%8] and c['unit']==('g/L'if i%8<3 else 'mg/L')
 assert len(d['solids'])==13 and all(sum(map(int,row[2:]))==100 for row in d['solids'])
 assert len(d['pools'])==13
 assert len(d['ions'])==12
 for state,total in [('O','-0.0001'),('R','0.0002')]:
  assert sum(Decimal(r[2])*charge for r,charge in zip([r for r in d['ions'] if r[0]==state],(1,1,1,2,-1,-2),strict=True))==Decimal(total)
 assert len(d['corners'])==31 and len(d['tests'])==27 and len(d['history'])==7
 assert [r[7] for r in d['tests'][::9]]==[96.157813,12.265285,0]
 if original:
  import water_mines as w, water_maps
  for label,fn in [('Koro',water_maps.koro),('Qarhan',water_maps.qarhan)]:
   assert fn().encode()==(root/('Vugg-'+label+'.svg')).read_bytes()
  for r in read('sources'):assert sha(w.D/r['file'])==r['sha256']
  files,study=w.products(w.screens(True))
  assert d==study
  for name,entries in files.items():
   assert [{k:str(v)for k,v in row.items()}for row in entries]==read(name),name
 print('Verified 11,184 water tests, Bukuka box, 2,328 boundary cells, Koro-Samyr and 96 halite means.')
if __name__=='__main__':
 import sys
 verify('--sources' in sys.argv)

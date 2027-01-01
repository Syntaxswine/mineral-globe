"""Replay the study files archived by name in Vugg-Harbour-sources.csv."""
from collections import Counter
import csv
extra={
 "sml.pdf": "https://www.nepa.gov.jm/sites/default/files/2021-10/SML%20173%20EIA%20Volume%20I%20-%20Final%20-%20NJBP%20II%20-%20CDA%20-%20August%203%2C%202021%20.pdf",
 "myb.pdf": "https://pubs.usgs.gov/myb/vol3/2024/myb3-2024-jamaica.pdf",
 "germany.pdf": "https://link.springer.com/content/pdf/10.1007/s00126-023-01173-z.pdf",
 "germany.html": "https://link.springer.com/article/10.1007/s00126-023-01173-z",
 "g1.pdf": "https://static-content.springer.com/esm/art%3A10.1007%2Fs00126-023-01173-z/MediaObjects/126_2023_1173_MOESM1_ESM.pdf",
 "g2.xlsx": "https://static-content.springer.com/esm/art%3A10.1007%2Fs00126-023-01173-z/MediaObjects/126_2023_1173_MOESM2_ESM.xlsx",
 "g3.xlsx": "https://static-content.springer.com/esm/art%3A10.1007%2Fs00126-023-01173-z/MediaObjects/126_2023_1173_MOESM3_ESM.xlsx",
 "g4.xlsx": "https://static-content.springer.com/esm/art%3A10.1007%2Fs00126-023-01173-z/MediaObjects/126_2023_1173_MOESM4_ESM.xlsx",
 "oz.pdf": "https://pmi.spmi.ru/pmi/article/download/14861/14731"
}
def studies(d,root,table,urls,sha):
 import fitz,openpyxl
 sources=[];pages=[]
 for f,url in {**urls,**extra}.items():
  path=(d.parent/'portal72' if f=='oz.pdf' else d)/f
  raw=path.read_bytes()
  sources.append(dict(file=f,url=url,bytes=len(raw),sha256=sha(raw)))
  if 'MOESM'in url:assert url.split('/')[-1]in (d/'germany.html').read_text(encoding='utf8')
  if f.endswith('.pdf'):
   with fitz.open(path)as pdf:
    for n in {'germany.pdf':[1,4,6,7,8,9,10,19,20],'sml.pdf':[43],'myb.pdf':[5],'oz.pdf':[21,22,24],'g1.pdf':[1]}[f]:
     p=pdf[n-1]
     pages.append(dict(file=f,page=n,gray_sha256=sha(p.get_pixmap(colorspace=fitz.csGRAY,alpha=False).samples),url=url+'#page='+str(n)))
     if f=='sml.pdf':assert '8,335' in p.get_text()
     if f=='myb.pdf':assert '4,000,000eC1' in ''.join(p.get_text().split())
 table('sources',sources);table('pages',pages)
 with (root/'Vugg-Yearbook.csv').open(encoding='utf-8-sig',newline='') as f:jm=[r for r in csv.DictReader(f)if r['code']=='JM']
 descriptions={
 'JAM0004':('4900000','Nain is also a refinery location. No mine centroid supplied. Check the inactive footnote.'),
 'JAM0005':('1800000','Manchester names a parish. The refinery at Halse Hall cannot locate the ore.'),
 'JAM0006':('5400000','Discovery Bay cannot stand in for a pit. Compare SML 172 and 173 with the project description on PDF 43.'),
 'JAM0007':('4000000','Russell Place shares C1 capacity with Schwallenburgh. No separate total or footprint.'),
 'JAM0008':('4000000','Schwallenburgh shares C1 capacity with Russell Place. No separate total or footprint.'),
 'JAM0011':('','The Hodges test records 14-1 and 14-51 name clay and sand. Neither identifies this silica operation.'),
 'JAM0012':('','Claredon in the name, Clarendon in the parish. The Rockfort plant and Kingston limestone point JMQ-222 do not locate this mine.')}
 assert len(jm)==len(descriptions)and all(not x['site'] for x in jm)
 year=[]
 for x in jm:
  k=x['facility'];cap,note=descriptions[k]
  year.append(dict(key=k,entry=x['entry'],name=x['name'],parish=x['division'],status=x['status'],commodity=x['commodity'],form=x['form'],descriptor=x['descriptor'],
   estimate_t=cap,shared='C1' if k in ('JAM0007','JAM0008')else'',note=note,file='myb.pdf',page=5,url=extra['myb.pdf']+'#page=5'))
 table('yearbook',year)
 book=lambda n:openpyxl.load_workbook(d/f'g{n}.xlsx',data_only=False)
 def val(v):return ''if v is None else str(v)
 def fields(s,i,n):
  assert all(c.data_type in ('n','s')for c in s[i][:n])
  assert not any(c.value!=None for c in s[i][n:])
  return [val(c.value)for c in s[i][:n]]
 thermal=[];direct=[];cells=[];leach=[]
 s=book(2).worksheets[0]
 assert s.max_row==205 and s['B6'].value=='Sample'
 for i in range(7,206):
  rec=dict(key=f'T{i}',sheet=s.title,row=i,match='')
  rec.update(zip('no inclusion unit area host shape size_um Th_C salinity_wt mode Tfm_C ice_C hh_C cla_C FIA origin group'.split(),fields(s,i,17),strict=True))
  assert int(rec['no'])==i-6
  thermal.append(rec)
 def analytes(s,i,key,lo,hi,unit):
  for j in range(lo,hi+1):
   label=s.cell(8 if unit=='µg/g'else 9,j).value
   if unit=='µg/g':assert s.cell(9,j).value=='µg/g'
   c=s.cell(i,j);v=c.value
   if v is None:kind='blank'
   elif type(v)in(int,float):kind='number'
   else:assert v[0]=='<'and float(v[1:])>=0;kind='limit'
   cells.append(dict(key=key,cell=c.coordinate,analyte=label,unit=unit,kind=kind,value=val(v)))
 for j,s in enumerate(book(3).worksheets):
  q=int(j==2);hi=48 if q else 50
  assert s.max_row==(85,63,62)[j]and s.cell(8,6+q).value=='Fluid inclusion ID'and s.cell(8,hi).value=='Bi209'
  for i in range(10,s.max_row+1):
   a=fields(s,i,hi);key='SCP'[j]+str(i)
   assert int(a[0])==i-9
   r=dict(key=key,sheet=s.title,row=i,no=a[0],unit=a[1],region=a[2]if q else s.title,location=a[2+q],sample=a[3+q],host=a[4+q],
    inclusion=a[5+q],group=a[6+q],Th_C=a[7+q],salinity_wt=a[8+q],match='',repeat='')
   analytes(s,i,key,10+q,hi,'µg/g')
   candidates=[t for t in thermal if t['inclusion']==r['inclusion']]
   if candidates:
    t,=candidates
    assert not t['match']and all(r[k]==t[k]for k in ['unit','host','group'])
    assert all(abs(float(t[k])-float(r[k]))<1e-6 for k in ['Th_C','salinity_wt'])
    r['match']=t['key'];t['match']=key
   direct.append(r)
 for r in direct:
  r['repeat']=' '.join(t['key']for t in direct if t['key']!=r['key']and t['inclusion']==r['inclusion'])
 s=book(4)['Crush-leach data']
 assert 'ppm' in s['E8'].value
 for i in (10,11,12):
  a=fields(s,i,11)
  leach.append(dict(key=f'L{i}',sheet=s.title,row=i,location=a[0],unit=a[1],sample=a[2],host=a[3]))
  analytes(s,i,f'L{i}',5,11,'ppm')
 for k,data in [('fluids',direct),('thermal',thermal),('leaches',leach),('cells',cells)]:table(k,data)
 print('Chemistry',len(cells),Counter(r['kind']for r in cells),[r['key']for r in direct if r['repeat']])
 table('growth',[dict(key=k,place=p,relation=m,evidence=e,limit=b,file=f,page=n,locator=loc,url=extra[f]+'#page='+str(n))for k,p,m,e,b,f,n,loc in growth])

growth=[
 ('BK1','Bukuka · low-angle veins 3, 4 and 6','Association','Quartz with molybdenite, bismuthinite and wolframite, with few other sulphides.','No order within the list and no sample-to-pit assignment.','oz.pdf',21,'p. 100 · low-angle veins'),
 ('BK2','Bukuka · Machekha and Ozernaya','Replacement','Coarse grey quartz replaces fine quartz in the steep veins.','Local succession. Pit 18 is not established.','oz.pdf',21,'p. 100 bottom → p. 101 top'),
 ('BK3','Bukuka · Machekha and Ozernaya','Replacement','Coarse milky quartz replaces the grey quartz.','Vein-scale observation. No correlation to a modern sample.','oz.pdf',22,'p. 101 · opening paragraph'),
 ('BK4','Bukuka · Machekha and Ozernaya','Cutting and replacement','Later fine white quartz, comb or drusy quartz and chalcedony cut or replace the milky quartz.','No internal order assigned to the later group.','oz.pdf',22,'p. 101 · quartz varieties'),
 ('BK5','Bukuka · steep veins','Late void fill','Chalcedony and fluorite occupy marginal openings and fractures late in the sequence.','A void filling cannot date every instance of either mineral.','oz.pdf',22,'p. 101 · margins and faults'),
 ('BK6','Bukuka · steep veins','Repeated mineral','Early colourless fluorite and later coloured fluorite associated with sulphides occur in a multi-stage vein history.','Species alone cannot identify a generation.','oz.pdf',22,'p. 101 · fluorite'),
 ('BK7','Bukuka · steep veins','Qualification','The description of barren late material sits beside a report of fine dusty wolframite. The English summary also mentions fine material.','Do not encode a hard absence of tungsten. The pit 18 link remains open.','oz.pdf',22,'p. 101 · compare p. 103, PDF 24'),
 ('DE1','Piesberg quarry','Two generations','Early quartz I precedes quartz II. The authors compare group A inclusions in I with group B in II here.','Local interpretation only. Fluid group labels are not a regional clock.','germany.pdf',7,'p. 1149 · see also pp. 1151–1152'),
 ('DE2','Perm Mine · Perm-4','Intergrowth','Elongate quartz is intergrown with sphalerite ore. The group B inclusions described in that quartz are quartz-hosted.','No direction of growth inferred. The photo does not identify each analysis.','germany.pdf',8,'p. 1150 · Fig. 3e–f and p. 1151'),
 ('DE3','Central basin · D3-73','Interpretation','The authors suggest a normal fault may have conveyed fluid for the fracture-filling quartz.','Proposed pathway, not a directly observed connection to Piesberg.','germany.pdf',20,'p. 1162 · discussion of D3-73')]

"""Bikita. Printed precision is retained separately from a seven-element sensitivity check."""
import json,hashlib,sys
from pathlib import Path
urls={
 "readme.txt": "https://download.geonames.org/export/dump/readme.txt",
 "featureCodes_en.txt": "https://download.geonames.org/export/dump/featureCodes_en.txt",
 "countryInfo.txt": "https://download.geonames.org/export/dump/countryInfo.txt",
 "geonames-index.html": "https://download.geonames.org/export/dump/",
 "allCountries.zip": "https://download.geonames.org/export/dump/allCountries.zip",
 "geonames-about.html": "https://www.geonames.org/about.html",
 "geonames-data.html": "https://www.geonames.org/data-sources.html",
 "geonames-codes.html": "https://www.geonames.org/export/codes.html",
 "licence.html": "https://creativecommons.org/licenses/by/4.0/",
 "poll.pdf": "https://mspace.lib.umanitoba.ca/server/api/core/bitstreams/a116e233-e962-4cd1-89bb-3f0f19993951/content"
}
richter='https://www.researchgate.net/publication/309728200_Fluid_inclusion_study_on_LCT_pegmatites_from_Bikita_Zimbabwe_craton_-_constraints_on_a_magmatic-hydrothermal_model'
# Numeric transcription, Richter et al., ECROFI 2015. Text layer supplied by author.
# Table 1, original order within each site and host.
population=[["BQ","Qtz","-","-45 to -30","5.6 – 14.8 [9.6]","300 – 370/310 - 345","L and V 2"],
 ["BQ","Qtz","CO 2± CH 4","-61 to -56.8","3.9 – 14.2 [9.7]","280 – 355/320 - 340","L and V 2"],
 ["BQ","Qtz","CO 2±CH 4±H 2 S","-72","1.9 – 4.2 [2.9]","350 - 380","L and V 2"],
 ["BQ","Pol","-","-40 to -30","3.9 – 7.4 [5.6]","280 – 350/200 - 280","L"],
 ["BQ","Pol","CO 2± CH 4","-58.4 to -56.6","2.9 – 13 [6.6]","230 – 285","L"],
 ["BQ","Pet","-3","-40 to -30","4.2 – 15 [8.6]","350 - 400","L"],
 ["BQ","Spd","-3","-35 to -30","4.9 – 7.4 [6.8.]","- /320 – 450","-"],
 ["BQ","Ap","-","-35 to -25","5.7 – 11.7 [7.8]","215 - 265","L"],
 ["NT","Qtz","-","-40 to -35","19.4 – 20.1 [19.6]","460 – 465/435","L"],
 ["DS","Qtz","CO 2± CH 4","-58 to -57","3.9 – 4.1 [3.9]","340 – 350","L"],
 ["DS","Pol","CO 2± CH 4","-57 to -56.6","3 – 5.7 [4.5]","330 – 380","L"],
 ["WP","Qtz","-","-35","5.9 – 7.4 [7]","360 – 390","L 2"],
 ["WP","Qtz","CO 2± CH 4","-63 to -61.3","[1]","355 – 380","L and V 2"],
 ["MK","Qtz","-","-30","10.6 – 21.8","360 – 380","L 2"],
 ["MK","Qtz","CO 2± CH 4","-59.5 to -57.8","4.2 – 11.1 [7.7]","360 – 380","V 2"]]
# Table 2, columns from left. -1 denotes the printed dash plus note 1.
codes='BQ03-Qtz BQ12-Qtz BQ23-Qtz DS01-Qtz BQ12-Pol DS01-Pol'.split()
salinity='3 4.6 11.8 4 5.6 4.5'.split()
chem=[["Li","19.5","6.5","26.6","13.3","13.8","19.1"],
 ["Na","31.7","30.8","22.2","29.9","-1","-1"],
 ["K","21.1","8.2","20.7","16.1","26.7","23.6"],
 ["Ca","9.5","5.8","10.1","19.9","20.7","28.8"],
 ["Be","1","2.3","1.5","4.6","13.1","9.9"],
 ["Mn","2.9","1.6","1.3","1.4","4.4","3.7"],
 ["Fe","6.2","4.0","2.7","1.9","5.5","6"],
 ["Cu","3.8","2.8","1.5","7.8","13","6.3"],
 ["Cs","2.6","37.2","12.9","3.6","-1","-1"]]
loc={'BQ':'Bikita Quarry','NT':'Nigel Tin','DS':'Dam Site','WP':'West pegmatite','MK':'Mauve Kop'}
minerals={'Qtz':'Quartz','Pol':'Pollucite','Pet':'Petalite','Spd':'Spodumene','Ap':'Apatite'}
# PDF pages, not printed folios. The western and eastern parts of the pegmatite are not inferred.
growth=[
 (49,'§4.2.1','Pollucite','Broad fracture-filling lepidolite','Fractures cut the host. Three thin sections described together.'),
 (49,'§4.2.1','Pollucite','Narrow mica veins','Later veinlets replace pollucite. Lepidolite identification tentative.'),
 (49,'§4.2.1','Vein mica','Fine spodumene','Partial replacement of mica. Do not generalize to all spodumene.'),
 (49,'§4.2.1','Veins','Granular adularia and albite','Overgrowth. Order between the feldspars unspecified.'),
 (51,'§4.2.2','Relatively homogeneous pollucite','Patchy Na and Cs domains','Replacement interpretation from the blebby mosaic.'),
 (51,'§4.2.2 and Fig. 4.2-2a–b, PDF 52','Mosaic','Early Cs-rich veinlets','Crosscutting, quartz-free fracture fill, 5–20 µm. Compare PA-028.'),
 (51,'§4.2.2 and Fig. 4.2-2c–d, PDF 53–54','Earlier veinlets','Later veinlets with quartz','Crosscutting, 1–10 µm. Compare PA-021. Often richer in Cs, with some late Na-rich exceptions.')]
def sha(a):return hashlib.sha256(a).hexdigest()
def receipt(v):return sha('|'.join(v).encode())
def thermal():
 for i,(place,host,gas,te,sal,th,phase) in enumerate(population,1):
  yield dict(key=f'T1-{i:02d}',location=loc[place],host=minerals[host],gas=gas,Te_C=te,salinity_wt_pct_NaCl_CaCl2_eq=sal,ThTOT_or_ThDECREP_C=th,into=phase,
   note='No Raman'if gas=='-3'else'Immiscibility interpretation'if phase.endswith('2')else'',tokens_sha256=receipt(population[i-1]))
def chemistry():
 for i,k in enumerate(codes):
  sample,host=k.split('-')
  for elem,*a in chem:
   value=a[i]
   yield dict(key=k+'-'+elem,column=i+1,sample=sample,location=loc[k[:2]],host=minerals[host],salinity_wt_pct_CaCl2_NaCl=salinity[i],
    element=elem,printed_token=value,percent=value if value!='-1'else'',excluded_by_note_1='Na Cs'if host=='Pol'else'',tokens_sha256=receipt([k,salinity[i],elem,value]))
def ratios():
 for i,k in enumerate(codes):
  a={e:t[i]for e,*t in chem if t[i]!='-1'}
  common={e:v for e,v in a.items()if e not in ('Cs','Na')}
  assert len(common)==7
  def fraction(sign):
   def adjust(e,v):
    half=0.05 if '.'in v else 0.5
    return float(v)+sign*half*(1 if e=='Li'else -1)
   return f"{100*adjust('Li',a['Li'])/sum(adjust(e,v)for e,v in common.items()):.4f}"
  yield dict(key=k,printed_li=a['Li'],shown_sum=f'{sum(map(float,a.values())):.1f}',seven_sum=f'{sum(map(float,common.values())):.1f}',
    li_of_seven_pct=fraction(0),print_low=fraction(-1),print_high=fraction(1))
def generate(table):
 table('thermal',thermal());table('chemistry',chemistry());table('ratios',ratios())
 table('growth',(dict(key='ZW-'+str(i),page=p,locator=l,earlier=a,later=b,limit=n)for i,(p,l,a,b,n)in enumerate(growth,1)))
def sources(d,table):
 import fitz
 from cairn import digest
 table('sources',(dict(file=k,bytes=(d/k).stat().st_size,sha256=digest(d/k),url=v)for k,v in urls.items()))
 with fitz.open(d/'poll.pdf')as f:
  table('pages',(dict(file='poll.pdf',page=n,engine='PyMuPDF '+fitz.VersionBind,dpi=144,grayscale_sha256=sha(f[n-1].get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False).samples))for n in (1,*range(48,55))))

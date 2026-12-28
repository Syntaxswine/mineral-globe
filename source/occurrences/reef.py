"""Public receipts for the Udu cut and Letšeng study. Run from source/occurrences."""
import csv,hashlib,json,math,re
from pathlib import Path
from collections import Counter
import openpyxl
from pyproj import Geod
import yearbook
from cabinet import table,safe,serialized
from reef_sites import D,url,ref,pages,survey,PLACE
root=Path('../..')
DOI='https://doi.org/10.1038/s41467-025-58625-5'
RICE='https://www.rruff.net/doclib/MinMag/Volume_43/43-326-193.pdf#page=2'
FILES={
 'udu.pdf':'Conto Resources · 2013 prospectus · independent report, historical summary',
 'udu2.pdf':'Conto Resources · Udu update, 2 September 2013 · Fig. 4 and Tables 1–4',
 'ls.pdf':'NI 43-101 · Letšeng Diamond Mine · effective 31 December 2023 · §4.1',
 'lschem.pdf':'Pasqualetto thesis · Smith et al. 2021, American Mineralogist 106 pp. 301–308 · 10.2138/am-2020-7567',
 'cl.pdf':'Handbook of Mineralogy · crowningshieldite · check accession prefix',
 'nuk.pdf':'Handbook of Mineralogy · nukundamite · Undu and type material',
 'kn.pdf':'Handbook of Mineralogy · knorringite · Kao pipe',
 'prim.pdf':'Giuliani et al. 2025, Nature Communications · 10.1038/s41467-025-58625-5 · CC BY 4.0',
 'pmc.xml':'PMC11972409 · article XML, supplement pointers, CC BY 4.0',
 'ne1.pdf':'Giuliani et al. · Supplementary Information · Figs. S1–S3 · CC BY 4.0',
 'ne4.xlsx':'Giuliani et al. · Supplementary Data 1 · Table S1 · CC BY 4.0',
 'ne5.xlsx':'Giuliani et al. · Supplementary Data 2 · Table S2 · CC BY 4.0'}
def sources():
    def entry(f,pointer,credit):
        b=(D/f).read_bytes()
        if f.startswith('ne'):
            assert pointer.split('/')[-1].encode()in(D/'pmc.xml').read_bytes()
        return dict(file=f,credit=credit,url=pointer,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                    utc=(D/(f+'.time')).read_text().strip())
    rows=[entry(f,url(f),v)for f,v in FILES.items()]
    rows.append(dict(file='Rice 1979 · indexed text only',credit='Rice et al., Mineralogical Magazine 43, 193–200 · 10.1180/minmag.1979.043.326.01 · no local copy',
                     url=RICE,bytes=None,sha256='',utc=''))
    return rows

def mass():
    rows=[]
    for f,n in [('udu2',5),('udu',137)]:
        text=' '.join(pages(f)[n-1].split())
        assert all(k in text for k in ['32,435','5.9%','6.7%','5,524','18.3%','1.65','192'])
        for material,quantity,copper,zinc,gold,silver in [
            ('Ore',32435,5.9,6.7,None,None),('Concentrate',5524,18.3,None,1.65,192)]:
            rows.append(dict(material=material,tonnes=quantity,Cu_pct=copper,Zn_pct=zinc,
                Au_g_per_t=gold,Ag_g_per_t=silver,nominal_Cu_t=round(quantity*copper/100,3),source=ref(f,n)))
    return rows

def compare():
    geod=Geod(ellps='WGS84')
    def distance(a,b):return round(geod.inv(*a,*b)[2],1)
    site=survey()[0]
    udu=site['longitude'],site['latitude']
    lets=28+51/60+48/3600,-29-10/3600
    loc={r['key']:r for r in table('Cabinet-places')}
    afr=next(r for r in table('Kafubu-africa')if r['site']=='AFR-LSO006')
    quote=' '.join(pages('ls')[54].split())
    assert '29º 0’ 10’’S / 28º 51’ 48’’E' in quote
    gas=openpyxl.load_workbook(D/'ne4.xlsx',data_only=True).active
    rows=[]
    for k,n,xy,source,comment in [
      ('FJP-1','Figure 4 · pit centre',udu,ref('udu2',5),'Approximate excavation symbol.'),
      ('FJP-1','CTMS 6120–6121',tuple(float(loc['6120'][c])for c in ('longitude','latitude')),RICE,
       'Dump locality rounded to minutes. The mapped text does not identify the pit.'),
      ('AFR-LSO006','Technical report §4.1',lets,ref('ls',55),'Reference point only.'),
      ('AFR-LSO006','USGS AFR-LSO006',(float(afr['lon']),float(afr['lat'])),afr['source'],'Approximate operating complex.'),
      ('AFR-LSO006','USGS MRDS 10080050',(28.88481,-29.02982),'https://mrdata.usgs.gov/mrds/show-mrds.php?dep_id=10080050','Older position. No coordinate transfer.'),
      ('AFR-LSO006','CTMS 1898–1899',tuple(float(loc['1898'][c])for c in ('longitude','latitude')),ref('lschem',142),
       'Two museum pieces of specimen 889. The paper identifies the mine, without choosing a pipe.'),
      ('AFR-LSO006','KB14-01 · Table S1 D8:E8',(gas['D8'].value,gas['E8'].value),url('ne4.xlsx'),
       'Locality string matches, coordinates disagree. Keep off the mine point.')]:
        rows.append(dict(site=k,record=n,longitude=round(xy[0],8),latitude=round(xy[1],8),
            distance_m=distance(xy,udu if k=='FJP-1' else lets),scope=comment,source=source))
    return rows

def links():
    ids={r['facility']:r for r in table('Yearbook')}
    afr={r['site']:r for r in table('Kafubu-africa')}
    pac={r['site']:r for r in table('Baksan-sites')}
    reviews=[
     ('LSO0007','AFR-LSO006','Letšeng and Mokhotlong. Diacritic and legal form differ.'),
     ('LSO0008','AFR-LSO007','Liqhobong and Butha-Buthe. Company and legal form abbreviated. Status changes across editions.'),
     ('LSO0010','AFR-LSO005','Kao and Butha-Buthe. Same Storm Mountain operation.'),
     ('FJI0007','IPP-FJI006','Saru Quarry and Lautoka, Ba. Same Flame Tree operator. Stone is classified as crushed in the yearbook.'),
     ('FJI0008','IPP-FJI003','Waimanu and operator match. Rewa versus Naitasiri Province needs boundary evidence.'),
     ('FJI0005','IPP-FJI004','Amex and iron ore. The yearbook says Lautoka. Cannot choose Mba Delta from that alone.'),
     ('FJI0003','IPP-FJI007','Related name and gold and silver. Verify operator succession between Plc and (Pte.) Ltd.'),
     ('LSO0014','AFR-LSO001','Same village and company wording. A processing or stone facility is not sufficient to identify a specific excavation.')]
    result=[]
    for key,site,reason in reviews:
        a=ids[key];b=afr.get(site)or pac[site]
        if key in PLACE:
            assert PLACE[key]==site and a['country']==b['country']
            if site.startswith('AFR-'):
                assert a['division']==b['division'] and a['commodity']==b['commodity']=='Diamond'
                assert a['operator'].replace('Co.','Company').replace('(Pty.)','(Proprietary)')==b['company']
            else:
                assert a['operator']==b['operator'] and a['place']in b['place'] and a['name']==b['name']
        result.append(dict(facility=key,candidate=site,placed=key in PLACE,reason=reason,
            old_name=b['name'],new_name=a['name'],old_operator=b.get('company',b.get('operator')),new_operator=a['operator'],
            old_place=b.get('loc',b.get('place')),new_place=a['place'],old_status=b['status'],new_status=a['status'],
            survey=b.get('source',b.get('url')),yearbook=a['source']))
    return result
# S2 uses explicit run starts and blank sample cells for continuation steps.
# Identify each step by its row. Lab names need not be unique even within a run.
def gases():
    a=openpyxl.load_workbook(D/'ne4.xlsx',data_only=True).active
    b=openpyxl.load_workbook(D/'ne5.xlsx',data_only=True).active
    raw=openpyxl.load_workbook(D/'ne5.xlsx').active
    assert a.title==b.title==raw.title=='Sheet1'
    country=table('country-coverage')
    s1={}
    for i in range(5,26):
        ident,material,name,x,y,region,craton,age,whoi,suerc,dirt,comment=[v.value for v in a[i]]
        ident=str(ident)
        assert ident not in s1
        s1[ident]=dict(sample=ident,row=i,material=material,locality=name,longitude=x,latitude=y,region=region,
            outline='',craton=craton,age_Ma=age,WHOI=whoi,SUERC=suerc,contaminated=dirt,comment=comment,review='',
            source=url('ne4.xlsx'))
    probes=[[t['longitude'],t['latitude'],t['locality'],'','','','',t['sample']]for t in s1.values() if t['longitude']!='n/a']
    for t in yearbook.spatial(probes,country)[2]:
        s1[t['id']]['outline']=t['point_code']
    assert len(probes)==19
    for r in s1.values():
        r['review']={
            'KB14-01':'Location conflict with the technical report. No mine point assigned.',
            'ROM-250-01':'S1 region says Lesotho. Article and global outline put Monastery in South Africa.',
            'BV1':'Coordinates repeated for Boa and Leslie. S2 P65 includes a different fraction twice.',
            'BV14':'Same position as Boa, different sample.',
            '527':'No interior match at the world map scale.',
            'MPV-04-193C 99.85':'SUERC C83 reads 04-164c. Do not infer a corrected identifier.',
            'L5C':'Coordinates unavailable.','SSARU-1':'Coordinates unavailable.'
        }.get(r['sample'],'')
    steps=[];diagnostics=[];entries=[];checks=[]
    start=None
    for n in range(7,144):
        cells=b[n]
        if not cells[2].value:
            assert not any(v.value is not None for v in cells)
            start=None
            continue
        def val(col):return b[col+str(n)].value
        if val('A')is not None:
            assert start is None
            start=n
            ident=str(val('A'))
            assert ident in s1
        assert start is not None
        total=val('C')=='total'
        lab=b['B'+str(start)].value
        block=s1[ident]
        assert lab in ('SUERC','Woods Hole')and block['WHOI'if lab=='Woods Hole'else 'SUERC']=='x'
        row=dict(sample=ident,s1=block['row'],first=start,row=n,lab=lab,label=val('C'),locality=b['D'+str(start)].value,
            age_Ma=val('E'),groundmass=b['F'+str(start)].value,kind='Total' if total else 'Crush',
            source=url('ne5.xlsx'))
        steps.append(row)
        for col in 'GHIJKLMOPQRSTVWXY':
            addr=col+str(n)
            v=val(col)
            if v is None:continue
            assert type(v)in(int,float)
            entries.append(dict(sample=ident,row=n,cell=addr,header=b[col+'3'].value,unit=b[col+'4'].value,
                uncertainty=b[col+'5'].value,value=v,formula=raw[addr].value if raw[addr].data_type=='f' else ''))
        if total:
            for col in 'IJPW':
                addr=col+str(n)
                subtotal=math.fsum(b[col+str(x)].value for x in range(start,n))
                checks.append(dict(sample=ident,row=n,cell=addr,first=start,last=n-1,formula=raw[addr].value,
                    published=val(col),step_sum=subtotal,agrees=math.isclose(val(col),subtotal,rel_tol=1e-9)))
            continue
        if lab=='SUERC':
            assert not val('H') and not val('O') and not val('V')
            continue
        for element,cc,per in [('⁴He','H','I'),('²⁰Ne','O','P'),('⁴⁰Ar','V','W')]:
            weight=val('G')
            ratio=val(cc)/(weight*val(per))
            diagnostics.append(dict(sample=ident,row=n,isotope=element,amount_cell=cc+str(n),per_g_cell=per+str(n),
                mass_g=weight,amount=val(cc),per_g=val(per),amount_over_mass_per_g=ratio,
                reconciles=math.isclose(ratio,1,rel_tol=1e-8)))
    assert len(steps)==90 and len(entries)==1104
    assert [v['cell']for v in checks if not v['agrees']]==['P65']
    return dict(samples=list(s1.values()),steps=steps,cells=entries,normalization=diagnostics,totals=checks)

def stories():
    relations=[
      ('Udu','Black ore','Sphalerite','Nukundamite','Association','The two occur together. Fine lamellae in sphalerite are a separate observation. No direction assigned.','Rice et al. p. 194 · Nukundamite from Undu mine',RICE),
      ('Udu','Black ore','Brecciated pyrite ore','Nukundamite','Cavity fill','Filling occupies pre-existing cavities in broken pyrite ore. No timing relative to the sphalerite lamellae.','Rice et al. p. 194 · third setting',RICE),
      ('Udu','Yellow ore','Primary chalcopyrite','Nukundamite','Replacement','The authors consider re-equilibration at lower temperature possible.','Rice et al. p. 194 · fourth setting',RICE),
      ('Udu','Alteration','Nukundamite','Covellite and pyrite','Replacement','A common partial alteration. No order between its products.','Rice et al. p. 194 · last sentence of occurrence paragraph',RICE),
      ('Udu','Alternative alteration','Nukundamite','Chalcopyrite','Replacement','Occasional alteration in the opposite mineral direction to the yellow-ore case. Do not join these as a cycle in one specimen.','Rice et al. p. 194 · same paragraph',RICE),
      ('Udu','Deposit scale','Sphalerite-rich lenses','Epithermal mineralization','Interpretation','The technical account distinguishes stratiform mineralization and a later crosscutting style. Some intervals are strata-bound.','Conto · Geology, first and third paragraphs',ref('udu2',3)),
      ('Letšeng','889 · largest inclusion','Metallic inclusion','Fracture and partial oxidation','Interpretation','An exterior fracture with iron oxides cuts the diamond. The authors infer alteration. Timing relative to eruption is uncertain.','Smith et al. p. 302, right column',ref('lschem',142)),
      ('Kimberlites','Olivine suite','Olivine zonation','Secondary fluid trails','Crosscutting','Swarms cross earlier zoning. Annealing and entrapment of residual fluid are the authors’ explanation. A suite observation, without a specific KB14-01 image.','Giuliani et al. · results and Fig. 1 on next page',ref('prim',3))]
    growth=[dict(place=p,context=c,first=a,second=b,basis=kind,scope=t,locator=loc,source=f)for p,c,a,b,kind,t,loc,f in relations]
    observations=[
      ('889','Enclosed metallic inclusions','Raman','Detected','Methane at the walls of enclosed metallic inclusions in the diamond. No abundance supplied.','p. 302 right column and Fig. 2 caption',142),
      ('889','Largest fractured inclusion','X-ray diffraction','Separate solid','Crowningshieldite with oxides and graphite. Do not transfer methane from the enclosed inclusions. MM 20501 and 41800 are parts of 889.','p. 302 both columns and Fig. 1c',142),
      ('893','Fracture open to exterior','Raman','Not detected','No detectable methane jacket. SEM-EDS suggests nickel sulphide. Lack of diffraction leaves the species open.','p. 303 right column',143)]
    diamond=[dict(sample='Letseng_'+i,position=loc,method=m,result=v,scope=t,locator=l,source=ref('lschem',n))
             for i,loc,m,v,t,l,n in observations]
    return dict(growth=growth,diamond=diamond)

def build():
    site,points,vertices=survey()
    return dict(sources=sources(),pit=[site],collars=points,vertices=vertices,production=mass(),
        links=links(),distances=compare(),**stories(),**gases())

if __name__=='__main__':
    sheets=build()
    for name,rows in sheets.items():
        with (root/f'Vugg-Reef-{name}.csv').open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.writer(fp)
            w.writerow(list(rows[0]))
            for row in rows:
                assert list(rows[0])==list(row)
                w.writerow([safe(v)for v in row.values()])
        print(name,len(rows))
    (root/'Vugg-Reef.json').write_bytes(serialized(sheets).encode())

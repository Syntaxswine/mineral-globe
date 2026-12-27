"""Smith, Gleeson & Yardley. Read only the original BIFF workbook's analysis blocks."""
from forge import read,fp,url,sha,clean
from functools import lru_cache
from statistics import mean
import re
DOI='10.1016/j.gca.2012.10.015'
FILE='supp.xls'
@lru_cache(None)
def sheets():
    import xlrd
    w=xlrd.open_workbook(file_contents=read(FILE))
    assert w.sheet_names()==['Microthermometric data','Kiirunavaara','Nuktus','Pahtohavare','Nautanen','Aitik','Triangle0Data']
    return w.sheets()
def first(f):
    import pypdfium2 as pdf
    with pdf.PdfDocument(read(f))as doc:
        pg=doc[0]
        txt=pg.get_textpage()
        text=clean(txt.get_text_bounded())
        txt.close();pg.close()
    return text
@lru_cache(None)
def page(n):
    import pypdfium2 as pdf
    with pdf.PdfDocument(read('smith.pdf'))as doc:
        pg=doc[n-1];txt=pg.get_textpage()
        t=clean(txt.get_text_bounded());txt.close();pg.close()
    return t
def col(i):
    q,r=divmod(i,26)
    return (col(q-1)if q else '')+chr(65+r)
def val(x):
    return str(int(x))if isinstance(x,float)and x.is_integer()else str(x)
# sheet, label, phase, exclusive stop (zero-based columns), final Excel row.
BLOCKS=[(1,0,1,17,29),(2,0,1,18,9),(3,0,2,18,23),(4,0,2,22,25),
        (4,22,24,44,20),(4,44,46,64,11),(5,0,1,19,17),(5,19,21,38,16)]
def analyses():
    for i,start,typ,stop,last in BLOCKS:
        s=sheets()[i]
        assert s.cell_value(0,typ+1)=='Salinity'
        for n in range(2,last+1):
            row=s.row_values(n-1)
            assert row[start] and row[typ] and isinstance(row[typ+1],float)
            k='S'+str(i)+'-'+col(start)+str(n)
            # No position inherited from a project or from a same-prefix specimen.
            caution=['','KR2 · hanging wall at Kiirunavaara. Project link is district context.',
                'NK2 label. Table 6 uses N2.5. Do not choose N2.2 or N2.5 by prefix.',
                'PAH8 alone cannot identify the drill depth.',
                'NAU7706 file stem. Two NAU 77006 depths in Table 1. Depth unresolved.',
                'A3 · main ore zone. Check inclusion type separately.'][i]
            yield dict(analysis=k,district=s.name,label=clean(row[start]),auxiliary=val(row[start+1])if typ>start+1 else '',
                phase=row[typ],salinity=val(row[typ+1]),unit='wt% NaCl eq.',method='LA-ICPMS · reconstructed fluid',
                host='Vein quartz',note=caution,sheet=s.name,cell=col(start)+str(n),phase_cell=col(typ)+str(n),
                salinity_cell=col(typ+1)+str(n),file=FILE,sha256=fp(FILE),url=url(FILE),doi=DOI)
def readings():
    for i,start,typ,stop,last in BLOCKS:
        s=sheets()[i]
        for n in range(2,last+1):
            k='S'+str(i)+'-'+col(start)+str(n)
            for j in range(typ+2,stop):
                label=s.cell_value(0,j)
                v=s.cell_value(n-1,j)
                if v=='':continue
                assert isinstance(v,float)or v=='bd'
                field=label.removeprefix('ppm ')or 'Unlabelled'
                unit={'Na/Ca':'ratio','Th':'°C','Unlabelled':'Unresolved'}.get(field,'ppm')
                state='Below detection'if v=='bd'else 'Header missing'if not label else 'Numeric'
                if not label:assert i==4 and j==7
                yield dict(analysis=k,sheet=s.name,cell=col(j)+str(n),header=label,field=field,
                    value=val(v),unit=unit,state=state,file=FILE,sha256=fp(FILE))
def thermal():
    s=sheets()[0]
    for n in range(3,58):
        r=s.row_values(n-1)
        if n in (3,14,31):group=r[0];continue
        if r[0]:name=r[0];depth=r[1];origin=n
        assert r[3]
        items={}
        for j in range(6,27,3):
            items[s.cell_value(0,j)]=' / '.join(val(x)or '—' for x in r[j:j+3])
        import json
        yield dict(population='T'+str(n),unit=group,sample=name,depth=depth,sample_row=origin,count=val(r[2]),
            phase=r[3],paragenesis=r[4],first_melt=val(r[5]),celsius=json.dumps(items,ensure_ascii=False),
            sheet=s.name,cell='A'+str(n)+':AA'+str(n),file=FILE,sha256=fp(FILE),url=url(FILE))
def review():
    s=sheets()[2]
    assert 'Na/Ca 9 60834 2204 21' in page(48) and 'Mg 28005 1 84' in page(48)
    for n,ca,ratio in [(2,60834,1),(4,2204,84)]:
        r=s.row_values(n-1)
        assert r[5]==''and round(r[6])==ca and round(r[7])==ratio and abs(r[3]/r[6]-r[7])<1e-10
        yield dict(case='NK'+str(n),subject=r[0],printed='Table 5 · Na/Ca '+str(ca)+' · Mg '+str(ratio),
            sheet=s.name,cells='D%d:H%d'%(n,n),finding='Ca in G rounds to '+str(ca)+' ppm. Na divided by Ca reproduces H ('+format(r[7],'.5g')+'). Mg in F is blank. Retain the worksheet reading.',
            page=48,page_sha256=sha(page(48).encode()),url=url('smith.pdf'))
    assert 'Br 226 2484 745 6 186 1961' in page(49)
    s=sheets()[1];x=s.col_values(16)[22:29]
    assert round(mean(x))==2484 and round(max(x))==10856 and round(max(x[:5]+x[6:]))==1961
    yield dict(case='Br',subject='KR2 bromine',printed='Table 6 · laser mean 2484 ppm, n 6, range 186–1961 ppm',
        sheet=s.name,cells='Q23:Q29',finding='Seven values average 2483.74 ppm. Q28 gives 10855.57 ppm. Omitting it reproduces n and range but gives a mean of '+format(mean(x[:5]+x[6:]),'.2f')+' ppm. Inclusion rule unresolved.',
        page=49,page_sha256=sha(page(49).encode()),url=url('smith.pdf'))
    assert sheets()[4].cell_value(50,36)>1e16
    yield dict(case='Ag',subject='Nautanen orphan cell',printed='Outside the analysis block',
        sheet='Nautanen',cells='AK51',finding='No sample or phase. Isolated value over 10¹⁶ excluded from chemistry.',
        page='',page_sha256='',url=url(FILE))
def growth():
    for i,(site,sample,before,after,anchor)in enumerate([
        ('Luossavaara','L4.1','Magnetite ore','Aplitic quartz and carbonate vein','Aplitic quartz-carbonate vein cutting magnetite ore'),
        ('Henry','HEN04','Magnetite ore','Quartz and chalcopyrite vein','Quartz-chalcopyrite vein cutting magnetite ore'),
        ('Nuktus','N1','Chloritic schist','Quartz and hematite vein','Quartz-hematite vein cutting chloritic schist'),
        ('Nuktus','N2.2','Hematite ore','Quartz, hematite and ankerite vein','Quartz-hematite-ankerite vein cutting hematite ore'),
        ('Nuktus','N2.5','Partly altered rock','Quartz and amphibole vein','Quartz-amphibole vein cutting partially altered rock'),
        ('Mertainen','MER2','Magnetite ore','Quartz, albite and tourmaline vein','Quartz-albite-tourmaline vein cutting magnetite ore'),
        ('Gruvberget','GRUV06','Magnetite ore','Quartz vein','Quartz vein cutting magnetite ore body'),
        ('Pahtohavare and related deposits','§4.1','Primary inclusion groups in quartz','Inclusion-free rims','overgrown by inclusion free rims')],1):
        n=12 if i==8 else 44
        t=page(n)
        assert anchor in t and (n==12 or anchor in t.split(sample+' ',1)[1][:175]),sample
        yield dict(claim='K'+str(i),district=site,sample=sample,earlier=before,relation='overgrown by'if n==12 else 'cut by',
            later=after,scope='Population interpretation. No individual spot assignment.'if n==12 else 'Table 1 · unordered within vein.',
            page=n,page_sha256=sha(t.encode()),file='smith.pdf',doi=DOI,url=url('smith.pdf'))

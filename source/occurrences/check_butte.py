"""Recover PDF marks in Fig. 9. Keep the same-inclusion comparison separate from the mine evidence.
Run python check_butte.py --write with frozen files to regenerate. Default tests the public tables.
"""
from pathlib import Path
import csv, hashlib, io, json, sys
D=Path('portal78')
out=Path('../..')
source='https://www.segweb.org/Common/Uploaded%20Files/pdf/brian-j-skinner-award/2008-rusk--p307.pdf'
usgs='https://pubs.usgs.gov/pp/0074/report.pdf'
bsb='https://mbmg.mtech.edu/Information/Collections/Butte-Stope-Books/'
fig=source+'#page=14'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def evidence():
    # Visually checked against the scanned or printed sheets. Page numbers are PDF ordinals.
    inputs=[
        ('rusk.pdf',source,[3,8,13,14,16],'Microthermometry and Raman methods, Tables 1 and 3, Figs. 7 and 9'),
        ('p74.pdf',usgs,[176,177,178,266,267],'Syndicate, Keegan, Poulin and Silver King descriptions'),
        ('l25.pdf',bsb+'objects/L25_Vol_1_MR.pdf',[76,78,80,82,84,86,94],'Silver King 200, 250 and Carrie control'),
        ('p25.pdf',bsb+'objects/P25_Vol_2_BSBPA.pdf',[1,36,40],'Poulin North book cover and Ravin sheets')]
    from pypdf import PdfReader
    evid=[]
    for f,u,pages,note in inputs:
        p=D/f
        assert u==Path(str(p)+'.url').read_text().strip()
        h=digest(p.read_bytes())
        pdf=PdfReader(p)
        for page in pages:
            evid.append(dict(file=f,page=page,pdf_sha256=h,
                content_sha256=digest(pdf.pages[page-1].get_contents().get_data()),source=u+'#page='+str(page),scope=note))
    return evid

def read_pairs():
    from pypdf import PdfReader
    ops=PdfReader(D/'rusk.pdf').pages[13].get_contents().operations
    assert not any(t==b'cm' for a,t in ops)
    # Axis diagonal, in PDF user space. Do not count the two strokes of one marker twice.
    assert [(list(map(float,a)),t) for a,t in ops[5103:5105]]==[([326.652,501.125],b'm'),([548.446,722.129],b'l')]
    pts=[]
    for i,(a,t) in enumerate(ops):
        if t!=b're' or ops[i+1][1] not in (b'f',b'f*'):continue
        x,y,w,h=map(float,a)
        if not (326.652<x<548.446 and 501.125<y<722.129):continue
        assert 5.98<w<6.01 and 5.98<h<6.01
        u,v=x+w/2,y+h/2
        m=(u-326.652)*8/(548.446-326.652)
        calc=(v-501.125)*8/(722.129-501.125)
        pts.append(dict(mark='F9-'+str(len(pts)+1),operation_zero_based=i,x_pt=f'{u:.4f}',y_pt=f'{v:.4f}',
                Raman_mol_pct_CO2_approx=f'{m:.2f}',ICE_mol_pct_CO2_approx=f'{calc:.2f}',
                delta_calc_minus_Raman=f'{calc-m:.2f}',source=fig))
    assert len(pts)==13
    return pts

def fluids():
    # Table 3 p. 322. Keep the phase-specific homogenization averages. Blank = no numerical average.
    groups=[
        ('B35',2544,300,400,349,'','','',1,8,4,'3–8','Deep barren quartz / quartz–molybdenite and micaceous veins'),
        ('B60',960,356,452,377,388,396,'',1,7,4,'3–9','Gray sericitic and nearby veins, multiple settings'),
        ('B15H',187,175,412,238,'','',278,30,48,38,'0','Halite dissolution for 72 percent'),
        ('B85',148,370,520,'','',413,'',0,3,1.5,'10–20','Vapor rich'),
        ('B20',242,195,400,285,'','','',1,28,'','0','Variable origins and salinity'),
        ('B20(MS)',90,140,340,277,'','','',1,3.5,2.6,'<2','Main stage, primary and secondary together')]
    keys='type n Th_min_C Th_max_C liquid_avg_C critical_avg_C vapor_avg_C halite_avg_C NaCl_equiv_min_wt_pct NaCl_equiv_max_wt_pct NaCl_equiv_avg_wt_pct CO2_mol_pct scope'.split()
    return [dict(**dict(zip(keys,row,strict=True)),source=source+'#page=16') for row in groups]

def sequence():
    # Timing column, separate contexts for the depth-dependent reversal.
    rows=[
        ('EDM','BQ/QMB','Most depths','EDM and BQ/QMB'),
        ('BQ/QMB','EDM','Deep exception, a few micaceous veins','EDM and BQ/QMB'),
        ('PGS','BQ/QMB','Common relationship','PGS and BQ/QMB'),
        ('EDM','GS','Cut by gray sericitic veins','EDM and GS'),
        ('PGS','GS','Cut by gray sericitic veins','PGS and GS'),
        ('BQ/QMB','GS','Cut by gray sericitic veins','BQ/QMB and GS'),
        ('EDM','MS','Main stage cuts earlier types','EDM and MS'),
        ('PGS','MS','Main stage cuts earlier types','PGS and MS'),
        ('BQ/QMB','MS','Main stage cuts earlier types','BQ/QMB and MS'),
        ('GS','MS','Main stage cuts earlier types','MS')]
    return [dict(earlier=x,later=y,scope=c,locator='Table 1 · Timing · '+r,source=source+'#page=8') for x,y,c,r in rows]

def table(k,records=None):
    p=out/('Vugg-Butte-'+k+'.csv')
    if records:
        buf=io.StringIO(newline='')
        w=csv.DictWriter(buf,fieldnames=list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
        if '--write' in sys.argv:p.write_bytes(buf.getvalue().encode('utf-8-sig'))
        else:assert p.read_text(encoding='utf-8-sig')==buf.getvalue(),p
    return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))

def verify(raw=False):
    pts=table('Raman',read_pairs() if raw else None)
    groups=table('fluids',fluids())
    seq=table('growth',sequence())
    pages=table('sources',evidence() if raw else None)
    assert len(pages)==20 and len({(r['file'],r['page']) for r in pages})==20
    assert len(pts)==13 and len({r['operation_zero_based'] for r in pts})==13
    # Independent interpolation using intermediate tick marks instead of the diagonal.
    def tick(z,t):
        for i,(a,b) in enumerate(zip(t,t[1:])):
            if a<=z<=b:return (i+(z-a)/(b-a))*8/(len(t)-1)
        raise ValueError(z)
    for row in pts:
        m=tick(float(row['x_pt']),[326.652,381.928,437.895,493.17,548.446])
        v=tick(float(row['y_pt']),[501.125,528.529,555.934,584.223,611.627,639.031,666.436,694.725,722.129])
        assert abs(m-float(row['Raman_mol_pct_CO2_approx']))<.03 and abs(v-float(row['ICE_mol_pct_CO2_approx']))<.03
        assert abs((v-m)-float(row['delta_calc_minus_Raman']))<.04 and row['source']==fig
    assert sum(abs(float(r['delta_calc_minus_Raman']))<=1 for r in pts)==8
    assert len(groups)==6 and sum(int(r['n'])for r in groups)==4171
    assert len(seq)==10 and {r['scope'] for r in seq if r['later']=='EDM'}=={'Deep exception, a few micaceous veins'}
    bundle=dict(pairs=[[float(r[k])for k in ('Raman_mol_pct_CO2_approx','ICE_mol_pct_CO2_approx')] for r in pts],
                groups=[[r[k] for k in list(r)[:4]+list(r)[8:10]+['CO2_mol_pct']] for r in groups])
    path=out/'Vugg-Butte.json'
    if '--write' in sys.argv:path.write_bytes((json.dumps(bundle,ensure_ascii=False)+'\n').encode())
    assert bundle==json.loads(path.read_bytes())
    print('Butte · 13 Raman / ICE marks, 6 populations, 10 scoped relations and 20 PDF page addresses checked.')

if __name__=='__main__':
    verify('--sources' in sys.argv or '--write' in sys.argv)

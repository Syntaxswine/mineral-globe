"""Nishiyama-higashi addendum. Run beside tsukumi64/ for a source replay."""
from pathlib import Path
from decimal import Decimal as D
import csv, io, re, sys
import gravel as g

FILES={'nishi.pdf':'Watanabe et al. 1994 · Resource Geology 44 · 111–123',
       'yano.pdf':'Matsumoto 1968 · Hiroshima University report 16 · location and mine plan',
       'shok.pdf':'GSJ · Chishitsu News · November 1974 · Yano district maps',
       'yano96.pdf':'Hida et al. 1996 · Clay Science Society of Japan 36 · 62–72',
       'office.html':'Shokozan Kogyosho · directory',
       'owner.html':'Shokozan Kogyosho · history',
       'front.html':'Shokozan Kogyosho · operations'}

def samples(p):
    # The Japanese text gives salinity first, then Th. Use numerical tokens from
    # the paragraph, independently of the photographic callouts in Figure 4.
    body=p[5].split('±1wt%')[1].split('Fig. 4')[0]
    body=re.sub(r'\s+','',body)
    pairs=re.findall(r'(\d+\.\d+)wt%\((?:Th=|[^()0-9]*)(\d+)℃',body)
    assert pairs==[('1.1','315'),('0.0','313'),('0.0','316'),('0.1','315'),('0.3','301'),
                   ('0.0','214'),('0.7','240'),('3.4','186')],pairs
    for i,(salt,th)in enumerate(pairs):
        fig={0:'4a',5:'4b',6:'4c',7:'4d'}.get(i,'')
        yield dict(id='NH'+str(i+1),population='I'if i<5 else 'IIa',host='Quartz',
            setting='Quartz veinlet'if i<5 else 'Disseminated in pyrophyllite',
            homogenization_C=th,Th_error_C=2,salinity_wt_pct_NaCl_eq=salt,salinity_error_wt_pct=1,
            method='Heating and freezing stage · Linkam TH600',figure=fig,
            locator='p. 116 · right column · same-inclusion paragraph · pair '+str(i+1),
            page_sha256=g.sha(p[5].encode()),file='nishi.pdf',source=g.url('nishi.pdf')+'#page=6')

def steps(p):
    fields=[
      (1,'Corundum + diaspore','about 370','Source allows 370 or higher in discussion.'),
      (2,'Diaspore + pyrophyllite','325–280','Discussion p. 120 instead gives 325 to around 285.'),
      (3,'Pyrophyllite + hematite','335–260','Range overlaps step 2. Order follows the authors.'),
      (4,'Kaolinite + dickite + alunite + quartz + hematite','about 190','Authors infer boiling.')]
    for n,group,temp,note in fields:
        yield dict(step=n,assemblage=group,formation_C_abstract=temp,scope='Author interpretation',
                   note=note,locator='p. 111 abstract · compare p. 120 Fig. 7 and text',
                   file='nishi.pdf',source=g.url('nishi.pdf'),abstract_sha256=g.sha(p[0].encode()),
                   discussion_sha256=g.sha(p[9].encode()))

def chain(p,observed):
    s=''.join(p[9].split())
    assert all(k in s for k in ['325℃','285℃','1.1wt%','0.16moles/kgH2O','0.01moles/kgH2O','0.17','0.005','4.5'])
    assert '1.1wt%'in p[6]
    values=[D(v['salinity_wt_pct_NaCl_eq'])for v in observed if v['population']=='IIa']
    mean=sum(values)/len(values)
    assert mean.quantize(D('.01'))==D('1.37')and abs(mean-D('1.1'))>D('.1')
    for i,(name,number,units,kind,page,note)in enumerate([
        ('Zone IIa mean','1.1','wt% NaCl equivalent','Published summary',7,'Top left · compare Figure 4b–d'),
        ('Zone IIa mean',format(mean,'.6f'),'wt% NaCl equivalent','Recalculation',6,'Unweighted NH6–NH8 average'),
        ('Late quartz salinity','1.1','wt% NaCl equivalent','Model input',10,'Published mean retained'),
        ('Temperature','200','°C','Assumption',10,'Na–K–Cl system · Fournier geothermometer'),
        ('Na molality','0.16','mol/kg H₂O','Estimate',10,'No sodium assay'),
        ('K molality','0.01','mol/kg H₂O','Estimate',10,'No potassium assay'),
        ('Ionic strength','0.17','molal basis','Model parameter',10,'Activity coefficient calculation'),
        ('K activity','0.005','dimensionless','Estimate',10,'Includes activity correction'),
        ('pH','4.5','pH','Equilibrium',10,'Muscovite and kaolinite coexistence at 200 °C')
    ],1):
        yield dict(id='C'+str(i),quantity=name,value=number,units=units,kind=kind,note=note,
                   locator='p. '+str(110+page)+(' · lower right'if page==10 else ''),
                   file='nishi.pdf',source=g.url('nishi.pdf')+'#page='+str(page),page_sha256=g.sha(p[page-1].encode()))

def build():
    p=list(g.pages('nishi.pdf'))
    assert len(p)==13
    readings=list(samples(p))
    sources=[dict(file=f,bytes=(g.D/f).stat().st_size,sha256=g.sha((g.D/f).read_bytes()),
                  accessed=(g.D/(f+'.time')).read_text().strip(),credit=title,url=g.url(f))for f,title in FILES.items()]
    return dict(readings=readings,growth=list(steps(p)),chain=list(chain(p,readings)),sources=sources)

if __name__=='__main__':
    for k,rows in build().items():
        fp=io.StringIO(newline='')
        w=csv.DictWriter(fp,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        dst=g.ROOT/('Vugg-Nishiyama-'+k+'.csv')
        data=fp.getvalue().encode('utf-8-sig')
        if '--write'in sys.argv:dst.write_bytes(data)
        assert dst.read_bytes()==data,k
        print(k,len(rows),g.sha(data))

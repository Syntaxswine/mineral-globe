"""Transcribe the reviewed merged cells and recover each horizontal row by PDF position."""
import subprocess,xml.etree.ElementTree as E,re,csv,json
from collections import Counter
from britpits import OUT,BASE,INPUTS,save,digest
PDF=BASE/'bouch.pdf'
URL=INPUTS[PDF.name]
EL='Li K Mg Mn Fe Cu Zn Sr Ba Pb'.split()
def cells():
    x=E.fromstring(subprocess.check_output(['pdftotext','-bbox-layout','-f','22','-l','22',str(PDF),'-']))
    words=[(float(w.attrib['xMin']),float(w.attrib['yMin']),w.text)for w in x.findall('.//{*}word')]
    # Read only the right-hand body. Host and sample columns are vertically merged.
    yrows=sorted(y for x,y,s in words if 198<x<199 and y>298)
    assert len(yrows)==29
    for j,y in enumerate(yrows,1):
        tokens=sorted((x,s)for x,yy,s in words if x>=198 and y-.4<=yy<=y+3)
        first,zeros,*rest=tokens
        assert zeros[1]=='000'
        mode=rest[0][1]=='*'
        if mode:rest.pop(0)
        assert len(rest)==11,(j,rest)
        for ix,(x,s) in enumerate(rest):
            assert 239+ix*28.9-3<x<266+ix*28.9+4,(j,x,s)
        vals=[s for x,s in rest]
        yield j,round(y,2),int(first[1])*1000,mode,vals[:-1],vals[-1]
def table():
    out=[]
    for j,top,na,mode,values,ratio in cells():
        sample,site,host,wt=(
            ('NQ1040','Hilton Mine','Barite','5.0') if j<=11 else
            ('NQ1040','Hilton Mine','Fluorite','6.5') if j<=16 else
            ('NQ1011','Rogerly Mine','Fluorite','6.0') if j<=19 else
            ('NQ1011','Rogerly Mine','Quartz','6.0') if j<=21 else
            ('NQ1021','Small Cleugh Mine','Quartz','7.75'))
        assert mode==(j<=11 or j>=22)
        assert all(v.isdigit() or v in ('n.d.','n.a.','m.i.','m.i') for v in values)
        basis=round(float(wt)*10000)
        k=int(values[1])
        a,b=na/k,basis/k
        assert abs(b-float(ratio))<=.005001,(j,b,ratio)
        out.append(dict(row=j,sample=sample,locality=site,host=host,Na_wt_pct=wt,Na_ppm=na,from_wt_ppm=basis,
                        reaction_cell=mode,**dict(zip(EL,values)),Na_K=ratio,printed_ppm_over_K=round(a,6),
                        wt_ppm_over_K=round(b,6),basis_conflict=na!=basis,pdf_top_pt=top,source=URL+'#page=22'))
    return out
def growth(pages):
    steps=[
      (23,'5A','Small Cleugh Mine','Fine dolomite','Saddle carbonate','saddle-shaped','Increasing Fe towards ankerite in the vug.'),
      (23,'5A','Small Cleugh Mine','Outermost carbonate','Corrosion','lightly corroded','A dissolution event at the outer surface.'),
      (23,'5B','Wellheads Hush','Ankerite core','Fluorite','irregular core','Fluorite nucleated on the older core.'),
      (23,'5B','Wellheads Hush','Fluorite growth zone','Ankerite band','growth band','Ankerite recurred during fluorite growth.'),
      (23,'5B','Wellheads Hush','Ankerite band','Fe and Mn oxides','oxides','Replacement of the internal band.'),
      (23,'5C','West Rigg Open Cut','Quartz growth zone','Fluorite euhedra','growth zone within quartz','Local overgrowth. The order can change within the district.'),
      (23,'6A','West Rigg Open Cut','Coarse fluorite','Brecciation','extensively brecciated','Breakage precedes the cements.'),
      (23,'6A','West Rigg Open Cut','Broken fluorite','Quartz cement','patches of quartz','No unique quartz generation assigned.'),
      (23,'6A','West Rigg Open Cut','Broken fluorite','Banded calcite','late finely','A late cement.'),
      (23,'6B','Eastgate Cement Works Quarry','Brecciated fluorite','Later fluorite','recemented by later fluorite','Repeated growth of the same species.'),
      (23,'6B','Eastgate Cement Works Quarry','Fluorite','Smithsonite','smithsonite','Smithsonite fills younger microfractures.'),
      (24,'6C','Eastgate Cement Works Quarry','Fluorite breccia','Laminated internal sediment','cross-laminated','Sediment contains fluorite and carbonate grains.'),
      (24,'6C','Eastgate Cement Works Quarry','Laminated internal sediment','Oxidised ankerite band','overlain','Superposition of units. Oxidation itself is undated.'),
      (24,'6C','Eastgate Cement Works Quarry','Ankerite band','Coarse fluorite','finally by','The last unit in this section.')]
    out=[]
    for page,fig,site,a,b,anchor,note in steps:
        t=pages[page-1]
        assert anchor in t
        out.append(dict(site=site,figure=fig,previous=a,next=b,note=note,anchor=anchor,caption=page,
                        plate=29 if fig[0]=='5' else 30,page_text_sha256=digest(t.encode()),url=URL+'#page='+str(page)))
    return out
def build():
    text=subprocess.check_output(['pdftotext','-layout',str(PDF),'-']).decode()
    pages=[' '.join(t.split())for t in text.split('\f')]
    assert 'Agilent 7500c' in pages[5] and 'Rogerley Mine' in pages[19]
    samples=table()
    sequence=growth(pages)
    with (OUT/'Vugg-broth-audit.csv').open(encoding='utf-8-sig')as f:
        recipe={r['initial_field']:r for r in csv.DictReader(f) if r['scenario']=='reactivated_fluorite_vein'}
    versions={t['revision'] for t in recipe.values()}
    version,=versions
    assert version=='da1d0b9e0f2845a2d16e503883e3e7144be84174'
    model={k:int(recipe[k]['model_value'])for k in EL if k in recipe}
    assert model['K']==15
    ratios=[]
    for row in samples:
        if row['host']!='Fluorite':continue
        for key,value in model.items():
            if key=='K' or not row[key].isdigit():continue
            ratios.append(dict(row=row['row'],sample=row['sample'],element=key,reported=row[key],K_ppm=row['K'],
                  observed_ratio=round(int(row[key])/int(row['K']),7),model=value,model_K=model['K'],
                  model_ratio=round(value/model['K'],7),revision=version,source=row['source']))
    print(len(samples),Counter(str(r[k]) if not r[k].isdigit() else 'numeric' for r in samples for k in EL),len(ratios),model)
    save('Vugg-Pennine-fluids.csv',samples)
    save('Vugg-Pennine-growth.csv',sequence)
    save('Vugg-Pennine-ratios.csv',ratios)
    result=dict(elements=EL,samples=samples,growth=sequence,ratios=ratios,revision=version,pdf=URL,sha256=digest(PDF.read_bytes()))
    (OUT/'Vugg-Pennine-study.json').write_bytes(json.dumps(result,ensure_ascii=False,indent=1).encode()+b'\n')
    return result
if __name__=='__main__':build()

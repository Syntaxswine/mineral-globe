"""Separate Nikolaevskoe localities, matrix analyses, gases and chart marks."""
import re,json,math
from survey_frontiers import url,digest,page
from pathlib import Path
import pypdfium2 as pdf
from collections import Counter
def dims(b):
 x,y,X,Y=b
 return round(X-x,2),round(Y-y,2)
def vec(name,n):
 d=pdf.PdfDocument('gaps26/'+name+'.pdf')
 return [(i,o.get_bounds()) for i,o in enumerate(d[n-1].get_objects()) if o.type==2]

FILES={'nik':(4,106.5528,117.1941),'nikru':(5,93.674,429.048)}
def plot(name):
    n,x0,y0=FILES[name]
    objects=[(i,dims(b)[0],(b[0]+b[2])/2,(b[1]+b[3])/2) for i,b in vec(name,n)
             if dims(b) in [(4.08,4.08),(3.17,3.17)]]
    # Grey quartz. Calcite has two superposed paths. Last two symbols are legend keys.
    assert [w for i,w,x,y in objects]==[4.08]*73+[4.08,3.17]*24+[4.08]*2+[3.17]
    rows=[]
    for j in list(range(73))+list(range(73,121,2)):
        i,w,x,y=objects[j]
        ids=[i]
        if j>=73:
            k,_,u,v=objects[j+1]
            assert math.hypot(x-u,y-v)<.003
            ids.append(k)
        rows.append(dict(paths=ids,centre=[round(x,4),round(y,4)],
                         salt=round(4+6*(x-x0)/159.423,5),th=round(150+150*(y-y0)/105.179,5)))
    return rows

def study():
    plots={k:plot(k) for k in FILES}
    marks=[]
    for i,(a,b) in enumerate(zip(plots['nik'],plots['nikru'])):
        assert abs(a['salt']-b['salt'])<.001 and abs(a['th']-b['th'])<.01
        marks.append(dict(id=('Q'+str(i+1) if i<73 else 'C'+str(i-72)),en=a,ru=b))
    gas=[]
    for name,n in [('nik',5),('nikru',5),('nikpre',14)]:
        txt=page(name+'.pdf',n)
        pairs=re.findall(r'(\d+\.\d)\s*±\s*(\d+\.\d)',txt)
        assert len(pairs)==6,(name,pairs)
        if gas:assert pairs==gas
        gas=pairs
    gases=[]
    for i,sample in enumerate(['N-5','N-7']):
        cells={el:list(gas[i+j*2]) for j,el in enumerate(['CO2','N2','CH4'])}
        gases.append(dict(sample=sample,cells=cells,total=round(sum(float(v) for v,e in cells.values()),1)))
    assert [g['total'] for g in gases]==[100,98.4]
    table=page('nik.pdf',5).split('Table 2. Contents (ppm) of trace elements in quartz Element ')[1].split()
    cols=table[:10];els=table[10:37];nums=table[37:]
    assert cols==[f'N-{i}-{j}' for i in [5,7] for j in range(1,6)]
    assert els[0]=='Li' and els[-1]=='Pb' and len(nums)==270
    assert all(re.fullmatch(r'<?\d+([.,]\d+)?',v) for v in nums)
    matrix={c:dict(zip(els,nums[j*27:(j+1)*27])) for j,c in enumerate(cols)}
    assert 'Любавинского' in page('nik71.pdf',1) and 'South Urals' in page('nik.pdf',1)
    return dict(sources={f:dict(url=url(f+'.pdf'),sha256=digest(f+'.pdf')) for f in ['nik','nikru','nikpre','nik71']},
        doi='10.15372/RGG2019173',gases=gases,matrix_ppm=matrix,marks=marks,
        axes=dict(origin={k:list(v) for k,v in FILES.items()},span_pt=[159.423,105.179],salt_NaCl_eq=[4,10],Th_C=[150,300]),
        growth=[
          [3,'Pre-ore','Actinolite, epidote, chlorite and pyrite in altered rocks, including dikes.'],
          [3,'Ore stage','Gold mineralization with albite–chlorite alteration. The wall rocks also contain quartz and calcite.'],
          [4,'Within ore veinlets','Thin calcite veinlets cut quartz grains. This observation orders those grains only.'],
          [3,'Post-ore','Quartz–carbonate and carbonate veinlets. Carbonate alone cannot identify a stage.']],
        thermal=[
          dict(host='Quartz',size='10–20 µm',salt=[5.8,9.6],mode=[7,8],th=[200,260],peak=[230,250],
               eutectic=[[-37.8,-31,80,'MgCl₂–NaCl'],[-24,-23,15,'NaCl with KCl']]),
          dict(host='Calcite',size='≤5 µm',salt=[4.1,6.4],mode=[4.5,5],th=[205,227],peak=[210,215],
               eutectic=[[-23.7,-23,10,'NaCl with KCl']])])
if __name__=='__main__':
    data=study()
    Path('../../Vugg-Urals.json').write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    print([(r['id'],r['en']['th']) for r in data['marks'][73:] if r['en']['th']>227])

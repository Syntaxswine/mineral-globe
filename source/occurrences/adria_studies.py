"""Adamuša and Žune-Dolinac. Preserve the print, test the arithmetic, keep the evidence populations separate."""
from adria import D,sha,read,url,tab,digest
from collections import Counter
import json,re
from functools import lru_cache

BASE='sites areas limits facilities'.split()
NAMES=BASE+'districts overlaps fluids analytes unitcheck growth thermal sources'.split()
@lru_cache(None)
def page(k,n):
    with pdf.PdfDocument(D/(k+'.pdf'))as doc:
        return ' '.join(doc[n-1].get_textpage().get_text_bounded().replace('\x02','').split())
def receipt(k,n,phrase):
    s=page(k,n)
    assert phrase in s,(n,phrase)
    return dict(pdf=n,printed=n+2 if k=='lj16'else '',offset=s.index(phrase),anchor=phrase,
        page_sha256=digest(s.encode()),file=k+'.pdf',doi='10.4154/gc.2016.02'if k=='lj16'else'10.1007/s00126-009-0249-z',
        url=url(k+'.pdf')+'#page='+str(n))

import pypdfium2 as pdf
def grid(pg,xs,ys):
    with pdf.PdfDocument(D/'lj16.pdf')as doc:
        p=doc[pg-1];t=p.get_textpage()
        rows=[[[]for _ in xs[:-1]]for q in ys[:-1]]
        from bisect import bisect_right as idx
        for i in range(t.count_chars()):
            l,b,r,u=t.get_charbox(i)
            x,y=(l+r)/2,p.get_height()-(b+u)/2
            ii,j=idx(xs,x)-1,idx(ys,y)-1
            if 0<=ii<len(xs)-1 and 0<=j<len(ys)-1:
                rows[j][ii].append(t.get_text_range(i,1))
        return [[' '.join(''.join(c).split())for c in row]for row in rows]
def cells():
    xs=[t/1.48 for t in [53,126,193]+[278+44.9*i for i in range(13)]]
    ys=[(153+i*15.45)/1.48 for i in range(18)]+[(442+i*15.45)/1.48 for i in range(8)]+[(629+i*15.5)/1.48 for i in range(15)]
    pool=grid(18,xs,ys)
    xs2=[(59+i*40.85)/1.31 for i in range(17)]
    ys2=[42+(81+i*13.7)/1.31 for i in range(18)]+[42+(337+i*13.7)/1.31 for i in range(8)]+[42+(502+i*13.7)/1.31 for i in range(15)]
    values=grid(19,xs2,ys2)
    return pool[:25]+pool[26:],values[:25]+values[26:]

ION=['Li+','Na+','K+','Mg2+','Ca2+','F-','Cl-','Br-','I-','NO3^2-','SO4^2-']
def chemistry():
    left,right=cells()
    assert len(left)==len(right)==39
    results=[];tests=[];analyses=[]
    for num,(t,u)in enumerate(zip(left,right,strict=True),1):
        first=num<=25
        label=('A'if first else'Z')+str(num if first else num-25).zfill(2)
        sample,material,event=t[:3]
        data=t[3:-1]
        note=[]
        if sample=='DZ 3/II':note.append('Same printed ID twice. Keep both rows separate pending lab confirmation.')
        if material=='Dark limestone':note.append('Whole host rock. Matrix contributions unresolved.')
        if num>37:note.append('Quartz in this block is absent from the sample lists in §§4.2 and 5.4. Table attribution only.')
        locator='Table 1 · '+('Ljubija/Adamuša'if first else'Žune/Dolinac')+' · row '+str(int(label[1:]))
        receipt0=receipt('lj16',18,sample)
        # Find the right instance of the repeated printed name.
        if num==30:receipt0['offset']=page('lj16',18).rindex(sample)
        results.append(dict(id=label,locality='Adamuša'if first else'Žune-Dolinac',sample=sample,material=material,event=event,
            locator=locator,note=' '.join(note),evidence='rock control'if material=='Dark limestone'else'table only'if num>37 else'mineral leach',
            **receipt0))
        for j,(ion,x)in enumerate(zip(ION,data,strict=True)):
            state='blank'if not x else'upper bound'if x.startswith('<')else'numeric'
            assert not x or re.fullmatch(r'<?\d+(?:[.,]\d+)?',x)
            analyses.append(dict(id=label,sample=sample,ion_print=ion,unit_print='meg/l'if j in (4,5,6)else'meq/l',
                raw=x,state=state,locator=locator+' · column '+str(j+4),method='AAS' if j<5 else 'DX-500 IC'if j<9 else 'bulk leach, instrument not specified per ion',
                source=url('lj16.pdf')+'#page=18',sha256=receipt0['page_sha256']))
        # Test the numerical relation only. Compare to display precision plus half of one input unit.
        for j,y,mass,places,column in [(1,t[-1],22.99,0,0),(6,u[0],35.45,0,1),(7,u[1],79.904,2,2),(4,u[2],40.078,2,3)]:
            x=data[j]
            assert bool(x)==bool(y)
            if not x:continue
            delta=abs(float(x)/mass-float(y))
            allowance=.5/mass+.5*10**-places
            trials=abs(float(x)/(2000 if j==4 else 1000)-float(y))
            tests.append(dict(id=label,sample=sample,ion=ION[j],left=x,right=y,unit_print='mol/l',
                divisor=mass,quotient=round(float(x)/mass,7),residual=round(delta,7),allowance=round(allowance,7),
                mass_division_fits=int(delta<=allowance),if_meq=round(float(x)/(2000 if j==4 else 1000),7),
                meq_to_mol_fits=int(trials<=.5*10**-places+.0005),locator=locator+(' · p. 21 col '+str(column)if column else' · p. 20 final col'),
                source=url('lj16.pdf')+'#page='+('19'if column else '18'),sha256=digest(page('lj16',19 if column else 18).encode())))
    return results,analyses,tests

def history():
    rows=[]
    def add(k,n,locator,old,new,anchor,note,kind='sequence'):
        rows.append(dict(id='G'+str(len(rows)+1).zfill(2),context=locator,earlier=old,later=new,note=note,kind=kind,**receipt(k,n,anchor)))
    add('lj09',4,'District · Fig. 3a discussion','Dark limestone','White calcite vein','White calcite veins','Crosscut. No correlation to a specific leach.')
    add('lj09',4,'District · after Fig. 3a reference','Dark siderite','Siderite and calcite veins','locally intersect the dark siderite','Local intersection. No order between the two vein minerals.')
    add('lj09',4,'Vidrenjak opencast · earlier work','Dolostone','Barite and fluorite veins','crosscut the dolostones','Attributed to Palinkaš (1988). Distinct from Žune-Dolinac.','cited observation')
    add('lj16',8,'Fig. 8B · voids','Saddle siderite','Ankerite','saddle siderite lining','Authors allow missing members.')
    add('lj16',8,'Fig. 8B · voids','Ankerite','Sulphides','ankerite, sulphides and quartz','Authors allow missing members.')
    add('lj16',8,'Fig. 8B · voids','Sulphides','Quartz','ankerite, sulphides and quartz','Opposite order to §5.2. No demonstrated common cavity or quartz generation.','order in tension')
    add('lj16',8,'Fig. 8C · replacement front','Micritic limestone','Ankerite','replaces micritic dark limestones','Stained section. Replacement, not growth into a void.')
    add('lj16',8,'Fig. 8D · replacement','Late diagenetic dolomite','Ankerite','mimically replaced','Fading grain boundaries alone do not establish the next event.')
    add('lj16',8,'Fig. 8F · host cement','Greywacke','Fine sideritic cement','pervades greywacke sandstone','Keep detrital quartz separate from hydrothermal quartz.')
    add('lj16',10,'§5.1 (i) · massive ore','Limestone and dolostone','Dark massive siderite','replacement of dolostones','Authors infer Fe metasomatism.')
    add('lj16',10,'§5.1 · veins and Fig. 9E','Sideritization','Silicification','followed by silicification','Strain fringes and shadows around pyrite. Process order.')
    add('lj16',10,'§5.1 · Fig. 9F','Recrystallized galena','Fracture and silica cement','fragments stuck together','Fragments with matching edges. Silica phase unspecified.')
    add('lj16',11,'§5.2 · Adamuša zebra cavities','Light zebra siderite','Quartz','follows precipitation of light','Growth zones host primary inclusions. No link to a particular Table 1 aliquot.')
    add('lj16',11,'§5.2 · Adamuša zebra cavities','Quartz','Galena, sphalerite, chalcopyrite and pyrite','precedes the precipitation of sulphides','No internal sulphide order. Compare Fig. 8B before inferring a single sequence.','order in tension')
    return rows
def thermal():
    rows=[]
    def pop(n,host,group,sal,th,anchor,note):
        rows.append(dict(id='T'+str(len(rows)+1).zfill(2),material=host,locality='Žune-Dolinac'if n==15 else'Adamuša',population=group,
            wt_NaCl_equiv=sal,Th_C=th,note=note,**receipt('lj16',n,anchor)))
    pop(13,'Siderite','Light zebra bands · primary','14.1–16.0','147–164','14.1 and 16.0','Liquid homogenization. Small secondaries unmeasured.')
    pop(13,'Quartz','Vein intergrowth · primary III','11.5–20','97–250','20 to 11.5','Room-temperature vapour subset for salinity. Milky quartz unmeasurable.')
    pop(13,'Quartz','Vein intergrowth · pseudosecondary IV','2.0–9.0','90–133','2.0 to 9.0','Possible stretching or metastability.')
    pop(13,'Siderite','Vein spar · primary','5.7–6.7','120–127','5.7 and 6.7','Liquid homogenization.')
    pop(15,'Fluorite','Halite-bearing discussion','26.0–41.7','','26.0 and 41.7','Multiple dissolution paths. No single temperature paired.')
    pop(15,'Fluorite','III · liquid-rich','3.5–25','175–275','25 to 3.5','Liquid homogenization. Retain endpoints as printed.')
    pop(15,'Fluorite','IV · vapour-rich','5.1–33.4','125–245','33.4 to 5.1','Possible leakage. Compare the incompatible range below.')
    pop(15,'Fluorite','IV · boiling interpretation','0.4–5','125–245','0.4 to 5','Same type and interval, incompatible salinity. Subset unknown. Do not pool.')
    return rows

def clean(rows):
    return [{k:str(v)for k,v in t.items()}for t in rows]
def survey(data):
    import shapely
    from shapely.geometry import shape
    sites=data['sites']
    g=[shape(json.loads(r['geometry']))for r in data['areas']]
    out=[]
    for i,j in sorted(zip(*shapely.STRtree(g).query(g,predicate='intersects'))):
        if i>=j:continue
        a,b=sites[i],sites[j]
        shared=g[i].intersection(g[j]).area
        if shared<=1:continue
        out.append(dict(first=a['site'],second=b['site'],name1=a['name'],name2=b['name'],
            scope='both mapped'if a['action']==b['action']=='map'else'has hold',shared_ha=round(shared/1e4,6),
            first_pct=round(100*shared/g[i].area,4),second_pct=round(100*shared/g[j].area,4)))
    out.sort(key=lambda t:-max(t['first_pct'],t['second_pct']))
    # Roll up by independent check point, never imply full-field containment by a unit.
    groups=Counter(r['dgu_county']or'outside county check'for r in sites)
    districts=[]
    for name,n in sorted(groups.items()):
        selected=[r for r in sites if (r['dgu_county']or'outside county check')==name]
        shown=[t for t in selected if t['action']=='map']
        districts.append(dict(county=name,fields=n,mapped=len(shown),held=n-len(shown),
            operating_label=sum(r['mr_status']=='operating'for r in shown),
            closed_label=sum(r['mr_status']=='closed'for r in shown),products=' | '.join(sorted({t['main'] for t in shown}))))
    return districts,out

def datasets(data):
    district,over=survey(data)
    fluids,analytes,tests=chemistry()
    sources=[]
    for file in sorted(D.glob('*.url')):
        name=file.stem
        sources.append(dict(file=name,bytes=(D/name).stat().st_size,sha256=sha(name),retrieved_utc=read(name+'.time').decode().strip(),url=url(name)))
    extra=dict(districts=district,overlaps=over,fluids=fluids,analytes=analytes,unitcheck=tests,growth=history(),thermal=thermal(),sources=sources)
    return {**data,**{k:clean(v)for k,v in extra.items()}}

def public(d,changes):
    from shapely.geometry import shape
    out={k:d[k] for k in NAMES if k not in ('sites','areas','sources','limits')}
    out['sites']=[]
    out['limits']=[{k:t[k]for k in ('site','register','name','product','main','municipality','reg_status','county','feature','valid')}for t in d['limits']]
    for t,a in zip(d['sites'],d['areas'],strict=True):
        assert t['site']==a['site']
        z={k:v for k,v in t.items()if k not in ('sha256','file','url','stamp','codes','n_vertices','projection_max_deg','gml_max_deg')}
        if z['action']=='map':z['world']=changes.get(z['site'],'HR')
        # Compact outline preview in local metres, origin at candidate marker. Use the CSV for measurements.
        g=shape(json.loads(a['geometry']))
        def ring(rr):return [[round(x-float(z['x']),1),round(y-float(z['y']),1)]for x,y in rr.coords]
        z['lines']=[ring(w.simplify(.3))for p in g.geoms for w in [p.exterior,*p.interiors]]
        if a['tocke']not in ('same','[]'):
            z['alternative']=[[[round(x-float(z['x']),1),round(y-float(z['y']),1)]for x,y in coords]
                              for q in json.loads(a['tocke'])for coords in [q['outer'],*q['holes']]]
        out['sites'].append(z)
    return out
def build(changes,table):
    import csv
    csv.field_size_limit(max(csv.field_size_limit(),16000000))
    data=datasets({k:tab('Vugg-Adria-'+k+'.csv')for k in BASE})
    for k in NAMES[len(BASE):]:table('Vugg-Adria-'+k+'.csv',data[k])
    return public(data,changes)

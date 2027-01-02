"""Replay the Zimbabwe craton survey and Kwekwe study. See Vugg-Kwekwe.md."""
import csv, io, json, sys, math, zipfile, re
from collections import Counter
from pathlib import Path
from decimal import Decimal
from pyproj import Geod
from disc import root,ref,sha

cache=Path('atlas36/kwe60')
geod=Geod(ellps='WGS84')
read=lambda name:ref('Kwekwe-'+name)
def put(name,b):
    f=root/('Vugg-Kwekwe'+name)
    if '--write' in sys.argv:f.write_bytes(b)
    assert f.read_bytes()==b,f
def table(name,rows):
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    put('-'+name+'.csv',f.getvalue().encode())

def originals():
    import fitz,yearbook,warnings
    from openpyxl import load_workbook
    from lxml.html import fromstring
    land=next(q for q in ref('regional-sources')if q['file']==yearbook.units)
    paths={}
    def record(f,b,url):
        paths[f]=dict(key=f,url=url,bytes=len(b),sha256=sha(b))
    for key in ['jcu.html','jcu.zip','ipis.pdf']:
        f=cache/key
        record(key,f.read_bytes(),(cache/(key+'.url')).read_text('utf8').strip())
    record(land['file'],Path(yearbook.units).read_bytes(),land['input_or_query'])
    assert paths[land['file']]['sha256']==land['sha256']
    data=(cache/'jcu.html').read_text('utf8')
    assert 'Creative Commons - Attribution alone' in ' '.join(fromstring(data).text_content().split())
    ring=json.loads(re.search(r'let areas =L.geoJSON\((\[.*?\])\)',data)[1])[0]['geometry']['coordinates'][0]
    with zipfile.ZipFile(cache/'jcu.zip')as z:
        files=['Zimbabwegolddeposits/Zimbawegolddeposits copy.'+ext for ext in ['csv','xlsx']]
        b,x=[z.read(name)for name in files]
        for name in files:record(name,z.read(name),paths['jcu.zip']['url'])
    table('sources',list(paths.values()))
    with fitz.open(cache/'ipis.pdf')as doc:
        table('pages',[dict(key='R'+str(n),file='ipis.pdf',page=n,
              text_sha256=sha(' '.join(doc[n-1].get_text().split()).encode()),
              gray72_sha256=sha(doc[n-1].get_pixmap(colorspace=fitz.csGRAY).samples)) for n in [5,6,7,12]])
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',module='openpyxl')
        wb,values=[load_workbook(io.BytesIO(x),data_only=b).active for b in [False,True]]
    assert wb.title=='Zimbawegolddeposits copy' and wb.max_row==656 and wb.max_column==10
    rows=list(csv.reader(b.decode('latin1').splitlines()))
    assert len(rows)==656
    for n,r in enumerate(rows,1):
        assert len(r)==10
        for j,t in enumerate(r,1):
            v=values.cell(n,j).value
            if n<=2 or t in ('','?'):
                assert t==('' if v is None else v),(n,j,t,v)
            elif j<=8:assert Decimal(t)==Decimal(str(v)),(n,j,t,v)
            else:assert abs(float(t)-v)<0.000001
    assert rows[0]==['Long','','','Lat','','','Kg','Grade','Decimal','Decimal']
    positions=[]
    for n,r in enumerate(rows[2:653],3):
        assert wb['I'+str(n)].value==f'=A{n}*100+B{n}*100/60+C{n}*100/3600'
        assert wb['J'+str(n)].value==f'=D{n}*100+E{n}*100/60+F{n}*100/3600'
        positions.append(dict(key='Z'+str(n),row=n,**dict(zip('a b c d e f kg grade decimal_i decimal_j'.split(),r)),
                              csv_line_sha256=sha(b.splitlines()[n-1])))
    for col in 'IJ':
        for n,fn,op in ((655,'MAX',max),(656,'MIN',min)):
            assert wb[col+str(n)].value==f'={fn}({col}3:{col}653)'
            assert values[col+str(n)].value==op(values[col+str(i)].value for i in range(3,654))
    table('original',positions)
    tests=[]
    for x in positions:
        lon,lat=coords(x)
        tests.append([lon,lat,x['key'],'Zimbabwe','','','',x['key']])
    from shapely.geometry import Point,Polygon
    poly=Polygon([(float(lon),float(lat)) for lon,lat in ring])
    assert all(poly.contains(Point(x,y)) and not poly.contains(Point(-y,-x)) for x,y,*_ in tests)
    hits,miss,borders=yearbook.spatial(tests,ref('country-coverage'))
    assert hits=={'ZW':647,'MZ':4}
    table('boundary',borders)
def coords(t):
    def axis(a,b,c):
        x,y,z=[int(t[k])for k in (a,b,c)]
        assert 0<=y<60 and 0<=z<60
        return (x*3600+y*60+z)/3600
    return axis('d','e','f'),-axis('a','b','c')

def gold():
    raw=read('original')
    holds={t['id']:t['point_code']for t in read('boundary')}
    assert len(raw)==651 and set(holds)=={'Z547','Z555','Z556','Z562'}
    shared=Counter(map(coords,raw))
    out=[]
    for i,t in enumerate(raw,3):
        lon,lat=coords(t)
        assert t['key']=='Z'+str(i)and int(t['row'])==i
        assert abs(lat*100+float(t['decimal_i']))<.000001 and abs(lon*100-float(t['decimal_j']))<.000001
        k=t['key']
        out.append(dict(**t,name='Gold · survey row '+str(i),code='ZW',commodity='Gold',
            lat=f'{lat:.8f}',lon=f'{lon:.8f}',shared=shared[lon,lat],site='' if k in holds else 'NIL-'+k,
            hold='Natural Earth · '+holds[k] if k in holds else ''))
    assert [t['key']for t in out if t['kg']=='?']==['Z211']
    assert sum(t['grade']==''for t in out)==6 and len(shared)==637
    table('gold',out)
    return out

def neighbourhood(points,rows):
    # First screen in degrees is intentionally wider than 1 km at 16–22° S.
    names=[r for r in ref('Nile-names')if r['code']=='ZW'and r['site']]
    gap={r['key']for r in names}-{r['key']for r in ref('Nile-near')}
    assert len(names)==1424 and len(gap)==1321
    refs=[(float(r['lon']),float(r['lat']),r['key'],r['name'],'Name')for r in names]
    refs.extend((a[0],a[1],a[7],a[2],'Baseline')for a in rows if 26<a[0]<34 and -23<a[1]<-15)
    out=[]
    for v in points:
        if v['hold']:continue
        x,y=coords(v)
        for lon,lat,k,name,kind in refs:
            if abs(lon-x)>.02 or abs(lat-y)>.02:continue
            az,_,m=geod.inv(x,y,lon,lat)
            if m>1000:continue
            inside=abs(lon-x)*3600<=15 and abs(lat-y)*3600<=15
            out.append(dict(key=v['key']+'-'+k,gold=v['key'],record=k,name=name,kind=kind,
                m=f'{m:.2f}',azimuth=f'{az:.3f}',box='Y'if inside else '',gap='Y'if k in gap else ''))
    out.sort(key=lambda v:(int(v['gold'][1:]),float(v['m']),v['record']))
    table('near',out)

# Numeric transcription, pp. 359–360. Identifier in the first field is the
# line of the author-upload text view used for review. Repeats stay separate.
row_text="""2162 P17 1 I+II 33.632 0.545 0.101 1.160 0.556 0.100 0.028 0.101 0.019 0.555
2164 P18 1 I+II 41.988 0.473 0.059 1.894 0.238 0.115 0.028 0.220 0.039 0.587
2165 P21 1 I+II 326.574 3.081 2.117 1.741 0.844 0.270 0.034 3.003 0.012 0.341
2167 P22 1 I+II 120.224 0.813 0.226 1.968 0.463 0.279 0.052 0.727 0.011 0.286
2169 P24 1 I+II 118.542 1.133 0.455 1.665 0.306 0.281 0.053 0.831 - 0.118
2171 P3 2 I+II 2.087 0.428 0.013 0.090 0.069 0.003 - 0.028 0.004 0.047
2173 P7 2 I+II 14.473 - 0.041 0.209 0.172 0.004 - 0.122 0.008 0.131
2175 P46 2 I+II 84.616 0.788 0.642 0.368 0.140 0.082 0.022 0.253 - 0.060
2176 GP43 2 I+II 120.590 1.641 0.278 14.035 2.647 1.030 0.429 0.093 0.108 0.767
2178 GP46 2 I+II 28.193 0.893 0.118 1.680 0.412 0.172 0.102 0.046 0.009 0.156
2180 GP48 2 I+II 108.419 1.549 0.398 7.645 2.015 0.766 0.458 0.111 0.040 0.298
2182 GP48 2 I+II 149.863 1.628 0.560 10.914 2.860 1.075 0.662 0.085 0.059 0.424
2184 GP48 2 I+II 158.596 2.051 0.567 11.410 3.324 1.130 0.735 0.088 0.072 0.596
2186 GP57 2 I+II 79.637 1.704 0.325 6.787 1.202 0.515 0.243 0.080 0.071 0.472
2187 GP57 2 I+II 38.910 0.872 0.145 3.289 0.592 0.263 0.126 0.061 0.031 0.192
2189 GP60 2 I+II 228.038 7.466 0.952 8.907 2.052 1.121 0.596 0.164 0.020 0.284
2191 GP60 2 I+II 189.546 6.798 0.781 8.099 1.712 0.949 0.410 0.183 0.020 0.407
2193 JO10 1 II 152.939 1.822 0.560 1.326 0.085 0.245 0.057 1.331 0.006 0.063
2195 JO19 1 II 28.286 0.602 0.142 0.393 - 0.067 0.020 0.121 - 0.055
2197 JO19 1 II 27.136 0.541 0.119 0.450 0.049 0.080 0.022 0.081 0.003 0.092
2199 JO21 1 II 0.426 0.559 0.008 - - 0.002 - 0.036 0.003 0.027
2200 JO13 2 II 13.683 0.627 0.067 0.530 0.110 0.044 0.005 0.051 0.006 0.090
2202 JO18 2 II 45.517 1.451 0.187 2.505 0.583 0.234 0.076 0.181 0.018 0.459
2204 JO20 2 II 6.920 0.413 0.033 0.207 - 0.018 0.006 0.044 0.004 0.077
2206 JO22 2 II 33.022 1.264 0.142 0.451 - 0.121 0.052 0.141 0.003 0.048
2208 JO26 2 II 2.450 - 0.020 0.062 - 0.005 - 0.032 - 0.024
2210 IN9 1 II 16.381 1.548 0.090 0.909 0.093 0.095 0.029 0.077 0.014 0.103
2212 IN16 1 II 255.891 18.166 1.410 46.665 0.400 0.839 0.234 0.971 0.067 0.396
2213 IN17 1 II 88.978 13.016 0.329 26.051 0.071 3.121 0.389 0.226 0.346 0.218
2215 IN8 2 II 84.659 7.262 0.375 16.174 0.161 1.200 0.339 0.295 0.073 0.178
2217 IN22 2 II 54.592 4.990 0.228 9.714 0.045 0.808 0.170 0.170 0.142 0.058
2219 IN32 2 II 31.735 2.298 0.209 8.033 - 0.285 0.066 0.048 0.028 0.111
2221 IN32 2 II 24.134 1.679 0.165 6.478 - 0.220 0.045 0.045 0.017 0.018
2223 I46 2 II 240.634 14.167 0.965 16.070 0.446 5.734 1.870 0.376 0.074 0.083
2225 DL 0 - 0.063 0.348 0.006 0.030 0.038 0.001 0.004 0.017 0.002 0.009"""
headers='Na K Li Ca Mg Sr Ba B Mn Fe'.split()
# Column-view numeric tokens. Inclusion dashes can disappear in this rendering.
# Only compare numeric sequences. Never use it to assign rows.
column_text="""33.632 41.988 326.574 120.224 118.542 2.087 14.473 84.616 0.545 0.473 3.081 0.813 1.133 0.428 0.788 0.101 0.059 2.117 0.226 0.455 0.013 0.041 0.642 1.160 1.894 1.741 1.968 1.665 0.090 0.209 0.368 0.556 0.238 0.844 0.463 0.306 0.069 0.172 0.140 0.100 0.115 0.270 0.279 0.281 0.003 0.004 0.082 0.028 0.028 0.034 0.052 0.053 0.022 0.101 0.220 3.003 0.727 0.831 0.028 0.122 0.253 0.019 0.039 0.012 0.011 0.004 0.008 0.555 0.587 0.341 0.286 0.118 0.047 0.131 0.060
120.590 28.193 108.419 149.863 158.596 79.637 38.910 228.038 189.546 1.641 0.893 1.549 1.628 2.051 1.704 0.872 7.466 6.798 0.278 0.118 0.398 0.560 0.567 0.325 0.145 0.952 0.781 14.035 1.680 7.645 10.914 11.410 6.787 3.289 8.907 8.099 2.647 0.412 2.015 2.860 3.324 1.202 0.592 2.052 1.712 1.030 0.172 0.766 1.075 1.130 0.515 0.263 1.121 0.949 0.429 0.102 0.458 0.662 0.735 0.243 0.126 0.596 0.410 0.093 0.046 0.111 0.085 0.088 0.080 0.061 0.164 0.183 0.108 0.009 0.040 0.059 0.072 0.071 0.031 0.020 0.020 0.767 0.156 0.298 0.424 0.596 0.472 0.192 0.284 0.407
152.939 28.286 27.136 0.426 13.683 45.517 6.920 33.022 2.450 1.822 0.602 0.541 0.559 0.627 1.451 0.413 1.264 0.560 0.142 0.119 0.008 0.067 0.187 0.033 0.142 0.020 1.326 0.393 0.450 0.530 2.505 0.207 0.451 0.062 0.085 0.049 0.110 0.583 0.245 0.067 0.080 0.002 0.044 0.234 0.018 0.121 0.005 0.057 0.020 0.022 0.005 0.076 0.006 0.052 1.331 0.121 0.081 0.036 0.051 0.181 0.044 0.141 0.032 0.006 0.003 0.003 0.006 0.018 0.004 0.003 0.063 0.055 0.092 0.027 0.090 0.459 0.077 0.048 0.024
16.381 255.891 88.978 84.659 54.592 31.735 24.134 240.634 1.548 18.166 13.016 7.262 4.990 2.298 1.679 14.167 0.090 1.410 0.329 0.375 0.228 0.209 0.165 0.965 0.909 46.665 26.051 16.174 9.714 8.033 6.478 16.070 0.093 0.400 0.071 0.161 0.045 0.446 0.095 0.839 3.121 1.200 0.808 0.285 0.220 5.734 0.029 0.234 0.389 0.339 0.170 0.066 0.045 1.870 0.077 0.971 0.226 0.295 0.170 0.048 0.045 0.376 0.014 0.067 0.346 0.073 0.142 0.028 0.017 0.074 0.103 0.396 0.218 0.178 0.058 0.111 0.018 0.083
0.063 0.348 0.006 0.030 0.038 0.001 0.004 0.017 0.002 0.009"""
doi='https://doi.org/10.2113/gsecongeo.102.3.347'
row_url='https://www.researchgate.net/publication/235917184_Multistage_Au-As-Sb_Mineralization_and_Crustal-Scale_Fluid_Evolution_in_the_Kwekwe_District_Midlands_Greenstone_Belt_Zimbabwe_A_Combined_Geochemical_Mineralogical_Stable_Isotope_and_Fluid_Inclusion_St'
col_url='https://studylib.net/doc/29006743/2007-buchholzetal-econgeol102'
def inclusion():
    blocks=[x.split()for x in row_text.splitlines()]
    limits=blocks.pop()[4:]
    assert len(blocks)==34 and len(limits)==10
    cross=[]
    for (start,end,a,b),stream in zip([(0,8,1620,1695),(8,17,1736,1825),(17,26,1855,1937),
                                (26,34,1964,2041),(34,35,2042,2051)],column_text.splitlines()):
        vals=[q[4:]for q in blocks[start:end]] or [limits]
        digits=[t for col in zip(*vals) for t in col if t!='-']
        assert digits==stream.split()
        cross.append(dict(key='T'+str(start+1),table='5',page=360,section='Data'if start<34 else 'Detection limits',
            rows=f'{start+1}–{end}' if start<34 else 'DL',first_line=blocks[start][0]if start<34 else '2225',
            column_lines=f'{a}–{b}',numbers=len(digits),below=len(vals)*10-len(digits),stream_sha256=sha(stream.encode()),
            doi=doi,row_view=row_url,column_view=col_url))
    table('crosscheck',cross)
    assays=[];cells=[];repeat=Counter(v[1]for v in blocks)
    for i,(line,s,stage,fluid,*values) in enumerate(blocks,1):
        assert len(values)==10 and stage in ['1','2']
        m='P'if i<=8 else 'G'if i<=17 else 'J'if i<=26 else 'I'
        reef=('A' if stage=='1'else 'Lion')if m=='P'else {'G':'Phoenix','J':'Jojo','I':'Indarama'}[m]
        key='Q'+str(i)
        assays.append(dict(key=key,mine=m,reef=reef,sample=s,repeats=repeat[s],stage=stage,dominant=fluid,host='Quartz',
             page=360,table=5,row=i,source_line=line,**dict(zip(headers,values))))
        for col,t,threshold in zip(headers,values,limits):
            if t!='-':assert Decimal(t)>=Decimal(threshold),(i,col,t,threshold)
            cells.append(dict(key=key+'-'+col,analysis=key,sample=s,row=i,column=col,unit='equivalent ppm',
                value=t,limit=threshold,qualifier='Below detection' if t=='-'else 'Reported',
                element_over_Na=''if t=='-'else f'{Decimal(t)/Decimal(values[0]):.9f}'))
    assert sum(t['value']=='-'for t in cells)==18
    table('assays',assays)
    table('cells',cells)

# Each study statement is scoped to the cited mine and reef. Source numbers
# with a decimal in tonnes are compared at that precision, using half-up.
def district(points,core):
    from decimal import ROUND_HALF_UP
    notes=[
      ('P','Primrose','4.3','t','~10','349, 351','A, Primrose, B Dyke and Lion · levels 5, 6, 8 and 9',
       'No production pair. Two weights round to 4.3 t but their grades are 14.3 and 15.8. Z367 is near the Primrose label yet its reported values differ.', 'Z367','N882797'),
      ('G','Globe and Phoenix','123.9','t','27.6','351, 354','East, Phoenix Main and North 1–2 · levels 6 and 8',
       'The paper also gives 1,833 t of stibnite. MRDS is closer to this row than the GeoNames Globe and Phoenix label. MinEx 1734 stays held at its published positive latitude.','Z393','N891037'),
      ('J','Jojo','452','kg','9.8','354','Vein, wall rock and iron formation · see level 10',
       'The Jojo section is associated with Anzac in the 1991 report title. Neither the section boundary nor a surveyed shaft is identified here.','Z362','N7395357'),
      ('I','Indarama','5.145','t','9.4','355','Indarama reef · levels 2–10 and earlier material',
       'The paper includes Futi among the reef names and reports 1,592 t of stibnite concentrate. Separate points carry the same deposit name. Their reference features remain unclear.','Z397','N889864')]
    sites=[];pairs=[]
    g={t['key']:t for t in points}
    for k,name,mass,unit,grade,pages,scope,note,focus,geo in notes:
        matches=[];weights=[]
        for v in points:
            if v['kg']=='?':continue
            weight=Decimal(v['kg'])/(1000 if unit=='t'else 1)
            if weight.quantize(Decimal(mass),rounding=ROUND_HALF_UP)!=Decimal(mass):continue
            weights.append(v['key'])
            if v['grade']and Decimal(v['grade'])==Decimal(grade.lstrip('~')):matches.append(v['key'])
        assert matches==([]if k=='P'else [focus])
        sites.append(dict(key=k,name=name,pages=pages,reported=mass,unit=unit,grade=grade,weight_rows=' '.join(weights),
                     candidate=' '.join(matches),focus=focus,label=geo,scope=scope,note=note))
    table('mines',sites)
    # Retain the individual coordinate claims, including two dependent USGS editions.
    controls={
      'G':['Z393','10256164','E1037','ZWd067','N891037','N882797'],
      'P':['Z367','N882797','10256164','Z393','Z420'],
      'J':['Z362','MXA-62372','N7395357'],
      'I':['Z397','N891354','N880462','N889864','Z400','10231519','E1038','ZWd068','AFR-ZWE036']}
    if core is None:
        core=[t for t in read('anchors')if t['type']=='Baseline']
    else:
        ids={i for targets in controls.values()for i in targets}
        core=[dict(record=r[7],lon=str(r[0]),lat=str(r[1]),name=r[2])for r in core if r[7]in ids]
    refs={v['record']:(v['lon'],v['lat'],v['name'],'Baseline')for v in core}
    for f,kind in [('Nile-names','GeoNames'),('Vohy-sites','USGS')]:
        refs.update({r['key']:(r['lon'],r['lat'],r['name'],kind)for r in ref(f) if r['code']=='ZW'})
    refs.update({r['key']:(r['lon'],r['lat'],'Survey row '+str(r['row']),'JCU')for r in points})
    for v in sites:
        key=v['key'];a,b=coords(g[v['focus']])
        for k in controls[key]:
            lon,lat,name,kind=refs[k]
            x,y=coords(g[k])if kind=='JCU'else(float(lon),float(lat))
            az,_,m=geod.inv(a,b,x,y)
            pairs.append(dict(key=key+'-'+k,mine=key,focus=v['focus'],record=k,name=name,type=kind,
                lat=lat,lon=lon,m=f'{m:.2f}',east_m=f'{m*math.sin(math.radians(az)):.2f}',north_m=f'{m*math.cos(math.radians(az)):.2f}'))
    table('anchors',pairs)
    assert len(pairs)==23

def events():
    items=[
      ('P',349,'A and Primrose reefs','Lion reef','Displacement','About 15 m of offset. Earlier quartz includes sulfide-bearing bands.'),
      ('P',351,'Laminated Lion vein','Massive stibnite','Overprint','Stibnite mineralisation followed in brittle vein material. Do not assign all stibnite to one growth pulse.'),
      ('G',351,'East reef','Apple reef','Crosscut','Apple cuts East. The authors question the assignment of Apple to stage 2. Other inter-reef orders lack direct junctions.'),
      ('G',351,'Banded Phoenix Main veins','Brecciated gold–stibnite veins','Crosscut','Local relation within the Phoenix Main reef, distinct from the East–Apple contact.'),
      ('J',354,'Quartz, gold, pyrite and arsenopyrite','Quartz, carbonate, gold and stibnite','Crosscut','Stage 2 cuts stage 1. Gold was not visible in the second assemblage.'),
      ('J',354,'Stage 2 gold-bearing vein','Late carbonate–stibnite vein','Author sequence','Open-space fill in the last stage. No individual mineral order within a vein.'),
      ('I',355,'Stage 1 quartz–Au–As sulfides','Stage 2 quartz–carbonate–Au–stibnite','Author sequence','Development varies between reefs. This sequence does not date all adjacent mines.'),
      ('I',355,'Benson stage 2 veins','Barren carbonate, stibnite and framboidal pyrite','Crosscut','The stage 3 crosscut is reported for Benson. Keep it separate from the Indarama reef gas measurements.'),
      ('I',360,'Quartz 2b','Stibnite 2b','Shared event proposed','Quartz enclosed in stibnite. The authors propose a common event from type IV inclusions. No directional edge.')]
    return [dict(key='H'+str(i),mine=k,page=p,first=a,second=b,basis=t,limit=u,ordered='no'if i==9 else 'yes')
            for i,(k,p,a,b,t,u)in enumerate(items,1)]

def populations():
    groups=[
      ('P','A','Quartz 1','I','360','Microthermometry','~5.5','NaCl eq.','220–300','Mean clathrate melting 6.7 °C. The authors report mean homogenisation at 280 °C. Do not pair group means as individual inclusions.'),
      ('I','Indarama','Stibnite 2a','II','362','Microthermometry','5.4','NaCl eq.','~80','Four primary inclusions in the text.'),
      ('I','Indarama','Stibnite 2b','II','362','Microthermometry','>23','NaCl eq.','~144','Final melting −22.1 °C. Threshold only.'),
      ('I','Indarama','Stibnite 2b','II','362','Microthermometry','>28','CaCl₂–NaCl eq.','54–118','Final melting near −43.2 °C. Mean homogenisation 82 °C. No chemical measurement of the salt proportions.'),
      ('I','Indarama','Quartz 2b','IV','362','Laser Raman','','','','Mean gas composition only. A positive melting value in the text conflicts with the sign for adjacent stibnite. Do not repair it.'),
      ('I','Indarama','Stibnite 2b','IV','362','Phase change','','','−104.3','A similar methane–nitrogen mixture was inferred. The quartz Raman result cannot be assigned to stibnite.'),
      ('I','Indarama','Stibnite 2b','V','362','Phase change','','','−92','Methane inferred, possible carbon dioxide from final melting near −57 °C. No quantitative Raman result here.')]
    return [dict(key='F'+str(i),mine=k,reef=r,host=h,inclusion=t,page=p,method=method,salinity_wt_pct=s,basis=b,
         Th_C=th,CH4_mol_pct='70' if i==5 else '',N2_mol_pct='30' if i==5 else '',limit=note)
         for i,(k,r,h,t,p,method,s,b,th,note) in enumerate(groups,1)]

def build(original=False,rows=None):
    if original:
        originals()
        if rows is None:
            import kian
            rows=kian.core()
    out=gold()
    if original:neighbourhood(out,rows)
    district(out,rows)
    inclusion()
    table('events',events())
    table('fluids',populations())
    data={k:read(k)for k in 'gold near anchors mines assays cells events fluids sources crosscheck'.split()}
    near=data['near']
    shown={q['key'] for q in out if q['site']}
    assert len(shown)==647 and len(near)==len({q['key']for q in near})==742
    assert all(v['gold']in shown and 0<=float(v['m'])<=1000 for v in near)
    assert len({t['record']for t in near if t['gap']})==462
    assert len({t['record']for t in near if t['gap'] and t['box']})==205
    assert len({t['gold']for t in near})==434
    assert len({t['gold']for t in near if t['kind']=='Baseline'})==81
    assert len(data['cells'])==340
    print({k:len(v) for k,v in data.items()})
    for v in data['gold']:del v['csv_line_sha256']
    put('.json',(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())

def second_pass():
    """Raw package, summary and distance checks independent of the column importer."""
    from xml.etree import ElementTree as et
    import kian,numpy as np
    with zipfile.ZipFile(cache/'jcu.zip')as src:
        member,=[p for p in src.namelist() if p.endswith('.xlsx') and p.startswith('Zimbabwegolddeposits/')]
        with zipfile.ZipFile(io.BytesIO(src.read(member)))as archive:
            strings=[t.text for t in et.fromstring(archive.read('xl/sharedStrings.xml')).iterfind('.//{*}t')]
            sheet=et.fromstring(archive.read('xl/worksheets/sheet1.xml'))
            cells={}
            for cell in sheet.iterfind('.//{*}c'):
                v=cell.findtext('{*}v')
                if v is not None:cells[cell.get('r')]=strings[int(v)]if cell.get('t')=='s'else v
    assert len(sheet.findall('.//{*}f'))==1306 and cells['A1']=='Long' and cells['D1']=='Lat'
    assert cells['G211']=='?' and not any(f'{c}654'in cells for c in 'ABCDEFGHIJ')
    points=read('gold')
    serial=Counter()
    for v in points:
        for c,key in zip('ABCDEFGH','a b c d e f kg grade'.split()):
            t=cells.get(c+v['row'],'')
            if t in ('?',''):assert v[key]==t
            elif Decimal(t)!=Decimal(v[key]):
                # Decimal strings can differ yet encode exactly the same binary64.
                assert c=='H' and float(t).hex()==float(v[key]).hex(),(v['key'],c,t)
                serial[c]+=1
        assert abs(float(cells['I'+v['row']])/100+float(v['lat']))<5.01e-9
        assert abs(float(cells['J'+v['row']])/100-float(v['lon']))<5.01e-9
    assert serial=={'H':90}
    print('Different decimal strings encoding identical binary64 grade values',dict(serial))
    # Wider than the production envelope. Compare all in this window, without
    # a degree box, using cached formula results instead of the printed DMS.
    refs=[(float(v['lon']),float(v['lat']),v['key'])for v in ref('Nile-names')if v['site']and v['code']=='ZW']
    refs.extend((r[0],r[1],r[7]) for r in kian.core()if 23<=r[0]<=37 and -27<=r[1]<=-12)
    X,Y,ids=zip(*refs);n=len(X)
    decisions={}
    for v in points:
        if not v['site']:continue
        x=float(cells['J'+v['row']])/100
        y=-float(cells['I'+v['row']])/100
        _,_,m=geod.inv(np.array(X),np.array(Y),np.full(n,x),np.full(n,y))
        for i in np.where(m<=1000)[0]:
            decisions[(v['key'],ids[i])]=m[i]
    audit=read('near')
    assert len(decisions)==len(audit)
    for t in audit:
        assert abs(float(t['m'])-decisions.pop((t['gold'],t['record'])))<.00501
    assert not decisions
    print('Verified OOXML, 1,306 formulas and',n,'comparators per displayed row')

def verify(data,rows,manifest,original):
    build(original,data['rows'])
    assert manifest['kwekwe_audits']=={p.name:sha(p.read_bytes())for p in root.glob('Vugg-Kwekwe*')if p.suffix in ('.json','.csv')}
    assert all(t['record']in rows for t in read('near')if t['kind']=='Baseline')
if __name__=='__main__':
    assert '--write'not in sys.argv or '--sources'in sys.argv
    build('--sources'in sys.argv)
    if '--second'in sys.argv:second_pass()

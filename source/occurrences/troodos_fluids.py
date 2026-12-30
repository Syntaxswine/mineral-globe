"""Replay Richter & Diamond Supplement 4. Compare explicit cells, not sample counts.
CC BY 4.0. Recomputed statistics and cross-checks are separate from workbook values.
"""
from pathlib import Path
import csv,hashlib,io,math,re,statistics,zipfile
from collections import Counter
from decimal import Decimal
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as col

D=Path('troodos84')
ARCHIVE='https://ars.els-cdn.com/content/image/1-s2.0-S0016703721006578-mmc4.zip'
def original(label):
    with open('../../Vugg-Oman-'+label+'.csv',encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def numeric(x):return isinstance(x,(int,float))
def check(x,y):assert math.isclose(x,y,abs_tol=2e-11,rel_tol=1e-10),(x,y)
def printed(x):
    if x is None:return ''
    if numeric(x):return format(x,'.15g')
    return str(x)

# End sheet rows are inclusive. First columns differ across workbooks.
GROUPS=[
('S','Spilite fluid',2,0,4,12,45,47,3),
('E','Epidosite fluid',3,0,3,12,40,42,3),
('V','Coexisting vapour',4,0,4,13,16,17,3),
('B','Magmatic brine',4,2,4,11,70,71,6)]
def classify(x):
    if x is None:return 'Blank'
    if numeric(x):return 'Numeric'
    if x.startswith('DEL'):return 'DEL flag'
    if x.startswith('<'):
        float(x[1:])
        return 'Below limit'
    return {'n.a.':'n.a.','--':'Dash'}[x]

def salt_replay(s,i,out):
    """Replay saved intermediate values. Do not recompute the ternary model."""
    a,b=int(i==3),int(i==4)
    def c(r,k):return s.cell(r+b,k+a)
    def v(r,k):return c(r,k).value
    check(v(27,15),v(25,15)+v(26,15))
    check(v(28,15),100-v(27,15))
    check(v(29,15),1000/v(28,15))
    for n in [15,16]:check(v(21,n),v(n+10,15)/v(20,n))
    gaps={}
    for n in [14,15,16,18,19,21,22,23]:
        add=sum(v(r,n)or 0 for r in range(9,20))
        gaps[n]=v(20,n)-add
        out.append(dict(file=i,sheet=s.title,cell=c(20,n).coordinate,first=c(9,n).coordinate,last=c(19,n).coordinate,
            total=v(20,n),visible_sum=add,difference=v(20,n)-add,agrees=int(abs(v(20,n)-add)<1e-9)))
    # Test relations between the residuals, without inferring omitted species
    # or substituting the visible sums for the authors' stored totals.
    assert {k for k,x in gaps.items() if abs(x)>1e-9}=={14,16,19,22,23}
    check(gaps[14]-gaps[16],v(18,14))  # nominal Br row
    check(gaps[16]*v(21,16),gaps[19])  # saved 1:2 factor
    check(gaps[22]+gaps[23],gaps[19])  # cation and chloride residuals
    check(v(24,15),v(20,15)/(v(20,15)+v(20,16)))
    check(v(13,27)/v(11,27),v(13,4))  # K/Na from the two final molalities
    for r in range(9,20):
        check(v(r,3),v(r,2)/v(r,7))
        check(v(r,4),v(r,3)*v(11,7))
        check(v(r,14),v(r,4)*v(r,11))
        check(v(r,23),(v(r,18)or 0)+(v(r,19)or 0)-(v(r,21)or 0)-(v(r,22)or 0))
        n=15 if v(r,15)else 16
        check(v(r,26),v(r,3) if r==18 else v(r,4)*v(21,n))
        check(v(r,27),v(r,26)*v(29,15))
    check(v(20,26),v(20,23)/v(20,7))
    check(v(20,27),v(20,26)*v(29,15))
    return {('Cl'if n==20 else v(n,1).strip()):[c(n,2),c(n,27),c(27,15),c(28,15)] for n in range(9,21)}

def chemistry(sheet,w,formula):
    analyses=[];raw=[];results=[];sums=[]
    previous=original('chemistry')
    for tag,group,i,index,first,lo,hi,central,lastcol in GROUPS:
        t=w[i].worksheets[index]
        f=formula[i].worksheets[index]
        fs=w[i].worksheets[-1]
        header=9 if tag=='B'else 10
        basis='µg/g · LVH_Mass' if tag=='B' else 'Mass ratio to Na'
        sub=''
        for n in range(lo,hi+1):
            name=t.cell(n,1).value
            if not t.cell(n,2).value:
                if str(name).startswith('LR17'):sub=name
                continue
            if n==lo and tag in 'SE':sub=t['A11'].value
            key=f'{tag}{n}'
            a=dict(key=key,file=i,sheet=t.title,row=n,group=group,subgroup=sub,analysis=name,
                time=str(t.cell(n,2).value),info=(t.cell(n,3).value or '')if first==4 else '',basis=basis)
            fields=[]
            for k in range(first,first+12):
                cell=t.cell(n,k)
                x=cell.value
                raw.append(dict(key=key,isotope=t.cell(header,k).value,cell=cell.coordinate,reading=printed(x),
                    status=classify(x),basis=basis))
                fields.append(printed(x))
            analyses.append(dict(**a,readings=fields))
        conv=salt_replay(w[i].worksheets[1],i,sums)if tag!='B'else {}
        for k in range(first,first+12):
            iso=t.cell(header,k).value
            element=iso.rstrip('0123456789')
            [paper]=[r for r in previous if r['group']==group and r['element']==element]
            ref=t.cell(central,k)
            formula_value=f[ref.coordinate].value
            cells=[t.cell(n,k)for n in range(lo,hi+1) if t.cell(n,2).value]
            nums=[c.value for c in cells if numeric(c.value)]
            method='Median'if str(formula_value).startswith('=MEDIAN') else 'Mean'
            flags=''
            if tag=='E'and element=='Fe':
                assert t['J45'].value=='LOD'and w[i].worksheets[1]['A15'].value=='LOD' and ref.value==0.0035
                assert [c.coordinate for c in cells if numeric(c.value)]==['J38']
                method='LOD · J45 and conversion A15'
                flags='Workbook limit. The article reports a separate 300 °C equilibrium calculation.'
            elif not nums:
                assert tag=='B'and element in ('Cl','Br')and all(c.value=='--' for c in cells)
                method='Group value only'
                flags='All 57 individual entries are dashes. Do not attribute this value to a single inclusion.'
            else:
                check(ref.value,(statistics.median if method=='Median'else statistics.mean)(nums))
            saved_sd=t.cell(central+1,k).value
            if len(nums)>1 and numeric(saved_sd):check(saved_sd,statistics.stdev(nums))
            row=next(r for r in range(3,16)if str(fs.cell(r,1).value).strip()==element)
            final=fs.cell(row,lastcol)
            origin=dest=conversion=total=water=''
            if conv:
                start,end,tds,h2o=conv[element]
                if element!='Cl':
                    check(start.value,ref.value)
                    origin=start.coordinate
                dest=end.coordinate
                check(end.value,final.value)
                conversion=w[i].worksheets[1].title
                total,water=tds.value,h2o.value
            label=paper['central']
            value=Decimal(label.split()[0].replace('eE','E'))
            same=Decimal(str(final.value)).quantize(value)==value
            if 'eE' in label:flags='Malformed exponent in earlier transcription. Test reads eE as E only.'
            if tag=='V'and element=='Na':flags='Unresolved sodium difference. Recheck the printed Table 5 against the saved transcription.'
            if element=='Cl' and tag!='B':flags='Converted from the saved chloride total, not the laser Cl ratio.'
            if element=='Br' and tag!='B':flags='Intermediate amount follows nominal moles directly. Other ions use a salt factor.'
            results.append(dict(group=group,key=tag+element,element=element,isotope=iso,file=i,sheet=t.title,
                start=cells[0].coordinate,end=cells[-1].coordinate,numeric=len(nums),n=len(cells),basis=basis,
                summary_cell=ref.coordinate,summary=ref.value,method=method,statistic=str(formula_value).lstrip('=') if str(formula_value).startswith('=')else '',
                conversion=conversion,ratio_cell=origin,output_cell=dest,total_salts=total,water=water,
                final_cell=final.coordinate,molal=final.value,sd=fs.cell(row,lastcol+1).value,
                article=label,match=int(same),note=flags,locator=paper['locator'],url=paper['source']))
    assert {q['key']for q in results if not q['match']}=={'VNa','EFe'}
    assert len(raw)==116*12 and len({a['key']for a in analyses})==116
    assert len(sums)==24 and sum(r['agrees']for r in sums)==9
    sheet('analyses',[{k:v for k,v in a.items()if k!='readings'}for a in analyses])
    for name,rows in [('laser',raw),('molal',results),('totals',sums)]:sheet(name,rows)
    print('Laser',len(analyses),Counter(r['status']for r in raw))
    return dict(analyses=analyses,results=results,totals=sums)

# A row group describes sheet layout, not a new fluid-inclusion assemblage.
# Match by sample or context only. A numeric match is not an inclusion crosswalk.
SEM=[(2,18),(8,19),(12,20),(18,21),(23,27),(28,0),(33,22),(37,23),(42,24),(48,32),
 (54,14),(58,16),(62,28),(67,0),(69,31),(74,11),(79,12),(83,13),(87,1),(92,2),(97,2),
 (102,9),(106,9),(113,4),(121,0),(129,0),(133,7),(142,0),(146,33),(150,34),(153,36),
 (158,37),(163,35)]
TRO=[(2,5),(5,5),(8,5),(12,5),(16,10),(18,25),(22,30),(25,29),(29,17)]
NOTES={
 'S28':'Quartz block below SG13-41. Sample field empty.',
 'S54':'Compare Table 4 rows 14 and 15. Phase and temperature selection unresolved.',
 'S67':'Sample field empty. Do not inherit a quartz or epidote label from another group.',
 'S92':'LVH and vapour rows together. Compare Table 4 rows 2 and 3. PS here, but the temperatures differ.',
 'S97':'Compare rows 2 and 3. The 263–273 °C liquid–vapour range fits here, with S rather than PS. Halite persists.',
 'S106':'Spilite follows the J block. K-5 and LA-ICP-MS occur in the host column, without individual run IDs.',
 'S129':'Location Jiltah. Sample field empty.',
 'S146':'Haduf. Compare by sample only. Temperatures differ from the earlier summary.',
 'S150':'Quartz overgrows earlier quartz. Compare by sample only. The 144–145 °C range occurs under a different sample in Table 4.',
 'S153':'Calcite. Compare Table 4 rows 34 and 36. Temperature and sample labels do not align together.',
 'S158':'Calcite, secondary. Compare Table 4 rows 36 and 37. Host and sample labels do not align together.',
 'S163':'Compare the similar Al Malah name in Table 4 row 35. The sample strings and measured range differ.',
 'T8':'Vapour and LVH together. Compare Table 4 rows 5 and 6.',
 'T16':'Sample field blank. Compare the spilite context only.',
 'T22':'LV occurs in J22 under FI number. K22 is blank. Retain the cell positions.',
 'T29':'The origin is a question mark here. Table 4 lists P.'}
def thermal(sheet,w):
    legacy=original('thermal')
    readings=[];groups=[]
    for prefix,spec,stop,s in [('S',SEM,166,w.worksheets[0]),('T',TRO,34,w.worksheets[1])]:
        n=17 if prefix=='S' else 19
        a=16 if prefix=='S'else 18
        if prefix=='S':
            assert [i for i in range(2,166)if s.cell(i,9).value==1]==[r for r,_ in spec]
            assert s['G167'].value=='no FI'and s['D167'].value=='SWOM-17-29'
        for (start,line),end in zip(spec,[r for r,_ in spec[1:]]+[stop],strict=True):
            block=prefix+str(start)
            vals=[]
            for r in range(start,end):
                if numeric(s.cell(r,a).value):vals.append(s.cell(r,a).value)
                row=dict(block=block,sheet=s.title,row=r)
                row.update({col(k):printed(s.cell(r,k).value)for k in range(1,n+1)})
                row.update({col(k):''for k in range(n+1,20)})
                readings.append(row)
            def field(k):return printed(s.cell(start,k).value)
            cand=legacy[line-1]if line else {}
            groups.append(dict(block=block,sheet=s.title,first=start,last=end-1,
                sample=field(4),host=field(5),label=field(6),n=len(vals),lo=min(vals,default=''),hi=max(vals,default=''),
                compare=line or '',table_sample=cand.get('sample',''),table_host=cand.get('host',''),table_Th=cand.get('Th_C',''),
                note=NOTES.get(block,'')))
    assert len(readings)==196 and len(groups)==42
    sheet('temperatures',readings)
    sheet('blocks',groups)
    print('Thermal',sum(t['n'] for t in groups),len(readings))
    return dict(thermal=readings,blocks=groups)
def replay(sheet):
    members=[];w={};formula={}
    with zipfile.ZipFile(D/'o1.zip')as z:
        for name in z.namelist():
            if name.endswith('/'):continue
            b=z.read(name)
            members.append(dict(member=name,size=len(b),sha256=hashlib.sha256(b).hexdigest(),url=ARCHIVE))
            if name.endswith('.xlsx'):
                i=int(name.split('File ')[1][0])
                w[i]=load_workbook(io.BytesIO(b),data_only=True)
                formula[i]=load_workbook(io.BytesIO(b),data_only=False)
    assert len(members)==5 and len(w)==4
    sheet('members',members)
    return dict(zip=ARCHIVE,**thermal(sheet,w[1]),**chemistry(sheet,w,formula))

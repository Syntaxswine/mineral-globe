"""Two Myanmar studies, retained as published. No interpolation of figures or model inputs."""
import csv,hashlib,json,re
from decimal import Decimal
from collections import defaultdict,Counter
from functools import lru_cache
from sw_asia import b,D,j,fp,url,tab,SWA
import kachin as k
NAMES='groups tanks sites features screen links assays sulfur isotopes thermal growth sources'.split()
M='maw.pdf'
P='myint.pdf'
@lru_cache(None)
def pages(file):
    import pypdfium2 as pdf
    with pdf.PdfDocument(str(D/file))as p:
        out=[]
        for pg in p:
            text=pg.get_textpage()
            out.append(' '.join(text.get_text_bounded().split()))
            text.close()
            pg.close()
        return out
def page(f,n):return pages(f)[n-1]
def cite(file,n,locator):
    return dict(locality='Mawchi'if file==M else'Mosakhee',site='IPP-MMR011'if file==M else'',
        locator=locator+' · PDF '+str(n),page=n,page_sha256=hashlib.sha256(page(file,n).encode()).hexdigest(),file=file,
        sha256=fp(file),url=url(file)+'#page='+str(n))
def assays():
    # Both halves of Table 1 have vertically merged vein labels. Levels restart within a vein.
    veins=[('8',4,4),('9',4,5),('10',2,4),('13',3,4),('13A',2,4),('13B',2,3),('14',1,4),
        ('15',2,4),('15B',2,2),('15C',1,2),('16',3,3),('16 A',3,3)]
    right=[('17',2,3),('17 B',2,2),('19',3,3),('19 A',3,3),('19 E',3,3),('20 AB',3,4),('20 B',2,2),
        ('21',2,2),('21 B',3,3),('22',3,3),('23 West',3,3),('23',3,3),('24',3,3),('25',4,4),('25 B West',3,3),
        ('25 B',3,3),('26',3,3),('26 A',2,2),('26 B East',2,2),('26 B',2,3),('26 C',3,4),('26 D',3,3)]
    halves=[[ (v,i,i==start)for v,start,end in a for i in range(start,end+1)]for a in (veins,right)]
    tokens=iter(page(M,64).split('Total% ')[-1].split(' Table 2')[0].split())
    for i in range(max(map(len,halves))):
        for side,a in zip('LR',halves):
            if i>=len(a):continue
            v,level,first=a[i]
            if first:assert all(next(tokens)==x for x in v.split())
            assert int(next(tokens))==level
            sn,wo,total=(next(tokens)for _ in range(3))
            assert Decimal(sn)+Decimal(wo)==Decimal(total)
            num=side+str(i+1)
            yield dict(id=num,vein=v,level=level,sn_pct=sn,wo3_pct=wo,total_pct=total,
                **cite(M,64,'Table 1 · '+num))
    assert next(tokens,None)is None
def sulfur():
    names={'py-I':'Pyrite I','py-II':'Pyrite II','apy':'Arsenopyrite','Cp type I':'Chalcopyrite I','Cp type II':'Chalcopyrite II',
        'sp':'Sphalerite','ga':'Galena','Pb-Bi':'Pb-Bi sulfides'}
    rx=r'(\w+) (py-II?|apy|Cp type II?|sp|ga|Pb-Bi) (-?[\d.]+) (Tur-cas|Main ore|Sulfide) stage'
    s=page(M,65).split('Stage ')[-1]
    rows=re.findall(rx,s)
    assert ' '.join(' '.join(r)+' stage'for r in rows)==s and len(rows)==45
    count=Counter()
    for sample,label,value,stage in rows:
        side='R' if label in ('sp','ga','Pb-Bi')else'L'
        count[side]+=1
        num=side+str(count[side])
        note={'py-II':'Table 2 spans 3.7 to 6.1. Section 6.3.1 gives 3.8 to 6.2.',
            'ga':'Seven table entries. Figure 10 labels six.'}.get(label,'')
        if label.startswith('Cp'):
            note='Disputed generation. Table 2 and discussion p. 32 (PDF) versus §6.3.1 and Fig. 10 (PDF 29, 61), which reverse I and II. No type-based fluid assignment.'
        method='Cu₂O combustion at 1075 °C'if label in ('py-I','Pb-Bi')else'In situ laser combustion'
        yield dict(id=num,sample=sample,printed=label,mineral=names[label],d34s_cdt_per_mil=value,stage=stage,
            method=method,methods_pdf='20–21',note=note,**cite(M,65,'Table 2 · '+num))
def isotopes():
    regex=(r'([\w/-]+) (cassiterite|quartz|wolframite|tourmaline|scheelite) ([\d.]+) ([\d.]+) '
           r'(\d{3}) ?([12]) *(-\d+)? *(massive band|massive|stockwork|vein) ([\w/]+) (tur-cas|main ore|sulfide)')
    n=0
    for p in (66,67):
        s=page(M,p)
        s=s.split(' Stage ')[1]if p==66 else s[3:].split(' 1 average')[0]
        for m in re.finditer(regex,s):
            n+=1
            sample,host,oxygen,water,t,flag,d,habit,rock,stage=m.groups()
            note=''
            medium='Mineral'if host=='tourmaline'else'Inclusion water'
            if not d:medium='Unreported'
            if d and host=='cassiterite':note='Table 3 and discussion (PDF 35) reach −98‰. Section 6.3.2 says −86 to −51‰.'
            if d and host=='wolframite':note='Table rock labels include lst and granite/lst. Text groups all five under granite or metasediment.'
            if d and host=='quartz':note='Mostly primary, bulk extraction. Text gives −85.3 and −78.4‰ without assigning sample IDs (PDF 30–31).'
            if sample=='07-4':note+=' Label 07-4 appears in two stages. Keep the rows separate.'
            if medium=='Mineral':note='Tourmaline hydrogen, separate heating protocol. Excluded from the water series.'
            yield dict(id='O'+str(n),sample=sample,mineral=host,d18o_mineral_smow=oxygen,calculated_water_d18o=water,temp_c=t,
                footnote=flag,basis='Average homogenization'if flag=='1'else'Assumed from paragenesis',
                dd_smow_per_mil=d or'',hydrogen=medium,habit=habit,rock=rock,stage=stage,methods_pdf='21–22',note=note.strip(),
                **cite(M,p,'Table 3 · data row '+str(n)))
    assert n==35
def thermal():
    for i,(host,stage,lo,hi,ice,smin,smax,p,anchor,note)in enumerate([
        ('Cassiterite','Tourmaline–cassiterite · massive',311,343,'−2.7 to −7.9',4.5,11,27,'311˚ to 343','Primary inclusions.'),
        ('Cassiterite','Main ore · vein',312,340,'−2.5 to −5.6',4.7,11.9,27,'312˚ and 340','Primary. Ice and salinity on PDF 28. Retained as printed.'),
        ('Scheelite','Main ore · quartz veins',261,313,'',6.8,15.7,28,'6.8 – 15.7','Ice endpoints unreported.'),
        ('Fluorite','Sulfide · dilute',174,185,'',2.5,5,28,'174˚ - 185','Lower salinity group.'),
        ('Fluorite','Sulfide · moderate',175,220,'',10,13,28,'175˚ - 220','Overlapping Th with the other group.'),
        ('Quartz','Main ore and sulfide · pooled',180,290,'',3.5,7.7,28,'180˚ to 290','Figures 8–9 split quartz. Prose gives one range.'),
        ('Quartz','Vein · 41 heated',231,300,'−1 to −5','',10,4,'231 to 300','Body minimum 231 °C, mode 280 °C. Abstract gives 215 °C. Upper salinity limit is strict. Separate prospect.')],1):
        f=M if i!=7 else P
        assert anchor in page(f,p)
        yield dict(id='F'+str(i),mineral=host,stage=stage,th_min_c=lo,th_max_c=hi,ice_c_as_printed=ice,
            min_wt_pct_nacl_eq=smin,max_wt_pct_nacl_eq=smax,upper_bound='exclusive'if i==7 else'range',
            method='Linkam THMS600 · ice melting and homogenization',methods_pdf=16 if f==M else 4,note=note,
            **cite(f,p,'§6.2 · PDF 27–28'if f==M else'Fluid Inclusion Studies · pp. 282–283'))
TEXTURES="""49|5a,d|Cassiterite|Wolframite|crosscut|cross cut by wolframite|Local replacement. Section 5 also records intergrowth.
49|5a|Cassiterite|Pyrite II|replacement|replaced and veined by pyrite-II|
23|5b|Molybdenite|Pyrite II|cleavage fill|penetrates the cleavage plane|See also the replacement caption on PDF 49.
49|5d|Wolframite|Pyrite II|replacement|wolframite replaced by pyrite-II|Local. Second-generation wolframite also overlaps pyrite II (PDF 24).
24|5e|Wolframite|Scheelite|replacement|secondary mineral replacing wolframite|Other scheelite also forms vein crystals.
49|5f|Pyrite I|Arsenopyrite|replacement|pyrite-I cubes replaced by arsenopyrite|
49|5f|Pyrite I|Pyrite II|replacement|arsenopyrite (ap) and pyrite-II|
24|§5.2|Arsenopyrite|Pyrite II|overlap or later|simultaneously with or somewhat later|No strict sequence here.
24|§5.2|Wolframite II|Pyrite II|overlap|contemporaneously appears with pyrite-II|
25|§5.2|Y-rich fluorite|Nb-Ta-REE minerals|before or during|either early or contemporaneous|Not assigned to either fluorite fluid population.
26|§5.3|Arsenopyrite|Sphalerite|succession|younger than arsenopyrite and pyrite|
49|6d|Pyrite II|Sphalerite|replacement|pyrite-II replaced by sphalerite|
26|6d|Sphalerite|Chalcopyrite|overlap|contemporaneous with chalcopyrite|Blebs interpreted as exsolution. No firm ordering.
26|6e|Arsenopyrite|Chalcopyrite|replacement|in arsenopyrite, pyrite|Chalcopyrite type differs between §5.3 and caption (PDF 49–50).
50|6f|Pyrite II|Chalcopyrite|replacement|replaced by type-I chalcopyrite|Use mineral only given the conflicting type labels.
26|6g|Sphalerite|Galena|replacement|marginal replacement along the borders|
26|6g|Chalcopyrite|Galena|replacement|borders of chalcopyrite and sphalerite|
26|§5.3|Galena|Cerussite|crosscut|veined by cerussite|
26|§5.3|Sphalerite|Cerussite|crosscut|veined by cerussite|
50|6h|Pyrite II|Pb-Bi sulfides|replacement|replaced by the Pb-Bi|
50|6h|Chalcopyrite|Pb-Bi sulfides|replacement|replaced by the Pb-Bi|
4|2c|Wolframite|Galena|replacement|margins of wolframite and stannite|
4|2c|Stannite|Galena|replacement|margins of wolframite and stannite|
4|2d|Stannite|Sphalerite|replacement|replaces the margin of stannite|
4|§Mineralogy|Wolframite|Sphalerite|replacement|margin of stannite and wolframite|
4|§Mineralogy|Stannite|Chalcopyrite|replacement|replaces stannite|
4|2e|Wolframite|Raspite|replacement|grain boundaries of wolframite|
4|§Mineralogy|Pyrite|Hematite|alteration|secondary product of pyrite|"""
def growth():
    for i,line in enumerate(TEXTURES.splitlines(),1):
        p,ref,a,z,relation,anchor,note=line.split('|')
        f=P if p=='4'else M
        assert anchor in page(f,int(p)),line
        yield dict(id='G'+str(i),mineral=a,other=z,relation=relation,
            order='Open'if 'overlap'in relation or 'during'in relation else'Sequence',note=note,
            **cite(f,int(p),ref if ref.startswith('§')else'Fig. '+ref))
MYANMAR={
    'MMR0098':('MMR011',13,'Mawchi, operator, Hpasawng and tungsten. The older point is approximate.'),
    'MMR0055':('MMR058',8,'Lead, GPS Joint Venture and full Kalaw, Taunggyi locality. Generic yearbook name. Do not extend to silver.'),
    'MMR0094':('MMR068',12,'Heinda tin, Myitta and Dawei. The printed table names Pongpipat as 65% partner. Note 1 on p. 13 marks inactivity. The earlier inventory assumed activity.'),
    'MMR0005':('MMR010',6,'Dawfu name, antimony and related operator. Reconcile Daw Ka Law Du with Loikaw first.'),
    'MMR0070':('MMR053',8,'Tagaung Taung operator and nickel. Mandalay versus Sagaing. Distinguish mine and smelter.'),
    'MMR0095':('MMR065',12,'Global South. Loikaw in Kayah versus Pekon in Shan. Generic name.')}
def links(d):
    data={r['uid']:r for r in d['sites']+tab('Baksan-sites')if r['uid'].startswith('MMR')or r in d['sites']}
    book=defaultdict(list)
    for v in tab('Yearbook'):book[v['facility']].append(v)
    for f in [*MYANMAR,*k.SW]:
        y=book[f]
        r=y[0]
        if f in MYANMAR:
            uid,p,note=MYANMAR[f]
            assert r['name'].lower()in page('my24.pdf',p).lower()
            source=url('my24.pdf')+'#page='+str(p)
        else:
            uid=k.SW[f][4:]
            source=r['source']
            note='Shared name, operator, division and commodity. Facility scale only.'
            lines=[x for x in d['features']if x['uid']==uid]
            assert any(all(x[t].casefold()==v[t].casefold()and v[t]for t in ('name','operator','division','commodity'))
                for v in y for x in lines),f
        z=data[uid]
        site=k.PLACE.get(f,'')
        if site:assert site==z['site']
        yield dict(facility=f,uid=uid,site=site,prior=z['site'],country=z['country'],decision='Linked'if site else'Review',
            name=r['name'],earlier=z['name'],operator=r['operator'],prior_operator=z['operator'],locality=r['place'],
            earlier_place=z['place'],status=r['status'],prior_status=z['status'],note=note,
            entries=' | '.join(v['entry']for v in y),earlier_ids=z['entries'],yearbook_sha256=r['sha256'],
            url=source,prior_url=z['url'])
def sources():
    for f in sorted({*k.FILES,SWA,'SWAsia_GIS.gdb.zip','SI_SWAsia_GIS_Data-Level_Metadata.zip','sw0.json','swdoi.json',
        'padm.json','article.html',M,P}):
        yield dict(file=f,bytes=len(b(f)),sha256=fp(f),retrieved_utc=b(f+'.time').decode(),url=url(f))
def datasets(d):
    return {key:[{f:str(v)for f,v in row.items()}for row in rows]for key,rows in dict(
        links=links(d),assays=assays(),sulfur=sulfur(),isotopes=isotopes(),thermal=thermal(),growth=growth(),sources=sources()).items()}
def public(d):
    drop={'file','page_sha256','sha256','yearbook_sha256','record','entry','numbers','yearbook','url'}
    out={key:[{k:v for k,v in row.items()if v and k not in drop-({'url'}if key not in ('groups','sites','features')else set())}
        for row in a]for key,a in d.items()if key not in ('sources','screen','tanks')}
    out['tanks']=[[r[k]for k in 'facility number lon lat confidence observed imagery township district pcode'.split()]
        for r in d['tanks']if r['facility']]
    return out
def build(table):
    base={k:tab('Kachin-'+k)for k in NAMES[:5]}
    more=datasets(base)
    for key,a in more.items():table('Vugg-Kachin-'+key+'.csv',a)
    return public({**base,**more})

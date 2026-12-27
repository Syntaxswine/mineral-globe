"""Companion finding aid to the map register. Keep each survey vintage distinct.
Run here with --write to generate. The default is a byte-for-byte check.
"""
from lxml.html import fromstring
import csv,io,re,sys
from collections import Counter,defaultdict
import paro as q

TOPICS={
 6556:('Talbulag 2. Check whether this is a separate block.','M39'),
 6558:('Baruun Dalan. Do not treat as Zuun Dalan.',''),
 6562:('Darkhan-Uul, Sharyn Gol. Additional exploration in 2010. Compare 7613.','M21'),
 6585:('Darkhan-Uul, Sharyn Gol. Extraction record for 2000–10. Licence not given in the title.','M21'),
 6586:('Tugrug Nuur. Check separate blocks.','M26'),
 6591:('Tevshiin Govi. Check against 7611.','M35'),
 6596:('Chandmani, Zeegt. Three licences in a single open pit study.','M5'),
 6612:('Nuurst Khotgor, Shanaga section.','M7'),
 6618:('Delger, Khuv Bulag. Lignite exploration in 2010–11. Compare 9426.','M97'),
 6620:('Tugrug Nuur. Check separate blocks.','M26'),
 6625:('Alag Togoo. No sample identity follows from the nearby map symbol.','M30'),
 6634:('Nuurst Khotgor open pit study.','M7'),
 9223:('Tumentsogt, Shar Khad area, Anas fluorspar. 2019 exploration of the continuation of body 3 and body 4.',''),
 9317:('Nuurst Khotgor. Check section and licence before joining.','M7'),
 9353:('North Alag Togoo. Directional qualifier matters.','M30'),
 9426:('Delger, Khuv Bulag. Follow-up lignite exploration in 2019–20. Compare 6618.','M97')}
def html(f):
    t=fromstring((q.D/f).read_text(encoding='utf8'))
    return [[q.collapse(c.text_content())for c in r.xpath('./td|./th')]for r in t.xpath('//tr')]
def make(f,year,i,k,n,s,record):
    topic,key=TOPICS.get(k,('', ''))
    terms={'нүүрс':'coal','жонш':'fluorspar','гянтболд':'tungsten','төмр':'iron','зэсийн':'copper','алтны':'gold',
        'шохойн':'lime','элс':'sand','хайрг':'gravel','боржин':'granite','шавар':'clay','шавр':'clay','мөнгөний':'silver'}
    place=re.match(r'^(.{1,40}?) аймгийн (.{1,48}?) сум(?:ын|дын)',s,re.I)
    toks=' | '.join(dict.fromkeys(re.findall(r'\d+[AАХX]',s)))
    return dict(year=year,row=i,fund=k,district_text=place[0]if place else '',keywords=' | '.join(dict.fromkeys(
        v for token,v in terms.items()if token in s.lower())),tokens=toks,other_funds='',review=topic,
        name_lead=key,file=f,pdf_page=n,record_sha256=q.sha(record.encode()),bytes=(q.D/f).stat().st_size,
        sha256=q.digest(f),accessed=(q.D/(f+'.time')).read_text().strip(),source=q.url(f)+(('#page='+str(n))if n else ''))
def entries():
    prior=html('prior.html')
    assert len(prior)==85 and prior[0][1]=='Тайлан №'
    for i,r in enumerate(prior[1:],1):
        assert r[:2]==[str(i),str(i+6552)]
        yield make('prior.html',2012,i,int(r[1]),'',r[2],q.pack(r))
    i=0
    for n in range(1,11):
        p=q.page('ngs.pdf',n)
        matches=list(re.finditer(r'(?<!\S)(\d{1,3}) (9\d{3}) ',p))
        for j,h in enumerate(matches):
            i+=1
            assert int(h[1])==i
            part=p[h.start():matches[j+1].start()if j+1<len(matches)else None]
            end=list(re.finditer(r'2020-\d\d-\d\d',part))[-1]
            value=part[:end.end()]
            yield make('ngs.pdf',2020,i,int(h[2]),n,value,value)
    assert i==129
def output():
    rows=list(entries())
    assert len(rows)==len({v['fund']for v in rows})==213
    archive=list(q.archive())
    allrows=rows+archive
    assert len({v['fund']for v in allrows})==324
    index=defaultdict(set)
    for r in allrows:
        for t in r['tokens'].split(' | '):
            if t:index[t].add(r['fund'])
    for r in rows:
        r['other_funds']=' | '.join(str(z)for z in sorted(set().union(*(index[t]for t in r['tokens'].split(' | ')))-{r['fund']}))
    assert {6618,9426}<=index['15266Х']and {6562,7613}<=index['1498А']
    # Environmental assessment approval is separate from mine operation.
    e={v[0]:v[2]for v in html('anas.html')if len(v)==3 and v[0]in ('4.','8.','9.')}
    assert e['4.']=='2026-08-05'and 'Анас'in e['8.']and 'Түмэнцогт'in e['9.']
    print('Anas EIA',q.url('anas.html'),q.digest('anas.html'),q.sha(q.pack(e).encode()))
    print(len(rows),'additional index rows',sum(bool(r['other_funds'])for r in rows),'with repeated tokens',
        Counter(v['year']for v in rows if 'coal'in v['keywords']))
    out=io.StringIO(newline='')
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return out.getvalue().encode('utf-8-sig')
if __name__=='__main__':
    dest=q.ROOT/'Vugg-Paro-index.csv'
    data=output()
    if sys.argv[1:]==['--write']:dest.write_bytes(data)
    assert dest.read_bytes()==data
    print('Verified',q.sha(data))

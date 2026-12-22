"""Recheck the published native-copper column before adding one bulk observation."""
import hashlib,re
from decimal import Decimal
from pathlib import Path
from pypdf import PdfReader

proceedings='https://www.igm.nsc.ru/images/Institute_science_events/2023_01_Ultramaf/Ultramafit-mafit-2023.pdf'
companion='https://journals.rcsi.science/1994-5655/article/download/296309/272911'
doi='https://doi.org/10.19110/1994-5655-2025-3-78-86'
key='Taymet-Cu'
place='Taymet · Gornaya Shoria'
source='literature/ultra23.pdf'
locator='Table 1 · native copper · pp. 190–191 (PDF 192–193)'
sample='700 kg specimen · volatile fraction · third fragment (p. 189)'
warning=('Crushed fragment. Timing and contamination unresolved. Relative signal groups include subtotals. '
         'No ionic concentrations. Compound count withheld (267 in text, 367 in Table 1).')
# Column order verified against both page images. Indices refer to parent rows on each page.
pages={
    192:[('Aliphatic hydrocarbons','6,3',0),('Alkanes','2,8',1),('Alkenes','3,5',1),
         ('Cyclic hydrocarbons','2,0',0),('Cycloalkanes and cycloalkenes','0,1',4),
         ('Arenes','1,6',4),('Polycyclic aromatic hydrocarbons','0,3',4)],
    193:[('Oxygenated hydrocarbons','40,68',0),('Alcohols and ethers/esters','16,50',1),
         ('Aldehydes','14,70',1),('Ketones','5,00',1),('Carboxylic acids','4,48',1),
         ('Heterocyclic compounds','0,92',0),('Dioxanes','0,02',6),('Furans','0,90',6),
         ('Nitrogen-bearing compounds','4,3',0),('Sulfur-bearing compounds','1,1',0),
         ('CO2','31,6',0),('H2O','13,1',0)]}

def audit():
    d=PdfReader(source)
    def page(n):return ' '.join(d.pages[n-1].extract_text().split())
    sha=hashlib.sha256(Path(source).read_bytes()).hexdigest()
    assert '267' in page(191) and '367' in page(193)
    assert 'флюидных включений в самородной меди' in page(192)
    total=Decimal(0)
    for n,cells in pages.items():
        text=page(n)
        block=text.split('Медь самородная')[1].split('Количество определенных')[0]
        assert re.findall(r'\b\d+,\d+\b',block)==[x for _,x,_ in cells]
        digest=hashlib.sha256(text.encode()).hexdigest()
        for j,(label,token,parent) in enumerate(cells,1):
            v=Decimal(token.replace(',','.'))
            if not parent:total+=v
            sub=[Decimal(x.replace(',','.')) for _,x,p in cells if p==j]
            if sub:assert sum(sub)==v
            group=cells[parent-1][0] if parent else ''
            role='component' if parent else 'subtotal' if sub else 'top level'
            yield [key,'native_copper',place,'Russia',sample,locator,n-2,n,j,label,role,group,token,str(v),'rel.%',
                   'bulk gas','crush GC-MS',warning,proceedings+'#page='+str(n),sha,digest]
    assert total==100

def collect(write):
    import international as m
    from followup import reading,record
    cells=list(audit())
    m.study(key,place,'Russia','Tomilenko et al. (2023) · Volatiles from a native copper nugget, Taymet · pp. 189–191',
            proceedings+'#page=191',locator+' · Figs. 1–2. Companion textures only, Lesnov et al. (2025) '+doi,
            [source],proceedings)
    m.study('Taymet-textures',place,'Russia','Lesnov et al. (2025) · Taymet native copper nugget',
            doi,'pp. 79–84 · Fig. 5 and conclusion 2. Separate mineralogy study.',['literature/tay22.pdf'],companion)
    row=record('native_copper',key,locator,sample,
        'Released volatiles · CO₂ 31.6 and H₂O 13.1 relative %. Eight top-level groups and eleven nested entries.',
        'Crush GC-MS',kind='bulk analysis',level='bulk sample',flag=warning,
        basis='Figures 1–2 attribute the gases to fluid inclusions in copper. Table 1 measures the bulk extract.')
    for c in cells:
        reading(row,c[9]+(' ('+c[10]+')' if c[10]!='top level' else ''),c[12],c[14],c[15],
                value=float(c[13]),detail=f'p. {c[6]} · column entry {c[8]} · '+(c[11] or c[10]))
    write('Vugg-copper-audit.csv','study host deposit country sample locator printed_page pdf_page column_entry analyte role part_of printed value unit type method caveat page_url file_sha256 page_text_sha256'.split(),cells)

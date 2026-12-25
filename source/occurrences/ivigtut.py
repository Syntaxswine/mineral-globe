"""Factual transcription of Köhler 2007, Chapter 5, Table 3. Preserve all cells.
The indexed text was readable. No publisher PDF hash is claimed for this table.
Pauly & Bailey 1999 is a separate publication with a locally checked PDF.
"""
from pathlib import Path
import subprocess,hashlib
from functools import lru_cache

pdf=Path('literature/greenland/iv99.pdf')
paper='https://tidsskrift.dk/meddrgroenland_geosci/article/download/140693/185078'
thesis='https://tobias-lib.ub.uni-tuebingen.de/xmlui/bitstream/handle/10900/49121/pdf/Dissertation_J_Koehler.pdf?isAllowed=y&sequence=1'
citation='Köhler, J. (2007) · Universität Tübingen · Volatile in alkalinen Systemen · ch. 5, Table 3'
fields='origin sample host salinity F Cl Br NO3 SO4 Cl_Br Na K Li Mg Sr Ba Ca charge_ratio'.split()
ions='F Cl Br NO3 SO4 Na K Li Mg Sr Ba Ca'.split()

# Source columns left to right. These are published group estimates, never a recipe.
matrix="""rocks surrounding the deposit|1454|quartz|17.4|5 052|105 000|427|6 123|108|246|69 000|39 453|775|500|201|344|15 620|0.7
rocks surrounding the deposit|Bre_1 Qz|quartz|18.76|522 663|113 207|1 308|1 184|1 202|87|74 393|2 435|90|16 550|24|9|149|6.6
rocks surrounding the deposit|Bre_1 Kry|cryolite|20.32|n.a.|122 621|1 284|3 600|3 332|95|80 562|28 280|1 967|933|x|x|432|0.8
rocks surrounding the deposit|1475_Qz|quartz|19.32|2 934|116 586|1 863|698|122|63|76 614|8 791|1 306|447|438|34|854|0.9
rocks surrounding the deposit|1475_Kry|cryolite|19.04|n.a.|114 897|438|1 713|2 453|262|75 487|3 612|1 271|790|x|x|588|0.9
rocks surrounding the deposit|1475_Sid|siderite|13.88|13 511|83 759|1 305|1 046|111|64|55 041|4 515|203|494|x|x|n.a.|1.2
Stage 1|K3|cryolite|17|n.a.|102 586|1 047|2 901|2 107|98|67 399|4 452|3 148|95|15|x|336|0.9
Stage 1|K1 24 h|cryolite|9.136|n.a.|55 131|651|2 332|429|85|36 221|5 385|1 692|34|x|x|152|0.8
Stage 1|K4|cryolite|11.17|n.a.|67 405|706|2 408|770|96|44 285|6 977|1 120|55|x|x|163|0.9
Stage 1|1478|cryolite|16.44|n.a.|99 207|1 762|2 000|551|56|65 179|5 945|1 521|38|x|x|125|0.9
Stage 1|1466|quartz|15.18|92 450|91 603|1 134|12 559|229|81|60 197|3 262|289|288|520|408|580|2.7
Stage 1|Siderit|siderite|15.27|69 981|92 147|981|3 711|x|94|60 553|2 868|196|1584|x|x|n.a.|2.2
Stage 2|IV 32|fluorite|3.374|n.a.|20 360|199|406|x|102|13 380|31 150|248|477|322|602|n.a.|0.4
Stage 2|IV 33|fluorite|15|n.a.|90 517|1 697|742|x|53|59 483|32 612|238|2 685|3 640|4 985|n.a.|0.7
Stage 2|IV 79|fluorite|15.08|n.a.|91 015|1 301|1 331|126|70|59 810|7 301|115|196|513|364|n.a.|0.9
Stage 2|IV 80|fluorite|8.598|n.a.|51 884|470|651|30|110|34 096|3 704|864|620|3 145|2 717|n.a.|0.8
Stage 2|IV 100|fluorite|12.36|n.a.|74 586|858|605|<14|87|49 014|10 737|202|905|22 295|10 384|n.a.|0.7"""
def groups():
    result=[]
    for j,line in enumerate(matrix.splitlines(),1):
        d=dict(zip(fields,line.split('|'),strict=True))
        d.update(row=j,source=thesis,locator='ch. 5 • Table 3 • data row '+str(j),
                 method='Crush leach • ion chromatography • ppm calculated using salinity (§5.3.2)',
                 status='Indexed table text. Verify PDF visually. No sample-to-growth join.',
                 fingerprint=hashlib.sha256(line.encode()).hexdigest())
        result.append(d)
    assert len(result)==17
    return result

def flag(d):
    notes=['Mixed inclusions. Concentrations scaled using average salinity. No individual or independent broth values.']
    if d['row']==2:notes.append('F above the prose range. Check the printed cell and charge balance.')
    if d['row'] in (11,12):notes.append('Anion excess. Check host contributions and missing cations.')
    if d['host']=='fluorite':notes.append('F and Ca unavailable. IV 32 charge ratio falls below the stated range.' if d['row']==13 else 'F and Ca unavailable.')
    return ' '.join(notes)
@lru_cache(None)
def pages():
    t=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(pdf),'-'],stderr=subprocess.DEVNULL).decode()
    return {i:' '.join(p.split()) for i,p in enumerate(t.split('\f'),1)}
def collect():
    import international as m
    from followup import record,reading
    m.study('Ivigtut99','Ivigtut','Greenland','Pauly & Bailey (1999) · Meddelelser om Grønland Geoscience 37',
        paper+'#page=9','p. 8 deposit area. pp. 4 and 30 paragenesis. pp. 46–47 earlier fluid evidence.',[pdf.as_posix()],paper)
    m.study('Kohler07','Ivigtut','Greenland',citation,thesis,
        'Table 3, count from first data row. Local checksum covers the transcription script only. Original PDF file unavailable.',
        ['ivigtut.py'],thesis)
    for d in groups():
        if d['host']=='cryolite':continue  # No simulator host. Fully retained in the dedicated table.
        row=record(d['host'],'Kohler07',d['locator'],d['sample'],d['origin']+' • charge ratio '+d['charge_ratio'],
            'Crush leach • ion chromatography',level='summary',kind='bulk analysis',salt_text=d['salinity'],
            flag=flag(d),basis='Table 3 and §5.3.2. Mixed populations including secondary inclusions. Check indexed text against original.')
        for ion in ions:
            value=d[ion]
            qualifier={'x':'below detection','n.a.':'host interference'}.get(value,'salinity factor' if ion in ('Na','Cl') else 'salinity-scaled')
            reading(row,ion,value,'ppm','bulk ions',qual=qualifier,detail='Table 3 • column '+str(fields.index(ion)+1))

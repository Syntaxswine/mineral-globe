"""Official notices, licence areas and one surveyed quarry property.

Transcriptions are fixed to the seven public PDF fingerprints below. Place and
company names are short index labels. No owner names, land titles or personal
applicant names are needed. See also check_island_licences.py.
"""
from collections import defaultdict
from pathlib import Path
import hashlib
import shapely as sh
from pyproj import Transformer
from pyproj.transformer import TransformerGroup
from inventory_inputs import INPUTS

SHA={
    'tt23':'7da84a0dc4e405ea032a89cae6a8fd5f1a04384272cab4365b761a90af8396a6',
    'tt25':'f8c448a5e23e3a0e53fd7999f323da4338c650f0f21fbf87659073da9c4cd6a5',
    'tl22':'5e6b9994485006bfe7b2db869c56198c4706513a9a4cfc62ef9995008ebc70aa',
    'mu':'54bcb1b352ec378ea3678f18dd9d59f4ad53562f9ec36bc769ab6edd90183813',
    'tteiti':'8edec3b202e1c99a6eb813e33ba996e9f292d45d4f0f2fc30619fece9976475c',
    'ttmyb':'f711997f5ed94c29101f852cece3a52d0e3cb3ab828d6b47ebaf347f1bcac97b',
    'mumyb':'17f9f7285a31d7863d8937e32bcc802e33cfa7ba0cbf22d68aa176189ed6faf9',
}

def file(key):
    return 'icl-'+key+'.pdf'

def url(key,page):
    return INPUTS[file(key)]+'#page='+str(page)

def source(key,page):
    return dict(file=file(key),sha256=SHA[key],page=page,url=url(key,page))

# Mining tables ONLY. Row (500 offset for 2025), north, east, operator, area, target.
TT="""1|1240300|754200|Warner Construction and Sanitation|Mt St George–Castara Road, Greenhill, Tobago|Andesite
2|1238840|755737|Studley Park Enterprise|Windward Road, Studley Park, Tobago|Andesite
3|1238840|755737|Lake Asphalt of Trinidad and Tobago (1978)|Brighton, La Brea|Andesite
4|1182542.73|688076.33|Reshco Transport|4 Mile, Blanchisseuse Road, Arima|Blue limestone
5|1182322|687252|Sammy’s Minerals|Blanchisseuse Road, Arima|Blue limestone
6|1182600|689000|GEP General Construction|6 Mile, Heights of Guanapo Road, Arima|Blue limestone
7|1183054|688700|Caterpilla Quarry Supplies Construction|Heights of Guanapo, Arima|Blue limestone
8|1183054|688700|Caterpilla Quarry Supplies Construction|Verdant Vale, Blanchisseuse, Arima|Blue limestone
9|1183098|685271|National Quarries Company|Verdant Vale, Blanchisseuse, Arima|Blue limestone
10|1182790|690268|Hermitage Limestone|Tumbason Road, Arima|Blue limestone
11|1182840|700706|St. Albans Sand and Gravel Company|Cumaca Road, Cumaca|Blue limestone
12|1180429|700350|Cumaca Blue Limestone Products|Cumaca Main Road, Valencia|Blue limestone
13|1184226|675585|Caribbean Quarries|Acono Road, Maracas Valley, St Joseph|Blue limestone
14|1183492|675861|Coosal’s Construction Company|Eligon Road off Acono Road, Maracas, St Joseph|Blue limestone
15|1183492|675861|Blue Diamonds Quarries|St Rosalia on La Cavrita Estate, Maracas, St Joseph|Blue limestone
16|1186000|668200|San Antonio Quarry|Gasparillo Road, Santa Cruz|Blue limestone
17|1185366|666234|Stoneworks Quarry|Cutucupano Road, Upper Santa Cruz, San Juan|Blue limestone
18|1146100|670000|Junior Sammy Contractors|Cedar Hill Road, Sum Sum Hill, Claxton Bay|Sand
19|1127500|649400|Stollmeyer|Guapo, Point Fortin|Oil sand
20|1117095|637790|Lucky Lode Quarry|Los Irois Forest, Chatham|Porcellanite
21|1155776|682631||Durham Mills Road, Caparo|Sand
22|1168615|696468|Tierra Mining & Company|Caratal Road, Cumuto|Sand
23|1152007|682927|Mitchell’s Mining and Quarrying Operations|Hercules Trace, Ravine Sable|Sand
24|1168419|696355|Dilsan Mining Contracting Company|Left Bank Road, Cumuto|Sand
25|1159012|681210|S&P Phakira Company|Rostant Road, Todds Road, Chaguanas|Sand
26|1155730|682634|John Dick Sawmill & Transport|Durham Mills Road, Caparo|Sand
27|1155700|682580|Maxaprofit Investment Company|Durham Mills Road off Caparo Brasso Road, Caparo|Sand
28|1178090|709321|Carib Glass Works|Toco Main Road, Matura|Sand
29|1177400|709600|Bestcrete Aggregates|Melajo Forest Reserve, Matura|Sand and gravel
30|1177400|708100||Andrew Trace, Toco-Valencia Junction, Melajo Forest Reserve|Sand and gravel
31|1178720|705341|St. Albans Sand and Gravel Co.|Block 1, Matura|Sand and gravel
32|1177541|704113|Premix Concrete|Tapana Road, Valencia|Sand and gravel
33|1177425|704163|Readymix WI|Tapana, Valencia|Sand and gravel
34|1177043|701767|Chang’s Construction and Maintenance Co.|Tattoo Trace, Valencia|Sand and gravel
35|1175900|706000|Readymix WI|Block 3, Tapana Road, Valencia|Sand and gravel
36|1171262|689811|Harry Persad and Sons|Block 6, Tapana Road, Valencia|Sand and gravel
37|1176840|705310|Coosals Construction Company|Block 8, Tapana Road, Valencia|Sand and gravel
38|1176500|705400|Coosal’s Construction Company|Block C, Tapana Road, Valencia|Sand and gravel
39|1179415|704276|Readymix W.I.|Bridle Road, Valencia|Sand and gravel
40|1175563|699435||William Trace, Valencia|Sand and gravel
41|1175090|703696|National Quarries Company|Turure Road, Sangre Grande|Sand and gravel
42|1173275|709261|Saiscon|Ravine Sable Trace, Vega de Oropouche|Sand and gravel
43|1174803|711800|Mineral Mines of Trinidad and Tobago|Vega de Oropouche, Sangre Grande|Sand and gravel
44|1171098|689697|San Carlos Mining|San Carlos Estate, Guanapo, Arima|Sand and gravel
45|1171400|691400||PTSC Road Reserve off Carlos St, Manuel Congo, Arima|Sand and gravel
46|1171417|692022|Carminco|San Carlos Street, Guanapo, Arima|Sand and gravel
47|1171460|690362|N. Luckey Marketing|San Carlos Street, Manuel Congo|Sand and gravel
48|1171150|690950|Kayman Agricultural Construction and Trading Company|Manuel Congo Road, Tumpuna Road, Arima|Sand and gravel
49|1147047|681998|Batchasingh Quarry|Guaracara Tabaquite Road, Tabaquite|Yellow limestone
50|1146700|681000|RRJ|Guaracara Tabaquite Road, Tabaquite|Yellow limestone
51|1147229|682168|Santa Rita Quarry|Guaracara Tabaquite Road, Tabaquite|Yellow limestone
52|1146648|680636||Quarry Road, Guaracara|Yellow limestone
53|1145166|678542|Trinidad Cement|Mayo Village, Mayo|Yellow limestone
54|1160799|710546|National Quarries Company|Plum Mitan Road, Plum Mitan, Sangre Grande|Yellow limestone
501|1183628|700822|Apex Limestone|10 km, Cumaca Road, Valencia|Blue limestone
502|1181359|667912|Seereeram Brothers|Cangrejal Road, Santa Cruz|Blue limestone
503|1177638|684061|SRI Holdings|Arima Old Road, d’Abadie|Blue limestone and other common minerals
504|1175090|703696|National Quarries Company|Turure Road, Sangre Grande|Sand and gravel
505|1183098|685271|National Quarries Company|Verdant Vale, Blanchisseuse|Blue limestone"""

# Annex O, inferred UTM zone, company, area, municipality, ordered east/north pairs.
TL="""217a|51|China Wu Yi|Nauner · Ulmera, Bazartete|Liquica|767602.53 9051411.37,767601.87 9051411.37,767476.67 9051340.05,767493.67 9051438.37
217b|52|CBMI Construction & Chongqing Road Engineering|Waimui · Tequinomata, Laga|Baucau|233872.956 9061673.419,233929.4808 9061713.366,234119.7304 9061504.345,234271.1828 9061475.431,234250.017 9061416.593,234069.4799 9061458.779
218|52|CRIG-COVEC|Uatu-Wa · Sical, Baucau|Baucau|219857 9051621,219818 9051641,219876 9051815,219950 9051940,220041 9051978,220054 9051903,219996 9051898,219996 9051852,219864 9051714,219885 9051700
219|52|CRIG-COVEC|Waibere · Loihuno, Osso|Viqueque|211278 9024316,211278 9024368,211367 9024320,211425 9024197,211437 9024250,211430 9024197,211342 9024032,211298 9023972,211292 9023986,211364 9024134,211362 9024222,211319 9024314
220a|52|CRIG-COVEC|Caninuc · Bahalarauain|Viqueque|202514 9015641,202661 9015859,202743 9015787,202596 9015588
220b|51|Timor General Development Group|Mota Qiik · Hera, Cristo Rei|Dili|794364 9052223,794422 9052243,794506 9052083,794449 9052049
221|51|Montana Diak|Akanunu · Hera, Cristo Rei|Dili|791290.3 9052687,791509.8 9052687,791510.9 9052570,791531.7 9052569,791531.7 9052569,791549.2 9052505,791549.3 9052416,791607.5 9052414,791607.5 9052349,791884 9052349,791884 9052179,791981.1 9052179,791979.7 9051903,791280.3 9051890,791280.1 9052057,791185.9 9052056,791185.8 9052150,791162 9052150,791162.5 9052313,791183.9 9052314,791183.9 9052410,791237 9052410,791237.1 9052484,791288 9052484"""

# Reported areas in hectares. EITI labels refer to its own entries only.
EITI={
    2:(86,20,'10.1174'),9:(85,20,'47.6002'),10:(87,21,'25.1841'),
    11:(86,20,'12.1408'),14:(86,21,'78.8345'),16:(87,21,'4.8563'),
    19:(87,21,'16.1878'),26:(84,19,'2.8329'),28:(84,20,'20.6394'),
    31:(86,20,'53.4197'),33:(84,19,'194.2533'),36:(85,20,'36.0178'),
    38:(85,20,'59.4901'),39:(84,19,'40.8741'),41:(85,20,'825.5767'),
    42:(84,19,'6.0704'),50:(87,21,'4.0469'),51:(84,19,'4.4516'),
    53:(84,19,'103'),502:(87,21,'4.0469')
}
HOLD={
    2:'Outside the strict map interior. Identical position to 3, whose locality is on another island.',
    3:'Brighton, La Brea is on Trinidad. The pair repeats the Tobago coordinates of 2, including the unusual andesite listing.',
    7:'Same coordinates as 8, but a different address, tenure and acreage. Which parcel the point marks is unresolved.',
    8:'Same coordinates as 7. The 16.7944 ha entry cannot be relocated from a similar area in another register.',
    15:'Same coordinates as 14. Processing 13 on p. 1015 instead repeats the Vega de Oropouche pair of mining 42. Neither uniquely locates Blue Diamonds.',
    36:'Over 14 km from the other numbered Tapana Road blocks. Processing 24 on p. 1015 puts this company near Manuel Congo. Retain as a possible address mix-up.'
}
# Application references repeated in the later gazette. No inference of continuous tenure.
REPEAT={504:41,505:9}
LINK={10:'TTO0036',12:'TTO0033',14:'TTO0040',502:'TTO0041'}
PLACEMENTS={v:f'TTM-{k}' for k,v in LINK.items()}

def trinidad(land):
    choices=TransformerGroup(2067,4326,always_xy=True,allow_ballpark=False)
    t,=[v for v in choices.transformers if 'Naparima 1955 to WGS 84 (2)' in v.description]
    for row in TT.splitlines():
        key,n,e,operator,area,mineral=row.split('|')
        k=int(key)
        recent=k>500
        number=k%500
        page=(38 if number==1 else 39) if recent else (45 if k<=21 else 46 if k<=51 else 47)
        f='tt25' if recent else 'tt23'
        ref='27 Nov 2025 · 1520' if recent else '16 May 2023 · 680'
        lon,lat=map(lambda x:round(x,6),t.transform(float(e),float(n)))
        interior=land.contains(sh.Point(lon,lat))
        assert interior==(k not in (2,3))
        site='' if k in HOLD else 'TTM-'+str(REPEAT.get(k,k))
        reason=HOLD.get(k,'')
        if k in REPEAT:
            reason='Same company, place, blue limestone and point. Area changes from 47.5986 to 43.301 ha.' if k==505 else 'Same company, road, material and point. Area changes from 200.0000 to 825.573 ha.'
        if k==14:
            reason='Mining 15 shares this position. Processing 12 on p. 1015 repeats the pair for Coosal’s on Acono Road. Use as an operator locality only.'
        if k==10:
            reason='The gazette lists 5.8902 ha. The EITI account has a different area. No parcel equivalence.'
        if k==502:
            reason='The mining notice gives 4.0468 ha. Processing 3 gives the same point with 7.3218 ha. Use only the mining row.'
        ev=evurl=''
        if k in EITI:
            p,tab,ha=EITI[k]
            status='Inactive' if k in (26,42) else 'Operational'
            ev=f'TTEITI 2023–24 · Table 5-{tab}, p. {p} · {status} · {ha} ha'
            evurl=url('tteiti',p)
        yield dict(site=site,notice=ref,item=number,operator=operator,place=area,material=mineral,
            east_m=e,north_m=n,crs='Naparima 1955 · UTM 20N inferred · EPSG:2067',trial_lon=lon,trial_lat=lat,
            interior=interior,decision='held' if k in HOLD else 'repeat' if k in REPEAT else 'application',
            note=reason,facility=LINK.get(k,''),comparison=ev,comparison_url=evurl,**source(f,page))

def timor(land):
    groups=['01','02 or 03','04–07','04–07','04–07','08 or 09','10']
    for i,row in enumerate(TL.splitlines(),1):
        panel,zone,company,area,municipality,values=row.split('|')
        page=int(panel[:3])
        pairs=[v.split() for v in values.split(',')]
        ring=[tuple(map(float,p)) for p in pairs]
        poly=sh.Polygon(ring)
        assert poly.is_valid and poly.area>0
        epsg=32700+int(zone)
        tr=Transformer.from_crs(epsg,4326,always_xy=True)
        geo=sh.transform(poly,tr.transform,interleaved=False)
        assert geo.is_valid and land.contains(geo)
        pt=poly.representative_point()
        lon,lat=[round(v,6) for v in tr.transform(pt.x,pt.y)]
        assert geo.contains(sh.Point(lon,lat))
        # A neighbouring zone must fail the land test.
        alt=Transformer.from_crs(32752 if zone=='51' else 32751,4326,always_xy=True)
        assert not land.intersects(sh.transform(poly,alt.transform,interleaved=False))
        label='Mountain quarry' if i==1 else 'Mining licence area'
        note='Holder match only. Annex O prints no licence number.'
        if i==7:note+=' Vertices 4 and 5 repeat. Both are retained.'
        if i==1:note+=' The report labels this a mountain quarry.'
        if i==2:note+=' Company spelling differs between Table 26 and Annex O.'
        yield dict(site='TLM-'+str(i),panel=panel,company=company,place=area,municipality=municipality,
            description=label,possible_2022_numbers=groups[i-1],awards_url=url('tl22',83),epsg_inferred=epsg,
            vertices=len(pairs),east_north=values,area_m2=round(poly.area,3),point_e=round(pt.x,4),point_n=round(pt.y,4),
            longitude=lon,latitude=lat,note=note,**source('tl22',page))

def gamma(land):
    e,n=568337,7763928
    tr=Transformer.from_crs(32740,4326,always_xy=True)
    lon,lat=[round(v,6) for v in tr.transform(e,n)]
    assert land.contains(sh.Point(lon,lat))
    return dict(site='MUS-1',operator='Gamma Materials',place='St Julien d’Hotman',candidate='MUS0015',
        locator='Sky Survey System · ref. 595 · 29 Nov 2018 · approximate site centroid',
        east_m=e,north_m=n,epsg_inferred=32740,longitude=lon,latitude=lat,
        note='The surveyed property also contains processing works. Neighbourhood map 8 identifies the GML quarry. Number 4 belongs to UBP. No separate quarry-face coordinate.',
        context=url('mu',28),layout=url('mu',35),**source('mu',26))

def reviews():
    # All 14 legacy IDs in the three yearbook-only gaps at 07bf287.
    for k in (12,13,14,15,16,17,19,20):
        fid=f'MUS{k:04}'
        note={
            15:'The 2018 plan is a candidate member of this group. The yearbook groups quarries and also lists a plant in St Julien. No unique parcel link.',
            19:'The USGS facilities table itself pairs Bramsthan in the name with Laventure in the location. Keep both until a survey resolves the conflict.',
            13:'Two companies list Fond du Sac. A shared district is insufficient to locate either group.',
            20:'Two companies list Fond du Sac. A shared district is insufficient to locate either group.',
        }.get(k,'USGS confirms a quarry group. No independently verified extraction position for this operator and locality.')
        yield dict(facility=fid,site='',candidate='MUS-1' if k==15 else '',note=note,**source('mumyb',5))
    yield dict(facility='TTO0026',site='',candidate='',
        note='The USGS table describes a Point Lisas nitrogen complex. The inventory class alone does not establish extraction.',**source('ttmyb',5))
    for fid,site in PLACEMENTS.items():
        yield dict(facility=fid,site=site,candidate='',
            note='Company, road, locality and blue limestone agree with a mining application. This is an application reference, with no evidence of the precise face or of a permit grant from that notice.',**source('ttmyb',5))
    yield dict(facility='TLS0002',site='',candidate='',
        note='USGS describes unnamed river workings across three districts. No operator or licence key connects them to the seven 2022 areas. The national sand and gravel totals on p. 85 cannot identify them.',**source('tl22',83))

def register(put,table):
    import nea
    for k,h in SHA.items():
        assert hashlib.sha256(Path(file(k)).read_bytes()).hexdigest()==h,k
    land=nea.countries()
    tt=list(trinidad(land['TT']))
    tl=list(timor(land['TL']))
    mu=gamma(land['MU'])
    table('Vugg-Trinidad-notices.csv',tt)
    table('Vugg-Timor-areas.csv',tl)
    table('Vugg-St-Julien.csv',[mu])
    table('Vugg-Island-review.csv',list(reviews()))
    history=defaultdict(list)
    for r in tt:
        if r['site']:history[r['site']].append(r)
    for site,events in history.items():
        r=events[0]
        name=(r['operator']+' · ' if r['operator'] else '')+r['place']
        put(site,'TTM',r['trial_lon'],r['trial_lat'],'Trinidad and Tobago',r['place'],name,
            'Mining application · '+('2023 and 2025' if len(events)>1 else '2025' if r['page']<40 else '2023'),
            r['material'],'','',r['url'],r['material'],tt=r,notices=events[1:],
            file=r['file'],sourceRow=r['item'],position='Application reference · no proof of extraction',
            locator=f"Gazette · {r['notice']} · mining item {r['item']} · PDF p. {r['page']}")
    for r in tl:
        put(r['site'],'TLM',r['longitude'],r['latitude'],'Timor-Leste',r['municipality'],
            r['place']+' · '+r['company'],'2022 licence area · output unknown','','','',r['url'],'',
            tl=r,file=r['file'],sourceRow=r['page'],position='Inside reported area · inferred grid',
            locator='TL-EITI 2022 · Annex O · '+r['panel'])
    put(mu['site'],'MUS',mu['longitude'],mu['latitude'],'Mauritius','Flacq',
        mu['operator']+' · '+mu['place'],'Surveyed property · quarry and plant','Rock','','',
        mu['url'],'GML rock quarry',mu=mu,file=mu['file'],sourceRow=26,
        position='Property centroid · inferred grid',locator=mu['locator']+' · PDF p. 26')

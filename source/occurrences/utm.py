"""Compare the Aragón transcriptions with BDMIN. No automatically selected datum operations."""
import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

import pyproj
from inventory_inputs import INPUTS

# Report map page with UTM / International ellipsoid imprint.
MAPS = {'lleida':153, 'tortosa':276, 'huesca':173}

def reconcile(results):
    with open('stations.csv',encoding='utf8',newline='') as fp:
        stations = list(csv.DictReader(fp))
    assert len(stations)==len({s['site_id'] for s in stations})==len({(s['report'],s['station']) for s in stations})==49
    receipts = {}
    with TemporaryDirectory(dir='.') as tmp, zipfile.ZipFile('penr2009.zip') as arc:
        grid = Path(tmp,'PENR2009.gsb').absolute()
        grid.write_bytes(arc.read('PENR2009.gsb'))
        def project(zone):
            return pyproj.Transformer.from_pipeline(
                f'+proj=pipeline +step +inv +proj=utm +zone={zone} +ellps=intl '
                f'+step +proj=hgridshift +grids=./{grid.relative_to(Path.cwd()).as_posix()} +step +proj=unitconvert +xy_in=rad +xy_out=deg')
        west, east = project(30), project(31)
        modern = pyproj.Transformer.from_crs(4258,25830,always_xy=True)
        geod = pyproj.Geod(ellps='GRS80')
        inverse = pyproj.enums.TransformDirection.INVERSE
        for s in stations:
            site = s['site_id']
            x,y = results[site][6:8]
            # Match the metre values independently transcribed from the scans.
            printed = int(s['easting']),int(s['northing'])
            calc = west.transform(x,y,direction=inverse,errcheck=True)
            inferred = tuple(round(v) for v in calc)
            residual = math.dist(calc,inferred)
            assert residual<0.1 and all(v%5==0 for v in inferred)
            wrong_datum = math.dist(modern.transform(x,y),inferred)
            assert wrong_datum>230
            same = printed==inferred
            lon,lat = east.transform(*printed,errcheck=True)
            # A six-degree rotation does not account for spatially varying datum shifts.
            dx = geod.inv(x+6,y,lon,lat)[2]
            doc = s['report']
            url = INPUTS[doc+'.pdf']
            receipts[site] = dict(s, map_page=MAPS[doc], report_url=url+'#page='+s['page'],
                inferred_crs='ED50 / UTM 31N (EPSG:23031)', inverse_crs='ED50 / UTM 30N (EPSG:23030)',
                reconstructed_e=inferred[0],reconstructed_n=inferred[1],
                inverse_residual_m=round(residual,5),etrs89_control_m=round(wrong_datum,3),
                e_delta_m=printed[0]-inferred[0],n_delta_m=printed[1]-inferred[1],
                printed_lon=round(lon,8),printed_lat=round(lat,8),distance_from_plus6_m=round(dx,3),
                pair_match='yes' if same else 'no')
        del west, east
    assert {k for k,v in receipts.items() if v['pair_match']=='no'}=={'ES-0414004','ES-0495006'}
    return receipts

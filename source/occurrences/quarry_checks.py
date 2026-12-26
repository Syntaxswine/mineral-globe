"""Archive identifiers and survey tests for the three new field studies."""
from pathlib import Path
import hashlib
import re

import numpy as np
from pyproj import Transformer
from inventory_inputs import INPUTS
from check_fagaalu import similarity, check as station_fit

ROOT = Path('fagaalu')
URL = 'https://dissertatsia.ru/uploads/ready-work-files/674884eb22009_dis00408.pdf'
# Indexed text from Chechel 2020. Major values in sample rows and trace values
# in element rows. Keep the transposition explicit, including punctuation.
MAJOR = """БК-15-1 6.70 235 65,3 341,0 1,38 11,2 135,3 5,19 15,5 1,3 8,89 0,065 564,9
БК-88-144 6,70 – 17,7 8,20 0,62 1,51 10,4 1,40 0,20 1,10 9,80 – 40,4
БК-15-3 6,02 279 14 384,8 1,95 5,74 124,2 6,59 18,5 2,79 12 0,068 552,8
БК-15-7 2,97 466 0 1562 4,15 151,1 339,3 250,1 36,7 4,39 34,2 0,065 2348
БК-15-8 2,59 526 0 671,6 4,6 50 167,9 89,9 10,3 0,89 28,7 0,075 995,2
БК-02-12 6,04 – 13,7 12,0 2,51 2,39 9,50 0,59 0,75 0,44 3,50 0,063 41,8
БК-83-38 6,77 – 33,9 9,50 1,50 0,15 12,8 2,40 4,30 0,80 – – 65,3
БК-88-106 6,56 – 11,0 6,40 0,40 1,07 7,30 0,80 0,40 0,60 6,70 0,034 28,0
БК-88-118 6,60 – 14,6 13,4 0,45 0,15 7,90 1,20 0,40 0,70 11,3 – 38,60"""
TRACE = """Al 2920 100,0 10963 113024 36076 5100 – 100,0 –
Sr 2231 5,00 1513 2961 426,2 50,0 – 5,00 10,0
Li 136,1 – 135,2 468,1 207,1 – – – –
Fe 82,0 115,0 50,0 51464 99064 840,0 – 327,0 895,0
Mn 2257 1,70 580,0 9440 2786 110,0 – 12,0 21,7
Cu 71,7 3,70 24,9 23224 5618 – – 18,0 10,4
Zn 5488 9,30 10726 61407 16375 120,0 – 26,0 13,3
Cd 52,6 0,50 112,0 789,0 176,0 8,16 – 0,50 –
Pb 1,07 0,70 4,95 362,2 13,2 7,13 – – –
As 1,39 – 2,71 33,4 1,74 – – – –
Ni 99,7 1,2 16,7 710,4 150,0 0,05 – 2,20 2,60
Co 14,4 0,15 – 201,5 73,7 4,39 – 0,40 0,15
Cr 0,19 – 0,91 34,0 18,1 – – – –
W 0,49 н.о. 1,17 0,99 0,26 0,61 0,1 0,75 1,17
Mo 64,9 0,27 4,21 1,57 1,82 3,45 1,4 0,15 0,11"""
CODES = ('БК-15-1 БК-88-144 БК-15-3 БК-15-7 БК-15-8 БК-02-12 '
         'БК-83-38 БК-88-106 БК-88-118').split()
LOCATIONS = [
    'Шт.1 · Kapitalnaya adit drainage', 'Шт.4 · Sushanikha adit drainage',
    'Kalenikha · below spoil heaps', 'Kalenikha · underflow emergence',
    'К.1 · east slope pit', 'К.2 · north slope pit',
    'Kalanguy stream', 'Karuy stream', 'Озерная / Озерный · spelling differs between tables']
FIELDS = 'pH Eh HCO3 SO4 Cl F Ca Mg Na K Si P_total mineralization'.split()


def chechel():
    majors = [r.split() for r in MAJOR.splitlines()]
    trace = [r.split() for r in TRACE.splitlines()]
    assert [r[0] for r in majors] == CODES
    assert all(len(r)==14 for r in majors) and all(len(r)==10 for r in trace)
    out = []
    for i, (code,*series) in enumerate(majors):
        values = list(zip(FIELDS, series)) + [(r[0],r[1+i]) for r in trace]
        for j,(key,raw) in enumerate(values):
            major = j < len(FIELDS)
            page = (70 if i < 7 else 71) if major else 73
            status = 'Not determined' if raw=='–' else 'Unexpanded source flag' if raw=='н.о.' else 'Value'
            v = raw.replace(',','.') if status=='Value' else ''
            assert not v or re.fullmatch(r'\d+(?:\.\d+)?',v)
            unit = ('pH' if j==0 else 'mV' if j==1 else 'mg/L') if major else 'µg/L'
            out.append(dict(site='KUK-1',sample=code,location=LOCATIONS[i],field=key,
                printed=raw,value=v,unit=unit,status=status,source='Chechel 2020 · Chita · §3.1',
                table='3.2' if major else '3.3',page=page,
                index=f'sample row {i+1}, value {j+1}' if major else f'element row {j-12}, sample {i+1}',
                url=URL+f'#page={page}',medium='Mine district waters',
                qualification='Indexed text only · original page image unavailable. §1.2 gives study methods, not an instrument per cell.'))
    return out


def source(f):
    key = (ROOT/f).as_posix()
    return dict(file=key,sha256=hashlib.sha256((ROOT/f).read_bytes()).hexdigest(),url=INPUTS[key])


def ground():
    import rasterio
    from rasterio.windows import Window
    from rasterio.transform import xy
    # Pixel centres in original orthophoto. Crop window col 1966, row 1633.
    photo = source('fa12.tif')
    with rasterio.open(photo['file']) as raster:
        assert raster.shape==(5000,5000) and raster.count==4
        assert np.allclose(tuple(raster.transform)[:6],[.3,0,532500,0,-.3,8421000],atol=1e-6,rtol=0)
        pixels = np.array([[695,492],[749,523],[913,562],[661,610]]) + [1966,1633]
        e,n = xy(raster.transform,pixels[:,1],pixels[:,0])
        centres = np.c_[e,n]
        bands = raster.read(window=Window(1966,1633,1000,700))
        assert bands.shape==(4,700,1000)
    # Mirror the easting/northing frame for a y-down image.
    points,estimates = station_fit(ROOT)
    trials = []
    targets = [[277,411],[315,292]]
    for omit in [-1,0,1,2,3]:
        keep = np.arange(4)!=omit
        project = similarity(points[keep], centres[keep]*[1,-1])
        predicted = project(targets)*[1,-1]
        trials.append(predicted)
        if omit==-1:
            residuals = np.linalg.norm(project(points)*[1,-1]-centres,axis=1)
    shift = np.linalg.norm(np.array(trials[1:])-trials[0],axis=2).max(axis=0)
    geog = Transformer.from_crs(32702,4326,always_xy=True)
    survey = Transformer.from_crs(4326,32702,always_xy=True)
    status = np.array(survey.transform(-(170+41/60+30.23/3600),-(14+17/60+17.01/3600)))
    comparison = []
    for i,ref in enumerate(['small roof','large roof','eastern roof','roadside roof','arrow','platform']):
        on_plan = targets[i-4] if i>=4 else points[i]
        E,N = trials[0][i-4] if i>=4 else centres[i]
        lon,lat = geog.transform(E,N)
        comparison.append(dict(feature=ref,plan_x=round(float(on_plan[0]),3),plan_y=round(float(on_plan[1]),3),
            photo_col=int(pixels[i,0]) if i<4 else '',photo_row=int(pixels[i,1]) if i<4 else '',
            east_m=round(E,2),north_m=round(N,2),approx_lon=round(lon,6),approx_lat=round(lat,6),
            roof_residual_m=round(residuals[i],2) if i<4 else '',
            omit_max_m=round(shift[i-4],2) if i>=4 else '',
            station_fit_difference_m=round(np.linalg.norm(trials[0][i-4]-estimates[0][i-4]),1) if i>=4 else '',
            readout_difference_m=round(np.linalg.norm(status-[E,N]),1) if i==4 else '',
            plan=INPUTS['fagaalu/plan.pdf']+'#page=61',**photo))
    # One-metre cells. Keep both native references and two separate local zeros.
    terrain = []
    for year,filename,datum in [(2012,'faDEM12.tif','ASVD02 per metadata'),
                                (2022,'faDEM22.tif','Ellipsoid')]:
        raw = source(filename)
        with rasterio.open(raw['file']) as raster:
            assert raster.crs.to_epsg()==6636 and raster.res==(1.,1.)
            for x in [533190,533210,533230]:
                row,col = raster.index(x+.5,8420520.5)
                block = raster.read(1,window=Window(col,row,1,181),masked=True)
                assert block.count()==181
                for k,z in enumerate(block[:,0]):
                    E,N = raster.xy(row+k,col)
                    assert (E,N)==(x+.5,8420520.5-k)
                    terrain.append(dict(year=year,datum=datum,col=col,row=row+k,east_m=E,north_m=N,
                        height_m=round(float(z),3),above_south_m=round(float(z)-float(block[-1,0]),3),**raw))
    return comparison,terrain


def register(put,table):
    positions, terrain = ground()
    p = positions[-1]
    put('ASQ-1','ASQ',round(p['approx_lon'],4),round(p['approx_lat'],4),'American Samoa',
        'Tutuila','Faga’alu quarry','Historical extraction documented','Rock aggregate','','Quarry',
        p['plan'],'Rock aggregate',file='fagaalu/plan.pdf',position='Approximate excavation area · aerial match',
        dated='2009 image · 2012 plan and orthophoto',locator='Appendix B · Figure 2 · excavation platform',
        references='Biggs et al. 2024 §2.2 documents the blast face. No present activity or specific mineral inferred.',
        shore='tutuila')
    data = dict(alignment=positions,profiles=terrain,district=chechel())
    for k,v in data.items():table('Vugg-Shore-'+k+'.csv',v)
    return data

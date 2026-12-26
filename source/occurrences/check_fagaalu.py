"""Faga'alu quarry / Tutuila. Replay the figure check with local PDF copies.
Usage: python check_fagaalu.py PATH_TO_PDFS
Needs numpy, pypdf, pypdfium2, Pillow, pyproj. No network or atlas changes.
"""
from pathlib import Path
import hashlib
import re
import sys
import numpy as np
import pypdfium2
from pypdf import PdfReader
from pyproj import Transformer

sources = {
    "plan.pdf": "a0edd0a27f0ac021e8d55b6dcdc1b67e7d7661c5927467254e13857015ae5822",
    "report.pdf": "28e19173c085c420884e25d3322d22879893ed5a82f8d204f1ef8441402af6b0",
    "storms.pdf": "15faa320ac4e7750a890d83af65cf47eb27d3bcc32fc17825abfeb247095168f",
}


def similarity(src, dst):
    # Two-dimensional translation, rotation and a single scale.
    z = src[:, 0] + 1j * src[:, 1]
    res = dst[:, 0] + 1j * dst[:, 1]
    a, b = np.linalg.lstsq(np.c_[z, np.ones(len(z))], res, rcond=None)[0]
    def project(points):
        points = np.asarray(points)
        xy = a * (points[..., 0] + 1j * points[..., 1]) + b
        return np.stack([xy.real, xy.imag], axis=-1)
    return project


def check(root):
    for name, sha in sources.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == sha, name
    plan = PdfReader(root / "plan.pdf")
    assert "Excavation Platform" in plan.pages[60].extract_text()
    assert "aggregate quarry" in PdfReader(root / "storms.pdf").pages[2].extract_text()
    loc = PdfReader(root / "report.pdf").pages[11].extract_text()
    rows = {n: (float(x),float(y)) for n,x,y in re.findall(
        r'(?m)^([A-Z]{2}\d{2})[^\n]*?(-170\.\d+)\s+(-14\.\d+)', loc)}
    assert len(rows) == 18
    assert 'just below quarry' in loc and 'above quarry' in loc
    # Manual ID picks in the NOAA map. Refine only within each identified symbol.
    # NB99 has no separately identifiable symbol in the figure.
    picks = dict(WS01=(185,153), WS02=(430,267), WS03=(103,123), WS04=(348,154),
        IB04=(532,236), IB05=(529,261), IB06=(520,251),
        CH07=(668,191), CH08=(602,242), CH09=(722,192),
        SB10=(620,315), SB11=(683,313), SB12=(623,292),
        NB13=(600,171), NB14=(549,222), NB15=(571,196), NB50=(634,167))
    assert set(rows)-set(picks) == {'NB99'}
    with pypdfium2.PdfDocument(root / 'report.pdf') as pdf:
        r,g,b = np.asarray(pdf[11].render(scale=1.45).to_pil())[:,:,:3].transpose(2,0,1)
    y,x = np.where((r>216)&(g>218)&(b<70))
    points = []
    for i,j in picks.values():
        keep = (x-i)**2+(y-j)**2 < 25
        assert 9 <= keep.sum() <= 34
        points.append([x[keep].mean(),y[keep].mean(),1])
    utm = Transformer.from_crs(4326,32702,always_xy=True)
    ll = Transformer.from_crs(32702,4326,always_xy=True)
    control = np.array([utm.transform(*rows[k]) for k in picks])
    frame = np.array(points)
    affine = np.linalg.lstsq(frame,control,rcond=None)[0]
    err = np.linalg.norm(frame@affine-control,axis=1)
    assert np.mean(err**2)**.5 < 4 and max(err)<7
    print('Map control count, RMS and largest residual (m)',len(points),np.mean(err**2)**.5,max(err))
    # Four roof centres in Figure 2 of each publication. Both sets are
    # human readings. See the note for exact frames. The field plan crop
    # is 3x the scale used to read the cursor and the excavation platform.
    A = (np.array([[140,84],[230,144],[495,213],[82,281]])+[1258,1093])/3
    B = (np.array([[86,83],[141,121],[293,149],[53,187]])+[1332,996])*1.45/12
    # The plan shows no surveyed point for these features. Test the status
    # bar DMS only as a conjectural reading at the location of the arrow.
    status = utm.transform(-(170+41/60+30.23/3600),-(14+17/60+17.01/3600))
    results = []
    for skip in [-1,0,1,2,3]:
        use = np.arange(4)!=skip
        fit = similarity(A[use],B[use])
        fitted = fit([[277,411],[315,292]])
        cursor, platform = np.c_[fitted,[1,1]]@affine
        results.append([cursor,platform])
        offset = np.linalg.norm(cursor-status)
        assert 56 < offset < 73
        label = 'all roofs' if skip==-1 else 'omit '+str(skip+1)
        print(label,'arrow displacement (m)',round(offset,1),
              'platform (lon, lat)',np.round(ll.transform(*platform),6))
        if skip==-1:
            local = np.linalg.lstsq(frame[:4],control[:4],rcond=None)[0]
            delta = np.linalg.norm(np.c_[fitted,[1,1]]@(affine-local),axis=1)
            print('Change with watershed controls only (m)', delta)
            assert max(delta)<5
            print('Roof residuals (m)',np.round(np.linalg.norm((fit(A)-B)@affine[:2],axis=1),2))
    assert np.max(np.linalg.norm(np.array(results[1:])-results[0],axis=2))<10
    print('Largest change (m) from omitting a roof for arrow and platform',
          np.linalg.norm(np.array(results[1:])-results[0],axis=2).max(axis=0))
    return A, results


if __name__=='__main__':
    check(Path(sys.argv[1]))

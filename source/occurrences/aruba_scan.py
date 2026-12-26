"""Compare crossed tool symbols using luminance and normalized template response."""
from PIL import Image
import numpy as np
from pathlib import Path

base=Path('literature/aruba')
def sheet(i):
    return np.asarray(Image.open(base/f'sheet{i}.jpg').convert('L'))

def patch(a,x,y):
    return a[y-10:y+11,x-11:x+12].astype(np.float32)

def norm(a):
    a=a.reshape(-1,483)
    a=a-a.mean(axis=1,keepdims=True)
    return a/np.linalg.norm(a,axis=1,keepdims=True).clip(1)
examples=[(2,4386,4246),(2,3192,1920),(2,2297,1911),(2,2334,1442),(2,2335,1796),(3,607,4479),(3,1370,4853),(3,1481,4862),(3,723,4788),(3,659,4841),(3,1330,4914),(3,753,4881),(5,1223,2406),(5,502,1054),(5,1460,1132),(5,3521,4904)]
def samples():
    refs=[]
    for i in [2,3,5]:
        g=sheet(i)
        refs.extend(patch(g,x,y) for k,x,y in examples if k==i)
    return norm(np.stack(refs))

def scan(g,a):
    # At the hub, two handles diverge towards the lower left and right.
    # Preselect on local contrast alone. Refine with correlation in the original pixels.
    cy,cx=np.where(g[30:-30,30:-30]<166)
    cy+=30;cx+=30
    W=g.astype(np.int16)
    score=(W[cy+5,cx]+W[cy,cx+6]+W[cy-6,cx]+W[cy,cx-6])-(W[cy-4,cx-4]+W[cy-4,cx+4]+W[cy+4,cx-4]+W[cy+4,cx+4])
    ok=np.where(score>83)[0]

    offset=np.arange(-10,11)[:,None]*g.shape[1]+np.arange(-11,12)
    flat=g.reshape(-1)
    out=[]
    for i in range(0,len(ok),8192):
        q=ok[i:i+8192]
        pos=cy[q]*g.shape[1]+cx[q]
        b=norm(flat[pos[:,None]+offset.reshape(1,-1)].astype(np.float32))
        z=(b@a.T).max(axis=1)
        out.extend((round(float(z[k]),4),int(cx[q[k]]),int(cy[q[k]]))for k in np.where(z>=.555)[0])
    keep=[]
    for z,x,y in sorted(out,reverse=True):
        if all(abs(x-u)>11 or abs(y-v)>10 for _,u,v in keep):keep.append((z,x,y))
    return keep

def verify():
    from aruba import MARKS
    refs=samples()
    found={(i,x,y) for i in range(1,9)
           for z,x,y in scan(sheet(i),refs) if z>=.78}
    assert found=={r[:3] for r in MARKS if r[3] and r[4]!='phosphate'}
    print('Eight sheets · 21 crossed-tool matches including 16 templates')


if __name__=='__main__':
    verify()

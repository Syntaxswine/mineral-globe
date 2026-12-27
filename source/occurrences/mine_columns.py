"""Losslessly index public survey attributes against the point table."""
from itertools import groupby
import hashlib,json

def logical_digest(data):
    return hashlib.sha256(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

ROW={'lon':0,'lat':1,'name':2,'country':3,'primary':4,'secondary':5,'status':6,'method':8,'area':9,'raw':4}
VERSION='point-columns-1'

def encode(data):
    if 'storage'in data:raise ValueError('Already encoded')
    rows=data['rows']
    assert all(len(r)==15 for r in rows)
    positions={r[7]:i for i,r in enumerate(rows)}
    if len(rows)!=len(positions):raise ValueError('Repeated working key')
    runs=[]
    for schema,group in groupby(data['regional'].items(),lambda t:tuple(t[1])):
        block=list(group)
        ids=[positions[k]for k,v in block]
        # Every run has the same ordered set of keys. Store exact field references only.
        cells=[]
        for key in schema:
            a=[v[key]for k,v in block]
            if key in ROW and all(type(x)is type(rows[i][ROW[key]])and x==rows[i][ROW[key]] for i,x in zip(ids,a)):
                cells.append([key,'r',ROW[key]])
            elif isinstance(a[0],str)and all(t==a[0]for t in a):
                cells.append([key,'s',a[0]])
            elif key=='bp' and all(isinstance(v,list)and len(v)==8 for v in a):
                cells.append([key,'b',list(zip(*a,strict=True))])
            else:cells.append([key,'v',a])
        runs.append([ids[0],len(ids),cells] if ids==list(range(ids[0],ids[0]+len(ids)))else [ids,len(ids),cells])
    return dict(data,storage=VERSION,rows=list(zip(*rows,strict=True)),regional=runs)

def decode(data):
    if data.pop('storage')!=VERSION:raise ValueError('Unknown encoding')
    rows=data['rows']=list(map(list,zip(*data['rows'],strict=True)))
    regional={}
    for loc,n,cells in data['regional']:
        indices=loc if isinstance(loc,list) else range(loc,loc+n)
        assert len(indices)==n
        values=[{}for i in indices]
        for k,tag,body in cells:
            if tag=='r':a=(rows[i][body]for i in indices)
            elif tag=='s':a=[body]*n
            elif tag=='b':a=map(list,zip(*body,strict=True))
            elif tag=='v':a=body
            else:raise ValueError(tag)
            for v,value in zip(values,a,strict=True):v[k]=value
        for i,v in zip(indices,values,strict=True):regional[rows[i][7]]=v
    data['regional']=regional
    return data

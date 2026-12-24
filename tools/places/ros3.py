import sys;sys.path.insert(0,'/tmp')
from scanimg import *;from ros2 import merged;import numpy as np,pickle
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from multiprocessing import Pool
Z={'hafs':(28,30),'warsh':(40,26),'qalun':(42,26)}
def chroma(t,d):
    a=np.asarray(Image.open(io.BytesIO(base64.b64decode(d))).convert('RGB')).astype(np.int16);r,g,b=a[...,0],a[...,1],a[...,2]
    c={'hafs':g-(r+b)//2,'warsh':(r+b)//2-g,'qalun':(g+b)//2-r}[t];return np.clip(c,0,60).astype(np.float32)
def crop(c,y,x,h,w):
    y=int(round(y-h/2));x=int(round(x-w/2));return c[y:y+h,x:x+w] if y>=0 and x>=0 and y+h<=c.shape[0] and x+w<=c.shape[1] else None
def tmpl(t,P,M):
    h,w=Z[t];S=[]
    for p,_,B,_h in M[30:330:6]:
        c=chroma(t,P[p-1][2])
        for b in B:
            ok={'hafs':b[1]-b[0]>19 and b[3]-b[2]>23,'warsh':b[1]-b[0]>34 and b[3]-b[2]>15,'qalun':b[1]-b[0]>35 and b[3]-b[2]>19}[t]
            if ok and b[1]-b[0]<44 and b[3]-b[2]<34:
                q=crop(c,(b[0]+b[1])/2,(b[2]+b[3])/2,h,w)
                if q is not None:S.append(q)
    T=np.mean(S,0)
    for _ in range(3):   # line the samples up with their mean
        N=[]
        for q in S:
            k=fftconvolve(q-q.mean(),(T-T.mean())[::-1,::-1],'same');y,x=np.unravel_index(k.argmax(),k.shape);N.append(nd.shift(q,(h//2-y-(h%2==0),w//2-x-(w%2==0)),order=0))
        T=np.mean(N,0)
    return T,len(S)
def f(a):
    t,p,d,T=a;c=chroma(t,d);c=np.pad(c,20);k=(T-T.mean());k/=np.sqrt((k**2).sum());n=T.size;o=np.ones(T.shape,np.float32)
    m=fftconvolve(c,o,'same');v=np.maximum(fftconvolve(c*c,o,'same')-m*m/n,n*9.);r=fftconvolve(c,k[::-1,::-1],'same')/np.sqrt(v)
    out=[];r=r.copy()
    while len(out)<70:
        y,x=np.unravel_index(r.argmax(),r.shape)
        if r[y,x]<.35: break
        out.append((float(r[y,x]),int(y)-20,int(x)-20));r[max(0,y-22):y+23,max(0,x-18):x+19]=-1
    return p,c.shape,out
if __name__=='__main__':
    t=sys.argv[1];P=pages(t);T,n=tmpl(t,P,merged(t));Image.fromarray((T*4).clip(0,255).astype(np.uint8)).resize((T.shape[1]*6,T.shape[0]*6)).save(f'/tmp/look/T_{t}.png')
    with Pool(2) as po:R=po.map(f,[(t,i+1,p[2],T) for i,p in enumerate(P)],8)
    pickle.dump(R,open(f'/tmp/r3_{t}.pkl','wb'));s=np.array([o[0] for r in R for o in r[2]]);h,e=np.histogram(s,np.arange(.35,1.01,.05));print(t,'samples',n,len(s),dict(zip(e.round(2).tolist(),h.tolist())),[(x,int((s>x).sum())) for x in(.5,.55,.6,.65,.7)])

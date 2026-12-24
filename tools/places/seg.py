import sys;sys.path.insert(0,'/tmp')
from scanimg import *;import numpy as np,pickle
from scipy import ndimage as nd
from map import load,TXT
from ros2 import merged
def widths():
    """usual width of every word of the text, from the Khallad pages"""
    G=pickle.load(open('/tmp/geo_khallad.pkl','rb'));M=pickle.load(open('/tmp/map_khallad.pkl','rb'));S=load('khallad');W=[]
    for s in range(114):
        w=np.zeros(sum(map(len,TXT[s])))
        for u,m in zip(S[s],M[s]):
            g=G[u[2]][1][u[3]]
            if m: w[m[0]]=(g[4]-g[3]-(75 if u[0] else 0))
        w[w<=0]=np.median(w);W.append(w)
    return W
def lines(g,ro,n=15):
    """middle height of each of the 15 lines"""
    H=g.shape[0];ys=np.array([y for y,_ in ro],float);best=None
    r=nd.gaussian_filter1d((g<120).sum(1).astype(float),2)
    for p in np.arange(H/n*.93,H/n*1.04,.25):
        for o in np.arange(p*.3,p*.75,1.):
            c=o+p*np.arange(n);v=r[np.clip(c.round().astype(int),0,H-1)].sum()/r.max()
            if len(ys): k=(ys-o)/p;v-=.6*np.abs(k-k.round()).sum()
            if best is None or v>best[0]: best=(v,o,p)
    return best[1]+best[2]*np.arange(n),best[2]
def comps(g,y,p,cut):
    """pieces of letters on one line, right to left: [left,right]; dots and vowel marks are left out"""
    a=int(max(0,y-p*.62));b=int(min(g.shape[0],y+p*.62));m=g[a:b]<140;m[:,cut]=0
    l,k=nd.label(m,np.ones((3,3)));o=[]
    for i,s in enumerate(nd.find_objects(l)):
        q=l[s]==i+1;h,w=q.shape;yy=a+s[0].start+np.where(q)[0];area=q.sum();base=((yy>y-p*.12)&(yy<y+p*.28)).sum()
        if base<area*.18 or area<p*.55 or h<p*.13: continue
        if s[0].start<=1 and s[0].stop<p*.45: continue
        o.append([s[1].start,s[1].stop])
    return sorted(o,key=lambda c:-c[1])
def split(L,ew):
    """L: pieces of one verse as [(line,left,right)] in reading order; ew: usual widths; returns the pieces of each word"""
    n=len(L);k=len(ew)
    if n<k: return None
    X=np.array([0]+list(np.cumsum([c[2]-c[1] for c in L])),float);sc=X[-1]/ew.sum()
    I=1e9;C=np.full((k+1,n+1),I);B=np.zeros((k+1,n+1),int);C[0,0]=0
    gap=[0]*(n+1)
    for i in range(1,n): gap[i]=99 if L[i][0]!=L[i-1][0] else L[i-1][1]-L[i][2]
    # a line end always ends a word
    must=[i for i in range(1,n) if gap[i]==99]
    for j in range(1,k+1):
        e=ew[j-1]*sc
        for i in range(j,n-(k-j)+1):
            lo=max([m for m in must if m<i],default=0)
            for h in range(max(lo,j-1),i):
                if C[j-1,h]>=I: continue
                right=L[h][2];left=min(c[1] for c in L[h:i]);w=right-left
                v=C[j-1,h]+((w-e)/(e*.35+9))**2-(0 if i==n else min(gap[i],9)*.45)+sum(max(gap[q],0) for q in range(h+1,i))*.35
                if v<C[j,i]: C[j,i]=v;B[j,i]=h
    if C[k,n]>=I: return None
    r=[];i=n
    for j in range(k,0,-1): r.append((B[j,i],i));i=B[j,i]
    return r[::-1]

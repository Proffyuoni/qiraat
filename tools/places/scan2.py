import sys,pickle;sys.path[:0]=['/tmp/sc','/tmp']
from seg import *
from hafs import fixed,table,even
from ros2 import merged
SLOT=pickle.load
def page(t,P,p,ro,heads):
    """the 15 lines of a page: (y, pitch, kind) with kind 0 text, 1 heading; and the possible verse signs of each line"""
    g=np.asarray(img(P,p).convert('L'));y,pi=lines(g,[(a,b) for k,a,b in ro if k>.72]);H=[(a+b)/2 for a,b,*_ in heads if b-a>30]
    k=[int(any(abs(h-q)<pi*.5 for h in H)) for q in y]
    return g,[(q,pi,z,sorted([(-x,s) for s,a,x in ro if s>.45 and abs(a-q)<pi*.5])) for q,z in zip(y,k)]
def verses(k):
    """for each surah: list of verses, each a list of my word numbers"""
    d,num=table(k);m=fixed() if k=='hafs' else dict(fixed());m.setdefault(73950,m[73951]);N=len(d['words']);a=d['ayah_starts']+[N];V=[[] for _ in range(114)]
    ss=set(d['surah_starts'])
    for i,j in zip(a,a[1:]):
        # the basmala is not counted as a verse in Warsh and Qalun
        w=[m[num[q]] for q in range(i,j)];s=w[0][0];V[s].append([x[1] for x in w])
    if V[0][0][0]: V[0][0]=V[0][0]
    return V
def fit(E,X,S):
    """E: expected place where each verse ends, X: place of each possible sign, S: sureness; -> chosen sign or None for each verse"""
    n,m=len(E),len(X);I=1e18;d=np.diff([0]+list(E));C=np.full((n+1,m+1),I);B=np.zeros((n+1,m+1),int);C[0,0]=0;pos=np.array([0]+list(X))
    for i in range(1,n+1):
        for j in range(1,m+1):
            lo=max(0,j-40);best=(I,0)
            for h in range(lo,j):
                if C[i-1,h]<I:
                    e=pos[j]-pos[h]-d[i-1];v=C[i-1,h]+(e/(45+.10*d[i-1]))**2-6*S[j-1]+sum(4*max(0,S[q]-.5)*3 for q in range(h,j-1))
                    if v<best[0]: best=(v,h)
            C[i,j],B[i,j]=best
    j=int(np.argmin([C[n,j]+sum(12*max(0,S[q]-.5) for q in range(j,m)) for j in range(m+1)]))
    if C[n,j]>=I: return None
    r=[]
    for i in range(n,0,-1): r.append(j-1);j=B[i,j]
    return r[::-1]

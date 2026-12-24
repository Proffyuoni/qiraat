import sys,json,pickle,collections,numpy as np
sys.path.insert(0,'/tmp/model');from text import normalize
TXT=[[normalize(v['text']).split() for v in s['verses']] for s in json.load(open('/tmp/qj/package/dist/quran.json'))]
def load(k):
    G=pickle.load(open(f'/tmp/geo_{k}.pkl','rb'));S=[[] for _ in range(114)];n=0
    for p,(b,us) in enumerate(G):
        for i,(hd,num,sig,x0,x1,y0,y1) in enumerate(us): S[n+hd-1].append((num,frozenset(sig),p,i))
        n+=b
    assert n==114;return S
def learn(S,M=None):
    """letter shapes of each word form in this PDF: first from surahs with the same number of words, then from the first fit"""
    D=collections.defaultdict(collections.Counter)
    for s,us in enumerate(S):
        ws=[w for v in TXT[s] for w in v]
        if M is None and len(us)!=len(ws): continue
        for i,u in enumerate(us):
            j=i if M is None else M[s][0][i][0] if M[s][0][i] else None
            if j is not None: D[ws[j]][u[1]]+=1
    return {k:[x for x,_ in v.most_common(6)] for k,v in D.items()}
def fitwords(us,ws,L):
    """[first word, last word] of the plain text for each group of glyphs"""
    memo={}
    def sim(a,x):
        k=(a,x)
        if k not in memo: memo[k]=max((len(a&b)/len(a|b) if a|b else 0 for b in L.get(x,[])),default=0) if x in L else .5
        return memo[k]
    n,m=len(us),len(ws);W=14;I=1e9;C=np.full((n+1,m+1),I);B=np.zeros((n+1,m+1),int);C[0,0]=0
    for i in range(n+1):
        c=int(i*m/n)
        for j in range(max(0,c-W),min(m,c+W)+1):
            if C[i,j]>=I and (i or j):
                pass
            best=(C[i,j],B[i,j])
            if i and j: best=min(best,(C[i-1,j-1]+1-sim(us[i-1][1],ws[j-1]),1))
            if i: best=min(best,(C[i-1,j]+.8,2))
            if j: best=min(best,(C[i,j-1]+.8,3))
            C[i,j],B[i,j]=best
    i,j=n,m;M=[None]*n;ex=[];miss=[]
    while i or j:
        b=B[i,j]
        if b==1: M[i-1]=(j-1,1-sim(us[i-1][1],ws[j-1]));i-=1;j-=1
        elif b==2: ex.append(i-1);i-=1
        else: miss.append(j-1);j-=1
    return M,ex,miss,C[n,m]
def run(k):
    S=load(k);T=[[w for v in t for w in v] for t in TXT];M=None
    for _ in range(3):
        L=learn(S,M);M=[fitwords(S[s],T[s],L) for s in range(114)]
        if _==0: first=[[m and m[0] for m in x[0]] for x in M]
    chg=sum(a!=(m and m[0]) for f,x in zip(first,M) for a,m in zip(f,x[0]))
    pickle.dump([x[0] for x in M],open(f'/tmp/map_{k}.pkl','wb'))
    bad=[(s+1,T[s][m[0]],round(m[1],2)) for s in range(114) for m in M[s][0] if m and m[1]>.6]
    return k,sum(map(len,S)),'extra',[(s+1,i) for s in range(114) for i in M[s][1]],'missing',[(s+1,T[s][i]) for s in range(114) for i in M[s][2]],'changed after first pass',chg,'unlike',len(bad),bad[:12]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(3) as P:
        for r in P.imap_unordered(run,sys.argv[1:]): print(*r)

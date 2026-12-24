from scan2 import *
def splitb(L,ew):
    """like split, but only looks near the expected place of each word, so long verses are quick"""
    n=len(L);k=len(ew)
    if n<k: return None
    w=np.array([c[2]-c[1] for c in L],float);X=np.concatenate([[0],np.cumsum(w)]);sc=X[-1]/ew.sum();E=np.concatenate([[0],np.cumsum(ew)])*sc;I=1e9
    gap=[0]*(n+1);brk=[0]*(n+1)
    for i in range(1,n):
        if L[i][0]!=L[i-1][0]: gap[i]=99;brk[i]=1
        else: gap[i]=L[i-1][1]-L[i][2]
    lastm=[0]*(n+1)
    for i in range(1,n+1): lastm[i]=i-1 if i-1>0 and brk[i-1] else lastm[i-1]
    pg=np.concatenate([[0,0],np.cumsum([max(g,0) if g!=99 else 0 for g in gap[1:n]])]) if n>1 else np.zeros(2)  # pg[i]: gaps 1..i-1
    C=[{0:0.}];B=[{}];tol=170
    for j in range(1,k+1):
        e=ew[j-1]*sc;cu={};bk={};pr=C[-1]
        a=np.searchsorted(X,E[j]-tol);b=np.searchsorted(X,E[j]+tol)
        for i in range(max(j,a),min(n-(k-j),b)+1):
            if j==k and i!=n: continue
            best=I;bh=0;left=1e9
            for h in range(i-1,max(lastm[i],j-1,i-14)-1,-1):
                left=min(left,L[h][1])
                if h not in pr: continue
                v=pr[h]+((L[h][2]-left-e)/(e*.35+9))**2-(0 if i==n else min(gap[i],9)*.45)+(pg[i]-pg[h+1] if i>h+1 else 0)*.35
                if v<best: best=v;bh=h
            if best<I: cu[i]=best;bk[i]=bh
        C.append(cu);B.append(bk)
    if n not in C[k]: return None
    r=[];i=n
    for j in range(k,0,-1): h=B[j][i];r.append((h,i));i=h
    return r[::-1]
def surah(a):
    s,sl,V,ew,first=a  # sl: [(page,line,y,pi,cands,width)]
    pos=[];S=[];ref=[];o=0
    for q,(p,l,y,pi,c,W) in enumerate(sl):
        for mx,k in c: pos.append(o+W+mx);S.append(k);ref.append((q,-mx))
        o+=W
    E=np.cumsum([sum(ew[w] for w in v)+28 for v in V[first:]]);z=[p for p,k in zip(pos,S) if k>.72] or pos
    E=E*(z[-1]/E[-1]);r=fit(E,np.array(pos),S);
    if r is None: return s,None,'no fit',[]
    drop=[(sl[ref[j][0]][:2],round(S[j],2)) for j in range(len(S)) if S[j]>.72 and j not in r];weak=[(sl[ref[j][0]][:2],round(S[j],2)) for j in r if S[j]<.6]
    cuts=[[] for _ in sl]
    for j in r: cuts[ref[j][0]].append(ref[j][1])
    it=[]
    for q,(p,l,y,pi,c,W) in enumerate(sl):
        g=G[p-3];cut=np.zeros(W,bool)
        for x in cuts[q]: cut[int(max(0,x-13)):int(x+14)]=1
        it+=[(q,-(a+b)/2,a,b) for a,b in comps(g,y,pi,cut)]
    out=[[] for _ in sl];i=0;soft=[]
    for v,j in zip(V[first:],r):
        q,x=ref[j];l=[]
        while i<len(it) and (it[i][0],it[i][1])<(q,-x): l.append((it[i][0],it[i][2],it[i][3]));i+=1
        e=np.array([ew[w] for w in v],float);b=splitb(l,e) if l else None
        if b is None:
            soft.append((sl[q][:2],len(l),len(v)))
            if not l: continue
            # share by width, line by line
            ink=np.cumsum([0]+[c[2]-c[1] for c in l]);t=np.cumsum(e)/e.sum()*ink[-1];b=[];h=0
            for u in t: n=int(np.searchsorted(ink,u-1));n=max(min(n,len(l)),1);b.append((min(h,n-1),n));h=n
        for w,(h,n) in zip(v,b):
            qq=l[n-1][0];z=[c for c in l[h:n] if c[0]==qq];out[qq].append([min(c[1] for c in z),max(c[2] for c in z),w,0])
        if out[q] and out[q][-1][2]==v[-1]: out[q][-1][0]=min(out[q][-1][0],x-13);out[q][-1][3]=1
        else: out[q].append([x-13,x+13,v[-1],1])
    left=len(it)-i
    return s,[(sl[q][0],sl[q][1],sl[q][2],sl[q][3],o) for q,o in enumerate(out)],(len(drop),len(weak),left),(drop,weak,soft)
t=sys.argv[1];P=pages(t);G=None
def lg(p): return np.asarray(img(P,p).convert('L'))
if __name__=='__main__':
    from multiprocessing import Pool
    G=[lg(p) for p in range(3,len(P)+1)];O=pickle.load(open(f'/tmp/slots_{t}.pkl','rb'));WD=widths();V=verses(t);SL=[[] for _ in range(114)];s=1;skip=0;extra=0
    for p,L in O:
        for i,(y,pi,k,c) in enumerate(L):
            if k: s+=1;skip=s!=8;continue
            if skip: skip=0;continue
            SL[s].append((p,i,y,pi,c,G[p-3].shape[1]))
    J=[(s,SL[s],V[s],np.maximum(WD[s],8),(5 if t=='hafs' else 3) if s==1 else 0) for s in range(1,114)];J.sort(key=lambda a:-len(a[1]))
    with Pool(3) as q: A=q.map(surah,J,chunksize=1)
    pickle.dump(sorted((a[0],a[1]) for a in A),open(f'/tmp/{t}s.pkl','wb'));A.sort(key=lambda a:a[0])
    print(t,'surahs',len(A),'verses',sum(map(len,V)),'no fit',[a[0]+1 for a in A if a[1] is None]);
    for a in A:
        if a[1] and (sum(a[2]) or a[3][2]): print(a[0]+1,a[2],'strong sign unused',a[3][0][:5],'weak used',a[3][1][:5],'by width',len(a[3][2]),a[3][2][:4])

import sys,pickle,itertools;sys.path[:0]=['/tmp/sc','/tmp']
from seg import *
from tab import table,mine,normalize
def fixed():
    """shared number -> (surah, my word); the five verses where the words are cut differently are matched by their letters"""
    m,odd=mine();d,num=table('hafs');ay=d['ayah_starts'];st=[0]
    for o in odd:
        s,a,n,k=o[0]-1,o[1],o[2],o[3];w0=m[num[ay[a]]][1];mw=[w for v in TXT[s] for w in v][w0:w0+k]
        hw=[normalize(d['words'][i]) for i in range(ay[a],ay[a]+n)];best=None
        for c in range(max(n,k)):
            f=[(i if i<=c else i-1) if n>k else (i if i<=c else i+1) for i in range(n)]
            sc=sum(hw[i]!=mw[f[i]] for i in range(n) if f[i]<k)
            if best is None or sc<best[0]: best=(sc,f)
        for i in range(n): m[num[ay[a]+i]]=(s,w0+best[1][i])
    return m
def even(l,ew):
    """no clear gaps: share the ink out by the usual widths"""
    ink=sum(c[2]-c[1] for c in l) or 1;cum=np.cumsum(ew)/ew.sum()*ink;r=[];q=0;done=0;a=l[0][2] if l else 0
    for t in cum:
        while q<len(l)-1 and done+l[q][2]-l[q][1]<t: done+=l[q][2]-l[q][1];q+=1
        b=l[q][2]-(t-done);b=max(b,l[q][1]);r.append((b,a));a=b
    return r
def words(l,ew):
    """[(left,right)] of each word"""
    if not l: return None
    r=split(l,ew)
    if r is None: return [(int(a),int(b)) for a,b in even(l,ew)],1
    return [(min(c[1] for c in l[a:b]),max(c[2] for c in l[a:b])) for a,b in r],0
def line(g,y,pi,ws,ends,ew,cand):
    """one line of the page: ws words, ends[i] true when a verse ends after word i; cand: possible verse signs [(sureness,x)]"""
    n=sum(ends);W=g.shape[1];tot=ew.sum()+n*28;x=W-8;ex=[]
    for w,e in zip(ew,ends):
        x-=w/tot*(W-16)
        if e: ex.append(x-14/tot*(W-16));x-=28/tot*(W-16)
    bad=0;cand=sorted(cand,key=lambda c:-c[1]);best=None
    if n<=len(cand):
        C=cand if len(cand)<=12 else sorted(sorted(cand,reverse=True)[:12],key=lambda c:-c[1])
        for q in itertools.combinations(C,n):
            v=sum(((c[1]-e)/40)**2-4*c[0] for c,e in zip(q,ex))
            if best is None or v<best[0]: best=(v,[c[1] for c in q])
        rr=best[1]
    else: rr=ex;bad=1
    cut=np.zeros(W,bool)
    for x in rr: cut[int(max(0,x-13)):int(x+14)]=1
    cs=comps(g,y,pi,cut);out=[];i=0;soft=0;right=W+9
    for j,x in enumerate(rr+[-99]):
        k=i
        while k<ws and not ends[k]: k+=1
        k=min(k+1,ws) if j<n else ws
        if k==i: break
        l=[(0,*c) for c in cs if x<(c[0]+c[1])/2<right];r=words(l,ew[i:k])
        if r is None: r=([(int(a),int(b)) for a,b in even([(0,int(max(x,4)),int(min(right,W-4)))],ew[i:k])],1)
        out+=r[0];soft+=r[1];i=k;right=x
    # a verse sign belongs to the word before it
    q=0;res=[]
    for (a,b),e in zip(out,ends):
        if e: a=min(a,int(rr[q]-13));q+=1
        res.append((a,b))
    return res,bad,soft
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]);WD=widths();P=pages('hafs');R=pickle.load(open('/tmp/r3_hafs.pkl','rb'))
    d,num=table('hafs');m=fixed();N=len(d['words']);pg=d['page_starts']+[N];ls=d['line_starts']+[N];ss=set(d['surah_starts']);last={a-1 for a in d['ayah_starts']}|{N-1};out={};B=[];S=[]
    for p in range(lo,hi):
        g=np.asarray(img(P,p).convert('L')).copy();ro=[(k,y,x) for k,y,x in R[p-1][2] if k>.5];yy,pi=lines(g,[(y,x) for k,y,x in ro if k>.78]);i=0;pageout=[]
        for a,b in zip(ls,ls[1:]):
            if not pg[p-1]<=a<pg[p]: continue
            if a in ss: i+=2-(d['surah_starts'].index(a) in (0,8))
            y=yy[i];W=[m[num[t]] for t in range(a,b)];ends=[t in last for t in range(a,b)];s=W[0][0]
            r,bad,soft=line(g,y,pi,b-a,ends,np.array([max(WD[s][w],8) for _,w in W],float),[(k,x) for k,yr,x in ro if abs(yr-y)<pi*.5])
            if bad: B.append((p,i+1))
            if soft: S.append((p,i+1))
            pageout.append((s,y,pi,[(x0,x1,w,int(e)) for (x0,x1),(_,w),e in zip(r,W,ends)]));i+=1
        assert i==15,(p,i);out[p]=(g.shape,pageout)
    pickle.dump(out,open(f'/tmp/hafsw_{lo}.pkl','wb'));print(lo,hi,'verse signs missing',B,'shared by width',len(S),S[:8])

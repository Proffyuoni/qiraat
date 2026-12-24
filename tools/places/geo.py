import sys;sys.path.insert(0,'/home/user/tools')
from pack import *;import pickle,hashlib
from words import isnum
K=['bazzi','qunbul','duri-abu-amr','susi','hisham','ibn-dhakwan','khalaf','khallad','abu-harith','duri-kisai','ibn-wardan','ibn-jammaz','ruways','rawh','ishaq','idris']
def f(a):
    k,p0,p1=a;S=src(k,f'/tmp/pdf/{k}.pdf');Q=src('qunbul','/tmp/pdf/qunbul.pdf');out=[];memo={}
    def h(q,g):
        key=(tuple(S.face(q,g['f'])),g['g'])
        if key not in memo:
            memo[key]=None
            for x in key[0]:
                F=S.ft(x)
                if F is None or g['g']>=F.num_glyphs: continue
                d,e=outline(S,x,g['g'])
                if d: memo[key]=hashlib.md5(d.encode()).hexdigest()[:10];break
        return memo[key]
    for p in range(p0,p1):
        pl=[];b,_=make(S,p,Q,None,pl);us=[]
        for hd,u,x0,x1,y0,y1 in pl:
            sig=[h(q,g) for q,y,w,_ in u if not isnum(S,w) for g in w];us.append((hd,any(isnum(S,w) for _,_,w,_ in u),tuple(s for s in sig if s),round(x0),round(x1),round(y0),round(y1)))
        out.append((p,len(b),us))
    return k,out
if __name__=='__main__':
    LY.NAMES.update(pickle.load(open('/tmp/names.pkl','rb')));KK=sys.argv[1].split(',');R={k:{} for k in KK}
    with Pool(3) as P:
        for k,o in P.imap_unordered(f,[(k,a,min(a+38,604)) for k in KK for a in range(0,604,38)]):
            for p,n,us in o:R[k][p]=(n,us)
    for k in KK: pickle.dump([R[k][p] for p in range(604)],open(f'/tmp/geo_{k}.pkl','wb'));print(k,sum(len(v[1]) for v in R[k].values()))

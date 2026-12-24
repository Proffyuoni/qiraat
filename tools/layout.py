"""Lay every Mushaf page out in 15 full lines inside a frame. Every glyph comes from the source PDF; only positions and size change.
layout(S,p,...) returns the bands of the surah headings and one entry (source, page, glyph, x, y, kx, ky) for each glyph drawn."""
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(__file__))
from src import Src;from words import *;from draw import put,bitmap
W,H=1200,1960;MX,MY=62,58;CW=W-2*MX;CH=H-2*MY
BR={'bazzi':(1,2),'qunbul':(156,155),'hisham':(1,2),'khalaf':(23,24),'khallad':(1,2),'susi':(1,2),'duri-kisai':(25,26),'duri-abu-amr':(1,2),'ibn-dhakwan':(1,2),'abu-harith':(22,23)}   # brackets around a surah name
WRONG={'duri-kisai':33,'abu-harith':30}   # an alif typed in place of the opening bracket in some headings
SP=[1,2,50,77,106,128,151,177,187,208,221,235,249,255,262,267,282,293,305,312,322,332,342,350,359,367,377,385,396,404,411,415,418,428,434,440,446,453,458,467,477,483,489,496,499,502,507,511,515,518,520,523,526,528,531,534,537,542,545,549,551,553,554,556,558,560,562,564,566,568,570,572,574,575,577,578,580,582,583,585,586,587,587,589,590,591,591,592,593,594,595,595,596,596,597,597,598,598,599,599,600,600,601,601,601,602,602,602,603,603,603,604,604,604]
SLIP={26:147,254:163,310:152,574:142}   # Qunbul PDF pages that also hold the first lines of the next page: words that belong here
SURA={('HQPB4',1),('HQPB2',1),('HQPB5',1),('HQPB1',1),('HQPB2',2),('HQPB4',2),('HQPB1',2)}   # the word "surah" of the headings: the first word of these PDFs, so always their first glyphs
def ishead(S,p,ws):
    if S.name in BIG or any(isnum(S,w) for w in ws): return False
    return any(g['f'].startswith('MSH') and g['g'] in BR[S.name] for w in ws for g in w) or S.name!='qunbul' and any(SURA<={(g['f'],g['g']) for g in w} for w in ws[:2])
def split(S,q):
    """[(kind, y, words)]"""
    L=[]
    for y,ws in lines(S,q):   # a basmala on the same line as the heading gets a line of its own
        b=[w for w in ws if basmala(w)];r=[w for w in ws if not basmala(w)]
        if r: L.append(['head' if ishead(S,q,r) else 'body',y,r])
        if b: L.append(['basmala',y,b])
    typed=lambda ws:any(g['f'].startswith(('Deco','Times','Arial','Trad')) and bitmap(S,q,g,4.)[0].size for w in ws for g in w)
    for i in range(1,len(L)):   # the line "Makkan, its ayat" under the name
        if L[i][0]=='body' and L[i-1][0]=='head' and not any(isnum(S,w) for w in L[i][2]) and (typed(L[i][2]) or (i+1<len(L) and L[i+1][0]=='basmala')): L[i][0]='head'
    if S.name!='qunbul' or q+1 not in SLIP: return L,[]
    t=0;best=None
    for i,(k,y,ws) in enumerate(L):
        t+=len(ws)*(k=='body')
        if best is None or abs(t-SLIP[q+1])<best[0]: best=(abs(t-SLIP[q+1]),i+1)
    assert best[0]<=2,(q+1,best)
    return L[:best[1]],L[best[1]:]
def page(S,p):
    """[(source page, kind, y, words)] in reading order"""
    a=[(p-1,*l) for l in split(S,p-1)[1]] if p else []
    return a+[(p,*l) for l in split(S,p)[0]]
def lone(S,w): return len(w)==1 and (w[0]['f'],w[0]['g'])
NAMES={}
def name(s,Q):
    """the surah name between its brackets, taken from the Qunbul PDF, for the PDFs that hold no headings"""
    if not NAMES:
        i=0
        for p in range(604):
            for q,t,y,ws in page(Q,p):
                k=[j for j,w in enumerate(ws) if any(g['f'].startswith('MSH') and g['g'] in BR['qunbul'] for g in w)]
                if t=='head' and len(k)==2: NAMES[i]=(q,y,ws[k[0]:k[1]+1],p);i+=1
        assert i==114 and all(NAMES[j][3]+1==SP[j] for j in range(114)),(i,[j for j in range(i) if NAMES[j][3]+1!=SP[j]][:5])
    return NAMES[s][:3]
def blocks(S,p,HIZB,SAJDA,Q=None):
    out=[];todo=[s for s in range(114) if SP[s]==p+1] if S.name in BIG else [111] if S.name=='abu-harith' and p==603 else []   # that PDF leaves out one heading
    if todo and todo[0] in(0,8): out.append(('head',[(*name(todo.pop(0),Q),Q)]))
    for q,t,y,ws in page(S,p):
        if t in('head','basmala'):
            if t=='basmala' and todo: out.append(('head',[(*name(todo.pop(0),Q),Q)]))
            if t=='head' and out and out[-1][0]=='head': out[-1][1].append((q,y,ws))
            else: out.append((t,[(q,y,ws)]))
            continue
        if not out or out[-1][0]!='body': out.append(('body',[]))
        B=out[-1][1];first=True;px=None;glue=False
        for w in ws:
            x0,x1=ext(w);b=[i for i in(ink(S,q,g) for g in w) if i];lo=min(i[3] for i in b);hi=max(i[2] for i in b)
            gap=None if px is None else px-x1
            stick=glue or isnum(S,w) or lo>10 or hi<=0.5 or lone(S,w) in SAJDA or (gap is not None and gap<1.2)
            glue=lone(S,w) in HIZB
            if stick and B:
                if lo>10: gap=min(max(gap or 0,0),1.)      # a pause sign stays close to its word
                B[-1].append((q,y,w,gap if gap is not None and gap<1.2 else None))
            else: B.append([(q,y,w,None)])
            px=x0
    assert not todo,(S.name,p+1,todo)
    return out
GAP=2.6
def width(u): return sum(ext(w)[1]-ext(w)[0] for _,_,w,_ in u)+sum(GAP if g is None else max(g,0) for *_,g in u[1:])
def brk(ws,n,target):
    """break unit widths into exactly n lines as evenly as possible"""
    m=len(ws);P=np.concatenate([[0],np.cumsum(ws)]);INF=1e18
    C=np.full((n+1,m+1),INF);B=np.zeros((n+1,m+1),int);C[0,0]=0
    for k in range(1,n+1):
        for j in range(k,m+1):
            i=np.arange(k-1,j);l=P[j]-P[i]+GAP*(j-i-1)
            c=C[k-1,i]+np.where(l>target,(l-target)**2*4,(l-target)**2)
            a=int(np.argmin(c));C[k,j]=c[a];B[k,j]=i[a]
    r=[];j=m
    for k in range(n,0,-1): i=B[k,j];r.append((i,j));j=i
    return r[::-1]
def need(ws,w):
    n=1;c=0
    for x in ws:
        if c and c+GAP+x>w: n+=1;c=x
        else: c+=(GAP if c else 0)+x
    return n
def layout(S,p,HIZB,SAJDA,log=None,Q=None,place=None):
    """place, a list, is filled with (surah headings so far on the page, unit, left, right, top, bottom) for each word group drawn"""
    bl=blocks(S,p,HIZB,SAJDA,Q);ops=[];bands=[]
    fixed=sum(b[0]!='body' for b in bl);body=[(i,[width(u) for u in b[1]]) for i,b in enumerate(bl) if b[0]=='body']
    opening=p<2;rows=15-fixed
    if opening: rows=7
    lo,hi=max(max(w) for _,w in body),3000
    for _ in range(40):
        m=(lo+hi)/2
        if sum(need(w,m) for _,w in body)<=rows: hi=m
        else: lo=m
    cnt={i:need(w,hi) for i,w in body}
    while sum(cnt.values())<rows:   # give spare lines to the fullest section
        i=max(body,key=lambda b:(sum(b[1])/cnt[b[0]] if len(b[1])>cnt[b[0]] else 0))[0];cnt[i]+=1
    L=[]
    for i,b in enumerate(bl):
        if b[0]=='body':
            ws=[width(u) for u in b[1]];t=(sum(ws)+GAP*(len(ws)-cnt[i]))/cnt[i]
            for a,z in brk(ws,cnt[i],t): L.append(('body',b[1][a:z],sum(ws[a:z])+GAP*(z-a-1)))
        else: L.append((b[0],b[1],0))
    wide=max(l[2] for l in L);kx=min(CW/wide*(.84 if opening else 1),4.9 if opening else 4.35)
    ky=kx if opening else min(max(kx,3.45),4.1,kx*1.16);n=len(L)
    pitch=CH/15 if not opening else 172
    if opening: kx=min(kx,4.9);ky=kx
    top=MY+(CH-pitch*n)/2;used=0
    for r,(t,c,w) in enumerate(L):
        y0=top+r*pitch;base=y0+pitch*.66
        if t=='head':
            bands.append((int(y0+6),int(y0+pitch-6)));T=c[0][-1] if len(c[0])>3 else S
            parts=[]
            for q,y,ws,*_ in c: gs=[g for v in ws for g in v];parts.append((q,y,gs,min(g['x'] for g in gs),max(g['x']+g['w'] for g in gs)))
            nw=sum(b-a for *_,a,b in parts);k=min(3.35,(CW-190-40*(len(parts)-1))/nw);tot=nw*k+40*(len(parts)-1);x=W/2+tot/2
            for q,y,gs,a,b in parts:
                x-=(b-a)*k
                for g in gs:
                    if g['f'].startswith('MSH') and g['g']==WRONG.get(S.name) and g is gs[0]: g=dict(g,g=BR[S.name][0]);x_=x+(g['x']-a)*k-14
                    else: x_=x+(g['x']-a)*k
                    ops.append((T,q,g,x_,base-2+(g['y']-y)*k,k,k));used+=T is S
                x-=40
        elif t=='basmala':
            q,y,ws=c[0];gs=ws[0];k=3.9;a=[ink(S,q,g) for g in gs];x0=min(i[0] for i in a);x1=max(i[1] for i in a)
            for g in gs: ops.append((S,q,g,W/2+(g['x']-(x0+x1)/2)*k,y0+pitch*.62+(g['y']-y)*k,k,k));used+=1
        else:
            nat=sum(width(u) for u in c)*kx;slots=sum(1 for u in c for v in u[1:] if v[3] is None)+len(c)-1
            free=CW-(nat-GAP*kx*sum(1 for u in c for v in u[1:] if v[3] is None))
            just=not opening and slots and free/slots<13*kx
            gp=free/slots if just else GAP*1.5*kx
            tot=CW if just else nat+GAP*kx*0+ (gp*(len(c)-1))+ (gp-GAP*kx)*sum(1 for u in c for v in u[1:] if v[3] is None)
            x=W/2+tot/2;lastx=1e9
            for ui,u in enumerate(c):
                right=x-(gp if ui else 0)
                for vi,(q,y,w,g0) in enumerate(u):
                    if ui or vi: x-=gp if (vi==0 or g0 is None) else max(g0,0)*kx
                    a,b=ext(w);x-=(b-a)*kx
                    assert x<=lastx and x>MX-14 and x+(b-a)*kx<W-MX+14,('order',S.name,p+1,r+1);lastx=x
                    for g in w: ops.append((S,q,g,x+(g['x']-a)*kx,base+(g['y']-y)*ky,kx,ky));used+=1
                if place is not None: place.append((len(bands),u,x,right,y0,y0+pitch))
            if log is not None: log.append((p+1,r+1,kx,ky,gp/kx))
    nsrc=sum(len(w) for *_,ws in page(S,p) for w in ws)
    assert used==nsrc,(S.name,p+1,'glyphs',used,nsrc)
    return bands,ops
def signs(S,step=1):
    import collections;c=collections.Counter()
    for p in range(0,604,step):
        for y,ws in lines(S,p):
            for w in ws:
                k=lone(S,w)
                if k and 'Quraan' not in k[0]:
                    i=ink(S,p,w[0])
                    if i and abs(i[3])<=.6 and i[2]>8: c[k]+=1
    m=c.most_common();return {m[0][0]},{x[0] for x in m[1:] if x[1] in(14,15,16)},m

# the lone signs that mark a quarter (stays with the next word) and a prostration (stays with the word before), as signs() finds them
SIGNS={'bazzi':(73,169),'qunbul':(13,12),'hisham':(78,166),'khalaf':(76,169),'khallad':(75,164),'susi':(75,170),'duri-kisai':(74,167),'duri-abu-amr':(76,168),'ibn-dhakwan':(76,167),'abu-harith':(74,167)}
def make(S,p,Q,log=None,place=None):
    a,b=SIGNS.get(S.name,(13,12));return layout(S,p,{('HQPB4',a)},{('HQPB4',b)},log,Q,place)

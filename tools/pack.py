"""Lay out a whole Mushaf and write it as one small file for the app: python3 pack.py <name> <pdf> <qunbul pdf> <out folder>
The file holds the outline of every letter shape of the PDF once, and for every page where each shape goes."""
import sys,os,json,gzip,base64,struct,io,collections,pickle,numpy as np,freetype
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout as LY
from layout import Src,make,bitmap
from multiprocessing import Pool
_S={}
def src(k,f): return _S.setdefault((k,os.getpid()),Src(k,f))
def outline(S,x,gid):
    F=S.ft(x);F.load_glyph(gid,freetype.FT_LOAD_NO_SCALE|freetype.FT_LOAD_NO_BITMAP);o=[]
    F.glyph.outline.decompose(o,move_to=lambda a,c:c.append(f'M{a.x} {a.y}'),line_to=lambda a,c:c.append(f'L{a.x} {a.y}'),conic_to=lambda a,b,c:c.append(f'Q{a.x} {a.y} {b.x} {b.y}'),cubic_to=lambda a,b,d,c:c.append(f'C{a.x} {a.y} {b.x} {b.y} {d.x} {d.y}'))
    return ''.join(o),F.units_per_EM
def job(a):
    k,f,fq,p0,p1=a;S=src(k,f);Q=src('qunbul',fq);out=[];memo={}
    for p in range(p0,p1):
        log=[];bands,ops=make(S,p,Q,log);L=[]
        for T,q,g,x,y,kx,ky in ops:
            key=(T.name,tuple(T.face(q,g['f'])),g['g'])
            if key not in memo:
                memo[key]=None
                for xr in key[1]:   # the same choice of font as draw.bitmap
                    F=T.ft(xr)
                    if F is None or g['g']>=F.num_glyphs: continue
                    d,e=outline(T,xr,g['g'])
                    if d: memo[key]=(d,e);break
            s=memo[key]
            if s is None: assert not bitmap(T,q,g,4.)[0].size;continue   # a blank
            L.append((s[0],tuple(round(v*255) for v in g['c']),x,y,g['z']*kx/s[1],g['z']*ky/s[1]))
        out.append((p,bands,L,log))
    return out
def build(k,f,fq,outdir):
    if not os.path.exists('/tmp/names.pkl'): LY.name(0,Src('qunbul',fq));pickle.dump(LY.NAMES,open('/tmp/names.pkl','wb'))
    LY.NAMES.update(pickle.load(open('/tmp/names.pkl','rb')));P={}
    with Pool() as pool:
        for o in pool.imap_unordered(job,[(k,f,fq,a,min(a+38,604)) for a in range(0,604,38)]):
            for p,b,L,log in o: P[p]=(b,L,log)
    shapes={};cols={};sc={};A=[[],[],[],[],[]];cnt=[];bands=[]
    for p in range(604):
        b,L,_=P[p];bands.append(b);cnt.append(len(L));px=0
        for d,c,x,y,sx,sy in L:
            s=(float('%.4g'%sx),float('%.4g'%sy));X=round(x*20);Y=round(y*20)
            A[0].append(shapes.setdefault(d,len(shapes)));A[1].append(cols.setdefault(c,len(cols)));A[2].append(sc.setdefault(s,len(sc)));A[3].append(X-px);A[4].append(Y);px=X
    assert max(len(shapes),len(sc))<65536 and max(map(abs,A[3]))<32768
    raw=b''.join(np.array(a,t).tobytes() for a,t in zip(A,('<u2','<u2','<u2','<i2','<u2')))
    head=json.dumps(dict(shapes=list(shapes),cols=['#%02x%02x%02x'%c for c in cols],sc=list(sc),cnt=cnt,bands=bands,sp=[p+1 for p in range(604) for _ in bands[p]]),separators=(',',':')).encode()
    head+=b' '*(-len(head)%2);z=gzip.compress(struct.pack('<I',len(head))+head+raw,9)
    os.makedirs(outdir,exist_ok=True);open(f'{outdir}/{k}.js','w').write(f'Q10.add("{k}","{base64.b64encode(z).decode()}")')
    g=[l[4] for v in P.values() for l in v[2]]
    sp=[p+1 for p in range(604) for _ in bands[p]]
    print(k,'glyphs',sum(cnt),'shapes',len(shapes),'colours',[('#%02x%02x%02x'%c,A[1].count(i)) for c,i in cols.items()],'scales',len(sc),'headings',len(sp),'starts differ',[(i+1,a,b) for i,(a,b) in enumerate(zip(sp,LY.SP)) if a!=b],'widest gap %.1f'%max(g),'MB %.2f'%(os.path.getsize(f'{outdir}/{k}.js')/1e6),flush=True)
if __name__=='__main__': build(*sys.argv[1:5])

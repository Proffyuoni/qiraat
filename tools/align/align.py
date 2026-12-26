"""When is each word of the Quran said in a recording? python3 align.py <audio address/> <out folder> [surah ...]
A small speech model (Abdou/quran-asr-tiny, MIT) hears the letters; viterbi.c fits the known words to them.
The words are a plain Hafs text without vowels, used only as a guide to the sound and never shown."""
import sys,os,json,subprocess,ctypes,time,numpy as np,onnxruntime as ort
sys.path.insert(0,os.environ.get('MODEL','/tmp/model'))
from text import normalize,TOKEN_ID
H=os.path.dirname(os.path.abspath(__file__));_c=ctypes.CDLL(H+'/viterbi.so')
SR=16000;HOP=160;FR=.04
def mel_banks():
    mel=lambda f:1127*np.log(1+f/700);lo,hi=mel(20.),mel(7600.);d=(hi-lo)/81;m=mel(np.arange(256)*SR/512);b=np.zeros((80,256))
    for i in range(80):
        l,c,r=lo+i*d,lo+(i+1)*d,lo+(i+2)*d;b[i]=np.clip(np.minimum((m-l)/(c-l),(r-m)/(r-c)),0,None)
    return b.astype(np.float32)
BANK=mel_banks().T;WIN=((.5-.5*np.cos(2*np.pi*np.arange(400)/399))**.85).astype(np.float32)
def fbank(w):
    n=(len(w)+80)//160;x=np.pad(w,(120,400),mode='symmetric');out=np.empty((n,80),np.float32)
    v=np.lib.stride_tricks.sliding_window_view(x,400)[::160]
    for a in range(0,n,3000):
        f=v[a:min(a+3000,n)].astype(np.float32);f=f-f.mean(1,keepdims=True)
        f=np.concatenate([f[:,:1]*.03,f[:,1:]-.97*f[:,:-1]],1)*WIN;s=np.fft.rfft(f,512);p=(s.real**2+s.imag**2).astype(np.float32)[:,:256]
        out[a:a+len(f)]=np.log(np.maximum(p@BANK,1.1920929e-07))
    return out
_s=None
def listen(F,win=800,hop=600,batch=16):
    """letter log-probabilities for every 40 ms; heard in 8 s pieces that overlap by 2 s"""
    global _s
    if _s is None:
        o=ort.SessionOptions();o.intra_op_num_threads=int(os.environ.get('THREADS','1'));_s=ort.InferenceSession(os.environ.get('MODEL','/tmp/model')+'/m8.onnx',o,providers=['CPUExecutionProvider'])
    n=len(F);st=list(range(0,max(n-win,0)+hop,hop)) if n>win else [0];T=n//4+8;S=np.zeros((T,31),np.float32);C=np.zeros((T,1),np.float32)
    for i in range(0,len(st),batch):
        b=st[i:i+batch];X=np.full((len(b),win,80),np.log(1.1920929e-07),np.float32);L=np.array([min(win,n-a) for a in b],np.int64)
        for j,a in enumerate(b): X[j,:L[j]]=F[a:a+L[j]]
        P,PL=_s.run(None,{_s.get_inputs()[0].name:X,_s.get_inputs()[1].name:L})[:2]
        for j,a in enumerate(b):
            m=int(PL[j]);w=np.minimum(np.arange(m)+1,np.arange(m)[::-1]+1).clip(max=40).astype(np.float32)[:,None]
            S[a//4:a//4+m]+=np.exp(P[j,:m])*w;C[a//4:a//4+m]+=w
    k=int((C>0).sum());return np.log(np.maximum(S[:k]/C[:k],1e-9)).astype(np.float32)
def states(words):
    k=[];t=[];first=[]
    for w in words:
        k+=[2,3];t+=[0,0];first.append(len(k))
        for c in w: k+=[0,1];t+=[TOKEN_ID[c]]*2
    return np.array(k+[2,3,3,3],np.uint8),np.array(t+[0]*4,np.uint8),np.array(first)
def fit(lp,words,W=1600,pen=1.5):
    k,t,first=states(words);S=len(k);path=np.zeros(len(lp),np.int32);W=min(W,S)
    pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    r=_c.fit(pt(lp),len(lp),lp.shape[1],pt(k),pt(t),S,W,ctypes.c_float(pen),pt(path));assert r==0,r
    wi=np.searchsorted(first,path,'right')-1;sp=(k[path]<2)&(path>=first[0]);let=k[path]==0
    n=len(words);a=np.full(n,-1);z=np.full(n,-1);c=np.zeros(n)
    f=np.where(let)[0]
    for x in f:
        i=wi[x]
        if a[i]<0:a[i]=x
        z[i]=x
    pr=np.exp(lp[np.arange(len(lp)),t[path]]);
    best={}
    for x in f: best[path[x]]=max(best.get(path[x],0),pr[x])
    for s,v in best.items(): c[np.searchsorted(first,s,'right')-1]+=v
    return a,z,c/np.array([len(w) for w in words]),(k[path]==3)
def bounds(F,a,z):
    """from the frames where letters were heard to start and end times in ms"""
    e=F.max(1)[:len(F)//4*4].reshape(-1,4).mean(1);lo,hi=np.percentile(e,[3,75]);q=e<lo+.35*(hi-lo);n=len(a);st=np.zeros(n);en=np.zeros(n)
    for i in range(n):
        p=z[i-1]+1 if i else max(0,a[i]-25);s=a[i];g=np.where(q[p:s])[0]
        if len(g)>=4: st[i]=p+g[-1]+.75
        else: st[i]=max(p,s-3) if i else max(0,s-3)
    for i in range(n):
        nx=st[i+1] if i+1<n else min(len(e),z[i]+60);g=np.where(q[z[i]+1:int(nx)])[0]
        en[i]=min(nx,z[i]+1+g[0]+3) if len(g)>=4 else nx
        en[i]=max(en[i],st[i]+2)
    return (st*40).round().astype(int),(en*40).round().astype(int)
def pcm(path):
    r=subprocess.run(['ffmpeg','-v','error','-i',path,'-map','0:a:0','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(r,np.int16).astype(np.float32)/32768
def text(s): return [normalize(v['text']).split() for v in json.load(open('/tmp/qj/package/dist/quran.json'))[s-1]['verses']]
BASMALA='بسم الله الرحمن الرحيم'.split()
def align(F,lp,s):
    """start ms, end ms and sureness 0..1 of each word of the surah, the times of the basmala before it, and the seconds of other speech"""
    ws=[x for v in text(s) for x in v];best=None
    for pre in ([],) if s in(1,9) else (BASMALA,[]):   # some files start without a basmala
        a,z,c,fl=fit(lp,pre+ws);n=len(pre);q=float(c[n:n+6].mean())
        if best is None or q>best[0]+.03: best=(q,n,a,z,c,fl)
    q,n,a,z,c,fl=best;st,en=bounds(F,a,z)
    return st[n:],en[n:],c[n:],(int(st[0]),int(en[n-1]),float(np.median(c[:n]))) if n else None,float(fl.sum()*FR)
def mp3frames(b):
    """byte place and length in seconds of every frame of an MP3 file"""
    R={3:[44100,48000,32000],2:[22050,24000,16000],0:[11025,12000,8000]};B1=[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320];B2=[0,8,16,24,32,40,48,56,64,80,96,112,128,144,160]
    i=10+(b[6]<<21|b[7]<<14|b[8]<<7|b[9]) if b[:3]==b'ID3' else 0;at=[];d=[]
    def head(i):
        if i+4>len(b) or b[i]!=255 or b[i+1]&0xE0!=0xE0: return
        v=(b[i+1]>>3)&3;r=b[i+2]>>4;q=(b[i+2]>>2)&3
        if v==1 or r in(0,15) or q==3 or (b[i+1]>>1)&3!=1: return
        sr=R[v][q];return (144 if v==3 else 72)*(B1 if v==3 else B2)[r]*1000//sr+((b[i+2]>>1)&1),(1152 if v==3 else 576)/sr
    while i+4<len(b):
        h=head(i)
        if not h or (not at or at[-1]!=i-pl) and not head(i+h[0]): i+=1;continue
        if not at and (b'Xing' in b[i:i+200] or b'Info' in b[i:i+200]): i+=h[0];pl=h[0];continue   # an index, not sound
        at.append(i);d.append(h[1]);pl=h[0];i+=h[0]
    return np.array(at,np.int64),np.array(d)
def job(k,base,s,out):
    o=f'{out}/{k}/{s:03d}.npz'
    if os.path.exists(o): return k,s,0,1.
    os.makedirs(f'{out}/{k}',exist_ok=True);p=f'{out}/{k}/{s:03d}.mp3';t=time.time()
    have=f'/tmp/mp3/{k}/{s:03d}.mp3'
    if os.path.exists(have): os.link(have,p)
    for n in range(6):
        if os.path.exists(have): break
        r=subprocess.run(['curl','-sfL','-m','900','-o',p,base[s-1].replace('/download/','/cors/')]).returncode
        if r==0 and os.path.getsize(p)>9000: break
        time.sleep(4*n+2)
    else: return k,s,-1,0.
    at,d=mp3frames(open(p,'rb').read());size=os.path.getsize(p);w=pcm(p);os.remove(p);F=fbank(w);L=len(w)/SR;del w
    lp=listen(F);st,en,c,b,fl=align(F,lp,s)
    np.savez_compressed(o,st=st,en=en,c=c,basmala=np.array(b or (-1,-1,0.)),other=fl,at=at,d=d,size=size,length=L);return k,s,L/(time.time()-t),float(np.median(c))
if __name__=='__main__':
    from multiprocessing import Pool
    A=json.load(open(sys.argv[1]));out=sys.argv[2];K=sys.argv[3].split(',')
    J=[(k,A[k],s,out) for k in K for s in sorted(range(1,115),key=lambda s:-sum(map(len,text(s))))]
    with Pool(4) as P:
        R=[P.apply_async(job,j) for j in J];P.close()
        for r in R:
            try: k,s,v,c=r.get();(v<0 or c<.6) and print('CHECK',k,s,round(v,1),round(c,2),flush=True)
            except Exception as e: print('ERR',repr(e)[:200],flush=True)
            if s==112: print(time.strftime('%H:%M'),k,'done',flush=True)

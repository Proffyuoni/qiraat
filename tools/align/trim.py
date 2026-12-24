"""Where a reciter goes back and repeats a phrase, the word before it seems far too long.
Listen again to just those words and end them where the word itself ends: python3 trim.py /tmp/A.json <times folder> <narration>"""
import difflib,sys,os,json,glob,subprocess,time
from multiprocessing import Pool
from align import *
LONG=4500
OPEN={'الم','المص','الر','المر','كهيعص','طه','طسم','طس','يس','ص','حم','عسق','ق','ن'}   # the letters that open a surah are long by nature
def find(lp,word):
    """where in this sound the word is heard best: (start, end) in ms"""
    g=lp.argmax(1);H=[(t,x) for x,t in enumerate(g) if t and t!=30 and (x==0 or g[x-1]!=t)];W=[TOKEN_ID[c] for c in word];n=len(W);best=None
    for i in range(len(H)):
        for m in range(max(1,n-1),n+2):
            if i+m>len(H): break
            r=difflib.SequenceMatcher(None,W,[h[0] for h in H[i:i+m]],False).ratio()
            if best is None or r>best[0]+1e-6: best=(r,i,i+m)
    if best is None or best[0]<.7: return None
    a=H[best[1]][1];z=H[best[2]-1][1];b=min(H[best[2]][1]-1 if best[2]<len(H) else len(g),z+38)
    return max(0,a*40-100),b*40
def one(a):
    f,url=a;d=dict(np.load(f))
    if 'trimmed' in d: return []
    s=int(f[-7:-4]);T=[x for v in text(s) for x in v];st,en=d['st'].copy(),d['en'].copy();t=np.concatenate([[0],np.cumsum(d['d'])*1000]);out=[];ok=True
    if s not in(1,9) and d['basmala'][0]<0:   # was the basmala (or a takbir) taken for part of the first word?
        k=min(3,len(T));y=min(np.searchsorted(t[:-1],en[k-1]+300),len(d['at'])-1);p=f'/tmp/tr_{os.getpid()}.mp3'
        if subprocess.run(['curl','-sfL','-m','60','-r',f"{d['at'][0]}-{d['at'][y]-1}",'-o',p,url+f'{s:03d}.mp3']).returncode==0:
            w=pcm(p);os.remove(p);r=find(listen(fbank(np.concatenate([w,np.zeros(8000,np.float32)]))),''.join(text(1)[0]))
            if r and st[0]+900<r[1]<en[0]+900:
                out.append((s,0,T[0],'opening',int(st[0]),int(r[1])));st[0]=r[1]-40;en[0]=max(en[0],st[0]+600);st[1]=max(st[1],en[0])
            elif en[0]-st[0]>LONG and T[0] not in OPEN: out.append((s,0,T[0],'opening by its end',int(st[0]),int(en[0]-1200)));st[0]=en[0]-1200
    for i in np.where(en-st>LONG)[0]:
        if i<2 and T[i] in OPEN: continue
        x,y=np.searchsorted(t[:-1],[max(0,st[i]-100),en[i]+100]);x=max(0,x-2);y=min(y,len(d['at'])-1);p=f'/tmp/tr_{os.getpid()}.mp3'
        for n in range(4):
            r=subprocess.run(['curl','-sfL','-m','60','-r',f"{d['at'][x]}-{d['at'][y]-1}",'-o',p,url+f'{s:03d}.mp3']).returncode
            if r==0: break
            time.sleep(2*n+1)
        else: ok=False;continue
        w=pcm(p);os.remove(p);w=w[max(0,int((st[i]-t[x])*16)):int((en[i]-t[x])*16)]
        lp=listen(fbank(np.concatenate([w,np.zeros(8000,np.float32)])));r=find(lp,T[i])
        if r is None: continue
        a,b=r;a=0 if a<700 else a;b=min(b,en[i]-st[i])
        if a or b<en[i]-st[i]-1000: out.append((s,int(i),T[i],int(en[i]-st[i]),a,b));en[i]=st[i]+b;st[i]+=a
    if ok: d['st']=st;d['en']=en;d['trimmed']=np.array(len(out));np.savez_compressed(f,**d)
    else: out.append((s,'not fetched'))
    return out
if __name__=='__main__':
    A=json.load(open(sys.argv[1]));k=sys.argv[3];J=[(f,A[k]) for f in glob.glob(f'{sys.argv[2]}/{k}/*.npz')]
    with Pool(3) as P: R=[x for r in P.imap_unordered(one,J) for x in r]
    print(k,'trimmed',len(R),R[:8],'failed',[r for r in R if len(r)==2])

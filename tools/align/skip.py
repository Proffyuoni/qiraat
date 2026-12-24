"""Long stretches between two words where nothing is recited, such as silence left in the recording:
python3 skip.py /tmp/A.json <times folder> <narration>"""
import sys,os,json,glob,subprocess
from multiprocessing import Pool
from align import *
LIM=4000
def one(a):
    f,url=a;d=dict(np.load(f))
    if 'skip' in d: return []
    s=int(f[-7:-4]);t=np.concatenate([[0],np.cumsum(d['d'])*1000]);st,en=d['st'],d['en'];G=np.where(st[1:]-en[:-1]>LIM)[0];sk=[];out=[]
    for i in G:
        x=max(0,np.searchsorted(t[:-1],en[i])-1);y=min(np.searchsorted(t[:-1],st[i+1]),len(d['at'])-1);p=f'/tmp/sk_{os.getpid()}.mp3'
        if subprocess.run(['curl','-sfL','-m','60','--retry','3','-r',f"{d['at'][x]}-{d['at'][y]-1}",'-o',p,url+f'{s:03d}.mp3']).returncode: return [(s,'not fetched')]
        w=pcm(p);os.remove(p);g=listen(fbank(w)).argmax(1);h=np.array([q for q,k in enumerate(g) if k and k!=30 and (q==0 or g[q-1]!=k)]);L=len(w)/SR
        mid=h[(h*FR>1)&(h*FR<L-1)];rms=float(np.sqrt((w[SR:-SR]**2).mean())) if len(w)>3*SR else 0
        if len(mid)/max(L-2,1)<.6: sk.append(int(i))
        out.append((s,int(i),round(L,1),'letters/s',round(len(mid)/max(L-2,1),2),'loud',round(rms,4),int(i) in sk))
    d['skip']=np.array(sk,int);np.savez_compressed(f,**d);return out
if __name__=='__main__':
    A=json.load(open(sys.argv[1]));k=sys.argv[3];J=[(f,A[k]) for f in glob.glob(f'{sys.argv[2]}/{k}/*.npz')]
    with Pool(3) as P: R=[x for r in P.imap_unordered(one,J) for x in r]
    b=[r for r in R if r[-1] is True];v=[r[4] for r in R if len(r)>2]
    print(k,'gaps',len(R),'empty',len(b),'seconds empty',round(sum(r[2] for r in b)),sorted(b,key=lambda r:-r[2])[:5],'letters/s hist',np.histogram(v,[0,.1,.2,.4,.6,1,2,9])[0],'failed',[r for r in R if len(r)==2])

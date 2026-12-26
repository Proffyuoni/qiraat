"""Surah 9 has no basmala, but many reciters open it with the isti'adhah, which was taken for part of its first word:
python3 tawba.py /tmp/A.json <times folder> <narration> ..."""
import sys,json
from align import *
from fetch import part,use
from trim import find
A=json.load(open(sys.argv[1]));use(A);T=[w for v in text(9) for w in v]
for k in sys.argv[3:]:
    f=f'{sys.argv[2]}/{k}/009.npz';d=dict(np.load(f))
    if 'opened' in d: continue
    t=np.cumsum(d['d'])*1000;y=min(np.searchsorted(t,d['en'][3]+800),len(d['at'])-1);p=f'/tmp/tw_{k}.mp3';assert part(A[k],9,d['at'][0],d['at'][y]-1,p);w=pcm(p);os.remove(p)
    lp=listen(fbank(w));r=find(lp,''.join(T[:4]));st,en=d['st'],d['en'];a=r and r[0]
    if a and st[0]+400<a<st[1]+3500:
        st[0]=a
        q=find(lp[a//40:],T[0]);b=a+q[1] if q else a+2600
        if st[1]<a+300: st[1]=max(min(b,en[1]-200),a+300)
        en[0]=st[1]
    d['st'],d['en'],d['opened']=st,en,np.array(a or -1);np.savez_compressed(f,**d);print(k,'heard at',a,'now',st[:4],en[:3])

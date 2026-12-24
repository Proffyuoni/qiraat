"""Al-Fatihah opens with the isti'adhah and the basmala, which the recogniser mixes up or does not write down.
Find the basmala in the sound itself, between them and al-hamd: python3 fatiha.py /tmp/A.json <times folder> <narration> ..."""
import sys,json,subprocess
from scipy.ndimage import uniform_filter1d
from trim import find
from align import *
A=json.load(open(sys.argv[1]))
for k in sys.argv[3:]:
    f=f'{sys.argv[2]}/{k}/001.npz';d=dict(np.load(f))
    if 'opened' in d: continue
    p=f'/tmp/fa_{k}.mp3';subprocess.run(['curl','-sfL','--retry','3','-r','0-1600000','-o',p,A[k]+'001.mp3'],check=True);w=pcm(p)[:40*SR];os.remove(p)
    e=np.sqrt(np.maximum(uniform_filter1d((w*w).astype(np.float64),SR),0));lp=listen(fbank((w*.1/np.maximum(e,.004)).astype(np.float32)))
    h=find(lp,'الحمدلله');i=find(lp[:int(h[0]/40)],normalize('أعوذ بالله من الشيطان الرجيم').replace(' ','')) if h[0]>4000 else None
    lo=i[1]-700 if i else 0;hi=h[0]   # the letters of the isti'adhah end near here; the sound of its last letter goes on a little
    q=np.sqrt(np.maximum(uniform_filter1d((w*w).astype(np.float64),800),0))[::320];q=q[lo//20:hi//20];th=np.percentile(q,80)*.13;on=q>th;I=[];x=0
    while x<len(on):
        if on[x]:
            y=x
            while y<len(on) and on[y:y+12].any(): y+=1
            I.append((lo+x*20,lo+y*20));x=y
        x+=1
    c=[v for v in I if v[1]-v[0]>1500];b=c[-1] if c else None
    print(k,'istiadha ends',i and i[1],'islands',I,'al-hamd',h[0],'was',d['st'][:5],end=' ')
    if b is None: print('NO BASMALA FOUND');continue
    if i and len(c)==1 and b[0]<=lo+40:   # no pause heard after the isti'adhah: use the letters of the basmala
        r=find(lp[:hi//40],'بسمالله');b=(r[0],b[1]) if r and r[0]>i[0]+2000 else b
    t=(b[0]+np.array([0,.15,.31,.60,1])*(b[1]-b[0])).astype(int);st,en=d['st'],d['en'];st[:4]=np.maximum(t[:4]-[60,0,0,0],0);en[:4]=t[1:]
    st[4]=h[0];en[3]=min(en[3]+100,st[4]);d['st'],d['en'],d['opened']=st,en,np.array(b);print('now',st[:6]);np.savez_compressed(f,**d)

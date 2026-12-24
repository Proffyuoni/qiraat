"""Cut verses and words the way the app does and let the recogniser hear each piece alone:
python3 hear.py /tmp/A.json <times folder> <narration> <surah,surah,...>"""
import sys,json,subprocess,os,difflib,numpy as np
from align import *
A=json.load(open(sys.argv[1]));k=sys.argv[3];rng=np.random.default_rng(1);TK={int(l.rsplit(' ',1)[1]):l.rsplit(' ',1)[0] for l in open('/tmp/model/tokens.txt',encoding='utf8').read().split('\n') if ' ' in l}
def hear(w):
    lp=listen(fbank(np.concatenate([np.zeros(4800,np.float32),w,np.zeros(4800,np.float32)])));o=[];q=0
    for t in lp.argmax(1):
        if t!=q and t: o.append(TK.get(int(t),''))
        q=t
    return ''.join(o).replace('▁',' ').strip()
R={'verse':[],'word':[]}
for s in map(int,sys.argv[4].split(',')):
    p=f'/tmp/hear_{k}_{s}.mp3';subprocess.run(['curl','-sfL','-o',p,__import__('fetch').address(A[k],s).replace('/download/','/cors/')],check=True);w=pcm(p);os.remove(p);d=np.load(f'{sys.argv[2]}/{k}/{s:03d}.npz');V=text(s);o=np.cumsum([0]+[len(v) for v in V]);T=[x for v in V for x in v]
    for v in rng.choice(len(V),min(12,len(V)),replace=False): a,b=o[v],o[v+1];R['verse'].append((s,v+1,' '.join(T[a:b]),hear(w[int(d['st'][a]*16):int(d['en'][b-1]*16)])))
    for i in rng.choice(len(T),min(25,len(T)),replace=False): R['word'].append((s,int(i),T[i],hear(w[int(d['st'][i]*16):int(d['en'][i]*16)])))
for n,r in R.items():
    q=np.array([difflib.SequenceMatcher(None,a.replace(' ',''),b.replace(' ','')).ratio() for *_,a,b in r]);print(k,n,len(r),'match median %.2f, 10th pct %.2f, below half: %d'%(np.median(q),np.percentile(q,10),(q<.5).sum()))
    if n=='verse': e=[(a.split()[0][-3:] in b[:len(a.split()[0])+4],a.split()[-1][:3] in b[-len(a.split()[-1])-4:]) for *_,a,b in r];print('  starts with its first word %d, ends with its last %d of %d'%(sum(x for x,_ in e),sum(y for _,y in e),len(e)))
    print('  weakest',[(*r[i][:2],r[i][2][:30],r[i][3][:30]) for i in q.argsort()[:5]])

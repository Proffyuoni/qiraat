"""Look for doubtful word times: python3 check.py <times folder> <narration> ..."""
import sys,glob,numpy as np
for k in sys.argv[2:]:
    n=low=0;bad=[];runs=[]
    for f in sorted(glob.glob(f'{sys.argv[1]}/{k}/*.npz')):
        d=np.load(f);s=int(f[-7:-4]);c=d['c'];st,en=d['st'],d['en'];n+=len(c);low+=(c<.3).sum();L=float(d['length'])*1000
        m=np.convolve(c,np.ones(8)/8,'valid') if len(c)>=8 else np.array([c.mean()])
        if m.min()<.35: runs.append((s,int(m.argmin()),round(float(m.min()),2)))
        g=np.append(st[1:],L)-en
        if (np.diff(st)<0).any() or L-en[-1]>15000 or g[:-1].max(initial=0)>9000 or (en-st).max()>14000: bad.append((s,'tail',round((L-en[-1])/1000,1),'gap',round(g[:-1].max(initial=0)/1000,1),int(g[:-1].argmax()) if len(g)>1 else 0,'longest',round((en-st).max()/1000,1)))
    print(k,'words',n,'unsure %.2f%%'%(100*low/max(n,1)),'weak stretches',len(runs),sorted(runs,key=lambda r:r[2])[:14],'odd',len(bad),bad[:14])

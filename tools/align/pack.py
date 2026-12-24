"""Write the word times of a recitation for the app: python3 pack.py <times folder> <narration> <app m folder>"""
import sys,os,json,gzip,base64,numpy as np
def write(name,obj,out):
    z=gzip.compress(json.dumps(obj,separators=(',',':')).encode(),9);open(f'{out}/{name}.js','w').write(f'Q10.add("{name}","{base64.b64encode(z).decode()}")');return len(z)
def surah(f):
    d=np.load(f);at,fd=d['at'],d['d'];L=float(d['length'])*1000;t=np.concatenate([[0],np.cumsum(fd)*1000]);end=int(at[-1])
    rate=np.diff(np.append(at,2*at[-1]-at[-2])).mean()/(fd[0]*1000);lin=at[0]+t[:-1]*rate;q=dict(len=round(L),b=[int(at[0]),round(float(rate),6),round(float(fd[0])*1000,6)])
    if np.abs(lin-at).max()>rate*60:   # the bitrate changes: keep the place of every second instead
        s=np.interp(np.arange(0,t[-1],1000),t[:-1],at);i=np.searchsorted(at,s);b=at[np.minimum(i,len(at)-1)];q['b'][0]=int(b[0]);q['v']=np.diff(np.append(b,end)).astype(int).tolist()
    st=(d['st']/10).round().astype(int);en=(d['en']/10).round().astype(int);g=np.diff(np.concatenate([[0],st]));
    far=[int(i) for i in d['skip'] if d['st'][i+1]-d['en'][i]>10000] if 'skip' in d else []   # shorter silences are only the reciter resting
    if far: q['s']=far
    q['t']=np.stack([g,np.maximum(en-st,1)],1).ravel().tolist();return q
if __name__=='__main__':
    src,k,out=sys.argv[1:4];T=[surah(p) if os.path.exists(p:=f'{src}/{k}/{s:03d}.npz') else None for s in range(1,115)]
    print(k,'surahs',sum(x is not None for x in T),'variable',sum('v' in x for x in T if x),'KB',write('t-'+k,T,out)//1024)

import sys,pickle;sys.path[:0]=['/tmp/sc','/tmp']
sys.modules.pop('scan2',None)
from s2b import *
from PIL import ImageDraw
# words on each line of the opening pages as printed in the scans; the ends of verses come from the verse table
LN={'hafs':([4,4,5,5,5,4,2],[7,6,7,8,6,2]),'warsh':([4,5,5,4,4,4,3],[6,5,5,5,5,2])};LN['qalun']=LN['warsh']
WD=widths();ims=[]
for t in('hafs','warsh','qalun'):
    P=pages(t);V=verses(t);res={}
    for p in(1,2):
        im=img(P,p);g=np.asarray(im.convert('L')).copy();H,W=g.shape
        if t=='hafs': x0,x1,y0,y1=(52,380,160,475)if p==1 else (52,376,146,460)
        else: x0,x1,y0,y1=(262,492,440,720)
        a=np.full_like(g,255);yy,xx=np.mgrid[:H,:W];cx,cy=(x0+x1)/2,(y0+y1)/2;ok=((xx-cx)/((x1-x0)/2))**2+((yy-cy)/((y1-y0)/2))**2
        inside=(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)&((ok<1.0) if t=='hafs' else (ok<1.12));a[inside]=g[inside]
        n=7;r=nd.gaussian_filter1d((a<120).sum(1).astype(float),2);best=None
        for pi in np.arange((y1-y0)/n*.72,(y1-y0)/n*1.03,.25):
            for o in np.arange(y0+pi*.2,y1-pi*(n-1),1.):
                v=r[np.clip((o+pi*np.arange(n)).round().astype(int),0,H-1)].sum()
                if best is None or v>best[0]: best=(v,o,pi)
        _,o,pi=best;d=ImageDraw.Draw(im);ends={v[-1] for v in V[p-1]};w=0;L=[]
        for i,k in enumerate(LN[t][p-1]):
            y=o+pi*(i+(p==2));ws=list(range(w,w+k));w+=k;un=[]
            for q in ws:
                un.append((q,0,WD[p-1][q]))
                if q in ends and t!='hafs': un.append((q,1,26*pi/38*1.0+8))
            c=[(0,*z) for z in comps(a,y,pi,np.zeros(W,bool))];b=splitb(c,np.array([u[2] for u in un],float)*1.);
            if b is None: print('fail',t,p,i,len(c),len(un));continue
            row=[]
            for (q,e,_),(h,z) in zip(un,b):
                l,rr=min(m[1] for m in c[h:z]),max(m[2] for m in c[h:z])
                if e: row[-1][0]=min(row[-1][0],l);row[-1][3]=1
                else: row.append([l,rr,q,0])
            for z in row:
                if t=='hafs' and z[2] in ends: z[3]=1;z[0]-=int(pi*.75)
            L.append((p,i,y,pi,row))
            for q,(l,rr,_,e) in enumerate(row): d.rectangle((l,y-pi*.42,rr,y+pi*.42),outline='magenta' if e else('red','green')[q%2])
        res[p]=L;ims.append(im.crop((x0-20,y0-20,x1+20,y1+20)))
    pickle.dump(res,open(f'/tmp/{t}f.pkl','wb'))
c=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims)));x=0
for i in ims: c.paste(i,(x,0));x+=i.width
c.save('/tmp/look/first.png')

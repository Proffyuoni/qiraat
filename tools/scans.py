"""Cut the text area out of a scanned Mushaf and write it for the app: python3 scans.py <warsh|qalun|hafs-shuba|ishaq> <pdf> <out folder>
The pixels of the text stay as they are; only what surrounds them (old frame, page head, margin) is left out."""
import sys,io,base64,json,numpy as np,pymupdf
from PIL import Image
from multiprocessing import Pool
OFF={'warsh':2,'qalun':2,'hafs-shuba':7,'ishaq':-1};N={'warsh':559,'qalun':559}
D={}
def main(k,f,i):
    d=D.setdefault(f,pymupdf.open(f));x=d[i].get_images(full=True);b=max(x,key=lambda t:t[2]*t[3])
    return Image.open(io.BytesIO(d.extract_image(b[0])['image'])).convert('RGB')
def edge(line,start,step):
    """walk outwards from the middle to the frame line"""
    y=start
    while 0<=y<len(line) and not line[y]: y+=step
    return y
def box(k,A):
    g=A.astype(int).min(2);h,w=g.shape
    if k in N: return 124,(137 if k=='qalun' else 141),632,934   # Qalun: the highest vowel marks begin just under the frame
    mid=(lambda a:a[int(len(a)*.15):int(len(a)*.6)])
    if k=='hafs-shuba':
        dk=g<110;runs=lambda v:[(int(q[0]),int(q[-1])) for q in np.split(v,np.where(np.diff(v)>1)[0]+1) if len(q)]
        v=[r for r in runs(np.where(dk[int(h*.2):int(h*.6)].mean(0)>.9)[0]) if 20<r[0] and r[1]<w-20]
        l,r=min(((a,b) for a in v for b in v if 505<b[0]-a[1]<540),key=lambda t:abs(t[1][0]-t[0][1]-521))
        q=[t for t in runs(np.where(dk[:,l[1]+20:r[0]-20].mean(1)>.9)[0]) if 60<t[0]<h-60]
        return l[1]+2,q[0][1]+2,r[0]-1,q[-1][0]-1
    ti=(A.astype(int).max(2)-A.astype(int).min(2)>45)|(g<150)      # ishaq: yellow frame with dark lines
    cx=ti[int(h*.2):int(h*.8)].mean(0)>.72;l=edge(cx,int(w*.25),-1);r=edge(cx,int(w*.75),1)
    cy=ti[:,int(w*.25):int(w*.75)].mean(1)
    t=max([y for y in range(int(h*.075)) if cy[y]>.72 and (g[y,int(w*.25):int(w*.75)]<150).mean()>.5],default=int(h*.045));b=min([y for y in range(int(h*.93),h) if cy[y]>.72 and (g[y,int(w*.25):int(w*.75)]<150).mean()>.5],default=int(h*.95))
    return l+1,t+2,r,b-1
def job(a):
    k,f,p=a;im=main(k,f,p+OFF[k]);w,h=im.size;notes=[];bx=None
    if p>2:
        bx=box(k,np.asarray(im));im=im.crop(bx)
        ink=np.asarray(im).min(2)<150;m=3   # trim to the letters, leaving a little white
        ys=np.where(ink[:,m:-m].sum(1)>0)[0];xs=np.where(ink[m:-m].sum(0)>0)[0];u=im.size
        im=im.crop((max(0,xs[0]-4),max(0,ys[0]-4),min(u[0],xs[-1]+5),min(u[1],ys[-1]+5)))
    left=''
    if k=='hafs-shuba':
        P=D[f][p+OFF[k]];R=[]
        for x in P.get_drawings():
            r=x['rect']
            if x['type']=='s' and 30<r.width<330 and 30<r.height<500 and not any(abs(r.x0-q.x0)<2 and abs(r.y0-q.y0)<2 for q in R): R.append(pymupdf.Rect(r))
        R.sort(key=lambda r:(round(r.y0/60),-r.x0))
        for r in R:
            q=P.get_pixmap(clip=r+(1,1,-1,-1),dpi=190);b=io.BytesIO();Image.frombytes('RGB',(q.width,q.height),q.samples).save(b,'webp',quality=80,method=4);notes.append([q.width,q.height,base64.b64encode(b.getvalue()).decode()])
        loose=[tuple(round(v) for v in b[:4]) for b in P.get_text('blocks') if b[4].strip() and not any(r.contains(pymupdf.Point((b[0]+b[2])/2,(b[1]+b[3])/2)) for r in R)]
        li=[tuple(round(v) for v in x['bbox']) for x in P.get_image_info() if x['width']<400 and not any(r.contains(pymupdf.Point((x['bbox'][0]+x['bbox'][2])/2,(x['bbox'][1]+x['bbox'][3])/2)) for r in R)]
        left=(loose,li) if loose or li else ''
    b=io.BytesIO();im.save(b,'webp',quality=74,method=5)
    return p,im.size,b.getvalue(),notes,left,bx
if __name__=='__main__':
    k,f,out=sys.argv[1:4];n=N.get(k,604);tag=k.split('-')[0]
    with Pool() as P: R=P.map(job,[(k,f,p) for p in range(1,n+1)],4)
    import os;os.makedirs(out,exist_ok=True);tot=0
    for a in range(0,n,20):   # twenty pages in a file
        s=f'Q10.add("{tag}",{json.dumps([[r[1][0],r[1][1],base64.b64encode(r[2]).decode()] for r in R[a:a+20]],separators=(",",":"))},{a+1})';open(f'{out}/{tag}{a//20+1}.js','w').write(s);tot+=len(s)
    if k=='hafs-shuba':
        s='Q10.add("notes",'+json.dumps({r[0]:r[3] for r in R if r[3]},separators=(',',':'))+')';open(f'{out}/notes.js','w').write(s);print('notes on',sum(bool(r[3]) for r in R),'pages, MB %.1f'%(len(s)/1e6),'outside boxes',[(r[0],r[4]) for r in R if r[4]][:12],sum(bool(r[4]) for r in R))
    z=np.array([r[1] for r in R[2:]]);b=np.array([r[5] for r in R[2:]])
    print(k,'pages',n,'MB %.1f'%(tot/1e6),'size',z.min(0),np.median(z,0),z.max(0),'odd',[(r[0],r[1]) for r in R[2:] if r[1][0]<.93*np.median(z,0)[0] or r[1][0]>1.07*np.median(z,0)[0] or r[1][0]/r[1][1]>.8][:20],flush=True)

import sys,pickle
sys.path.insert(0,'/home/user/tools/align');from pack import write;sys.path.insert(1,'/tmp')
from scanimg import pages
PW,PH=1200,1960
for t in sys.argv[1:]:
    P=pages(t);out=[[] for _ in P];rows=[(s,r) for s,sl in pickle.load(open(f'/tmp/{t}s.pkl','rb')) for r in sl]+[(p-1,r) for p,sl in pickle.load(open(f'/tmp/{t}f.pkl','rb')).items() for r in sl]
    import io,base64
    from PIL import Image
    for p,(_) in enumerate(P):
        w,h=Image.open(io.BytesIO(base64.b64decode(P[p][2]))).size;W,H=(PW,PH) if p<2 else (PW-124,PH-122);k=min(W/w,H/h);ox,oy=(PW-w*k)/2,(PH-h*k)/2;P[p]=(k,ox,oy)
    for s,(p,l,y,pi,r) in sorted(rows,key=lambda a:(a[1][0],a[1][1])):
        if not r: continue
        k,ox,oy=P[p-1];q=[s,round(oy+(y-pi*.5)*k),round(oy+(y+pi*.5)*k)]
        for a,b,w,e in r: q+=[round(ox+a*k),round(ox+b*k),int(w),int(e)]
        out[p-1].append(q)
    print(t,write('p-'+t,out,'/home/user/a/m')//1024,'KB')

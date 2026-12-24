import sys,pickle;sys.path.insert(0,'/home/user/tools/align')
from pack import write
def text(k):
    G=pickle.load(open(f'/tmp/geo_{k}.pkl','rb'));M=pickle.load(open(f'/tmp/map_{k}.pkl','rb'));n=0;I=[0]*114;W=[0]*114;out=[]
    for b,us in G:
        rows=[]
        for hd,num,sig,x0,x1,y0,y1 in us:
            s=n+hd-1;m=M[s][I[s]];I[s]+=1;w=m[0] if m else W[s];W[s]=w
            if not rows or rows[-1][:3]!=[s,y0,y1]: rows.append([s,y0,y1])
            rows[-1]+=[x0,x1,w,int(num)]
        n+=b;out.append(rows)
    return out
if __name__=='__main__':
    for k in sys.argv[1:]: print(k,write('p-'+k,text(k),'/home/user/a/m')//1024,'KB')

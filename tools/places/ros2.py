import pickle,sys,collections,numpy as np
def merged(t):
    out=[]
    for p,shape,bs in pickle.load(open(f'/tmp/ros_{t}.pkl','rb')):
        B=[list(b) for b in bs if b[3]-b[2]<60 and b[1]-b[0]<75];go=True
        while go:
            go=False
            for i in range(len(B)):
                for j in range(i+1,len(B)):
                    a,b=B[i],B[j]
                    if abs((a[2]+a[3])-(b[2]+b[3]))/2<9 and max(a[0],b[0])-min(a[1],b[1])<16 and max(a[1],b[1])-min(a[0],b[0])<46:
                        B[i]=[min(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3]),a[4]+b[4]];del B[j];go=True;break
                if go: break
        out.append((p,shape,B,[b for b in bs if b[3]-b[2]>=300]))
    return out
if __name__=='__main__':
    for t in('hafs','warsh','qalun'):
        M=merged(t);A=[b for m in M for b in m[2]];H=collections.Counter((int(b[1]-b[0])//5*5,int(b[3]-b[2])//5*5) for b in A);print(t,len(A),H.most_common(16),'heads',sum(len(m[3]) for m in M))
        s=np.array([b[4] for b in A]);print('  ink',np.percentile(s,[1,5,25,50,75]))

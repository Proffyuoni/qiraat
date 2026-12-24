from scan2 import *
t=sys.argv[1];P=pages(t);R=pickle.load(open(f'/tmp/r3_{t}.pkl','rb'));M=merged(t);print(t,len(P),[type(x) for x in M[4]],M[4][3])
from multiprocessing import Pool
def f(p): return p,page(t,P,p,R[p-1][2],M[p-1][3])[1]
with Pool(3) as q: O=q.map(f,range(3,len(P)+1),chunksize=8)
pickle.dump(O,open(f'/tmp/slots_{t}.pkl','wb'));print('headings',sum(l[2] for _,L in O for l in L),'pitch',np.percentile([L[0][1] for _,L in O],[0,5,50,95,100]))
print('heads per page odd',[(p,sum(l[2] for l in L)) for p,L in O if sum(l[2] for l in L)>2][:9])

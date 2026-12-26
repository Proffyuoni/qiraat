"""Keep the MP3s of a recitation in /tmp/mp3 while its word times are made: python3 get.py /tmp/A.json <recitation>
archive.org is slow for one file at a time but not for several, and the other tools use these copies when they are there."""
import sys,json,os,subprocess,time
from multiprocessing.pool import ThreadPool
A=json.load(open(sys.argv[1]));k=sys.argv[2];D=f'/tmp/mp3/{k}';os.makedirs(D,exist_ok=True)
def one(s):
    p=f'{D}/{s:03d}.mp3';u=A[k][s-1].replace('/download/','/cors/')
    for n in range(8):
        if os.path.exists(p): return
        if subprocess.run(['curl','-sfL','-m','900','-y','60','-Y','20000','-o',p+'.part',u]).returncode==0: os.rename(p+'.part',p);return
        time.sleep(4*n+2)
    print('NOT FETCHED',k,s,flush=True)
with ThreadPool(8) as P: P.map(one,range(1,115),1)
print(time.strftime('%H:%M'),k,'fetched',flush=True)

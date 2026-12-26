import os,subprocess,time
def address(url,s): return url[s-1]   # url: the 114 links of a recitation, from links.cjs
def kept(link): return KEPT.get(link)
KEPT={}
def use(A):   # the copies that get.py has made
    for k,L in A.items():
        for s,u in enumerate(L):
            f=f'/tmp/mp3/{k}/{s+1:03d}.mp3'
            if os.path.exists(f): KEPT[u]=f
def part(url,s,a,b,p,_c={}):
    """bytes a to b of a surah's MP3 into the file p; archive.org sends whole files, so the last one is kept"""
    if kept(address(url,s)):
        with open(kept(address(url,s)),'rb') as f: f.seek(a);open(p,'wb').write(f.read(b-a+1))
        return True
    if 'archive.org' not in address(url,s):
        for n in range(4):
            if subprocess.run(['curl','-sfL','-m','90','-r',f'{a}-{b}','-o',p,address(url,s)]).returncode==0: return True
            time.sleep(2*n+1)
        return False
    if _c.get('k')!=address(url,s):
        w=f'/tmp/whole_{os.getpid()}.mp3'
        for n in range(6):
            if subprocess.run(['curl','-sfL','-m','900','-o',w,address(url,s).replace('/download/','/cors/')]).returncode==0: break
            time.sleep(3*n+2)
        else: return False
        _c.update(k=address(url,s),b=open(w,'rb').read());os.remove(w)
    open(p,'wb').write(_c['b'][a:b+1]);return True

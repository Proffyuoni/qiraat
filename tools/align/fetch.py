import os,subprocess,time
def part(url,s,a,b,p,_c={}):
    """bytes a to b of a surah's MP3 into the file p; archive.org sends whole files, so the last one is kept"""
    if 'archive.org' not in url:
        for n in range(4):
            if subprocess.run(['curl','-sfL','-m','90','-r',f'{a}-{b}','-o',p,url+f'{s:03d}.mp3']).returncode==0: return True
            time.sleep(2*n+1)
        return False
    if _c.get('k')!=(url,s):
        w=f'/tmp/whole_{os.getpid()}.mp3'
        for n in range(6):
            if subprocess.run(['curl','-sfL','-m','900','-o',w,url.replace('/download/','/cors/')+f'{s:03d}.mp3']).returncode==0: break
            time.sleep(3*n+2)
        else: return False
        _c.update(k=(url,s),b=open(w,'rb').read());os.remove(w)
    open(p,'wb').write(_c['b'][a:b+1]);return True

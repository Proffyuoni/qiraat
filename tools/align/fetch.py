import os,subprocess,time
IA='https://archive.org/download/'
# surahs that the app plays from another file, as in library.js
SWAP={(IA+'ishaq_an_khalaf/',46):IA+'eshaq-3n-khaz/Eshaq-3n-Khalaf_046.mp3',(IA+'RowaisAnYaqoub/',80):IA+'mofta7__alsaltany--rewayt--roways-3n-ya3qoob----604-part-full-quran-604-page--/585.mp3',(IA+'Yasser-Alataly/',12):IA+'way2sona_20160115_2312/raoh_012.mp3',(IA+'Al-Quran_riwayat_Khallad_tilawat_Moftah_Assultany/',9):IA+'sltny-khllad-an-hamza/009.mp3'}
def address(url,s): return SWAP.get((url,s),url+f'{s:03d}.mp3')
def part(url,s,a,b,p,_c={}):
    """bytes a to b of a surah's MP3 into the file p; archive.org sends whole files, so the last one is kept"""
    if 'archive.org' not in url:
        for n in range(4):
            if subprocess.run(['curl','-sfL','-m','90','-r',f'{a}-{b}','-o',p,address(url,s)]).returncode==0: return True
            time.sleep(2*n+1)
        return False
    if _c.get('k')!=(url,s):
        w=f'/tmp/whole_{os.getpid()}.mp3'
        for n in range(6):
            if subprocess.run(['curl','-sfL','-m','900','-o',w,address(url,s).replace('/download/','/cors/')]).returncode==0: break
            time.sleep(3*n+2)
        else: return False
        _c.update(k=(url,s),b=open(w,'rb').read());os.remove(w)
    open(p,'wb').write(_c['b'][a:b+1]);return True

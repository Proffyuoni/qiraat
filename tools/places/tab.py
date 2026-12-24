import sys,json,bisect;sys.path.insert(0,'/tmp')
sys.path.insert(0,'/tmp/model')
from map import TXT
from text import normalize
F={'hafs':'/tmp/qt/text/package/data/hafs.json','warsh':'/tmp/qt/r/data/mushaf/warsh.json','qalun':'/tmp/qt/r/data/mushaf/qalun.json'}
H=json.load(open(F['hafs']))
def table(k):
    """line starts, page starts, verse starts as (surah, my word number); my numbers come from the plain Hafs text"""
    d=json.load(open(F[k]));miss=set(d['numbering']['missing']);joined={}
    for j in d['numbering']['written_joined']: joined[j['position']]=len(j['numbers'])
    # shared number of each position
    num=[];n=0
    for i in range(len(d['words'])):
        while n+1 in miss: n+=1
        num.append(n);n+=joined.get(i,1)
    return d,num
def mine():
    """shared number -> (surah, my word)"""
    d,num=table('hafs');st=d['surah_starts']+[len(d['words'])];ay=d['ayah_starts']+[len(d['words'])];out={};a=0;odd=[]
    for s in range(114):
        w=0
        for v in TXT[s]:
            i0,i1=ay[a],ay[a+1];
            if i1-i0!=len(v): odd.append((s+1,a,i1-i0,len(v),[x for x in v]if len(v)<40 else 0,d['rasm_imlai'][i0:i1] if len(v)<40 else 0))
            for i in range(i0,i1): out[num[i]]=(s,w+min(len(v)-1,round((i-i0)*len(v)/(i1-i0)) if i1-i0!=len(v) else i-i0))
            w+=len(v);a+=1
    return out,odd
if __name__=='__main__':
    m,odd=mine();print(len(m),len(odd));[print(ascii(o)[:300]) for o in odd]
    for k in F:
        d,num=table(k);print(k,num[-1],max(m),'numbers unknown to hafs',[n for n in num if n not in m][:9])
        pg=d['page_starts']+[len(d['words'])];ls=d['line_starts'];ss=set(d['surah_starts']);c={}
        for p in range(604):
            L=[x for x in ls if pg[p]<=x<pg[p+1]];h=[x for x in L if x in ss];e=len(L)+sum(2-(d['surah_starts'].index(x) in(0,8)) for x in h);c.setdefault(e,[]).append(p+1)
        print({e:(len(v),v[:12]) for e,v in c.items()})

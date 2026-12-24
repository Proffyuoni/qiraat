"""Turn a source page into blocks: ('head',glyphs) ('basmala',glyphs) ('body',[unit,...]).
A unit is a run of words that must stay on one line: a word with its pause sign and its ayah number."""
from draw import bitmap
K=4.0
def ink(S,p,g):
    a,l,t=bitmap(S,p,g,K);
    return None if not a.size else (g['x']+l/K,g['x']+(l+a.shape[1])/K,t/K,(t-a.shape[0])/K)  # x0,x1,top,bottom above baseline
def words(S,p,gs):
    """split a line at its spaces, right to left by position on the page"""
    real=[];sp=[]
    for g in gs:
        blank=(g['sp'] or g['f'].startswith(('Times','ArabicTr','Deco'))) and ink(S,p,g) is None   # only what draws nothing: some of these PDFs label real letters and marks as a space
        (sp if blank else real).append(g)
    cut=sorted({round(g['x']+g['w']/2,2) for g in sp})
    if S.name in NOSPACE:   # these PDFs hold no space characters: a word ends where the letters leave a gap (3pt and more, inside a word it is 0)
        I0=sorted((g['x'],g['x']+g['w']) for g in real if g['w']>1)
        cut=[];e=None
        for a,b in I0:
            if e is not None and a-e>2.4: cut.append(round((a+e)/2,2))
            e=b if e is None else max(e,b)
    W={}
    import bisect
    for g in real: W.setdefault(bisect.bisect(cut,g['x']+.01),[]).append(g)
    W=[W[k] for k in sorted(W,reverse=True)]
    # a vowel mark typed after the space sits under the word before it: give it back to the word it is drawn on
    base=lambda i:i and not(i[2]<=1 or i[3]>=9)
    I=[[ink(S,p,g) for g in w] for w in W];E=[]
    for r in I:
        b=[i for i in r if base(i)];E.append((min(i[0] for i in b),max(i[1] for i in b)) if b else None)
    out=[[] for _ in W]
    for a,w in enumerate(W):
        for g,i in zip(w,I[a]):
            t=a
            if i and not base(i):
                m=(i[0]+i[1])/2
                if not(E[a] and E[a][0]-1.5<=m<=E[a][1]+1.5) and i[3]<13:
                    for b in(a-1,a+1):
                        if 0<=b<len(W) and E[b] and E[b][0]-.5<=m<=E[b][1]+.5: t=b;break
            out[t].append(g)
    return [w for w in out if w]
NOSPACE={'khalaf','khallad','ibn-dhakwan','abu-harith'}
NUM={'bazzi':(17,19),'qunbul':(167,168),'hisham':(21,23),'khalaf':(19,21),'khallad':(17,19),'susi':(18,20),'duri-kisai':(19,21),'duri-abu-amr':(23,25),'ibn-dhakwan':(21,23),'abu-harith':(19,21),'ruways':(167,168),'ibn-jammaz':(167,168),'ibn-wardan':(167,168),'rawh':(167,168),'idris':(167,168),'ishaq':(167,168)}   # the two halves of the ayah rosette
def isnum(S,w): return {g['g'] for g in w if g['f']=='HQPB2'}>=set(NUM[S.name])
BOX={'qunbul':(100,753),'ruways':(110,740),'ibn-jammaz':(110,740),'ibn-wardan':(110,740),'rawh':(110,740),'idris':(110,740),'ishaq':(110,740)}   # the old frame, page head, colour key and page number lie outside
def furniture(S,p,g):
    a,b=BOX.get(S.name,(0,690 if p==0 else 2000));return g['y']<a or g['y']>b
BIG={'ruways','ibn-jammaz','ibn-wardan','rawh','idris','ishaq'}   # typed at 15 to 17.5 points and without surah headings
# Nine words where the PDF prints two vowels on one letter; the owner of the app chose on 2026-12-24 to leave out the extra one.
# (PDF, page): marks to leave out, as (font, glyph, x, y) on the PDF page. Everything else is drawn exactly as in the PDF.
EXTRA={('bazzi',51):[('HQPB4',2,189,196),('HQPB4',2,403,236)],('bazzi',594):[('HQPB4',9,166,577)],
       ('qunbul',51):[('HQPB4',192,189,188),('HQPB4',192,403,229)],('qunbul',292):[('HQPB4',174,298,229)],('qunbul',594):[('HQPB4',201,166,553)],
       ('hisham',310):[('HQPB4',20,395,256)],('ibn-dhakwan',310):[('HQPB4',20,395,250)]}
def body(S,p):
    x=EXTRA.get((S.name,p+1),())
    G=[g for g in S.glyphs(p) if not furniture(S,p,g) and (g['f'],g['g'],round(g['x']),round(g['y'])) not in x]
    if S.name in BIG:   # bring the page to 14 points like the other PDFs; shapes and order stay the same
        import collections
        f=14/collections.Counter(g['z'] for g in G if g['f'].startswith('HQPB')).most_common(1)[0][0]
        for g in G:
            for a in 'xyzw': g[a]*=f
    return G
def lines(S,p):
    L=[]
    for g in body(S,p):
        for l in L:
            if abs(l[0]-g['y'])<6: l[1].append(g);break
        else: L.append([g['y'],[g]])
    L.sort(key=lambda l:l[0]);r=[]
    for y,gs in L:
        W=words(S,p,gs)
        if W: r.append((y,W))
    return r
def ext(w): return min(g['x'] for g in w),max(g['x']+g['w'] for g in w)
def basmala(w): return len(w)==3 and len({g['f'] for g in w})==1 and w[0]['f'] in('HQPB3','Hamd2') and sum(g['w']>40 for g in w)==2

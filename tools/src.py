"""Read the glyphs of one Mushaf page from the source PDF as lines of words."""
import pymupdf,freetype
class Src:
    def __init__(s,name,path):
        s.name=name;s.d=pymupdf.open(path);s.faces={}
        s.fx={}
    def face(s,page,font,gid=None):
        # font names repeat across subsets, so resolve them per page
        k=(page,font)
        if k not in s.fx:
            c=[f for f in s.d[page].get_fonts() if f[3].split('+')[-1].startswith(font) or font.startswith(f[3].split('+')[-1][:24])]
            s.fx[k]=[f[0] for f in sorted(c,key=lambda f:f[2]!='Type0')]
        return s.fx[k]
    def ft(s,x):
        if x not in s.faces:
            b=s.d.extract_font(x)[3]
            import io
            s.faces[x]=freetype.Face(io.BytesIO(b)) if b else None
        return s.faces[x]
    def glyphs(s,pn):
        out=[]
        for sp in s.d[pn].get_texttrace():
            col=tuple(sp['color'] or (0,0,0))
            for u,g,o,bb in sp['chars']: out.append(dict(f=sp['font'],u=u,g=g,x=o[0],y=o[1],z=sp['size'],c=col,w=bb[2]-bb[0],sp=u==32 or (u==160),ops=sp['seqno']))
        return out
    def lines(s,pn):
        """[(y,[word,...])]; a word is a list of glyphs"""
        G=[g for g in s.glyphs(pn)]
        def drop(g):
            if s.name=='qunbul': return g['y']<100 or g['y']>753
            return pn==0 and g['y']>690
        G=[g for g in G if not drop(g)]
        L=[]  # keep stream order inside a line
        for g in G:
            for l in L:
                if abs(l[0]-g['y'])<6: l[1].append(g);break
            else: L.append([g['y'],[g]])
        L.sort(key=lambda l:l[0]);res=[]
        for y,gs in L:
            W=[];w=[]
            for g in gs:
                if g['sp']:
                    if w: W.append(w);w=[]
                else: w.append(g)
            if w: W.append(w)
            if W: res.append((y,W))
        return res

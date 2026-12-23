"""Draw source glyphs at any place and size."""
import numpy as np,freetype
_c={}
def bitmap(S,p,g,k,kx=None):
    """alpha, left, top for a glyph at k pixels per point; kx narrows or widens it"""
    kx=kx or k
    xs=S.face(p,g['f']);key=(S.name,tuple(xs),g['f'],g['g'],g['z'],round(k,4),round(kx,4))
    if key in _c: return _c[key]
    r=None
    for x in xs:
        F=S.ft(x)
        if F is None or g['g']>=F.num_glyphs: continue
        F.set_char_size(int(round(g['z']*kx*64)),int(round(g['z']*k*64)),72,72)
        F.load_glyph(g['g'],freetype.FT_LOAD_NO_HINTING|freetype.FT_LOAD_RENDER)
        b=F.glyph.bitmap
        a=np.array(b.buffer,np.uint8).reshape(b.rows,b.pitch)[:,:b.width] if b.rows else np.zeros((0,0),np.uint8)
        r=(a,F.glyph.bitmap_left,F.glyph.bitmap_top)
        if a.size: break
    if r is None: raise ValueError(('no glyph',S.name,p,g['f'],g['g']))
    _c[key]=r;return r
def put(im,S,p,g,x,y,k,col=None,kx=None):
    a,l,t=bitmap(S,p,g,k,kx)
    if not a.size: return
    X=int(round(x))+l;Y=int(round(y))-t;h,w=a.shape
    if X<0 or Y<0 or X+w>im.shape[1] or Y+h>im.shape[0]: raise ValueError(('outside',p,X,Y,w,h))
    al=a[...,None].astype(np.float32)/255;c=np.array([v*255 for v in (col or g['c'])],np.float32)
    R=im[Y:Y+h,X:X+w];im[Y:Y+h,X:X+w]=(R*(1-al)+c*al+.5).astype(np.uint8)

import json,re,base64,io,sys
from PIL import Image
def pages(tag):
    import glob
    out=[]
    for i in range(1,32):
        try: s=open(f'/home/user/a/m/{tag}{i}.js').read()
        except FileNotFoundError: break
        out+=json.loads(s[s.index('['):s.rindex(']')+1])
    return out
def img(P,p): return Image.open(io.BytesIO(base64.b64decode(P[p-1][2]))).convert('RGB')

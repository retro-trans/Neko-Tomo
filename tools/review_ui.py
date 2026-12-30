"""Compare source and rendered controls in manifest order, locally."""
from inspect_ui import decode, root, members, Image, ImageDraw, struct
from pathlib import Path
import json,sys,buttons,contextlib,hashlib

dest=root/"editorial"
def spec(k):
    return json.loads(Path("work/ui/"+k+".en.json").read_text("utf8"))
def controls():
    for group,d in spec("labels").items():
        for key,s in d.items():
            yield f"lyt/{group}.arc",key,s
    for key,s in spec("standalone").items():
        yield f"lytTexture/{key}.bclim",key,s

def sheets():
    dest.mkdir(parents=True, exist_ok=True)
    with contextlib.redirect_stdout(sys.stderr):
        targets=dict(buttons.changes(root))
    last=None; page=-1; y=2000
    for i,(path,k,s) in enumerate(controls()):
        if last!=path:
            last=path
            src=(root/path).read_bytes()
            dst=targets[path]
            def index(b):
                return {f[:-6]:b[x:x+n] for _,f,x,n in members(b) if f.endswith(".bclim")} if path.endswith(".arc") else {k:b}
            a,b=index(src),index(dst)
        w,h,fmt=struct.unpack_from("<HHI",a[k],len(a[k])-12)
        pair=[decode(r[k][:-40],w,h,fmt) for r in (a,b)]
        for im in pair:im.thumbnail((390,250))
        w,h=pair[0].size
        if y+h+4>1600:
            if page>=0:out.crop((0,0,1670,max(y,prev))).save(dest/f"ui{page}.png")
            page+=1;prev=y=0
            out=Image.new("RGB",(1670,1610),"#99b4c3")
            draw=ImageDraw.Draw(out)
            print(page,i)
        x=835 if prev else 0
        if not prev and y+h>790:
            prev=y;y=0;x=835
        draw.text((x+2,y),str(i),fill="black")
        for col,im in enumerate(pair):out.paste(im,(x+33+col*398,y),im)
        y+=max(h,13)+4
        if prev and y>790:
            out.crop((0,0,1670,max(y,prev))).save(dest/f"ui{page}.png")
            y=2000;prev=0
            page+=1
            out=Image.new("RGB",(1670,1610),"#99b4c3")
            draw=ImageDraw.Draw(out)
            print(page,i+1)
            y=0
    out.crop((0,0,1670,max(y,prev))).save(dest/f"ui{page}.png")

if __name__=="__main__":sheets()

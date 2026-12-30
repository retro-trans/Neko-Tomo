"""Record a completed bilingual review, with before/after hashes and fit checks."""
from editorial import *
from neko import enc
import os
plan=json.load(sys.stdin)
base=load()
font=(root/'lyt/3ds_font.arc').read_bytes()
pos=font.index(b'CWDH')+16
def width(s):
    s=re.sub(r'\{636f6c31[0-9a-f]{8}\}', '',s).replace("{icon8613}","♪")
    s=re.sub(r'\{[^}]+\}',"MMMMMM",s)
    return sum(5 if c==' ' else font[pos+3*(ord(c)-32)+1]+1 if 32<=ord(c)<=126 else 16 for c in s)
def target(p):
    return tbl.folder/(p[7:-4]+".json") if p.startswith("binary/") else en/(Path(p).stem+".json")
def atomic(path,text):
    path.parent.mkdir(exist_ok=True,parents=True)
    f=path.with_suffix(".new")
    f.write_text(text,"utf8");f.replace(path)
def unshort(s):
    s=re.sub(r'\{([0-9a-f]{2})\}',r'{rept\1}',s)
    return s.replace("@","{636f6c315d3019ff}").replace("^","{636f6c31ff0000ff}").replace("❤","{icon8613}").replace("/","\n")
def safe(i,e):
    uid,sp,jp,old,state=base[i]
    p,k=uid.split("#")
    if p.startswith("binary/"):
        assert re.findall(r"\{[^}]+\}",old)==re.findall(r"\{[^}]+\}",e)
        tbl.checked_value(p[7:-4], k, re.sub(r"\{\d+\}", "<tag>", jp), e)
        return
    assert re.findall(r"\{[^}]+\}",old)==re.findall(r"\{[^}]+\}",e),(uid,old,e)
    assert all(c in "\n♪☆" or 32<=ord(c)<=126 for c in e)
    if p=="systemtext.bin":
        assert len(re.sub(r"\{63.*?\}|\n","",e))<=72,(uid,e)
    else:
        assert display_length(e)<=49 and len(e.splitlines())<=2,(uid,e,display_length(e))
    mx=max(map(width,e.split("\n")))
    assert mx<=(190 if "." in k else 300),(uid,e,mx)
    return mx
start=plan['start'];stop=start+plan['count']
edits=plan['edits']
docs=Path("docs/editorial")
path=docs/f"{start:05d}-{stop-1:05d}.json"
files={};seen=set();result=[]
previous=None
if plan.get("amend"):
    previous=json.loads(path.read_text("utf8"))
    assert previous["examined"]==plan["count"]==len(previous["rows"])
    assert tuple(previous["stages"])==stages
    plan["notes"]=previous["decisions"]+" "+plan["notes"]
else:
    assert not path.exists(),path
for i in range(start,stop):
    uid,sp,jp,old,state=base[i];p,k=uid.split("#")
    f=target(p)
    if f not in files:files[f]=[json.loads(f.read_text('utf8')),False]
    note=""
    if previous:
        old=files[f][0][k]
        a,b,c,note=previous["rows"][i-start]
        assert (uid,digest(jp),digest(old))==(a,b,c),uid
    code=str(i)
    if code in edits:
        s,note=edits[code];s=unshort(s) if not p.startswith("binary/") else s.replace("/", "\n");seen.add(code)
        assert s!=old
        pixels=safe(i,s)
        print(i,uid,repr(s),pixels)
    else:s=old
    if plan.get("preview") and not code in edits: print(i,short(s))
    assert files[f][0][k] in (old,s),uid
    files[f][0][k]=s
    if s!=old:files[f][1]=True
    result.append([uid,digest(jp),digest(s),note])
assert set(edits)==seen,set(edits)-seen
print("examined",len(result),"edited",len(edits),path)
if "--write" in sys.argv:
    for file,(d,change) in files.items():
        if change:atomic(file,json.dumps(d,ensure_ascii=False,indent=2)+"\n")
    atomic(path,json.dumps(dict(examined=len(result),stages=stages,decisions=plan["notes"],rows=result),indent=1)+"\n")


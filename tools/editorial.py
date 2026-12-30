"""Scene-order review data. Approvals are tied to both texts."""
from pathlib import Path
import csv, json, re, hashlib, sys
import tables_utf8 as tbl
from neko import root,en,expand,display_length
work=Path("work/source/editorial")
file=work/"baseline.jsonl"
stages=("accuracy","editorial","proofread")

def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def decisions():
    approved={}
    for path in sorted(Path("docs/editorial").glob("*.json")):
        rec=json.loads(path.read_text("utf8"))
        assert tuple(rec["stages"])==stages and len(rec["rows"])==rec["examined"],path
        for uid,j,e,note in rec["rows"]:
            assert uid not in approved,uid
            approved[uid]=(j,e)
    return approved

def apply_decision(d,row,source):
    if source is not None and d.get(row["id"])==(digest(source),row["translation_sha256"]):
        row.update(dict.fromkeys(stages,"reviewed"))

def progress():
    d=decisions()
    files={}
    done=edits=0
    for uid,sp,j,e,_ in load():
        if uid not in d:continue
        p,k=uid.split("#")
        f=tbl.folder/(p[7:-4]+".json") if p.startswith("binary/") else en/(Path(p).stem+".json")
        if f not in files:files[f]=json.loads(f.read_text("utf8"))
        t=files[f][k]
        row=dict(id=uid,translation_sha256=digest(t))
        apply_decision(d,row,j)
        assert all(row.get(s)=="reviewed" for s in stages),uid
        done+=1
        edits+=t!=e
    assert done==len(d)
    print(done,"reviewed,",edits,"revised")
def dataset():
    track={r["id"]:r for r in csv.DictReader(open("docs/review.csv",encoding="utf8"))}
    for line in (root/"index.jsonl").open(encoding="utf8"):
        r=json.loads(line)
        t=track[r["id"]]
        assert r["sha256"]==t["source_sha256"] and digest(r["en"])==t["translation_sha256"]
        yield [r["id"],r["speaker"],r["jp"],r["en"],t["proofread"]]
    for key,n in tbl.specs.items():
        rows=tbl.parse((root/"binary"/(key+".bin")).read_bytes(),n)
        d=json.loads((tbl.folder/(key+".json")).read_text("utf8"))
        for i,(s,m) in enumerate(rows):
            if not s:continue
            uid=f"binary/{key}.bin#{i}"
            t=track[uid]
            v=d[str(i)]
            assert digest(v)==t["translation_sha256"]
            tags=iter(range(100))
            yield [uid,None,re.sub("<[^>]+>",lambda m:"{"+str(next(tags))+"}",s),v,t["proofread"]]
def load():
    return [json.loads(l) for l in file.open(encoding="utf8")]
def short(s):
    return re.sub(r"\{rept(\w\w)\}",r"{\1}",re.sub(r"\{636f6c31\w+\}","",s)).replace("\n","/").replace("{icon8613}","❤")
def listing(data,start,size,kind):
    last=None
    for i in range(start,min(start+size,len(data))):
        uid,sp,j,e,state=data[i]
        name,k=uid.split("#")
        if name!=last:print(name);last=name
        print(i,k,str(sp if sp!=None else "-"),short(j) if kind=="pair" else "",short(e))
def init():
    a=list(dataset())
    print(len(a),a[0],a[-1])
    if "--write" in sys.argv:
        work.mkdir(parents=True,exist_ok=True)
        with file.open("x",encoding="utf8") as f:
            for r in a:f.write(json.dumps(r,ensure_ascii=False)+"\n")

if __name__=="__main__":
    if sys.argv[1]=="init":init()
    elif sys.argv[1]=="progress":progress()
    else:listing(load(),int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else "pair")

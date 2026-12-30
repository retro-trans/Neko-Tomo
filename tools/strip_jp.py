from pathlib import Path
import json, sys, re

for src in Path("work/translation/en").rglob("*.json"):
    if src.name.endswith(".en.json"):
        continue
    rows = json.loads(src.read_text("utf8"))
    assert all(
        re.fullmatch(r"\d+(?:\.\d+)?", k)
        and isinstance(v, str)
        and not re.search("[ぁ-ヿ一-龯]", v)
        for k, v in rows.items()
    )
    dst = src.with_suffix(".en.json")
    print(dst, len(rows), next(iter(rows.items())))
    if "--write" in sys.argv:
        clean = json.dumps(rows, ensure_ascii=False, indent=2) + "\n"
        if not dst.exists() or dst.read_text("utf8") != clean:
            dst.write_text(clean, "utf8")

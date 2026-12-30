"""Run after audit and strip_jp to verify the actual local mod archive."""

from neko import en, out, title, zipfile, hashlib, json, re
from collections import Counter
from pathlib import Path
import csv


def verify():
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        files = z.namelist()
        assert len(set(files)) == len(files)
        locked = json.loads(Path("work/glossary/source-hashes.json").read_text("utf8"))
        assert set(files) == set(locked) | {
            title.split("/")[0] + "/exefs/code.ips"
        }
        for name in files:
            if name.startswith(title + "script/") or name == title + "systemtext.bin":
                data = z.read(name)
                for start in [0, 1]:
                    assert not re.search(
                        "[ぁ-んァ-ヶー]{3,}",
                        data[start:].decode("utf-16-le", "replace"),
                    ), name
        print("Verified ZIP members", len(files))
    count = 0
    for src in en.rglob("*.json"):
        if src.name.endswith(".en.json"):
            continue
        data = json.loads(src.read_text("utf8"))
        assert data == json.loads(src.with_suffix(".en.json").read_text("utf8")), src
        count += len(data)
    with Path("docs/review.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    assert all(r["readback"] == "matched" for r in rows)
    assert len(rows) == len({r["id"] for r in rows})
    print("English export fields", count)
    assert len(rows) == 57076
    for stage in ("accuracy", "editorial", "proofread"):
        print(stage, Counter(r[stage] for r in rows))
        assert all(r[stage] == "reviewed" for r in rows), stage
    print("ZIP SHA-256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    verify()

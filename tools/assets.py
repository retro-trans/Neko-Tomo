"""Index DARC members and candidate text in other data (local only)."""

from neko import *
from pyctr.type.exefs import decompress_code
import csv


def members(b):
    assert b[:4] == b"darc"
    base = struct.unpack_from("<I", b, 16)[0]
    n = struct.unpack_from("<I", b, base + 8)[0]
    for i in range(n):
        a, x, size = struct.unpack_from("<III", b, base + i * 12)
        if a >> 24:
            continue
        p = base + 12 * n + a
        e = p
        while e + 2 <= len(b) and b[e : e + 2] != bytes(2):
            e += 2
        assert e < len(b) and x + size <= len(b)
        yield i, b[p:e].decode(enc), x, size


def scan():
    summary = collections.Counter()
    with open("work/assets.csv", "w", encoding="utf8", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(
            ["archive", "id", "name", "offset", "size", "width", "height", "format"]
        )
        for f in (root / "lyt").rglob("*.arc"):
            b = f.read_bytes()
            if b[:4] != b"darc":
                summary["unresolved"] += 1
                w.writerow([f.name, None, "unknown", 0, len(b)])
                continue
            for i, name, x, size in members(b):
                summary[Path(name).suffix] += 1
                img = (
                    struct.unpack_from("<HHI", b, x + size - 12)
                    if name.endswith(".bclim")
                    else []
                )
                w.writerow([f.relative_to(root), i, name, x, size, *img])
    print(summary)
    with next(Path(".").glob("*.3ds")).open("rb") as f:
        f.seek(0x6E00)
        code = decompress_code(f.read(0x26FD54))
    with open("work/candidates.jsonl", "w", encoding="utf8") as dst:
        for file in [None, *root.glob("*.bin"), *(root / "binary").rglob("*.bin")]:
            if file and file.name == "systemtext.bin":
                continue
            b = file.read_bytes() if file else code
            for codec, pattern in [
                ("utf8", rb"(?:[\xe3-\xe9][\x80-\xbf]{2}){2,}"),
                (enc, rb"(?:[\x41-\xff]\x30){2,}"),
            ]:
                for m in re.finditer(pattern, b):
                    s = m[0].decode(codec, errors="replace")
                    if re.search("[ぁ-ヿ一-龯]", s):
                        dst.write(
                            json.dumps(
                                [str(file or ".code"), m.start(), codec, s],
                                ensure_ascii=False,
                            )
                            + "\n"
                        )


if __name__ == "__main__":
    scan()

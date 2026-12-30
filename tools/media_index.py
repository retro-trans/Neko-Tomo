"""Compare scene cues by native command ID. Inventory separate audio resources."""

import csv
from neko import root, title, out, zipfile, chunks, unpack
from pathlib import Path


def inventory():
    rows = []
    with zipfile.ZipFile(out) as z:
        for path in sorted((root / "script/movie").glob("*.bin")):
            key = path.relative_to(root).as_posix()
            orig = path.read_bytes()
            patched = z.read(title + key) if title + key in z.namelist() else orig
            src, dst = chunks(orig), chunks(patched)
            ids = unpack(orig)
            assert ids.keys() == unpack(patched).keys()
            changed = {int(k.split(".")[0]) for k in ids}
            for index, (a, b) in enumerate(zip(src, dst, strict=True)):
                assert a[2:6] == b[2:6]
                if index not in changed:
                    assert a == b
            rows.append([key, "script", len(ids), " ".join(ids), "native sequence"])
    for name in ("voice", "stream", "sound.bcsar"):
        folder = root / name
        for path in sorted(folder.rglob("*")) if folder.is_dir() else [folder]:
            if path.is_file():
                rows.append(
                    [path.relative_to(root).as_posix(), name, "", "", "original audio"]
                )
    with Path("docs/media.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "type", "fields", "cue_ids", "playback"])
        writer.writerows(rows)
    print(len(rows), "entries", sum(r[2] or 0 for r in rows), "scene fields")


if __name__ == "__main__":
    inventory()

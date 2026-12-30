from pathlib import Path
import struct, hashlib, sys

root = Path("work/source")
with next(Path(".").glob("*.3ds")).open("rb") as f:
    if (
        hashlib.file_digest(f, "sha256").hexdigest()
        != "aeb4d2a64cd784dc874821ead2afa3e725ca3b429e60a0c525f8123b90fadd38"
    ):
        raise ValueError("Expected the verified Japanese Rev 1 image")
    f.seek(0x2A5000)
    h = f.read(0x9C160)
    _, _, _, d, _, _, _, a, n, b = struct.unpack_from("<10I", h)
    paths = {}

    def directory(i):
        if i in paths:
            return paths[i]
        p, _, _, _, _, l = struct.unpack_from("<6I", h, d + i)
        paths[i] = (
            directory(p) / h[d + i + 24 : d + i + 24 + l].decode("utf16") if i else root
        )
        return paths[i]

    i = 0
    while i < n:
        p, _, o, s, _, l = struct.unpack_from("<IIQQII", h, a + i)
        path = directory(p) / h[a + i + 32 : a + i + 32 + l].decode("utf16")
        if "--write" in sys.argv:
            path.parent.mkdir(parents=True, exist_ok=True)
            f.seek(0x2A5000 + b + o)
            data = f.read(s)
            assert len(data) == s
            path.write_bytes(data)
        elif "--verify" in sys.argv:
            f.seek(0x2A5000 + b + o)
            assert path.read_bytes() == f.read(s), path
        print(path, s, 0x2A5000 + b + o, sep="\t")
        i += (32 + l + 3) & ~3

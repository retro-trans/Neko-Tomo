"""Copy an Azahar English test save and shorten exact unterminated defaults."""
import json
import sys
from pathlib import Path


def repair(src, dest):
    data = bytearray(src.read_bytes())
    if len(data) != 50568:
        raise ValueError("Unexpected Rev 1 save_00.dat size")
    pairs = json.loads(Path(__file__).with_name("legacy_defaults.json").read_text("utf8"))
    changed = 0
    for index, (old, new) in pairs.items():
        word = old.encode("utf-16-le")
        replacement = new.encode("utf-16-le")
        assert len(word) in (22, 24) and len(replacement) <= 20
        for slot in range(3):
            start = 6466 + int(index) * 168 + slot * 56
            # Check both fields and all padding. Leave flags and custom words alone.
            if data[start:start+54] != word[:22] + word.ljust(32, b"\0"):
                continue
            data[start:start+54] = replacement.ljust(22, b"\0") + replacement.ljust(32, b"\0")
            changed += 1
    if not changed:
        raise ValueError("No matching old defaults. No output written.")
    with dest.open("xb") as stream:
        stream.write(data)
    print("Replaced", changed, "default slots in", dest)


if __name__ == "__main__":
    repair(Path(sys.argv[1]), Path(sys.argv[2]))

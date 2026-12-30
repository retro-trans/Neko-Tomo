"""Repack the scrolling credits, leaving all referenced panes and animations intact."""

from pathlib import Path
import struct, json
from assets import members


def translate(layout, mapping):
    header = struct.unpack_from("<H", layout, 6)[0]
    out = bytearray(layout[:header])
    pos = header
    index = 0
    while pos < len(layout):
        size = struct.unpack_from("<I", layout, pos + 4)[0]
        assert size >= 8 and size % 4 == 0
        section = bytearray(layout[pos : pos + size])
        pos += size
        if section[:4] == b"txt1":
            lim, n = struct.unpack_from("<HH", section, 76)
            offset = struct.unpack_from("<I", section, 88)[0]
            assert lim == n and offset == 116 and (offset + n + 3) // 4 * 4 == size
            src = section[offset : offset + n - 2].decode("utf-16-le")
            if str(index) in mapping:
                t = mapping[str(index)]
                assert t.count("\n") == src.count("\n") and "\0" not in t
                data = t.encode("utf-16-le") + bytes(2)
                section = section[:offset] + data + bytes(-len(data) % 4)
                struct.pack_into("<HH", section, 76, len(data), len(data))
                struct.pack_into("<I", section, 4, len(section))
                # Preserve vertical spacing while fitting narrow credit columns.
                width = struct.unpack_from("<f", section, 68)[0]
                advance = struct.unpack_from("<f", section, 100)[0]
                max_width = max(
                    sum(0.63 if ord(c) < 128 else 1 for c in line)
                    for line in t.splitlines()
                )
                struct.pack_into(
                    "<f", section, 100, min(advance, (width - 6) / max_width)
                )
            index += 1
        out += section
    assert pos == len(layout) and index == 68
    struct.pack_into("<I", out, 12, len(out))
    return bytes(out)


def rebuild(raw):
    spec = json.loads(Path("work/ui/credits.en.json").read_text("utf8"))
    entries = list(members(raw))
    i, name, start, n = entries[0]
    assert name == "staff_rool.bclyt"
    layout = raw[start : start + n]
    assert translate(layout, {}) == layout
    result = translate(layout, spec)
    assert translate(result, spec) == result
    shift = max(0, (len(result) - n + 127) // 128 * 128)
    out = bytearray(
        raw[:start] + result + bytes(n + shift - len(result)) + raw[start + n :]
    )
    base = struct.unpack_from("<I", raw, 16)[0]
    struct.pack_into("<I", out, 12, len(out))
    struct.pack_into("<I", out, base + i * 12 + 8, len(result))
    for j, key, x, m in entries[1:]:
        struct.pack_into("<I", out, base + j * 12 + 4, x + shift)
    for (j, key, x, m), (a, b, y, k) in zip(entries, members(out), strict=True):
        assert (j, key) == (a, b)
        assert out[y : y + k] == (result if j == i else raw[x : x + m])
    print("credits", len(spec), "archive growth", shift)
    return bytes(out)


if __name__ == "__main__":
    rebuild(Path("work/source/lyt/staff_rool.arc").read_bytes())

from pathlib import Path
import struct, re, json, hashlib, zipfile, sys, collections

root = Path("work/source")
en = Path("work/translation/en")
out = Path("work/output/NekoTomo-0.2.7.zip")
title = "00040000001D0B00/romfs/"
enc = "utf-16le"


def chunks(b):
    n = struct.unpack_from("<I", b)[0]
    p = struct.unpack_from(f"<{n}I", b, 4) + (len(b),)
    assert p[0] == 4 + n * 4 and all(x <= y for x, y in zip(p, p[1:]))
    return [b[x:y] for x, y in zip(p, p[1:])]


def join(parts):
    pos = 4 + 4 * len(parts)
    offsets = []
    for part in parts:
        offsets.append(pos)
        pos += len(part)
    return struct.pack(f"<{len(parts)+1}I", len(parts), *offsets) + b"".join(parts)


def fields(z, i):
    op = z[2:6]
    if op in (b"act2", b"acth"):
        a = 13 + z[12] if op == b"act2" else 11
        # Earlier talk prototypes place a mandatory color command two
        # bytes earlier. Keep the entire prefix outside the editable span.
        if op == b"acth" and z[9:11] == b"\x0b\0":
            assert z[11:15] == b"col1"
            a = 19
        assert z.endswith(b"\0\0") and (len(z) - a) % 2 == 0
        yield str(i), a, len(z) - 2
    if op in (b"mnit", b"iprt", b"setn"):
        # Two slot bytes precede the stored answer. Exclude dynamic name
        # references, silent names and anonymous speaker markers.
        a = 8 if op == b"mnit" else 6
        assert z.endswith(bytes(2)) and len(z) % 2 == 0
        if z[a:-2] and not (op == b"setn" and
                            (z[a:a+2] == b"\x0b\0" or z[a:-2] == "???".encode(enc))):
            yield str(i), a, len(z) - 2
    if op in (b"selc", b"asel", b"qsel"):
        stride = 4 if op == b"asel" else 3
        a = 7
        for k in range(z[6]):
            x = a
            while x < len(z) and z[x : x + 2] != b"\0\0":
                x += 2
            assert x + stride <= len(z)
            yield f"{i}.{k}", a, x
            a = x + stride
        assert a == len(z)


def unpack(b):
    ts = {}
    for i, z in enumerate(chunks(b)):
        for key, a, x in fields(z, i):
            ts[key] = z[a:x].decode(enc)
    return ts


def rewrite(b, t):
    parts = chunks(b)
    for i, z in enumerate(parts):
        for key, a, x in reversed(list(fields(z, i))):
            if key in t:
                z = z[:a] + t[key].encode(enc) + z[x:]
        parts[i] = z
    return join(parts)


def tokens(s):
    return re.findall(r"\{[^}]+\}", s)


def visible(s):
    s = s.replace(chr(0x8613), "{icon8613}")

    def sub(m):
        x = m.group(1).encode(enc)
        return "{" + (x.decode("ascii") if x.isalnum() else x.hex()) + "}"

    return re.sub(
        "\x0b("
        + "|".join(
            re.escape(k.decode(enc)) + "." * n
            for k, n in [
                (b"rept", 1),
                (b"col1", 2),
                (b"reti", 2),
                (b"rstr", 0),
                (b"numb", 0),
                (b"rscs", 0),
                (b"rsds", 0),
                (b"rst2", 0),
                (b"dflt", 0),
            ]
        )
        + ")",
        sub,
        s,
        flags=re.S,
    )


def expand(s, orig):
    assert tokens(s) == tokens(visible(orig)), (s, visible(orig))

    def sub(m):
        token = m[1]
        if token == "icon8613":
            return chr(0x8613)
        data = (
            bytes.fromhex(token) if re.fullmatch("[0-9a-f]+", token) else token.encode()
        )
        return "\x0b" + data.decode(enc)

    return re.sub(r"\{([^}]+)\}", sub, s)


def system(b):
    n = struct.unpack_from("<I", b)[0]
    ptrs = struct.unpack_from(f"<{n}i", b, 4)
    valid = [(i, x) for i, x in enumerate(ptrs) if x != -1] + [(n, len(b))]
    rows = {}
    for (i, x), (_, y) in zip(valid, valid[1:]):
        assert 4 + n * 4 <= x < y and b[y - 2 : y] == bytes(2)
        rows[str(i)] = b[x : y - 2].decode(enc)
    return rows


def sysbuild(rows):
    b = bytearray(struct.pack("<I", 1074) + bytes([255]) * 4296)
    for i, v in rows.items():
        struct.pack_into("<I", b, 4 + int(i) * 4, len(b))
        b += v.encode(enc) + bytes(2)
    return bytes(b)


def tables():
    b = (root / "systemtext.bin").read_bytes()
    t = json.loads((en / "systemtext.json").read_text("utf8"))
    orig = system(b)
    assert sysbuild(orig) == b
    for key, v in t.items():
        if 200 <= int(key) <= 223:
            assert len(v.replace("{icon8613}", "x")) <= 16, (key, v)
        assert len(re.sub(r"\{63.*?\}|\n", "", v)) <= 72, key
    new = orig | {k: expand(v, orig[k]) for k, v in t.items()}
    out = sysbuild(new)
    assert system(out) == new
    print("system", len(t), len(new), len(out))
    data = {title + "systemtext.bin": out}
    name = "binary/script_present_table.bin"
    b = (root / name).read_bytes()
    assert b[2:26].decode() == "ささみスティック"
    data[title + name] = b[:2] + b"Chicken Stick" + b[26:]
    return data


def source_lock(files):
    path = Path("work/glossary/source-hashes.json")
    previous = json.loads(path.read_text("utf8")) if path.exists() else {}
    current = {
        k: hashlib.sha256((root / k[len(title) :]).read_bytes()).hexdigest()
        for k in files
        if k.startswith(title)
    }
    for k, v in previous.items():
        if current.get(k) != v:
            raise ValueError("Review changed or missing source: " + k)
    if "--write" in sys.argv:
        path.write_text(json.dumps(current, indent=2), "utf8")


def display_length(v):
    # Color changes have no glyphs. A heart occupies one UTF-16 code unit.
    v = re.sub(r"\{636f6c31[0-9a-f]{8}\}|\n", "", v.replace("{icon8613}", "x"))
    return len(re.sub(r"\{(?:rept..|rstr|rst2|dflt|72657469[0-9a-f]{8})\}", "X" * 12, v))


def build():
    font = bytearray((root / "lyt/3ds_font.arc").read_bytes())
    first = font.index(b"CWDH") + 16
    widths = []
    for k in range(95):
        pos = first + k * 3
        width = font[pos + 1]
        font[pos] = 0
        font[pos + 2] = width + 3 if width else 6
        widths.append(width + 1 if width else 5)
    files = {title + "lyt/3ds_font.arc": bytes(font)}
    from vwf import patch

    files[title.split("/")[0] + "/exefs/code.ips"] = patch(widths)
    files.update(tables())
    import tables_utf8

    files.update({title + name: b for name, b in tables_utf8.changes(root)})
    from buttons import changes

    files.update({title + name: data for name, data in changes(root)})
    scripts = {f.stem: f for f in (root / "script").rglob("*.bin")}
    for src in sorted(en.glob("*.json")):
        if src.stem == "systemtext" or src.name.endswith(".en.json"):
            continue
        f = scripts[src.stem]
        b = f.read_bytes()
        original = unpack(b)
        t = json.loads(src.read_text("utf8"))
        for k, v in t.items():
            assert all(c in "\n♪☆" or 32 <= ord(c) <= 126 for c in v), (k, v)
            assert (
                display_length(v)
                <= 49
                and len(v.split("\n")) <= 2
            ), (k, v)
            displayed = re.sub(r"\{636f6c31[0-9a-f]{8}\}", "", v)
            for line in displayed.replace("{icon8613}", "♪").split("\n"):
                w = sum(
                    widths[ord(c) - 32] if 32 <= ord(c) <= 126 else 16
                    for c in re.sub(r"\{.*?\}", "MMMMMM", line)
                )
                if w > (190 if "." in k else 300):
                    print("width", src.stem, k, w, line)
        t = {k: expand(v, original[k]) for k, v in t.items()}
        assert t.keys() <= original.keys()
        assert rewrite(b, original) == b
        patched = rewrite(b, t)
        assert unpack(patched) == original | t
        print(f, len(t), len(original), len(b), len(patched), list(t.items())[:2])
        files[title + f.relative_to(root).as_posix()] = patched
    source_lock(files)
    if "--write" in sys.argv:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for name, b in files.items():
                info = zipfile.ZipInfo(name)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, b)
        with zipfile.ZipFile(out) as z:
            assert {k: z.read(k) for k in z.namelist()} == files


if __name__ == "__main__":
    build()

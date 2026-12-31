"""Rebuild a local, decrypted Japanese Rev 1 CCI for Azahar from the mod ZIP."""
import hashlib
import struct
from pathlib import Path
from zipfile import ZipFile

from pyctr.type.exefs import decompress_code
from neko import out, title

SOURCE = "aeb4d2a64cd784dc874821ead2afa3e725ca3b429e60a0c525f8123b90fadd38"
TARGET = Path("work/output/NekoTomo-English-v0.8.0.cci")


def sha(data):
    return hashlib.sha256(data).digest()


def pad(data, n=4096):
    return data + bytes(-len(data) % n)


def patch_code(src, ips):
    # Keep unchanged backwards-LZ groups verbatim. Replace groups whose
    # literals or references changed with literal runs, ending on a group boundary.
    clean = decompress_code(src)
    code = bytearray(clean)
    assert ips.startswith(b"PATCH") and ips.endswith(b"EOF")
    pos = 5
    while pos < len(ips) - 3:
        at = int.from_bytes(ips[pos:pos+3], "big")
        size = int.from_bytes(ips[pos+3:pos+5], "big")
        assert size and at + size <= len(code)
        code[at:at+size] = ips[pos+5:pos+5+size]
        pos += 5 + size
    assert pos == len(ips) - 3
    footer = struct.unpack_from("<I", src, len(src)-8)[0]
    base = len(src) - (footer & 0xffffff)
    cur = len(src) - (footer >> 24)
    end = len(code)
    stream = bytearray()
    pending = None
    while cur > base:
        old = cur
        cur -= 1
        flags = src[cur]
        high = end
        dirty = False
        for i in range(7, -1, -1):
            if cur <= base:
                break
            if flags & (1 << i):
                cur -= 2
                ref = struct.unpack_from("<H", src, cur)[0]
                length, delta = (ref >> 12) + 3, (ref & 4095) + 3
                dirty |= code[end-length:end] != code[end-length+delta:end+delta]
                end -= length
            else:
                cur -= 1
                end -= 1
                dirty |= code[end] != src[cur]
        if dirty and pending is None:
            pending = high
        if pending is None:
            stream.extend(src[cur:old][::-1])
        elif (pending - end) % 8 == 0 or cur == base:
            for top in range(pending, end, -8):
                stream.append(0)
                stream.extend(code[max(end, top-8):top][::-1])
            pending = None
    assert cur == end == base
    raw = bytes(code[:base]) + stream[::-1]
    extra = (-len(raw)) % 4
    total = len(raw) + extra + 8
    packed = raw + b"\xff"*extra + struct.pack("<II", ((8+extra)<<24) | (total-base), len(code)-total)
    assert decompress_code(packed) == code
    return packed


def exefs(old, ips):
    head = bytearray(old[:512])
    body = bytearray()
    for i in range(3):
        off, size = struct.unpack_from("<II", old, 16*i+8)
        data = old[512+off:512+off+size]
        idx = 480-32*i
        assert head[idx:idx+32] == sha(data)
        if i == 0:
            data = patch_code(data, ips)
        struct.pack_into("<II", head, 16*i+8, len(body), len(data))
        head[idx:idx+32] = sha(data)
        body.extend(pad(data, 512))
    return pad(head + body)


def hashes(data):
    view = memoryview(data)
    return b"".join(sha(view[i:i+4096]) for i in range(0,len(view),4096))


def romfs(old, mod):
    hdr = bytearray(old[:96])
    assert hdr[:4] == b"IVFC"
    _, size, shift = struct.unpack_from("<QQI", hdr, 60)
    assert shift == 12
    old = memoryview(old)[4096:4096+size]
    _, _, _, dirs, _, _, _, files, length, start = struct.unpack_from("<10I",old)
    data = bytearray(old[:start])
    paths = {0:""}
    def folder(i):
        if i not in paths:
            parent, *_, n = struct.unpack_from("<6I",old,dirs+i)
            off = dirs+i+24
            paths[i] = folder(parent)+bytes(old[off:off+n]).decode("utf-16le")+"/"
        return paths[i]
    i = 0
    used = set()
    while i < length:
        pos = files+i
        parent, _, off, n, _, count = struct.unpack_from("<IIQQII",old,pos)
        name = title + folder(parent) + bytes(old[pos+32:pos+32+count]).decode("utf-16le")
        if name in mod.NameToInfo:
            value = mod.read(name)
            used.add(name)
        else:
            value = old[start+off:start+off+n]
        data.extend(bytes(-len(data)%16))
        struct.pack_into("<QQ", data, pos+8, len(data)-start, len(value))
        data.extend(value)
        i += (32+count+3)&~3
    assert used == {name for name in mod.namelist() if name.startswith(title)}
    level3 = pad(data)
    h2 = hashes(level3)
    h1 = hashes(pad(h2))
    master = hashes(pad(h1))
    struct.pack_into("<I", hdr, 8, len(master))
    offset = 0
    for i, level in enumerate([h1,h2,data]):
        struct.pack_into("<QQ", hdr, 12+24*i, offset, len(level))
        offset += (len(level)+4095)&~4095
    assert len(hdr)+len(master)<=512
    return pad(hdr+master)+level3+pad(h1)+pad(h2)


def build():
    src = next(Path(".").glob("*.3ds")).read_bytes()
    assert sha(src).hex()==SOURCE
    head = bytearray(src[:0x6c00])
    with ZipFile(out) as mod:
        exe = exefs(src[0x6c00:0x2a4000],mod.read(title.split("/")[0]+"/exefs/code.ips"))
        rom = romfs(memoryview(src)[0x2a4000:],mod)
    # ExeFS starts at 0x6c00. Align RomFS to a global 4 KiB boundary.
    exe = exe + bytes(-(0x6c00+len(exe))%4096)
    tail = 0x1acce000
    delta = len(head)+len(exe)+len(rom)-tail
    assert delta%512==0
    struct.pack_into("<I",head,0x41a4,len(exe)//512)
    struct.pack_into("<II",head,0x41b0,(0x2c00+len(exe))//512,len(rom)//512)
    head[0x41c0:0x41e0] = sha(exe[:512])
    head[0x41e0:0x4200] = sha(rom[:512])
    total = (tail+delta-0x4000)//512
    struct.pack_into("<I",head,0x4104,total)
    struct.pack_into("<I",head,0x124,total)
    head[0x1100:0x1200] = head[0x4100:0x4200]
    last = 0
    for i in (1,6,7):
        at = 0x120+i*8
        off,n = struct.unpack_from("<II",head,at)
        struct.pack_into("<I",head,at,off+delta//512)
        last = (off+n)*512
    assert last+delta <= len(src)
    result = head+exe+rom+src[tail:last]+bytes([255])*(len(src)-last-delta)
    assert len(result)==len(src)
    assert sha(result).hex() == "037ea545c5946a245e368bb3708fd46b10d36d318baa421ac96bccab818cf08f"
    TARGET.write_bytes(result)
    print(TARGET,len(result),sha(result).hex(),delta)


if __name__ == "__main__":
    build()

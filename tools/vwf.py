import struct
import hashlib, json, re
from pathlib import Path
from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
from pyctr.type.exefs import decompress_code


def literals(code):
    data = json.loads(Path("work/ui/literals.en.json").read_text("utf8"))
    for key, (expected, text) in data.items():
        p = int(key, 16)
        end = p
        while end < p + 128 and code[end : end + 2] != bytes(2):
            end += 2
        src = code[p:end]
        assert end < p + 128 and hashlib.sha256(src).hexdigest() == expected
        assert text.isascii() and "\0" not in text
        assert re.findall("%..", src.decode("utf-16-le")) == re.findall("%..", text)
        b = text.encode("utf-16-le")
        assert len(b) <= len(src)
        yield 0x100000 + p, b.ljust(len(src), bytes(1))


def patch(widths):
    with next(Path(".").glob("*.3ds")).open("rb") as f:
        f.seek(0x6E00)
        code = bytearray(decompress_code(f.read(0x26FD54)))
    clean = code.copy()
    assert code[0x1E29DC:0x1E29E0] == bytes.fromhex("fc0094e5")
    assert not any(code[0x3644CC:0x365000])
    asm = Ks(KS_ARCH_ARM, KS_MODE_ARM)

    def arm(addr, s):
        return bytes(asm.asm(s, addr)[0])

    # Horizontal text pane after position store. Keep r1 (index), s0 (Z), r12 and LR.
    body = arm(
        0x464500,
        """
 ldr r2,[r0,#0xd4]
 cmp r2,#0
 beq original
 ldrh r2,[r2]
 sub r2,r2,#32
 cmp r2,#94
 bhi original
 movw r3,#0x4600
 movt r3,#0x46
 ldrb r2,[r3,r2]
 ldrsh r3,[r5,#0xa2]
 add r3,r3,r2
 strh r3,[r5,#0xa2]
 sub r2,r2,#16
 vmov s1,r2
 vcvt.f32.s32 s1,s1
 vmov.f32 s3,#0.5
 vmla.f32 s2,s1,s3
 vstr s2,[r10]
 b #0x2e2ac8
 original:
 ldr r0,[r4,#0xfc]
 b #0x2e29e0
 """,
    )
    assert len(body) < 256
    # Centered panes: compensate the stock line origin by half the saved advance.
    assert code[0x1E28F0:0x1E28F4] == bytes.fromhex("4e0a84ed")
    center = arm(
        0x464700,
        """
 push {r0,r1,r2,r3,r12,lr}
 ldr r0,[r4,#0x148]
 ldrsb r0,[r0,r6]
 cmp r0,#0
 ble done
 ldr r1,[r4,#0xec]
 add r1,r1,r7,lsl #2
 movw r3,#0x4600
 movt r3,#0x46
 loop:
 ldr r2,[r1],#4
 cmp r2,#0
 beq skip
 ldr r2,[r2,#0xd4]
 cmp r2,#0
 beq skip
 ldrh r2,[r2]
 sub r2,r2,#32
 cmp r2,#94
 bhi skip
 ldrb r2,[r3,r2]
 vmov s2,r2
 vcvt.f32.s32 s2,s2
 vsub.f32 s2,s1,s2
 vmov.f32 s3,#0.5
 vmla.f32 s0,s2,s3
 skip:
 subs r0,r0,#1
 bne loop
 done:
 pop {r0,r1,r2,r3,r12,lr}
 vstr s0,[r4,#0x138]
 b #0x2e28f4
 """,
    )
    literal_records = list(literals(clean))
    ips = bytearray(b"PATCH")
    for addr, data in [
        (0x2E28F0, arm(0x2E28F0, "b #0x464700")),
        (0x464700, center),
        (0x2E29DC, arm(0x2E29DC, "b #0x464500")),
        (0x464500, body),
        (0x464600, bytes(widths)),
        *literal_records,
    ]:
        ips += (
            (addr - 0x100000).to_bytes(3, "big") + len(data).to_bytes(2, "big") + data
        )
        code[addr - 0x100000 : addr - 0x100000 + len(data)] = data
    ips += b"EOF"
    pos = 5
    while ips[pos : pos + 3] != b"EOF":
        offset = int.from_bytes(ips[pos : pos + 3], "big")
        length = int.from_bytes(ips[pos + 3 : pos + 5], "big")
        pos += 5
        assert length and offset + length <= len(clean)
        if offset + length > 0x365000:
            assert (offset + 0x100000, ips[pos : pos + length]) in literal_records
        clean[offset : offset + length] = ips[pos : pos + length]
        pos += length
    assert clean == code and pos + 3 == len(ips)
    print("ARM IPS", len(ips), body[:8].hex())
    return bytes(ips)

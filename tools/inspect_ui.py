"""Display native BCLIM members for localization triage."""

from assets import members
from neko import root
from PIL import Image, ImageDraw
import texture2ddecoder as td, sys, re, struct


def decode(data, w, h, fmt):
    W = 1 << (w - 1).bit_length()
    H = 1 << (h - 1).bit_length()
    if fmt not in (8, 9, 11, 10):
        raise ValueError(fmt)
    canvas = Image.new("RGBA", (W, H))
    if fmt in (10, 11):
        pos = 0
        for y in range(0, H, 8):
            for x in range(0, W, 8):
                for dy, dx in ((0, 0), (0, 4), (4, 0), (4, 4)):
                    a = (1 << 64) - 1
                    if fmt == 11:
                        a = int.from_bytes(data[pos : pos + 8], "little")
                        pos += 8
                    pixels = td.decode_etc1(data[pos : pos + 8][::-1], 4, 4)
                    pos += 8
                    for i in range(16):
                        u, v = i % 4, i // 4
                        canvas.putpixel(
                            (x + dx + u, y + dy + v),
                            (
                                *pixels[i * 4 : i * 4 + 3][::-1],
                                17 * ((a >> (4 * (4 * u + v))) & 15),
                            ),
                        )
    else:
        for y in range(h):
            for x in range(w):
                p = ((y // 8) * (W // 8) + x // 8) * 256 + 4 * sum(
                    (((x >> k) & 1) + 2 * ((y >> k) & 1)) << (2 * k) for k in range(3)
                )
                if fmt == 8:
                    c = int.from_bytes(data[p // 2 : p // 2 + 2], "little")
                    canvas.putpixel(
                        (x, y), tuple(((c >> k) & 15) * 17 for k in (12, 8, 4, 0))
                    )
                else:
                    canvas.putpixel((x, y), tuple(data[p : p + 4][::-1]))
    return canvas.crop((0, 0, w, h))


if __name__ == "__main__":
    images = []
    for arc in sys.argv[2:]:
        b = (root / "lyt" / (arc + ".arc")).read_bytes()
        for i, f, x, n in members(b):
            if not f.endswith(".bclim") or not re.search(sys.argv[1], f):
                continue
            w, h, fmt = struct.unpack_from("<HHI", b, x + n - 12)
            if fmt not in (8, 9, 10, 11):
                continue
            images.append((arc + "/" + f[:-6], decode(b[x : x + n - 40], w, h, fmt)))
    out = Image.new("RGB", (650, sum(im.height + 3 for _, im in images)), "#a1c7ca")
    d = ImageDraw.Draw(out)
    y = 0
    for name, im in images:
        d.text((0, y), name, fill="#261405")
        out.paste(im, (225, y), im)
        y += im.height + 3
    print(len(images), out.size)
    out.save("work/inspect.png")

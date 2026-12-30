"""Typeset original English UI controls as native, fixed-size PICA textures."""

from pathlib import Path
import json, struct
import etcpak
from PIL import Image, ImageDraw, ImageFont
from assets import members


def encode(canvas, fmt):
    if fmt == 10:
        rgba = encode(canvas, 11)
        return b"".join(rgba[i : i + 8] for i in range(8, len(rgba), 16))
    if fmt == 8:
        # PICA RGBA4 uses the same pixel order as RGBA8.
        rgba = encode(canvas, 9)
        return bytes(
            ((a + 8) // 17) | (((b + 8) // 17) << 4)
            for a, b in zip(rgba[::2], rgba[1::2])
        )
    W, H = canvas.size
    data = bytearray()
    pix = canvas.load()
    if fmt == 11:
        rgb = etcpak.compress_etc1_rgb(canvas.tobytes(), W, H)
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            for dy, dx in ((0, 0), (0, 4), (4, 0), (4, 4)):
                u, v = x + dx, y + dy
                if fmt == 11:
                    a = sum(
                        ((pix[u + i, v + j][3] + 8) // 17) << (4 * (4 * i + j))
                        for i in range(4)
                        for j in range(4)
                    )
                    o = ((v // 4) * (W // 4) + u // 4) * 8
                    data += a.to_bytes(8, "little") + rgb[o : o + 8][::-1]
                else:
                    assert fmt == 9
                    for i in range(16):
                        data += bytes(
                            pix[
                                u + (i & 1) + ((i >> 1) & 2),
                                v + ((i >> 1) & 1) + ((i >> 2) & 2),
                            ][::-1]
                        )
    return data


def label(w, h, fmt, text, style="button", size=16, original=None):
    W, H = 1 << (w - 1).bit_length(), 1 << (h - 1).bit_length()
    cocoa = "#713518"
    light = "#fff5df"
    base = Image.new("RGBA", (W, H), (255, 243, 217, 0))
    d = ImageDraw.Draw(base)
    if "|" in text or style in {
        "notice",
        "stock",
        "under",
        "record",
        "top",
        "water",
        "hint",
        "header",
        "left",
        "qty",
        "spin",
        "dest",
        "friend",
        "steps",
        "slots",
        "face",
        "photo",
        "seconds",
        "touch",
        "daily",
        "crop",
        "info",
        "drawing",
        "tags",
        "grid2",
        "rows",
        "rooms",
        "pot",
        "before",
        "gift",
        "taiko",
        "guidepic",
    }:
        from panels import draw_panel

        draw_panel(base, w, h, fmt, original, text, style, size)
        return encode(base, fmt)
    if style == "trace":
        en = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", 15)
        jp = ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", 17)
        parts = [("Write  ", en, cocoa), (text, jp, "#de501b")]
        x = (w - sum(f.getlength(t) for t, f, c in parts)) / 2
        assert x > 2
        for t, f, c in parts:
            d.text(
                (round(x), h // 2),
                t,
                anchor="lm",
                font=f,
                fill=c,
                stroke_width=2,
                stroke_fill=light,
            )
            x += f.getlength(t)
        return encode(base, fmt)
    if style == "serve":
        from inspect_ui import decode

        assert (w, h, fmt) == (256, 190, 11)
        base.paste(decode(original, w, h, fmt))
        d.rectangle((0, 0, 255, 31), fill=(255, 244, 219, 0))
        d.rounded_rectangle(
            (10, 3, 245, 30), radius=12, fill="#874514", outline="#efbd53", width=2
        )
        d.text(
            (128, 16),
            text,
            anchor="mm",
            fill=light,
            font=ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", 15),
        )
        d.rounded_rectangle((114, 132, 169, 155), radius=5, fill="#fffaf0")
        d.text(
            (141, 144),
            "Serve",
            anchor="mm",
            fill=cocoa,
            font=ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", 15),
        )
        new = encode(base, fmt)
        data = bytearray(original)
        data[:8192] = new[:8192]
        for row in range(16, 20):
            offset = row * 2048 + 14 * 64
            data[offset : offset + 512] = new[offset : offset + 512]
        return bytes(data)
    if style in {"score", "made", "percent", "skip", "cook", "pen"}:
        from inspect_ui import decode

        image = decode(original, w, h, fmt)
        base.paste(image)
        d = ImageDraw.Draw(base)
        box, fill, ink = {
            "score": ((14, 18, 84, 34), "#ffc74a", cocoa),
            "made": ((8, 21, 62, 36), light, cocoa),
            "percent": ((3, 2, 65, 18), light, cocoa),
            "skip": ((0, 20, 29, 29), (255, 255, 255, 0), cocoa),
            "pen": ((0, 27, w - 1, h - 1), (255, 255, 255, 0), cocoa),
            "cook": ((0, 27, 31, 37), (255, 255, 255, 0), cocoa),
        }[style]
        x, y, u, v = box
        d.rectangle(box, fill=fill)
        font = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", size)
        assert font.getlength(text) <= u - x
        d.text(
            ((x + u) // 2, (y + v) // 2),
            text,
            font=font,
            fill=ink,
            anchor="mm",
            stroke_width=int(style in ("skip", "cook", "pen")),
            stroke_fill=light,
        )
        data = bytearray(original)
        new = encode(base, fmt)
        assert fmt == 11
        for row in range(max(0, y - 1) // 8, min(h - 1, v + 1) // 8 + 1):
            for col in range(max(0, x - 1) // 8, min(w - 1, u + 1) // 8 + 1):
                start = row * W * 8 + col * 64
                data[start : start + 64] = new[start : start + 64]
        return bytes(data)
    if style == "tagline":
        from inspect_ui import decode
        import math

        top, baseline = {
            318: (80, 34),
            394: (80, 35),
            330: (50, 12),
            238: (38, 9),
            198: (39, 17),
        }[w]
        src = decode(original, w, h, fmt)
        base.paste(src)
        d.rectangle((0, 0, w - 1, top - 1), fill=(255, 255, 255, 0))
        font = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", size)
        arc = 360 * size / 18
        tracking = size * 0.09
        x = -sum(font.getlength(c) + tracking for c in text) / 2
        for c in text:
            advance = font.getlength(c) + tracking
            mid = x + advance / 2
            tile = Image.new("RGBA", (48, 48))
            ImageDraw.Draw(tile).text(
                (24, 24),
                c,
                font=font,
                anchor="mm",
                fill="white" if w == 330 else "#874728",
            )
            tile = tile.rotate(
                -math.degrees(math.atan(mid / arc)), resample=Image.Resampling.BICUBIC
            )
            base.alpha_composite(
                tile,
                (round(w / 2 + mid) - 24, round(baseline + mid * mid / (2 * arc)) - 24),
            )
            x += advance
        data = bytearray(original)
        stop = W * ((top + 7) // 8) * 8 * (4 if fmt == 9 else 1)
        data[:stop] = encode(base, fmt)[:stop]
        return data
    if style == "level":
        import math

        font = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", size)
        total = font.getlength(text)
        assert total < w - 28
        x = -total / 2
        for char in text:
            advance = font.getlength(char)
            mid = x + advance / 2
            tile = Image.new("RGBA", (80, 80), (255, 237, 184, 0))
            pen = ImageDraw.Draw(tile)
            for stroke, color in [(6, "#ffc74a"), (4, "#fff6d6")]:
                pen.text(
                    (40, 40),
                    char,
                    anchor="mm",
                    font=font,
                    fill=cocoa,
                    stroke_width=stroke,
                    stroke_fill=color,
                )
            tile = tile.rotate(
                -math.degrees(math.atan(mid / 400)), resample=Image.Resampling.BICUBIC
            )
            base.alpha_composite(
                tile, (round(w / 2 + mid) - 40, round(35 + mid * mid / 800) - 40)
            )
            x += advance
        return encode(base, fmt)
    if style == "ribbon":
        d.polygon(
            [
                (0, 1),
                (w // 2, 5),
                (w - 1, 1),
                (w - 9, 16),
                (w - 2, h - 1),
                (w // 2, h - 5),
                (0, h - 1),
                (9, 16),
            ],
            fill="#ffda8c",
            outline="#ca7629",
            width=2,
        )
    elif style == "button":
        d.rounded_rectangle((1, 1, w - 2, h - 2), 6, fill="#934623")
        d.rounded_rectangle((4, 4, w - 5, h - 5), 4, fill=light, outline="#e9bd8c")
        d.line((9, 5, w - 10, 5), fill="white")
    elif style in ("dark", "active"):
        d.rounded_rectangle(
            (1, 1, w - 2, h - 2),
            h // 2,
            fill="#8f4323" if style == "dark" else "#e36e20",
            outline=light,
        )
    elif style == "guide":
        d.rounded_rectangle((1, 1, 92, 19), 8, fill="#469b94")
        for (x, y), word in zip(
            [(46, 10), (56, 34), (170, 34), (276, 34)], text.splitlines(), strict=True
        ):
            d.text(
                (x, y),
                word,
                anchor="mm",
                font=ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", 13),
                fill="white" if y == 10 else cocoa,
            )
        return encode(base, fmt)
    elif style == "caption":
        d.rounded_rectangle((2, 31, w - 3, 43), 3, fill=light)
    elif style == "text":
        base = Image.new("RGBA", (W, H), (113, 53, 24, 0))
        d = ImageDraw.Draw(base)
    while True:
        font = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", size)
        l, t, r, b = d.textbbox((0, 0), text, font=font)
        if r - l <= w - (14 if style == "button" else 4) and b - t <= h - (
            10 if style == "button" else 2
        ):
            break
        size -= 1
        assert size >= 8, text
    d.text(
        ((w - l - r) // 2, ((75 if style == "caption" else h) - b - t) // 2),
        text,
        font=font,
        align="center",
        fill=(
            light
            if style in ("dark", "active", "white")
            else "#bf6600" if style == "orange" else cocoa
        ),
        stroke_width=2 if style == "outline" else 0,
        stroke_fill=light,
    )
    return encode(base, fmt)


def changes(root):
    for key, spec in json.loads(
        Path("work/ui/standalone.en.json").read_text("utf8")
    ).items():
        name = "lytTexture/" + key + ".bclim"
        raw = (root / name).read_bytes()
        w, h, fmt = struct.unpack_from("<HHI", raw, len(raw) - 12)
        data = label(w, h, fmt, *spec, original=raw[:-40])
        assert len(data) == len(raw) - 40 and raw[-40:-36] == b"CLIM"
        yield name, bytes(data) + raw[-40:]
    for arc, labels in json.loads(
        Path("work/ui/labels.en.json").read_text("utf8")
    ).items():
        name = "lyt/" + arc + ".arc"
        raw = bytearray((root / name).read_bytes())
        seen = set()
        for i, f, x, n in members(raw):
            if not f.endswith(".bclim") or f[:-6] not in labels:
                continue
            key = f[:-6]
            w, h, fmt = struct.unpack_from("<HHI", raw, x + n - 12)
            canvas = label(w, h, fmt, *labels[key], original=bytes(raw[x : x + n - 40]))
            assert len(canvas) == n - 40 and raw[x + n - 40 : x + n - 36] == b"CLIM"
            if labels[key][1:2] == ["guide"]:
                assert fmt == 11 and w == 346
                raw[x : x + 512 * 48] = canvas[: 512 * 48]
            elif labels[key][1:2] == ["caption"]:
                assert fmt == 11 and w <= 64 and h == 48
                # Keep the original top four tile rows (icon) byte-for-byte.
                raw[x + 2048 : x + 3072] = canvas[2048:3072]
            else:
                raw[x : x + n - 40] = canvas
            seen.add(key)
        assert seen == labels.keys(), (name, labels.keys() - seen)
        if arc == "staff_rool":
            from credits import rebuild

            raw = rebuild(bytes(raw))
        print(name, len(seen), "labels")
        yield name, bytes(raw)


if __name__ == "__main__":
    list(changes(Path("work/source")))

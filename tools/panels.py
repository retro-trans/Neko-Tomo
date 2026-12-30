"""UI panels with fixed cells and reserved regions for runtime values."""

from PIL import ImageDraw, ImageFont
from inspect_ui import decode


def draw_panel(base, w, h, fmt, original, text, style, size):
    d = ImageDraw.Draw(base)
    paper, ink, clear = "#fff4dc", "#703415", (255, 241, 215, 0)
    parts = text.split("|")
    full = (0, 0, w, h)

    def write(box, s, fill=paper, color=ink, stroke=0):
        x, y, u, v = box
        if fill is not None:
            d.rectangle((x, y, u - 1, v - 1), fill=fill)
        if not s:
            return
        s = s.replace("|", "\n")
        for px in range(size, 6, -1):
            font = ImageFont.truetype("C:/Windows/Fonts/trebucbd.ttf", px)
            bounds = d.multiline_textbbox(
                (0, 0), s, font=font, align="center", spacing=2, stroke_width=stroke
            )
            l, t, r, b = bounds
            if r - l <= u - x - 1 and b - t <= v - y:
                break
        else:
            raise ValueError((box, s))
        d.multiline_text(
            ((x + u - l - r) // 2, (y + v - b - t) // 2),
            s,
            font=font,
            align="center",
            spacing=2,
            fill=color,
            stroke_width=stroke,
            stroke_fill=paper,
        )

    if style in ("grid2", "rooms", "rows"):
        cols = 2 if style == "grid2" else 1
        assert not len(parts) % cols
        dy = h // (len(parts) // cols)
        dx = w // cols
        for i, s in enumerate(parts):
            x = i % cols * dx
            y = i // cols * dy
            write((x, y, x + dx, y + dy), s, None, ink, int(style != "rooms"))
        return
    if style in ("dark", "button", "active", "drawing", "pot", "outline"):
        if style == "outline":
            write(full, text, None, ink, 2)
            return
        dark = style in ("dark", "active")
        d.rounded_rectangle(
            (1, 1, w - 2, h - 2),
            min(12, h // 3),
            fill=("#dc6422" if style == "active" else "#91421d") if dark else paper,
            outline=paper if dark else "#ab5d29",
            width=2,
        )
        box = (4, 4, w - 4, h - 4)
        if style == "drawing":
            box = (6, 52, w - 6, h - 4)
        if style == "pot":
            write((2, 2, w - 2, 32), parts[0], None)
            text = "|".join(parts[1:])
            box = (4, 36, w - 4, h - 4)
        write(box, text, None, paper if dark else ink)
        return
    base.paste(decode(original, w, h, fmt))
    if style == "notice":
        assert (w, h, fmt) == (400, 240, 9)
        write((32, 9, 368, 42), parts[0], "#eeeeee", "#df3714")
        write((32, 42, 368, 228), "\n".join(parts[1:]), "#eeeeee", "#555555")
    elif style == "stock":
        # The game draws its coin and item icons over the background.
        if h == 18:
            write((0, 0, 82, h), text)
        else:
            assert (w, h) == (88, 38)
            # Native titles extend to row 14. Some item sprites rise
            # above the nominal icon row, especially the branch and coral.
            d.rectangle((0, 0, w - 1, 15), fill=paper)
            if text in ("Wood", "Shell", "Pebble", "Empty Can", "Coral"):
                write((0, 0, 39, 13), text)
            else:
                write((0, 0, w, 10), text)
    elif style == "under":
        top = {32: 21, 38: 26, 58: 43, 64: 46, 78: 59}.get(h, h - 13)
        write((0, top, w, h), text, clear, ink, 1)
    elif style == "tags":
        for i, s in enumerate(parts):
            if not s:
                continue
            x, y = i % 2 * 80, i // 2 * 44
            write((x, y + 27, x + 80, y + 44), s, clear, ink, 1)
    elif style == "record":
        write((10, 4, 80, 18), text)
        write((54, 18, 84, 31), "cm")
    elif style == "top":
        if w == 158:
            write((32, 15, 139, 50), text)
        else:
            write((4, 3, w - 4, 25), text)
    elif style == "water":
        write((8, 14, w - 8, 42), text)
        write((11, 42, 42, 64), "")
        write((92, 60, 121, 81), "")
    elif style == "hint":
        write((113, 28, 193, 46), text, "#51b8cb", "white")
    elif style == "header":
        write((0, 0, w, min(h, 42 if "|" in text else 18)), text)
    elif style == "left":
        if w == 244:
            write((198, 3, 219, 17), "")
        if w == 74 and text == "Left":
            write((56, 4, 70, 21), "")
        end = {218: 82, 244: 125, 170: 66, 74: 37}.get(w, w // 2)
        write((2, 2, end, h - 2), text)
    elif style == "qty":
        write((55, 3, 67, 23), text)
    elif style == "spin":
        write((0, 0, w, 14), text, clear, ink, 1)
    elif style == "dest":
        write((0, 0, 46, 21), text)
    elif style == "friend":
        write((78, 28, 160, 49), text)
    elif style == "steps":
        write(full, "", clear)
        write((0, 0, w, 17), text, None)
    elif style == "slots":
        write((26, 1, 56, 26), "")
        write((84, 1, w - 3, 26), text)
    elif style == "face":
        write((9, 68, 87, 85), text)
    elif style == "before":
        for i, s in enumerate(parts):
            write((11 + 87 * i, 13, 69 + 87 * i, 32), s)
    elif style == "info":
        for i, s in enumerate(parts):
            write((19, 4 + 43 * i, 124, 23 + 43 * i), s)
    elif style == "gift":
        write((0, 0, w, 37), parts[0], "#8d421e", paper)
        write((86, 105, 156, 129), parts[1], "white")
    elif style == "taiko":
        write((0, 68, w, h), text, clear, ink, 1)
    elif style == "seconds":
        write((64, 40, 79, 56), text, clear)
    elif style == "daily":
        write((0, 47, w, h), text, clear, ink, 1)
    elif style == "photo":
        write((109, 16, 192, 33), "How to Play")
        write((38, 36, 270, 54), text)
        write((108, 100, 193, 119), "Controls")
        write(
            (24, 121, 281, 199),
            "L + R   Snap photo      A   Call cat|B   Move faster      Circle Pad   Look|X / Y   Zoom in / out|D-Pad   Move sideways or change height",
        )
    elif style == "touch":
        write((118, 16, 206, 34), "How to Play")
        write((73, 107, 117, 127), "Touch!")
        write((176, 107, 274, 128), "Avoid!")
        write((87, 134, 231, 210), "Controls|Circle Pad   Move|A   Touch")
    elif style == "guidepic":
        for s in parts:
            x, y, u, v, t = s.split(",", 4)
            write(tuple(map(int, (x, y, u, v))), t)
    else:
        raise ValueError(style)

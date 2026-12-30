"""Inventory standalone BCLIMs and preview selected folders."""

from inspect_ui import root, decode, Image, ImageDraw, sys, struct
from buttons import changes
from pathlib import Path
from PIL import ImageFont
import csv

rows = []
for p in sorted((root / "lytTexture").rglob("*.bclim")):
    b = p.read_bytes()
    w, h, fmt = struct.unpack_from("<HHI", b, len(b) - 12)
    rows.append([p.relative_to(root).as_posix(), w, h, fmt, len(b)])
with open("docs/textures.csv", "w", newline="", encoding="utf8") as f:
    c = csv.writer(f)
    c.writerow(["path", "width", "height", "format", "size"])
    c.writerows(rows)
print(len(rows))
if not sys.argv[1:]:
    sys.exit()
patched = dict(changes(root)) if "--english" in sys.argv else {}
sel = [r for r in rows if r[0].split("/")[1] in sys.argv[1:]]
out = Image.new("RGB", (970, ((len(sel) + 2) // 3) * 89), "#9db7c8")
d = ImageDraw.Draw(out)
for i, (name, w, h, fmt, n) in enumerate(sel):
    label = Path(name).stem
    x, y = i % 3 * 323, i // 3 * 89
    d.text(
        (x, y),
        f"{label} {w}x{h} {fmt}",
        font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12),
        fill="black",
    )
    if fmt in (9, 10, 11):
        im = decode(patched.get(name, (root / name).read_bytes())[:-40], w, h, fmt)
        im.thumbnail((320, 70))
        out.paste(im, (x, y + 15), im)
out.save("work/tiles.png")

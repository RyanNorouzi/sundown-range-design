"""Review helper: composite decals over mid-grey, a light and a dark wall tile, into ../_review/."""
import os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, "_review"); os.makedirs(out, exist_ok=True)
names = sys.argv[1:]
ims = [Image.open(os.path.join(ROOT, "decals", n + ".png")).convert("RGBA") for n in names]
H = 360
row = []
for im in ims:
    s = H / im.height
    im2 = im.resize((max(1, int(im.width * s)), H), Image.LANCZOS)
    for bg in ((128, 124, 118), (214, 208, 196), (52, 50, 48)):
        b = Image.new("RGBA", im2.size, bg + (255,)); b.alpha_composite(im2); row.append(b)
W = sum(r.width for r in row) + 6 * len(row)
sheet = Image.new("RGB", (W, H), (255, 0, 255)); x = 0
for r in row: sheet.paste(r.convert("RGB"), (x, 0)); x += r.width + 6
p = os.path.join(out, "peek.png"); sheet.save(p); print(p, sheet.size)

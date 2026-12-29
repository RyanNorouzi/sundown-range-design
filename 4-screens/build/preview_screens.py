"""Composite screen SVGs over a busy fake game frame to judge readability. Preview only."""
import sys, os, random
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from raster import render
def busy(w, h, seed=3):
    random.seed(seed); im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), fill=(int(90 + 150 * t), int(130 + 60 * t), int(200 - 120 * t)) if t < .55 else (int(200 - 60 * t), int(150 - 50 * t), int(90 - 40 * t)))
    d.ellipse((w * .62, h * .18, w * .62 + 160, h * .18 + 160), fill=(255, 236, 190))
    for i in range(60):
        x = random.randint(0, w); bw = random.randint(20, 90); top = random.randint(int(h * .2), int(h * .6))
        c = random.choice([(30, 34, 40), (230, 225, 210), (180, 90, 50), (60, 110, 150), (250, 250, 250)])
        d.rectangle((x, top, x + bw, h * .62), fill=c)
    for s in range(-h, w, 26): d.line((s, h, s + h * .7, h * .6), fill=(240, 240, 235), width=3)
    return im
if __name__ == '__main__':
    out = sys.argv[1]; files = sys.argv[2:]
    if len(files) == 1:
        img = render(files[0], 1)
        bg = busy(max(1280, img.width), max(720, img.height)); bg.paste(img, ((bg.width - img.width) // 2, (bg.height - img.height) // 2), img)
        bg.save(out); print(out, bg.size); sys.exit()
    ims = [render(f, 1) for f in files]
    W = sum(i.width for i in ims) + 20 * (len(ims) + 1); H = max(i.height for i in ims) + 40
    bg = busy(W, H); x = 20
    for i in ims: bg.paste(i, (x, 20), i); x += i.width + 20
    bg.save(out); print(out, bg.size)

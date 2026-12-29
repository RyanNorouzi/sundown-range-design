"""Contact sheet of previews: python sheet.py out.png id-prefix..."""
import sys, os, glob
from PIL import Image
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '_preview')
out, pats = sys.argv[1], sys.argv[2:]
files = []
for p in pats:
    files += sorted(glob.glob(os.path.join(P, p + '*.png')))
cols = int(sys.argv[0] and 2)
ims = [Image.open(f) for f in files]
cw = 900; rows = []
for i in range(0, len(ims), cols):
    row = ims[i:i+cols]
    scaled = [im.resize((cw // cols * 2 // 2, int(im.height * (cw // cols) / im.width))) for im in row]
    h = max(s.height for s in scaled)
    r = Image.new('RGB', (cw * 2 // 2 + 10, h + 6), (90, 90, 90))
    x = 0
    for s in scaled:
        r.paste(s, (x, 3)); x += s.width + 5
    rows.append(r)
H = sum(r.height for r in rows)
sh = Image.new('RGB', (rows[0].width, H), (90, 90, 90))
y = 0
for r in rows:
    sh.paste(r, (0, y)); y += r.height
sh.save(out)
print(out, sh.size)

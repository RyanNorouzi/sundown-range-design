"""Review helper: contact sheet of tile 3x3 previews -> ../_review/sheet.png"""
import os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ids = sys.argv[1:]; S = 400; cols = 4
rows = (len(ids) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (S + 6), rows * (S + 6)), (255, 0, 255))
for i, t in enumerate(ids):
    im = Image.open(os.path.join(ROOT, "tiles", t + "_3x3.png")).convert("RGB").resize((S, S), Image.LANCZOS)
    sheet.paste(im, ((i % cols) * (S + 6), (i // cols) * (S + 6)))
os.makedirs(os.path.join(ROOT, "_review"), exist_ok=True)
sheet.save(os.path.join(ROOT, "_review", "sheet.png")); print(sheet.size)

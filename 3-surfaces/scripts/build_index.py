"""Write ../index.html from ../index.json (plain static page, no scripts)."""
import html, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = json.load(open(os.path.join(ROOT, "index.json"), encoding="utf-8"))
E = html.escape
def sw(cols): return "".join(f'<span class="sw" style="background:{c}" title="{c}"></span>' for c in cols)
parts = ["""<!doctype html><html><head><meta charset="utf-8"><title>Sundown Range - surfaces and decals</title>
<style>
body{font:14px/1.4 Arial,sans-serif;margin:0;background:#888;color:#111}
h1,h2{margin:0;padding:14px 18px;background:#222;color:#eee}
.card{margin:14px;background:#fff;border-radius:6px;overflow:hidden}
.meta{padding:8px 12px}.meta b{font-size:15px}.meta small{color:#555}
.pair{display:flex}.pair>div{flex:1;padding:10px;text-align:center}
.light{background:#f2efe8}.dark{background:#1c1c1c}
.checker{background:repeating-conic-gradient(#bbb 0 25%,#eee 0 50%) 0 0/24px 24px}
img{max-width:100%;vertical-align:top}.big{max-height:420px}.maps img{width:23%;margin:0 1%}
.sw{display:inline-block;width:16px;height:16px;border:1px solid #0003;margin-right:3px;vertical-align:middle}
.lab{font-size:11px;color:#888}
</style></head><body><h1>Sundown Range - 3. Surfaces and decals</h1>
<p style="padding:0 18px;color:#fff">Every tile is shown as a 3 x 3 repeat (seam proof) on a light and a dark panel, then its maps:
colour, height, roughness and a lit preview (colour shaded by the height map). Decals are shown on light, dark and a checker.</p>"""]
tiles = [e for e in idx if e["kind"] == "tile"]
decals = [e for e in idx if e["kind"] != "tile"]
parts.append(f"<h2>Seamless tiles ({len(tiles)})</h2>")
for e in tiles:
    m = e["maps"]
    parts.append(f"""<div class="card"><div class="meta"><b>{E(e['id'])}</b> - {E(str(e['real_size_metres']))} m per tile {sw(e['colours'])}<br>
<small>{E(e['notes'])}</small><br><small><i>Where:</i> {E(e['where_used'])} | <i>seam ratio (1 = no seam)</i>: {E(json.dumps(e['seam_ratio_xy']))}</small></div>
<div class="pair"><div class="light"><img class="big" src="{m['preview_3x3']}" loading="lazy" alt=""></div>
<div class="dark"><img class="big" src="{m['preview_3x3']}" loading="lazy" alt=""></div></div>
<div class="pair maps"><div class="light"><img src="{m['color']}" loading="lazy" alt="colour"><img src="{m['height']}" loading="lazy" alt="height"><img src="{m['roughness']}" loading="lazy" alt="roughness"><img src="{m['preview_lit']}" loading="lazy" alt="lit"><br><span class="lab">colour - height - roughness - lit</span></div></div></div>""")
parts.append(f"<h2>Transparent decals ({len(decals)})</h2>")
for e in decals:
    f = e["file"]
    parts.append(f"""<div class="card"><div class="meta"><b>{E(e['id'])}</b> ({E(e['kind'])}) - {E(str(e['real_size_metres']))} m {sw(e['colours'])}<br>
<small>{E(e['notes'])}</small><br><small><i>Where:</i> {E(e['where_used'])}</small></div>
<div class="pair"><div class="light"><img class="big" src="{f}" loading="lazy" alt=""></div><div class="dark"><img class="big" src="{f}" loading="lazy" alt=""></div><div class="checker"><img class="big" src="{f}" loading="lazy" alt=""></div></div></div>""")
parts.append("</body></html>")
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write("\n".join(parts))
print(len(tiles), "tiles,", len(decals), "decals")

"""Builds ../index.json and ../index.html from the metadata sidecars and ../meta/_checks.json.
Run check.py first. python build_index.py"""
import os, json, glob, html
import dsp

ORDER = {"sfx": 0, "ambience": 1, "music": 2}


def main():
    srcs = {os.path.basename(p): open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(dsp.ROOT, "scripts", "*.py"))}

    def script_for(i):
        base = i.replace("_loop", "")
        for name, txt in srcs.items():
            if f"def {i}(" in txt or f'"{i}"' in txt or f"def {base}(" in txt:
                return "scripts/" + name
        if i.startswith("footsteps_"):
            return "scripts/sfx_surfaces.py"
        return None

    checks = json.load(open(os.path.join(dsp.META_DIR, "_checks.json")))
    items = []
    for mp in sorted(glob.glob(os.path.join(dsp.META_DIR, "*.json"))):
        if os.path.basename(mp).startswith("_"):
            continue
        m = json.load(open(mp))
        c = checks.get(m["id"], {})
        loop = None
        if m.get("is_loop"):
            loop = dict(m.get("loop", {}))
            loop.update({k: c[k] for k in c if k.startswith("join_")})
        item = {
            "id": m["id"], "file": m["file"], "kind": m["kind"], "where_used": m["where_used"],
            "real_size_metres": m.get("real_size_metres"), "colours": m.get("colours"), "notes": m["notes"],
            "length_s": c.get("length_s"), "peak_dbfs": c.get("peak_dbfs"), "rms_dbfs": c.get("rms_dbfs"),
            "dc_dbfs": c.get("dc_dbfs"), "format": "WAV PCM 16-bit mono 44100 Hz",
            "loop": loop,
            "slice_markers_s": m.get("markers"),
            "station": m.get("station"), "style": m.get("style"), "key": m.get("key"),
            "checks_pass": c.get("pass"),
            "script": script_for(m["id"]),
        }
        items.append(item)
    items.sort(key=lambda i: (ORDER.get(i["kind"], 9), i["id"]))
    json.dump(items, open(os.path.join(dsp.ROOT, "index.json"), "w"), indent=1)

    def block(theme):
        out = []
        for kind, title in (("sfx", "Sound effects"), ("ambience", "Ambiences"), ("music", "Music loops")):
            out.append(f"<h2>{title}</h2>")
            for i in items:
                if i["kind"] != kind:
                    continue
                lp = ""
                if i["loop"]:
                    L = i["loop"]
                    bars = f", {L['bars']} bars at {L['bpm']} bpm" if L.get("bars") else ""
                    lp = f" &middot; loop {L['start_s']}-{L['end_s']} s{bars}"
                mk = f" &middot; slices at {i['slice_markers_s']} s" if i.get("slice_markers_s") else ""
                out.append(
                    f'<div class="item"><div class="name">{html.escape(i["id"])} '
                    f'<span class="meta">{i["length_s"]} s &middot; peak {i["peak_dbfs"]} dBFS{lp}{mk}</span></div>'
                    f'<div class="where">{html.escape(i["where_used"])}</div>'
                    f'<div class="notes">{html.escape(i["notes"])}</div>'
                    f'<audio controls preload="none" {"loop" if i["loop"] else ""} src="{i["file"]}"></audio></div>')
        return f'<section class="{theme}"><h1>{theme.title()} background</h1>' + "\n".join(out) + "</section>"

    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Sundown Range - sound and music</title>
<style>
body {{ margin: 0; font-family: Arial, sans-serif; }}
.wrap {{ display: flex; flex-wrap: wrap; }}
section {{ flex: 1 1 560px; padding: 16px 24px; box-sizing: border-box; }}
.light {{ background: #f4f1ea; color: #1d1d1d; }}
.dark {{ background: #16181c; color: #e8e6e1; }}
h1 {{ font-size: 20px; }} h2 {{ font-size: 16px; margin-top: 28px; border-bottom: 1px solid currentColor; }}
.item {{ margin: 10px 0 16px; }}
.name {{ font-weight: bold; font-size: 14px; }}
.meta {{ font-weight: normal; opacity: .7; font-size: 12px; }}
.where {{ font-size: 12px; font-style: italic; opacity: .85; }}
.notes {{ font-size: 12px; margin: 2px 0 4px; }}
audio {{ width: 100%; height: 32px; }}
header {{ padding: 16px 24px; background: #2c6480; color: #fff; }}
</style></head><body>
<header><b>Sundown Range - section 6, sound and music</b> &middot; {len(items)} files, all synthesised with numpy
(see scripts/). 44.1 kHz mono 16-bit WAV, peak -3 dBFS. Loops play with the loop attribute set.</header>
<div class="wrap">{block("light")}{block("dark")}</div>
</body></html>"""
    open(os.path.join(dsp.ROOT, "index.html"), "w", encoding="utf-8").write(page)
    print("index:", len(items), "items;", sum(1 for i in items if not i["checks_pass"]), "failing checks")


if __name__ == "__main__":
    main()

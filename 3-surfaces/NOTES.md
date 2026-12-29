# 3. Surfaces and decals - notes

Everything here was made by the Python scripts in `scripts/`, using only numpy and Pillow. No outside images or fonts were used. Lettering comes from `scripts/font.py`, a small single-stroke font written for this folder. All graffiti and sticker words are invented: DUSKO, ZARV, MOLK, RAVLO, DRIFTO, VOSK, ONO, KWEB, BLIMS, GRAVY MOTH, NOPE CLUB, FIZZWICK, HALIBUT SUNDAY.

## What is done (54 pieces)

**27 seamless tiles** in `tiles/`. Each one has `_color.png`, `_height.png`, `_rough.png`, plus two previews: `_3x3.png` (the seam proof) and `_lit.png` (colour shaded by the height map, to judge the relief).
- Bricks and blocks: stretcher bond red, Flemish bond buff, English bond engineering brick, common bond whitewashed, herringbone clay paving, painted prison blockwork.
- Tiles: white subway tile, diner checker, terracotta octagon and dot, pool glass mosaic.
- Metal: galvanised corrugated sheet; container panels in red, blue and green; roller shutters, galvanised and painted green.
- Wood: weathered pier deck, varnished tongue-and-groove panelling, painted clapboard, oak herringbone parquet.
- Terrazzo: airport grey with brass divider strips, rose bar terrazzo.
- Carpet: art-deco "sunburst" hotel carpet, office loop-pile carpet tiles laid quarter-turn.
- Wallpaper: oxblood flock damask, motel stripe, 1970s geometric. Each wallpaper tile is one 0.53 m roll wide and has the roll seam on its edge.

**27 transparent decals** in `decals/`.
- Weathering: rust run under a bolt, rust run under a ledge, water tide-mark stain, air-con drip, soot plume, blast scorch, peeling paint (generic, with no paint colour of its own), peeling green paint, moss at a wall base, moss patch.
- Road: straight skid pair, donuts, muddy tread track, old oil stain, fresh oil spill with a thin-film rainbow rim.
- Damage: bullet chips in concrete (2x2 atlas), a burst of fire across concrete, bullet holes in metal (2x2 atlas), bullet strike in glass.
- Graffiti: two tags, a throw-up, a full-colour piece, a stencil, a cluster of tags.
- Stickers: a 3x2 atlas of six stickers, and a cluster of torn, faded stickers on a pole.

`index.json` lists every piece with id, file, kind, where_used, real_size_metres, colours and notes. Tile entries also carry map paths, measured seam ratios and file sizes. `index.html` shows every piece on light and dark panels; decals are also shown on a checker. To rebuild the page, run `python scripts/build_index.py`.

**Rebuilding.** Run each script on its own, one at a time: `t_brick.py`, `t_tiles.py`, `t_metal.py`, `t_wood.py`, `t_soft.py`, `d_weather.py`, `d_road.py`, `d_graffiti.py`, `d_stickers.py`. Pass function names as arguments to rebuild only some pieces. `peek.py` and `sheet.py` are review helpers; they write into `_review/`, which can be deleted.

**How seamlessness is guaranteed.**
- Noise is filtered in the frequency domain (FFT), so it repeats exactly at the tile edge.
- Blurs are FFT-based, so they wrap around.
- Brick, tile and plank layouts are computed analytically on a grid that divides the tile exactly.
- Drawn shapes (chips, scratches, carpet and wallpaper motifs) are drawn at all nine wrap offsets.

Each tile's seam ratio is the step across the wrap edge divided by the step between neighbouring rows. It is about 1.0 on every map. One exception: the English bond roughness map reads 2.0 in y. That map is nearly constant inside the mortar joint where the edge falls, so the ratio is unstable there. The 3x3 preview shows no seam.

## What is weak (honest list)
- **Repetition shows on large areas** wherever a tile has distinct features. The worst are the whitewashed brick (paint chips cluster), the corrugated sheet (one screw row per 1.52 m, which is realistic but regular), and the container repaint patches. Break these up in game with the decals and with large-scale tint variation.
- **Roller shutter (galvanised):** the vertical rain streaks look a little like woven fabric from far away.
- **Parquet:** at a distance the 90-degree herringbone reads as a basket weave. A 45-degree layout would be more convincing, but it isn't done.
- **Wood grain** in general is soft and painterly. There's no sharp pore detail, and the panelling grain is streaky.
- **Damask wallpaper** is an honest original ornament, but simpler than a real damask.
- **Concrete bullet craters** are a bit star-shaped and regular. **Scorch** rays are stylised.
- **Peeling paint decals** have a busy crackle texture inside the patch.
- **Graffiti hand styles** come from one skeleton font. They read as graffiti at game distance, but a writer would find the letterforms tidy and font-like. The piece is legible rather than wild-style.
- **Height maps** are 8-bit. That's fine as bump maps, coarse as displacement.

## What I did not check
- **Nothing was viewed in the game or in any 3D engine**, as the rules required. I judged everything from the 3x3 and lit previews only. Real lighting, mipmapping, bump strength and roughness response in Three.js are untested.
- **Palette PNGs.** Nine colour maps were saved as 256-colour palette PNGs to stay under 1.5 MB: four bricks, both carpets, both terrazzos and the herringbone paving. Their `notes` say so. I checked four of them at full size and saw no banding, but not all nine. The `_3x3.png` previews were made from the full-colour data before that step.
- **Normal maps.** None were made; only height. They would have to be derived in the engine or by a later script.
- **Height and roughness scale** were not tuned against the game's other materials.
- **Decal real sizes** in index.json are my estimates.
- **Similarity of the invented words and sticker names** to existing brands or bands was checked from my own knowledge only, with no web search.

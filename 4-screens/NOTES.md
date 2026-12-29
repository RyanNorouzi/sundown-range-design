# 4-screens: notes (agent 4)

## What is done
- **tokens.json**: colours, type scale, spacing, layout, shapes, icon rules and motion. I measured the contrast on the panel colour #151a1f with `build/contrast.py`. Body text is 15.3:1, secondary text 8.3:1, amber 9.9:1. Red and police blue are 5.3:1, so they are only for text 16 px or larger, or for shapes.
- **One visual system.** Every panel has its top-right corner cut off and a 3 px accent rule. Text never sits straight on the 3D picture: it sits on a panel at 92–95% opacity. The exceptions are HUD captions and stars, which carry their own 3 px ink outline. Colour carries meaning: amber = you and your job, red = danger or police, green = money in, teal = travel. Arial Black is used for headings, Impact for numbers, Arial for body text and Georgia for quoted speech only.
- **Phone (292 x 520, the same size and position as `src/road/jobs/phone.js`)**: home, jobs, map, messages inbox, message thread, bank, camera and music. The jobs app uses the real job names, ranks, STEPS and the ×1.3 bonus maths from `plan.js`. The mini map is drawn from the real street grid in `layout.js`.
- **Maps**: `map-city` is drawn at 0.92 px per metre from the real XS/ZS grid and street names, with the sea and port to the north and Ashford Blvd as the highway. `map-region` follows the west-to-east order and sides in `path.js`: the Range, the prison, Velvet Mirage, the city, the airport and Fort Redmesa.
- **Pause menu**, and four **shop screens**: gun counter, clothes, repair garage and the Bay Supply Co. counter.
- **Three briefing cards** (courier, taxi, harbour runner) and **two results cards** (pass, fail). There is also a **HUD strip** showing the wanted stars and the toasts that pop up under them.
- **120 icons** on a 24 px grid: 26 weapons (including all 9 weapons in `defs.js`), 26 vehicles, 22 job and phone-app icons, 30 places and 16 police and status icons. They are solid cream shapes with a 1.5 px ink outline drawn under the fill, and use at most one accent colour each.
- **ui-kit.html**: the tokens written out as CSS for the DOM HUD (cut corners with clip-path, text outlines, key hints).
- **index.json** has 143 entries. **index.html** shows every piece on light and on dark; screens and icons also appear on a busy stripe that stands in for the moving game picture.
- **Build scripts** in `build/`: `icons.py`, `screens.py`, `index.py`, `validate.py` and `contrast.py`. `raster.py` and `preview_screens.py` are a small Pillow previewer I wrote so I could look at my own SVGs without a browser. The review PNGs are in `build/preview/`.
- `validate.py` passes on all 141 SVGs: each has a viewBox; none has a script, link, filter or image; every one is under 40 KB (the largest is map-city at about 33 KB); and only the four allowed fonts appear, with no generic fallback.

## Review rounds
- **Round 1, icons.** I redrew the port crane, handcuffs (they looked like binoculars), mesa (it looked like a shoe, then a bell), arrested, tip, grenade, motorbike and Leviathan.
- **Round 1, screens.** I fixed right-hand tags running into titles in the phone rows, wrong widths in the key hints, unread dots on top of message previews, and the city map being cropped. In the region map the sea looked like a river and labels clashed with the legend. In the shops several icons did not match their rows (engine tune had a heart, rope had a crate). The ✕ glyph is not in Arial, so I now draw it. I also fixed the results rule running past the cut corner.
- **Weakest-ten pass.** I redid the search-zone icon (it was an unclear lamp), fists, locomotive (twice), police-helicopter beam, region coastline (twice), the clothes-shop coat drawing and the results-card dead space. I added icons to the pause menu items, set the shop tabs to start on "ALL", and removed the generic font fallbacks.

## What is still weak
- **Long guns at 24 px** are thin strips about 8 px tall. They read best at 32 or 48 px. In the weapon wheel, use 48.
- The port crane, grenade launcher and side-handle baton icons are the least clear in the set.
- The **Ashford Port icon** is the existing logo on a solid blue square, so it breaks the cream-silhouette style on purpose.
- **The police car icon** uses red and blue together, which breaks the one-accent rule on purpose.
- **map-city has an empty strip east of Sage St.** I don't know what the game has there. Shop and bar positions on the map are made up; only the grid, Halcyon Tower, Shed 4, the marina and the port come from the code.
- **The region map's coastline and north-south distances are guesses.** Only the order along the highway and which side of it each place sits on come from `path.js`. There is no rail line because I couldn't confirm where it runs.
- The detail art in the shops (big icons, a drawn coat, a resprayed sedan) stands in for 3D previews.
- All copy is short placeholder text: Mason's lines, the mission titles, radio station genres, prices and item names. Agent 5 owns the real writing, and radio names belong to agents 5 and 6.

## What I did not check
- **I never saw any of this in a real browser.** All visual checks used my own previewer, which skips dash patterns, clip paths and letter-spacing, renders gradients as one flat colour and does not rotate text. In particular, the phone screens rely on `clip-path` for the rounded screen edge, and the dashed lines (route icon, search ring, restricted zones) have not been seen.
- I checked readability over motion only by placing each screen on a still, busy fake picture, not over the moving game.
- I didn't test any screen at sizes other than 1280 x 720. The tokens say to scale everything by `min(w/1280, h/720)`.
- Text widths are estimates. A long translated or player-supplied string could still overflow its row.
- The game currently loads Rajdhani and Share Tech Mono from Google Fonts. These designs deliberately use only the four allowed system fonts, so switching to them would change the game's current look.
- I made no changes in `sundown-range` and only read it.

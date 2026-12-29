# 2-print: printed matter for Sundown Range

86 SVG pieces. `index.json` lists them all and `index.html` shows each one on a light and a dark ground.

## How it is made
- `tools/build.py` rebuilds everything (one light Python process, about 10 s). The modules are `billboards_a/b`, `newspapers`, `notices`, `menus`, `signs`, `cargo` and `wayfinding`. `tools/lib.py` is a small SVG writer that also draws a PIL preview PNG of each piece into `_preview/`, so the pieces could be checked by eye without a browser. `tools/sheet.py` makes contact sheets.
- Lettering is live `<text>` in Arial, Arial Black, Impact or Georgia. It was not converted to paths: fontTools is not installed and installing it was not allowed. Text is measured with the Windows copies of those fonts and shrunk to fit its box. Newspaper columns are justified with `textLength`.
- Every file has been checked: valid XML, has a viewBox, no script, no href or link, no filter, no image. The largest is 38.5 KB (Herald 01), so everything is under the 40 KB limit.
- Units: big signs use 1 unit = 1 cm or 1 mm. `real_size_metres` in index.json is the real-world size.

## What is done (by kind)
- Billboards 12 x 4 m (20): Halcyon Tower, Copper Cab, Ashford Parcel, Bay Supply Co., the airport, Velvet Mirage, Ashford Herald, Desert Daily, Ashford Port, Fort Redmesa recruiting, Hollis bail bonds, a Prewitt injury lawyer, Dusty Rose Motel, Redrock Diner, Ashford Savings & Trust, Mesa Fizz, Turnbull re-election, the sheriff's drive-sober board, KSUN FM and Jackal Customs.
- Newspapers (4): two Ashford Herald front pages (morning, and a late edition about the player's mayhem) and two Desert Daily front pages. Every paragraph, brief, classified ad and log entry is real readable copy.
- Posters (3), gig flyers (4), missing-cat notices (3: Biscuit, The Admiral, a found cat at Shed 4) and wanted sheets (3: "The Courier", which is the player and mentions Mason; the Leviathan Gang; and a bar-staff job ad).
- Bar menus (3: Velvet Mirage, Ironwood Tavern chalkboard, Rusty Spur letterboard), price lists (4: Copper Cab fares, Bay Supply Co., Jackal Customs, prison commissary) and bus timetables (2: city Route 4, desert coach Route 90).
- Warning and safety signs (7), prison rules (2), army notices for Fort Redmesa (3), airport wayfinding (5) and road and street signs (9, one of which is a sheet of 8 street-name blades).
- Cargo labels and markings (11: door markings for all seven container lines, with ISO 6346 check digits and matching size/type and weights; courier, air-cargo, dangerous-goods and Bay Supply crate labels) and crate stencils (3).
- The pieces refer to each other: the pothole story, the Turnbull billboard and the welcome sign; the $3.20 cab fare on the fare card and in the Herald; Biscuit on the notice and in the Herald; the linen van in the prison rules, the Herald and the Sheriff's log; the coach stopping at the prison. Times on the prison board follow the game's prison day. Charter prices ($1,500 and $3,000) come from docs/AIRPORT.md.

## Names I invented
These are not in the game. Agents 1 and 5 may have used other names for the same things, so check before merging.
- Businesses: Dusty Rose Motel, Hollis & Daughter Bail Bonds (only "CALL HOLLIS." is in the game), Dana Prewitt (lawyer) and Mesa Light (a film production company). Dust & Ember is a sign name already in the game; I used it as the film studio.
- The film: "Heat Shimmer".
- People: Earl, Teo, Hank Dobbs, Ruth Calloway, Gail Turnbull, Chief Doreen Vance and the bylines.
- Routes: Route 4 and Route 90.
- Phone numbers: all are 555-01xx (fictional range).
- Container owner codes: CRVU, BLTU, HLBU, OSTU, VNTU, KSTU, MRDU. I could not check these offline against the real owner-code register, so some may belong to real companies.

## Weak spots
- Lettering is live text, not paths. On a machine without Arial, Impact or Georgia (Linux or Android browsers) it will fall back to other fonts. If the game turns these into canvas textures in the browser, it needs those fonts. Converting to paths later would roughly triple file sizes, and the newspapers would go over 40 KB.
- No SVG was rendered in a real browser (browsers were not allowed). I judged everything from my PIL previews. Two things could look different in a browser:
  - `textLength` justification (newspapers, leader dots) is not shown in the previews.
  - Letter-spacing and rotated text may sit slightly differently.
- Newspaper body text is about 3.6 mm high, so it is only readable when the paper is shown close up as a prop. At 20 m only the masthead and headline read. The Herald 01 file is close to the 40 KB limit.
- Small print on billboards, about 10-12 cm tall, is meant to be read up close. It is not readable at 20 m (the headlines are).
- The illustrations are flat and simple, in a screen-print look. The weakest are the Prewitt gavel (billboard 12), the Mesa Fizz bottles, the newspaper "photos" (grey shapes, not halftone) and the cats.
- The spelling mixes British and American, the way the game already does ("harbour", "kerb" next to "Armored", miles and dollars). British is used in prose ("colour", "licence", "neighbour"); American only where a sign would use it ("Color TV" on the motel, "ARMORED" in the brigade name, "AUTHORIZED" on the army sign).
- Repeats: the seven container doors share one layout, varied by type code, name position and extras. The newspapers use one pool of 18 classified ads, with no repeats within a page.

## What I did not check
- How anything looks in the game engine: mip-mapping of fine text, colour under the game's lighting, and the aspect ratios of the real meshes. Sizes are typical real-world sizes, not measured from the game models.
- Overlap with other agents. I avoided logos and shopfronts, but I put plain-lettered business names on the billboards. The container line names on the doors are plain lettering, not logo designs.
- The spelling was checked by reading the full list of unique words (about 1,700). No dictionary tool was available.
- `_preview/` (about 4 MB of PNGs) is working material, not a deliverable. It can be deleted.
- Rule note: one fix script and two helper snippets were first written to the system temp folder by mistake. I moved them into `tools/` within minutes and then deleted them. Nothing of mine is left outside `2-print`.

# 5-story: notes

## What is done

| file | contents | count |
|---|---|---|
| `characters.json` | characters, each with role, the body kind already in the game, where they are found, wants, secret, fears, a voice description, tics and 5 sample lines | 12 |
| `missions_act1.json` | Act 1, "Honest Work": tutorial, courier, taxi, harbour, crane watch, train | 10 |
| `missions_act2.json` | Act 2, "Favours": turf convoy, bar raid, teller drawers, Velvet Mirage, fort pass, briefcase and train, charter, freighter, airport taxi, courier swap | 10 |
| `missions_act3.json` | Act 3, "Heat": vault, boat escape, linen van, prison riot, Leviathan, payroll, container, jet, tower, runway finale | 10 |
| `taxi_lines.json` | passenger lines in 10 groups (pickup, destination, day, night, smooth, rough, crash, police, tip, no tip) | 200 |
| `passersby.json` | street remarks in 10 groups (city, port, beach, airport, night, bumped, gun drawn, shots, near miss, player wanted) | 150 |
| `police_radio.json` | sheriff radio calls keyed by game event, 6 speakers, invented signal codes | 60 |
| `news.json` | news items, each with a `trigger`, a `condition` and an outlet (Ashford Herald, Desert Daily, radio bulletin) | 40 |
| `radio.json` | stations, each with idents, hosts with voices and lines, and 4 adverts | 5 |
| `index.json` | 69 entries (12 characters, 30 missions, 20 line groups, police radio, news, 5 stations) | |
| `index.html` | every piece side by side on a light and a dark background | |
| `tools/check.py` | checks counts, required fields, givers, every line under 90 characters (headlines under 60), duplicates, em dashes | |
| `tools/build_index.py` | writes index.json and index.html from the content files | |
| `tools/patch_samples.py` | the one-off script that swapped in new character sample lines (kept as a record) | |

`python -I tools/check.py .` last result: **910 lines checked, longest 89 characters, NO PROBLEMS** (no repeated lines anywhere, no em dashes).

Every mission has: giver, type, summary, places, steps, fail conditions, pay (cash and a note), expected stars,
`uses` (the existing game features it relies on) and `new_glue` (the scripting it would still need). Mission
dialogue lines are `{ who, text }`. Five minor speakers have `npc_*` ids and are not in characters.json:
courier contact, Tobias the fare, the gate officer, the Grease boss, Marta the source.

### How it fits the game (checked against the game source)
- Jobs and names come from `src/road/jobs/plan.js` (Shed 4, the marina, ranks such as DEPOT MANAGER and FLEET OWNER).
- Streets and shops come from `city/furniture.js` and `city/layout.js` SHOPS. Bar names come from `bar/signs.js`. Airlines come from `airport/liveries.js`.
- Mechanics are used as the docs describe them:
  - bank: drawers $2-3.5k, drill 6 s, vault $185,000
  - Fort Redmesa: pass $5,000 for 3 min, payroll $30,000, briefcase $15,000, restricted areas
  - prison: linen van 9-11 and hold [C], riot, 20 respect to join a crew, soups as money
  - railway: $10 fare, police stakeout at the next station, police don't chase you aboard
  - airport: charters at $1,500 and $3,000; you lose stars above 120 m and 45 m/s; departures hold while you are on the runway
  - five stars only in the Leviathan or an aircraft; taxi pick-up within 13 m; the penthouse wardrobe takes off a star
- The story's villain (Teodor Quill) runs Ashford Savings & Trust, the bank already in the game. His money moves in Corvane containers, so the port's real crane-to-lorry cargo becomes part of the plot (m08 sets it up, m27 pays it off).

## Rounds and rewrites
1. First drafts of everything.
2. The check script found 4 lines over 89 characters and 44 repeated lines (character samples copied mission lines). All character samples were rewritten as new lines. Shortened the long lines. Fixed repeats between missions (the crane line, the Leviathan radio call).
3. Review for consistency and feasibility:
   - A "Halbrecht ship" line sat in the Kestrel Line mission. Fixed.
   - Removed made-up details that aren't in the game: a newsroom on "floor nine" and a lift that plays music.
   - The game has no weekdays, so "Thursday" stays only as Quill's joke.
   - m24 had no arrest step. Added one.
   - The m30 runway fight was vague. It now names three stars and police cars trying to push you off.
   - Lupe called the player "a man". The game never says the player's gender, so this is now neutral.
   - Dunmore's "Copy that" clashed with Rollo's "copy, copy". Dunmore now says "Over."
4. Rewrote the ten weakest items:
   - m22 was a second train-stakeout mission, the same as m16. It is now "Somebody Buy a Boat", a sea escape that uses the police radio joke that the sheriff owns no boats.
   - Replaced 2 vague taxi pick-up lines and 3 flat passer-by lines.
   - Rewrote news n18 and police call pr05.
   - Mason's m01 line now teaches the wardrobe. Wren's m29 line and one m12 line are tighter.

## What is weak
- **Missions need new code.** There is no mission system in the game. Every mission lists its `new_glue`. The hardest ones are:
  - m03 and m14: a civilian car that follows you, or one you have to tail
  - m27: opening a lorry's container
  - m30: Quill as a passenger on a departing airliner, plus a 90 s runway timer
  - m23 and m24: Kettle as someone you can talk to, with errands
- **Some feature details are guesses from the docs, not checked in play:**
  - m18: whether the freighter's wheelhouse can be reached on foot
  - m22: whether cars on the quay keep seeing a boat 400 m out
  - m27: whether lorries stop for long enough at their drops
  - m30: whether police will push a car parked on the runway
- **Some lines are repeated on purpose** across files as running jokes. Examples: Delphine's "boats aren't lost, they're somewhere wet", Reyes's "Noted", Mason's marks out of ten. Players who see everything may find these too frequent.
- **Mason is the giver of only three missions.** The friendship carries the frame (m01, m22, m30), but there is no mission about his debt alone.
- **The radio station styles are my guesses.** Agent 6 makes the radio loops and I could not coordinate with them, so the styles may not match their five loops: dusty country, harbour jazz, garage punk, talk, synth-pop.
- **Tone is uneven in places.** The Desert Daily and Static 88 are broader than the rest by design. A few taxi lines lean on the same kind of joke: "X. Y. Z, fine."

## What I did not check
- I did not run or open the game. All mechanics come from `docs/*.md` and a few source files: jobs, layout, bar names, liveries, charters, boats, club, hauler.
- Every line is invented. I did not search the web for any of them, so an accidental match with an existing phrase can't be ruled out. Common idioms are deliberately twisted, for example "a watched kettle".
- I did not check how the lines fit on screen. They are under 90 characters, but I haven't seen them in the game's HUD font.
- The prison sign in `prison/signs.js` calls a paper "THE SUNDOWN HERALD", but the brief says Ashford Herald. I used Ashford Herald throughout.
- I did not match names against the other agents' folders (for example, agent 1's forty businesses). The adverts use only shop names that are already in the game, plus Halcyon Tower, Ashford Savings & Trust, Fort Redmesa and the railway.

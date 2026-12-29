"""One-off: replace characters' sample_lines with lines that are not reused in missions."""
import json, sys, os
root = sys.argv[1]
p = os.path.join(root, 'characters.json')
d = json.load(open(p, encoding='utf-8'))
NEW = {
  'mason': [
    "I made coffee. Then I drank it. I'll make more. Probably.",
    "Helicopter. Two helicopters. That's bad. I didn't know they came in pairs.",
    "I'm not scared of boats. Boats are scared of me. That's why they wobble.",
    "Good shot. I mean bad. I mean, good for us. Bad for the lamp.",
    "If we live through this I'm getting the big noodles. The family size. Anyway."
  ],
  'gus_marrow': [
    "Rule four: a signature is a promise. Rule five: forge nothing in my sight.",
    "Fourteen kilos, three doors, twenty-two minutes. Clock's running, driver.",
    "The van's dented. I've named the dent. It's called 'your wages'.",
    "I don't do favours. I do schedules. Favours are schedules that lie.",
    "You've delivered sixty boxes on time. Sit down. No. Stand. Go."
  ],
  'rollo_pike': [
    "Sunshine, you're live! Lady on Juniper St wants a calm driver. Pretend.",
    "Weather: hot. Traffic: hotter. Passengers: hottest. Copy, copy.",
    "Car twelve, your passenger left a trombone. Car twelve? Anyone? Trombone?",
    "I'm not saying I know everyone. I'm saying everyone knows my number.",
    "Silence on the radio, Sunshine. I hate it. Say anything. Say 'taxi'."
  ],
  'delphine_vasko': [
    "Barometer's dropping. So's the price of lemons. Something's coming in.",
    "That tug's skipper is a squall in boots. Don't cross his bow.",
    "Fuel at 1900, crew change at 2100, lies at any hour.",
    "I log everything. Ships, cargo, and who stands too close to Corvane boxes.",
    "Steady. Steady. Now you're a boat person. Don't tell anyone."
  ],
  'teodor_quill': [
    "Please, sit. The chair is leather. So, regrettably, is my patience.",
    "Every account balances eventually. Some with money. Some with people.",
    "Crime is such an ugly word. I prefer 'unscheduled redistribution'.",
    "The Herald is a hobby for people who can't afford lawyers.",
    "I never threaten. I forecast. The forecast is unsettled, with losses."
  ],
  'opal_reyes': [
    "Licence, registration, and the reason there's a bumper in your back seat.",
    "Two stars, a mailbox and a fish stall. You're having a week, citizen.",
    "I've been on this job nineteen years. You're my favourite headache.",
    "I could arrest you now. Or I could finish my coffee. Coffee wins. Today.",
    "Somebody's paying Quill's fines. I'll find out who. Then I'll fine them."
  ],
  'nico_saltash': [
    "My friend, my friend. Look at this car. Look at it. It has feelings.",
    "We don't steal. We liberate vehicles from boring owners.",
    "Picture this: a mural of you. Huge. Teeth like that jackal. Iconic.",
    "Debt is a relationship. Ours is very committed.",
    "The turf is not a block. It's a vibe with a basketball court."
  ],
  'wren_calloway': [
    "Off the record? Everything's off the record until it's on the front.",
    "BANKER SEEN NEAR BOAT. Not a headline yet. Give me a week.",
    "The Desert Daily used six exclamation marks yesterday. Six. On a lorry.",
    "I counted. You said 'no comment' forty words ago. Very quotable.",
    "I'm not brave. I'm curious. It looks the same from a distance."
  ],
  'hollis_dunmore': [
    "Inventory is a state of mind. Mine is relaxed.",
    "The tank was never here. The paperwork says so, and paperwork outranks me.",
    "Operation Long Lunch is a go. Copy that. Please hold my calls.",
    "I salute the flag, the general, and anyone carrying cash.",
    "Inspections are scheduled for Monday. I've scheduled a fever."
  ],
  'lupe_ortega': [
    "Sit. Drink. Tell me what you want, and what you'll pay to want it.",
    "Fridays the floor is full. Saturdays I count. Sundays I forgive.",
    "Sweetheart, half this city owes Quill. The other half owes me.",
    "That's a lovely jacket. Keep the gun inside it and we'll stay friends.",
    "One night of trouble costs me a week. Don't cost me a week."
  ],
  'kettle_abernathy': [
    "Patience is soup, young blood. Add water and wait.",
    "Never trust a man with two blankets. Where'd he get the second blanket?",
    "Grease have the screwdrivers. Linen Crew have the sheets. I have the time.",
    "Three soups for a rumour. Five for a true one.",
    "The warden's a fair man. Fair as in pale. Never goes out in the yard."
  ],
  'ines_varga': [
    "Roger. Wind's light, sky's clear, bank account's in a steep descent.",
    "Checklist for dinner: fork, knife, someone else paying.",
    "I've landed on that strip in the dark. Twice. Once on purpose.",
    "Bravo, bravo. That's not praise, that's the taxiway.",
    "The jet has a name. I won't say it. The last owner might be listening."
  ]
}
for c in d['characters']:
    c['sample_lines'] = NEW[c['id']]
json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('patched', len(NEW))

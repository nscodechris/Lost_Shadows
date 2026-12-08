# Lost Shadows v4.0.3 — Cinematic UX & Combat Balance

Based on the uploaded v4.0.1 source, the v4.0.2 upgrade and viewport hotfixes.
No artwork, music, database schema, API credentials or save migrations are included.
Stop the server before installing; make a spare save slot before trying new fights.

## UX
Restores dialogue as a translucent panel over the painting, not a row below it.
The existing protected exit rail remains outside the painting. A Hide/Show dialogue
button gives access to covered hotspots. Rewards layer above dialogue and the
dialogue returns when the reward is dismissed. Desktop restores a compact
horizontal pouch; short landscape phones retain the side pouch. Battle uses
its own party status and no duplicate bottom HUD. Very wide battle frames
preserve the complete painting except in explicit immersive mode; exploration
uses a blurred duplicate of its existing art behind the uncropped painting.
No new art needed.

## Balance audit and tuning
- Original level 1–2 basic attack/spell and regular enemy calculations retained.
- New encounters are tagged with a balance version. Existing saved battle HP,
  damage and MP cost rules remain legacy until that encounter ends; learned
  ranks are accessible in both. Level-up recovery applies on future level-ups.
- Enemy level uses the rounded-up mean of the party (including fallen heroes).
  Normal encounter caps: Crossing/Abreheim 8, mountains 12, snow 14, forest 16.
  Bosses scale to party level (current level cap 20).
- Hero base stats, equipment, XP thresholds, materia unlock thresholds,
  inventory, and saved AP/XP are not rewritten.
- At levels 3+, peer HP is capped at 91% of max hero HP; species modifiers make
  giants 125%, dragons 115%, spiders 80%, snakes 88%, lizards 100% of peer HP.
  Boss HP uses 2.4x, 3.0x, 3.6x peer HP instead of 1.45x, 1.65x, 1.9x.
- Physical base weapon damage is about 29% of peer HP with starter weapon,
  with relative weapon power and attack modifiers. Magic uses a square-root
  power curve: base Fire ~22%, Fire2 ~35%, Fire3 ~62% of peer HP, before
  resistances. Level 1–2 base spells retain their original damage.
- New combat MP costs are at least the catalogue cost, with a max-MP-relative
  floor: base 3.5%, tier 2 9%, tier 3 18%; Heal 12%, Heal2 22%.
  Learned lower ranks remain available. Existing `magic:fire` clients still
  select the highest rank; the new UI explicitly sends a chosen learned rank.
- Heal/Heal2 restore 32%/64% of hero maximum HP at level 3+; defence, armour
  and defending mitigate regular/boss attacks. Poison is 7% of the hero's own
  max HP per tick in modern level-3+ encounters; legacy low-level rules remain.
- Boss attack multipliers 1.20/1.35/1.50 apply independently of inflated HP.
- Level-up adds the increase in max HP/MP to current HP/MP, preserving missing
  points rather than leaving a full hero injured after leveling.
- XP per equal-level enemy at level 4+ is at least ceil(next threshold/40),
  while AP remains based on the original reward, not accelerated XP.
- This is initial tuning, not a guarantee of balance. Bosses retain their
  existing one-enemy combat logic, not new multi-phase attack patterns.
  Shop economy, potion/ether effects, spell immunities, level cap and
  story locks are otherwise retained. The legacy Life catalogue row is not
  a purchasable implemented revival spell; a full targeted revival system
  and Chapter II economy/levels are outside this release.

## Tic-tac-toe
First to three wins is retained. The rival still takes an immediate win.
She sometimes misses a block, with assistance after two non-winning rounds.
The player still has to make legal moves and complete three winning rounds;
the existing Iron Gloves reward and losing-match consequence remain.

## Reproducible simulation output
The following is offline synthetic play, not a human gameplay test.
Strong spell ranks and gear are granted for testing only, not in gameplay.
The policy selects strong attacks/spells and uses potions when low; ethers
are available but this simple policy does not use them. No live save is used.

```
LEVEL  HERO HP  PEER HP OLD FIRE3 NEW FIRE3  NEW STRIKE  FIRE3 MP  XP/PEER
    1       14       13       124         8           9        52       12
    2       48       44       194        27          20        52       18
    3      113      103       272        64          30        52       24
    4      218      199       391       124          58        52       29
    5      382      347       527       216         101        52       34
    6      615      559       703       348         162        52       50
    8     1364     1240      1195       772         360        52      106
   10     2619     2381      1882      1482         690        63      195
   12     4444     4040      2818      2514        1172        93      329
   15     8215     7469      4622      4648        2166       148      634
   18     9999     9100      5780      5663        2639       180     1102
   20     9999     9100      5984      5663        2639       180     1527

Seeded simulations: full HP/MP, Excalibur, heavy armour, 8 potions, 4 ethers, both heroes know Fire3 and Ice3. 100 seeds each.
Lv 3 crossing       wins 100/100 | median hero actions on wins 6.0
Lv 3 lion_door      wins 100/100 | median hero actions on wins 7.0
Lv 3 snow_pass      wins 100/100 | median hero actions on wins 8.5
Lv 3 forest_depths  wins 100/100 | median hero actions on wins 11.0
Lv 6 crossing       wins 100/100 | median hero actions on wins 4.0
Lv 6 lion_door      wins 100/100 | median hero actions on wins 6.0
Lv 6 snow_pass      wins 100/100 | median hero actions on wins 7.0
Lv 6 forest_depths  wins 100/100 | median hero actions on wins 8.5
Lv10 crossing       wins 100/100 | median hero actions on wins 2.0
Lv10 lion_door      wins 100/100 | median hero actions on wins 5.0
Lv10 snow_pass      wins 100/100 | median hero actions on wins 6.0
Lv10 forest_depths  wins 100/100 | median hero actions on wins 7.0
Lv15 crossing       wins 100/100 | median hero actions on wins 2.0
Lv15 lion_door      wins 100/100 | median hero actions on wins 5.0
Lv15 snow_pass      wins 100/100 | median hero actions on wins 6.0
Lv15 forest_depths  wins 100/100 | median hero actions on wins 7.0
Lv20 crossing       wins 100/100 | median hero actions on wins 2.0
Lv20 lion_door      wins 100/100 | median hero actions on wins 5.0
Lv20 snow_pass      wins 100/100 | median hero actions on wins 6.0
Lv20 forest_depths  wins 100/100 | median hero actions on wins 7.0
\nLevel 6, starting weapons, no armour, 3 potions, 1 ether, learned Fire3 and Ice3:
lion_door      wins 100/100 | median hero actions on wins 6.0
snow_pass      wins 100/100 | median hero actions on wins 8.0
forest_depths  wins 100/100 | median hero actions on wins 11.0
Tic-tac-toe: 200/200 won by a simple win/block/centre/corner policy.
```

## Verification
127 engine tests executed: 121 passed; six artwork-dependent cases failed
because this source-only environment lacks the paintings and coverage CSV.
All nine new balance unit tests passed. Existing 24 responsive fixture checks
and 14 new on-art dialogue checks passed in Chromium. JavaScript presentation
and soundtrack checks passed. Django integration and real-browser tests with
the complete game assets must be run on the user's machine. Two new Django
integration assertions are included; not executed here. No new API calls.

Run:
```
python manage.py check
python manage.py test game engine
node scripts/test_presentation.js
node scripts/test_audio402.js
python scripts/test_viewport402.py
python scripts/test_dialogue403.py
python manage.py test scripts.test_live_viewport402
python scripts/audit_balance403.py
```

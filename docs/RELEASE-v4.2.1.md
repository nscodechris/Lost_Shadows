# Lost Shadows v4.2.1 — The Forgotten Road

Original chapter expansion inspired by the adventure structure of Broken Sword and the progression/equipment structure of classic RPGs. No external game code or dialogue copied.

Research starting points:
- https://gamefaqs.gamespot.com/ps/197341-final-fantasy-vii/faqs
- https://gamefaqs.gamespot.com/ps/197341-final-fantasy-vii/faqs/45703
- https://gamefaqs.gamespot.com/pc/681042-broken-sword-5-the-serpents-curse-part-i/faqs/75498
Some GameFAQs pages did not load, so this is not a comprehensive reading of every guide.

New adventures require the courier route: help Rowan, Asta and Ilyra; discover and combine physical objects; complete the existing regional trials; unite the three charts and reopen the dark alley road. The root and winter gate trials use inventory interactions on this route. Snow chest and moonwell retain their existing rune trials. Old adventures keep their original path until visiting a new story NPC; completed adventures remain completed. Existing flags, gil and inventory are not reset.

30 optional image jobs: 11 scenes (4 new, 7 variations), 3 portraits, 16 objects. Generate with chapter_one_art421.py, using --limit 30 --workers 4 --image-rpm 12 --quality high --model gpt-image-2.5-sunburst --execute only when authorizing paid requests. Existing v4.2.0 artwork must be installed as references. Review candidates before importing; inspect object positioning. Combined items reference earlier candidates. The existing engine can use fallback scenery and item labels until art is installed. No new audio generation necessary; existing environmental audio reused. No database migration or deployment changes.

Dialogue portrait CSS restricted to the portrait, preventing a full-width scene image override. Prices increase for premium gear, magic and some consumables; custom catalogue overrides retained; old wallets untouched.

Tests: 143 engine tests and 9 Chromium portrait/dialogue fixtures passed. Later combat in the route test uses level-6 hero fixtures; not a full economy simulation. Three Django integration tests supplied but not executed here. Physical Safari and generated asset appearance need manual review. Run full Django and browser regression suite locally.

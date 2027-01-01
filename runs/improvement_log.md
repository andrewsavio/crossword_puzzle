# Improvement log

Written by `run.py`. The goal is for each persona to solve 5 or 6 of the 8 words.

| Round | News of | sports fan | entertainment fan | current affairs fan | On target |
|---|---|---|---|---|---|
| 1 | 2026-12-18 | 3 | 6 | 8 | 1 of 3 |
| 2 | 2026-12-23 | 8 | 7 | 7 | 0 of 3 |
| 3 | 2026-12-26 | 5 | 7 | 6 | 2 of 3 |
| 4 | 2026-12-27 | 6 | 6 | 6 | 3 of 3 |
| 5 | 2026-12-28 | 6 | 6 | 4 | 2 of 3 |

## Round 1: news of 2026-12-18

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 3 of 8 | yes |
| entertainment fan | 6 of 8 | no |
| current affairs fan | 8 of 8 | no |

**On target (5 or 6):** 1 of 3 personas.

**Words used:** 3 current affairs body, 2 entertainment body, 1 entertainment headline, 2 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the current affairs fan to solve 98% of current affairs words that appear only inside a story. Before this round it expected 50%.
- It now expects the current affairs fan to solve 98% of entertainment words that appear only inside a story. Before this round it expected 50%.
- It now expects the current affairs fan to solve 97% of sports words that appear in a headline. Before this round it expected 50%.
- It now thinks crossing letters start to help once 25% of a word is filled in, not 35%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** There were no earlier rules, so all six are new: sports_fan solved only 3 of 8, entertainment_fan hit the target with 6, and current_affairs_fan solved all 8, so the rules add headline and sports words and two-route clues while making current-affairs clues less of a giveaway for news followers. This is one puzzle of eight words, and headline words were also the oblique sports and entertainment ones, so the headline and sports rules are provisional and should be checked against the next results.

**Its clue rules now:**

- Take at least half of the words from headlines. Use a word found only in the body when its clue can be solved without having read the story. (evidence: BRONZE, DHOKHA, NAMIBIA, CROW, PHARMACY, MIAMI, TIHAR, CATAMARAN)
- Offer plenty of sports words, about a third of the list, spread over several sports. Prefer medals, countries, teams and common sporting terms that non-fans also know. (evidence: BRONZE, NAMIBIA)
- In every clue, direct ones included, give two separate routes to the answer: a plain definition or general-knowledge fact, plus a news detail, wordplay or a partner phrase. (evidence: BRONZE, NAMIBIA, DHOKHA, CATAMARAN)
- For places and institutions, don't rely on which event was held there or who is linked to it. Add a well-known feature of the place itself, such as geography, a landmark or a nickname. (evidence: MIAMI, TIHAR, NAMIBIA)
- Make the clue read as one clear sentence pointing at the exact answer. Don't leave half a saying or quote for the reader to complete unless the missing word is the answer and the rest is very familiar. (evidence: PHARMACY, DHOKHA)
- For politics, policy and world news, make the medium and oblique clues need a real step of inference for someone who follows the news, but build that step on everyday knowledge, not on a detail from the story. (evidence: PHARMACY, CATAMARAN, MIAMI)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 50% -> 92% | 50% -> 95% | 50% -> 98% |
| sports, headline, enough letters | 50% -> 75% | 50% -> 82% | 50% -> 97% |
| entertainment, headline, few letters | 50% -> 91% | 50% -> 93% | 50% -> 98% |
| entertainment, headline, enough letters | 50% -> 75% | 50% -> 82% | 50% -> 96% |
| current affairs, headline, few letters | 50% -> 88% | 50% -> 91% | 50% -> 97% |
| current affairs, headline, enough letters | 50% -> 75% | 50% -> 82% | 50% -> 96% |
| sports, body, few letters | 50% -> 12% | 50% -> 45% | 50% -> 98% |
| sports, body, enough letters | 50% -> 25% | 50% -> 66% | 50% -> 98% |
| entertainment, body, few letters | 50% -> 9% | 50% -> 67% | 50% -> 98% |
| entertainment, body, enough letters | 50% -> 25% | 50% -> 66% | 50% -> 99% |
| current affairs, body, few letters | 50% -> 8% | 50% -> 23% | 50% -> 99% |
| current affairs, body, enough letters | 50% -> 25% | 50% -> 74% | 50% -> 99% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 35%). The creator works this out from the plays.

</details>

## Round 2: news of 2026-12-23

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 8 of 8 | no |
| entertainment fan | 7 of 8 | no |
| current affairs fan | 7 of 8 | no |

**On target (5 or 6):** 0 of 3 personas.

**Words used:** 1 current affairs body, 2 current affairs headline, 2 entertainment headline, 1 sports body, 2 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the sports fan to solve 65% of sports words that appear only inside a story. Before this round it expected 25%.
- It now expects the current affairs fan to solve 65% of sports words that appear only inside a story. Before this round it expected 96%.
- It now expects the sports fan to solve 43% of current affairs words that appear only inside a story. Before this round it expected 15%.
- It now thinks crossing letters start to help once 30% of a word is filled in, not 25%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** The first puzzle was uneven (sports fan 3 of 8, the others 6 and 8) and the second too easy (8, 7 and 7), so I replaced the blanket calls for plenty of sports and two helpful routes in every clue with a balance of easy and specialist words, plus a limit on giveaways. I kept the rules on place features and clear sentences because MIAMI and PHARMACY failed without them, while GURUGRAM and KASHMIR, clued by well-known features, were solved by everyone.

**Its clue rules now:**

- Aim for words that two of the three readers will get and one may miss. Of about 48 words, make roughly a third easy for everyone. Split the rest evenly between sports, entertainment and current affairs words that favour that section's followers. (evidence: JUDOKA, CROW, TIHAR, CATAMARAN, BEST, GILL, KASHMIR)
- Limit giveaways: few very common short words, star surnames clued by first name, or famous places clued by their best-known feature. When you do offer one, make its medium and oblique clues need a real step of inference, and don't spell out part of the answer. (evidence: BEST, GILL, GULF, BARLEY, KASHMIR, GURUGRAM)
- For sports, mix familiar words (medals, countries, teams) with some specialist ones (terms for athletes, equipment, techniques, lesser-covered sports). The familiar ones suit everyone, while the specialist ones challenge non-fans. (evidence: BRONZE, NAMIBIA, GILL, JUDOKA)
- Give every clue a fair route that needs no knowledge of the story: a plain definition, a general-knowledge fact or clear wordplay. In easy words add a second route. In specialist words let the second route be a news detail that only followers will recognise. (evidence: BRONZE, DHOKHA, ACTOR, KASHMIR, JUDOKA, CATAMARAN)
- Never identify a place only by an event held there or a person linked to it. Add geography, a landmark, a nickname or the origin of its name, choosing a less obvious feature if the place is very famous. (evidence: MIAMI, TIHAR, GURUGRAM, KASHMIR, NAMIBIA)
- Write one clear sentence that points to the exact answer. Don't rely on an unfinished phrase, a missing quote or a little-known award symbol as the main hint. Use body-only words sparingly, and only with a clue that works without the story. (evidence: PHARMACY, CROW, MIAMI, BARLEY)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 92% -> 99% | 95% -> 99% | 98% -> 100% |
| sports, headline, enough letters | 75% -> 95% | 82% -> 95% | 97% -> 98% |
| entertainment, headline, few letters | 91% -> 99% | 93% -> 99% | 98% -> 100% |
| entertainment, headline, enough letters | 75% -> 96% | 82% -> 96% | 96% -> 98% |
| current affairs, headline, few letters | 88% -> 99% | 91% -> 99% | 97% -> 100% |
| current affairs, headline, enough letters | 75% -> 95% | 82% -> 95% | 96% -> 98% |
| sports, body, few letters | 12% -> 53% | 45% -> 31% | 98% -> 60% |
| sports, body, enough letters | 25% -> 65% | 66% -> 74% | 98% -> 93% |
| entertainment, body, few letters | 9% -> 28% | 67% -> 65% | 98% -> 85% |
| entertainment, body, enough letters | 25% -> 65% | 66% -> 74% | 99% -> 95% |
| current affairs, body, few letters | 8% -> 22% | 23% -> 21% | 99% -> 88% |
| current affairs, body, enough letters | 25% -> 74% | 74% -> 84% | 99% -> 96% |

"Enough letters" means at least 30% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

## Round 3: news of 2026-12-26

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 5 of 8 | yes |
| entertainment fan | 7 of 8 | no |
| current affairs fan | 6 of 8 | no |

**On target (5 or 6):** 2 of 3 personas.

**Words used:** 2 current affairs body, 2 entertainment body, 2 sports body, 2 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the sports fan to solve 20% of entertainment words that appear only inside a story. Before this round it expected 40%.
- It now expects the current affairs fan to solve 46% of sports words that appear only inside a story. Before this round it expected 65%.
- It now expects the current affairs fan to solve 74% of entertainment words that appear only inside a story. Before this round it expected 92%.
- It now thinks crossing letters start to help once 25% of a word is filled in, not 30%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** I dropped the advice to use body words sparingly, because all 11 headline words were solved by everyone while 10 of the 13 body words were missed by at least one reader. I also shifted the harder words towards sports, since the entertainment and current affairs fans often solve 7 or 8 while the sports fan swings from 3 to 8, though only two sports words support this so far.

**Its clue rules now:**

- Treat words from headlines as the easy group: every reader solved all of them, at every clue level. Limit them to about a third of the 48, spread across the sections. (evidence: BRONZE, DHOKHA, NAMIBIA, GILL, GURUGRAM, BEST, GULF, ACTOR, KASHMIR, BENONI, PUNJAB)
- Take about two-thirds of the words from article bodies, since all the misses come from there. Choose words that one or two readers are likely to miss, and limit everyday words such as simple crops, scores or activities, which everyone gets. (evidence: CROW, CATAMARAN, PHARMACY, TIHAR, MIAMI, JUDOKA, STADIUM, NEGEV, DEBUT, NOVEL, BARLEY, TIED, YOGA)
- Make sports the largest share of the body words: terms for athletes, venues, equipment, techniques and lesser-covered sports. These can stretch the entertainment and current affairs fans, who solve too much, while the sports fan still scores. (evidence: JUDOKA, STADIUM)
- Offer fewer entertainment and current affairs body words than sports ones, because the sports fan is usually the one who misses them. Include some that also test the other non-sports reader. (evidence: CROW, CATAMARAN, TIHAR, NEGEV, NOVEL, PHARMACY, MIAMI, DEBUT)
- Do not count on clue level to set difficulty: direct clues were missed and oblique ones solved by all. Choose the word for difficulty, then give all three clues a fair route that works without the story: a definition, general fact or clear wordplay. (evidence: JUDOKA, STADIUM, NEGEV, PHARMACY, BRONZE, DHOKHA, NAMIBIA, ACTOR, BARLEY)
- Write one complete sentence pointing to a single answer. Give places geography, a landmark or a name origin as well as the news link, and never lean on an event alone, an unfinished phrase or an obscure award symbol. (evidence: GURUGRAM, BENONI, PUNJAB, KASHMIR, MIAMI, PHARMACY, CROW)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 99% -> 99% | 99% -> 99% | 100% -> 100% |
| sports, headline, enough letters | 95% -> 96% | 95% -> 98% | 98% -> 99% |
| entertainment, headline, few letters | 99% -> 99% | 99% -> 99% | 100% -> 99% |
| entertainment, headline, enough letters | 96% -> 97% | 96% -> 98% | 98% -> 99% |
| current affairs, headline, few letters | 99% -> 99% | 99% -> 99% | 100% -> 99% |
| current affairs, headline, enough letters | 95% -> 97% | 95% -> 98% | 98% -> 99% |
| sports, body, few letters | 53% -> 57% | 31% -> 23% | 60% -> 26% |
| sports, body, enough letters | 65% -> 80% | 74% -> 89% | 93% -> 94% |
| entertainment, body, few letters | 28% -> 12% | 65% -> 77% | 85% -> 39% |
| entertainment, body, enough letters | 65% -> 73% | 74% -> 86% | 95% -> 96% |
| current affairs, body, few letters | 22% -> 14% | 21% -> 23% | 88% -> 76% |
| current affairs, body, enough letters | 74% -> 84% | 84% -> 94% | 96% -> 96% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 30%). The creator works this out from the plays.

</details>

## Round 4: news of 2026-12-27

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 6 of 8 | no |
| entertainment fan | 6 of 8 | no |
| current affairs fan | 6 of 8 | no |

**On target (5 or 6):** 3 of 3 personas.

**Words used:** 2 current affairs body, 1 current affairs headline, 1 entertainment body, 2 sports body, 2 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the current affairs fan to solve 64% of entertainment words that appear only inside a story. Before this round it expected 74%.
- It now expects the sports fan to solve 80% of sports words that appear only inside a story. Before this round it expected 73%.
- It now expects the sports fan to solve 16% of entertainment words that appear only inside a story. Before this round it expected 20%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** The latest puzzle put all three readers on 6 of 8, so I kept the headline/body split and the sports-led body mix. I now say which reader each section's body words stretch, because every missed word was still solved by its own section's fan, and I added surnames as useful sports words.

**Its clue rules now:**

- Take about a third of the 48 words from headlines, spread across the three sections. These are the safe words: every reader has solved every one, at every clue level, even unusual names. (evidence: BRONZE, DHOKHA, NAMIBIA, GILL, GURUGRAM, BEST, GULF, ACTOR, KASHMIR, BENONI, PUNJAB, THROWBALL, HORNBILL)
- Take about two-thirds from article bodies, since every miss comes from there. Prefer specialist words the section's own fan will know but others may not; keep everyday activities, crops and score words to a few, because everyone gets them. (evidence: JUDOKA, BRITS, DIPTYCH, GOKUL, CATAMARAN, PHARMACY, YOGA, TIED, SLAM, BARLEY)
- Make sports the largest group of body words: athletes' surnames, venue words, and terms for competitors or techniques. When these are hard, the sports fan still solves them and both other readers miss. (evidence: JUDOKA, STADIUM, BRITS)
- Still offer a solid set of entertainment and current affairs body words, as these are what the sports fan misses. Include arts and film-craft terms that can also stretch the current affairs fan, and place, institution or scheme names that can also stretch the entertainment fan. (evidence: CROW, TIHAR, DEBUT, NOVEL, DIPTYCH, CATAMARAN, PHARMACY, MIAMI, NEGEV, GOKUL)
- Set difficulty by the choice of word, not the clue level: direct clues get missed and oblique ones get solved by all. At every level include a fair route that works without the story, such as a definition, general fact or clear wordplay. (evidence: JUDOKA, STADIUM, BRITS, MIAMI, BRONZE, DHOKHA, NAMIBIA, BARLEY, ACTOR)
- Write one complete sentence pointing to a single answer. Give places a region, landmark or name origin, and give surnames a first name plus role; never rely on an event alone, an unfinished phrase or an obscure symbol. (evidence: GURUGRAM, PUNJAB, BENONI, HORNBILL, GILL, MIAMI, PHARMACY, CROW)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 99% -> 100% | 99% -> 100% | 100% -> 100% |
| sports, headline, enough letters | 96% -> 98% | 98% -> 99% | 99% -> 99% |
| entertainment, headline, few letters | 99% -> 99% | 99% -> 99% | 99% -> 100% |
| entertainment, headline, enough letters | 97% -> 98% | 98% -> 99% | 99% -> 99% |
| current affairs, headline, few letters | 99% -> 99% | 99% -> 99% | 99% -> 100% |
| current affairs, headline, enough letters | 97% -> 98% | 98% -> 99% | 99% -> 99% |
| sports, body, few letters | 57% -> 64% | 23% -> 18% | 26% -> 20% |
| sports, body, enough letters | 80% -> 88% | 89% -> 93% | 94% -> 96% |
| entertainment, body, few letters | 12% -> 9% | 77% -> 79% | 39% -> 28% |
| entertainment, body, enough letters | 73% -> 80% | 86% -> 89% | 96% -> 96% |
| current affairs, body, few letters | 14% -> 12% | 23% -> 18% | 76% -> 77% |
| current affairs, body, enough letters | 84% -> 90% | 94% -> 96% | 96% -> 97% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

## Round 5: news of 2026-12-28

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 6 of 8 | no |
| entertainment fan | 6 of 8 | no |
| current affairs fan | 4 of 8 | no |

**On target (5 or 6):** 2 of 3 personas.

**Words used:** 2 current affairs body, 1 current affairs headline, 2 entertainment body, 2 sports body, 1 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the current affairs fan to solve 48% of entertainment words that appear only inside a story. Before this round it expected 64%.
- It now expects the current affairs fan to solve 35% of sports words that appear only inside a story. Before this round it expected 46%.
- It now expects the entertainment fan to solve 35% of sports words that appear only inside a story. Before this round it expected 43%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** I replaced "make sports the largest group" with an even split of body words, because hard sports words make both other readers miss: the latest puzzle paired two with two hard entertainment words and left the current affairs fan on 4 of 8, while the day before, one hard word per section gave everyone 6. I kept the headline and fair-clue rules, which the results still support, and made the word types for each section more specific.

**Its clue rules now:**

- Take about 18 of the 48 words from headlines, about 6 per section. These are the safe words: all readers have solved every one so far, at every clue level, including unusual names. (evidence: BRONZE, DHOKHA, NAMIBIA, GILL, GURUGRAM, BEST, GULF, ACTOR, KASHMIR, BENONI, PUNJAB, THROWBALL, HORNBILL, WATER, SWEEP)
- Take the other 30 or so from article bodies, split evenly at about 10 per section. A section's own fan has solved all its body words, and misses fall on the other two, so an even split spreads misses fairly. Don't let sports dominate. (evidence: BRITS, DIPTYCH, GOKUL, CARLSEN, SHANAKA, ALUMNUS, PANCHAYAT, SACHET)
- For sports body words, offer athletes' surnames, names for competitors and venue words. The sports fan gets them, while the other two usually both miss. Keep score and title words to one or two, since everyone solves them. (evidence: JUDOKA, STADIUM, BRITS, CARLSEN, SHANAKA, TIED, SLAM)
- For entertainment body words, mix two kinds: arts, film-craft and formal terms that can also stretch the current affairs fan, and general words or names from entertainment stories that tend to stop only the sports fan. (evidence: DEBUT, DIPTYCH, PANCHAYAT, ALUMNUS, CROW, TIHAR, NOVEL)
- For current affairs body words, offer places, institutions, scheme names and trade or technical nouns. They often stop the sports fan and sometimes the entertainment fan. Limit familiar practices, crops and animals, which everyone solves. (evidence: PHARMACY, MIAMI, GOKUL, NEGEV, CATAMARAN, SACHET, YOGA, BARLEY, MULE)
- Control difficulty by word choice, not by vague clues: direct clues get missed and oblique ones get solved by all. At every level, write one complete sentence with a single answer and a fair route beyond the story, such as a definition, general fact, wordplay, or a first name plus role for surnames. (evidence: STADIUM, PHARMACY, CARLSEN, SHANAKA, SWEEP, WATER, MULE, BARLEY, HORNBILL)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 100% -> 100% | 100% -> 100% | 100% -> 100% |
| sports, headline, enough letters | 98% -> 98% | 99% -> 99% | 99% -> 99% |
| entertainment, headline, few letters | 99% -> 99% | 99% -> 100% | 100% -> 100% |
| entertainment, headline, enough letters | 98% -> 98% | 99% -> 99% | 99% -> 99% |
| current affairs, headline, few letters | 99% -> 99% | 99% -> 100% | 100% -> 100% |
| current affairs, headline, enough letters | 98% -> 98% | 99% -> 99% | 99% -> 99% |
| sports, body, few letters | 64% -> 73% | 18% -> 15% | 20% -> 15% |
| sports, body, enough letters | 88% -> 91% | 93% -> 94% | 96% -> 90% |
| entertainment, body, few letters | 9% -> 9% | 79% -> 83% | 28% -> 22% |
| entertainment, body, enough letters | 80% -> 88% | 89% -> 91% | 96% -> 79% |
| current affairs, body, few letters | 12% -> 9% | 18% -> 19% | 77% -> 81% |
| current affairs, body, enough letters | 90% -> 93% | 96% -> 97% | 97% -> 93% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

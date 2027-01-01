# Improvement log

Written by `run.py`. The goal is for each persona to solve 5 or 6 of the 8 words.

| Round | News of | sports fan | entertainment fan | current affairs fan | On target |
|---|---|---|---|---|---|
| 1 | 2026-12-18 | 5 | 5 | 5 | 3 of 3 |
| 2 | 2026-12-23 | 5 | 7 | 6 | 2 of 3 |
| 3 | 2026-12-26 | 7 | 6 | 7 | 1 of 3 |
| 4 | 2026-12-27 | 6 | 8 | 5 | 2 of 3 |
| 5 | 2026-12-28 | 5 | 5 | 5 | 3 of 3 |

## Round 1: news of 2026-12-18

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 5 of 8 | yes |
| entertainment fan | 5 of 8 | no |
| current affairs fan | 5 of 8 | no |

**On target (5 or 6):** 3 of 3 personas.

**Words used:** 2 current affairs body, 2 current affairs headline, 2 entertainment body, 1 sports body, 1 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the current affairs fan to solve 88% of current affairs words that appear in a headline. Before this round it expected 50%.
- It now expects the sports fan to solve 86% of current affairs words that appear in a headline. Before this round it expected 50%.
- It now expects the entertainment fan to solve 86% of current affairs words that appear in a headline. Before this round it expected 50%.
- It now thinks crossing letters start to help once 25% of a word is filled in, not 35%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** There were no earlier rules, so all six are new: every reader solved 5 of 8, which is on target, so they aim to keep that mix of shared and specialist words while avoiding clues like LATIN that nobody could solve. Headline words went 9 for 9 against 6 of 15 for body words, but this is only one puzzle, so the rules are provisional, especially the one on people, which rests on a single clue.

**Its clue rules now:**

- Draw most words from headlines or the central fact of a story. Use a word from deep in the body only if it is a familiar word or name that the clue can define without the story. (evidence: WINTER, MURMU, QUALIFIER, LATIN, MIAMI, TURMERIC, NETFLIX, VETERAN)
- Put a plain definition or category in every clue, so a reader who missed the story can still reach the word. Never rely on a fill-in-the-blank from an event or section title. (evidence: LATIN, WINTER, VETERAN, NETFLIX)
- When the category has many members (cities, spices, platforms), add a second widely known hint that singles out the answer. A minor news detail does not do that job. (evidence: MIAMI, TURMERIC)
- For oblique clues, use light wordplay on the everyday meaning of a common word and keep one clear link to the headline. (evidence: WINTER, QUALIFIER)
- For people, offer nationally known figures, and clue them by a public action or role rather than a small detail. (evidence: MURMU)
- Offer a balanced mix: mostly words any reader can get, plus some that favour fans of sports, entertainment or current affairs in equal measure. Avoid words that no group is likely to know. (evidence: WINTER, MURMU, QUALIFIER, NETFLIX, VETERAN, MIAMI, TURMERIC, LATIN)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 50% -> 91% | 50% -> 91% | 50% -> 88% |
| sports, headline, enough letters | 50% -> 77% | 50% -> 77% | 50% -> 89% |
| entertainment, headline, few letters | 50% -> 89% | 50% -> 89% | 50% -> 88% |
| entertainment, headline, enough letters | 50% -> 77% | 50% -> 77% | 50% -> 85% |
| current affairs, headline, few letters | 50% -> 93% | 50% -> 93% | 50% -> 93% |
| current affairs, headline, enough letters | 50% -> 77% | 50% -> 77% | 50% -> 85% |
| sports, body, few letters | 50% -> 46% | 50% -> 28% | 50% -> 32% |
| sports, body, enough letters | 50% -> 55% | 50% -> 66% | 50% -> 47% |
| entertainment, body, few letters | 50% -> 17% | 50% -> 37% | 50% -> 26% |
| entertainment, body, enough letters | 50% -> 66% | 50% -> 55% | 50% -> 47% |
| current affairs, body, few letters | 50% -> 17% | 50% -> 14% | 50% -> 66% |
| current affairs, body, enough letters | 50% -> 55% | 50% -> 55% | 50% -> 47% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 35%). The creator works this out from the plays.

</details>

## Round 2: news of 2026-12-23

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 5 of 8 | yes |
| entertainment fan | 7 of 8 | no |
| current affairs fan | 6 of 8 | no |

**On target (5 or 6):** 2 of 3 personas.

**Words used:** 1 current affairs body, 1 current affairs headline, 2 entertainment body, 1 entertainment headline, 3 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the entertainment fan to solve 64% of entertainment words that appear only inside a story. Before this round it expected 44%.
- It now expects the entertainment fan to solve 94% of entertainment words that appear in a headline. Before this round it expected 77%.
- It now expects the sports fan to solve 91% of entertainment words that appear in a headline. Before this round it expected 77%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** Headline words were solved 24 out of 24 times and body words only 9 out of 24, so I replaced "mostly easy words" with a half-and-half mix, using body words spread across the three fan groups to hold scores at 5 or 6 (one reader reached 7). I dropped the claims that a familiar body word with a definition is safe and that a second hint rescues broad categories, because MAYOR, PILOTS, TURMERIC and DIESEL were still missed by two readers each.

**Its clue rules now:**

- Take about half the words from headlines: common words or nationally known names that carry the story's main point. Expect every reader to solve these, at any clue level. (evidence: WINTER, MURMU, QUALIFIER, RANKINGS, OSCAR, DOPING, IYER, SQUAD)
- Take the other half from the body of stories, as the harder words that keep readers from solving all 8. Expect mostly one group to solve each, even when the word is familiar and plainly defined. (evidence: MIAMI, TURMERIC, DIESEL, MAYOR, PILOTS, NETFLIX, VETERAN)
- Spread the body words evenly across sports, entertainment and current affairs, and choose ones that section's fans would know from following the story. Include enough sports ones, so no group gets too many or too few. (evidence: MIAMI, TURMERIC, DIESEL, MAYOR, PILOTS, NETFLIX, VETERAN)
- Put a plain definition or category in every clue. Never clue a word as a missing piece of an event or section title, and drop any word that no group is likely to know. (evidence: LATIN, DOPING, OSCAR, SQUAD, MURMU)
- Write oblique clues as light wordplay on the everyday meaning of a headline word, plus one clear link to the story. Avoid oblique clues that rest on trivia, such as who a thing is named after. (evidence: WINTER, QUALIFIER, RANKINGS, DIESEL)
- Clue people by a main public role or action in the news, adding a first name or field if it helps. Use only nationally known figures. (evidence: MURMU, IYER)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 91% -> 98% | 91% -> 99% | 88% -> 98% |
| sports, headline, enough letters | 77% -> 94% | 77% -> 95% | 89% -> 97% |
| entertainment, headline, few letters | 89% -> 97% | 89% -> 98% | 88% -> 98% |
| entertainment, headline, enough letters | 77% -> 91% | 77% -> 94% | 85% -> 95% |
| current affairs, headline, few letters | 93% -> 98% | 93% -> 99% | 93% -> 98% |
| current affairs, headline, enough letters | 77% -> 91% | 77% -> 94% | 85% -> 95% |
| sports, body, few letters | 46% -> 38% | 28% -> 41% | 32% -> 30% |
| sports, body, enough letters | 55% -> 48% | 66% -> 72% | 47% -> 45% |
| entertainment, body, few letters | 17% -> 8% | 37% -> 60% | 26% -> 17% |
| entertainment, body, enough letters | 66% -> 61% | 55% -> 63% | 47% -> 45% |
| current affairs, body, few letters | 17% -> 9% | 14% -> 18% | 66% -> 70% |
| current affairs, body, enough letters | 55% -> 48% | 55% -> 63% | 47% -> 45% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

## Round 3: news of 2026-12-26

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 7 of 8 | no |
| entertainment fan | 6 of 8 | no |
| current affairs fan | 7 of 8 | no |

**On target (5 or 6):** 1 of 3 personas.

**Words used:** 2 current affairs body, 1 current affairs headline, 3 entertainment headline, 2 sports body.

**What the creator changed for the next puzzle:**

- It now expects the sports fan to solve 72% of sports words that appear only inside a story. Before this round it expected 48%.
- It now expects the sports fan to solve 29% of current affairs words that appear only inside a story. Before this round it expected 16%.
- It now expects the current affairs fan to solve 83% of current affairs words that appear only inside a story. Before this round it expected 73%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** I kept the headline/body split, since all 12 headline words were solved by everyone while 7 of 12 body words were solved by just one group, and I added advice on body-word length and on avoiding broad labels because SPORTS and STADIUM were solved by all and helped push two groups to 7 of 8 in the last puzzle. The length and broad-label advice is tentative, as it rests on few words, and I folded the separate rule on people into the headline rule because only MURMU and IYER tested it.

**Its clue rules now:**

- Take at least half the words from headlines: common words or nationally known names that carry the story's main point. Expect every reader to solve these at any clue level, and spread them across the three sections. (evidence: WINTER, MURMU, QUALIFIER, RANKINGS, OSCAR, DOPING, IYER, SQUAD, RISK, BRAVE, POLICE, FILMMAKER)
- Take the rest from the body of stories, as words that usually only one group solves. Offer equal numbers from sports, entertainment and current affairs, so the program can pick one from each and no group falls behind. (evidence: MIAMI, TURMERIC, MAYOR, DIESEL, PILOTS, BATTER, DREAMS)
- Prefer body words of 5 or 6 letters. Longer ones may collect more crossing letters, and readers from other sections solved body words only when they had at least 2 letters filled in. (evidence: MIAMI, MAYOR, DIESEL, PILOTS, BATTER, DREAMS, NETFLIX, VETERAN, STADIUM)
- Choose body words that fans of the section would meet in following the story: a role, place, product or theme. Skip broad labels for a whole section or its venues, which everyone may solve. (evidence: MAYOR, PILOTS, BATTER, MIAMI, TURMERIC, SPORTS, STADIUM)
- Put a plain definition or category in every clue, plus one clear link to the story. Never clue a word as a missing piece of an event or section title, and drop any word that no group is likely to know. (evidence: LATIN, DOPING, BRAVE, POLICE, FILMMAKER, TURMERIC, MAYOR)
- Write oblique clues as light wordplay on the word's everyday meaning, with the story as a second hint. Don't count on an oblique clue to make a headline word hard; get the difficulty from the choice of word. (evidence: WINTER, QUALIFIER, RANKINGS, RISK, SPORTS, STADIUM)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 98% -> 99% | 99% -> 99% | 98% -> 99% |
| sports, headline, enough letters | 94% -> 97% | 95% -> 96% | 97% -> 98% |
| entertainment, headline, few letters | 97% -> 99% | 98% -> 99% | 98% -> 99% |
| entertainment, headline, enough letters | 91% -> 97% | 94% -> 95% | 95% -> 97% |
| current affairs, headline, few letters | 98% -> 99% | 99% -> 99% | 98% -> 99% |
| current affairs, headline, enough letters | 91% -> 96% | 94% -> 95% | 95% -> 97% |
| sports, body, few letters | 38% -> 55% | 41% -> 24% | 30% -> 28% |
| sports, body, enough letters | 48% -> 79% | 72% -> 84% | 45% -> 74% |
| entertainment, body, few letters | 8% -> 11% | 60% -> 56% | 17% -> 20% |
| entertainment, body, enough letters | 61% -> 79% | 63% -> 74% | 45% -> 66% |
| current affairs, body, few letters | 9% -> 11% | 18% -> 11% | 70% -> 80% |
| current affairs, body, enough letters | 48% -> 79% | 63% -> 80% | 45% -> 66% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

## Round 4: news of 2026-12-27

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 6 of 8 | no |
| entertainment fan | 8 of 8 | no |
| current affairs fan | 5 of 8 | no |

**On target (5 or 6):** 2 of 3 personas.

**Words used:** 3 current affairs headline, 2 entertainment body, 1 sports body, 2 sports headline.

**What the creator changed for the next puzzle:**

- It now expects the entertainment fan to solve 74% of entertainment words that appear only inside a story. Before this round it expected 63%.
- It now expects the current affairs fan to solve 34% of sports words that appear only inside a story. Before this round it expected 44%.
- It now expects the entertainment fan to solve 67% of sports words that appear only inside a story. Before this round it expected 57%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** I kept the headline/body split, because all readers solved every headline word while 9 of the 15 body words were solved only by their own section's fan. I added a push for enough sports body words, built on playing roles, because the entertainment fan got ahead with 7 and 8 solves on two days and general words such as FRAME and STADIUM were solved by readers outside sports; I also softened the crossing-letters rule, since SPORTS was solved with only 1 letter filled in.

**Its clue rules now:**

- Take about half the words from headlines: common words or nationally known names that carry the story's main point. Expect every reader to solve them at any clue level, and spread them evenly across the three sections. (evidence: WINTER, MURMU, QUALIFIER, RANKINGS, OSCAR, DOPING, IYER, SQUAD, RISK, BRAVE, POLICE, FILMMAKER, WICKETS, CHEMICALS, BANGKOK, SHAH, HASINA)
- Take the other half from story bodies, as words that usually only the section's own fans solve. Offer equal numbers from sports, entertainment and current affairs, and do not run short on sports, so each puzzle can use one from every section and no reader gets ahead. (evidence: BATTER, MAYOR, PILOTS, BIOPIC, NOBEL, MIAMI, TURMERIC, DIESEL, DREAMS)
- Keep most body words to 5 or 6 letters. Readers from other sections usually miss a body word with 0 or 1 letters filled in but often get it with 2 or more, and longer words leave more room for crossings. (evidence: BATTER, MAYOR, PILOTS, BIOPIC, NOBEL, DIESEL, DREAMS, MIAMI, NETFLIX, VETERAN, STADIUM, FRAME)
- For body words, choose a specific role, place, product, prize or theme from the story. Skip section labels, venues and general words that everyone may solve; in sports, try playing roles first. (evidence: BATTER, MAYOR, PILOTS, BIOPIC, NOBEL, MIAMI, TURMERIC, DIESEL, SPORTS, STADIUM, FRAME, VETERAN)
- Give every clue a plain definition or category plus one clear link to the story. Never clue a word as a missing piece of a title or section name, and drop any word that its own section's fans may not know. (evidence: LATIN, DOPING, POLICE, FILMMAKER, WICKETS, CHEMICALS, BIOPIC, TURMERIC, BATTER)
- Write oblique clues as light wordplay on the word's everyday meaning, with the story as a second hint. Set difficulty by the choice of word, not the clue level: headline words stay easy when oblique, and body words can stay hard when direct. (evidence: WINTER, QUALIFIER, RANKINGS, RISK, BANGKOK, DIESEL, DREAMS, NOBEL, MAYOR, BIOPIC, MIAMI, BATTER)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 99% -> 100% | 99% -> 100% | 99% -> 100% |
| sports, headline, enough letters | 97% -> 98% | 96% -> 98% | 98% -> 99% |
| entertainment, headline, few letters | 99% -> 100% | 99% -> 100% | 99% -> 100% |
| entertainment, headline, enough letters | 97% -> 98% | 95% -> 98% | 97% -> 98% |
| current affairs, headline, few letters | 99% -> 100% | 99% -> 100% | 99% -> 100% |
| current affairs, headline, enough letters | 96% -> 98% | 95% -> 98% | 97% -> 98% |
| sports, body, few letters | 55% -> 63% | 24% -> 31% | 28% -> 19% |
| sports, body, enough letters | 79% -> 78% | 84% -> 91% | 74% -> 69% |
| entertainment, body, few letters | 11% -> 9% | 56% -> 69% | 20% -> 12% |
| entertainment, body, enough letters | 79% -> 78% | 74% -> 81% | 66% -> 59% |
| current affairs, body, few letters | 11% -> 11% | 11% -> 14% | 80% -> 77% |
| current affairs, body, enough letters | 79% -> 78% | 80% -> 86% | 66% -> 59% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

## Round 5: news of 2026-12-28

| Persona | Words solved | Gave up |
|---|---|---|
| sports fan | 5 of 8 | yes |
| entertainment fan | 5 of 8 | no |
| current affairs fan | 5 of 8 | no |

**On target (5 or 6):** 3 of 3 personas.

**Words used:** 2 current affairs body, 1 current affairs headline, 2 entertainment body, 1 entertainment headline, 2 sports body.

**What the creator changed for the next puzzle:**

- It now expects the sports fan to solve 81% of sports words that appear only inside a story. Before this round it expected 75%.
- It now expects the entertainment fan to solve 22% of current affairs words that appear only inside a story. Before this round it expected 27%.
- It now expects the sports fan to solve 33% of current affairs words that appear only inside a story. Before this round it expected 28%.
- It rewrote its clue rules: 6 now, 0 of them word for word as before.

**Why it changed its rules:** I kept the half-headline, half-body split, because all 19 headline words were solved by everyone while most body words split the readers. I gave sports body words their own rule, adding player surnames and ruling out results, because few of them were solved by sports fans alone, and I added a warning that extra words from one section put its fans ahead, as entertainment fans solved 7 and then 8 of 8 in two puzzles that each had two entertainment body words.

**Its clue rules now:**

- Take about half the words from headlines, spread evenly over sports, entertainment and current affairs. Choose common words or nationally known names central to the story; expect all three readers to solve them at any clue level. (evidence: WINTER, MURMU, QUALIFIER, RANKINGS, OSCAR, DOPING, IYER, SQUAD, RISK, BRAVE, POLICE, FILMMAKER, WICKETS, CHEMICALS, BANGKOK, SHAH, HASINA, EXPORTERS, POWER)
- Take the other half from story bodies, as words that the section's own fans will know and other readers usually miss. Offer equal numbers from each section, so a puzzle can give every reader one or two; extra words from one section put its fans ahead. (evidence: MIAMI, TURMERIC, DIESEL, DREAMS, MILLETS, MAYOR, PILOTS, BIOPIC, NOBEL, MASTER, RESORT, BATTER, KISHAN)
- Make a special effort to find sports body words, which are the hardest to get right. Prefer playing roles and player surnames that fans know but others may not. Avoid venues, results and general sports words, which everyone solves. (evidence: BATTER, KISHAN, VETERAN, FRAME, STADIUM, DRAW, SPORTS)
- For entertainment and current affairs body words, choose a concrete role, place, product, prize or film term from the story. Skip section labels and everyday words that readers of any section could guess. (evidence: MAYOR, PILOTS, BIOPIC, NOBEL, RESORT, MIAMI, TURMERIC, DIESEL, MILLETS, SPORTS)
- Keep most body words to 5 or 6 letters. Every miss so far came with only 0 or 1 letters filled in, and readers with 2 or more always solved, so longer body words with many crossings may stop being section-only. (evidence: MIAMI, DIESEL, PILOTS, BIOPIC, RESORT, MASTER, KISHAN, NETFLIX, VETERAN, STADIUM, FRAME, ARREST)
- Give every clue a plain definition, category or light wordplay on the everyday meaning, plus one clear story link. Never clue a word as a missing piece of a title or section name. Set difficulty by the choice of word, not the clue level: headline words stay easy when oblique, and body words can stay hard when direct. (evidence: LATIN, WINTER, RANKINGS, RISK, BANGKOK, EXPORTERS, BATTER, BIOPIC, MIAMI, TURMERIC, MAYOR)

<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>

| Words | sports fan | entertainment fan | current affairs fan |
|---|---|---|---|
| sports, headline, few letters | 100% -> 100% | 100% -> 100% | 100% -> 100% |
| sports, headline, enough letters | 98% -> 98% | 98% -> 98% | 99% -> 99% |
| entertainment, headline, few letters | 100% -> 100% | 100% -> 100% | 100% -> 100% |
| entertainment, headline, enough letters | 98% -> 98% | 98% -> 98% | 98% -> 98% |
| current affairs, headline, few letters | 100% -> 100% | 100% -> 100% | 100% -> 100% |
| current affairs, headline, enough letters | 98% -> 98% | 98% -> 98% | 98% -> 98% |
| sports, body, few letters | 63% -> 74% | 31% -> 25% | 19% -> 16% |
| sports, body, enough letters | 78% -> 82% | 91% -> 93% | 69% -> 81% |
| entertainment, body, few letters | 9% -> 8% | 69% -> 75% | 12% -> 10% |
| entertainment, body, enough letters | 78% -> 82% | 81% -> 83% | 59% -> 68% |
| current affairs, body, few letters | 11% -> 11% | 14% -> 11% | 77% -> 81% |
| current affairs, body, enough letters | 78% -> 86% | 86% -> 87% | 59% -> 68% |

"Enough letters" means at least 25% of the word is already filled in by crossing words (before this round: 25%). The creator works this out from the plays.

</details>

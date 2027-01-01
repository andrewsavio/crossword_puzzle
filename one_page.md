# A crossword engine that learns

**Result:** on 8 days it had never seen, training raised the share of plays on target (5 or 6 words) from **32% to 81%**.

## Key choices
- **The AI writes; code decides.** Claude Opus 5.6 suggests words and clues, and a second call checks them against the
  story. Python builds the grid, referees the game and picks the puzzle.
- **Two kinds of learning.** From the plays, code keeps a table of how often each fan solves each kind of word. The AI also
  rewrites up to 6 clue rules, each tied to real plays. To choose a puzzle, code tries 400 layouts and imagines 100 plays of each per fan.
- **A weaker player.** Claude Haiku 5.5 plays, because a smaller model is closer to a casual solver.
- **Puzzles people would enjoy.** At most 3 places and 2 people each, no "surname" clues, and a check that rejects names few readers would know.

## What I rejected
- **AI-drawn grids:** code can guarantee a valid one.
- **Fine-tuning:** 5 rounds give too little data.
- **Agent frameworks:** the loop is a `for` loop.
- **Testing drafts on the player:** that is searching for a lucky puzzle, not learning.
- **Searching 1,600 layouts instead of 400:** 84% against 80% on target, with a 28% chance it was luck.

## What the creator learned
It was given the fans' names, but not what each one reads or when they give up. From 5 puzzles it worked out that:
- everyone solves words from headlines, so about half the words should come from there;
- words found only inside stories mostly suit that section's own fan: it expects the sports fan to solve 74% of sports ones, but
  8% of entertainment ones, before any letters are filled in;
- crossing letters start to help once 25% of a word is filled in, which is exactly the player's hidden rule.

## Did it improve?
Yes. I committed the pass rule before the test: a higher score, with a 5% or lower chance of luck. The chance was 0.4%.

| On target | Sports fan | Entertainment fan | Current affairs fan | All |
|---|---|---|---|---|
| Before training | 22% | 28% | 47% | **32%** |
| After training | 78% | 81% | 84% | **81%** |

- Scores during the 5 rounds don't show a steady climb (3, 2, 1, 2 and 3 fans on target), because it tries uncertain ideas while learning.
- This is the fifth version. I changed the code between full training runs, including one fix to the player after version 2, but
  never between rounds. Every version is in `history/`.
- Each final puzzle was made once and kept, whatever its score.

## Where the player is unlike a person
- **It remembers headlines too well,** solving 95% of words that appeared in one.
- **It knows too much.** Telling it to forget didn't work, so code blocks any word it didn't read that day until a quarter of
  the letters are in. It solved 27% of those.
- **It barely varies.** Playing the same puzzle again gave the same score 80% of the time.

**Another limit:** film news often comes from a single article, so one puzzle can have several words from the same film.

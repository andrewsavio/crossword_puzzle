# Test plan: does training help the version 5 creator?

Written and committed before any puzzle was made for these days.

**Question.** After its 5 training rounds, does the creator put more fans on 5 or 6 of the 8 words than it did before them?

| | Untrained | Trained |
|---|---|---|
| Code | commit 66c7cb5 | the same |
| Brain | empty | `runs/train/round-5/brain.json` |

Both get the same news and the same player. Nothing from the test is fed back into the brain.

**Days.** 31 October and 1, 3, 5, 8, 13, 17 and 19 November 2026. They are the latest 8 unused days before 20 November that
pass the check in `news.py`. No earlier training run, test or practice puzzle used them.

**Size.** 8 days x 2 puzzles x 2 plays x 3 fans = 96 plays for each creator.

**Main measure.** The share of those 96 plays that end with 5 or 6 words solved.

**Decision 1: what we may claim.** The improvement is "proven" only if both are true:

1. The trained creator's share is higher.
2. The luck figure is 5% or less. To get it, swap the two creators' names for whole days at a time, in all 256 ways, and
   count how often the gain is at least as big as the real one.

Otherwise we say "likely, not proven" or "no improvement", whichever is true.

**Decision 2: which creator makes the final puzzles.** Version 5 if its trained creator puts 75% or more of plays on target.
Otherwise version 3, which reached 82% and 80% on its own two sets of unseen days.

**Limits.** The creator was trained once. The test shows what training adds to version 5; it does not compare version 5 with
version 3 on the same days.

**Rules.** The test is run once with `python run.py evaluate`. No code, prompt or setting changes while it runs. If the Claude
limit runs out, the same command carries on later, and finished steps are never repeated. Nothing is adjusted and retested on
these days.

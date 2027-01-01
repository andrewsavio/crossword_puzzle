# Test plan: the current creator against the improved one

Written on 1 January 2027, before any puzzle was made for these days.

**Question.** The improved creator tries 1,600 layouts per puzzle instead of 400. Do more fans end up solving 5 or 6 of the 8 words?

| | Current | Improved |
|---|---|---|
| Code | commit 28d56d7 | commit 8f1c1ab |
| Brain | `runs/train/round-5/brain.json` | `runs-v4/train/round-5/brain.json` |

Both get the same news and the same player. Nothing from the test is fed back into either brain.

**Days.** 20, 21, 22, 23, 25, 26, 27 and 28 November 2026. None of the 14 December days looked at first had enough news. So the search went back one day at a time from 2 December and took the first 8 unused days that pass the check in `news.py`. Nothing else was looked at.

**Size.** 8 days x 2 puzzles x 2 plays x 3 fans = 96 plays for each creator.

**Main measure.** The share of those 96 plays that end with 5 or 6 words solved.

**What counts as an improvement.** The improved creator is "clearly better" only if both are true:

1. Its share on 5 or 6 words is higher.
2. The luck figure is 5% or less. To get it, swap the two creators' names for whole days at a time, in all 256 ways, and count how often the gain is at least as big as the real one.

Anything else is "not clearly better", and the advice is then to keep the current creator.

**Also reported, but not used to decide.** Each fan's share on target, plays that were too hard or too easy, and the average distance from 5 or 6.

**What to expect.** The creator's own predictions suggest a gain of about 5 points, and luck alone can move the result by about 7. So the test may well give no clear answer.

**Limits.** Each creator was trained once, so this compares two whole packages (code and brain), not the wider search alone. All 8 days come from one stretch of late November.

**Rules.** The test is run once with `python run.py compare runs-v4`. No code, prompt or setting changes while it runs. If the Claude limit runs out, the same command carries on later, and finished steps are never repeated. Nothing is adjusted and retested on these days.

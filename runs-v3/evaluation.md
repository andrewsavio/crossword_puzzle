# Untrained against trained creator

Written by `run.py evaluate`. Both creators used the same code, news and player. The only difference is what the trained one learned in its 5 rounds. Nothing here was fed back into it.

10 puzzles each, every puzzle played twice by each of the 3 personas.

| | Untrained | Trained |
|---|---|---|
| **Plays on target (5 or 6 words)**: the main measure | **43%** | **82%** |
| Average distance from 5 or 6 | 0.82 | 0.23 |
| Average words solved | 5.3 | 5.3 |
| Plays that were too hard (4 or fewer) | 30% | 15% |
| Plays that were too easy (7 or 8) | 27% | 3% |
| On target: sports fan | 40% | 85% |
| On target: entertainment fan | 35% | 90% |
| On target: current affairs fan | 55% | 70% |

**Could it be luck?** If training made no difference, a gain at least this big would still turn up 6% of the time. This swaps whole days at a time, because puzzles for the same day share one list of words. With 5 days, the lowest possible figure is 3%.

## Every puzzle

Scores are in the order sports fan, entertainment fan, current affairs fan.

| Day | Creator | Puzzle | First play | Second play |
|---|---|---|---|---|
| 2026-11-29 | untrained | 1 | 6, 3, 7 | 6, 3, 7 |
| 2026-11-29 | trained | 1 | 6, 6, 6 | 6, 6, 6 |
| 2026-11-29 | untrained | 2 | 7, 2, 6 | 7, 2, 6 |
| 2026-11-29 | trained | 2 | 5, 5, 5 | 5, 5, 6 |
| 2026-12-01 | untrained | 1 | 4, 2, 4 | 4, 1, 5 |
| 2026-12-01 | trained | 1 | 5, 6, 6 | 5, 6, 6 |
| 2026-12-01 | untrained | 2 | 5, 6, 5 | 6, 6, 5 |
| 2026-12-01 | trained | 2 | 5, 5, 6 | 5, 5, 6 |
| 2026-12-03 | untrained | 1 | 7, 5, 6 | 7, 5, 6 |
| 2026-12-03 | trained | 1 | 2, 4, 4 | 3, 4, 4 |
| 2026-12-03 | untrained | 2 | 7, 7, 4 | 6, 6, 4 |
| 2026-12-03 | trained | 2 | 6, 6, 4 | 5, 5, 4 |
| 2026-12-04 | untrained | 1 | 6, 7, 6 | 6, 7, 7 |
| 2026-12-04 | trained | 1 | 6, 6, 6 | 6, 6, 6 |
| 2026-12-04 | untrained | 2 | 4, 5, 4 | 3, 6, 5 |
| 2026-12-04 | trained | 2 | 5, 6, 5 | 5, 6, 5 |
| 2026-12-06 | untrained | 1 | 4, 4, 6 | 5, 4, 6 |
| 2026-12-06 | trained | 1 | 5, 5, 7 | 6, 5, 7 |
| 2026-12-06 | untrained | 2 | 7, 7, 8 | 3, 7, 8 |
| 2026-12-06 | trained | 2 | 4, 6, 6 | 5, 6, 6 |

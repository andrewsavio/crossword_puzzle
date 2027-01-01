# A crossword engine that learns

One AI turns a day's news into a 9x9 crossword. Another plays it as three readers: a sports fan, an entertainment fan
and a current affairs fan. After each puzzle the first AI works out what to change, so that every reader solves 5 or 6
of the 8 words. The short write-up is in [one_page.md](one_page.md).

## Setup

1. Python 3.10 or newer. There is nothing to `pip install`.
2. [Claude Code](https://claude.com/claude-code), signed in with `claude auth login` or an `ANTHROPIC_API_KEY`.
   Check it with `python llm.py`, which makes one small call to each model.
3. An internet connection, for the news.

## Run it

| Command | What it does | Time |
|---|---|---|
| `python -m unittest` | Runs the tests. No AI or internet needed | 10 seconds |
| `python run.py train myrun` | **Runs all 5 learning rounds from zero**, in a new folder | About 10 minutes |
| `python run.py evaluate myrun` | Compares that creator before and after training, on 8 days it hasn't seen | About 30 minutes |
| `python run.py final` | Makes the 3 final puzzles | About 2 minutes each |
| `python check_puzzle.py final/final-1.json` | Checks a puzzle with dubdub's own checker | 1 second |

- Use a new folder name such as `myrun` to train. Plain `python run.py train` finds our finished rounds in `runs/` and
  only reads them back. In the same way, `final` keeps the puzzles already in `final/`; to make new ones, move that folder first.
- Every step is saved. If a run stops or the Claude limit runs out, the same command carries on from there.
- The first run for a day downloads its news slowly, to be gentle with the sites. After that it comes from `.cache/`.

## Where the results are

| Path | What it holds |
|---|---|
| `final/final-1.json` to `final-3.json` | The puzzles to submit, with how each reader played them |
| `runs/improvement_log.md` | The log the code wrote, one entry per round |
| `runs/evaluation.md`, `runs/test_plan.md` | The fair test, and the plan committed before it |
| `runs/train/`, `runs/evaluate/` | Every puzzle, play and "brain" behind those two files |
| `history/v1` to `history/v4` | Earlier training runs and tests. Paths inside them are from before the move |

## The code

| File | Job |
|---|---|
| `news.py` | Fetches one day's news: All India Radio for sports and current affairs, Scroll.in for films |
| `creator.py` | Writes words and clues, checks them, and chooses the puzzle |
| `grid.py` | Fits 8 words into the grid |
| `learn.py` | How the creator learns, and the improvement log |
| `player.py` | The three readers and the referee. It never changes |
| `llm.py` | Every AI call, each with no tools, web or memory |
| `run.py` | The commands above |

"""Run the whole thing.

    python run.py train            # 5 learning rounds, no human input
    python run.py train myrun      # the same from scratch, in another folder

Every step is saved as soon as it finishes. If a run stops, the same command carries on from there
and never repeats a finished step, so no puzzle gets a second, luckier play.
"""
import json, os, random, sys, time
from pathlib import Path

import check_puzzle, creator, learn, llm, news, player

HERE = Path(__file__).parent
TRAIN_DAYS = ("2026-12-18", "2026-12-23", "2026-12-26", "2026-12-27", "2026-12-28")


def step(path, make):
    """Return the saved result of this step, or do it now and save it."""
    if path.exists():
        return json.loads(path.read_text("utf-8"))
    result = make()
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(result, ensure_ascii=False, indent=1), "utf-8")
    os.replace(draft, path)  # the file appears complete or not at all
    return result


def stories_for(day):
    stories = news.news_for(day)
    if not news.enough(stories)[0]:
        raise SystemExit(f"{day} does not have enough news in all three topics. Choose another day.")
    return stories


def one_puzzle(folder, puzzle_id, day, brain, explore):
    """News -> words -> puzzle -> three plays. Returns (played puzzle, tags)."""
    stories = stories_for(day)
    found = step(folder / "candidates.json", lambda: creator.candidates(stories, [r["rule"] for r in brain["rules"]]))
    chosen = step(folder / "chosen.json", lambda: creator.make_puzzle(
        puzzle_id, day, found, random.Random(puzzle_id), brain, explore))
    puzzle, tags = chosen
    played = step(folder / "puzzle.json", lambda: {**puzzle, "plays": player.play_all(puzzle, stories)})
    problems = check_puzzle.check(played)
    if problems:
        raise RuntimeError(f"{puzzle_id} fails check_puzzle.py: {problems}")
    return played, tags


def train(folder):
    """Five rounds. Each one starts from the brain the last one left behind."""
    brain, entries = learn.new_brain(), []
    for number, day in enumerate(TRAIN_DAYS, 1):
        started, here = time.time(), folder / "train" / f"round-{number}"
        puzzle, tags = one_puzzle(here, f"train-{number}", day, brain, explore=True)
        after, why = step(here / "brain.json", lambda: learn.learn(brain, puzzle, tags))
        entries.append(learn.log_entry(number, puzzle, tags, brain, after, why))
        (folder / "improvement_log.md").write_text(
            "# Improvement log\n\nWritten by `run.py`. The goal is for each persona to solve 5 or 6 of the 8 words.\n\n"
            + "\n".join(entries), "utf-8")
        brain = after
        print(f"round {number}  {day}  {learn.scores(puzzle)}  ({time.time() - started:.0f}s)", flush=True)
    return brain


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    folder = HERE / (sys.argv[2] if len(sys.argv) > 2 else "runs")
    if command != "train":
        raise SystemExit(__doc__)
    try:
        train(folder)
    except llm.LimitReached as e:
        raise SystemExit(f"The Claude usage limit is used up: {e}\nEverything so far is saved. Run the same command again later.")

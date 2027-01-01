"""Run the whole thing.

    python run.py train            # 5 learning rounds, no human input
    python run.py train myrun      # the same from scratch, in another folder
    python run.py evaluate         # untrained against trained creator, on days neither has seen

Every step is saved as soon as it finishes. If a run stops, the same command carries on from there
and never repeats a finished step, so no puzzle gets a second, luckier play.
"""
import itertools, json, os, random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import check_puzzle, creator, learn, llm, news, player

HERE = Path(__file__).parent
TRAIN_DAYS = ("2026-12-18", "2026-12-23", "2026-12-26", "2026-12-27", "2026-12-28")
TEST_DAYS = ("2026-11-29", "2026-12-01", "2026-12-03", "2026-12-04", "2026-12-06")
TEST_PUZZLES = 2  # per creator and day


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


def write_words(path, day, brain):
    return step(path, lambda: creator.candidates(stories_for(day), [r["rule"] for r in brain["rules"]]))


def one_puzzle(folder, puzzle_id, day, brain, explore, words=None):
    """News -> words (unless given) -> puzzle -> three plays. Returns (played puzzle, tags)."""
    stories = stories_for(day)
    found = words or write_words(folder / "candidates.json", day, brain)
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


def evaluate(folder):
    """The fair test. Both creators make puzzles for the same new days, and nothing is fed back into either brain."""
    last = folder / "train" / f"round-{len(TRAIN_DAYS)}" / "brain.json"
    if not last.exists():
        raise SystemExit("Run `python run.py train` first.")
    brains = {"untrained": learn.new_brain(), "trained": json.loads(last.read_text("utf-8"))[0]}
    out = folder / "evaluate"

    def job(name, day, words, n):
        here = out / f"{day}-{name}" / f"puzzle-{n}"
        puzzle, _ = one_puzzle(here, f"test-{day}-{name}-{n}", day, brains[name], False, words)
        again = step(here / "second-plays.json", lambda: player.play_all(puzzle, stories_for(day)))  # less luck per puzzle
        got = [p["words_solved"] for p in puzzle["plays"] + again]
        print(f"{day}  {name:9}  puzzle {n}  {got}", flush=True)
        return {"creator": name, "day": day, "puzzle": n, "scores": got}

    rows = []
    with ThreadPoolExecutor(2) as pool:  # one untrained and one trained job side by side
        for day in TEST_DAYS:
            stories_for(day)  # fetch once, before the two jobs need it
            words = dict(zip(brains, pool.map(lambda b: write_words(out / f"{day}-{b}" / "candidates.json", day, brains[b]), brains)))
            for n in range(1, TEST_PUZZLES + 1):
                rows += pool.map(lambda b: job(b, day, words[b], n), brains)
    (folder / "evaluation.md").write_text(report(rows), "utf-8")
    return rows


def share_on_target(rows):
    got = [s for r in rows for s in r["scores"]]
    return sum(learn.TARGET[0] <= s <= learn.TARGET[1] for s in got) / len(got)


def luck(rows):
    """If training made no difference, the labels would be arbitrary. Swap trained and untrained for whole days at a time,
    in every possible way: how often is the gain at least as big as the real one? Whole days, because puzzles from one
    day share a word list and so are not independent."""
    days = sorted({r["day"] for r in rows})

    def gain(swapped):
        sides = {True: [], False: []}
        for r in rows:
            sides[(r["creator"] == "trained") != (r["day"] in swapped)].append(r)
        return share_on_target(sides[True]) - share_on_target(sides[False])
    ways = [gain(swapped) for n in range(len(days) + 1) for swapped in itertools.combinations(days, n)]
    return sum(w >= ways[0] - 1e-9 for w in ways) / len(ways)  # ways[0] swaps nothing: the real gain


def report(rows):
    sides = {name: [r for r in rows if r["creator"] == name] for name in ("untrained", "trained")}
    def line(label, f):
        return f"| {label} | " + " | ".join(f(side) for side in sides.values()) + " |"
    def scores_of(side, who=None):
        return [s for r in side for i, s in enumerate(r["scores"]) if who is None or i % len(learn.PEOPLE) == who]
    def mean(numbers):
        return sum(numbers) / len(numbers)
    low, high = learn.TARGET
    return "\n".join([
        "# Untrained against trained creator", "",
        "Written by `run.py evaluate`. Both creators used the same code, news and player. The only difference is what the "
        "trained one learned in its 5 rounds. Nothing here was fed back into it.", "",
        f"{len(sides['trained'])} puzzles each, every puzzle played twice by each of the 3 personas.", "",
        "| | Untrained | Trained |", "|---|---|---|",
        line("**Plays on target (5 or 6 words)**: the main measure", lambda s: f"**{share_on_target(s):.0%}**"),
        line("Average distance from 5 or 6", lambda s: f"{mean([max(low - n, n - high, 0) for n in scores_of(s)]):.2f}"),
        line("Average words solved", lambda s: f"{mean(scores_of(s)):.1f}"),
        line("Plays that were too hard (4 or fewer)", lambda s: f"{mean([n < low for n in scores_of(s)]):.0%}"),
        line("Plays that were too easy (7 or 8)", lambda s: f"{mean([n > high for n in scores_of(s)]):.0%}"),
        *(line(f"On target: {p.replace('_', ' ')}", lambda s, i=i: f"{mean([low <= n <= high for n in scores_of(s, i)]):.0%}")
          for i, p in enumerate(learn.PEOPLE)), "",
        f"**Could it be luck?** If training made no difference, a gain at least this big would still turn up {luck(rows):.0%} of the time. "
        "This swaps whole days at a time, because puzzles for the same day share one list of words. "
        f"With {len({r['day'] for r in rows})} days, the lowest possible figure is {0.5 ** len({r['day'] for r in rows}):.0%}.", "",
        "## Every puzzle", "",
        "Scores are in the order sports fan, entertainment fan, current affairs fan.", "",
        "| Day | Creator | Puzzle | First play | Second play |", "|---|---|---|---|---|",
        *(f"| {r['day']} | {r['creator']} | {r['puzzle']} | {', '.join(map(str, r['scores'][:3]))} | {', '.join(map(str, r['scores'][3:]))} |"
          for r in rows), ""])


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    folder = HERE / (sys.argv[2] if len(sys.argv) > 2 else "runs")
    commands = {"train": train, "evaluate": evaluate}
    if command not in commands:
        raise SystemExit(__doc__)
    try:
        commands[command](folder)
    except llm.LimitReached as e:
        raise SystemExit(f"The Claude usage limit is used up: {e}\nEverything so far is saved. Run the same command again later.")

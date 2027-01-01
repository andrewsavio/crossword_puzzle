"""Run the whole thing.

    python run.py train            # 5 learning rounds, no human input
    python run.py train myrun      # the same from scratch, in another folder
    python run.py evaluate         # untrained against trained creator, on days neither has seen
    python run.py compare myrun    # the creator in use against an improved one trained in myrun, on 8 more unseen days
    python run.py final            # the 3 puzzles to submit, in final/

Every step is saved as soon as it finishes. If a run stops, the same command carries on from there
and never repeats a finished step, so no puzzle gets a second, luckier play.
"""
import itertools, json, os, random, subprocess, sys, time, types
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import check_puzzle, creator, learn, llm, news, player

HERE = Path(__file__).parent
TRAIN_DAYS = ("2026-12-18", "2026-12-23", "2026-12-26", "2026-12-27", "2026-12-28")
TEST_DAYS = ("2026-11-29", "2026-12-01", "2026-12-03", "2026-12-04", "2026-12-06")
COMPARE_DAYS = ("2026-11-20", "2026-11-21", "2026-11-22", "2026-11-23", "2026-11-25", "2026-11-26", "2026-11-27", "2026-11-28")
FINAL_DAYS = ("2026-12-30", "2027-01-01", "2027-01-02")  # the last one must be the day before submission
TEST_PUZZLES = 2  # per creator and day
IN_USE = "28d56d7"  # the commit with the code of the creator in use; its brain is in runs/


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
        if day == FINAL_DAYS[-1]:  # the brief fixes this day, so make the best of its news
            print(f"Warning: {day} has little news in at least one topic. Making its puzzle anyway.", flush=True)
            return stories
        raise SystemExit(f"{day} does not have enough news in all three topics. Choose another day.")
    return stories


def write_words(path, day, brain, maker=creator):
    return step(path, lambda: maker.candidates(stories_for(day), [r["rule"] for r in brain["rules"]]))


def one_puzzle(folder, puzzle_id, day, brain, explore, words=None, maker=creator):
    """News -> words (unless given) -> puzzle -> three plays. Returns (played puzzle, tags)."""
    stories = stories_for(day)
    found = words or write_words(folder / "candidates.json", day, brain, maker)
    chosen = step(folder / "chosen.json", lambda: maker.make_puzzle(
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


def trained_brain(folder):
    last = folder / "train" / f"round-{len(TRAIN_DAYS)}" / "brain.json"
    if not last.exists():
        raise SystemExit(f"Run `python run.py train {folder.name}` first.")
    return json.loads(last.read_text("utf-8"))[0]


def final(folder):
    """The puzzles to submit: the trained creator on unseen days. One attempt each, whatever the scores."""
    brain, out = trained_brain(folder), HERE / "final"
    for number, day in enumerate(FINAL_DAYS, 1):
        name = f"final-{number}"
        if day >= str(datetime.now(news.IST).date()):
            print(f"{name}  {day} is not over yet in India. Run this again after midnight there.", flush=True)
            continue
        used = {w["answer"] for p in out.glob("final-*.json") if p.stem != name for w in json.loads(p.read_text("utf-8"))["words"]}
        words = [w for w in write_words(out / name / "candidates.json", day, brain) if w["answer"] not in used]
        puzzle, _ = one_puzzle(out / name, name, day, brain, False, words)
        step(out / f"{name}.json", lambda: puzzle)
        print(f"{name}  {day}  {learn.scores(puzzle)}  passes check_puzzle.py", flush=True)


def creator_at(commit):
    """The creator's code as it was at an earlier commit. Everything else it relies on must still be the same."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=HERE, capture_output=True, check=True, encoding="utf-8").stdout
    changed = git("diff", "--name-only", commit, "--", "grid.py", "learn.py", "llm.py", "news.py", "player.py").split()
    if changed:
        raise SystemExit(f"This would not be a fair test: {', '.join(changed)} changed since {commit}.")
    then = types.ModuleType("creator_then")
    exec(git("show", f"{commit}:creator.py"), vars(then))
    return then


def evaluate(folder):
    """Did training help? The same code, with an empty brain and with the trained one."""
    return fair_test(folder, TEST_DAYS, {"untrained": (creator, learn.new_brain()), "trained": (creator, trained_brain(folder))},
                     "Written by `run.py evaluate`. Both creators used the same code, news and player. The only difference is what the "
                     "trained one learned in its 5 rounds. Nothing here was fed back into it.")


def compare(folder):
    """Is the creator trained in `folder` better than the one in use? Each has its own code and its own brain."""
    if folder == HERE / "runs":  # that would overwrite the results of evaluate()
        raise SystemExit("Name the folder of the improved creator: python run.py compare myrun")
    return fair_test(folder, COMPARE_DAYS, {"current": (creator_at(IN_USE), trained_brain(HERE / "runs")),
                                            "improved": (creator, trained_brain(folder))},
                     f"Written by `run.py compare`. Both creators used the same news and player. The current one has the code of commit "
                     f"{IN_USE} and the brain in `runs/`. The improved one has the new code and the brain in `{folder.name}/`. "
                     "Nothing here was fed back into either.")


def fair_test(folder, days, sides, about):
    """Both creators make puzzles for the same new days, and nothing is fed back into either brain.

    sides: {name: (creator code, brain)}, with the one to beat first.
    """
    out = folder / "evaluate"

    def one_side(day, name):
        maker, brain = sides[name]
        words, rows = write_words(out / f"{day}-{name}" / "candidates.json", day, brain, maker), []
        for n in range(1, TEST_PUZZLES + 1):
            here = out / f"{day}-{name}" / f"puzzle-{n}"
            puzzle, _ = one_puzzle(here, f"test-{day}-{name}-{n}", day, brain, False, words, maker)
            again = step(here / "second-plays.json", lambda: player.play_all(puzzle, stories_for(day)))  # less luck per puzzle
            got = [p["words_solved"] for p in puzzle["plays"] + again]
            print(f"{day}  {name:9}  puzzle {n}  {got}", flush=True)
            rows.append({"creator": name, "day": day, "puzzle": n, "scores": got})
        return rows

    for day in days:
        stories_for(day)  # fetch once, before two jobs need it
    with ThreadPoolExecutor(2) as pool:  # two at a time: each makes up to 3 AI calls at once, about 200 MB of memory each
        groups = list(pool.map(lambda job: one_side(*job), itertools.product(days, sides)))
    rows = sorted((r for g in groups for r in g), key=lambda r: (r["day"], r["puzzle"]))  # the one to beat stays first
    (folder / "evaluation.md").write_text(report(rows, about), "utf-8")
    return rows


def share_on_target(rows):
    got = [s for r in rows for s in r["scores"]]
    return sum(learn.TARGET[0] <= s <= learn.TARGET[1] for s in got) / len(got)


def luck(rows):
    """If both creators were equally good, their names would be arbitrary. Swap the names for whole days at a time,
    in every possible way: how often is the gain at least as big as the real one? Whole days, because puzzles from one
    day share a word list and so are not independent."""
    days = sorted({r["day"] for r in rows})
    _, new = dict.fromkeys(r["creator"] for r in rows)  # the one to beat comes first

    def gain(swapped):
        sides = {True: [], False: []}
        for r in rows:
            sides[(r["creator"] == new) != (r["day"] in swapped)].append(r)
        return share_on_target(sides[True]) - share_on_target(sides[False])
    ways = [gain(swapped) for n in range(len(days) + 1) for swapped in itertools.combinations(days, n)]
    return sum(w >= ways[0] - 1e-9 for w in ways) / len(ways)  # ways[0] swaps nothing: the real gain


def report(rows, about=""):
    old, new = dict.fromkeys(r["creator"] for r in rows)  # the one to beat comes first
    sides = {name: [r for r in rows if r["creator"] == name] for name in (old, new)}
    def line(label, f):
        return f"| {label} | " + " | ".join(f(side) for side in sides.values()) + " |"
    def scores_of(side, who=None):
        return [s for r in side for i, s in enumerate(r["scores"]) if who is None or i % len(learn.PEOPLE) == who]
    def mean(numbers):
        return sum(numbers) / len(numbers)
    low, high = learn.TARGET
    return "\n".join([
        f"# {old.capitalize()} against {new} creator", "",
        about, "",
        f"{len(sides[new])} puzzles each, every puzzle played twice by each of the 3 personas.", "",
        f"| | {old.capitalize()} | {new.capitalize()} |", "|---|---|---|",
        line("**Plays on target (5 or 6 words)**: the main measure", lambda s: f"**{share_on_target(s):.0%}**"),
        line("Average distance from 5 or 6", lambda s: f"{mean([max(low - n, n - high, 0) for n in scores_of(s)]):.2f}"),
        line("Average words solved", lambda s: f"{mean(scores_of(s)):.1f}"),
        line("Plays that were too hard (4 or fewer)", lambda s: f"{mean([n < low for n in scores_of(s)]):.0%}"),
        line("Plays that were too easy (7 or 8)", lambda s: f"{mean([n > high for n in scores_of(s)]):.0%}"),
        *(line(f"On target: {p.replace('_', ' ')}", lambda s, i=i: f"{mean([low <= n <= high for n in scores_of(s, i)]):.0%}")
          for i, p in enumerate(learn.PEOPLE)), "",
        f"**Could it be luck?** If both creators were equally good, a gain at least this big would still turn up {luck(rows):.1%} of the time. "
        "This swaps whole days at a time, because puzzles for the same day share one list of words. "
        f"With {len({r['day'] for r in rows})} days, the lowest possible figure is {0.5 ** len({r['day'] for r in rows}):.1%}.", "",
        "## Every puzzle", "",
        "Scores are in the order sports fan, entertainment fan, current affairs fan.", "",
        "| Day | Creator | Puzzle | First play | Second play |", "|---|---|---|---|---|",
        *(f"| {r['day']} | {r['creator']} | {r['puzzle']} | {', '.join(map(str, r['scores'][:3]))} | {', '.join(map(str, r['scores'][3:]))} |"
          for r in rows), ""])


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    folder = HERE / (sys.argv[2] if len(sys.argv) > 2 else "runs")
    commands = {"train": train, "evaluate": evaluate, "compare": compare, "final": final}
    if command not in commands:
        raise SystemExit(__doc__)
    try:
        commands[command](folder)
    except llm.LimitReached as e:
        raise SystemExit(f"The Claude usage limit is used up: {e}\nEverything so far is saved. Run the same command again later.")

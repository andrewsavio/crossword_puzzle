"""The player: three news readers who try to solve a puzzle. It never learns or changes.

    python player.py 2026-12-08 [seed]    # make a puzzle from saved candidates and play it

The AI only chooses a word and a guess. The Game class is the referee and keeps the score.
"""
import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import grid, llm

# persona: (who they are, topic they read in full, misses in a row before giving up)
PERSONAS = {
    "sports_fan": ("a sports fan who follows cricket, football and other sports", "sports", 3),
    "entertainment_fan": ("an entertainment fan who follows films, music and celebrities", "entertainment", 4),
    "current_affairs_fan": ("a current affairs fan who follows politics, business and tech", "current_affairs", 6),
}
NOTE_WORDS = 120    # how much a reader remembers; set on development days, then frozen
STORY_WORDS = 900
JOG_MEMORY = 4      # a word not met today needs at least 1 in 4 of its letters filled in

READ = """Headlines you saw today:
{headlines}

Full stories you read today, on the subject you follow:
{articles}

Write down what you would still remember this evening, as short notes of at most {n} words in total.
Cover the stories you read in full. Keep the names, places and facts that stuck with you."""

PLAY = """Headlines you saw today:
{headlines}

What you remember from the stories you read:
{notes}

You are now solving a crossword about today's news. These clues are still open. Each pattern shows one
character per letter: letters you already have, and _ for empty squares.
{clues}
{wrong}
List every open clue once, in the order you would fill them in, surest first. Give your answer, from what you
saw today or what an ordinary person knows. It must fit the pattern exactly. Where you don't really know,
leave the guess empty rather than making something up."""

TURN = {"type": "object", "required": ["tries"], "properties": {"tries": {"type": "array", "items": {
    "type": "object", "required": ["word", "guess"],
    "properties": {"word": {"type": "string", "description": "clue id, such as 3A"}, "guess": {"type": "string"}}}}}}


class Game:
    """Referee for one persona and one puzzle."""

    def __init__(self, puzzle, limit):
        self.words = {w["id"]: w for w in puzzle["words"]}
        self.limit = limit
        self.letters, self.solved, self.attempts, self.streak = {}, set(), [], 0
        self.last_seen = {}                            # word id -> its pattern when last missed
        self.wrong = {i: set() for i in self.words}

    def path(self, i):
        w = self.words[i]
        return grid.cells(w["answer"], w["row"], w["col"], w["direction"])

    def pattern(self, i):
        return "".join(self.letters.get(cell, "_") for cell in self.path(i))

    def open_words(self):
        """Unsolved words that are untried, or have gained a letter since they were missed."""
        return [i for i in self.words if i not in self.solved and self.last_seen.get(i) != self.pattern(i)]

    @property
    def gave_up(self):
        return self.streak >= self.limit

    @property
    def over(self):
        return self.gave_up or not self.open_words()

    def can_write(self, i, guess):
        """Could a person write this in the squares? An empty guess is a pass."""
        return guess == "" or (len(guess) == len(self.pattern(i)) and guess not in self.wrong[i]
                               and all(p in ("_", g) for p, g in zip(self.pattern(i), guess)))

    def attempt(self, i, guess):
        if self.over or i not in self.open_words() or not self.can_write(i, guess):
            raise ValueError(f"illegal attempt: {i} {guess!r}")
        self.attempts.append({"word": i, "guess": guess})
        if guess == self.words[i]["answer"]:
            self.solved.add(i)
            self.letters.update(zip(self.path(i), guess))
            self.streak = 0
        else:
            self.last_seen[i] = self.pattern(i)
            self.wrong[i].add(guess)
            self.streak += 1

    def result(self, persona):
        return {"persona": persona, "attempts": self.attempts, "gave_up": self.gave_up, "words_solved": len(self.solved)}


def read(stories, persona):
    """The persona's day, before any clue is shown. Returns (headlines, notes, every word it met today)."""
    who, topic, _ = PERSONAS[persona]
    headlines = "\n".join(f"- {s['title']}" for s in stories)
    articles = "\n\n".join(f"{s['title']}\n{' '.join(s['text'].split()[:STORY_WORDS])}"
                           for s in stories if s["topic"] == topic)
    notes = llm.ask(READ.format(headlines=headlines, articles=articles, n=NOTE_WORDS),
                    f"You are {who}, an ordinary reader in India.", llm.PLAYER_MODEL, label=f"read {persona}")
    met = set(re.findall(r"[A-Z]+", (headlines + " " + articles).upper()))
    return headlines, " ".join(notes.split()[:NOTE_WORDS]), met


def comes_to_mind(guess, pattern, met):
    """The AI knows far more than one reader does, and telling it to forget does not work. So code checks:
    a word this reader did not meet today only comes to mind once some of its letters are in place."""
    return guess in met or sum(c != "_" for c in pattern) * JOG_MEMORY >= len(pattern)


def look(game, persona, headlines, notes, met):
    """One look over the open clues. Returns [(word, guess)]: real guesses, surest first, then the passes."""
    open_words = game.open_words()
    clues = "\n".join(f"{i}: {game.words[i]['clue']} ({len(game.pattern(i))} letters, {game.pattern(i)})"
                      for i in open_words)
    wrong = "".join(f"You already tried {g} for {i}; it was wrong.\n" for i in open_words for g in sorted(game.wrong[i]) if g)
    said = llm.ask(PLAY.format(headlines=headlines, notes=notes, clues=clues, wrong=wrong),
                   f"You are {PERSONAS[persona][0]}, an ordinary reader in India.",
                   llm.PLAYER_MODEL, TURN, label=f"play {persona}", effort="low")["tries"]
    tries = {}
    for t in said:
        word, guess = t["word"].strip().upper(), "".join(filter(str.isalpha, t["guess"].upper()))
        if word in open_words and word not in tries:
            ok = game.can_write(word, guess) and comes_to_mind(guess, game.pattern(word), met)
            tries[word] = guess if ok else ""
    tries.update((i, "") for i in open_words if i not in tries)
    return sorted(tries.items(), key=lambda t: not t[1])  # a stable sort, so the AI's order is kept


def play(puzzle, stories, persona):
    headlines, notes, met = read(stories, persona)
    game = Game(puzzle, PERSONAS[persona][2])
    while not game.over:
        shown = {i: game.pattern(i) for i in game.open_words()}
        for word, guess in look(game, persona, headlines, notes, met):
            if game.over:
                break
            # New letters arrived since this look: skip a pass or a guess that no longer fits, and look again.
            if game.pattern(word) != shown[word] and (not guess or not game.can_write(word, guess)):
                continue
            game.attempt(word, guess)
    return game.result(persona)


def play_all(puzzle, stories):
    """All three personas play the same puzzle, each on their own."""
    with ThreadPoolExecutor(len(PERSONAS)) as pool:
        return list(pool.map(lambda p: play(puzzle, stories, p), PERSONAS))


if __name__ == "__main__":
    import check_puzzle, creator, news
    day, seed = sys.argv[1], int((sys.argv + ["1"])[2])
    cache = Path(__file__).with_name(".cache")
    found = json.loads((cache / f"candidates-{day}.json").read_text("utf-8"))
    puzzle, _ = creator.make_puzzle(f"dev-{day}-{seed}", day, found, random.Random(seed))
    puzzle["plays"] = play_all(puzzle, news.news_for(day))
    (cache / f"dev-{day}-{seed}.json").write_text(json.dumps(puzzle, ensure_ascii=False, indent=1), "utf-8")
    print("\n".join(puzzle["grid"]))
    solved = {p["persona"]: {a["word"] for a in p["attempts"] if a["guess"] == {w["id"]: w["answer"] for w in puzzle["words"]}[a["word"]]}
              for p in puzzle["plays"]}
    for w in puzzle["words"]:
        print(f"{w['id']:3} {w['answer']:10} {w['topic']:16} {''.join(p[0].upper() if w['id'] in s else '.' for p, s in solved.items())}  {w['clue']}")
    print({p["persona"]: (p["words_solved"], "gave up" if p["gave_up"] else "finished") for p in puzzle["plays"]},
          "checker:", check_puzzle.check(puzzle) or "PASS")

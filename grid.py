"""Fit 8 words into a 9x9 crossword. Plain Python, no AI.

A layout is {word: (row, col, direction)}, counting rows and columns from 0.
Run `python grid.py` to see one built from sample words.
"""
import random

SIZE, WORDS = 9, 8
STEP = {"across": (0, 1), "down": (1, 0)}


def cells(word, row, col, direction):
    dr, dc = STEP[direction]
    return [(row + i * dr, col + i * dc) for i in range(len(word))]


def fits(word, row, col, direction, letters, used):
    """Can the word go here? It must cross a placed word and touch nothing else.

    letters: {cell: letter}; used: {(cell, direction)} already covered by a word.
    """
    dr, dc = STEP[direction]
    end_r, end_c = row + dr * len(word), col + dc * len(word)  # the square just after the word
    if row < 0 or col < 0 or end_r - dr >= SIZE or end_c - dc >= SIZE:
        return False
    if (row - dr, col - dc) in letters or (end_r, end_c) in letters:
        return False  # would run into another word end to end
    crossings = 0
    for (r, c), letter in zip(cells(word, row, col, direction), word):
        if (r, c) in letters:
            if letters[r, c] != letter or ((r, c), direction) in used:
                return False
            crossings += 1
        elif (r + dc, c + dr) in letters or (r - dc, c - dr) in letters:
            return False  # would sit side by side with another word
    return crossings > 0


def spots(word, letters, used, rng, most=3):
    """Up to `most` random places where the word could legally go."""
    found = []
    squares = [(cell, letter) for cell, letter in letters.items() if letter in word]
    rng.shuffle(squares)
    for (r, c), letter in squares:
        for d, (dr, dc) in STEP.items():
            if ((r, c), d) in used:
                continue
            for i, own in enumerate(word):
                spot = (r - i * dr, c - i * dc, d)
                if own == letter and spot not in found and fits(word, *spot, letters, used):
                    found.append(spot)
                    if len(found) == most:
                        return found
    return found


def build(words, rng, budget=30, weights=None):
    """Try once to build a layout of 8 words. Returns None if the budget runs out.

    The small budget is deliberate: with 40 words, restarting beats digging out of a dead end.
    weights: {word: number}; heavier words tend to be tried first.
    """
    words = [w for w in dict.fromkeys(words) if 3 <= len(w) <= SIZE]
    if len(words) < WORDS:
        return None
    if weights:
        order = lambda: sorted(words, key=lambda w: rng.random() ** (1 / weights[w]), reverse=True)
    else:
        order = lambda: rng.sample(words, len(words))
    steps = 0

    def extend(layout, letters, used):
        nonlocal steps
        if len(layout) == WORDS:
            return layout
        for word in order():
            if word in layout:
                continue
            for spot in spots(word, letters, used, rng):
                steps += 1
                if steps > budget:
                    return None
                path = cells(word, *spot)
                done = extend({**layout, word: spot}, {**letters, **dict(zip(path, word))},
                              used | {(cell, spot[2]) for cell in path})
                if done or steps > budget:
                    return done
        return None  # dead end: step back and try something else

    first, direction = order()[0], rng.choice(list(STEP))
    free, middle = rng.randint(0, SIZE - len(first)), rng.randint(2, 6)
    spot = (middle, free, direction) if direction == "across" else (free, middle, direction)
    path = cells(first, *spot)
    return extend({first: spot}, dict(zip(path, first)), {(cell, direction) for cell in path})


def layouts(words, rng, count=100, weigh=lambda: None):
    """Up to `count` layouts. An empty list means these words do not fit together. weigh() gives each try its weights."""
    return [found for found in (build(words, rng, weights=weigh()) for _ in range(count)) if found]


def crossings(layout):
    """How many letters are shared by two words. 7 is the least that can join 8 words."""
    return sum(map(len, layout)) - len({cell for w, spot in layout.items() for cell in cells(w, *spot)})


def to_puzzle(puzzle_id, day, layout, entries):
    """Turn a layout into dubdub's file format. entries: {word: {clue, topic, source}}."""
    board = [["#"] * SIZE for _ in range(SIZE)]
    for word, spot in layout.items():
        for (r, c), letter in zip(cells(word, *spot), word):
            board[r][c] = letter
    # Number the starting squares left to right, top to bottom; across comes before down.
    numbers = {start: n for n, start in enumerate(sorted({spot[:2] for spot in layout.values()}), 1)}
    words = [{"id": f"{numbers[r, c]}{d[0].upper()}", "direction": d, "row": r + 1, "col": c + 1, "answer": w,
              "clue": entries[w]["clue"], "topic": entries[w]["topic"], "source": entries[w]["source"]}
             for w, (r, c, d) in sorted(layout.items(), key=lambda item: item[1])]
    return {"puzzle_id": puzzle_id, "news_date": day, "grid": ["".join(row) for row in board],
            "words": words, "plays": []}


if __name__ == "__main__":
    demo = "CRICKET TRAIN ACTOR BUDGET SINGER MEDAL ALBUM TRAILER WICKET MERGER FILM TARIFF".split()
    best = max(layouts(demo, random.Random()), key=crossings)
    print("\n".join(" ".join(row).replace("#", ".") for row in
                    to_puzzle("demo", "2026-12-08", best, {w: dict.fromkeys(("clue", "topic", "source")) for w in best})["grid"]))
    print(f"{crossings(best)} crossings: {', '.join(best)}")

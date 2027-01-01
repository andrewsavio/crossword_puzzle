"""How the creator learns. Its "brain" is a small JSON-friendly dict:

    results  one row per attempt: who, news sections that mention the word, headline or body, clue level, how much of the word was filled in, solved or not
    cut      how much of a word has to be filled in before the letters really help, worked out from the results
    rules    a few clue-writing lessons the AI rewrites after every round, each tied to real plays
    words    every clue used so far and how it went, as evidence for the rules

It learns only from puzzles and play records. Nobody tells it what each persona reads or when they give up.
"""
import collections, math, re

import grid, llm

PEOPLE = ("sports_fan", "entertainment_fan", "current_affairs_fan")
TARGET = (5, 6)
MAX_RULES = 6
CUTS = (0.35, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5)  # possible values of "cut"; the first is the guess before any evidence
DOUBT = 3  # how many results it takes before a narrow group outweighs the broader one

REFLECT = """You write news crosswords. Three readers play each one, and you want every reader to solve 5 or 6 of
the 8 words. Here is how they did with each clue so far, and how many letters crossing words had already filled in
when they last tried it ("-" means they gave up before trying it):

{history}

Your clue-writing rules until now:
{rules}

How your rules are used: a writer follows them when suggesting about 48 words, each with a direct, a medium and
an oblique clue based on that day's news. A program then picks the 8 words and the clue levels, using its own
table of solve rates. So write rules for the writer: which words to offer, and how to word their clues.

Rewrite your rules for the next puzzle: at most {n}, each one short and practical. Keep what the results support, change or drop what they don't, and add what you have noticed.
Rules must work for any day's news, so don't mention particular stories. For each rule, list the answers above
that support it. Then say in one or two sentences what you changed and why."""

RULES = {"type": "object", "required": ["rules", "why"], "properties": {"why": {"type": "string"}, "rules": {
    "type": "array", "items": {"type": "object", "required": ["rule", "evidence"], "properties": {
        "rule": {"type": "string"}, "evidence": {"type": "array", "items": {"type": "string"}}}}}}}


def new_brain():
    return {"results": [], "cut": CUTS[0], "rules": [], "words": []}


def tries(puzzle):
    """Replay the play records: (persona, word id, letters already filled in, solved?) for every attempt."""
    words = {w["id"]: w for w in puzzle["words"]}
    spots = {i: grid.cells(w["answer"], w["row"], w["col"], w["direction"]) for i, w in words.items()}
    for play in puzzle["plays"]:
        known = set()
        for a in play["attempts"]:
            i, solved = a["word"], a["guess"] == words[a["word"]]["answer"]
            yield play["persona"], i, sum(c in known for c in spots[i]), solved
            if solved:
                known.update(spots[i])


def best_cut(results):
    """Try each cut and keep the one that best separates solved from missed (highest likelihood)."""
    def fit(cut):
        n = collections.Counter(((r["person"], r["where"], *r["sections"]), r["share"] >= cut, r["solved"]) for r in results)
        return sum(k * math.log((k + 0.5) / (k + n[group, helped, not solved] + 1)) for (group, helped, solved), k in n.items())
    return max(CUTS, key=fit)


def observe(brain, puzzle, tags):
    """Return a new brain that also remembers this puzzle. tags: {answer: {"where", "level"}}.

    Words never tried after giving up are left out of the results: they are unknown, not missed.
    """
    words = {w["id"]: {"day": puzzle["news_date"], "answer": w["answer"], "clue": w["clue"], "topic": w["topic"],
                       **tags[w["answer"]], "solved": dict.fromkeys(PEOPLE), "letters": dict.fromkeys(PEOPLE)}
             for w in puzzle["words"]}
    results = list(brain["results"])
    for person, i, letters, solved in tries(puzzle):
        w = words[i]
        w["solved"][person], w["letters"][person] = solved, letters  # the last try is the one that counts
        results.append({"person": person, "sections": w["sections"], "where": w["where"], "level": w["level"],
                        "share": round(letters / len(w["answer"]), 3), "solved": solved})
    return {**brain, "results": results, "cut": best_cut(results), "words": brain["words"] + list(words.values())}


def belief(brain, person, **group):
    """(successes, failures) the creator has in mind for this person and group of words.

    Starts from a plain 50/50 and narrows step by step: person, headline or body, enough letters filled in or not,
    topic, clue level. Each narrower group leans on the broader one until it has enough results of its own.
    For a topic, only words from that section alone count: with two sections, nobody can tell which one helped.
    """
    rows = [{**r, "helped": r["share"] >= brain["cut"]} for r in brain["results"] if r["person"] == person]
    good, bad = 1.0, 1.0
    for narrow in (None, "where", "helped", "topic", "level"):
        if narrow:
            if narrow not in group:
                continue
            rows = [r for r in rows if (r["sections"] == [group["topic"]] if narrow == "topic" else r[narrow] == group[narrow])]
            share = good / (good + bad)
            good, bad = DOUBT * share, DOUBT * (1 - share)
        wins = sum(r["solved"] for r in rows)
        good, bad = good + wins, bad + len(rows) - wins
    return good, bad


def chance(brain, person, **group):
    good, bad = belief(brain, person, **group)
    return good / (good + bad)


def beliefs(brain, groups, rng=None):
    """{(person, sections, where, level): (chance with few letters filled in, chance with enough)}.

    A word in several sections is as easy as in the one this person does best with. With rng, draw from the doubt so training rounds explore.
    """
    def guess(good, bad):
        return rng.betavariate(good, bad) if rng else good / (good + bad)
    def easiest(*options):
        return max(options, key=lambda o: o[0] / sum(o))
    return {(p, sections, where, level): tuple(guess(*easiest(*(belief(brain, p, where=where, topic=t, level=level, helped=h)
                                                                for t in sections))) for h in (False, True))
            for sections, where, level in groups for p in PEOPLE}


def on_target(chances, spots, cut, luck):
    """Imagine someone working through a puzzle, each solved word filling in letters of others. How often do they solve 5 or 6?

    chances: (with few letters, with enough) per word. spots: each word's squares as a bit mask.
    luck: one list of random numbers per imagined play, one number per word.
    """
    need = [cut * spot.bit_count() for spot in spots]
    hits = 0
    for draw in luck:
        filled, left, moved = 0, range(len(spots)), True
        while moved:
            stuck = []
            for k in left:
                if draw[k] < chances[k][(filled & spots[k]).bit_count() >= need[k]]:
                    filled |= spots[k]
                else:
                    stuck.append(k)
            moved, left = len(stuck) < len(left), stuck
        hits += TARGET[0] <= len(spots) - len(left) <= TARGET[1]
    return hits / len(luck)


def scores(puzzle):
    return {p["persona"]: p["words_solved"] for p in puzzle["plays"]}


def rewrite_rules(brain):
    """Ask the AI to rethink its clue rules. Rules without real evidence are dropped."""
    def mark(w, person):
        if w["solved"][person] is None:
            return f"{person} -"
        return f"{person} {'solved' if w['solved'][person] else 'missed'} with {w['letters'][person]} of {len(w['answer'])} letters"
    history = "\n".join(f"{w['day']} {w['answer']} ({w['topic']}, {w['level']} clue, word from {w['where']}): \"{w['clue']}\" "
                        + ", ".join(mark(w, p) for p in PEOPLE) for w in brain["words"])
    old = "\n".join(f"- {r['rule']}" for r in brain["rules"]) or "(none yet)"
    said = llm.ask(REFLECT.format(history=history, rules=old, n=MAX_RULES), "You learn from evidence and change your mind.",
                   llm.CREATOR_MODEL, RULES, label="learn")
    used = {w["answer"] for w in brain["words"]}
    # Evidence may come back as "ALBUM", "2026-12-08 ALBUM" or "ALBUM (missed by two)", so look for the answers inside it.
    rules = [{"rule": r["rule"].strip(),
              "evidence": [a for a in dict.fromkeys(re.findall(r"[A-Z]+", " ".join(r["evidence"]).upper())) if a in used]}
             for r in said["rules"]]
    return [r for r in rules if r["evidence"]][:MAX_RULES], said["why"].strip()


def learn(brain, puzzle, tags):
    """One full learning step. Returns (new brain, the AI's reason for its rule changes)."""
    after = observe(brain, puzzle, tags)
    after["rules"], why = rewrite_rules(after)
    return after, why


def table_rows(before, after):
    """The solve-rate table as Markdown, showing how this round moved it."""
    lines = ["| Words | " + " | ".join(p.replace("_", " ") for p in PEOPLE) + " |", "|---" * (len(PEOPLE) + 1) + "|"]
    for where in ("headline", "body"):
        for topic in ("sports", "entertainment", "current_affairs"):
            for helped in (False, True):
                group = {"where": where, "topic": topic, "helped": helped}
                cells = [f"{chance(before, p, **group):.0%} -> {chance(after, p, **group):.0%}" for p in PEOPLE]
                lines.append(f"| {topic.replace('_', ' ')}, {where}, {'enough' if helped else 'few'} letters | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def score_table(puzzles):
    """The top of the log: every round's scores at a glance."""
    lines = ["| Round | News of | " + " | ".join(p.replace("_", " ") for p in PEOPLE) + " | On target |", "|---" * (len(PEOPLE) + 3) + "|"]
    for number, puzzle in enumerate(puzzles, 1):
        got = scores(puzzle)
        hit = sum(TARGET[0] <= n <= TARGET[1] for n in got.values())
        lines.append(f"| {number} | {puzzle['news_date']} | " + " | ".join(str(got[p]) for p in PEOPLE) + f" | {hit} of {len(got)} |")
    return "\n".join(lines)


def main_changes(before, after, most=3):
    """Say in plain sentences what this round changed: the biggest shifts in belief, and how much letters help."""
    shifts = []
    for p in PEOPLE:
        for where, place in (("headline", "in a headline"), ("body", "only inside a story")):
            for topic in ("sports", "entertainment", "current_affairs"):
                old, new = (chance(b, p, where=where, topic=topic) for b in (before, after))
                shifts.append((abs(new - old), f"- It now expects the {p.replace('_', ' ')} to solve {new:.0%} of {topic.replace('_', ' ')} "
                                               f"words that appear {place}. Before this round it expected {old:.0%}."))
    lines = [text for _, text in sorted(shifts, key=lambda s: -s[0])[:most]]
    if after["cut"] != before["cut"]:
        lines.append(f"- It now thinks crossing letters start to help once {after['cut']:.0%} of a word is filled in, not {before['cut']:.0%}.")
    kept = {r["rule"] for r in before["rules"]} & {r["rule"] for r in after["rules"]}
    lines.append(f"- It rewrote its clue rules: {len(after['rules'])} now, {len(kept)} of them word for word as before.")
    return lines


def log_entry(number, puzzle, tags, before, after, why):
    """The improvement log entry for one round, written entirely from the records."""
    got = scores(puzzle)
    hit = sum(TARGET[0] <= n <= TARGET[1] for n in got.values())
    mix = {}
    for w in puzzle["words"]:
        key = f"{w['topic'].replace('_', ' ')} {tags[w['answer']]['where']}"
        mix[key] = mix.get(key, 0) + 1
    rules = [f"- {r['rule']} (evidence: {', '.join(r['evidence'])})" for r in after["rules"]]
    return "\n".join([
        f"## Round {number}: news of {puzzle['news_date']}", "",
        "| Persona | Words solved | Gave up |", "|---|---|---|",
        *(f"| {p['persona'].replace('_', ' ')} | {p['words_solved']} of 8 | {'yes' if p['gave_up'] else 'no'} |" for p in puzzle["plays"]), "",
        f"**On target (5 or 6):** {hit} of {len(got)} personas.", "",
        "**Words used:** " + ", ".join(f"{n} {k}" for k, n in sorted(mix.items())) + ".", "",
        "**What the creator changed for the next puzzle:**", "", *main_changes(before, after), "",
        f"**Why it changed its rules:** {why}", "",
        "**Its clue rules now:**", "", *(rules or ["- None"]), "",
        "<details><summary>Everything it believes (chance of solving, before -> after this round)</summary>", "", table_rows(before, after), "",
        f"\"Enough letters\" means at least {after['cut']:.0%} of the word is already filled in by crossing words "
        f"(before this round: {before['cut']:.0%}). The creator works this out from the plays.", "",
        "</details>", ""])

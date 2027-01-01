"""How the creator learns. Its "brain" is a small JSON-friendly dict:

    results  one row per word a persona tried: who, topic, headline or body, clue level, solved or not
    rules    a few clue-writing lessons the AI rewrites after every round, each tied to real plays
    words    every clue used so far and how it went, as evidence for the rules

It learns only from puzzles and play records. Nobody tells it what each persona reads or when they give up.
"""
import re

import llm

PEOPLE = ("sports_fan", "entertainment_fan", "current_affairs_fan")
TARGET = (5, 6)
MAX_RULES = 6
DOUBT = 3  # how many results it takes before a narrow group outweighs the broader one

REFLECT = """You write news crosswords. Three readers play each one, and you want every reader to solve 5 or 6 of
the 8 words. Here is how they did with each clue so far ("-" means they gave up before trying it):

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
    return {"results": [], "rules": [], "words": []}


def outcomes(puzzle):
    """{persona: {word id: solved?}}. Words never tried after giving up are left out: they are unknown, not missed."""
    answers = {w["id"]: w["answer"] for w in puzzle["words"]}
    out = {}
    for play in puzzle["plays"]:
        mine = out[play["persona"]] = {}
        for a in play["attempts"]:
            mine[a["word"]] = mine.get(a["word"], False) or a["guess"] == answers[a["word"]]
    return out


def observe(brain, puzzle, tags):
    """Return a new brain that also remembers this puzzle. tags: {answer: {"where", "level"}}."""
    seen = outcomes(puzzle)
    results, words = list(brain["results"]), list(brain["words"])
    for w in puzzle["words"]:
        tag = tags[w["answer"]]
        for person, tried in seen.items():
            if w["id"] in tried:
                results.append({"person": person, "topic": w["topic"], **tag, "solved": tried[w["id"]]})
        words.append({"day": puzzle["news_date"], "answer": w["answer"], "clue": w["clue"], "topic": w["topic"], **tag,
                      "solved": {person: tried.get(w["id"]) for person, tried in seen.items()}})
    return {**brain, "results": results, "words": words}


def belief(brain, person, **group):
    """(successes, failures) the creator has in mind for this person and group of words.

    Starts from a plain 50/50 and narrows step by step: person, headline or body, topic, clue level.
    Each narrower group leans on the broader one until it has enough results of its own.
    """
    rows = [r for r in brain["results"] if r["person"] == person]
    good, bad = 1.0, 1.0
    for narrow in (None, "where", "topic", "level"):
        if narrow:
            if narrow not in group:
                break
            rows = [r for r in rows if r[narrow] == group[narrow]]
            share = good / (good + bad)
            good, bad = DOUBT * share, DOUBT * (1 - share)
        wins = sum(r["solved"] for r in rows)
        good, bad = good + wins, bad + len(rows) - wins
    return good, bad


def chance(brain, person, **group):
    good, bad = belief(brain, person, **group)
    return good / (good + bad)


def beliefs(brain, groups, rng=None):
    """{(person, topic, where, level): chance of solving}. With rng, draw from the doubt so training rounds explore."""
    table = {}
    for topic, where, level in groups:
        for person in PEOPLE:
            good, bad = belief(brain, person, where=where, topic=topic, level=level)
            table[person, topic, where, level] = rng.betavariate(good, bad) if rng else good / (good + bad)
    return table


def on_target(chances):
    """Probability that the number of solved words lands on 5 or 6."""
    spread = [1.0]
    for p in chances:
        spread = [(spread[n] if n < len(spread) else 0) * (1 - p) + (spread[n - 1] * p if n else 0)
                  for n in range(len(spread) + 1)]
    return sum(spread[n] for n in range(TARGET[0], TARGET[1] + 1) if n < len(spread))


def scores(puzzle):
    return {p["persona"]: p["words_solved"] for p in puzzle["plays"]}


def rewrite_rules(brain):
    """Ask the AI to rethink its clue rules. Rules without real evidence are dropped."""
    mark = {True: "solved", False: "missed", None: "-"}
    history = "\n".join(f"{w['day']} {w['answer']} ({w['topic']}, {w['level']} clue, word from {w['where']}): \"{w['clue']}\" "
                        + ", ".join(f"{p} {mark[s]}" for p, s in w["solved"].items()) for w in brain["words"])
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
            cells = [f"{chance(before, p, where=where, topic=topic):.0%} -> {chance(after, p, where=where, topic=topic):.0%}"
                     for p in PEOPLE]
            lines.append(f"| {topic.replace('_', ' ')}, {where} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def log_entry(number, puzzle, tags, before, after, why):
    """The improvement log entry for one round, written entirely from the records."""
    got = scores(puzzle)
    hit = sum(TARGET[0] <= n <= TARGET[1] for n in got.values())
    mix = {}
    for w in puzzle["words"]:
        key = f"{w['topic'].replace('_', ' ')} {tags[w['answer']]['where']}"
        mix[key] = mix.get(key, 0) + 1
    old, new = ({r["rule"] for r in b["rules"]} for b in (before, after))
    changes = [f"- Added: {r['rule']} (evidence: {', '.join(r['evidence'])})" for r in after["rules"] if r["rule"] not in old]
    changes += [f"- Dropped: {r['rule']}" for r in before["rules"] if r["rule"] not in new]
    return "\n".join([
        f"## Round {number}: news of {puzzle['news_date']}", "",
        "| Persona | Words solved | Gave up |", "|---|---|---|",
        *(f"| {p['persona'].replace('_', ' ')} | {p['words_solved']} of 8 | {'yes' if p['gave_up'] else 'no'} |" for p in puzzle["plays"]), "",
        f"**On target (5 or 6):** {hit} of {len(got)} personas.", "",
        "**Words used:** " + ", ".join(f"{n} {k}" for k, n in sorted(mix.items())) + ".", "",
        "**What the creator now believes** (chance of solving, before -> after this round):", "", table_rows(before, after), "",
        "**Changes to its clue rules:**", "", *(changes or ["- None"]), "", f"**Its reason:** {why}", ""])

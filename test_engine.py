"""Run: python -m unittest   (no AI calls, no internet)"""
import json, random, re, subprocess, tempfile, unittest
from pathlib import Path
from unittest import mock

import check_puzzle, creator, grid, learn, llm, news, player, run

HERE = Path(__file__).parent


class StarterFiles(unittest.TestCase):
    def test_sample_passes_checker(self):
        self.assertEqual(check_puzzle.check(json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))), [])


class Ask(unittest.TestCase):
    def ask(self, *replies, **kw):
        """Call llm.ask with fake command-line replies; return (answer, number of calls, log rows)."""
        runs = [r if isinstance(r, Exception) else
                subprocess.CompletedProcess([], int(r.get("is_error", False)), json.dumps(r) if r else "", "broken")
                for r in replies]
        with tempfile.TemporaryDirectory() as d, mock.patch("subprocess.run", side_effect=runs) as run, \
                mock.patch("time.sleep"), mock.patch("shutil.which", return_value="claude"), \
                mock.patch.object(llm, "USAGE_LOG", Path(d) / "u.jsonl"):
            self.run_mock = run
            answer = llm.ask("secret-free prompt", "sys", "m", **kw)
            return answer, run.call_count, len(llm.USAGE_LOG.read_text().splitlines())

    def test_retries_then_succeeds(self):
        got = self.ask({}, subprocess.TimeoutExpired("claude", 1), {"result": "ok"})
        self.assertEqual(got, ("ok", 3, 1))

    def test_schema_returns_parsed_json(self):
        self.assertEqual(self.ask({"result": "x", "structured_output": {"a": 1}}, schema={})[0], "x")
        self.assertEqual(self.ask({"result": "x", "structured_output": {"a": 1}}, schema={"type": "object"})[0], {"a": 1})

    def test_gives_up_after_three(self):
        with self.assertRaises(llm.LLMError):
            self.ask(*[{"is_error": True, "result": "overloaded"}] * 3)
        self.assertEqual(self.run_mock.call_count, 3)

    def test_usage_limit_stops_at_once(self):
        with self.assertRaises(llm.LimitReached):
            self.ask({"is_error": True, "api_error_status": 429, "result": "limit"})
        self.assertEqual(self.run_mock.call_count, 1)

    def test_calls_are_isolated(self):
        self.ask({"result": "ok"})
        cmd = self.run_mock.call_args[0][0]
        self.assertEqual(cmd[cmd.index("--tools") + 1], "")
        for flag in ("--safe-mode", "--strict-mcp-config", "--no-session-persistence"):
            self.assertIn(flag, cmd)


class News(unittest.TestCase):
    def story(self, topic, words, title="t"):
        return {"title": title, "topic": topic, "text": "w " * words}

    def test_scroll_date_is_converted_to_ist(self):
        page = """{"headline": "A \\"big\\" film &amp; more", "datePublished": "2026-12-30T20:00:00+00:00"}
            <p>menu</p><div class="scroll-article-content"><p>Body <em>text</em>.</p></div>"""
        got = news.parse_scroll(page, "u")
        self.assertEqual((got["published_date"], got["title"], got["text"]),
                         ("2026-12-31", 'A "big" film & more', "Body text ."))

    def test_plain_removes_leftover_markup(self):
        self.assertEqual(news.plain("<p>A &amp; B&lt;&gt;</p><script>x</script>"), "A & B")

    def test_topics(self):
        self.assertEqual(news.topic_of("India win 2nd ODI", [33]), "sports")
        self.assertEqual(news.topic_of("Hollywood actor dies", [33]), "entertainment")
        self.assertEqual(news.topic_of("Parliament passes bill", [41706]), "current_affairs")
        self.assertEqual(news.topic_of("Fog in Punjab", [37]), "other")

    def test_choose_drops_repeats_and_caps(self):
        many = [self.story("sports", n + 1, f"t{n}") for n in range(20)]
        self.assertEqual(len(news.choose(many + many)), news.PER_TOPIC)

    def test_enough_needs_all_three_topics(self):
        base = [self.story("sports", 70)] * 3 + [self.story("current_affairs", 70)] * 3
        self.assertFalse(news.enough(base)[0])
        self.assertFalse(news.enough(base + [self.story("entertainment", 100)])[0])
        self.assertTrue(news.enough(base + [self.story("entertainment", 500)])[0])
        self.assertFalse(news.enough(base[1:] + [self.story("entertainment", 500)])[0])


class Grid(unittest.TestCase):
    WORDS = sorted({w.upper() for w in re.findall(r"[A-Za-z]{3,9}", " ".join((grid.build.__doc__, grid.fits.__doc__,
        """minister cricket budget parliament railway festival actor director singer album trailer medal wicket captain
        squad series champion hockey chess tariff market election governor visa embassy drone missile rescue avalanche
        monsoon solar airport metro tribunal verdict strike union wages export rupee shares bank merger startup robot
        satellite vaccine hospital school exam flood bridge tunnel temple museum novel poem drama comedy thriller
        sequel villain hero studio camera oscar premiere ticket concert guitar tabla raga final league goal penalty
        umpire spinner bowler batter century innings stadium marathon archer squash tennis racket serve title crown""")))})

    def problems(self, layout, words):
        """Judge a layout with the supplied checker, ignoring that nobody has played it yet."""
        self.assertLessEqual(set(layout), set(words))
        entry = {"clue": "-", "topic": "other", "source": {"url": "http://x", "published_date": "2026-12-08"}}
        puzzle = grid.to_puzzle("t", "2026-12-08", layout, {w: entry for w in layout})
        return [e for e in check_puzzle.check(puzzle) if e != "need one play per persona"]

    def test_100_random_word_sets_pass_the_checker(self):
        rng, checked = random.Random(1), 0
        for n in range(100):
            size = (8, 12, 30, 40)[n % 4]  # short lists often have no answer; long ones always should
            words = rng.sample(self.WORDS, size)
            found = grid.layouts(words, rng, 10)
            checked += len(found)
            self.assertTrue(found or size < 30)
            for layout in found:
                self.assertEqual(self.problems(layout, words), [])
        self.assertGreater(checked, 300)

    def test_no_fit_is_clean(self):
        self.assertEqual(grid.layouts(["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG", "HHH"], random.Random(1), 5), [])
        self.assertEqual(grid.layouts(["CAT", "CAT", "TOOLONGWORD"], random.Random(1), 5), [])

    def test_same_seed_same_puzzle(self):
        self.assertEqual(*(grid.layouts(self.WORDS, random.Random(7), 3) for _ in range(2)))

    def test_export_reproduces_the_sample(self):
        sample = json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))
        layout = {w["answer"]: (w["row"] - 1, w["col"] - 1, w["direction"]) for w in reversed(sample["words"])}
        made = grid.to_puzzle(sample["puzzle_id"], sample["news_date"], layout, {w["answer"]: w for w in sample["words"]})
        self.assertEqual(made, {**sample, "plays": []})
        self.assertEqual(grid.crossings(layout), 7)


class Creator(unittest.TestCase):
    STORIES = [{"title": "Actor wins award", "text": "The actor thanked Mumbai fans.", "topic": "entertainment",
                "url": "http://x", "published_date": "2026-12-08"}]

    def word(self, answer="MUMBAI", clue="City whose fans were thanked", story=1):
        return {"story": story, "answer": answer, "kind": "other", "direct": clue, "medium": clue, "oblique": clue}

    def tidy(self, *words):
        return creator.tidy(words, self.STORIES, self.STORIES)

    def test_bad_clues_are_rejected(self):
        for clue, answer in [("", "ACTOR"), ("Person acting on stage", "ACTOR"), ("An actor by trade", "ACTOR"),
                             ("Will sing errors away", "SINGER"), ("Indian side", "INDIA"), ("Championship winner", "CHAMPION"),
                             ("Shubman's surname, seen on the scoreboard", "GILL"), ("Last name of the captain", "GILL")]:
            self.assertFalse(creator.clue_ok(clue, answer), (clue, answer))
        for clue, answer in [("Performer making a directing debut", "ACTOR"), ("City whose fans were thanked", "MUMBAI"),
                             ("It fell on the last ball", "WICKET")]:
            self.assertTrue(creator.clue_ok(clue, answer), (clue, answer))

    def test_clue_may_not_give_away_another_answer(self):
        trailer = {"answer": "TRAILER", "clue": "Preview that broke a record"}
        self.assertFalse(creator.clash([trailer, {"answer": "ALBUM", "clue": "Midnight release"}]))
        self.assertTrue(creator.clash([trailer, {"answer": "RECORD", "clue": "Best ever"}]))

    def test_good_word_is_tagged(self):
        got = self.tidy(self.word(), self.word("Actor", "Performer on a winning night"))
        self.assertEqual([(c["answer"], c["where"]) for c in got.values()], [("MUMBAI", "body"), ("ACTOR", "headline")])
        self.assertEqual(got["MUMBAI"]["source"]["published_date"], "2026-12-08")

    def test_every_section_that_mentions_a_word_is_recorded(self):
        more = [{**self.STORIES[0], "title": "Match report", "text": "Mumbai won.", "topic": "sports"},
                {**self.STORIES[0], "title": "Poll", "text": "Nobody voted.", "topic": "current_affairs"}]
        got = creator.tidy([self.word()], self.STORIES, self.STORIES + more)
        self.assertEqual(got["MUMBAI"]["sections"], ["sports", "entertainment"])

    def test_checker_rejects_unknown_answers(self):
        self.assertIn("would recognise the answer", creator.CHECK)
        self.assertEqual(creator.listing("kind")["properties"]["words"]["items"]["properties"]["kind"], {"enum": ["place", "person", "other"]})

    def found(self, kinds):
        return [{"answer": w, "clues": {"direct": "-"}, "kind": kinds[n % len(kinds)], "topic": creator.TOPICS[n % 3], "sections": [creator.TOPICS[n % 3]],
                 "where": "body", "source": {"title": "t", "url": f"u{n}", "published_date": "2026-12-08"}} for n, w in enumerate(Grid.WORDS[:60])]

    def test_places_and_people_are_limited(self):
        found = self.found(("place", "person", "place", "person", "other"))
        kind = {c["answer"]: c["kind"] for c in found}
        for seed in range(5):
            puzzle, _ = creator.make_puzzle("t", "2026-12-08", found, random.Random(seed), count=100)
            used = [kind[w["answer"]] for w in puzzle["words"]]
            self.assertLessEqual(used.count("place"), 3)
            self.assertLessEqual(used.count("person"), 2)

    def test_thin_day_still_gives_a_puzzle(self):
        with mock.patch("builtins.print") as said:
            puzzle, _ = creator.make_puzzle("t", "2026-12-08", self.found(("place",)), random.Random(1), count=50)
        self.assertEqual(len(puzzle["words"]), 8)
        self.assertIn("Warning", said.call_args.args[0])

    def test_writer_is_told_to_avoid_first_names(self):
        self.assertIn("only a person's first name", creator.WRITE)

    def test_bad_words_are_rejected(self):
        self.assertEqual(self.tidy(self.word("DELHI"), self.word("MUMB"), self.word("AB"), self.word("MUMBAI FANS"),
                                   self.word(story=2), self.word(story=0), self.word("ACTOR", "An acting job")), {})

    def test_only_explicitly_approved_clues_survive(self):
        verdict = {"answer": "MUMBAI", "direct": "ok", "medium": "not in story", "oblique": "OK"}
        self.assertEqual(list(creator.keep_approved(self.tidy(self.word()), [verdict])[0]["clues"]), ["direct", "oblique"])
        self.assertEqual(creator.keep_approved(self.tidy(self.word()), []), [])


class Player(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))
        self.answers = {w["id"]: w["answer"] for w in self.sample["words"]}

    def game(self, limit=3, *attempts):
        g = player.Game(self.sample, limit)
        for word, guess in attempts:
            g.attempt(word, guess)
        return g

    def test_referee_reproduces_the_sample(self):
        for p in self.sample["plays"]:
            g = self.game(player.PERSONAS[p["persona"]][2], *((a["word"], a["guess"]) for a in p["attempts"]))
            self.assertEqual(g.result(p["persona"]), p)
            self.assertTrue(g.over)

    def test_miss_limit_and_reset(self):
        g = self.game(3, ("2D", ""), ("5D", ""), ("3A", "ALBUM"), ("4D", ""), ("6D", ""))
        self.assertFalse(g.gave_up)
        g.attempt("8A", "")
        self.assertTrue(g.gave_up)
        self.assertRaises(ValueError, g.attempt, "1D", "TRAILER")

    def test_retry_only_after_a_new_letter(self):
        g = self.game(6, ("1D", "TRACTOR"))
        self.assertNotIn("1D", g.open_words())
        self.assertRaises(ValueError, g.attempt, "1D", "TRAILER")
        g.attempt("3A", "ALBUM")  # crosses 1D at its third letter
        self.assertIn("1D", g.open_words())
        self.assertEqual(g.pattern("1D"), "__A____")
        self.assertFalse(g.can_write("1D", "TRACTOR"))  # same wrong guess
        self.assertFalse(g.can_write("1D", "TROLLEY"))  # clashes with the A
        self.assertFalse(g.can_write("1D", "TRAIN"))    # wrong length
        g.attempt("1D", "TRAILER")
        self.assertRaises(ValueError, g.attempt, "1D", "TRAILER")  # solved words are locked

    def run_with(self, reply, quiet="Nothing happened."):
        """Play the sample with a fake AI; return (plays, every prompt it was sent)."""
        prompts = []

        def fake(prompt, system, model, schema=None, label="", effort=None):
            prompts.append((label, prompt + system))
            return {"tries": reply(prompt)} if schema else "I remember nothing much."
        story = {"title": "Quiet day", "text": quiet, "topic": "sports"}
        private = {"title": "Dull affair", "text": "ZEBRAFACT", "topic": "current_affairs"}
        with mock.patch.object(llm, "ask", fake):
            return player.play_all(self.sample, [story, private]), prompts

    def test_answers_never_reach_the_player(self):
        plays, prompts = self.run_with(lambda p: [{"word": "1D", "guess": "LONGNONSENSE"}, {"word": "99X", "guess": "A"}])
        self.assertEqual(check_puzzle.check({**self.sample, "plays": plays}), [])
        self.assertEqual([(p["words_solved"], len(p["attempts"]), p["gave_up"]) for p in plays], [(0, 3, True), (0, 4, True), (0, 6, True)])
        for label, text in prompts:
            for answer in self.answers.values():
                self.assertNotIn(answer, text.upper(), label)

    def test_second_look_uses_new_letters(self):
        # First look: 3A is right, which gives 1D a letter, so the pass on 1D is not counted yet.
        looks = [[{"word": "3A", "guess": "ALBUM"}, {"word": "1D", "guess": ""}], [{"word": "1D", "guess": "TRAILER"}]]
        plays, _ = self.run_with(lambda p: looks["__A____" in p], "Trailer for an album.")  # the sports fan read both words
        self.assertEqual(plays[0]["attempts"][0], {"word": "3A", "guess": "ALBUM"})
        self.assertNotIn({"word": "1D", "guess": ""}, plays[0]["attempts"])
        self.assertEqual(check_puzzle.check({**self.sample, "plays": plays}), [])

    def test_known_words_are_tried_before_unknown_ones(self):
        # The sports fan stops after 3 misses. It met only ALBUM today, and the AI lists three unmet words first.
        unknown = ["1D", "2D", "5D"]
        tries = [{"word": i, "guess": self.answers[i]} for i in unknown + ["3A"]]
        plays, _ = self.run_with(lambda p: tries, "An album.")
        self.assertEqual(plays[0]["attempts"][0], {"word": "3A", "guess": "ALBUM"})
        self.assertGreaterEqual(plays[0]["words_solved"], 1)
        self.assertEqual(check_puzzle.check({**self.sample, "plays": plays}), [])

    def test_unmet_words_need_letters(self):
        self.assertTrue(player.comes_to_mind("TRAILER", "_______", {"TRAILER"}))
        self.assertFalse(player.comes_to_mind("TRAILER", "__A____", set()))
        self.assertTrue(player.comes_to_mind("TRAILER", "T_A____", set()))

    def test_only_the_right_reader_sees_full_stories(self):
        _, prompts = self.run_with(lambda p: [])
        self.assertEqual({label for label, text in prompts if "ZEBRAFACT" in text}, {"read current_affairs_fan"})
        self.assertTrue(all("Dull affair" in text for _, text in prompts))  # everyone sees headlines


class Learning(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))
        self.tags = {w["answer"]: {"where": "headline", "level": "direct", "sections": [w["topic"]]} for w in self.sample["words"]}
        self.brain = learn.observe(learn.new_brain(), self.sample, self.tags)

    def test_table_moves_the_right_way(self):
        new = learn.new_brain()
        group = {"where": "headline", "topic": "current_affairs"}
        self.assertEqual(learn.chance(new, "sports_fan", **group), 0.5)
        self.assertLess(learn.chance(self.brain, "sports_fan", **group), 0.5)           # missed both
        self.assertGreater(learn.chance(self.brain, "current_affairs_fan", **group), 0.6)  # solved both
        again = learn.observe(self.brain, self.sample, self.tags)
        self.assertLess(learn.chance(again, "sports_fan", **group), learn.chance(self.brain, "sports_fan", **group))

    def test_untried_words_are_unknown_not_missed(self):
        short = json.loads(json.dumps(self.sample))
        short["plays"][0]["attempts"] = [{"word": i, "guess": ""} for i in ("2D", "5D", "1D")]
        after = learn.observe(learn.new_brain(), short, self.tags)
        self.assertEqual(sum(r["person"] == "sports_fan" for r in after["results"]), 3)
        self.assertIsNone(next(w for w in after["words"] if w["answer"] == "ALBUM")["solved"]["sports_fan"])

    def test_replay_counts_the_letters_already_filled_in(self):
        sports = [(i, n, ok) for who, i, n, ok in learn.tries(self.sample) if who == "sports_fan"]
        self.assertEqual(sports, [("2D", 0, True), ("5D", 0, True), ("1D", 0, True), ("3A", 2, True), ("7A", 2, True),
                                  ("8A", 0, False), ("4D", 1, False), ("6D", 1, False)])
        # missed cold, then solved once a crossing word helped: both tries teach something, the last one is the outcome
        self.sample["plays"] = [{"persona": "sports_fan", "attempts": [
            {"word": "3A", "guess": ""}, {"word": "1D", "guess": "TRAILER"}, {"word": "3A", "guess": "ALBUM"}]}]
        after = learn.observe(learn.new_brain(), self.sample, self.tags)
        self.assertEqual([(r["share"], r["solved"]) for r in after["results"]], [(0, False), (0, True), (0.2, True)])
        album = next(w for w in after["words"] if w["answer"] == "ALBUM")
        self.assertEqual((album["solved"]["sports_fan"], album["letters"]["sports_fan"]), (True, 1))

    def test_learns_how_many_letters_help(self):
        rows = [{"person": "sports_fan", "where": "body", "sections": ["sports"], "level": "direct", "share": n / 20, "solved": n >= 8}
                for n in range(20)]
        self.assertEqual(learn.best_cut(rows), 0.4)
        self.assertEqual(learn.best_cut([]), learn.CUTS[0])
        brain = {**learn.new_brain(), "results": rows, "cut": 0.4}
        few, enough = learn.beliefs(brain, [(("sports",), "body", "direct")])["sports_fan", ("sports",), "body", "direct"]
        self.assertLess(few, 0.2)
        self.assertGreater(enough, 0.8)

    def test_word_in_two_sections_is_as_easy_as_in_the_better_one(self):
        rows = [{"person": "sports_fan", "where": "body", "sections": [t], "level": "direct", "share": 0, "solved": t == "sports"}
                for t in ("sports", "entertainment") for _ in range(9)]
        both, sports, films = ("sports", "entertainment"), ("sports",), ("entertainment",)
        got = learn.beliefs({**learn.new_brain(), "results": rows}, [(s, "body", "direct") for s in (both, sports, films)])
        chance = {s: got["sports_fan", s, "body", "direct"][0] for s in (both, sports, films)}
        self.assertEqual(chance[both], chance[sports])
        self.assertGreater(chance[both], chance[films] + 0.5)

    def test_imagined_plays(self):
        luck = [[random.Random(8 * n + k).random() for k in range(8)] for n in range(4000)]
        apart = [0b11 << 2 * k for k in range(8)]  # no shared squares
        same = lambda *chances: [(c, c) for c in chances]
        self.assertEqual(learn.on_target(same(*[1] * 6 + [0] * 2), apart, 0.5, luck), 1)
        self.assertEqual(learn.on_target(same(*[1] * 8), apart, 0.5, luck), 0)
        self.assertAlmostEqual(learn.on_target(same(*[0.5] * 8), apart, 0.5, luck), (56 + 28) / 256, delta=0.03)
        chain = [(0, 1)] * 7 + [(1, 1)]  # each word opens the next one: all 8 or nothing
        self.assertEqual(learn.on_target(chain, [0b11 << k for k in range(8)], 0.5, luck), 0)
        self.assertEqual(learn.on_target(chain[2:], [0b11 << k for k in range(6)], 0.5, luck), 1)

    def test_rules_need_real_evidence(self):
        said = {"why": "w", "rules": [{"rule": "good", "evidence": ["2026-12-30 album (solved by two)", "NOTUSED"]}, {"rule": "made up", "evidence": ["NOTUSED"]}]}
        with mock.patch.object(llm, "ask", return_value=said):
            after, why = learn.learn(learn.new_brain(), self.sample, self.tags)
        self.assertEqual(after["rules"], [{"rule": "good", "evidence": ["ALBUM"]}])
        entry = learn.log_entry(1, self.sample, self.tags, learn.new_brain(), after, why)
        for part in ("Round 1", "| sports fan | 5 of 8 | yes |", "- good (evidence: ALBUM)", "Why it changed its rules:** w", "50% ->", "Before this round it expected 50%", "1 now, 0 of them word for word", "of the word is already filled in"):
            self.assertIn(part, entry)
        for word in ("Added", "Dropped"):
            self.assertNotIn(word, entry)

    def test_trained_creator_avoids_puzzles_that_are_too_easy(self):
        """Everyone solves headline words and nobody solves body words: it should learn to mix 5 or 6 with the rest."""
        found = [{"answer": w, "clues": {"direct": "-"}, "kind": "other", "topic": creator.TOPICS[n % 3], "sections": [creator.TOPICS[n % 3]], "where": ("headline", "body")[n % 2],
                  "source": {"title": "t", "url": f"u{n}", "published_date": "2026-12-08"}} for n, w in enumerate(Grid.WORDS[:60])]
        rows = [{"person": p, "sections": [t], "where": w, "level": "direct", "share": 0, "solved": w == "headline"}
                for p in learn.PEOPLE for t in creator.TOPICS for w in ("headline", "body") for _ in range(20)]
        _, tags = creator.make_puzzle("t", "2026-12-08", found, random.Random(1), {**learn.new_brain(), "results": rows}, count=150)
        self.assertIn(sum(t["where"] == "headline" for t in tags.values()), (5, 6))


class Training(unittest.TestCase):
    def test_resumes_after_a_crash_without_repeating_anything(self):
        sample = json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))
        tags = {w["answer"]: {"where": "body", "level": "direct", "sections": [w["topic"]]} for w in sample["words"]}
        calls, crash = [], [True]

        def fake(name, result):
            def call(*args, **kw):
                calls.append(name)
                if name == "play" and calls.count("play") == 3 and crash.pop():
                    raise llm.LimitReached("used up")
                return result
            return call

        rules_seen = []

        def candidates(stories, rules):
            calls.append("write")
            rules_seen.append(list(rules))
            return []

        def rewrite(brain):
            calls.append("learn")
            return [{"rule": f"rule after {len(brain['words'])} words", "evidence": ["ALBUM"]}], "because"

        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(run, "stories_for", return_value=[]), mock.patch("builtins.print"), \
                mock.patch.object(creator, "candidates", candidates), mock.patch.object(learn, "rewrite_rules", rewrite), \
                mock.patch.object(creator, "make_puzzle", fake("choose", ({**sample, "plays": []}, tags))), \
                mock.patch.object(player, "play_all", fake("play", sample["plays"])):
            self.assertRaises(llm.LimitReached, run.train, Path(d))
            self.assertEqual(calls, ["write", "choose", "play", "learn"] * 2 + ["write", "choose", "play"])
            calls.clear()
            crash.append(False)
            brain = run.train(Path(d))
            self.assertEqual(calls, ["play", "learn"] + ["write", "choose", "play", "learn"] * 2)  # only what was left
            calls.clear()
            self.assertEqual(run.train(Path(d)), brain)  # a finished run is simply read back
            self.assertEqual(calls, [])
            log = (Path(d) / "improvement_log.md").read_text("utf-8")
        self.assertEqual([log.count(f"## Round {n}:") for n in range(1, 7)], [1, 1, 1, 1, 1, 0])
        self.assertEqual(log.count("| 5 | 6 | 5 | 3 of 3 |"), 5)  # the score table at the top
        self.assertEqual(rules_seen, [[], ["rule after 8 words"], ["rule after 16 words"], ["rule after 24 words"], ["rule after 32 words"]])
        self.assertEqual(len(brain["words"]), 40)


class Evaluation(unittest.TestCase):
    def rows(self, untrained, trained):
        return [{"creator": c, "day": d, "puzzle": n, "scores": got}
                for d in run.TEST_DAYS for n in (1, 2) for c, got in (("untrained", untrained), ("trained", trained))]

    def test_luck(self):
        self.assertEqual(run.luck(self.rows([8] * 6, [5] * 6)), 1 / 256)  # only the true labels do this well
        self.assertEqual(run.luck(self.rows([5] * 6, [5] * 6)), 1)       # no gain at all
        mixed = self.rows([8] * 6, [5] * 6)
        for r in mixed[:4]:  # on the first day the untrained creator did better
            r["scores"] = [5] * 6 if r["creator"] == "untrained" else [8] * 6
        self.assertEqual(run.luck(mixed), 9 / 256)  # 7 or 8 good days out of 8, if each were a coin toss

    def test_report_counts(self):
        text = run.report(self.rows([4, 8, 5, 4, 8, 6], [5, 6, 7, 5, 6, 6]))
        for part in ("| **33%** | **83%** |", "| 1.00 | 0.17 |", "| 5.8 | 5.8 |", "sports fan | 0% | 100% |",
                     "current affairs fan | 100% | 50% |", "16 puzzles each", "the lowest possible figure is 0.4%"):
            self.assertIn(part, text)

    def test_same_days_for_both_and_the_brain_is_left_alone(self):
        sample = json.loads((HERE / "sample_puzzle.json").read_text("utf-8"))
        trained = {**learn.new_brain(), "rules": [{"rule": "a lesson", "evidence": ["ALBUM"]}]}
        rules_seen, brains_seen = [], []

        def make(puzzle_id, day, words, rng, brain, explore):
            brains_seen.append((day, bool(brain["rules"]), explore))
            return {**sample, "plays": []}, {}

        with tempfile.TemporaryDirectory() as d, mock.patch.object(run, "stories_for", return_value=[]), mock.patch("builtins.print"), \
                mock.patch.object(creator, "candidates", lambda s, rules: rules_seen.append(tuple(rules)) or ["word"]), \
                mock.patch.object(creator, "make_puzzle", make), mock.patch.object(player, "play_all", return_value=sample["plays"]):
            self.assertRaises(SystemExit, run.evaluate, Path(d))  # not trained yet
            brain = Path(d) / "train" / "round-5" / "brain.json"
            run.step(brain, lambda: [trained, "why"])
            before = brain.read_bytes()
            rows = run.evaluate(Path(d))
            self.assertEqual((len(rows), len(brains_seen), before), (32, 32, brain.read_bytes()))
            self.assertEqual(run.evaluate(Path(d)), rows)  # reads the saved results back
            self.assertEqual(len(brains_seen), 32)
        self.assertEqual(sorted(rules_seen), [()] * 8 + [("a lesson",)] * 8)
        self.assertEqual({b: sum(x == b for x in brains_seen) for b in brains_seen},
                         {(day, t, False): 2 for day in run.TEST_DAYS for t in (True, False)})
        self.assertFalse(set(run.TEST_DAYS) & set(run.TRAIN_DAYS))

    def test_days_are_unused(self):
        used = {p.name[:10] for old in ("runs-v2", "runs-v3", "runs-v4") for p in (HERE / old / "evaluate").iterdir()} | set(run.TRAIN_DAYS)
        practice = {"2026-12-08", "2026-12-10"}
        self.assertFalse(set(run.TEST_DAYS) & (used | practice | set(run.FINAL_DAYS) | {"2026-12-05"}))


class Final(unittest.TestCase):
    def test_finals(self):
        """Unfinished days wait, answers never repeat, a finished puzzle is never made again."""
        sample, offered = json.loads((HERE / "sample_puzzle.json").read_text("utf-8")), []
        days = ("2026-12-30", "2999-01-01", "2026-12-31")
        found = [{"answer": a} for a in ("ALBUM", "FRESH")]  # ALBUM is in the first puzzle

        def make(puzzle_id, day, words, rng, brain, explore):
            offered.append((puzzle_id, [w["answer"] for w in words], explore))
            return {**sample, "puzzle_id": puzzle_id, "plays": []}, {}

        with tempfile.TemporaryDirectory() as d, mock.patch.object(run, "HERE", Path(d)), mock.patch("builtins.print"), \
                mock.patch.object(run, "FINAL_DAYS", days), mock.patch.object(run, "stories_for", return_value=[]), \
                mock.patch.object(creator, "candidates", return_value=found), mock.patch.object(creator, "make_puzzle", make), \
                mock.patch.object(player, "play_all", return_value=sample["plays"]) as play:
            run.step(Path(d) / "runs" / "train" / "round-5" / "brain.json", lambda: [learn.new_brain(), "why"])
            run.final(Path(d) / "runs")
            run.final(Path(d) / "runs")
            made = sorted(p.name for p in (Path(d) / "final").glob("*.json"))
            self.assertEqual(check_puzzle.check(json.loads((Path(d) / "final" / "final-1.json").read_text("utf-8"))), [])
        self.assertEqual(made, ["final-1.json", "final-3.json"])
        self.assertEqual(offered, [("final-1", ["ALBUM", "FRESH"], False), ("final-3", ["FRESH"], False)])
        self.assertEqual(play.call_count, 2)

    def test_only_the_last_day_may_have_thin_news(self):
        with mock.patch.object(news, "news_for", return_value=[]), mock.patch("builtins.print") as said:
            self.assertEqual(run.stories_for(run.FINAL_DAYS[-1]), [])
            self.assertIn("Warning", said.call_args.args[0])
            self.assertRaises(SystemExit, run.stories_for, run.FINAL_DAYS[0])

    def test_final_days_are_unseen(self):
        self.assertFalse(set(run.FINAL_DAYS) & {*run.TRAIN_DAYS, *run.TEST_DAYS})


if __name__ == "__main__":
    unittest.main()

"""Run: python -m unittest   (no AI calls, no internet)"""
import json, random, re, subprocess, tempfile, unittest
from pathlib import Path
from unittest import mock

import check_puzzle, creator, grid, llm, news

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
        return {"story": story, "answer": answer, "direct": clue, "medium": clue, "oblique": clue}

    def tidy(self, *words):
        return creator.tidy(words, self.STORIES, "Actor wins award")

    def test_bad_clues_are_rejected(self):
        for clue, answer in [("", "ACTOR"), ("Person acting on stage", "ACTOR"), ("An actor by trade", "ACTOR"),
                             ("Will sing errors away", "SINGER"), ("Indian side", "INDIA"), ("Championship winner", "CHAMPION")]:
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

    def test_bad_words_are_rejected(self):
        self.assertEqual(self.tidy(self.word("DELHI"), self.word("MUMB"), self.word("AB"), self.word("MUMBAI FANS"),
                                   self.word(story=2), self.word(story=0), self.word("ACTOR", "An acting job")), {})

    def test_only_explicitly_approved_clues_survive(self):
        verdict = {"answer": "MUMBAI", "direct": "ok", "medium": "not in story", "oblique": "OK"}
        self.assertEqual(list(creator.keep_approved(self.tidy(self.word()), [verdict])[0]["clues"]), ["direct", "oblique"])
        self.assertEqual(creator.keep_approved(self.tidy(self.word()), []), [])


if __name__ == "__main__":
    unittest.main()

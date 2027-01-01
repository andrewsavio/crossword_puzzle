"""Run: python -m unittest   (no AI calls, no internet)"""
import json, subprocess, tempfile, unittest
from pathlib import Path
from unittest import mock

import check_puzzle, llm, news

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


if __name__ == "__main__":
    unittest.main()

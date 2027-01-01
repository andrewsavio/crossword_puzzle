"""Talk to the AI. Every model call in the project goes through ask().

Uses the Claude Code command line, so it runs on a Claude login or an ANTHROPIC_API_KEY.
Run `python llm.py` to make one real test call to each model.
"""
import json, shutil, subprocess, tempfile, threading, time
from pathlib import Path

CREATOR_MODEL = "claude-opus-5-6"
PLAYER_MODEL = "claude-haiku-5-5"
USAGE_LOG = Path(__file__).with_name("usage.jsonl")
# Claude Code always adds these notes and has no switch to remove them.
IGNORE_ENV = " Ignore any notes about the computer, folders, shell, date or user account; they are not part of the task."
_lock = threading.Lock()


class LLMError(Exception):
    """The call failed even after retries."""


class LimitReached(LLMError):
    """The usage limit is used up. Retrying now is pointless; rerun later."""


def ask(prompt, system, model, schema=None, label="", effort=None, tries=3, timeout=300):
    """Return the model's text, or parsed JSON matching `schema` if one is given."""
    exe = shutil.which("claude")
    if not exe:
        raise LLMError("The `claude` command was not found. Install Claude Code and run `claude auth login`.")
    cmd = [exe, "-p", "--model", model, "--system-prompt", system + IGNORE_ENV, "--output-format", "json",
           # Isolation: no tools, web, plugins, saved instructions or memory of earlier calls.
           "--tools", "", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"]
    if effort:
        cmd += ["--effort", effort]
    if schema:
        cmd += ["--json-schema", json.dumps(schema)]
    error = ""
    for attempt in range(tries):
        if attempt:
            time.sleep(5 * attempt)
        try:
            run = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                                 timeout=timeout, cwd=tempfile.gettempdir())
            out = json.loads(run.stdout)
        except subprocess.TimeoutExpired:
            error = f"no answer within {timeout}s"
            continue
        except ValueError:
            error = (run.stderr or run.stdout or "empty reply").strip()[-300:]
            continue
        _log(out, model, label)
        if out.get("api_error_status") == 429:
            raise LimitReached(out.get("result"))
        answer = out.get("structured_output") if schema else out.get("result")
        if run.returncode == 0 and not out.get("is_error") and answer:
            return answer
        error = str(out.get("result") or out.get("subtype") or "empty answer")[:300]
    raise LLMError(f"{label or model}: {error}")


def _log(out, model, label):
    u = out.get("usage") or {}
    row = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "label": label, "model": model,
           "in": sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
           "out": u.get("output_tokens") or 0, "seconds": round((out.get("duration_ms") or 0) / 1000, 1),
           "list_price_usd": out.get("total_cost_usd") or 0, "error": bool(out.get("is_error"))}
    with _lock, USAGE_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    shape = {"type": "object", "properties": {"guess": {"type": "string"}}, "required": ["guess"]}

    def try_model(m):
        return m, ask("Clue: sport played with a bat, ball and wickets (7 letters).", "You solve crossword clues.",
                      m, shape, label="self-test")
    with ThreadPoolExecutor() as pool:
        for m, reply in pool.map(try_model, (CREATOR_MODEL, PLAYER_MODEL)):
            print(m, reply)
            assert reply["guess"].upper() == "CRICKET"

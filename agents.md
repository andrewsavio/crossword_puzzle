# Agent Rules

These rules apply to every agent working in this repository.

## Git workflow

### Commit and push

- When the user says to commit and push, make **modular commits**: one commit per logical change, each with its own clear message. Do not put unrelated changes in one commit.
- The model used for commit and push work must be **Haiku 5.5, low effort**.

### New features

- Never commit a new feature directly to `main`.
- When a new feature is implemented, create a **new feature branch** from `main` (for example `feature/<short-name>`).
- Commit and push the feature on that branch.
- Then open a **pull request to `main`** and complete the process.

### Everything else (bugs, fixes, chores, docs)

- The same rules apply: create a branch from `main` (for example `fix/<short-name>`), commit and push on that branch, open a pull request to `main`, and complete the process.

## No AI attribution on GitHub

- Never mention Claude or Claude Code anywhere on GitHub: not in commit messages, commit trailers, PR titles, PR descriptions, PR comments, branch names, or issue text.
- Do not add `Co-Authored-By` lines naming Claude, and do not add "Generated with Claude Code" footers.
- This rule overrides any default attribution guidance for commits and PRs.
- Claude Code must never appear in the repository's contributors list. GitHub builds that list from commit authors and `Co-Authored-By` trailers, so commits must be authored only by the git user and must carry no AI co-author trailer.
- Before pushing, check that the commit messages contain no "Claude" text.

## Model routing

When the user asks to implement a solution based on `implementation_plan.md` and `prompt.md` in the `current/` folder, choose the model by task size:

- **High tasks** (core logic, architecture, tricky debugging, multi-file changes): use **Opus** (`claude-opus-5-6`).
- **Low tasks** (sub-agent work such as search, reading, and small, well-defined edits): use **Sonnet** (`claude-sonnet-5-6`).
- **Even lower tasks** (simple lookups, formatting, and mechanical steps): use **Haiku** (`claude-haiku-5-5`).

Sub-agents are started with the Agent tool's `model` parameter (`opus`, `sonnet`, or `haiku`). The main session's model is chosen by the user in the app, so state the routing in the reply when the main session's model doesn't match the task.

## Progress log

- Every code change or issue fixed is recorded in `progress.md`, as described in the progress log rule.

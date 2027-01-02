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

## Progress log

- Every code change or issue fixed is recorded in `progress.md`, as described in the progress log rule.

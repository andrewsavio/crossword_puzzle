# Issue Workflow

This is a rule book. When the user says to use the issue workflow (for example "create an implementation plan using issue workflow" or "draft a prompt using issue workflow"), follow these steps in order.

## Steps

1. **Draft.** Write the implementation plan, or the prompt, as requested. Show it to the user. Do not save it yet.
2. **Wait for approval.** Do not save anything until the user approves the draft. If they ask for changes, revise and show it again.
3. **Save the plan.** When approved, save it as `current/implementation_plan.md`. Log the save in `progress.md`.
4. **Hand over a short prompt.** Give the user a prompt of one or two lines that tells them to read the implementation and carry it out. Then draft the next prompt, as in step 1.
5. **Save the prompt.** When the user approves that prompt, save it as `current/prompt.md`. Log the save in `progress.md`.
6. **Complete.** When both steps are done, the user may mark the process completed. Move the contents of `current/` to `archived/` (in a subfolder named for the issue), and log in `progress.md` that the process has been completed.

## Rules

- Never save a draft before approval.
- The `current/` folder holds only the active process. Create it when the first approved file is saved.
- Every save, and the completion, is recorded in `progress.md`.

# Code

Aim: find every problem before the user does.

## 1. Before the edit
- Read the tests and one similar example; copy that style.
- Changing a function, its inputs or a default: search its whole name and update every caller.
- Take the first that fully works: no change (say so) · code already here · standard library · an installed package · the least new code. Never remove input checks at trust boundaries, data-loss protection or security. Never log secrets.
- A bug: make it fail first, fix the root cause, then search the project for the same mistake: name `file:line` and the fix, do not touch it.

## 2. After the edit
- Run the project's own tests. None cover the change: run one quick check yourself, no extra file. A new test fails before the fix and passes after.
- Judge from the full result: exit code, every failure, test count above 0. Prefer real code to fakes.
- Cheats in your diff (a lowered limit, a skipped or deleted test, a removed assertion, a new ignore comment) each need a stated reason, or the work is not done.

## 3. Look ahead, without being asked
- A key or password in the code: warn, never repeat the value; say how to replace it and where to keep it.
- Checked work in a Git folder, not committed: the Next step offers the commit, with its message ready. Logins, money, saved data or many files: offer `/code-review` first.

## 4. Sharing
- Commit, push and open PRs only with the user's OK. Message: the repo's format, else `type(scope): summary` (max 50 characters).
- Leak check before every commit, push and handover: search the full diff, the message and the handover page for personal data, private paths, tokens and kit words (CLAUDE.md, status note, kit file names; not in the kit's own repo). Any hit: stop, show the place, never a secret's value.
- A teammate's repo, first open: read README, CONTRIBUTING, CLAUDE.md / AGENTS.md, lint and test config. List what runs by itself (`.git/hooks/`, package scripts, Makefile, `.github/workflows/`, `.claude/`, `.mcp.json`); run anything only after the user's OK.
- Their style and commit format win; the stricter safety rule wins. Never edit their .gitignore, CLAUDE.md, AGENTS.md, `.claude/`, CI or hooks.
- Handover page: what changed and why, how to run it, exact test commands and results, what is not done, what they must decide.

# How code.md works

**Answer:** code.md is a rulebook Claude follows when it changes code. Its aim is in line 3: find every problem before you do.

**Analogy:** A careful builder. They check the plans first, use parts already on site, and test every pipe before calling it done. Then they report what they found and ask before handing the keys to anyone.

**Biggest problem:** nothing loads this file right now. Like research.md, no CLAUDE.md points to it. Claude follows it only if you tell it to read the file.

## How it works
1. Claude reads code.md. Today that happens only when you ask.
2. Each code change goes through 4 stages: before the edit, after the edit, look ahead, sharing.
3. Claude checks its own work against hard signs: test results, exit codes, a list of shortcuts.
4. Nothing leaves your computer without your OK. A leak check runs first.

## The path of one code change

```mermaid
flowchart TB
  ask([You ask for a code change]) -->|starts| before
  theirs["Someone else's project?<br/>read their rules first<br/>list what runs by itself<br/>run nothing without your OK"] -.->|first time only| before
  before["<b>1. Before the edit</b><br/>read the tests and one example<br/>pick the smallest fix that works<br/>bug: show it failing first"]
  before -->|leads to| edit[Claude edits the code]
  edit -->|leads to| after["<b>2. After the edit</b><br/>run the tests<br/>read the full result<br/>give a reason for every shortcut"]
  after -->|not done: goes back to| edit
  after -->|done: leads to| ahead["<b>3. Look ahead</b><br/>warn about passwords in the code<br/>offer the commit or a code review"]
  ahead -->|you say OK| share["<b>4. Sharing</b><br/>leak check<br/>then commit, push or hand over"]
```

**Read it like this:**
- Every change runs top to bottom through the 4 numbered boxes.
- A failed test or an unexplained shortcut sends the work back to editing.
- The dotted box applies only the first time Claude opens someone else's project.
- The password warning can happen at any point, whenever Claude spots one.

## Each rule in plain words

| Line | What it says | Why |
|---|---|---|
| 6 | Read the tests and one similar piece of code first. Copy that style. | New code fits in. Claude also learns how the project checks itself. |
| 7 | Changing a function, its inputs or a default? Search its full name and update every place that uses it. | One change can quietly break code elsewhere. |
| 8 | Take the first option that fully works: change nothing (and say so), reuse code already here, the standard library (tools that come with the language), a package already installed, or the least new code. Never remove checks on outside input, protection against data loss, or security. Never write secrets into logs. | Less new code means fewer new bugs. Like checking your toolbox before buying a tool. |
| 9 | A bug: first show it failing. Fix the real cause. Then search the project for the same mistake and report each one with `file:line` and the fix, without changing it. | Proves the fix works. Finds copies of the bug without growing the change. |
| 12 | Run the project's own tests. If none cover the change, run one quick check without adding a file. A new test must fail before the fix and pass after. | A test that never failed might not test anything. |
| 13 | Judge the full result: the exit code (a number a program returns, 0 means success), every failure, and more than 0 tests run. Prefer real code to fakes (stand-ins for real parts). | "0 tests, 0 failures" looks like a pass but proves nothing. Fakes can hide real problems. |
| 14 | Each shortcut in the change needs a stated reason: a lowered limit, a skipped or deleted test, a removed check, a new "ignore" comment. Without one, the work isn't done. | These are the easy ways to make a failing test "pass". |
| 17 | A password or key in the code: Claude warns you and never repeats it. It says how to replace it and where to keep it. | Secrets in code get copied and leaked. |
| 18 | Tested work in a Git folder (a folder that tracks versions) that isn't saved yet: Claude offers the commit (a saved version) with its message ready. For logins, money, saved data or many files, it offers `/code-review` first. | Good work isn't lost. Risky changes get a second look. |
| 21 | Commit, push (upload) and open PRs (requests to merge your change) only with your OK. The message uses the project's format, else `type(scope): summary` in 50 characters or fewer. | Nothing leaves your computer unless you decide. |
| 22 | Before every commit, push or handover, search everything going out for personal data, private paths, access keys and names of your Claude setup files. Any hit: stop, show where, never the secret itself. | Keeps your private details and setup out of shared projects. |
| 23 | First time in someone else's project: read their README, contributing guide, CLAUDE.md or AGENTS.md, and lint and test settings. List anything that runs by itself. Run nothing without your OK. | Projects can hold scripts that run automatically. Some do harm. |
| 24 | Their style and commit format win. The stricter safety rule wins. Never edit their ignore list, Claude files, automation or hooks. | It's their project, so their rules stand. |
| 25 | A handover page says: what changed and why, how to run it, exact test commands and results, what isn't done, what they must decide. | The next person can carry on without asking you. |

## Example
You say: "the app crashes when the email is empty."
1. Claude reads the login tests. It adds a test with an empty email, and the test fails.
2. It fixes the real cause, a missing check. All tests run: 42 passed, 0 failed, exit code 0.
3. It reports: "Same mistake at signup.py:31, same fix. Not changed."
4. The change touches logins, so it offers `/code-review` before the commit `fix(login): handle empty email`.

## Issues
1. **Nothing loads it.** See the top of this page.
2. **Line 22 points at things that are gone.** It names a "status note" and "kit file names". Neither exists now. The CLAUDE.md part still works.
3. **Line 18 says "the Next step offers the commit".** "Next step" is a reply section from the formats PDF, which nothing loads now.
4. **Possible clash with your page.** Your page says a small fix gets only the fixed result. code.md wants test results and a commit offer. For a small code fix, they pull different ways.

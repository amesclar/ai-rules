# First 30 days — adoption punch list

Hand out at the end of the pitch. **One repository per team, chunk A only.** Do not start chunk B until
every row below is green.

Companion pages: [the argument](adoption-pitch.md) · [the scorecard](adoption-scorecard.md)

| # | Step | Pts | Owner | Exit criteria — all must hold |
| :-- | :--- | --: | :--- | :--- |
| 1 | **Settle the trunk** | 1–2 | Repo owner | Default branch and working tree are the same tree; a fresh clone with no arguments gets the maintained code; the decision and its reason are written in `.rules/local`. |
| 2 | **Transport** — copy `scripts/rules.py`, pin a tag, render the five targets | 2 | Onboarding driver | `python scripts/rules.py sync` exits 0; `.rules/upstream.json` names the tag and all five core files with their sha256; five targets committed; a diff of the vendored `rules.py` against the pinned source is empty. |
| 3 | **Wire the check** — `rules check` in CI, exact check name recorded | 3 | Onboarding driver | Green on a pull request into the trunk; the exact check name is written in `.rules/local`; appending a line to a vendored core file turns it red (tried on a scratch branch, then reverted). |
| 4 | **Make the tree green before requiring it** — lint, one real test | 3 | Repo owner + team | Lint exits 0 on the whole tree; at least one test exercises real code and exits 0; a coverage floor is declared only where something measures it. |
| 5 | **File what does not fit, upstream** — a profile, a defect, a friction row | 2 | Whoever hit it | Every finding is an issue or profile pull request on this repository with a reproduction; no local edit under `.rules/core/`; no override added to paper over a missing profile. |
| 6 | **Protect the branch** — by the check names that now exist | 1 | Repo owner (admin) | A pull request with a failing check cannot be merged; a direct push by a non-admin is rejected; required checks are named exactly as they appear in CI. |

**Total: 12–13 points, about a day of work.**

Two rules while you run it:

- The copy never edits a vendored or generated file. A finding goes upstream, and the copy re-pins once
  it is tagged.
- One commit per sync: `rules.json`, `.rules/upstream.json` and every regenerated target together — split
  them and `check` fails on the gap.

## What the ruleset does not cover

- **The physical world.** Flashing, wiring, button timings and analogue measurements are a written bench
  procedure, never a CI gate. A profile has to say so explicitly.
- **Coverage where nothing can measure it.** No instrument, no floor — the honest answer is a paragraph,
  not a number.
- **What to build.** The core is stack-blind policy about how work is done; architecture, naming and
  product decisions stay local.
- **Test quality.** It requires a suite and a floor. It cannot tell you the tests assert anything —
  `rt-data-validation`'s parser matched nothing and passed everything for months.
- **Repository conventions.** Trunk name, project key, tracker and local gates live in `rules.json` and
  `.rules/local`, not upstream.
- **People and process.** Review staffing, exceptions to the two-approval rule on `core/` and
  `manifest.json`, and any claim about hours saved — unmeasured.
- **Making a red repository green.** It will tell you the tree is red on day one; fixing it is rows 1–4.

Source: [`ONBOARDING.md`](../ONBOARDING.md) for the mechanics, with the friction from SCRUM-424
(`tcx-utilities`), SCRUM-442 (`rt-testFW`) and SCRUM-459 (`rt-data-validation`) recorded there.

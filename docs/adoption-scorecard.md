# Repository readiness scorecard

Companion pages: [the argument](adoption-pitch.md) · [the punch list](adoption-punch-list.md)

Use this before promising a team that onboarding is quick. It scores the repository, not the tracker,
because ticket status lags reality: two of the three onboarded epics still read To Do with their work
merged.

## How to run it

30 minutes, two or three people, one of whom can run the code. **Every score needs evidence** — a
command output, a file, or a link. A score without evidence is a zero.

Each of the eight dimensions scores **0, 1 or 2**. Maximum 16.

## The dimensions

| # | Dimension | 0 | 1 | 2 |
| :-- | :--- | :--- | :--- | :--- |
| 1 | **Trunk** — a clone gets the maintained tree | two live trees, or the default branch is the stale one | one tree, but the choice is undocumented or the default disagrees | default branch is the maintained tree, and the decision and its reason are written in `.rules/local` |
| 2 | **Gates on every pull request** | no CI | some checks, not on pull requests or not required | lint, tests and audit run on every pull request and are green |
| 3 | **Tests that assert** | no suite | a suite exists but runs only locally, or has never failed for a real reason | the suite exercises real code and has caught at least one defect |
| 4 | **Coverage with an instrument** | no measurement | a number is produced, nothing enforces it | a floor is declared, enforced, and at or above the upstream floor |
| 5 | **Pins and reproducibility** | dependencies or toolchain unpinned | pinned, but regeneration does not reproduce the committed files | regeneration is byte-identical and a drift test fails on a hand edit |
| 6 | **Rules wired** | no `.rules` | present, but the check is not required, or the profile is hand-written | pinned tag, `rules check` required, upstream profile, no hand-written `.rules/stack.md` |
| 7 | **Terms and docs** | no licence, README or version | some of the three | licence, a README a stranger can follow, VERSION as the single source, and the `03-docs` set |
| 8 | **Upstream loop** | findings worked around locally | filed, but never re-pinned | filed with a reproduction, and re-pinned within a day of the tag |

## What the bands mean

| Score | Reading | What to do |
| --: | :--- | :--- |
| 0–5 | Foundation missing | Do not start with the rules. The first work is rows 1–4 of the punch list, and expect to find debt nobody had looked at. |
| 6–10 | Adoptable now | Start chunk A. Score again after it; the number usually moves two or three points for free. |
| 11–13 | Close the gaps first | The remaining points are the ones that make gates enforceable. Protects the two-week checkpoint. |
| 14–16 | Ready to require | Turn on branch protection and recruit the next repository; this one can be a reference. |

## Anchors, from the real runs

- **Trunk 0** — a repository whose default branch held the superseded generation, four months behind the
  branch every change actually landed on.
- **Trunk 2** — one trunk named in `.rules/local` with its reason, and a clone with no arguments that
  produces the maintained entry point.
- **Gates 0** — no workflow at all, so every "gate" in the documentation was a command someone remembered
  to run.
- **Tests 1** — a parser whose timestamp regex matched no line in any fixture: every check passed, and
  nothing was verified.
- **Tests 2** — a host suite that failed on a real state-machine bug the day it first ran.
- **Coverage 1** — a floor declared for a frontend gate the repository could not have; the number was
  printed, never measured.
- **Pins 1** — a drift test that compared direct pins only, so a hand edit to a transitive pin passed.
- **Rules 1** — `check` warning "hand-written profile" on every run. That warning is the upstream asking
  for a profile, not a local problem to suppress with an override.
- **Upstream 0** — an override added to silence a rule instead of filing why the rule was wrong.

## What this is not

Not a maturity model, not a grade, and not a reason to block a team. It exists to pick the first chunk,
to notice when a repository is being asked for gates it cannot yet satisfy, and to show progress after
chunk A without arguing about it.

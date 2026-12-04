# The case for adopting these rules

Companion pages: [the punch list](adoption-punch-list.md) · [the readiness scorecard](adoption-scorecard.md)

This is the argument we make to a team that has not onboarded yet, with the evidence from the three
repositories that have. Every figure below comes from a ticket or a merged pull request; where something
is not measured, it says so.

## The starting point

Six repositories, six answers to "how should we work".

| Repository | What it actually held |
| :--- | :--- |
| `wind-map` | the 56 statements the rules were extracted from — 43 universal, 6 stack, 7 repository-local |
| `tcx-utilities` | no tests, no CI, no README, no licence, neither branch protected |
| `rt-testFW` | a 434-line sketch, 11.4 MB of checked-in images, documentation that contradicted the tree |
| `rt-data-validation` | the same tool twice on two branches, the default branch four months behind |
| `rt-nano` | the earlier sketch identity; no pull requests, none of this reached it |
| `ai-rules` | the upstream, which did not exist until `wind-map` published it |

None of those states was hidden. Nobody had looked.

## What the ruleset is

- **One upstream**, this repository, which changes only by pull request and tag.
- **`core/`** — five stack-blind policy files. Every rule carries a stable `<!-- rule: id -->`.
- **`profiles/`** — six stack profiles holding the commands the policy leaves to "your gates":
  `python-fastapi`, `node-react`, `python-react`, `generic`, `python-cli`, `arduino-uno`.
- **`manifest.json`** — the version, the profile list, the overridable rules, and every parameter with
  its floor. A copy may raise a gate, never lower it.
- **A generator** — stdlib-only, so no install and no dependency: `sync` vendors the layers, `render`
  writes the targets, `check` proves the tree still matches.
- **Five generated targets** from one source: `AGENTS.md`, `GEMINI.md`, the Antigravity instructions,
  the Kiro steering file, `.freebuff/rules.md`.

The enforcement is deliberately small: `check` fails on a hand edit to a generated or vendored file, and
a copy makes that check required in its own branch protection. Nothing is pushed into anyone's
repository from outside.

## What three runs cost

| Run | Repository | Points | Tickets |
| :--- | :--- | ---: | ---: |
| SCRUM-424 | `tcx-utilities` (Python CLI) | 34 | 15 |
| SCRUM-442 | `rt-testFW` (Arduino sketch + KiCad board) | 38 | 16 |
| SCRUM-459 | `rt-data-validation` (Python, runtime pins, two branches) | 44 | 19 |

Each was bucketed into chunks of 3–6 points, because a chunk has to land in a sitting and still be a
coherent unit. Roughly five points per repository are transport. The rest is tests, documentation, pins,
trunk and licence — debt the repository owed before the rules arrived.

The mechanical part is cheap. Once the upstream is tagged, a sync is one commit:

```text
9 files changed, 272 insertions(+), 145 deletions(-)
```

Three shapes, one transport. That is the argument for a shared upstream rather than a template each
team forks.

## What the gates caught

This is the only return-on-investment claim worth making: defects found, not documents written.

- `rt-testFW`'s first host suite found a real defect — `SequenceComplete` reported the next iteration
  instead of the one that had just finished. 296 checks, 100% of 115 lines, on a sketch that had no
  tests the day before.
- `rt-data-validation`'s parser demanded a fractional timestamp no log line carries, so every check
  passed vacuously — for months, before anything looked.
- `tcx-utilities` was told about a frontend coverage gate it could not possibly have. That defect went
  upstream as [ai-rules#1](https://github.com/amesclar/ai-rules/issues/1) rather than becoming a local
  override.
- The gate also proves the tree is red: `rt-data-validation`'s `develop` carried 20 ruff findings and 6
  failing tests when the first required check arrived.

## Lessons worth copying

1. **Pin by tag, never by branch.** The tag is the contract; a copy reads exactly what was released.
2. **File friction upstream, never patch the vendored copy.** A local workaround is paid for by the next
   team. Two profiles and two filed defects came out of three runs.
3. **One commit per sync.** `rules.json`, `.rules/upstream.json` and every regenerated target together,
   or `check` fails on the gap between them.
4. **Keep the rules honest.** No instrument, no gate. `arduino-uno` names a written bench procedure for
   flashing, wiring and analogue measurements instead of pretending CI can do it.
5. **Prove the enforcement before claiming it.** A pull request that must fail, then branch protection.
6. **Record every decision in `.rules/local`.** That is what lets the next person — or the next agent —
   continue without re-deciding.

## What bit us

- **A tag that lags `main`.** `v0.2.0` sat three commits behind, so copies pinned to it read onboarding
  text we had already fixed. `release.yml` now cuts the tag on the merge that bumps the manifest.
- **A release job that dies quietly.** The first `v0.2.1` run failed on a missing committer identity and
  was found by a person, not a check. It is now a tag smoke test that builds a scratch consumer from the
  tag within minutes of it existing.
- **Drift is silent, not red.** `tcx-utilities` stayed on `v0.1.0` until someone noticed. It needed a
  weekly watcher that opens an issue, not a failing build nobody reads.
- **Gates landing on a red tree.** With 20 findings and 6 failures, nothing could be required of anyone
  until the tree was made green.
- **The last mile gets dropped.** The `rt-testFW` re-pin is still open, and two of the three epics still
  sit in To Do while their children close.
- **`strict` protection with several agents** costs a rebase per merge and buys nothing when the check
  only reads file lists.

## What we have not proven

- That a team adopts this without one person driving each chunk. Every run so far had an owner.
- That it is cheaper than the debt it forces you to pay. It front-loads work people defer indefinitely.
- That a profile written from one repository generalises — `python-cli` needed a second consumer before
  it was right.
- That embedded repositories get more than a compile gate and an honest paragraph.
- That it survives a repository nobody is paying attention to.
- Any figure for hours saved. We have defect counts, not time.

## The ask

One repository per team, and only the first chunk: trunk, toolchain, tag, five targets. One owner, one
sitting, a two-week checkpoint before any gate is required of that team. The [punch list](adoption-punch-list.md)
is the handout; the [scorecard](adoption-scorecard.md) is how we decide whether a repository is ready.

Success at two weeks: `check` green in CI, one test that has already caught something, and no
hand-written profile left.

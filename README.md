# ai-rules

The shared repository rules for our AI coding agents, in one place and copied into each repository that
wants them.

Three quarters of a project's agent rules are the same everywhere: a ticket precedes the change, tests
ship with it, the gates run and must pass, documentation moves with the code, a release is tagged and
recorded, findings are fixed rather than suppressed. Those statements do not depend on the language. The
other quarter does: which command runs, which coverage file, whether there is an image to scan.

So the rules are split in two, and this repository holds the first part:

| Layer | Lives | Holds | Changed by |
| :--- | :--- | :--- | :--- |
| **core** | `core/NN-<topic>.md` | the stack-blind policy, with `{placeholders}` for every repository-specific value | this repository, two approvals from different groups |
| **profiles** | `profiles/<stack>.md` | the commands that satisfy the gates for one stack | this repository, one approval |
| **group** | the copy's `.rules/group/*.md` | rules one development group adds | that group |
| **local** | the copy's `.rules/local/*.md` | rules only that repository needs | that repository |

A repository **copies** this repository at a tag, **pins** that tag in `rules.json`, **extends** it with
its own group and local layers, and **overrides** a rule only where this repository says it may.

## What is here

```text
ai-rules/
├── core/                          one file per rule group, each carrying <!-- rule: <stable-id> -->
│   ├── 01-git.md                  tickets (one per repository), branches, estimates, epics, links
│   ├── 02-tests.md                tests, gates, coverage ratchet, generated files
│   ├── 03-docs.md                 documentation moves with the change
│   ├── 04-review.md               the release review: cadence, checklist, the one line
│   └── 05-release.md              one version source, notes, tags, dependency updates
├── profiles/
│   ├── python-fastapi.md          Python service: ruff, pytest, pip-compile, Trivy
│   ├── python-cli.md              Python command-line tool: ruff, pytest, build and install
│   ├── node-react.md              React front end: eslint, tsc, vitest, npm audit
│   ├── python-react.md            both in one repository
│   ├── arduino-uno.md             Arduino Uno sketch: compile at a pin, arduino-lint, host tests
│   └── generic.md                 no toolchain named: the four gates, written by the group
├── generator/
│   └── rules.py                   the canonical generator: a copy vendors it unchanged (0.2.0)
├── tests/
│   └── test_generator.py          what the generator promises: budgets, one human page per rule file
├── manifest.json                  version, profiles, overridable rule ids, parameter schema and floors
├── CODEOWNERS                     one maintainer per group; two groups for core/ and manifest.json
├── .github/
│   ├── dependabot.yml             weekly, grouped action-pin updates
│   └── workflows/
│       ├── rules.yml              this repository's own check, required on main
│       ├── rules-check.yml        the reusable check a copy runs as "rules check"
│       ├── rules-update.yml       the reusable job that opens "rules: update to vX.Y.Z"
│       ├── rules-smoke.yml        the tag smoke test: a scratch consumer syncs and checks the tag
│       └── release.yml            tags the version manifest.json declares, once it is on main
├── ONBOARDING.md                  step by step, plus what the first onboarding got stuck on
└── docs/                          the case for adopting this: pitch, punch list, scorecard
```

## Making the case

Three pages in [`docs/`](docs/README.md) make the argument for requiring these rules and keep it
honest afterwards: [the pitch](docs/adoption-pitch.md), [the first-30-days punch
list](docs/adoption-punch-list.md) and [the readiness scorecard](docs/adoption-scorecard.md).

## Copying it into a repository

1. Copy [`generator/rules.py`](generator/rules.py) from this repository at the tag you are pinning, into
   `scripts/rules.py` in yours, unchanged. It is stdlib-only, so it needs no dependency and no install,
   and it is the only file whose upgrade is a pull request of its own rather than part of the rule diff.
2. Write `rules.json` at the repository root. The whole state of the copy is this file:

   ```json
   {
     "upstream": "https://github.com/amesclar/ai-rules",
     "ref": "vX.Y.Z",
     "stack": "python-fastapi",
     "params": {
       "project_key": "<PROJECT-KEY>",
       "tracker": "<tracker>",
       "trunk": "<trunk>",
       "release_branch": "<release_branch>",
       "required_checks": "<required_checks>"
     },
     "targets": [
       { "path": "AGENTS.md", "variant": "rules" },
       { "path": ".github/copilot-instructions.md", "variant": "rules" }
     ],
     "overrides": []
   }
   ```

   `params` is what the core's `{placeholders}` become. The fields say which tracker and project key the
   names carry, which branch is the trunk and which one a release is tagged from, which checks a merge
   waits for, and — for a profile that declares one — the coverage floor. `manifest.json` declares each
   one with its type, default and floor, and carries the examples (what a project key or a tracker looks
   like), so start there rather than reading this sample as the definition.

   `targets` lists the files your agent tools read; add a line when you adopt another tool. `variant`
   is `rules` for the shared body and `freebuff` for the Freebuff copy, which can append a skill and hook
   inventory (`{"skills": ".agents/skills", "hooks": ".kiro/hooks"}`) and carries a `limit`.
3. `python scripts/rules.py sync` — vendors `core/` and your profile (and its `prose/` half, when the
   tag ships one) into `.rules/`, writes `.rules/upstream.json` (the manifest at the tag, with the sha256
   of every vendored file) and renders every target plus one human page per rule file under
   `docs/rules/`. Both readings come from the same layers in the same run, and `check` fails when either
   is stale, so a rule change cannot update one and forget the other.
4. `python scripts/rules.py check` — must exit 0. Wire it into CI by calling the reusable workflow:

   ```yaml
   # .github/workflows/rules.yml
   name: Rules
   on: [pull_request, push]
   jobs:
     check:
       uses: amesclar/ai-rules/.github/workflows/rules-check.yml@vX.Y.Z
   ```

5. Make `rules check` a required check on `develop` and `master`. That is the enforcement: the copy is
   yours, its CI runs the check, and nothing is pushed into your repository from outside.

Then add rules in `.rules/group/*.md` (your group) or `.rules/local/*.md` (this repository) and run
`render`. Both are appended after the core and the profile, in file-name order.

## Parameters and floors

`rules.json` fills the placeholders the core carries. `manifest.json` declares each one with its type, its
default and — for the numbers — a floor:

```json
"backend_coverage": { "type": "integer", "min": 80, "default": 85 }
```

`check` rejects a value below the floor, so a repository can raise its own gate and cannot lower it. That
is the deliberate asymmetry: strengthening needs no permission, weakening needs an upstream change.

## What this repository does not hold

No tracker URL, no tracker credentials, no API token, no deploy key, and no GitHub secret of any kind.
The core mentions the tracker once — in the rule that says a ticket precedes the branch — and the only
thing it needs beyond that is `{project_key}` in the names a branch, commit or pull request carries.

That is deliberate. A copy authenticates to its own tracker with credentials this repository never sees,
and to its own CI with the token GitHub mints for that run: the reusable workflows declare an explicit
`permissions:` block and use `${{ github.token }}`, so calling one needs no secret from here. What a copy
must do instead is make `rules check` required — that, not a credential, is the enforcement.

## Overriding a rule

Only a rule whose id is in `manifest.json`'s `overridable` list can be replaced, and the list is read
from `.rules/upstream.json` — the manifest **at the pinned tag** — so a copy cannot grant itself a
permission the version it vendored did not ship. Policy that protects the project is not overridable:
`git` (tickets, branches, merges) never is, and neither is a parameter floor.

```json
"overrides": [
  {
    "rule": "tests",
    "text": "# Test rules\n\n- Every endpoint has a contract test.\n- Unit coverage stays above 90%.",
    "by": ".rules/group/api.md",
    "approved": "https://github.com/amesclar/ai-rules/issues/12",
    "base_sha": "<sha256 of .rules/core/02-tests.md when this was approved>"
  }
]
```

- `text` replaces the whole rule body, so write it complete, not as a patch.
- `text` still fills the parameters it names from `rules.json`, so an override can keep `{trunk}` and
  `{project_key}` instead of hardcoding this repository's values. Brace text that is not a declared
  parameter is left exactly as written, because an override is your prose and may quote JSON or a
  template of its own.
- `approved` is the link that authorised it; `check` fails without one.
- `by` names the file the group discussed it in, and the rendered file keeps the provenance in the rule
  body the agents read: `<!-- overridden: tests by .rules/group/api.md (https://…/issues/12) -->`.
- `base_sha` is the hash of the core file when it was approved. When the upstream changes that rule, the
  next `sync` prints `warning: tests changed upstream since the override was approved (…); re-check it`
  and the reviewer re-confirms or drops the override. That is the conflict path: a review, not a merge
  conflict.

## A stack with no profile

A repository names one stack in `rules.json`. If there is no profile for it upstream, `check` fails with
`no stack profile for '<stack>': the gates are undefined`, because a repository whose gates are unknown
is not finished. Write `.rules/stack.md` yourself with the commands under `## Gates`, keep it in your
copy, and propose it here — a profile is an extension, not an override: it adds mechanism where the
policy said "your gates".

## Versioning and permissions

- `manifest.json` holds the version; a release is a tag `vX.Y.Z` on a commit where `check` passes here.
- `release.yml` cuts that tag on the merge that bumps the version and releases nothing when the
  version has not moved, so the tag never lags `main` again.
- `rules-smoke.yml` exercises every tag as it is cut: a scratch consumer borrows wind-map's
  `scripts/rules.py` at a pinned commit, points `rules.json` at this repository and the tag, and runs
  `sync` then `check`. It fails the run and leaves the tag alone, so a tag that breaks a copy's check
  is visible in minutes instead of one consumer at a time (SCRUM-490).
- Any maintainer may propose a rule; `core/` and `manifest.json` need **two approvals from different
  groups** (`CODEOWNERS` plus branch protection), and tags are protected.
- A copy upgrades by pinning the new tag (`sync vX.Y.Z`), which arrives as a pull request with the rule
  diff and the regenerated files. That re-pin is **one commit**: `rules.json`, `.rules/upstream.json` and
  the regenerated targets move together. Split them, and the commit in between has targets and an
  upstream manifest that disagree with `rules.json`, which is what `check` fails on. Nothing upgrades in
  place, and a hand-edited vendored file fails the check instead of forking the rules silently.

The honest limit: each group owns its copy, so a group that deletes the check has removed the guarantee.
Distributed ownership means the guarantee is that repository's own branch protection. The one lever above
it is an organisation ruleset requiring the `rules check` workflow on every participating repository —
opt-in at the organisation level and invisible to the copy.

## Changing these rules

1. A ticket, a branch, a pull request — the same discipline these rules describe.
2. Edit `core/` or a profile, bump the relevant part of `manifest.json` when a parameter or a profile
   changes, and run `python scripts/rules.py check` in a consumer pinned to this branch to prove the
   change renders.
3. Two approvals from different groups, then a tag. A copy picks it up on its own schedule, never before.

What may enter `core/` — and what belongs in `prose/`, a profile or a copy's own layer instead — is stated
in [*What may enter core*](ONBOARDING.md#what-may-enter-core). A core change that fails that test is how a
budget gets hit, and moving the text out is the fix.

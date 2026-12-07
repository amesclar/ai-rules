# Onboarding a repository onto the shared rules

Written to be followed start to finish by someone who has not done it before. The first run of this
document is the one that produced its "what actually got stuck" section; treat that section as part of
the instructions.
The second run was a standard-library Python CLI with two console scripts and no service
(`tcx-utilities`). It added the Python entries below, and the epic that ran it is the worked example
rather than a restatement of the run here: [SCRUM-424](https://nehes.atlassian.net/browse/SCRUM-424),
whose comments record each ticket as it landed.
That tracker is private; the tickets are fuller than any
summary of them in this guide could be.

The third run took an older Python repository, `rt-data-validation`, from its first generation to this
rule set ([SCRUM-459](https://nehes.atlassian.net/browse/SCRUM-459)). It added the single-module layout
to the Python profile and the rows at the end of the friction section.

You need: write access to your own repository, and read access to this one. Nothing else — no package
registry, no bot, no service.

## Before you start: the tracker's System field

The git rule requires every ticket to carry the repository its change lands in, in the tracker's `System`
field (Jira), using a value the field already offers. Only a person can add that value: it lives in the
tracker's field configuration, not in this repository. So before you create the first ticket of the run,
read the field's options and confirm this repository has one. If it does not, stop, say which option is
missing and which repository needs it, and continue only once it exists - do not invent a value, reuse a
retired one (`Wind Map`, `Regatta Timer`, `RT Testing Framework`), or leave the field unset.

The `sailboat-race-routing` run is the case that sent us here: the option was created by hand before the
onboarding epic could be filed, because the first write would otherwise have stopped.

## 1. Look before you copy

Read `manifest.json` and one core file.
You are copying text you will be expected to keep, and the point
of the split is that only part of it is yours to change.

- `core/` is policy. It applies to you almost as it stands; the `{placeholders}` are filled by your
  `rules.json`.
- `profiles/<stack>.md` is mechanism. If your stack has no profile, you will write `.rules/stack.md`
  (step 6).
- Your own rules go in `.rules/group/` and `.rules/local/`. They are appended, so they never fight the
  core and never need a merge.

## 2. Copy the generator

`generator/rules.py` in this repository is the canonical generator — about 600 lines, standard library
only, no dependency to install, and it runs on Python 3.9 or newer. Copy it at the tag you are going to
pin, into `scripts/rules.py` in your own repository:

```bash
mkdir -p scripts
curl -fsSL "https://raw.githubusercontent.com/amesclar/ai-rules/vX.Y.Z/generator/rules.py" \
  -o scripts/rules.py
chmod +x scripts/rules.py
```

Copy it unchanged. The file is code inside your repository, so you review it like any other, but its
upgrade is a pull request of its own and never an edit: it is the one file whose update is not part of
the rule diff. `manifest.json` declares the generator version that tag needs (`generator`), and a copy
whose `scripts/rules.py` reports an older `GENERATOR_VERSION` refuses to `sync` with an error naming
both numbers, rather than rendering half the output.

Check `.gitignore` before the first run. The generator leaves `__pycache__/` and `*.py[cod]` next to
`scripts/`, and the commands in steps 3–5 leave the rest of your toolchain's litter — `.venv/`,
`.pytest_cache/`, `.ruff_cache/`, `.coverage`, `htmlcov/`, or the equivalent for your stack. This is the
one pull request where that litter gets staged by accident, and it is the pull request your reviewers
are meant to read as the rule change: ignore it in a commit of its own, before the vendored generator.

Do not ignore the files the check verifies. `.rules/` — the vendored core and profile, and
`.rules/upstream.json` with their sha256s — `rules.json` and `scripts/rules.py` all belong in the
repository and are compared by CI, so an ignored or absent one of them fails `rules check`.

Everything reusable that is not the generator lives in
[`amesclar/repo-tools`](https://github.com/amesclar/repo-tools), one directory and one tag per tool.
`sync` never copies from it: you copy a tool at its tag and record the pin yourself, as
*Starting a new repository* below describes.

## 3. Write `rules.json`

Pick your stack from `profiles/`, fill the parameters, list the files your tools read.

```json
{
  "upstream": "https://github.com/<org>/ai-rules",
  "ref": "vX.Y.Z",
  "stack": "python-fastapi",
  "params": {
    "project_key": "<PROJECT-KEY>",
    "tracker": "<tracker>",
    "trunk": "<trunk>",
    "release_branch": "<release_branch>",
    "required_checks": "<required_checks>",
    "backend_coverage": 90
  },
  "targets": [
    { "path": "AGENTS.md", "variant": "rules" },
    { "path": "CLAUDE.md", "variant": "rules" }
  ],
  "overrides": []
}
```
The fields are the copy's own values and nothing else: `upstream` and the tag you pin, the `stack`
profile, the `params` that fill the core's placeholders, the `targets` your tools read, and any
`overrides`. `manifest.json`'s `params` says what each one means — its type, default, floor and an
example — so read it before you fill this in.
- `project_key` is required; the rest have defaults, which you should override — a default is a
  placeholder, not an answer.
- A parameter above the manifest's floor is allowed and encouraged. Below it, `check` refuses.
- `targets` is the list of files the tools read, not a fixed set: add one line when you adopt a tool.
- `coverage-gates` is what keeps a gate you do not have out of your own rules. Up to v0.1.0 the core
  printed both thresholds for every copy, so a repository with no frontend was told to keep an
  `{frontend_coverage}` of 85 — the manifest default — for a gate it cannot have, and leaving the
  parameter out did not help, because the default is what got printed. From v0.2.0 the core names the
  parameter each declared gate reads and every profile states its gates in a `coverage-gates` line, so
  a copy sets only its own. Pin a tag that ships it. On an older tag, say the mismatch in
  `.rules/local/` rather than writing an override: an override replaces a rule you disagree with, and
  nobody disagrees with this one.

### Dependencies are pins, not floors

`rules.json` settles which rules apply; the dependency set is the other thing the copy owns, and it is
pinned. A scaffold arrives with ranges — `fastapi>=0.115,<1`, `"react": "^19.0.0"` — beside a lockfile,
which reads as pinned and is not: the lockfile fixes today's resolution for whoever installs from it
with `--frozen` or `ci`, while the manifest keeps promising to resolve something else tomorrow. Replace
every range with the version the lockfile already resolves — `==` in `pyproject.toml` or in the compiled
requirements files, an exact version in `package.json`, with npm's `save-exact` on so the next install
writes one too — and commit the manifest and the regenerated lockfile as one change. The profile's
`## Dependencies` section says which files hold those pins; this is the onboarding check that it was
applied, before `rules check` becomes required.

The `sailboat-race-routing` run is the case that sent us here: its `pyproject.toml` and `package.json`
were written with ranges over `uv.lock` and `package-lock.json`, and the exact pins arrived in a later
change (SCRUM-621) because this guide did not ask for them.

## 4. Pin and render

```bash
python scripts/rules.py sync
```

This vendors `core/` and your profile into `.rules/`, writes `.rules/upstream.json` (the upstream
manifest at the tag, with the sha256 of every vendored file) and renders every target. Read the rendered
`AGENTS.md`: that is what your agents will follow, and it is the change you are asking the group to
approve.

## 5. Check it, then make the check real

```bash
python scripts/rules.py check   # must print OK and exit 0
```
Add the workflow from `README.md` (`.github/workflows/rules.yml`) and make `rules check` a required
check on your integration and release branches. From here on, a hand edit to a generated file or a
vendored core file fails CI, and so does an override without an approval link.

Try it once, deliberately, so you have seen it:

```bash
echo "<!-- edited -->" >> .rules/core/02-tests.md
python scripts/rules.py check   # FAIL vendored core edited by hand: 02-tests.md
git checkout .rules/core/02-tests.md
```

## 6. If your stack has no profile

`check` will say `no stack profile for '<stack>': the gates are undefined`. That is not a bug: nothing in
the policy knows what your gate commands are, and a profile that invented them would be guessing.

Write `.rules/stack.md` yourself, starting from `profiles/generic.md`, with a `## Gates` section holding
the exact commands — for example `make build && make test && make lint` — and a line for each of the
four gates.
Nothing else is required; the core rules read it as text.

`check` accepts it (with a warning that it is hand-written) and the completion rule now has something to
point at. Propose the file upstream as `profiles/<stack>.md`; when it lands, `sync` replaces yours and the
warning goes away. Keep anything you added beyond the gates in `.rules/local/`, which never gets
overwritten.

### When the profile exists and still is not your stack

A profile names one stack's commands, and a repository whose toolchain drifted from it — a different
package manager, a different directory, a different coverage mechanism — should not adopt commands it
does not run. That is what `"stack_profile": "local"` in `rules.json` is for: copy the profile as a
starting point, correct it, and declare it yours. `sync` then leaves `.rules/stack.md` alone and records
no hash for it, so the next re-pin cannot replace the commands your CI actually runs. The default is
`upstream`, where `sync` re-vendors the profile at the tag and verifies its sha256, which is right for a
repository whose gates really are the profile's.

Say which one in the pull request that sets it, because it is the difference between following the tag
and owning the file.

### The case that sent us here: a Python CLI

The second run had to hand-write this file, and v0.2.0 ships the result as `profiles/python-cli.md`
(SCRUM-434). If that is what you have — one distribution, a console script in `[project.scripts]`, no
service and no container image — set `"stack": "python-cli"` and skip the rest of this section. Its
gates are `ruff check . && ruff format --check .`, `pytest --cov` with `fail_under` in `.coveragerc`, and
a wheel build followed by an install, and it declares `<!-- coverage-gates: backend -->`, so
`backend_coverage` is the threshold you set and no frontend gate is claimed in your rules at all.

A CLI can also be one module at the repository root with `requirements.in` compiled into
`requirements.txt`, no `pyproject.toml`, no wheel and no console script to install — that is the third
run's shape, and v0.2.2 names it as the profile's second layout. The lint and test commands are the
same; the build gate is the module run on a checked-in fixture pair, because there is no artifact to
install, and the dependency audit runs against the compiled dev pins.

On a tag older than that, hand-write the file the way this run did: headed `<!-- profile: python-cli -->`
so it says what it is and not only what it contains, with the same gates, and with a
`<!-- coverage-gates: backend -->` line beside the header — the line is the profile stating which gates
it has, because the core names the parameter each declared gate reads from `rules.json`. Then propose it
upstream as `profiles/python-cli.md` with `manifest.json` gaining the name, and re-pin when the tag
lands.
That is exactly how this one arrived, and the hand-written warning is what you live with until it
does.

## 7. Add a rule of your own

```bash
printf '# Our rules\n\n- Every migration is reversible.\n' > .rules/group/migrations.md
python scripts/rules.py render
```

It appears in every target after the core and the profile.
No approval is needed: it is your group's
rule, in your copy, reviewed by your reviewers.

## 8. Override a rule, once, with permission

Find the rule id at the top of the core file (`<!-- rule: tests -->`), check that `manifest.json` lists it
as `overridable`, and add an entry with the text, the approval link and the current hash of the core file:

```bash
python -c 'import hashlib; print(hashlib.sha256(open(".rules/core/02-tests.md","rb").read()).hexdigest())'
```

```json
{
  "rule": "tests",
  "text": "# Test rules\n\n- Every endpoint has a contract test.\n- Unit coverage stays above 90%.",
  "by": ".rules/group/api.md",
  "approved": "https://github.com/<org>/ai-rules/issues/12",
  "base_sha": "<the hash you just printed>"
}
```

`render` then carries `<!-- overridden: tests by .rules/group/api.md (…/issues/12) -->` in the file the
agents read, so the next person sees what was replaced and who agreed. If the upstream later changes that
rule, `sync` warns and the override comes back for review.

Write `text` as the rule should read, and keep using the placeholders: it fills every parameter it names
from `rules.json`, so `{trunk}` and `{project_key}` work in an override the way they work in the core.
Anything else in braces is left as you wrote it — the override is yours, and it may be quoting JSON or a
template of its own.

## 9. Keep it current

Schedule the update workflow (`README.md`) or run `sync vX.Y.Z` by hand after a tag. Either way it
arrives as a pull request whose diff is the rule change, and that re-pin is **one commit**: `rules.json`,
`.rules/upstream.json` and the regenerated targets move together. Review it as one. Split the pin from
the regeneration and the commit in between has targets and an upstream manifest that disagree with
`rules.json`, which `check` fails.

## 10. Version it: `0.0.0` in dev, `vX.Y.Z` at the tag

`rules.json` chooses the rules and the pins fix what they run on; the version is the third thing the copy
owns. `core/05-release.md` states the rule and `wind-map` is the copy that applies it; this step is how
to.

**One file holds the version.** `VERSION` at the repository root is plain semver, `MAJOR.MINOR.PATCH`
with no `v`, and it starts at `0.0.0`: the copy has not released anything, and a first commit that claims
`1.0.0` makes the first real release read as a rewrite. Set the package manifest to the same `0.0.0` in
that change — both sides read the one file, and a test fails when they disagree.

**A dev build reports `0.0.0-<short-hash>`.** The version is composed, never stored: `VERSION` plus `-`
plus the short commit hash, so `0.0.0-a1b2c3d` in dev and `0.18.0-a1b2c3d` once released. That is what
the badge shows and what `/api/health` returns (wind-map, SCRUM-159), and it is the only thing that tells
a bug report which build it came from: `VERSION` is the same for every commit between releases, the hash
is not.

Keep the two apart, because the tag outlives the build:

- `VERSION` is the version of record: `0.0.0` until the first release, `0.18.0` after it, and never
  `0.18.0-a1b2c3d`.
- The reported version is composed at build or start time: `VERSION` plus the hash.
- The hash comes from a `GIT_SHA` build arg when the build sets one (the image, the release pipeline),
  otherwise `git rev-parse --short HEAD` from the checkout, otherwise nothing — and with nothing the
  version is plain `0.0.0`. A missing hash is honest; an invented one is not, so a value that is not a
  hex commit hash is dropped, and a test says so.

**Read it in one place per side.** wind-map reads `VERSION` into `APP_VERSION` in
`backend/app/config.py` and injects the composed value into the frontend at build time (`define:
__APP_VERSION__` in `frontend/vite.config.ts`), so the badge, the health endpoint and the tests cannot
disagree. Two tests fail when they do, `backend/tests/test_version.py` and
`frontend/src/version.test.ts`: `VERSION` is plain semver, the reported value is `<VERSION>-<hash>` or
plain without one, and the package manifest's version equals `VERSION`.

### Releasing

A release is the only routine way production changes. The rule is the release rule above; wind-map's
procedure is the one to follow — its
`.agents/skills/release/SKILL.md` is the same list, written for an agent:

1. A release ticket with an estimate, if there is none. If nobody named the version, ask before starting.
2. Branch from an up-to-date trunk: `feature/<KEY>-<n>-release-<X.Y.Z>`.
3. Bump both sources in one commit: `echo "X.Y.Z" > VERSION` and
   `(cd frontend && npm version X.Y.Z --no-git-tag-version --allow-same-version)`.
4. Write the notes as `release-notes/<x>-<y>-<z>.md`, dots replaced with hyphens, covering what changed
   since the previous release; the notes are the release body and the tag message.
5. Run the gates, open `[<KEY>-<n>] Bump version to X.Y.Z for release` into the trunk, merge it when the
   checks are green, delete the branch, and record the merge hash on the ticket.
6. Merge the trunk into the release branch through a pull request whose body is the notes file. On
   wind-map that merge is what deploys, and a trunk merge only rebuilds the local container.
7. Tag from the release branch once the two agree:

   ```bash
   test "v$(cat VERSION)" = "vX.Y.Z"
   gh release create vX.Y.Z --target master --title "vX.Y.Z" --notes-file release-notes/x-x-x.md
   ```

8. Rebuild the running local build with the hash, so it reports `X.Y.Z-<hash>` rather than a stale
   `0.0.0-<hash>`: `docker build --build-arg "GIT_SHA=$(git rev-parse --short HEAD)" -t <app> .`

The `sailboat-race-routing` run is the case that sent us here: it onboarded with no `VERSION`, no
composed version and no release procedure, so neither the app nor its manifests could say which build was
running — `apps/api/pyproject.toml` and `apps/web/package.json` both said `0.1.0`, and nothing read
either. This is the check that it was applied: `VERSION` exists at the root and holds plain semver, a dev
build reports `0.0.0-<hash>`, and one test per side fails if the reported version and the file disagree.

## 11. Copy the shared web tools, rather than writing them

A web app needs two surfaces that are already written, released and proven in
[`amesclar/repo-tools`](https://github.com/amesclar/repo-tools): the copyable version badge, and the
feedback dialog with the router behind it. Copy them at their tags; writing the feature again is the
duplication this step exists to stop (SCRUM-653).

```text
copyable_version  tag copyable-version-v0.1.0   the badge: v<version> beside the app title, copying the version and the client details a ticket needs
feedback          tag feedback-v0.1.0           web/: the control and the dialog; api/: the FastAPI router for POST /api/feedback
```

Two placements are rules, not preferences: the feedback control sits in the toolbar's upper right,
beside the settings control, with `aria-label="Send feedback"`; the version badge sits beside the app
title. Keep both where the profile puts them or the profile's own test cannot find them. The badge is
given the version the app already displays and its own extra fields, and the router is mounted with
this repository's settings — `build_router(settings_loader=...)`, never an edit to the copy:

```python
app.include_router(build_router(settings_loader=my_settings.load))
```

Record every copied file in `tools.lock` at the repository root — `repo`, `tag`, `path` and `sha256`,
with `copy` naming where it lives here — and make CI refetch the tagged file and compare both, so an
edit without a tag bump fails review:

```json
{
  "feedback": {
    "repo": "amesclar/repo-tools",
    "tag": "feedback-v0.1.0",
    "files": {
      "feedback/api/router.py": {
        "sha256": "<the tagged file's sha256>",
        "copy": "feedback/api/router.py"
      }
    }
  }
}
```

```yaml
- name: Refetch every pinned tool and compare the copy
  run: |
    python3 - <<'PY'
    import hashlib, json, pathlib, urllib.request

    for name, pin in json.load(open("tools.lock")).items():
        for path, entry in pin.get("files", {}).items():
            url = f"https://raw.githubusercontent.com/{pin['repo']}/{pin['tag']}/{path}"
            data = urllib.request.urlopen(url, timeout=30).read()
            if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                raise SystemExit(f"{name}: {path} is not {entry['sha256']} at {pin['tag']}")
            if pathlib.Path(entry["copy"]).read_bytes() != data:
                raise SystemExit(f"{name}: {entry['copy']} is not the copy pinned at {pin['tag']}")
    PY
```

Upgrading is a pull request of its own: bump the tag, refresh the hashes, and read the diff between
the two tags before merging it. The tools' own `README.md` carry what each half needs — the dialog's
`extra` object, the router's settings — and `profiles/python-react.md` and `profiles/node-react.md`
state the two placements.

## How a rule change reaches both readings

One layer file is the only thing anybody edits. `render` reads every layer once and writes two kinds of
output from it, so a machine and a person cannot be shown two different rules:

```
.rules/core/*.md, .rules/stack.md, .rules/group/*.md, .rules/local/*.md   <- the only source
        |
        +-- machine targets   AGENTS.md, CLAUDE.md, GEMINI.md, .kiro/..., .freebuff/rules.md
        +-- human pages       docs/rules/<layer>.md   (the rule, then that layer's prose)
```

So the answer to "I changed a rule" is the same four steps every time:

1. **Edit the layer, never a generated file.** The rule goes in `.rules/local/`, `.rules/group/`, or
   `.rules/stack.md`; the reason, history and measured numbers go in `.rules/prose/<stem>.md`, which is
   appended to that layer's human page and is never rendered into an agent's copy.
2. **`python scripts/rules.py render`.** One run writes every machine target and every human page for
   the layers that changed; `docs/rules/README.md` indexes them.
3. **`python scripts/rules.py check`.** It fails on a stale machine target, a stale human page, a
   hand-edited vendored file, or a layer over its budget — so a change cannot update one reading and
   forget the other.
4. **Commit both readings in one pull request.** The rule diff a reviewer reads is the layer, the
   regenerated targets and the human page together; CI is what makes forgetting one impossible.

A rule change that comes from this repository arrives in a copy as a `rules: update to vX.Y.Z` pull
request: the vendored layers and `manifest.json` move, then `sync` renders both readings there.

## What may enter core

Core is the layer every copy receives without asking, so a sentence there is a cost paid by every
repository and a promise none of them can refuse. Before a line joins `core/`, it has to pass three
questions; a "no" to the first two is the usual reason a rule belongs somewhere else:

1. **Would an agent do something different without it?** If the copy would behave the same, it is
   commentary: the reason, the history, the example and the measured number belong in
   `prose/<stem>.md`, which ships with the same tag and reaches the human page, not the machine body.
2. **Does it hold for every repository, without naming a stack?** A command, a version, a path or a
   file name is mechanism: it goes in `profiles/<stack>.md`, and in `.rules/stack.md` or
   `.rules/local/` when it is true of one copy only. Core states the obligation and fills
   `{placeholders}`; a profile states how to meet it.
3. **Does an existing clause already say it?** A rule written twice is drift with a delay, and the
   first thing to cut when a layer is full.

A clause that grows is a new rule wearing an edit's clothes and is argued for like one: it names the text
it replaces, or it does not go in. The budget is the backstop, not the argument — the per-rule ledger
(SCRUM-800) prints what each rule costs and fails a rule that outgrows its cap, so the cap decides when
to have the argument, never whether there is one.

The size of a layer is therefore a symptom. A core file that keeps growing is holding text that
question 1 or 2 would have moved, and the fix is the move, not a larger number.

## The size budget a copy owns

An agent tool reads the rendered body, and the budget is enforced per layer rather than as one ceiling,
because a single ceiling lets one layer spend what the others need. `rules.json` sets the numbers
(copy-specific, overridable) and `check` fails with the layer named:

| Layer | Comes from | Budget | Holds |
| :--- | :--- | ---: | :--- |
| core | this repository | 14,000 chars | policy, and the commands that satisfy it |
| profile / `.rules/stack.md` | this repository, then your copy | 6,500 chars | the commands, versions and stack facts |
| group and local | your copy | 8,000 chars | rules that are not policy, and this repository's exceptions |
| **total rendered body** | all of the above | **28,000 chars** | what every agent tool reads |

The prose is not in those numbers. It lives in `.rules/prose/<stem>.md` and reaches only the human page,
which has no ceiling — which is what makes a rule file small enough to keep and a document rich enough
to read.

Every copy that has run out of room ran out in a layer it wrote itself, and always for the same reason:
the rule file had become a document. `sailboat-race-routing` sat at 64,554 characters with 44,813 in
`.rules/stack.md`, twelve times the vendored text it was extending; moving that narrative to
`.rules/prose/stack.md` and keeping the obligations took the same copy to 24,667 with no rule lost.

So:

- **Do not restate the core.** If a sentence here repeats a rule the core already states, delete one of
  them: a fact written twice is the first thing to cut.
- **A fact lives in one layer.** A stack fact goes in `.rules/stack.md`, a rule for this repository in
  `.rules/local/`, a rule for the group in `.rules/group/`. The same fact in two of them is drift waiting
  for the second edit.
- **The stack layer is commands and versions, not prose.** What a command is, why it exists and what
  fails the build belong in `.rules/prose/stack.md`, which a person reads.
- **When the render refuses, move the explanation, then cut your own text — never the vendored files.** A
  hand-edited `.rules/core/` file fails `check` on its sha256, so the edit that makes room is the one you
  would have to revert.
- **Measure rather than guess:** `python scripts/rules.py render` then
  `wc -c .freebuff/rules.md docs/rules/*.md`, before and after the change, and put the numbers in the
  pull request.

## Starting a new repository

Written for the repository that is new, and for the tool that two repositories now need:

- Start the repository where the work is. A shared home is created for tools that already have a second
  consumer, not in the hope of one.
- A tool enters `amesclar/repo-tools` only when at least two repositories need it, or the same file already
  exists in two. Project-specific scripts stay where they run, however reusable they look.
- One directory per tool, and one tag per release of that tool (`jira-agent-v0.1.0`), so releasing one tool
  never forces a bump in another. Never move a released tag; correct a mistake with a new patch tag.
- A consumer copies the file at the tag rather than installing a package, records `repo`, `tag`, `path` and
  `sha256` in `tools.lock`, and makes a CI step refetch the tagged file and compare the hash. An edit
  without a tag bump then fails review.
- Upgrading is a pull request of its own: bump the tag, refresh the hash, read the diff between the two tags.
- List the tool in `repo-tools`' `README.md` table when it lands, and point the next repository that needs
  it there.

## What actually got stuck on the first onboarding

The friction, recorded so the instructions above can absorb it:

| Where | What happened | What changed |
| :--- | :--- | :--- |
| First `sync` | `rules.json` was written with no `stack` and the first run died on a `KeyError` instead of a message | `stack` is validated by `check` and by `sync` before anything is copied; the message names the missing gates |
| First `sync` | a typo in a parameter name was silently ignored, so the placeholder rendered empty | unknown parameter names are rejected, not ignored |
| Choosing a threshold | copying the old 97% gate looked like a free win until the first week of red CI | the floor is a floor, not a target: start at your measured baseline rounded down |
| Pinning | `sync v1.0.0` against a directory at `v0.9.0` would have vendored the wrong text quietly | a local upstream must match the tag it is asked for, and the tag must match `manifest.json`'s version |
| First override | the entry was written without `approved`, and the file looked fine in the editor | `check` fails without the approval link, and the provenance line is rendered where the agents read it |
| Updating | the hash in `base_sha` was forgotten, so nothing warned when the rule changed upstream | `base_sha` is required, and a mismatch prints the warning on every `sync` |
| Editing | a reviewer "fixed" a typo in `.rules/core/02-tests.md` | the check fails on a vendored edit; the typo goes upstream, which is the point |
| Coverage gates | the tests rule told every copy to keep an 85 frontend gate, including a repository with no frontend, because an absent parameter rendered its default | v0.2.0 names the parameter each gate reads and has every profile declare its `coverage-gates`, so a copy is told about the gates it has (step 3) |
| Copying the generator | `ruff check` failed on the vendored `scripts/rules.py` over RUF100 for its own `# noqa: S603`, because `S603` is not in ruff's default rule set | enable the rule set the copy advertises in its `ruff.toml` (as `wind-map` does) instead of editing the vendored file, and tell upstream: the `noqa` is correct only once `S` is on |
| Branch shape | the release and the integration branch sat at the same commit after a fast-forward, and the history used a lowercase project key and no pull requests, which reads as drift | say it in the copy's `CONTRIBUTING.md` as pre-convention history, name the ticket the convention starts at, and keep new commits in the form the core rules state |
| Embedded: no profile | `no stack profile for 'arduino-uno'`; `.rules/stack.md` was hand-written | `profiles/arduino-uno.md` ships it (SCRUM-456); step 6 until you pin it |
| Embedded: tests | `loop()` reads pins, so the sketch itself is untestable | the logic moves to `src/` with host tests; a mocked pin proves nothing |
| Embedded: coverage | no host covers the hardware calls, so the floor had no instrument | gcov over `src/`, `backend_coverage` as its floor |
| Embedded: hardware | pulses, relay and 12 V divider cannot be a CI check | a written bench procedure, a pass criterion each; no gate claimed |
| Embedded: file size | the entry point must be one file, and was 434 lines | the mark covers `src/`; the sketch stays a thin layer |
| Embedded: assets | 11.4 MB of images with no rule for them | downsized under `docs/`, evidence kept, rewrite and LFS deferred |

## What actually got stuck on the third onboarding

The `rt-data-validation` run, recorded the same way:

| Where | What happened | What changed |
| :--- | :--- | :--- |
| Default branch | the copy's default branch was the release branch, and it still held the superseded first generation, so a clone landed on a tree this guide does not describe | say in `.rules/local/trunk.md` which branch is the trunk, move the default branch to it first, and advance the release branch by pull request before tagging |
| Python profile, single module | the copy is one root module with two compiled pin files, no `pyproject.toml` and no console script, so the profile's only build gate did not apply | v0.2.2 names both layouts and gives the single-module build gate as a run on a fixture pair (step 6) |
| Pins a profile does not mention | the copy pins the runtime, and the container installed from those pins while the profile said the standard library was enough | the single-module layout makes the compiled pair the runtime and the dev pair the toolchain, and a test that recompiles both is the drift check |
| Gates that needed a container | the tool ran end to end only inside the image, which the ticket retired, so no gate proved the script starts | the gates run in a virtual environment, CI installs the dev pins, and no image is claimed |
| Shell wrapper | the wrapper used a GNU-only flag, hardcoded the log directory and claimed a failure file nothing wrote | forward the directory to the tool's own pairing and keep the wrapper portable |
| Branch protection with one maintainer | a required review on a repository with one maintainer blocks every merge | keep the review requirement and leave the admin bypass available, recording that it is the only bypass |
| Code scanning | default setup was not configured and the action's previous major is deprecated in December 2026 | an advanced-setup workflow on the current major, whose check name is recorded in `required_checks` |

## What an embedded copy can promise

No board on the runner leaves the compile at a pin, `arduino-lint`, `clang-format`, the host suite with
gcov over `src/` and a tree check; flashing, wiring, button timings and the analogue measurements are a
bench procedure, never a gate.

## What the repository must do for itself

The copy is yours, so the guarantee is yours:

- `rules check` required on `develop` and `master` (or `main`), not merely running.
- The generator reviewed like any other script, and upgraded on purpose.
- The override list read at review time — a line in the release review, once a quarter, is enough.
- Someone who knows why each override exists.

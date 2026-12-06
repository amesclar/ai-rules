<!-- profile: node-react -->
<!-- coverage-gates: frontend -->
# Stack profile: Node with React

Supplies the commands the stack-blind rules leave to "your gates", for a front end built with Node and
React.

## Gates

```bash
npm ci
npm run lint             # eslint, zero warnings
npm run typecheck        # tsc, noUnusedLocals and noUnusedParameters included
npm run test:coverage    # vitest with the thresholds in vitest.config.ts
npm audit --audit-level=high   # the whole tree, development tooling included
```

Run every command CI runs before you push.

## Tests

- Vitest and React Testing Library; tests beside the component as `.test.tsx` or `.spec.tsx`.
- A component that renders a map or another measured library needs the container or the canvas mocked,
  or the DOM measurement throws where a browser would not.
- A path that only a real browser reaches — canvas capture, tiles, downloads — belongs in an end-to-end
  suite (Playwright against the built app, served locally, network stubbed), not in jsdom.

## Dependencies

- `package.json` and its lockfile are the pins; install with the lockfile (`npm ci`), never by hand.
- `npm audit` covers the whole tree: a high advisory in development tooling fails the build too, because
  letting it wait for the bot is how a known advisory sits in a repository for a week.

## Shared web tools

Two surfaces of a web app are already written, released and proven, in
[`amesclar/repo-tools`](https://github.com/amesclar/repo-tools). Copy them at their tag and pin the copy
rather than writing the feature again (SCRUM-653).

- **The copyable version badge** — `copyable_version`, tag `copyable-version-v0.1.0`. It shows
  `v<version>` beside the app title in the toolbar and copies that version with the client details a
  ticket needs: the timezone and the browser, plus any field the app supplies. The app passes the
  version it displays and its own fields; the tool reads no version file, so the one version source
  this repository already has stays the only one.
- **The feedback dialog** — `feedback`, tag `feedback-v0.1.0`, `web/`. The control sits in the
  toolbar's upper right, beside the settings control, and its `aria-label` is `Send feedback`, so a
  reviewer and a test can find the placement; it opens the dialog, which brings its own form rules,
  attachment caps and failure messages. Offer the control only when the endpoint reports it can file,
  and note that a front end with no API of its own still needs one to post to (see
  `python-react`, or mount the tool's router in whatever serves this app).
- **A copy is pinned, never edited.** Record `repo`, `tag`, `path` and `sha256` for every copied file
  in `tools.lock`, and make a CI step refetch the tagged file and compare the hash with it, so an edit
  without a tag bump fails review. Both tools' `README.md` carry the wiring each side needs, and
  `ONBOARDING.md` step 11 has the lock entry and the CI step.

## Build

- The build is reproducible from the lockfile, and the version it displays comes from the project's
  version source rather than a constant in the code.

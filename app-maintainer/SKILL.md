---
name: app-maintainer
summary: Bring an existing MarinOS app up to date with the current Marin App Shell release and platform standards, and report what still needs manual attention.
description: Use this skill when asked to upgrade a Marin app to the latest App Shell (and the marin-ui it carries), check a repo for platform drift, fix an out-of-date vendored shell, or bring an app up to current MarinOS standards — as opposed to marin-app-builder, which builds a new app or reviews one being built for the first time.
---

# App maintainer

## Purpose

Keep an already-built MarinOS app aligned with the platform it was built on, instead of letting it drift until a rebuild is the only option. This skill is the maintenance counterpart to `marin-app-builder`: that skill governs a build's first pass, this one governs every pass after.

## Before maintaining, consult

- The app's own `marin.yml`: `platform.shell` is the release it has installed, and `vendor/marinos/manifest.json` must name the same one. That is the starting point for "how far behind is this app," not a diff of every file.
- [`marin-app-shell/CHANGELOG.md`](https://github.com/marincountygov/marin-app-shell/blob/main/CHANGELOG.md) and [`docs/versioning.md`](https://github.com/marincountygov/marin-app-shell/blob/main/docs/versioning.md) — read every entry between the app's release and the current `SHELL_VERSION`, not just the latest. Each says what changed, why, and what an app has to do.
- The shell's [`docs/components.md`](https://github.com/marincountygov/marin-app-shell/blob/main/docs/components.md) (components and helpers) and [`marin-ui/docs/components.md`](https://github.com/marincountygov/marin-ui/blob/main/docs/components.md) (patterns and styles), to see whether the app's own markup needs a matching change.
- [`marin-ui/SYNCING.md`](https://github.com/marincountygov/marin-ui/blob/main/SYNCING.md) — the update procedure and what belongs to the shell and to the app.
- [`marin-digital-standards/product-design/runtime-dependencies.md`](https://github.com/marincountygov/marin-digital-standards/blob/main/product-design/runtime-dependencies.md) — the local-first rule for fonts and static UI assets.
- The app's own `AGENTS.md` — repo-specific notes an agent should know before editing (standing holds on committing, non-standard structure, etc.).
- [`marin-digital-standards/security`](https://github.com/marincountygov/marin-digital-standards/tree/main/security) — the security standard, for whether the app's recorded profile/exceptions still fit if its purpose or data handling has changed since the last review.

## Maintenance workflow

The path is `marin-ui` → `marin-app-shell` → app. An app never copies files from `marin-ui` or the template; it installs a shell release.

1. Find how far behind the app is: compare `platform.shell` in `marin.yml` with `marin-app-shell/SHELL_VERSION`. To check every app checked out next to the shell, run `bash scripts/check.sh --apps` there. If the app is current, go to step 5.
2. Read the shell changelog entries between the two versions. Note which need a change in the app (a new element in its HTML, an attribute, a removed copy of a shared style) and which the install covers. A major release changes required markup.
3. From `marin-app-shell` on the release you mean to install, run `bash scripts/install.sh ../<repo>`. It replaces `vendor/marinos/`, syncs the fonts and icons, and sets `platform.shell`. Never edit or copy single files in `vendor/marinos/`. Where an app keeps copies of `marin.yml` in subfolders (Marin Budget), update them too.
4. Make the changes the changelog calls for. For example: an app whose people read messages in `#app-status-message` writes that element in its HTML (2.11.0), and a block that data fills, with content after it inside `main`, carries `data-loading` (2.12.0). Delete app CSS or JavaScript that the shell now provides.
5. Run the app's `scripts/check.sh`. It should run the shared audits from `vendor/marinos/` (`audit-a11y.py`, `audit-buttons.py`, `audit-cards.py`, `audit-footer.py` (every page draws the shared footer), `audit-header.py` (every page draws the shared header, with no breadcrumb), `audit-links.py` (links say what they do; outside links open in the same tab), `audit-h1.py`, `audit-shared-helpers.py`, `audit-filter-column.py` where there is a filter column, and `audit-steps.py` where the app uses the steps layout); add any it is missing. Then check for drift no version number shows: a hand-written version of a shared component, content in the default view that belongs in About, external font or CDN calls, an `@import` between style sheets, a set of documents without the one left navigation, previous and next links, a list page of cards or (where it defines terms) a glossary built from its data (`marin-ui/docs/components.md`, "Document set outline", "Document set landing page" and "Document set glossary"), and a search of document text whose results are only headings ("Search results that show where the words are").
   A browser test never reaches the internet: it answers every request to another site itself (`page.route(lambda url: not url.startswith(base), ...)`), and it names the address of a request that fails (`page.on("response")` for a status of 400 or more), not only the console's "Failed to load resource". Marin Mentions' filter column test loaded real news photos and favicons, and one that was gone failed CI with no address to go on.
6. Serve the app and look at it at phone and desktop widths, in light and dark, including how it loads: the header, menus and footer render (the footer shows the MarinOS group, the app's group and one feedback link, on a page below the home page too), the primary task works, and nothing jumps.
7. Run `scripts/check-marinos-font-policy.sh` from this repo and `node marin-os/scripts/check-security.js .` against the app when available, then verify against the review checklist in `marin-app-builder/SKILL.md`.
8. Check third-party code and hosts the app carries: every vendored library (for example `vendor/chart.min.js`, `vendor/leaflet/`) has its license and an entry in `THIRD_PARTY_NOTICES.md`, and every external host in `security.json`'s CSP (for example a map tile server) is still used, still recorded in the decision log, and still described in the app's security information.
9. Check for security-relevant drift the checker can't see from file presence alone: has the app started collecting data, accepting uploads, or calling a new external API since `security.json` was last reviewed? If so, `data`/`externalDataSources`/`publicSecurity` are stale, not just unsynced — update them and bump `review.lastReviewed`, or flag it for the owner rather than silently leaving an inaccurate declaration in place. Route anything beyond that (a genuine new exception, a CSP change) to `security-review`.
10. After release, check the app's Lighthouse accessibility score in `marin-os`'s `data/lighthouse.json` (shown in its Accessibility section; the weekly workflow refreshes it, or run "Lighthouse accessibility" from marin-os's Actions tab) and run PageSpeed Insights on phone and desktop. A new failing audit is a regression to fix, not a score to explain away. Read speed from the saved report, not a local run. An app the weekly scan keeps marking "latest scan didn't finish" is usually a page too heavy to paint: count its elements and look for a list that draws every item.
11. When the upgrade or fixes changed how the app loads or draws, suggest running `marinos-optimization/` on it.
12. Report what the install changed, what you changed by hand, and what is left for a person to decide (a design choice, a missing owner, a repo under a commit hold).

## When a shared component is replaced

Replacing a component, tag, class, attribute or markup shape is not done until the old one is gone from every layer, so nothing drifts. Do not call old code "internal" or "harmless" and leave it.

1. Before changing anything, run `python3 scripts/sweep-apps.py` in `marin-app-shell`: it runs the current footer, header and steps audits (and checks home cards and page descriptions) on every repo checked out next to it, and lists any whose `check.sh` does not run them. Fix everything it lists in the same pass, one pull request per repo. Then search the app and the shared repos for the old names: page generators and their templates, hand-written pages, tests (including the browser tests CI runs), style sheets and compatibility layers, README and agent instructions, the app template, `marin-ui`, skills and standards (`marin-digital-standards/product-design/replacing-a-component.md`).
2. Delete the old code and any converter or shim that kept it working. Keep a compatibility path only when the owner asks, and record its removal as a dated follow-up.
3. Add or extend a check so the old shape cannot return (`audit-footer.py` and `audit-header.py` read the app's own JavaScript, Python and CSS as well as its pages; when something slips past them, widen the audit's pattern rather than fixing only that line), and update the tests that named it.
4. Run the affected tests, browser tests included, before pushing.
5. Run the sweep again. The work is done only when it lists nothing; until then, report how many items are left and which.
6. Report what was removed, not only what was added.

## Apps that fetch news or feeds

For an app that collects items from outside sources on a schedule (`marin-mentions` is the example; its README has the evidence), check these before concluding a story was missed:

- Is the item already in the published `data.json`, and under which monitor or filter? A story can be present but matched only by a broad monitor.
- Google News search returns at most 100 items per query, ranked by relevance, not strictly newest first, so a broad query can push a story out. Prefer narrower queries and rely on the merge with the 60-day history.
- Repeats of one story (the same headline on the same day from an outlet and a syndicator such as Yahoo) are merged into one item by design.
- Scheduled GitHub builds run every few hours in practice, with gaps of up to about six hours, so a story from the morning can be a build or two away. Look at when the last run finished before debugging.
- A feed that returns 403 to a direct request from a laptop can still work from the build. Judge a source by its status on the app's Sources page, not by a local `curl`.

## Font and runtime asset validation

Treat these as required checks after every shell install:

```text
Open Sans is loaded from vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2.
vendor/fonts/open-sans/OFL.txt is present.
vendor/fonts/Jost-wght.ttf is present for headings.
No Google Fonts, Adobe Fonts, jsDelivr, unpkg, cdnjs, or similar runtime static-asset CDN reference was introduced.
Application CSS inherits the shared font tokens instead of creating an unrelated body font stack.
```

## Plans

A plan for work that is not built yet goes in the repository's `plans/` folder. Delete it in the change that finishes the work. The repositories are public, so a plan holds no passwords, personal information or open security findings. The rule is in `marin-digital-standards/product-design/plans.md`.

## Boundaries

This skill doesn't redesign an app or add features — that's a build task for `marin-app-builder` or the app's own maintainer. It doesn't change the shared layers; if a needed fix isn't in `marin-ui` or the shell yet, fix it there first (see their `AGENTS.md`), release the shell, and then run this skill against the app, not patch around the gap inside one app. It doesn't decide whether an app should be deprecated or archived — that's an ownership decision, report the drift and let the owner decide. It doesn't do a deep security pass (CSP specifics, a genuine new exception) — that's `security-review`; this skill only checks that `security.json` still matches reality and the required files/sections still exist.

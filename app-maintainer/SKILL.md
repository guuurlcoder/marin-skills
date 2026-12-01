---
name: app-maintainer
summary: Bring an existing MarinOS app up to date with the current marin-ui bundle and platform standards, and report what still needs manual attention.
description: Use this skill when asked to upgrade a Marin app to the latest marin-ui, check a repo for platform drift, fix an out-of-date shared bundle, or bring an app up to current MarinOS standards — as opposed to marin-app-builder, which builds a new app or reviews one being built for the first time.
---

# App maintainer

## Purpose

Keep an already-built MarinOS app aligned with the platform it was built on, instead of letting it drift until a rebuild is the only option. This skill is the maintenance counterpart to `marin-app-builder`: that skill governs a build's first pass, this one governs every pass after.

## Before maintaining, consult

- The app's own `marin.yml` — its recorded `platform.marin-ui` and `platform.template` versions are the starting point for "how far behind is this app," not a guess or a diff of every file.
- [`marin-ui/CHANGELOG.md`](https://github.com/marincountygov/marin-ui/blob/main/CHANGELOG.md) — read every entry between the app's recorded version and the current `BRAND_VERSION`, not just the latest one. Each entry states why the change was made and what it affects.
- [`marin-ui/docs/components.md`](https://github.com/marincountygov/marin-ui/blob/main/docs/components.md) — the current state of any pattern the changelog touched, to check whether the app's own markup needs a matching update beyond the file copy.
- [`marin-digital-standards/product-design/runtime-dependencies.md`](https://github.com/marincountygov/marin-digital-standards/blob/main/product-design/runtime-dependencies.md) — the local-first rule for fonts and static UI assets.
- The app's own `AGENTS.md` — repo-specific notes an agent should know before editing (standing holds on committing, non-standard structure, etc.).
- [`marin-digital-standards/security`](https://github.com/marincountygov/marin-digital-standards/tree/main/security) — the security standard, for whether the app's recorded profile/exceptions still fit if its purpose or data handling has changed since the last review.

## Maintenance workflow

1. Compare the app's `marin.yml`/`BRAND_VERSION` against `marin-ui`'s current `BRAND_VERSION`. If they already match, there's nothing to sync — move to step 5 to check for drift that isn't captured by version number alone (e.g. a pattern the app never adopted).
2. Read the `marin-ui/CHANGELOG.md` entries between those two versions. Note which changes are pure file-copy (CSS/JS fixes, new generic behaviors) versus which require a matching HTML change in the consumer (a renamed class, a new required data attribute, a markup pattern change like the About/Home nav standardization).
3. Run `marin-ui/scripts/sync-consumer.sh ../<repo>` to update the vendored `shared/app-brand.css`, `shared/app-shell.js`, `vendor/`, and `BRAND_VERSION`. This is always safe — it's a file copy, not a merge.
4. For each changelog entry that requires a markup change, apply it to the app's HTML directly (don't leave the app on old markup with new shared files — that's a broken hybrid state, not a completed sync). Update the app's `marin.yml` `platform.marin-ui` field to match. When the current bundle includes a font or asset change, verify the copied files include `vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2`, `vendor/fonts/open-sans/OFL.txt`, and the local Jost file.
5. Check for drift the version number doesn't capture: a component built before a now-standard pattern existed (e.g. a hand-written dropdown before `.menu` existed), a nav that doesn't match the current "About/Home/Updates" standard in `marin-ui/docs/components.md`, missing local font assets, external font/CDN asset calls, or content sitting in the default view that current guidance says belongs in About; a set of documents without the one left navigation, a previous and next link or a list page of cards built from its data (`marin-ui/docs/components.md`, "Document set outline" and "Document set landing page"); a set whose data defines terms but has no glossary page built from them (`marin-ui/docs/components.md`, "Document set glossary"); a search of document text whose results are only headings (see "Search results that show where the words are").
6. Check the app's Lighthouse accessibility score in `marin-os`'s `data/lighthouse.json` (shown in its Accessibility section) after a release; the weekly workflow refreshes it, or run "Lighthouse accessibility" from marin-os's Actions tab. A new failing audit means a regression to fix, not a score to explain away.
   After an App Shell upgrade, also run `vendor/marinos/audit-a11y.py . --fail`, keep it in the app's `scripts/check.sh`, and look at the app loading on a phone width: an app whose people read messages in `#app-status-message` writes that element in its HTML (2.11.0 and later), and a block that data fills with content after it carries `data-loading` (2.12.0 and later).
7. Run `scripts/check-marinos-font-policy.sh` from this repo and `node marin-os/scripts/check-security.js .` against the app when available, then manually verify against the review checklist in `marin-app-builder/SKILL.md` before considering the app current.
8. Check third-party code and hosts the app carries: every vendored library (for example `vendor/chart.min.js`, `vendor/leaflet/`) has its license and an entry in `THIRD_PARTY_NOTICES.md`, and every external host in `security.json`'s CSP (for example a map tile server) is still used, still recorded in the decision log, and still described in the app's security information.
9. Check for security-relevant drift the checker can't see from file presence alone: has the app started collecting data, accepting uploads, or calling a new external API since `security.json` was last reviewed? If so, `data`/`externalDataSources`/`publicSecurity` are stale, not just unsynced — update them and bump `review.lastReviewed`, or flag it for the owner rather than silently leaving an inaccurate declaration in place. Route anything beyond that (a genuine new exception, a CSP change) to `security-review`.
10. Report what was synced automatically, what markup was updated to match, and what's left for a human to decide (a genuine design choice, a missing owner, a repo under a commit hold).

## Apps that fetch news or feeds

For an app that collects items from outside sources on a schedule (`marin-mentions` is the example; its README has the evidence), check these before concluding a story was missed:

- Is the item already in the published `data.json`, and under which monitor or filter? A story can be present but matched only by a broad monitor.
- Google News search returns at most 100 items per query, ranked by relevance, not strictly newest first, so a broad query can push a story out. Prefer narrower queries and rely on the merge with the 60-day history.
- Repeats of one story (the same headline on the same day from an outlet and a syndicator such as Yahoo) are merged into one item by design.
- Scheduled GitHub builds run every few hours in practice, with gaps of up to about six hours, so a story from the morning can be a build or two away. Look at when the last run finished before debugging.
- A feed that returns 403 to a direct request from a laptop can still work from the build. Judge a source by its status on the app's Sources page, not by a local `curl`.

## Font and runtime asset validation

For a MarinOS app that uses the shared bundle, treat these as required post-sync checks:

```text
Open Sans is loaded from vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2.
vendor/fonts/open-sans/OFL.txt is present.
Jost remains a local heading/display font when provided by the bundle.
No Google Fonts, Adobe Fonts, jsDelivr, unpkg, cdnjs, or similar runtime static-asset CDN reference was introduced.
Application CSS inherits the shared font tokens instead of creating an unrelated body font stack.
```

## Plans

A plan for work that is not built yet goes in the repository's `plans/` folder. Delete it in the change that finishes the work. The repositories are public, so a plan holds no passwords, personal information or open security findings. The rule is in `marin-digital-standards/product-design/plans.md`.

## Boundaries

This skill doesn't redesign an app or add features — that's a build task for `marin-app-builder` or the app's own maintainer. It doesn't touch `marin-ui` itself; if a needed fix isn't in `marin-ui` yet, that's a signal to fix `marin-ui` first (see `marin-ui/AGENTS.md`) and then run this skill against the consumer, not to patch around the gap inside one app. It doesn't decide whether an app should be deprecated or archived — that's an ownership decision, report the drift and let the owner decide. It doesn't do a deep security pass (CSP specifics, a genuine new exception) — that's `security-review`; this skill only checks that `security.json` still matches reality and the required files/sections still exist.

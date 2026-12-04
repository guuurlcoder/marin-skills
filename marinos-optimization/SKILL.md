---
name: marinos-optimization
summary: Measure and improve how fast a MarinOS page loads and how still it stays, with the method and rules that took most apps to 99–100 on PageSpeed.
description: Use this skill after a task that changes how a MarinOS app page loads, draws, fetches data or lays out (pages, scripts, data files, lists, filters, fonts, images), and whenever an app's PageSpeed performance, layout shift or weekly Lighthouse score needs improving or has dropped. It is the measuring and diagnosing method; the rules it applies live in marin-digital-standards, marin-ui and marin-app-shell.
---

# MarinOS optimization

## Purpose

Find what is slowing a page down or moving it around, fix the cause in the right layer, and prove the change with a measurement that PageSpeed will agree with. The scores and timings below come from the Marin work of December 2026 (Meeting Meter 53 to 100, Magic 89 to 100, Anonymizer 98 to 100 on PageSpeed; Mentions 67 to 95).

## Before you start

- The rules: `marin-digital-standards/product-design/loading.md` (what a page must do) and `marin-ui/docs/components.md` ("Long lists: Show more", "Large data: the first items in the page", "Libraries load when they are used").
- The shell's checks: `python3 vendor/marinos/audit-a11y.py . --fail` lists problems and notes blocking scripts (App Shell 2.12.3 and later).
- The weekly scores and what they mean: `marin-os` `#quality` (accessibility, best practices, SEO, performance, layout shift, all on a phone).

## 1. Measure the way PageSpeed does

1. **Read the saved report, not a local run.** Ask for the address of a finished report (`https://pagespeed.web.dev/analysis/<app>/<code>?form_factor=mobile`; the address that starts a test has no results). Read it with `python3 -I marinos-optimization/read-pagespeed-report.py '<address>'`: scores, the five timings, the largest-paint element and its parts, what blocks the page, the biggest files, long tasks and page size. PageSpeed estimates a slow phone. A local Lighthouse run can score a page 20 points higher (Mentions: 90 locally, 67 on the report).
2. **Lighthouse on your own machine is for before and after.** Serve the app with gzip and a 10 minute cache (as GitHub Pages does), run `npx lighthouse@13 <url> --only-categories=performance --chrome-flags="--headless=new"` (needs Node 22.19 or newer), run the old and the new version side by side, three times each. A page behind a sign-in is tested this way, on a copy with the sign-in screen left out.
3. **Time it slowed down.** With Playwright, `Network.emulateNetworkConditions` (1.6 Mbps, 150 ms) and `Emulation.setCPUThrottlingRate` (4x), then the time to the first real content and the largest-paint entries. A change that does not show here has not helped.
4. **Count things.** Page elements with real data (`document.querySelectorAll('*').length`; under about 2,000 is healthy, Mentions had 168,000), the real row count behind a list (Software asked for 1,000 and has 111), and the transferred size of each data file.
5. **The weekly scan is the verdict.** Run "Lighthouse accessibility" in `marin-os` (Actions, Run workflow; `-f app=<id>` for one app) after the change is deployed, and wait for the app's own deploy to finish first.

## 2. Diagnose in this order

| Look at | A finding means | Fix |
| --- | --- | --- |
| Largest-paint element and its parts | If it is text drawn by script, the page waits for data | Put the first items in the page when it is built; show the controls before the data |
| Render-blocking files | A script in the head with no `defer`, or a library the first screen does not need | `defer` it, or fetch it when its feature is used |
| Biggest files | A library most visitors never use (Excel reader, map, generator), or a data file of megabytes | Load it on use; draw a first view from the page itself |
| Long tasks and page size | A list drawn in full, hidden menus on every card | Draw 100 and "Show more"; write a card's detail when it is opened |
| Layout shift | Content that arrives late pushes what is on screen | Reserve the space; check the shell's reserved columns; avoid a visible status line |
| Images | Other sites' full-size photos | Do not send them to phones |
| A tab page that loads a table (Quality, Projects, Tech) | The weekly scan and PageSpeed test only the home page, so a tab page can shift at 0.2 with no score showing it | Run Lighthouse on `/#tab` yourself; put the status line below the tabs; put `data-loading` on the table's wrapper and remove it when the data is in or has failed (Marin OS: Accessibility 0.438 → 0.028, Tech 0.382 → 0.025, Projects 0.105 → 0.029); hold a short note under the table until the rows are in |

## 3. Rules the work taught

- **A first view must not depend on a download.** A small preview file fetched before the big one still scored 67 to 69: PageSpeed's estimate counted the first cards as waiting for the big file. Cards written into the page at build time scored 95 on PageSpeed on a phone (largest paint 1.8 seconds, layout shift 0) and 100 on a computer.
- **Do not redraw what is already right.** The browser counts an element drawn again as a new largest paint, so first items written into the page and then replaced when the data arrives score as if they had waited for the data. Check with a `largest-contentful-paint` PerformanceObserver (in Playwright, with the slow network and CPU settings above): one candidate early is right, a second one when the data lands is the problem. Keep the nodes that match and replace only what differs. A local Lighthouse run on the live site showed it (Mentions 72–74 live, high 90s once the first card stays).
- **Hold what needs all the data** (filters, counts, Select all, Copy, charts) with `inert` and a line saying so, until the full data is in. Never answer from part of it.
- **Preloads can hurt.** Preloading the catalog and filters files helped a little; preloading 19 script modules made Marin Learn slower. Measure each one separately.
- **Real content at first paint exposes shifts that were hidden** (the Filters button's column, a late font). Fix those in the shell, not the app.
- **Do not assume sizes.** Count rows and bytes before building a pattern for them.
- **Saved sample data must be dated today when the default filter is a recent time window.** A browser test that loads a saved data file for an app whose default filter is "Past 24 hours" or "Past week" moves the file's dates up so the newest item is now; otherwise the first view is empty and the test passes or fails by date (Marin Mentions: `tests/browser_filters.py`).
- **Tests run under the app's own CSP**: use locator waits, not string `wait_for_function` where the page forbids it, and have a test confirm a library is not requested until its feature is used (wait for the library itself with `page.expect_response`, not for an element that is already in the page; Marin Mentions: `tests/browser_filters.py`).

## 4. Put what you learn where it belongs

Every optimization or better rule goes to its shared home in the same session (see the memory rule "fold optimizations into shared layers"): a behavior or layout fix in `marin-app-shell` (and a release, then a tag after the merge); the pattern in `marin-ui/docs/components.md`; a repeatable check in the shell's audit; the requirement in `marin-digital-standards`; agent guidance in the `marin-skills` skill that owns it; starter guidance in `marin-app-template`. Say which you updated.

## 5. Report

Give measured numbers, not hopes: the old and new score, largest paint and layout shift from the same method, and what the weekly scan will confirm. Say plainly what you could not measure (a local score is not a PageSpeed score), and what is still below 100 and why.

## Boundaries

This skill measures and diagnoses; it does not own the standards, the components or the shell. For a deeper pass on one dimension use `accessibility-review` (accessibility), `marinos-font-policy` (fonts and runtime assets) or `security-review` (CSP). For building or upgrading an app use `marin-app-builder` or `app-maintainer`.

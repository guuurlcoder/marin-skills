# MarinOS Optimization Skill

A reusable AI Skill for measuring and improving how fast a MarinOS page loads and how still it stays, using the method behind the December 2026 speed work, which took most apps to 99–100 on PageSpeed.

Use it at the end of any task that changes how an app page loads, draws, fetches data or lays out, and whenever an app's performance or layout shift score needs work. It works with `marin-app-builder` (new apps), `app-maintainer` (existing apps) and `quality-assurance` (launch checks).

## Files

- `SKILL.md` — how to measure like PageSpeed, what to look at in what order, the rules the work taught, where to put what you learn, and how to report.
- `read-pagespeed-report.py` — reads a saved PageSpeed report address and prints the scores, timings, largest-paint element, blocking files, biggest files, long tasks and page size. Needs Python 3 and `curl`; no key, no browser.

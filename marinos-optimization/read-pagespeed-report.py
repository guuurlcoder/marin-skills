#!/usr/bin/env python3
"""Read a saved PageSpeed Insights report and print what matters for speed.

    python3 -I read-pagespeed-report.py 'https://pagespeed.web.dev/analysis/https-marincountygov-github-io-marin-docs/9wjclfq53zgbc7ntoq1zqc?form_factor=mobile'

Use the address of a finished report (it has a code after the app's name). The address that starts a new test (`analysis?url=...`) has
no results in it. The report page carries its whole result as data, so no browser and no PageSpeed key are needed. Prints, for the phone
and the desktop test: the scores, the five timings, the largest-paint element and its parts, what blocks the page, the biggest files,
the long tasks and the size of the page. Standard library only.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys


def fetch(url: str) -> str:
    # curl uses the system's trusted certificates; Python's own store is often empty on a Mac. Certificate checking stays on.
    done = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A", "Mozilla/5.0 (read-pagespeed-report)", url],
                          capture_output=True, text=True, errors="replace")
    if done.returncode != 0:
        raise SystemExit(f"Could not fetch the report: {done.stderr.strip()}")
    return done.stdout


def reports(html: str):
    """Every Lighthouse result inside the page's data."""
    found = []

    def walk(value):
        if isinstance(value, str):
            if '"audits"' in value and '"categories"' in value:
                try:
                    walk(json.loads(value))
                except ValueError:
                    pass
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            if "audits" in value and "categories" in value:
                found.append(value)
            else:
                for item in value.values():
                    walk(item)

    for match in re.finditer(r"AF_initDataCallback\(\{.*?data:(.*?), sideChannel: \{.*?\}\}\);</script>", html, re.S):
        try:
            walk(json.loads(match.group(1)))
        except ValueError:
            continue
    seen, unique = set(), []
    for report in found:
        key = report.get("configSettings", {}).get("formFactor")
        if key not in seen:
            seen.add(key)
            unique.append(report)
    return unique


def short(url: str, width: int = 70) -> str:
    return re.sub(r"^https?://[^/]+", "", url)[:width]


def show(report: dict) -> None:
    audits = report["audits"]
    form = report.get("configSettings", {}).get("formFactor", "?")
    scores = {name: round(category["score"] * 100) for name, category in report["categories"].items() if category.get("score") is not None}
    print(f"== {form}: {report.get('finalDisplayedUrl')}  ({report.get('fetchTime', '')[:16]} UTC)")
    print("   scores:", scores)
    metrics = {"first-contentful-paint": "FCP", "largest-contentful-paint": "LCP", "total-blocking-time": "TBT", "cumulative-layout-shift": "CLS", "speed-index": "Speed index"}
    print("   timings:", {label: audits[key]["displayValue"].replace("\xa0", " ") for key, label in metrics.items() if key in audits})
    lcp = audits.get("lcp-breakdown-insight", {}).get("details", {}).get("items", [])
    for item in lcp:
        if item.get("type") == "table":
            print("   LCP parts:", [(row.get("subpart"), round(row.get("duration", 0))) for row in item["items"]])
        if item.get("type") == "node":
            print("   LCP element:", item.get("selector", "")[:110])
    blocking = audits.get("render-blocking-insight", {})
    if blocking.get("score") not in (None, 1):
        print("   blocks the page:", [(short(i["url"], 45), round(i.get("wastedMs", 0))) for i in blocking.get("details", {}).get("items", [])][:6])
    requests = audits.get("network-requests", {}).get("details", {}).get("items", [])
    big = sorted(requests, key=lambda i: -(i.get("transferSize") or 0))[:5]
    print("   biggest files:", [((i.get("transferSize") or 0) // 1024, short(i["url"], 45), round(i.get("networkEndTime", 0))) for i in big])
    print("   total transferred:", sum(i.get("transferSize") or 0 for i in requests) // 1024, "KB in", len(requests), "requests")
    tasks = audits.get("long-tasks", {}).get("details", {}).get("items", [])
    if tasks:
        print("   long tasks:", [(short(t["url"], 35), round(t["duration"]), round(t["startTime"])) for t in tasks][:5])
    dom = audits.get("dom-size-insight", {}).get("details", {}).get("items", [])
    if dom and isinstance(dom[0].get("value"), dict):
        print("   page elements:", dom[0]["value"].get("value"))
    print()


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    status = 0
    for url in sys.argv[1:]:
        found = reports(fetch(url))
        if not found:
            print(f"No results in {url}. Use the address of a finished report (with a code after the app name), not the one that starts a test.")
            status = 1
            continue
        for report in found:
            show(report)
    return status


if __name__ == "__main__":
    sys.exit(main())

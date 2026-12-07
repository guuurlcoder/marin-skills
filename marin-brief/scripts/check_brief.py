"""Check a Marin brief before it is built.

Standard library only. Usage: python3 check_brief.py brief.md
Exit code 1 if there are errors. Warnings are things to look at.

Checks: word count (target 900 or fewer, excluding Sources and the "About this
draft" box), reading grade by section (Flesch-Kincaid, target 8 or lower; acronyms
score low, so treat it as a guide), em and en dashes, curly quotes, emoji, banned
words, acronyms not spelled out at first use, source count and type, required
sections, and the Marin Learn Note limits the brief shares (title, short
description, Overview, Key terms, Questions to ask, Sources).
"""
import re
import sys

BANNED = ["delve", "landscape", "robust", "leverage", "seamless", "streamline", "empower", "unlock",
          "elevate", "game-changer", "cutting-edge", "crucial", "it's important to note", "in today's world",
          "navigate the", "utilize", "facilitate", "prior to", "in order to", "should consider", "we recommend",
          "best practice"]
REQUIRED = ["Overview", "How it works", "What California law requires", "Key terms", "Questions to ask", "Sources"]
GOV = re.compile(r"https://[^/]*(\.gov|\.ca\.gov|\.ca\.us|leginfo\.legislature\.ca\.gov|\.mil)(/|$)")
KNOWN = {"CA", "US", "U.S", "PDF", "URL", "ID", "AM", "PM", "OK"}


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:es|ed|e)$", "", w)
    return max(1, len(re.findall(r"[aeiouy]+", w)))


def grade(text):
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if re.search(r"[A-Za-z]", s)]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", text)
    if not sents or not words:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59


def section(body, name):
    m = re.search(rf"^## {re.escape(name)}\s*\n(.*?)(?=^## |\Z)", body, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def learn_limits(raw, body, errors, warnings):
    """Limits shared with Marin Learn Notes (marin-digital-standards/content-design/learning-content.md)."""
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', raw.split("\n---", 1)[0], flags=re.M)) if raw.startswith("---") else {}
    title = meta.get("title", "")
    if len(title) > 60:
        errors.append(f"Title is {len(title)} characters (limit 60)")
    if re.search(r"\b101\b", title):
        errors.append('Title uses "101". Name the topic only, as a Learn Note does.')
    if len(meta.get("short_description", "")) > 120:
        errors.append(f"Short description is {len(meta['short_description'])} characters (limit 120)")
    overview = re.sub(r"\s+", " ", section(body, "Overview"))
    if len(overview) > 600:
        errors.append(f"Overview is {len(overview)} characters (limit 600)")
    rows = [r for r in re.findall(r"^\|(.+)\|\s*$", section(body, "Key terms"), flags=re.M)
            if not re.fullmatch(r"[\s:|-]+", r)][1:]
    if not 6 <= len(rows) <= 10:
        warnings.append(f"{len(rows)} key terms (Learn range 6 to 10)")
    for r in rows:
        term, _, meaning = (c.strip() for c in r.partition("|"))
        if len(term) > 50 or len(meaning) > 120:
            warnings.append(f'Key term "{term}" is over the limit (term 50, definition 120 characters)')
    qs = re.findall(r"^\d+\. (.+)$", section(body, "Questions to ask"), flags=re.M)
    if not 5 <= len(qs) <= 8:
        warnings.append(f"{len(qs)} questions to ask (Learn range 5 to 8)")
    for q in qs:
        if len(q) > 150:
            warnings.append(f"Question over 150 characters: {q[:50]}...")


def main(path):
    raw = open(path, encoding="utf-8").read()
    body = raw.split("\n---", 1)[1] if raw.startswith("---") else raw
    errors, warnings = [], []
    sources = body[body.find("## Sources"):] if "## Sources" in body else ""
    main_text = body[:body.find("## Sources")] if sources else body
    main_text = "\n".join(l for l in main_text.splitlines() if not l.startswith(">"))  # skip the reviewer box
    plain = re.sub(r"^```.*$", "", main_text, flags=re.M)
    plain = re.sub(r"^[>|#\-\d. ]+", "", plain, flags=re.M).replace("|", ". ").replace("+ ", "")

    words = len(re.findall(r"\b\w[\w'$%.,-]*", plain))
    info = [f"Word count (excluding Sources): {words} (target 900 or fewer)"]
    if words > 1000:
        errors.append(info.pop())

    learn_limits(raw, body, errors, warnings)
    for name in REQUIRED:
        if f"## {name}" not in body and f"### {name}" not in body:
            errors.append(f"Missing section: {name}")

    if re.search("[–—]", raw):
        errors.append("Em or en dash found. Use a hyphen, comma, or period.")
    if re.search("[‘’“”]", raw):
        errors.append("Curly quotes found. Use straight quotes.")
    if re.search("[\U0001F300-\U0001FAFF☀-➿]", raw):
        errors.append("Emoji found.")
    low = main_text.lower()
    for b in BANNED:
        if b in low:
            errors.append(f'Banned or advice word: "{b}"')

    seen = set()
    no_title = "\n".join(l for l in main_text.splitlines() if not l.startswith("# "))
    for m in re.finditer(r"\b([A-Z]{2,6})s?\b", no_title):
        ac = m.group(1)
        if ac in seen or ac in KNOWN:
            continue
        seen.add(ac)
        before = no_title[max(0, m.start() - 2):m.start()]
        if "(" not in before:
            warnings.append(f"Acronym {ac}: first use is not in parentheses after its full name. Spell it out.")

    for sec in re.split(r"\n## ", main_text)[1:]:
        title, _, txt = sec.partition("\n")
        txt = re.sub(r"^```.*$", "", txt, flags=re.M)
        txt = re.sub(r"^[>|\-\d. +]+", "", txt, flags=re.M).replace("|", ". ")
        g = grade(txt)
        if g > 8.5:
            warnings.append(f"Reading grade {g:.1f} in '{title.strip()}' (target 8 or lower)")

    urls = re.findall(r"https://\S+", sources)
    if len(urls) > 5:
        errors.append(f"{len(urls)} sources (limit 5)")
    elif len(urls) < 3:
        warnings.append(f"{len(urls)} sources (target 3 to 5)")
    for u in urls:
        if not GOV.search(u):
            warnings.append(f"Non-government source, confirm it is neutral and needed: {u}")

    if not re.search(r"^```(steps|cards|allow)", main_text, flags=re.M):
        warnings.append("No diagrams. Use steps, cards, or allow where a reader would otherwise read a list.")

    for i in info:
        print("INFO   ", i)
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARN   ", w)
    print(f"\n{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

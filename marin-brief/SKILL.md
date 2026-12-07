---
name: marin-brief
summary: Turn a topic into a short, factual, sourced briefing note for County leaders, delivered as a Word working draft for comments.
description: Use this skill when someone gives a topic and asks for a brief, briefing note, backgrounder, explainer, or primer for County leaders, such as a technology, a law, a program type, or a procurement category. Also use it to update a briefing note. It produces a 2 to 3 page, neutral, fact-checked Word document with diagrams, laid out like a Marin Learn Note, that readers comment on. It is not for advocacy pieces, recommendations, or published Marin Learn courses (use marin-learn-content for those).
---

# Marin briefing note

## Purpose

A briefing note helps a busy County leader understand a topic fast: what it is, how it works, the rules that apply in California, and the official Marin County context. It is factual and neutral. It does not recommend, argue, or apply the topic to a decision unless the requester asks for that.

It is a **working draft for discussion**, not an official County document. It goes out as a Word file so readers can add comments and questions in the margin. It has no County logo or seal.

It shares its format with a **Marin Learn Note** (title, short description, Overview, Key terms, Questions to ask, Sources, and their limits), so a briefing note can later become a Learn course through `marin-learn-content`.

**This skill is the workflow.** Writing rules are canonical in [`marin-digital-standards/content-design`](https://github.com/marincountygov/marin-digital-standards/tree/main/content-design) (`plain-language.md`, `voice-and-tone.md`, `inclusive-language.md`, `learning-content.md`). Brand and document accessibility are in `brand/` and `accessibility/documents.md`.

## What a briefing note is, and is not

| A briefing note is | A briefing note is not |
|---|---|
| What the topic is and how it works | A recommendation or a plan |
| The California rules that apply, from the law and state guidance | Advocacy, opinion, or "pros and cons" from interest groups |
| Official Marin County context: adopted policies, ordinances, programs, Board actions | Lawsuits, complaints, news controversies, or a department's track record |
| A working draft in Word, 2 to 3 pages, about 900 words or fewer, with diagrams | An official County document, a research report, or a "101" |

If the requester wants application, history, or controversy, write it as a separate memo, not in the briefing note.

## Hard rules

- **Facts only, from sources you read.** Never invent a fact, number, quote, or citation. If a source cannot be read, leave it out and say so to the owner.
- **Source order:** (1) the law itself (California code, federal code), (2) state and federal agency guidance and audits (Attorney General, State Auditor, federal agencies), (3) official Marin County documents (policies, ordinances, Board reports, department pages), (4) neutral reference material for how something works. Do not use advocacy groups, vendors, or news as sources unless the owner asks. If you must, label them.
- **Marin context is descriptive.** Say what the official document says ("The policy states that..."). No judgment words, no comparisons between the policy and practice.
- **Recommendations stay out.** The only non-factual section allowed is "Questions to ask," and it must be phrased as neutral questions.
- **Not official.** No County logo, seal, or letterhead. The status line says "Working draft for discussion. Not an official County of Marin document."
- **Grade 8 or lower.** Short sentences, active voice, sentence case headings, acronyms spelled out at first use.
- **No em or en dashes, straight quotes, no emoji.**
- **Precision over simplicity on legal points.** Keep words like "knowingly," "as law allows," or "if they have one" when the law has them.

## Step 1: Intake

From the request, or by asking:

1. **Topic** and the one sentence the reader should walk away with.
2. **Reader** (for example an assistant county executive) and **what it is for** (awareness, a procurement, a Board item).
3. **Any must-answer questions.**

If the requester is not available, build the standard note and put what you need to know in the "About this draft" box.

## Step 2: Sources

Collect 3 to 5 sources following the source order above, and read each one in full. For Marin context, look for the County's own published policy or ordinance on the topic.

Keep a **sources log** next to the note: each source, how it was read, and a claim map tying every claim to a source and section. Mark the "Questions to ask" section as framing.

## Step 3: Write

Copy `templates/brief-template.md`. Keep this order and these limits. Sections marked "Learn" use the Marin Learn Note name and limit from `learning-content.md`.

| Section | Holds | Limit |
|---|---|---|
| Title (Learn) | The topic only. No "101." | 60 characters |
| Short description (Learn) | One sentence | 120 characters |
| About this draft | A box asking for comments, and what you need to know from readers | 3 bullets |
| Overview (Learn) | What the topic is and the main rules, in short sentences | 600 characters |
| How it works | A `steps` diagram, a `cards` diagram if there are types or uses, one key number | 2 diagrams, 60 words of text |
| What California law requires | One intro sentence, a `cards` diagram of the main rules, an `allow` diagram if the law limits who or what | 2 diagrams, 120 words of text |
| In Marin County | What the County's official documents say | 5 bullets |
| Key terms (Learn) | A two-column table | 6 to 10 terms; term 50, definition 120 characters |
| Questions to ask (Learn) | Neutral questions a leader can ask | 5 to 8, 150 characters each |
| Sources (Learn) | Numbered: publisher, title, date, URL | 3 to 5 |

The Learn sections that argue or prescribe (Why it matters, Problem, Solution, User stories, Do's and don'ts, Checklist, Mantras) are left out, because a briefing note is neutral. Add them only when the note becomes a Learn course.

Diagrams are fenced blocks in the Markdown. In Word they become editable tables in the County palette, with a numbered figure caption:

````text
```steps Figure title
Step name | 20 words or fewer
```
```cards Figure title
Card heading | 20 words or fewer
```
```allow Figure title
+ allowed item
- not allowed item
```
````

Use a diagram wherever a reader would otherwise read a list of steps, types, rules, or allowed and not allowed. Do not repeat the same content as both a diagram and a list.

## Step 4: Check

1. Run `python3 scripts/check_brief.py note.md`. It reports word count, reading grade by section, the Learn limits, dashes, curly quotes, banned words, acronyms not spelled out, and non-government sources. Fix every error.
2. **Independent fact-check.** Give a fresh reviewer (a person, or two separate AI agents) the note, the sources log, and the prompt in `templates/fact-check-prompt.md`. One checks the law and government claims, the other checks the Marin context and every number. Each must re-read the sources, not trust the log.
3. Verify every finding against the source yourself before changing the note. A reviewer's report is not proof.

## Step 5: Build and deliver

1. Build the Word working draft (the default deliverable):

   ```bash
   python3 scripts/build_docx.py note.md "YY.MM.DD Topic - Briefing note (draft).docx"
   ```

   It uses Arial (the brand font for routine documents), real heading styles, real lists, tables with header rows, figure captions, the title and language in file properties, and page X of Y in the footer. No logo.
2. If Word or LibreOffice is available, open it and look at every page: no heading alone at a page bottom, no diagram table split across pages, captions above their figures.
3. Only if someone asks for a fixed copy, build a PDF: `python3 scripts/build_brief.py note.md out.pdf --ui path/to/marin-ui` (needs Chrome; uses Open Sans and Jost from `marin-ui`; no logo). On a Mac, `swift scripts/render_pages.swift out.pdf outdir` renders the pages to PNG.
4. Save notes in a private folder, not in this repo. A note can become a public Marin Learn course later through `marin-learn-content`.
5. Send the owner the Word file and the sources log. When comments come back, update the Markdown, bump the version, and rebuild.

## Related

- `marin-learn-content`: published courses (Notes, decks, quizzes).
- `plain-language-review`, `inclusive-language-review`, `accessibility-review`: deeper reviews.
- `marin-prompt`: Copilot prompts for staff documents, decks, and images.

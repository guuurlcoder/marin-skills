---
name: marin-explainer
summary: Draft a short, sourced explainer (backgrounder) on one topic for a County leader.
description: Use this skill when a County leader asks to "learn about," "get a backgrounder on," or "get a 101 on" a topic, such as a technology, a law, a vendor category, or a policy area, and the answer should be a short private brief rather than a public Marin Learn course. Also use it to update an explainer after the leader adds questions.
---

# Marin explainer

## Purpose

Turn a leader's topic request into a short, sourced, easy-to-read brief they can act on. An explainer is a private cousin of a Marin Learn Note: same voice, same source rules, a lighter structure, and delivered as a Word document.

**This skill is the workflow. The rules live elsewhere.** Writing and source rules are canonical in [`marin-digital-standards/content-design/learning-content.md`](https://github.com/marincountygov/marin-digital-standards/blob/main/content-design/learning-content.md), `plain-language.md`, `voice-and-tone.md`, and `inclusive-language.md`. Document accessibility is in `marin-digital-standards/accessibility/documents.md`. Read those first.

## Explainer or Marin Learn course?

| Question | If yes |
|---|---|
| Is the topic sensitive (enforcement, surveillance, personnel, litigation, a named department's record)? | Explainer, private. |
| Is it written for one leader's decision? | Explainer, private. |
| Is it general, evergreen, and useful to any County staff member? | Start as an explainer, then propose a Marin Learn course with `marin-learn-content`. |

When unsure, keep it private. Moving private content to public later is easy. The reverse is not.

## Hard rules

- **Never invent** a fact, number, quote, citation, or example. Use only sources you have read. If a page cannot be read, leave it out and say so.
- **No general assumptions.** Do not say "many," "often," or "most" unless a source says so.
- **Label advocacy sources.** If a source argues for or against the topic, say so in the brief and attribute its claims ("EFF reports that...").
- **Name the requester's context, not their politics.** When public records describe a County department, report them neutrally, cite them, and flag the section for the owner's judgment before sending.
- **Grade 6 to 8 reading level**, active voice, short sentences, sentence case headings.
- **No em or en dashes.** Hyphens only. Straight quotes.
- **Spell out every acronym** the first time it appears.
- Mark the document "Draft" until the owner approves it.

## Step 1: Intake

Ask the requester, or answer from the conversation:

1. **What decision or task is this for?** (An RFP, a board item, a meeting, general awareness.)
2. **What questions do you already have?**
3. **How deep?** Pick one:
   - **Level 1, baseline (2 to 4 pages).** What it is, why it matters, the rules, questions to ask, a checklist. Default.
   - **Level 2, decision support (4 to 8 pages).** Level 1 plus options compared, peer examples, and risks.
   - **Level 3, research.** Out of scope for an explainer. Scope it as separate work.
4. **Who else will read it, and can it be shared?**

If the requester is not available, build Level 1 and end the brief with a "What would you like added?" section.

## Step 2: Sources

Collect 3 to 5 sources and read each one in full. Use this order:

1. **Primary law and regulation:** state code (leginfo.legislature.ca.gov), federal code, agency rules.
2. **Government guidance and audits:** California State Auditor, Attorney General bulletins, federal agencies (GSA, NIST, DOJ), other counties.
3. **Nonprofit and research groups:** for example the Brennan Center, RAND, EFF, the ACLU, Code for America. Label advocacy groups as such.
4. **Open reference:** Wikipedia, for how something works only. Never as the only source for a number or a legal claim.

Prefer open and public-domain sources so the brief can be shared without copyright issues. Do not use paywalled news or vendor marketing as a source. Vendor pages may inform the questions to ask, never the facts.

Keep a **sources log** next to the draft: each source, whether it loaded fully, and a claim map that ties each claim to its source. Mark your own framing as framing.

## Step 3: Draft

Use these sections in this order. Section names and limits follow the Marin Learn Note (`learning-content.md`), adapted for a private brief.

| Section | Holds | Target |
|---|---|---|
| Title | "[Topic] 101: [plain name]" | 60 characters |
| Short description | One sentence | 120 characters |
| Prepared for / by / date / status | One line | - |
| Overview | What it is and how it works | 600 characters |
| Why it matters | Benefits and risks, each sourced | 3 to 5 points |
| Problem | The gap or risk, no blame | 300 characters |
| Solution | How to close it, starts with an action | 300 characters |
| Topic section (optional, one) | What the law requires, or how it works in detail | 6 bullets max |
| Local context (optional) | What public sources say about Marin | 3 bullets max, flagged |
| Key terms | Words the reader will hear | 6 to 10 |
| Do's and don'ts | A two-column table of paired actions | 4 to 6 pairs |
| Questions to ask | Tilted to the requester's decision | 5 to 8 |
| Checklist | Statements to mark true | 5 to 8 |
| What this brief does not cover | Honest gaps | 1 to 3 sentences |
| What would you like added? | Next-version questions for the requester | 3 bullets |
| Sources | Numbered, title, publisher, date, URL | Up to 5 |

Drop Mantras and User stories from the Note structure. They do not help a decision-maker. Drop Examples unless the owner supplies them.

## Step 4: Check

Before you show the owner:

- Every claim is in the sources log. Every link works.
- Reading level is grade 8 or lower. Run it through a readability checker.
- No em or en dashes, no emoji, no "view" in link text.
- Acronyms are spelled out at first use.
- Advocacy sources are labeled.
- Local context section is neutral and flagged for the owner.
- Run `de-ai-ify` style checks: no "delve," "landscape," "robust," "leverage," "in today's world," "it's important to note," no rule-of-three filler, no closing summary that repeats the brief.

## Step 5: Deliver

1. Write the brief as Markdown (the source of truth).
2. Build the Word document with real headings, real lists, a header-row table, document title and language set in properties. (`scripts/md_to_docx.py` does this with the Python standard library: `python3 scripts/md_to_docx.py brief.md brief.docx`.)
3. Save it as `YY.MM.DD [Topic] 101 - Draft for [Name].docx` in the private explainers folder, not in a public repo.
4. Send the owner: the draft, the sources log, and the judgment calls (what you wrote vs. what came from sources, and anything sensitive).
5. After the requester answers "What would you like added?", run Steps 2 to 4 again and bump the version.

## Related

- `marin-learn-content`: when an explainer should become a public course.
- `plain-language-review` and `inclusive-language-review`: for the wording.
- `accessibility-review` (documents subskill): for the finished Word file.

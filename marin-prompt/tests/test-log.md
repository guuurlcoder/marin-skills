# Marin Prompt test log

All tests ran in Microsoft 365 Copilot Chat (work account, commercial data protection, "Auto" model) on December 4, 2026. Each run used a new chat. Inputs are in `inputs/`. All test content is made up.

## How we score a run

| Check | Pass when |
|---|---|
| Facts kept | No fact, number, date, or name added, dropped, or changed |
| Plain language | Main point first, short sentences, common words, no "shall" |
| Human voice | No banned words, no hype, no em or en dashes, no repeated closing summary |
| Inclusive language | People-first, no outdated terms |
| Accessibility | Descriptive link text, alt text, real headings and lists, no meaning by color alone |
| Brand | No invented logos or colors, palette and pairings followed |
| Flags | Unclear or missing items marked [CHECK], checklist is short and useful |

## Documents

| Run | Version | Input | What worked | What failed | Change made |
|---|---|---|---|---|---|
| 1 | 0.1 | Weed abatement notice | Deadline first, question headings, "shall" removed, hearing table, people-first accommodation, [CHECK] for missing link | Kept legal phrases verbatim ("pursuant to," "constitutes a public nuisance," "abate," "lien"); repeated the all-caps warning; accommodation still vague | Accuracy rule now keeps meaning, not wording; plain rewrites of legal phrases with an example; accommodation must say who, how, by when |
| 2 | 0.1 | AI champion email | All hype words removed, ask first | Raw URL as link text; headings in a short email; cut the one sentence of "why"; "contact us" with no contact; boilerplate approvals | Channel rules (email, letter, web); link format "Text (URL)"; keep one sentence of reason; every "contact us" needs a method; approvals only when likely, with why |
| 3 | 0.2 | Weed abatement notice | Plain lien explanation, specific County Counsel recommendation, [CHECK] for accommodation details | Still a repeated "Important" warning; "abatement," "comply" survived; switched between "we" and "the County" | Word swaps for comply, abate, nuisance; keep "we" once started; no repeated warning sections |
| 4 | 0.2 | AI champion email | Reads like a person wrote it; ask first; one sentence of why; "Nomination form (URL)"; [CHECK: contact] | Guessed what OCE stands for (missed "the"); gave a Word accessibility step for an email | Never guess acronyms; channel-specific last checklist item |
| 5 | 0.3 | Weed abatement notice | Consistent "we," "remove the hazard," separate accommodation section with [CHECK], specific reviewers | Keeps the closing "Failure to comply" sentence | Accepted. Copilot treats it as required legal text. Known behavior: delete it if County Counsel agrees |

## Decks

| Run | Version | Input | What worked | What failed | Change made |
|---|---|---|---|---|---|
| 1 | 0.1 | Food scraps Board update notes | - | Replied "Paste or attach your notes or deck" even though notes were pasted. The "if missing, stop" clause misfired on bulleted notes | Added a line of equals signs before the material, and said rough notes count. Same fix added to the documents prompt |
| 2 | 0.2 | Same | Takeaway titles, sentence case, ask on slide 2, alt text for every visual, [CHECK] for presenter and date | Decorative visuals on most slides; arrow symbols; slide 9 repeated slide 2; pasted "maybe Vietnamese too"; SB 1383 not spelled out; "Q1 2028"; missed that $96,000 "no new pails" does not obviously cover 800 new households and bigger pails | Visuals only for data; no arrows or symbols; no repeated slides; finish rough notes; spell out bill numbers; dates as people say them; numbers must agree; checklist of 8 or fewer |
| 3 | 0.3 | Same | One chart plus an optional photo; Senate Bill 1383 spelled out; "maybe" moved to notes with [CHECK]; no arrows | Still missed the cost gap | Told it to look hardest at costs and whether they cover every new item |
| 4 | 0.4 | Same | Flagged "Confirm that $96,000 covers 800 additional households, bigger pail testing, and weekly summer pickup" on the slide and in the checklist | Checklist has 9 items, one over the limit | Accepted |

## Images

| Run | Version | Input | What worked | What failed | Change made |
|---|---|---|---|---|---|
| A1 | A 0.1 | Vaccine clinic flyer | Copilot generated the image. No text or logos, natural photo style, respectful, varied people, good alt text and checklist | Took "leave empty space" literally: a blank gray panel with a hard fade over almost half the image | Ask for a calm natural background on one side, and never a blank panel, fade, or gradient |
| A2 | A 0.2 | Same | Natural scene with hills through the windows, no panel, no text, no logos | The frame is full, so there is less room for text beside the subject | Accepted. Staff can place text above or below |
| B1 | B 0.1 | Line chart PNG (participation by month) | Informative call, 133-character alt text with the main finding, caption, long description, data table, text in the image, flagged "test data" | Curly quotes in the long description | Added "Use straight quotes" |

## Not tested yet

- Attaching a real .docx or .pptx instead of pasting text.
- Copilot inside Word and PowerPoint (these tests used Copilot Chat).
- Part B on a photo, and on a flyer with lots of text.
- Spanish-language content.
- Long documents over about 3,000 words.

Note: after testing, the phone number and email in `doc-1-resident-notice.md` were replaced with placeholders (555 number, example.gov) so the public repo has no realistic-looking County contact details.

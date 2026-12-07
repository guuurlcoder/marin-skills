---
name: marin-prompt
summary: Copy-and-paste prompts that make Copilot apply Marin's standards to documents, decks, and images.
description: Use this skill when County staff want to "Marinify" a document, email, deck, or image with Microsoft 365 Copilot or another chat assistant; when someone asks for a prompt that applies plain language, inclusive language, accessibility, and brand standards; or when updating, testing, or adding a Marin Prompt.
---

# Marin Prompt

## Purpose

Give County staff tested prompts they can paste into Microsoft 365 Copilot to bring their own work up to County of Marin standards. Each prompt carries the key rules inline, because Copilot cannot read the `marin-digital-standards` repo.

**This skill packages the standards. It is not where they live.** Rules are canonical in `marin-digital-standards` (`content-design/`, `brand/`, `accessibility/`). When a standard changes, update the prompts that quote it.

## The prompts

| Prompt | File | Does |
|---|---|---|
| Documents | `prompts/documents.md` | Rewrites a memo, letter, notice, email, web copy, or report, then lists changes and what is left to do |
| Decks | `prompts/decks.md` | Turns notes or a deck into an accessible slide plan with alt text and speaker notes |
| Images, Part A | `prompts/images.md` | Creates an on-brand image with no text or logos, plus alt text |
| Images, Part B | `prompts/images.md` | Writes alt text, a caption, and a long description for an image or chart |

Each prompt file has: who it is for, how to use it, the prompt in a `text` block, and a version. The Marin Prompt app (planned in MarinOS) reads the `text` block for its dropdown.

## How every prompt is built

Keep this shape when you add a prompt, so staff see the same pattern each time:

1. **Role and job** in one sentence.
2. **My details:** 2 to 4 fill-in lines in `[brackets]`.
3. **Rules,** grouped: Accuracy, Plain language, Structure, Inclusive language, Accessibility, Brand, Voice.
4. **What to send back:** numbered outputs, always ending with a short "Before you share" checklist of what only a person can do.
5. **A divider** (a line of equals signs) before the staff member's material. Without it, Copilot can mistake pasted notes for instructions (see the test log).

Rules that every prompt keeps:

- Never add facts. Unclear or missing items become `[CHECK: question]`.
- Do not guess acronyms.
- The voice rules: a banned-word list, no em or en dashes, straight quotes, no emoji, no repeated closing summary.
- No words, logos, or seals inside generated images.

## Testing a change

1. Run the prompt in a new Copilot chat on each input in `tests/inputs/`.
2. Score it against the table at the top of `tests/test-log.md`.
3. Log what worked, what failed, and the change. Bump the version in the prompt file.
4. Keep each prompt under about 7,000 characters so it pastes cleanly, with room for the staff member's material.

Do not put real resident data, case details, or anything confidential in test inputs.

## Related

- `plain-language-review`, `inclusive-language-review`, `accessibility-review`, `design-review`: the full review workflows these prompts condense.
- `marin-brief`: short, factual, sourced briefing notes for leaders.

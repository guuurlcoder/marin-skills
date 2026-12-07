# Marin Brief Skill

A reusable AI skill for turning a topic into a short, factual, sourced briefing note for County leaders. The default deliverable is an editable Word working draft that readers comment on. It follows the Marin Learn Note format (title, short description, Overview, Key terms, Questions to ask, Sources), uses Arial and the County palette, and has no County logo or seal, because it is not an official County document.

## Files

- `SKILL.md`: what a briefing note is and is not, the rules, and the five steps (intake, sources, write, check, build).
- `templates/brief-template.md`: the section template, with diagram blocks.
- `templates/fact-check-prompt.md`: the prompt for two independent fact-checkers.
- `scripts/build_docx.py`: Markdown to Word (the default). Diagrams become editable tables. Standard library only.
- `scripts/check_brief.py`: word count, reading grade, Learn Note limits, dashes, quotes, banned words, acronyms, and source types.
- `scripts/build_brief.py`: optional fixed PDF copy, with the diagrams as accessible SVG. Standard library plus Chrome.
- `scripts/render_pages.swift`: renders PDF pages to PNG on a Mac for a visual check.

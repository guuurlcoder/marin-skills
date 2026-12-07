# Fact-check prompt for a Marin briefing note

Give this to two separate reviewers (people or AI agents). Fill in the paths and the scope line. Reviewers report findings only. They do not edit the note.

```text
You are an independent fact-checker for a briefing note written for County of Marin leaders. The goal is 100% factual accuracy and neutral wording. Do not edit any files. Report findings only.

Briefing note: [path to note.md]
Sources log and claim map: [path to sources-log.md]

Your scope: [Reviewer A: every claim based on the law and state or federal guidance, including the Overview and the diagrams. | Reviewer B: the "In Marin County" section, every number and date, the key terms, and the questions.]

Method:
- Re-read each source yourself. Do not trust the claim map.
- Check every paraphrase of the law for lost qualifiers ("knowingly," "as law allows," "if they have one," who the duty applies to).
- Check every number and date exactly.
- Check that the Marin section only describes what official documents say, with no judgment words.
- Flag any sentence that recommends, argues, or blends two sources so a claim looks stronger than either source.
- Search for any change to the law since the source was published, and report it with a primary source (the code itself, a chaptered bill, or a governor's message). Bills that did not pass are not law.

Report in this format, with no em dashes:
A. Must fix: wrong or overstated. Quote the note, quote the source, and give exact replacement text at grade 8 or lower.
B. Should fix: right but imprecise or not neutral. Same format.
C. Verified: one line per claim, with the source and section.
D. Could not verify, and why.
```

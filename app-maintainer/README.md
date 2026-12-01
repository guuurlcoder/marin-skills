# App Maintainer Skill

A reusable AI Skill for bringing an existing MarinOS app up to date with the current Marin App Shell release and platform standards, and reporting what's left for a human to decide.

This is the maintenance counterpart to [`marin-app-builder`](https://github.com/marincountygov/marin-skills/tree/main/marin-app-builder): that skill governs a build's first pass, this one governs every pass after. It reads an app's `marin.yml` to see how far behind it is, reads the shell changelog entries in between, installs the release with the shell's `scripts/install.sh`, makes any changes the install alone can't cover, runs the shared audits, and reports the rest.

## Files

- `SKILL.md` — what to consult before maintaining, the maintenance workflow, and boundaries with `marin-app-builder`.

## History

Added alongside `marin.yml` project manifests and per-repo `AGENTS.md` files, to turn the repeated work of bringing several apps to a new shared release into one sequence. It first copied files from `marin-ui`; apps now install an App Shell release instead.

## Font and asset checks

Maintenance reviews include the MarinOS local-first asset rule: the installed shell release provides Open Sans and Jost as local files, and existing apps should not keep or add Google Fonts, Adobe Fonts, jsDelivr, unpkg, cdnjs, or similar runtime static-asset CDNs.

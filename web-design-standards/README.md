# Web Design Standards Skill

This package provides page-chrome and navigation-structure standards for MarinOS web apps and documentation: what belongs in a header, the one shared header on every page, and how the shared MarinOS identity mark is used in the banner and favicon.

## Files

- `SKILL.md` — header contents, the shared header below the home page, and MarinOS icon usage

## Purpose

Keep page chrome (headers, identity marks) consistent and predictable across MarinOS apps and documentation, separate from visual identity (`design-review`) and resident task-flow design (`digital-service-design`).

## Suggested use

Install this folder as a skill named `web-design-standards`. Use it alongside `design-review` for County visual identity and `marin-ui` for the implementation source of truth.

The skill also reinforces the local-first runtime asset rule for page chrome: use the fonts and UI assets the Marin App Shell installs instead of adding external font or static-asset CDN references.

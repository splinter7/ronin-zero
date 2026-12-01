---
name: ui-pipeline
description: >-
  Builds or revises web interfaces through five bounded phases: UI UX Pro Max
  for design strategy, Frontend Design for implementation, Impeccable for
  critique and polish, Web Design Guidelines for a usability audit, and
  Webapp Testing for browser verification. Use when the user asks to design,
  build, polish, audit, or verify a page, screen, component, or layout, or
  when they mention DESIGN.md, a design system, or premium UI.
---

# UI Pipeline

Run the phases in order. Each phase has one owner. Read [contracts.md](contracts.md) for the output each phase must leave behind.

## Checklist

Copy this into the task and keep it current:

```
UI pipeline:
- [ ] Tier chosen and stated: Full, Code, or Media (see “Match the pass to the change”)
- [ ] 01 Design strategy — only if DESIGN.md is missing or status is seed, or the user asked to change the system
- [ ] 02 Build — Frontend Design implements from DESIGN.md
- [ ] 03 Refine — Impeccable critiques and polishes; it does not redesign
- [ ] 04 Audit — Web Design Guidelines lists issues and does not edit for taste
- [ ] 05 Verify — Webapp Testing runs the real flows
- [ ] Fix and retest — behavior returns to 02, visual polish returns to 03, then 04 and 05 rerun
```

## Match the pass to the change

Pick a tier before you start, and name it in your first update to the user. If a change fits more than one tier, use the higher one. A lighter pass is allowed only when you say so. Never skip a phase silently.

| Tier | The change | Phases to run |
| --- | --- | --- |
| Full | A new screen or section, a change to page structure, or a change the design system has to absorb (new tokens or components in `DESIGN.md`) | 02 → 05 in full, with the full Impeccable critique and detector. 01 still runs only under the conditions in phase 01 below |
| Code | A code or CSS change to an existing screen: behavior, spacing, motion, component states | The edit in 02 (behavior) or 03 (visual polish). Then 04 on the changed code only. Then 05 with the full suite. No full critique. Run the Impeccable detector only if the markup changed |
| Media | A swap of images, video or copy with no code change | A visual check of the affected screen at desktop and mobile widths, then 05 with the full suite. No audit. If the swap changes dimensions or aspect ratio, or how text reads over the media, use the Code tier |

These apply in every tier:

- Phase 05 runs the full suite, not only the flow that changed. Regressions show up elsewhere.
- A blocking accessibility failure or a console error on a primary flow means the work is not done.

## Skills

If a phase’s skill is not installed, stop and ask the user to install it. Commands are in the repo `PIPELINE.md`. Do not invent a replacement phase.

| Phase | Skill | May edit |
| --- | --- | --- |
| 01 Design strategy | `ui-ux-pro-max` | `PRODUCT.md`, `DESIGN.md`, `design-system/` |
| 02 Build | `frontend-design` | Interface code. `DESIGN.md` only to record a token the brief already required |
| 03 Refine | `impeccable` | Interface code, and `DESIGN.md` when a polish decision should become the rule |
| 04 Audit | `web-design-guidelines` | Nothing. Write the issue list only |
| 05 Verify | `webapp-testing` | Nothing. Write the test report only. Fixes happen by returning to 02 or 03 |

## 01 — Design strategy

Skip this phase when `DESIGN.md` exists and `status` is `established`, unless the user explicitly asks to change the design system.

Otherwise load `ui-ux-pro-max` and use it only to decide direction:

- Product type and target audience. Write audience, purpose, and constraints into `PRODUCT.md` if its `status` is `unset`.
- Visual style and personality.
- Color palette and typography.
- Design tokens and component conventions.
- UX patterns and interaction decisions.

Persist with the skill’s search script and `--design-system --persist`. Do not pass `--force` when `design-system/<project>/MASTER.md` already exists.

Translate the result into `DESIGN.md`, set `status: established`, and stop. Do not write component or page code in this phase.

## 02 — Build

Load `frontend-design`. Read `PRODUCT.md` and `DESIGN.md` before editing. Apply that direction. Do not choose a new palette, type pairing, or visual personality.

Build the requested interface: hierarchy, spacing, layout, and responsive behavior. While implementing, check the important interactions in the browser (submit, navigate, empty, error). Leave the full guidelines audit and the full browser pass to phases 04 and 05.

This phase owns the first working implementation. Impeccable does not share that job.

## 03 — Refine

Load `impeccable` as critic and polish pass. Point it at the implementation from phase 02.

- Critique visual hierarchy.
- Identify generic-looking elements.
- Improve typography and spacing.
- Refine interactions and micro-details.
- Remove unnecessary visual clutter.

Use critique, then polish. Do not ask Impeccable to design the screen again from scratch. Stay inside `DESIGN.md`. When polish changes a convention the next screen must follow, update `DESIGN.md` in the same pass and say what changed.

## 04 — Audit

Load `web-design-guidelines`. Review the implementation. Do not restyle it in this phase.

Cover accessibility, responsive behavior, semantic HTML, interaction conventions, and common usability problems. Write the issue list from [contracts.md](contracts.md).

## 05 — Verify

Load `webapp-testing`. Exercise the running interface:

- Real user flows for the screen that was just built
- More than one viewport
- Buttons, forms, and navigation
- Console errors
- Screenshots under `.pipeline/screenshots/`

Write the report from [contracts.md](contracts.md).

## Feedback loop

Phases 01 and 02 plan and build. Phase 03 refines. Phases 04 and 05 audit and test.

When 04 or 05 find issues, fix them and retest. Send broken behavior and markup to phase 02. Send hierarchy, spacing, type, and clutter to phase 03. Then rerun 04 and 05 on the screens that changed, at the tier the fix falls into.

Do not start a new design system during a fix. Stop after two fix cycles and report anything still open. A blocking accessibility failure or a console error on a primary flow means the work is not done.

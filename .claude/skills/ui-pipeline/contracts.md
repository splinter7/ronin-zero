# Phase outputs

Write these into the conversation. Do not create extra markdown docs in the product repo unless the user asks.

## Every run

Start with the tier (Full, Code, or Media) and the phases it runs. If the tier skips a phase, name the phase and give the reason in one line.

## 01 — Design brief

Confirm `DESIGN.md` now has `status: established` and covers overview, colors, typography, layout, components, and do’s and don’ts. In the conversation, name:

- The audience and the job the screen supports
- The visual direction in a few concrete choices (type, color, density, one layout idea)
- Anti-patterns this product refuses
- The path of `DESIGN.md` and, if created, `design-system/<project>/MASTER.md`

## 02 — Implementation

- Files created or edited
- Which `DESIGN.md` decisions the screen uses
- Interactions checked during the build, and anything not checked yet

## 03 — Refinement

- What the critique found, in priority order
- What was changed
- Any `DESIGN.md` update, or an explicit statement that the document did not change

## 04 — Audit

One issue per line:

```
file:line — issue — why it matters — suggested correction
```

Group them as blocking or follow-up. No visual redesign in this list.

## 05 — Verification

```
Flow: <what the user does>
Viewport: <widths checked>
Result: pass | fail
Console: clean | <errors>
Screenshot: .pipeline/screenshots/<file>
```

Then either “no blocking issues” or the list sent back to phase 02 or 03.

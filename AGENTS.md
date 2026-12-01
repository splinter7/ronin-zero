# Agent instructions

When the task builds or changes a web interface, follow the `ui-pipeline` skill in full: [`.claude/skills/ui-pipeline/SKILL.md`](.claude/skills/ui-pipeline/SKILL.md) in Claude Code, [`.cursor/skills/ui-pipeline/SKILL.md`](.cursor/skills/ui-pipeline/SKILL.md) in Cursor. Read `contracts.md` next to it before writing a phase’s output. Not every change runs every phase: the skill’s “Match the pass to the change” tiers (Full, Code, Media) decide which phases run, and the tier must be stated.

`PRODUCT.md` holds audience, purpose, and constraints. `DESIGN.md` holds the visual language. Once `DESIGN.md` has `status: established`, treat it as the source of truth. Do not invent a new palette, type system, or component convention for a new screen.

Phase ownership:

1. **UI UX Pro Max** sets strategy and writes `DESIGN.md`. It does not write UI code. Skip it when the design system is already established, unless the user asks to change it.
2. **Frontend Design** implements the interface from `DESIGN.md`. It is the only phase that creates the first version of a screen.
3. **Impeccable** critiques and polishes that implementation. It does not start a second design.
4. **Web Design Guidelines** audits and lists issues. It does not restyle.
5. **Webapp Testing** exercises the running app in a browser. Failures go back to phase 02 for behavior and phase 03 for visual polish, then 04 and 05 run again on what changed.

If one of the five skills is not installed, stop and give the install command from `PIPELINE.md`. Do not replace a missing phase with an improvised redesign.

In this project, phase 05's full suite is `python tests/verify.py`. It builds the site as Vercel does, serves it with the production headers, and runs every browser check. Use it rather than writing a one-off script. When a change adds behavior, add checks for it to that file in the same change.

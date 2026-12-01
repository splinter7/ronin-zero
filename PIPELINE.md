# UI Pipeline

A phase pipeline for building premium web interfaces with five existing skills. Each skill has one job. A persistent [`DESIGN.md`](DESIGN.md) is the visual source of truth, so later screens reuse the same language instead of inventing a new one.

| Phase | Skill | Responsibility | Output |
| --- | --- | --- | --- |
| 01 | [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Design strategy. No interface code. | Design brief written into `DESIGN.md` |
| 02 | [Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | Build the interface from that brief. | First working implementation |
| 03 | [Impeccable](https://github.com/pbakaus/impeccable) | Critique and polish. Does not redesign. | A more intentional interface |
| 04 | [Web Design Guidelines](https://github.com/vercel-labs/agent-skills/tree/main/skills/web-design-guidelines) | Quality audit. Does not restyle. | Actionable compliance and usability issues |
| 05 | [Webapp Testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing) | Browser verification. | A tested interface, then fixes retested |

Audit and testing feed back into implementation. The loop is plan → build → refine → audit and test → fix → retest.

## Install the five skills

From the app you are designing:

```bash
npx skills add nextlevelbuilder/ui-ux-pro-max-skill --skill ui-ux-pro-max
npx skills add anthropics/skills --skill frontend-design
npx skills add pbakaus/impeccable --skill impeccable
npx skills add vercel-labs/agent-skills --skill web-design-guidelines
npx skills add anthropics/skills --skill webapp-testing
```

UI UX Pro Max runs a local Python search script. Python 3 needs to be on `PATH`. Webapp Testing needs Playwright available to the agent.

## Use it

Copy this kit into the product repo, or open that repo with these files present:

- `.cursor/skills/ui-pipeline/` — the orchestrator. Cursor loads it when you ask to build or change a UI.
- `.cursor/rules/ui-pipeline.mdc` — tells the agent to follow the orchestrator.
- `.claude/skills/ui-pipeline/` — the same orchestrator for Claude Code.
- `.claude/rules/ui-pipeline.md` — the same always-on rule for Claude Code.
- `CLAUDE.md` — imports `AGENTS.md` so Claude Code reads the same contract.
- `AGENTS.md` — the same contract for agents that read the project root.
- `PRODUCT.md` — audience, purpose, constraints. Not colors or type.
- `DESIGN.md` — palette, type, spacing, components, interaction patterns.

Then ask for the screen in plain language, for example: “Build the billing settings page through the UI pipeline.”

Phase 01 runs only while `DESIGN.md` says `status: seed`, or when you explicitly ask to change the design system. After that, every screen reads `DESIGN.md` and leaves it alone.

## Boundaries

Frontend Design is the builder. Impeccable is the critic. Do not ask both to design the same screen from scratch.

Do not regenerate the design system for each screen. Page-specific deviations go in `design-system/<project>/pages/`, and only when that screen truly differs from the master.

Test important interactions while building. Run the full guidelines audit and browser pass after polish, then fix and retest.

Not every change needs every phase. The skill sorts each change into one of three tiers, and the agent has to say which tier it is using:

- **Full:** a new screen, a new section or a structural change. Phases 02 to 05 run.
- **Code:** a code or CSS change to an existing screen. The edit, an audit of only what changed, and the full browser suite.
- **Media:** swapping images, video or copy. A visual check and the full browser suite.

The full browser suite runs every time.

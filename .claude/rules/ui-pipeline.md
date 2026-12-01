# UI pipeline

When the task builds or changes a web interface, invoke the `ui-pipeline` skill (`.claude/skills/ui-pipeline/SKILL.md`) before writing UI code. Read `DESIGN.md` first. If its `status` is `established`, reuse it. Do not open a second design direction, and do not regenerate the design system unless the user asks.

Scale the pass to the change with the skill’s tiers (Full, Code, Media). State the tier you are using. Phase 05 always runs the full browser suite.

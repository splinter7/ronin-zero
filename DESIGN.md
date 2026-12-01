---
name: ""
status: seed
colors: {}
typography: {}
spacing: {}
radius: {}
---

# Design system

`status: seed` means this file is not a design system yet. Phase 01 (UI UX Pro Max) replaces that status with `established` after it writes a real brief here. Until then, do not build UI from these empty tokens.

After `status: established`, this file is the source of truth for visual language, spacing, typography, color, components, and interaction patterns. Reuse it for every screen. Change it only when the user asks to change the system, or when a polish decision in phase 03 must be recorded so the next screen stays consistent.

UI UX Pro Max may also write `design-system/<project>/MASTER.md`. That file is phase 01 working output. If it disagrees with this file, follow this file. Do not pass `--force` to regenerate `MASTER.md` unless the user explicitly asks to replace the system.

Keep these headings so other tools can recognize the file. Omit a section only when it truly does not apply.

## Overview

Product type, audience, visual style, and personality. One direction, specific enough that two screens built from it look related.

## Colors

Palette and the job of each color. Record token names and values in the frontmatter `colors` map, and say when to use each one here.

## Typography

Typefaces, the scale, and what each level is for. Record families and sizes in `typography`.

## Layout

Spacing scale, grid, density, and responsive rules. Record the spacing steps in `spacing`.

## Elevation & Depth

Shadows, surfaces, and how layers stack. Skip decoration that does not carry hierarchy.

## Shapes

Radius, strokes, and other recurring geometry. Record radii in `radius`.

## Components

Conventions for buttons, fields, navigation, feedback, and the other components this product actually uses. Include interaction patterns: hover, focus, pressed, disabled, loading, empty, and error.

## Do’s and Don’ts

Choices that keep new screens on brief, including what this product refuses (generic defaults that fight the direction above).

---
name: "Ronin Zero"
status: established
colors:
  void: "#050507"        # page background
  ink: "#0C0D12"         # raised surfaces: modal, gallery frame
  line: "rgba(236,232,225,0.12)"  # hairlines and borders
  bone: "#ECE8E1"        # primary text, warm off-white
  white: "#FFFFFF"       # text on blood fills only; bone is 3.7:1 there
  ash: "#9BA3B4"         # secondary text (8:1 on void)
  rain: "#3A4A66"        # decorative steel blue only, never text
  blood: "#E11D48"       # accent fill, primary CTA (white text 4.6:1)
  blood-deep: "#BE123C"  # primary CTA hover (white text 6.5:1)
  ember: "#FF5470"       # accent used as text or lines on dark (6:1 on void)
typography:
  display: "Barlow Condensed, 800, uppercase"
  body: "Barlow, 400/500"
  label: "JetBrains Mono, 500, uppercase, 0.18em tracking"
  scale:
    title: "clamp(4.5rem, 16vw, 15rem) / 0.82"
    h2: "clamp(2.75rem, 7vw, 6.5rem) / 0.9"
    h3: "clamp(1.75rem, 2.4vw, 2.25rem) / 1"
    lead: "clamp(1.125rem, 1.6vw, 1.375rem) / 1.55"
    body: "1rem-1.0625rem / 1.65"
    label: "0.75rem / 1"
spacing:
  "1": 4px
  "2": 8px
  "3": 16px
  "4": 24px
  "5": 40px
  "6": 64px
  "7": 104px
  "8": 168px
radius:
  none: 0
  hairline: 2px
---

# Design system

## Overview

This is a cinematic one-page site for *Ronin Zero*, a dark-fantasy cyber-noir action game. Its style is OLED dark, set out like a film poster. The key art does the talking. Type is huge, condensed and set in uppercase. Everything else stays quiet and precise: hairlines, monospaced HUD labels and a lot of black space. It should feel like a AAA title sequence, not a SaaS template.

The page uses one signature idea: **the blood-red slash**. It is a thin red diagonal or horizontal stroke, echoing the blade in the key art. It marks the active state, section starts and the primary CTA. Use it sparingly, about one per viewport.

Generated working output is in `design-system/ronin-zero/MASTER.md`. Where it disagrees with this file, this file wins. In particular, use these fonts instead of the Inter/Inter suggestion there.

## Colors

The palette is sampled from the key art: black night, steel-blue rain and blood-red light.

- `void` is the canvas. Sections sit directly on it. Don't use gray panels.
- `ink` is only for surfaces that float: the trailer modal and the lightbox chrome.
- `bone` is for headlines and body text. Never use pure white.
- `ash` is for supporting text, captions and inactive nav links.
- `rain` is decorative only: gradients, atmospheric glows and image tinting.
- `blood` is for filled actions (the primary CTA) and the slash motif. Use at most one filled red element per viewport.
- `ember` is for red text, focus rings, active indicators and small numerals.

Red is an accent, not a theme. If a section feels red, remove some of it.

## Typography

- **Display (Barlow Condensed 800, uppercase):** the title, section headings and feature titles. Use tight leading (0.82 to 0.9) and slight negative tracking (-0.01em) at large sizes. The hero title should run nearly edge to edge.
- **Body (Barlow 400/500):** paragraphs. The maximum line length is 62ch. Body text is never below 16px.
- **Label (JetBrains Mono 500, uppercase, 0.18em tracking, 12px):** metadata (fact terms, gallery captions, counters), nav links and button labels. This is the HUD voice. Never place it as an eyebrow above a heading.

Fonts are self-hosted in `assets/fonts/` with `font-display: swap`.

## Layout

- Use a 12-column grid with a fluid gutter (`clamp(16px, 4vw, 64px)`) and a 1440px maximum content width. The hero is full-bleed.
- Spacing is generous. Sections are separated by step 7 to 8 vertically on desktop and step 6 on mobile.
- Layouts are asymmetric. Text blocks sit in columns 1 to 6 or 7 to 12, not centered, except in the trailer modal.
- Breakpoints: 640, 960 and 1280px. Design mobile first.
- The hero is a muted 5-second video loop (`assets/video/hero-loop.webm`, with an MP4 fallback and `assets/img/hero-poster.webp` as the first-frame poster). It is positioned so the Ronin stays in view: `object-position: 72% 50%` on desktop and `58% 50%` on portrait mobile.

## Elevation & Depth

Depth comes from light, not shadows. Use gradients from `void` over the imagery and a faint `rain` glow behind content. Do not add a generated grain overlay; the key art carries its own texture. The modal sits on a `void` scrim at 88% with a backdrop blur. Don't use drop shadows on cards.

## Shapes

Corners are square: radius 0, or 2px at most for focus rings. Rules are 1px `line` hairlines. Gallery tiles and buttons may use a 10px clipped corner (`clip-path`), as on a blade edge. That is the only decorative geometry.

## Components

- **Primary button:** `blood` fill, `bone` text, mono label type, 52px tall with a clipped corner. On hover the fill deepens to `blood-deep` (brightening drops white text below 4.5:1) and a slash sweeps across. On press it scales to 0.98. On focus it gets a 2px `ember` outline with a 3px offset.
- **Ghost button:** a 1px `line` border with `bone` text. On hover the border becomes `ember`.
- **Nav:** fixed and transparent over the hero. After 40px of scroll it becomes `void` at 80% with a blur and a bottom hairline. Links are mono labels in `ash`. Hover and active links turn `bone`, with an `ember` 1px underline. On mobile it becomes a full-screen overlay menu with large display-type links. The toggle is a 44px target.
- **Section header:** an h2 in display type, with nothing above it. No index numbers or eyebrows.
- **Feature:** a display h3, then a body paragraph, with a hairline above and a 48px `ember` cut at the start of that hairline. Don’t number features that are not a sequence. Never use an icon in a rounded box.
- **Gallery:** an asymmetric grid of clipped-corner tiles. On hover the image scales to 1.04 and a caption rises. Clicking opens a lightbox with previous, next and close controls, arrow keys, Escape and a counter.
- **Hero video:** decorative, so it is `aria-hidden` and has no native controls. A 44px icon button pauses and plays it: bottom-right on desktop, under the nav toggle on mobile. The video pauses when the hero is off-screen. With reduced motion it starts paused on the poster and downloads nothing until play is pressed. With Save-Data it never loads, and the poster stands in.
- **Modal:** uses `<dialog>`, traps focus, closes on Escape and returns focus to the trigger. The placeholder video has controls.
- **Motion:** reveals fade in and move 24px, over 600ms with `cubic-bezier(.2,.7,.1,1)`. Hovers take 200 to 250ms. Under `prefers-reduced-motion`, show everything at once with no parallax.

## Do’s and Don’ts

**Do**

- Let the key art fill the first viewport.
- Use one red accent per viewport.
- Use mono labels for metadata.
- Keep large black gaps between sections.

**Don’t**

- No purple or indigo gradients, glassmorphism cards, rounded pill buttons or emoji icons.
- No icons in rounded squares on feature cards.
- No centered three-card SaaS feature grid.
- No neon glow on body text, and no glitch effects on readable text.
- No stock “Download now on…” badge rows.
- No eyebrow labels above headings, and no 01/02/03 numbering unless the content is a real sequence.

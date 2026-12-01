# Ronin Zero

A cinematic, single-page landing site for *Ronin Zero*, a fictional indie dark-fantasy game. It is a case study in frontend design quality: oversized editorial type, a full-bleed hero, restrained motion, and a trailer modal and screenshot gallery that work properly.

The site is static: no backend, no build step, local assets only.

## How it is built

The site goes through a five-phase UI pipeline. The design direction is written down first, then the page is built, polished, audited, and tested in a real browser. [`PIPELINE.md`](PIPELINE.md) describes the phases and the skills behind them. [`DESIGN.md`](DESIGN.md) is the source of truth for the visual language once phase 01 has run.

| Phase | Skill | Job |
| --- | --- | --- |
| 01 | UI UX Pro Max | Design strategy → `DESIGN.md` |
| 02 | Frontend Design | Build the page |
| 03 | Impeccable | Critique and polish |
| 04 | Web Design Guidelines | Accessibility and usability audit |
| 05 | Webapp Testing | Browser verification with Playwright |

The five skills are vendored in `.claude/skills/` (Claude Code) and `.agents/skills/` (Cursor and other agents). Pinned versions are in `skills-lock.json`.

## Requirements

- Python 3, for the UI UX Pro Max search script
- Playwright with Chromium, for phase 05: `python -m pip install playwright` then `python -m playwright install chromium`
- Node.js, which serves the site during tests

## Testing

The browser test suite is in `tests/`. One command runs it:

```bash
python tests/verify.py
```

It builds the site with the same `buildCommand` Vercel uses (into `dist/`). It then serves that build with the headers from `vercel.json`, using `tests/serve.js`, runs every check in headless Chromium, and stops the server. Screenshots go to `.pipeline/screenshots/`. The exit code is 1 if any check fails, so it can run in CI.

What it covers:

- desktop, tablet, phone and 2560px layouts
- the preloader, including its 5-second limit, the no-JavaScript fallback and reduced motion
- the hero video controls
- nav landing positions
- the trailer and gallery dialogs, including keyboard, focus and touch
- a clean console

To run the same checks against a deployed preview:

```bash
python tests/verify.py --url https://your-preview.vercel.app
```

It works from Git Bash or PowerShell. On Windows it finds Git's `sh.exe` for the build step.

When you add a feature, add its checks to `tests/verify.py`.

## Status

Built. All five pipeline phases have run. To view it, serve the folder (for example `python -m http.server`) and open `index.html`.

- `index.html`, `styles.css`, `main.js`: the page, with no build step
- `assets/img/`: the hero poster and gallery stills, cropped and graded from the key art
- `assets/video/`: the hero loop (WebM, with an MP4 fallback) and a placeholder trailer
- `assets/fonts/`: self-hosted Barlow Condensed, Barlow and JetBrains Mono (SIL OFL)

## Deploy to Vercel

`vercel.json` holds the whole setup, so no dashboard settings are needed. Import the GitHub repo in Vercel. The project settings it reads are:

- **No framework and no install step.** There is no `package.json`.
- **Build:** copies only `index.html`, `styles.css`, `main.js` and `assets/` into `dist/`, which is the output directory. The skills, pipeline docs and `design-system/` in the repo root are never published.
- **Headers:**
  - a strict Content-Security-Policy, where everything is same-origin
  - `nosniff`, a referrer policy and a permissions policy
  - one-week caching for `assets/` and one-hour caching for the CSS and JS

When you add a new top-level file the page needs, add it to `buildCommand` in `vercel.json`. Otherwise it won't be deployed.

To deploy from the command line instead, run `npx vercel` for a preview or `npx vercel --prod` for production.

---
status: set
---

# Product

The marketing landing page for *Ronin Zero*, a fictional indie action game. A lone masked ronin moves through a rain-soaked neon megacity with a blade. The tone is dark fantasy in a cyber-noir setting.

## Audience

Players of action and soulslike games, aged 18 to 35, who arrive from a trailer link, a store page or social media. They're deciding in under a minute whether the game looks worth wishlisting. Most of them visit on a phone, and many on a desktop at night.

## Purpose

1. Get the mood across in the first viewport: the hero art, the title and one line of story.
2. Get the visitor to watch the trailer. That is the primary action.
3. Explain what makes the game different in three features, then show screenshots.
4. Give a path out to the game's community channels.

## Platform

The web, as a single static page. It has to work from a 360px phone up to a 2560px desktop, and with the keyboard as well as touch. There is no backend, no build step and no authentication.

## Constraints

- The provided key art sets the palette. The hero is a short animated loop of it, served as `assets/video/hero-loop.webm` with `hero-loop.mp4` as a fallback (1664×816, 4.5 seconds, cropped from the 1664×928 letterboxed master `assets/video/hero-final.mkv`, with its loop point cross-faded; `DESIGN.md` has the encode settings). A full-resolution still of the key art is kept in `assets/img/hero.webp`.
- The page has five sections: hero, introduction, three features, gallery and footer. Nothing more.
- The trailer is a placeholder. The modal must work, but no real video exists.
- All content is local or static. Fonts are self-hosted.
- The game is fictional. Do not reference real studios, platforms' trademarks or store badges.

## Terminology

- **Ronin Zero**: the game title. Always written as two words. Use uppercase only in display type.
- **The Ronin**: the protagonist. Never give the character a personal name.
- **Kurogane**: the city.
- **Wishlist**: the secondary action. The primary action is **Watch trailer**.

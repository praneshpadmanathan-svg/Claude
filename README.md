<p align="center"><img src="docs/carousel-strip.png" alt="An 8-slide carousel made with Swipe Studio" width="100%"></p>

# Swipe Studio: designer carousels from Claude in one message

**Ask Claude for a carousel. Get finished, ready-to-post slides.** Swipe Studio is a free Claude skill that writes and renders Instagram, LinkedIn, TikTok and Threads carousels as PNG slides plus a LinkedIn PDF, in 8 designer styles. No Canva, no API keys, no Node, no browser: it runs anywhere Claude can run Python with Pillow, including claude.ai.

```
"Turn this blog post into a LinkedIn carousel, my color is #0A7C66, handle @dev.priya"
```

→ 9 slides at 1080×1350, a `carousel.pdf` for LinkedIn document posts, a contact sheet, a caption and alt text.

## 8 styles

<p align="center"><img src="docs/styles.png" alt="The 8 Swipe Studio styles" width="100%"></p>

| Style | Best for |
|---|---|
| `midnight-editorial` | premium insight threads, business lessons, book notes |
| `swiss-grid` | design, startups, bold opinions, frameworks |
| `paper-notes` | study tips, how-tos, friendly explainers |
| `neon-terminal` | AI, coding, tech tips, tools |
| `bold-pop` | hot takes, creator tips, myths, list posts |
| `soft-gradient` | wellness, habits, lifestyle, personal stories |
| `clean-corporate` | LinkedIn, careers, data, B2B |
| `chalkboard` | teaching, school subjects, "explained simply" |

Any style takes your brand color.

## Why it's different

- **Zero setup.** Pure Python + Pillow with bundled open-source fonts. Other carousel skills need Node, Playwright or a local dev server.
- **Never unreadable.** Every text box auto-fits, but never below a phone-legible size. If copy is too long, the renderer says which slide to cut instead of shrinking text to 12px.
- **Contrast-checked.** Custom colors that fail readable contrast are rejected before you post them.
- **Copy that gets swipes.** The skill teaches Claude a hook-first structure: one idea per slide, a promise the slides keep, one call to action, no invented stats.
- **8 slide types:** cover, point, list, steps, stat, quote, compare (myth/fact, before/after) and call to action.
- **3 formats:** portrait 4:5 (default), square 1:1, story 9:16 for TikTok photo mode.

## Install

**claude.ai / Claude Desktop:** download `dist/swipe-studio.zip`, then Settings → Capabilities → Skills → Upload skill.

**Claude Code:**
```bash
git clone https://github.com/praneshpadmanathan-svg/swipe-studio-carousel-claude-skill
cp -r swipe-studio-carousel-claude-skill/skills/swipe-studio ~/.claude/skills/
```

Then just ask: *"make a carousel about …"*.

## Run it yourself

```bash
python3 skills/swipe-studio/scripts/render.py examples/study.json out/
python3 skills/swipe-studio/scripts/render.py --list-styles
python3 tests/test_render.py
```

## License

Code: MIT. Bundled fonts (Inter, Fraunces, Playfair Display, Space Grotesk, JetBrains Mono, Caveat): SIL Open Font License 1.1, license files in `skills/swipe-studio/assets/fonts/`.

Instagram, LinkedIn, TikTok and Threads are trademarks of their owners; this project isn't affiliated with them.

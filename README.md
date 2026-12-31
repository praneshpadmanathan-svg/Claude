<p align="center"><img src="docs/listing/0-gemini-hero.png" alt="Swipe Studio: finished Instagram and LinkedIn carousels from one message" width="100%"></p>

<h1 align="center">Swipe Studio</h1>
<p align="center"><b>Ask Claude for a carousel. Get finished, ready-to-post slides.</b></p>

<p align="center">
<img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0b5d63">
<img alt="Python 3.8+" src="https://img.shields.io/badge/python-3.8%2B-0b5d63">
<img alt="Needs only Pillow" src="https://img.shields.io/badge/dependencies-Pillow%20only-0b5d63">
<img alt="Claude skill" src="https://img.shields.io/badge/Claude-skill-0b5d63">
<img alt="Tests" src="https://img.shields.io/badge/tests-30%20passing-0b5d63">
<a href="https://agensi.io/skills/swipe-studio-instagram-linkedin-carousel-maker"><img alt="Free on Agensi" src="https://img.shields.io/badge/Agensi-free-0b5d63"></a>
</p>

<p align="center"><a href="#install">Install</a> · <a href="dist/swipe-studio.zip">Download the zip</a> · <a href="https://agensi.io/skills/swipe-studio-instagram-linkedin-carousel-maker">Agensi listing</a> · <a href="#8-styles">See the 8 styles</a></p>

<p align="center"><img src="docs/demo.gif" alt="A carousel made with Swipe Studio, swiping through 7 slides" width="380"></p>

Swipe Studio is a free [Claude skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that writes **and renders** Instagram, LinkedIn, TikTok and Threads carousels. One message in, and you get PNG slides, a PDF for LinkedIn document posts, a caption and alt text, in one of 8 designer styles.

No Canva. No API keys. No Node, Playwright or browser. It runs anywhere Claude can run Python with Pillow, including claude.ai.

```text
You:     Turn this blog post into a LinkedIn carousel. My brand color is #0A7C66, handle @dev.priya.
Claude:  9 slides (clean-corporate), carousel.pdf for LinkedIn, caption and alt text. All checks passed.
```

## 8 styles

<p align="center"><img src="docs/styles.png" alt="The cover slide of one carousel in all 8 Swipe Studio styles" width="100%"></p>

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

Every style takes your brand color with one line: `"accent": "#0A7C66"`.

## What makes it different

| | Swipe Studio | Typical carousel skills |
|---|---|---|
| Setup | Python + Pillow, fonts bundled | Node, Playwright or a local dev server |
| Works in claude.ai | Yes | Usually Claude Code only |
| Unreadable text | Refused: text never shrinks below phone size, and the renderer names the slide to cut | Shrinks until it fits |
| Low-contrast brand colors | Refused before you post | Not checked |
| Output | PNG slides, LinkedIn PDF, contact sheet, caption, alt text | Usually PNGs only |

**8 slide types:** cover, point, list, steps, stat, quote, compare (myth vs fact, before vs after) and call to action.
**3 formats:** portrait 4:5 (default, best reach), square 1:1, story 9:16 for TikTok photo mode and Stories.
**Copy rules built in:** a hook-first cover, one idea per slide, a promise the slides keep, one call to action, and no invented statistics.

## Install

**claude.ai or Claude Desktop**
1. Download [`dist/swipe-studio.zip`](dist/swipe-studio.zip).
2. Open Settings → Capabilities → Skills → Upload skill, and pick the zip.
3. Ask: *"Make a carousel about …"*

**Claude Code, Cursor and other agents (one command)**
```bash
npx skills add praneshpadmanathan-svg/Claude
```

Or copy it by hand:
```bash
git clone https://github.com/praneshpadmanathan-svg/Claude swipe-studio
cp -r swipe-studio/skills/swipe-studio ~/.claude/skills/
```

**Agensi**
It's also listed free on [Agensi](https://agensi.io/skills/swipe-studio-instagram-linkedin-carousel-maker), the AI skills marketplace.

## How it works

1. Claude picks a style and writes the slides as a small JSON spec.
2. `scripts/render.py` lays out every slide, fits each text box between a maximum and a phone-legible minimum, and checks contrast.
3. If anything doesn't fit, it prints which slide to shorten, and Claude rewrites and renders again.
4. You get `slide-01.png …`, `carousel.pdf`, `contact-sheet.png` and `report.json`.

Run it yourself:

```bash
python3 skills/swipe-studio/scripts/render.py examples/study.json out/
python3 skills/swipe-studio/scripts/render.py --list-styles
python3 tests/test_render.py
```

The spec format is documented in [`skills/swipe-studio/SKILL.md`](skills/swipe-studio/SKILL.md). Two complete examples are in [`examples/`](examples).

## FAQ

**Does it post for me?** No. It makes the files; you post them.
**Can I use my own fonts?** Not yet. Six open-source font families are bundled so the look is the same on every machine.
**Emoji?** Not on slides, because the bundled fonts don't include them. Put emoji in the caption.
**Is it really free?** Yes, MIT licensed, including for commercial use.

## Roadmap

- More styles and per-slide background images
- Brand kits: save your colors, handle and favorite style once
- Animated export for Reels

Ideas and style requests are welcome in [Issues](../../issues). If Swipe Studio saved you a Canva session, a star helps other people find it.

## License

Code: [MIT](LICENSE). Bundled fonts (Inter, Fraunces, Playfair Display, Space Grotesk, JetBrains Mono, Caveat): SIL Open Font License 1.1, with license files in `skills/swipe-studio/assets/fonts/`.

Instagram, LinkedIn, TikTok and Threads are trademarks of their owners. This project isn't affiliated with them.

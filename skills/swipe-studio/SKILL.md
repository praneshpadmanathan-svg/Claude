---
name: swipe-studio
description: Designs and renders finished Instagram, LinkedIn, TikTok and Threads carousels as ready-to-post PNG slides plus a LinkedIn PDF, in 8 designer styles, with no Canva and no setup beyond Python and Pillow. Use whenever the user asks for a carousel, swipe post, slide post, LinkedIn document post, Instagram slides, TikTok photo slideshow, or to turn an article, thread, notes, video transcript or idea into slides for social media.
---

# Swipe Studio

You write the carousel and the bundled renderer makes it look designed. You never hand-draw slides with Pillow, HTML or Canva instructions: you write a JSON spec and run `scripts/render.py`.

## Workflow

1. **Get the inputs (ask at most one question, only if missing):** the topic or source text, the platform, and their handle. Default platform: Instagram portrait (also fine for LinkedIn). If they gave a source (article, notes, transcript), use only what it supports.
2. **Pick a style** from the table. Audience and platform decide first (LinkedIn → `clean-corporate`, `swiss-grid` or `midnight-editorial`), topic second. Say which one in one line so they can swap.
3. **Write the slides** using the copy rules below, as a spec JSON file.
4. **Render:** save `spec.json` in the user's working folder (never inside this skill's folder), then run `python3 <this skill's folder>/scripts/render.py /path/to/spec.json /path/to/out`. Absolute paths always work.
5. **Fix and re-render until it prints OK.** Every PROBLEM line means text was too long for a legible size: cut words, never ask for smaller text. Then look at `out/contact-sheet.png` yourself before showing it: check that each slide reads in one glance and nothing looks crowded.
6. **Deliver:** the slide PNGs (`slide-01.png` …), `carousel.pdf` for LinkedIn document posts, and a caption (see below). Show the contact sheet first.

## Styles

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

Brand colors: add `"accent": "#RRGGBB"` (and optionally `"background"`, `"fg"`). The renderer refuses colors that fail 4.5:1 text contrast.

Formats: `"format": "portrait"` (1080×1350, default, best reach), `"square"` (1080×1080), `"story"` (1080×1920, TikTok photo mode and Stories).

## Slide types

| type | fields | use for |
|---|---|---|
| `cover` | `title`, `kicker`?, `subtitle`?, `swipe`? | slide 1, always. `swipe` is the corner hint text, default "Swipe"; set `""` to hide it |
| `point` | `title`, `body`?, `number`? | one idea with a short explanation |
| `list` | `title`, `items` (2–6) | parallel tips or examples |
| `steps` | `title`, `steps` (2–5) | a process in order |
| `stat` | `value`, `label`, `source`? | one striking number; always give a real source |
| `quote` | `quote`, `author`? | a line worth screenshotting |
| `compare` | `title`?, `left_label`, `left`, `right_label`, `right` | myth vs fact, before vs after, don't vs do |
| `cta` | `title`, `body`?, `button`? | last slide, always |

Inline marks in any text: `**bold**`, `==accent==` (colored, or highlighter in `paper-notes`). Accent one to three words per slide, not whole sentences.

## Copy rules (these decide whether people swipe)

- **Slide 1 is the whole game.** Title of 4–10 words that names a problem, a surprising claim, or a specific payoff ("7 Excel shortcuts that save an hour a week"). No vague titles ("Some thoughts on productivity").
- **One idea per slide.** Titles 3–8 words. Body under about 30 words. If you need more, split the slide.
- **6–10 slides** is the sweet spot. Instagram allows up to 20.
- **Keep a promise:** if the cover says 5 tips, deliver exactly 5, numbered with `number` on `point` slides. Put extra slides (an example, a stat) right after the point they support, without a number.
- **Specific beats clever:** numbers, names, examples, exact steps.
- **Last slide asks for one action:** save, share with someone, follow, or comment a keyword. One, not all four.
- **Facts must be true.** Only put a number on a `stat` slide if it comes from their source or a source you can name; never invent statistics or studies. If the number is their own data, write the source the way they described it (e.g. "our team's tracking"). Made-up numbers are fine only inside an obvious example (a sample resume line), never as a claim.
- Plain text only: no emoji (the bundled fonts don't include them) and no hashtags on slides.

## Spec example

```json
{
  "style": "paper-notes",
  "format": "portrait",
  "handle": "@studywithmaya",
  "slides": [
    {"type": "cover", "kicker": "Exam season", "title": "Stop rereading. Do ==this== instead.", "subtitle": "3 study habits that actually stick"},
    {"type": "point", "number": 1, "title": "Test yourself first", "body": "Close the book and write what you remember. **Recall** is what builds memory."},
    {"type": "compare", "title": "Feels productive vs. works", "left_label": "Feels good", "left": ["Highlighting", "Rereading"], "right_label": "Works", "right": ["Practice questions", "Blank-page recall"]},
    {"type": "cta", "title": "Save this for exam week", "body": "You'll want it the night before the test.", "button": "Save this post"}
  ]
}
```

## Caption

After the slides, give a ready-to-paste caption.
- **Instagram:** a first line that restates the hook in new words, 2–4 short lines of value, the one call to action, then 3–5 relevant hashtags on the last line.
- **LinkedIn:** only the first 2 lines show before "see more", so make them the hook. Then 3–5 short paragraphs, the call to action, and 0–3 hashtags. Upload `carousel.pdf` as a document post.
- **TikTok:** one or two short lines plus 3–5 hashtags.
Also give one line of alt text per slide for Instagram and LinkedIn.

## When something goes wrong

- `SPEC ERROR`: fix the JSON field it names.
- `PROBLEM ... does not fit`: shorten that slide's text, or split it into two slides.
- `contrast ... below 4.5:1`: choose a darker or lighter custom color.
- No Pillow: run `pip install pillow`, then render again.
- `font ... unavailable` warning: the fonts folder is missing and the fonts couldn't be downloaded (they load once from Google Fonts' GitHub repo into `~/.cache/swipe-studio/fonts`). The slides still render in a plain font; tell the user the style will look plainer.

Run `python3 scripts/render.py --list-styles` to print the styles.

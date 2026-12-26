#!/usr/bin/env python3
"""Swipe Studio renderer: carousel spec (JSON) -> PNG slides + LinkedIn PDF + contact sheet.

Usage:
  python3 render.py spec.json OUT_DIR
  python3 render.py --list-styles

Needs only Pillow. Fonts (SIL Open Font License) are bundled in ../assets/fonts, or downloaded once if missing.
Exit code 0 = rendered and passed every check, 1 = rendered with problems (see report.json),
2 = bad spec.
"""
import json
import math
import os
import re
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:  # pragma: no cover
    sys.exit("Pillow is required: pip install pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")

FORMATS = {
    "portrait": (1080, 1350),   # Instagram / LinkedIn 4:5 (best reach)
    "square": (1080, 1080),
    "story": (1080, 1920),      # TikTok photo mode / Stories 9:16
}

# Legibility floors in px at 1080 wide. A 1080px slide shows ~2.8x smaller on a phone,
# so 30px body is about 11pt on screen, the smallest comfortable reading size.
MIN_BODY = 30
MIN_TITLE = 52

STYLES = {
    "midnight-editorial": dict(
        label="Midnight Editorial", mood="premium, thoughtful, long-form insight",
        bg=("#0E1628", "#16213A"), fg="#F4EDE1", muted="#A9B1C4", accent="#E3B55B", card="#1B2742",
        head=("Fraunces", 640, {"opsz": 144, "SOFT": 30}), body=("Inter", 400, {}), label_font=("Inter", 600, {}),
        decor="rule", case=None),
    "swiss-grid": dict(
        label="Swiss Grid", mood="bold, modern, design and business",
        bg=("#F5F3EF", "#F5F3EF"), fg="#111111", muted="#5E5E5E", accent="#E4312B", card="#FFFFFF",
        head=("Inter", 860, {"opsz": 32}), body=("Inter", 420, {}), label_font=("Inter", 700, {}),
        decor="grid", case=None),
    "paper-notes": dict(
        label="Paper Notes", mood="friendly, study notes, how-to",
        bg=("#FBF7EE", "#F4EEDF"), fg="#23201B", muted="#6B6457", accent="#FFD84D", accent_text="#B2401D", card="#FFFFFF",
        head=("PlayfairDisplay", 760, {}), body=("Inter", 420, {}), label_font=("Caveat", 700, {}),
        decor="paper", highlight=True, case=None),
    "neon-terminal": dict(
        label="Neon Terminal", mood="tech, AI, coding, hacker",
        bg=("#07090C", "#0C1117"), fg="#E6EDF3", muted="#8B949E", accent="#39FF88", card="#11171F",
        head=("SpaceGrotesk", 700, {}), body=("JetBrainsMono", 420, {}), label_font=("JetBrainsMono", 600, {}),
        decor="glow", case=None),
    "bold-pop": dict(
        label="Bold Pop", mood="loud creator energy, hot takes",
        bg=("#FFE14D", "#FFD23F"), fg="#111111", muted="#3D3A2A", accent="#FF3D7F", accent_text="#E0005A", card="#FFFFFF",
        head=("SpaceGrotesk", 700, {}), body=("Inter", 520, {}), label_font=("SpaceGrotesk", 700, {}),
        decor="blocks", case="upper"),
    "soft-gradient": dict(
        label="Soft Gradient", mood="calm, wellness, lifestyle, personal",
        bg=("#FCE7F3", "#E0E7FF"), fg="#2A2540", muted="#625C7A", accent="#7C5CFF", card="#FFFFFFCC",
        head=("Fraunces", 560, {"opsz": 96, "SOFT": 100}), body=("Inter", 400, {}), label_font=("Inter", 600, {}),
        decor="blobs", case=None),
    "clean-corporate": dict(
        label="Clean Corporate", mood="LinkedIn, B2B, careers, data",
        bg=("#FFFFFF", "#F3F6FB"), fg="#0F1B2D", muted="#55657E", accent="#1F6FEB", card="#F3F6FB",
        head=("Inter", 760, {"opsz": 32}), body=("Inter", 420, {}), label_font=("Inter", 700, {}),
        decor="corner", case=None),
    "chalkboard": dict(
        label="Chalkboard", mood="teaching, school, explainers",
        bg=("#1F3A2E", "#183026"), fg="#F1F5EE", muted="#B9C9BD", accent="#FFD166", card="#244537",
        head=("Caveat", 700, {}), body=("Inter", 420, {}), label_font=("Caveat", 700, {}),
        decor="chalk", case=None, head_scale=1.25),
}

# ---------------------------------------------------------------- fonts

_font_cache = {}
_font_path = {}
FONT_NOTES = []
# If the fonts folder is missing (some marketplaces ship text files only), fetch the same
# open-source fonts once from Google Fonts' GitHub repo into a local cache.
FONT_SOURCES = {
    "Inter": "ofl/inter/Inter%5Bopsz,wght%5D.ttf",
    "Fraunces": "ofl/fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf",
    "PlayfairDisplay": "ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    "SpaceGrotesk": "ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf",
    "JetBrainsMono": "ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
    "Caveat": "ofl/caveat/Caveat%5Bwght%5D.ttf",
}
FALLBACKS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
             "/Library/Fonts/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "C:/Windows/Fonts/arial.ttf"]


def font_file(family):
    if family in _font_path:
        return _font_path[family]
    cache = os.path.join(os.path.expanduser("~"), ".cache", "swipe-studio", "fonts")
    for d in (FONTS, cache):
        p = os.path.join(d, family + ".ttf")
        if os.path.exists(p):
            _font_path[family] = p
            return p
    try:
        import urllib.request
        os.makedirs(cache, exist_ok=True)
        p = os.path.join(cache, family + ".ttf")
        url = "https://raw.githubusercontent.com/google/fonts/main/" + FONT_SOURCES[family]
        with urllib.request.urlopen(url, timeout=20) as r, open(p + ".part", "wb") as out:
            out.write(r.read())
        os.replace(p + ".part", p)
        _font_path[family] = p
        return p
    except Exception:
        for p in FALLBACKS:
            if os.path.exists(p):
                FONT_NOTES.append(f"font {family} unavailable (offline?); used {os.path.basename(p)} instead, so the style will look plainer.")
                _font_path[family] = p
                return p
        raise SystemExit(f"No usable font: put {family}.ttf in {FONTS} or allow access to raw.githubusercontent.com.")


def font(family, weight, size, axes_over=None):
    key = (family, weight, size, tuple(sorted((axes_over or {}).items())))
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(font_file(family), size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            name = a.get("name")
            name = name.decode() if isinstance(name, bytes) else str(name)
            lo, hi, dflt = a["minimum"], a["maximum"], a["default"]
            n = name.lower()
            if n.startswith("weight"):
                v = weight
            elif n.startswith("optical"):
                v = (axes_over or {}).get("opsz", min(max(size * 0.75, lo), hi))
            elif n.startswith("soft"):
                v = (axes_over or {}).get("SOFT", dflt)
            elif n.startswith("wonk"):
                v = (axes_over or {}).get("WONK", 0)
            else:
                v = dflt
            vals.append(max(lo, min(hi, v)))
        f.set_variation_by_axes(vals)
    except (OSError, AttributeError):
        pass  # static font or FreeType without variation support: still renders
    _font_cache[key] = f
    return f


def hexc(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    a = int(c[6:8], 16) if len(c) == 8 else 255
    return (r, g, b, a)


def luminance(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b, _ = hexc(c) if isinstance(c, str) else c
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

# ---------------------------------------------------------------- rich text

TOKEN = re.compile(r"(\*\*|==)")


def parse_rich(text):
    """'Stop **doing** ==this==' -> list of (word, bold, accent, space_after)."""
    bold = acc = False
    runs = []
    for part in TOKEN.split(text or ""):
        if part == "**":
            bold = not bold
            continue
        if part == "==":
            acc = not acc
            continue
        if part:
            runs.append((part, bold, acc))
    words = []
    for chunk, b, a in runs:
        pieces = re.split(r"(\s+)", chunk)
        for p in pieces:
            if not p:
                continue
            if p.isspace():
                if words:
                    w = words[-1]
                    words[-1] = (w[0], w[1], w[2], True, "\n" in p or w[4])
                continue
            words.append((p, b, a, False, False))
    return words


class TextStyle:
    def __init__(self, family, weight, axes, color, accent, bold_weight=None, case=None, highlight=None):
        self.family, self.weight, self.axes = family, weight, axes
        self.color, self.accent = color, accent
        self.bold_weight = bold_weight or min(900, weight + 250)
        self.case = case
        self.highlight = highlight

    def f(self, size, bold=False):
        return font(self.family, self.bold_weight if bold else self.weight, size, self.axes)


def layout_words(words, style, size, width):
    """Greedy wrap. Returns list of lines; each line = list of (text, x, bold, acc, w)."""
    space = style.f(size).getlength(" ")
    lines, cur, x = [], [], 0.0
    for text, b, a, sp, hard in words:
        t = text.upper() if style.case == "upper" else text
        w = style.f(size, b).getlength(t)
        if cur and x + w > width:
            lines.append(cur)
            cur, x = [], 0.0
        if w > width:  # single word too long: caller will shrink
            return None
        cur.append((t, x, b, a, w))
        x += w + (space if sp else 0)
        if hard:
            lines.append(cur)
            cur, x = [], 0.0
    if cur:
        lines.append(cur)
    return lines


def fit(text, style, box_w, box_h, max_size, min_size, lh=1.18, max_lines=None):
    words = parse_rich(text)
    size = max_size
    while size >= min_size:
        lines = layout_words(words, style, size, box_w)
        if lines is not None:
            h = len(lines) * size * lh
            if h <= box_h and (max_lines is None or len(lines) <= max_lines):
                if len(lines) > 1 and len(lines[-1]) == 1:  # avoid a lonely last word
                    for shrink in (0.94, 0.88, 0.82):
                        alt = layout_words(words, style, size, box_w * shrink)
                        if alt and len(alt) == len(lines) and len(alt[-1]) > 1:
                            lines = alt
                            break
                return dict(lines=lines, size=size, lh=lh, height=h, ok=True)
        size -= 2
    lines = layout_words(words, style, min_size, box_w) or [[(text, 0, False, False, box_w)]]
    return dict(lines=lines, size=min_size, lh=lh, height=len(lines) * min_size * lh, ok=False)


def draw_fit(draw, fitted, style, x, y, align="left", box_w=None):
    size, lh = fitted["size"], fitted["lh"]
    for i, line in enumerate(fitted["lines"]):
        lw = (line[-1][1] + line[-1][4]) if line else 0
        dx = 0
        if align == "center" and box_w:
            dx = (box_w - lw) / 2
        ly = y + i * size * lh
        for t, wx, b, a, w in line:
            col = style.color
            if a:
                if style.highlight:
                    pad = size * 0.08
                    draw.rectangle([x + dx + wx - pad, ly + size * 0.42, x + dx + wx + w + pad, ly + size * 1.02],
                                   fill=hexc(style.highlight))
                else:
                    col = style.accent
            draw.text((x + dx + wx, ly), t, font=style.f(size, b), fill=hexc(col))
    return y + fitted["height"]

# ---------------------------------------------------------------- backgrounds & decor


def background(W, H, st):
    a, b = hexc(st["bg"][0]), hexc(st["bg"][1])
    img = Image.new("RGB", (W, H), a[:3])
    if a != b:
        top = Image.new("RGB", (W, H), b[:3])
        mask = Image.linear_gradient("L").resize((W, H))
        if st["decor"] == "blobs":
            mask = mask.rotate(-35, expand=False)
        img = Image.composite(top, img, mask)
    return img


def decorate(img, st, idx, total, W, H):
    d = ImageDraw.Draw(img, "RGBA")
    acc, fg = hexc(st["accent"]), hexc(st["fg"])
    kind = st["decor"]
    if kind == "grid":
        for gx in range(0, W, 90):
            d.line([(gx, 0), (gx, H)], fill=(0, 0, 0, 14), width=1)
        for gy in range(0, H, 90):
            d.line([(0, gy), (W, gy)], fill=(0, 0, 0, 14), width=1)
        d.rectangle([0, 0, 22, H], fill=acc)
    elif kind == "paper":
        for gy in range(220, H - 60, 56):
            d.line([(70, gy), (W - 70, gy)], fill=(80, 110, 160, 30), width=2)
        d.line([(120, 0), (120, H)], fill=(220, 90, 90, 60), width=2)
    elif kind == "glow":
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.ellipse([W * 0.45, -H * 0.25, W * 1.4, H * 0.45], fill=acc[:3] + (60,))
        glow = glow.filter(ImageFilter.GaussianBlur(140))
        img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        for gy in range(0, H, 6):
            d.line([(0, gy), (W, gy)], fill=(255, 255, 255, 6), width=1)
    elif kind == "blobs":
        bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bl)
        bd.ellipse([-W * 0.3, H * 0.62, W * 0.55, H * 1.25], fill=acc[:3] + (55,))
        bd.ellipse([W * 0.62, -H * 0.18, W * 1.3, H * 0.32], fill=(255, 170, 200, 90))
        bl = bl.filter(ImageFilter.GaussianBlur(90))
        img = Image.alpha_composite(img.convert("RGBA"), bl).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
    elif kind == "blocks":
        d.rectangle([W - 24, 0, W, H], fill=acc)
        d.rectangle([0, 0, W, 16], fill=fg)
    elif kind == "corner":
        d.rectangle([0, 0, W, 14], fill=acc)
        d.polygon([(W, H - 260), (W, H), (W - 260, H)], fill=acc[:3] + (28,))
    elif kind == "chalk":
        import random
        rnd = random.Random(idx * 7 + 3)
        for _ in range(900):
            x, y = rnd.randrange(W), rnd.randrange(H)
            d.point((x, y), fill=(255, 255, 255, rnd.randrange(10, 35)))
        d.rectangle([0, H - 26, W, H], fill=(110, 80, 50, 255))
    elif kind == "rule":
        d.rectangle([90, 96, 150, 100], fill=acc)
    return img

# ---------------------------------------------------------------- slide chrome


class Ctx:
    def __init__(self, spec, st, W, H):
        self.spec, self.st, self.W, self.H = spec, st, W, H
        self.M = 96 if W >= 1080 else 72
        hs = st.get("head_scale", 1.0)
        acc_text = st.get("accent_text", st["accent"])
        hl = st["accent"] if st.get("highlight") else None
        self.head = TextStyle(st["head"][0], st["head"][1], st["head"][2], st["fg"], acc_text,
                              case=st.get("case"), highlight=hl)
        self.head_scale = hs
        self.body = TextStyle(st["body"][0], st["body"][1], st["body"][2], st["fg"], acc_text, highlight=hl)
        self.muted = TextStyle(st["body"][0], st["body"][1], st["body"][2], st["muted"], acc_text)
        self.label = TextStyle(st["label_font"][0], st["label_font"][1], st["label_font"][2], st["muted"], acc_text)
        self.problems = []


def chrome(img, cx, idx, total, slide):
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M, st = cx.W, cx.H, cx.M, cx.st
    lab = cx.label
    lsize = 34 if lab.family != "Caveat" else 44
    handle = cx.spec.get("handle", "")
    top_y = 60
    if handle:
        d.text((M, top_y), handle, font=lab.f(lsize), fill=hexc(st["muted"]))
    counter = f"{idx + 1:02d}/{total:02d}"
    cw = lab.f(lsize).getlength(counter)
    d.text((W - M - cw, top_y), counter, font=lab.f(lsize), fill=hexc(st["muted"]))
    # progress bar
    by = H - 54
    d.rounded_rectangle([M, by, W - M, by + 6], radius=3, fill=hexc(st["muted"])[:3] + (60,))
    d.rounded_rectangle([M, by, M + (W - 2 * M) * (idx + 1) / total, by + 6], radius=3, fill=hexc(st["accent"]))
    if slide["type"] == "cover":
        t = slide.get("swipe", "Swipe") + "  "
        f = lab.f(lsize)
        af = font("Inter", 700, 34)
        tw = f.getlength(t) + af.getlength("\u2192")
        col = hexc(st.get("accent_text", st["accent"]))
        d.text((W - M - tw, by - 64), t, font=f, fill=col)
        d.text((W - M - af.getlength("\u2192"), by - 61 + (lsize - 34) * 0.5), "\u2192", font=af, fill=col)


def need(slide, *keys):
    miss = [k for k in keys if not slide.get(k)]
    if miss:
        raise ValueError(f"slide type '{slide['type']}' needs: {', '.join(miss)}")


def put(cx, d, text, style, x, y, w, h, mx, mn, where, lh=1.18, align="left", max_lines=None):
    if not text:
        return y
    if style is cx.head:
        mx, mn = int(mx * cx.head_scale), int(mn * cx.head_scale)
    ft = fit(text, style, w, h, mx, mn, lh, max_lines)
    if not ft["ok"]:
        cx.problems.append(f"{where}: text does not fit even at {mn}px. Cut words.")
    return draw_fit(d, ft, style, x, y, align, w)


def card(d, cx, box, radius=28):
    c = cx.st.get("card")
    if c:
        d.rounded_rectangle(box, radius=radius, fill=hexc(c))

# ---------------------------------------------------------------- slide types


def s_cover(img, cx, s, where):
    need(s, "title")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    if s.get("kicker"):
        k = s["kicker"].upper()
        f = cx.label.f(34 if cx.label.family != "Caveat" else 46)
        tw = f.getlength(k)
        d.rounded_rectangle([M, y, M + tw + 44, y + 62], radius=31, fill=hexc(cx.st["accent"])[:3] + (40,))
        d.text((M + 22, y + 12), k, font=f, fill=hexc(cx.st.get("accent_text", cx.st["accent"])))
        y += 110
    y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.48, 150, MIN_TITLE + 20, where + " title", lh=1.06)
    y += 36
    put(cx, d, s.get("subtitle"), cx.muted, M, y, w, H * 0.25, 46, MIN_BODY + 4, where + " subtitle", lh=1.3)


def s_point(img, cx, s, where):
    need(s, "title")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 30
    if s.get("number") is not None:
        num = str(s["number"])
        f = font(cx.head.family, cx.head.weight, int(190 * cx.head_scale), cx.head.axes)
        d.text((M - 6, y - 30), num, font=f, fill=hexc(cx.st["accent"]))
        y += int(210 * cx.head_scale)
    y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.3, 96, MIN_TITLE, where + " title", lh=1.08)
    y += 40
    put(cx, d, s.get("body"), cx.body, M, y, w, H - 330 - y, 54, MIN_BODY, where + " body", lh=1.36)


def s_list(img, cx, s, where):
    need(s, "title", "items")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.22, 88, MIN_TITLE, where + " title", lh=1.08) + 50
    items = s["items"]
    if not 2 <= len(items) <= 6:
        cx.problems.append(f"{where}: use 2 to 6 items (has {len(items)}).")
    avail = H - 330 - y
    gap = 24
    size = 52
    while True:
        fits = [fit(it, cx.body, w - 120, 10 ** 6, size, size, 1.3) for it in items]
        total = sum(f["height"] + 48 for f in fits) + gap * (len(items) - 1)
        if total <= avail or size <= MIN_BODY:
            break
        size -= 2
    if total > avail:
        cx.problems.append(f"{where}: items too long to fit at {MIN_BODY}px. Cut words or items.")
    for ft in fits:
        bh = ft["height"] + 48
        card(d, cx, [M, y, W - M, y + bh], 24)
        dot = 18
        dy = y + 24 + ft["size"] * 0.42
        d.ellipse([M + 34, dy, M + 34 + dot, dy + dot], fill=hexc(cx.st["accent"]))
        draw_fit(d, ft, cx.body, M + 84, y + 24)
        y += bh + gap


def s_steps(img, cx, s, where):
    need(s, "title", "steps")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.2, 84, MIN_TITLE, where + " title", lh=1.08) + 56
    steps = s["steps"]
    if not 2 <= len(steps) <= 5:
        cx.problems.append(f"{where}: use 2 to 5 steps (has {len(steps)}).")
    r = 38
    tw = w - 2 * r - 34
    avail = H - 330 - y
    gap = 44
    size = 50
    while True:
        fits = [fit(it, cx.body, tw, 10 ** 6, size, size, 1.3) for it in steps]
        total = sum(max(f["height"], 2 * r) for f in fits) + gap * (len(steps) - 1)
        if total <= avail or size <= MIN_BODY:
            break
        size -= 2
    if total > avail:
        cx.problems.append(f"{where}: steps too long to fit at {MIN_BODY}px. Cut words.")
    nf = font(cx.head.family if cx.head.family != "Caveat" else "Inter", 800, 40)
    txt_col = "#111111" if luminance(cx.st["accent"]) > 0.4 else "#FFFFFF"
    for i, ft in enumerate(fits):
        rowh = max(ft["height"], 2 * r)
        if i < len(fits) - 1:
            d.line([(M + r, y + 2 * r + 6), (M + r, y + rowh + gap - 6)], fill=hexc(cx.st["muted"])[:3] + (110,), width=4)
        d.ellipse([M, y, M + 2 * r, y + 2 * r], fill=hexc(cx.st["accent"]))
        n = str(i + 1)
        nw = nf.getlength(n)
        d.text((M + r - nw / 2, y + r - 26), n, font=nf, fill=hexc(txt_col))
        draw_fit(d, ft, cx.body, M + 2 * r + 34, y + max(0, (2 * r - ft["size"] * 1.3) / 2))
        y += rowh + gap


def s_stat(img, cx, s, where):
    need(s, "value", "label")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    vst = TextStyle(cx.head.family, cx.head.weight, cx.head.axes, cx.st["accent"], cx.st["accent"])
    ft = fit(s["value"], vst, w, H * 0.3, int(300 * cx.head_scale), 120, 1.0, max_lines=1)
    if not ft["ok"]:
        cx.problems.append(f"{where} value: too long for one line. Shorten it.")
    y = draw_fit(d, ft, vst, M, y) + 40
    y = put(cx, d, s["label"], cx.head, M, y, w, H * 0.28, 72, MIN_TITLE - 8, where + " label", lh=1.12) + 30
    if s.get("source"):
        put(cx, d, "Source: " + s["source"], cx.muted, M, y + 10, w, 90, 32, 30, where + " source", lh=1.2)


def s_quote(img, cx, s, where):
    need(s, "quote")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    qf = font("Fraunces", 700, 300, {"opsz": 144})
    d.text((M - 10, 0), "\u201c", font=qf, fill=hexc(cx.st["accent"]))
    y = 240
    y = put(cx, d, s["quote"], cx.head, M, y, w, H * 0.45, 84, MIN_TITLE - 6, where + " quote", lh=1.15) + 46
    if s.get("author"):
        put(cx, d, "\u2014 " + s["author"], cx.muted, M, y, w, 120, 40, MIN_BODY, where + " author")


def s_compare(img, cx, s, where):
    need(s, "left", "right")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    if s.get("title"):
        y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.18, 80, MIN_TITLE, where + " title", lh=1.08) + 44
    gap = 28
    cw = (w - gap) / 2
    cols = [(s.get("left_label", "Before"), s["left"], False), (s.get("right_label", "After"), s["right"], True)]
    cols = [(a, b if isinstance(b, list) else [b], c) for a, b, c in cols]
    avail = H - 330 - y - 110
    size = 44
    while True:
        allf = [[fit(it, cx.body, cw - 60 - size * 1.1, 10 ** 6, size, size, 1.25)
                 for it in items] for _, items, good in cols]
        colh = [sum(f["height"] for f in fs) + 26 * (len(fs) - 1) for fs in allf]
        if max(colh) <= avail or size <= MIN_BODY - 2:
            break
        size -= 2
    if max(colh) > avail:
        cx.problems.append(f"{where}: columns too long. Cut words or items.")
    boxh = max(colh) + 110 + 40
    for ci, (lab, items, good) in enumerate(cols):
        x0 = M + ci * (cw + gap)
        card(d, cx, [x0, y, x0 + cw, y + boxh], 26)
        if good:
            d.rounded_rectangle([x0, y, x0 + cw, y + 10], radius=5, fill=hexc(cx.st["accent"]))
        lf = cx.label.f(36 if cx.label.family != "Caveat" else 50, True)
        col = cx.st.get("accent_text", cx.st["accent"]) if good else cx.st["muted"]
        d.text((x0 + 30, y + 34), lab.upper() if cx.label.family != "Caveat" else lab, font=lf, fill=hexc(col))
        iy = y + 110
        mf = font("Inter", 700, allf[ci][0]["size"] if allf[ci] else size)
        for ft in allf[ci]:
            mark = "\u2713" if good else "\u00d7"
            d.text((x0 + 30, iy), mark, font=mf, fill=hexc(cx.st.get("accent_text", cx.st["accent"]) if good else cx.st["muted"]))
            draw_fit(d, ft, cx.body, x0 + 30 + ft["size"] * 1.1, iy)
            iy += ft["height"] + 26


def s_cta(img, cx, s, where):
    need(s, "title")
    d = ImageDraw.Draw(img, "RGBA")
    W, H, M = cx.W, cx.H, cx.M
    w = W - 2 * M
    y = 0
    y = put(cx, d, s["title"], cx.head, M, y, w, H * 0.3, 110, MIN_TITLE, where + " title", lh=1.06) + 40
    y = put(cx, d, s.get("body"), cx.muted, M, y, w, H * 0.2, 44, MIN_BODY, where + " body", lh=1.35) + 60
    btn = s.get("button")
    if btn:
        f = cx.body.f(42, True)
        tw = f.getlength(btn)
        bx1 = M + tw + 96
        d.rounded_rectangle([M, y, bx1, y + 100], radius=50, fill=hexc(cx.st["accent"]))
        tc = "#111111" if luminance(cx.st["accent"]) > 0.4 else "#FFFFFF"
        d.text((M + 48, y + 24), btn, font=f, fill=hexc(tc))


TYPES = dict(cover=s_cover, point=s_point, list=s_list, steps=s_steps, stat=s_stat,
             quote=s_quote, compare=s_compare, cta=s_cta)

# ---------------------------------------------------------------- main


def resolve_style(spec):
    name = spec.get("style", "midnight-editorial")
    if name not in STYLES:
        raise ValueError(f"unknown style '{name}'. Options: {', '.join(STYLES)}")
    st = dict(STYLES[name])
    for k in ("accent", "fg", "muted", "card"):
        if spec.get(k):
            st[k] = spec[k]
    if spec.get("background"):
        bg = spec["background"]
        st["bg"] = (bg, bg) if isinstance(bg, str) else tuple(bg)
    return name, st


def contact_sheet(paths, out, W, H):
    n = len(paths)
    cols = min(5, n)
    rows = math.ceil(n / cols)
    tw = 300
    th = int(tw * H / W)
    pad = 24
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (230, 230, 232))
    for i, p in enumerate(paths):
        im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        r, c = divmod(i, cols)
        sheet.paste(im, (pad + c * (tw + pad), pad + r * (th + pad)))
    sheet.save(out)


def render(spec, out_dir):
    name, st = resolve_style(spec)
    fmt = spec.get("format", "portrait")
    if fmt not in FORMATS:
        raise ValueError(f"unknown format '{fmt}'. Options: {', '.join(FORMATS)}")
    W, H = FORMATS[fmt]
    slides = spec.get("slides") or []
    if not slides:
        raise ValueError("spec has no slides")
    os.makedirs(out_dir, exist_ok=True)
    cx = Ctx(spec, st, W, H)
    warnings = []
    if not 3 <= len(slides) <= 20:
        warnings.append(f"{len(slides)} slides: Instagram allows up to 20; 6 to 10 usually performs best.")
    if slides[0].get("type") != "cover":
        warnings.append("first slide is not a cover: the first slide is the hook, make it type 'cover'.")
    for nm, fg_key in (("text", "fg"), ("muted text", "muted")):
        cr = min(contrast(st[fg_key], st["bg"][0]), contrast(st[fg_key], st["bg"][1]))
        if cr < 4.5:
            cx.problems.append(f"{nm} contrast {cr:.1f}:1 is below 4.5:1. Pick another color.")
    acr = min(contrast(st.get("accent_text", st["accent"]), st["bg"][0]), contrast(st.get("accent_text", st["accent"]), st["bg"][1]))
    if acr < 3.0:
        cx.problems.append(f"accent color contrast {acr:.1f}:1 is below 3:1 for highlighted words. Pick a darker/lighter accent.")
    paths = []
    for i, s in enumerate(slides):
        t = s.get("type")
        if t not in TYPES:
            raise ValueError(f"slide {i + 1}: unknown type '{t}'. Options: {', '.join(TYPES)}")
        nwords = sum(len(re.findall(r"\w+", str(v))) for k, v in s.items() if k not in ("type", "number"))
        if nwords > 45:
            warnings.append(f"slide {i + 1} has {nwords} words; carousel slides read best under about 40. Consider splitting it.")
        img = background(W, H, st)
        img = decorate(img, st, i, len(slides), W, H)
        layer = Image.new("RGBA", (W, H * 2), (0, 0, 0, 0))
        TYPES[t](layer, cx, s, f"slide {i + 1} ({t})")
        box = layer.getbbox()
        if box:
            top, bottom = 150, H - 120
            ch = box[3] - box[1]
            if ch > bottom - top:
                cx.problems.append(f"slide {i + 1} ({t}): content is taller than the slide. Cut words.")
            anchor = {"point": 0.2, "list": 0.15, "steps": 0.15, "compare": 0.15}.get(t)
            if anchor is not None and ch <= bottom - H * anchor:
                dest = H * anchor  # fixed top, so numbers and titles don't jump between slides
            else:
                bias = 0.42 if t == "cover" else 0.47
                dest = top + max(0, (bottom - top - ch)) * (bias / 0.5) * 0.5
            crop = layer.crop((0, box[1], W, box[3]))
            base = img.convert("RGBA")
            base.alpha_composite(crop, (0, int(dest)))
            img = base.convert("RGB")
        chrome(img, cx, i, len(slides), s)
        p = os.path.join(out_dir, f"slide-{i + 1:02d}.png")
        img.convert("RGB").save(p, optimize=True)
        paths.append(p)
    imgs = [Image.open(p).convert("RGB") for p in paths]
    pdf = os.path.join(out_dir, "carousel.pdf")
    imgs[0].save(pdf, save_all=True, append_images=imgs[1:], resolution=144)
    contact_sheet(paths, os.path.join(out_dir, "contact-sheet.png"), W, H)
    warnings.extend(dict.fromkeys(FONT_NOTES))
    checks = {k: round(min(contrast(st[k], st["bg"][0]), contrast(st[k], st["bg"][1])), 1) for k in ("fg", "muted")}
    report = dict(style=name, format=fmt, size=[W, H], slide_count=len(slides), slides=paths, pdf=pdf,
                  contact_sheet=os.path.join(out_dir, "contact-sheet.png"), accent=st["accent"],
                  contrast=checks, problems=cx.problems, warnings=warnings, ok=not cx.problems)
    with open(os.path.join(out_dir, "report.json"), "w") as fh:
        json.dump(report, fh, indent=2)
    return report


def main(argv):
    if argv and argv[0] == "--list-styles":
        for k, v in STYLES.items():
            print(f"{k:20s} {v['label']}: {v['mood']}")
        return 0
    if len(argv) != 2:
        print(__doc__)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as fh:
            spec = json.load(fh)
        rep = render(spec, argv[1])
    except (ValueError, json.JSONDecodeError) as e:
        print(f"SPEC ERROR: {e}")
        return 2
    print(f"Rendered {rep['slide_count']} slides ({rep['style']}, {rep['format']}, accent {rep['accent']}) to {argv[1]}")
    print(f"Text contrast {rep['contrast']['fg']}:1, muted text {rep['contrast']['muted']}:1 (need 4.5:1)")
    for w in rep["warnings"]:
        print("warning:", w)
    for p in rep["problems"]:
        print("PROBLEM:", p)
    print("OK" if rep["ok"] else "FIX THE PROBLEMS ABOVE, then render again.")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

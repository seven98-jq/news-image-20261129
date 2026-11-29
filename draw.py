#!/usr/bin/env python3
"""Draw the 29 November 2026 newspaper front page for make.fun
bounty news-image-20261129. Hand-drawn with Pillow only: no external
images, no network. Output: entry.png, 1024x1024, under 1 MiB.

Stories (all reported on Sunday, 29 November 2026):
  1. Spain votes in a snap general election (headline)
  2. Pakistan sends troops to Saudi Arabia as Houthi attacks go on
  3. Zelenskyy: Kyiv ready for a ceasefire on the front line
  4. Netanyahu and Eisenkot open unity government talks
  5. Duterte's ICC trial opens on Monday
  6. Magnitude 6.2 quake shakes Kamchatka
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 36
CONTENT_W = W - 2 * MARGIN

INK = (17, 17, 17)
PAPER = (253, 253, 248)
ACCENT = (158, 27, 27)   # dark red, used for kickers only
GREY = (90, 90, 90)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(path, text, size, max_width, draw):
    """Shrink the font until the text fits max_width."""
    while size > 10:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_width:
            return f
        size -= 2
    return font(path, size)


def wrap(draw, text, f, max_width):
    """Wrap text into lines that fit max_width. Returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, lh, fill=INK):
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def kicker(draw, x, y, text):
    f = font(SANS_BOLD, 19)
    draw.text((x, y), text, font=f, fill=ACCENT)
    return y + 24


def story_block(draw, x, y, width, kicker_text, headline, body,
                head_size=27, body_size=19, max_body_lines=3):
    """One story: kicker, headline, body. Returns y after the block."""
    y = kicker(draw, x, y, kicker_text)
    hf = font(SERIF_BOLD, head_size)
    lines = wrap(draw, headline, hf, width)
    y = draw_lines(draw, x, y, lines, hf, head_size + 6)
    y += 4
    bf = font(SANS, body_size)
    blines = wrap(draw, body, bf, width)[:max_body_lines]
    y = draw_lines(draw, x, y, blines, bf, body_size + 6)
    return y


def draw_ballot_box(draw, x0, y0, x1, y1):
    """Small hand-drawn ballot box with a ballot paper and a tick."""
    # ballot paper sticking out of the slot (a tilted quad), bottom
    # edge tucked inside the lid so it reads as inserted
    paper = [(x0 + 88, y0 - 56), (x0 + 142, y0 - 62),
             (x0 + 152, y0 + 10), (x0 + 98, y0 + 16)]
    draw.polygon(paper, fill=(255, 255, 255), outline=INK, width=2)
    # tick on the ballot
    draw.line([(x0 + 108, y0 - 32), (x0 + 118, y0 - 20),
               (x0 + 136, y0 - 46)], fill=ACCENT, width=4)
    # lid and slot
    draw.rectangle([x0, y0, x1, y0 + 16], outline=INK, width=3)
    draw.line([(x0 + 52, y0 + 8), (x1 - 52, y0 + 8)], fill=INK, width=3)
    # box body
    draw.rectangle([x0 + 8, y0 + 16, x1 - 8, y1], outline=INK, width=3)
    # ballot slot label
    f = font(SANS_BOLD, 17)
    label = "350 SEATS IN PLAY"
    tw = draw.textlength(label, font=f)
    draw.text((x0 + (x1 - x0 - tw) / 2, y0 + 40), label, font=f, fill=INK)


def draw_seismograph(draw, x0, y0, x1, y1):
    """Small seismograph panel: boxed zig-zag trace, kept inside the box."""
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=2)
    f = font(SANS_BOLD, 16)
    draw.text((x0 + 8, y0 + 4), "M 6.2", font=f, fill=INK)
    top = y0 + 24
    mid = (top + y1) // 2
    span = (y1 - top) // 2 - 4
    pts = []
    n = 26
    step = (x1 - x0 - 16) / n
    base = [0, 0.15, -0.25, 0.9, -1.0, 0.35, -0.15, 0.1]
    for i in range(n + 1):
        px = x0 + 8 + i * step
        amp = base[i % 8] * span
        if i in (10, 11, 12):
            amp *= 1.3
        amp = max(-span, min(span, amp))
        pts.append((px, mid + amp))
    draw.line(pts, fill=ACCENT, width=2)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # page frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)

    # ---- masthead ----
    y = 30
    f_small = font(SANS, 19)
    small = "THE DAY'S WORLD NEWS, IN ONE IMAGE"
    tw = d.textlength(small, font=f_small)
    d.text(((W - tw) / 2, y), small, font=f_small, fill=GREY)

    title = "THE WORLD IN ONE PAGE"
    tf = fit_font(SERIF_BOLD, title, 58, CONTENT_W, d)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 56), title, font=tf, fill=INK)

    d.line([(MARGIN, 128), (W - MARGIN, 128)], fill=INK, width=3)
    f_date = font(SANS_BOLD, 26)
    date = "Sunday, 29 November 2026"
    tw = d.textlength(date, font=f_date)
    d.text(((W - tw) / 2, 140), date, font=f_date, fill=INK)
    d.line([(MARGIN, 176), (W - MARGIN, 176)], fill=INK, width=1)

    # ---- headline story: Spain ----
    y = 192
    y = kicker(d, MARGIN, y, "SPAIN VOTES  •  MADRID")
    hf = fit_font(SERIF_BOLD,
                  "Spain votes as far right eyes a role in government",
                  46, CONTENT_W, d)
    head_lines = wrap(d, "Spain votes as far right eyes a role in government",
                      hf, CONTENT_W)
    y = draw_lines(d, MARGIN, y, head_lines, hf, 52)
    y += 6
    deck_x = MARGIN
    deck_w = 600
    df = font(SANS, 22)
    deck = ("Spaniards voted on Sunday in a snap general election. The "
            "conservative People's Party was tipped to finish first and "
            "need the far-right Vox to govern \u2014 ending eight years "
            "of Pedro S\u00e1nchez in office.")
    deck_lines = wrap(d, deck, df, deck_w)
    draw_lines(d, deck_x, y, deck_lines, df, 28)
    draw_ballot_box(d, 730, y + 44, 970, y + 140)
    y += 124

    # divider
    d.line([(MARGIN, y + 6), (W - MARGIN, y + 6)], fill=INK, width=2)
    y += 22

    # ---- row A: two stories ----
    col_w = (CONTENT_W - 20) // 2
    col2_x = MARGIN + col_w + 20
    y_a = y
    end_a1 = story_block(
        d, MARGIN, y_a, col_w,
        "MIDDLE EAST",
        "Pakistan sends troops to Saudi Arabia",
        "Pakistan said it deployed troops to Saudi Arabia after Houthi "
        "missile and drone attacks, as the Saudi-led coalition hit back.")
    end_a2 = story_block(
        d, col2_x, y_a, col_w,
        "UKRAINE",
        "Zelenskyy: Kyiv ready for a front-line ceasefire",
        "Zelenskyy told Al Jazeera that Ukraine is ready for a "
        "ceasefire along the current front line, calling it a very big "
        "compromise.")
    y = max(end_a1, end_a2) + 12
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 14

    # ---- row B: two stories ----
    y_b = y
    end_b1 = story_block(
        d, MARGIN, y_b, col_w,
        "ISRAEL",
        "Netanyahu and Eisenkot open unity talks",
        "Caretaker PM Benjamin Netanyahu and rival Gadi Eisenkot met on "
        "Sunday to discuss a unity government and a rotating "
        "premiership.")
    end_b2 = story_block(
        d, col2_x, y_b, col_w,
        "THE HAGUE",
        "Duterte's ICC trial opens on Monday",
        "Former president Rodrigo Duterte faces trial at the ICC over "
        "alleged crimes against humanity in his drugs war. Proceedings "
        "open on Monday.")
    y = max(end_b1, end_b2) + 12
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 14

    # ---- row C: Kamchatka, full width with seismograph ----
    y = kicker(d, MARGIN, y, "RUSSIA")
    hf = font(SERIF_BOLD, 28)
    d.text((MARGIN, y), "Magnitude 6.2 quake shakes Kamchatka",
           font=hf, fill=INK)
    y += 34
    bf = font(SANS, 19)
    body = ("A magnitude 6.2 quake struck 72 km from "
            "Petropavlovsk-Kamchatsky early on Sunday, waking residents "
            "in a blizzard. No tsunami threat.")
    blines = wrap(d, body, bf, 720)[:2]
    draw_lines(d, MARGIN, y, blines, bf, 25)
    draw_seismograph(d, 766, y - 6, 988, y + 56)
    y += 68

    # ---- footer ----
    d.line([(MARGIN, 990), (W - MARGIN, 990)], fill=INK, width=1)
    f_foot = font(SANS, 15)
    foot = ("All six stories report events of Sunday, 29 November 2026.")
    tw = d.textlength(foot, font=f_foot)
    d.text(((W - tw) / 2, 996), foot, font=f_foot, fill=GREY)

    assert y <= 990, f"layout overflow: y={y}"
    img.save(out_path, format="PNG")
    print(f"wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()

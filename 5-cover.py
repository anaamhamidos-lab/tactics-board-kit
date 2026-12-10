#!/usr/bin/env python3
"""Vertical cover for a Tactics Board FC Short: frame + headline."""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_HEAD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBlack.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"


def cover(video, t, out, line1, line2, accent=(0, 230, 118)):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t), "-i", video,
                    "-frames:v", "1", "/tmp/_c.png"], check=True)
    raw = Image.open("/tmp/_c.png").convert("RGB")
    if raw.size != (1080, 1920):
        raw = raw.resize((1080, 1920))
    board = raw.crop((0, 250, 1080, 1470))          # board only, no captions
    img = Image.new("RGB", (1080, 1920), (9, 13, 22))
    img.paste(board, (0, 430))
    img = img.filter(ImageFilter.GaussianBlur(0.4))
    # darken top third so the headline reads
    scrim = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(scrim)
    for y in range(0, 470):
        a = int(235 * (1 - y / 470) ** 1.3)
        d.rectangle([0, y, 1080, y + 1], fill=(6, 10, 18, a))
    img = Image.alpha_composite(img.convert("RGBA"), scrim).convert("RGB")
    d = ImageDraw.Draw(img)

    def fit(text, size, maxw, fill):
        while size > 30:
            f = ImageFont.truetype(FONT_HEAD, size)
            if d.textlength(text, font=f) <= maxw:
                break
            size -= 4
        f = ImageFont.truetype(FONT_HEAD, size)
        tw = d.textlength(text, font=f)
        return f, tw, size

    y = 150
    for i, line in enumerate([line1, line2]):
        if not line:
            continue
        f, tw, size = fit(line, 132, 960, None)
        col = accent if i == 1 else (255, 255, 255)
        d.text(((1080 - tw) / 2 + 4, y + 6), line, font=f, fill=(0, 0, 0))
        d.text(((1080 - tw) / 2, y), line, font=f, fill=col)
        y += int(size * 1.06)
    # brand chip
    fb = ImageFont.truetype(FONT_BOLD, 40)
    label = "TACTICS BOARD FC"
    tw = d.textlength(label, font=fb)
    d.rounded_rectangle([(1080 - tw) / 2 - 50, 60, (1080 + tw) / 2 + 30, 138], radius=39,
                        fill=(16, 24, 36), outline=(80, 96, 118), width=2)
    d.rounded_rectangle([(1080 - tw) / 2 - 34, 78, (1080 - tw) / 2 - 24, 120], radius=4, fill=accent)
    d.text(((1080 - tw) / 2, 74), label, font=fb, fill=(232, 240, 250))
    img.save(out, quality=95)
    return out


if __name__ == "__main__":
    v, t, out, l1, l2 = sys.argv[1:6]
    print(cover(v, float(t), out, l1, l2))

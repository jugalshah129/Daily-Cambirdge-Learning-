#!/usr/bin/env python3
"""Generate pre-rendered Gujarati nanny PDF + PNG sheet per day from data/days.json.
Run locally or in GitHub Actions; site links the finished files, no phone-side generation."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GU = "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf"
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GUB = "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H = 1240, 1754  # A4 @150dpi

def font(path, size):
    return ImageFont.truetype(path, size)

def emoji(draw, xy, ch, size=64):
    try:
        draw.text(xy, ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    except Exception:
        draw.text(xy, ch, font=font(GU, size), fill="#1c2a1e")

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def sheet(day):
    img = Image.new("RGB", (W, H), "#f6f7f2")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 210], fill="#1e6b3a")
    emoji(d, (50, 45), day["icon"])
    d.text((190, 45), f"દિવસ {day['day']}: {day['title_gu']}", font=font(GUB, 52), fill="white")
    d.text((190, 125), f"{day['date']}  -  સવારે કરો  -  ૩૦ મિનિટ", font=font(GU, 36), fill="#dff0e2")
    y = 245
    d.text((50, y), "પહેલાં આ લો:", font=font(GUB, 40), fill="#1e6b3a"); y += 70
    x = 50
    for ic, name in day["materials"]:
        d.rounded_rectangle([x, y, x+170, y+150], 18, fill="white")
        emoji(d, (x+45, y+12), ic)
        for j, ln in enumerate(wrap(d, name, font(EN, 20), 160)[:2]):
            d.text((x+85, y+108+j*26), ln, font=font(EN, 20), fill="#333", anchor="ma")
        x += 185
        if x > W-200: x = 50; y += 165
    y += 185
    for i, s in enumerate(day["nanny"], 1):
        d.rounded_rectangle([50, y, W-50, y+185], 20, fill="white")
        d.ellipse([75, y+25, 145, y+95], fill="#1e6b3a")
        d.text((110, y+38), str(i), font=font(GUB, 42), fill="white", anchor="ma")
        emoji(d, (175, y+35), s["icon"])
        d.text((330, y+22), s["gu"], font=font(GUB, 42), fill="#1c2a1e")
        d.rounded_rectangle([330, y+88, W-190, y+160], 12, fill="#fff7dd")
        d.text((350, y+102), f"\u201c{s['say']}\u201d", font=font(GU, 34), fill="#5a4300")
        d.text((W-165, y+30), f"{s['min']} min", font=font(GUB, 34), fill="#1e6b3a")
        d.rectangle([W-150, y+105, W-95, y+160], outline="#1e6b3a", width=5)
        y += 205
    d.rounded_rectangle([50, y, W//2-25, y+130], 18, fill="#fff3e0", outline="#ef8f00", width=4)
    d.text((75, y+15), "X  ન કરો", font=font(GUB, 36), fill="#b25f00")
    for j, ln in enumerate(wrap(d, day["dont_gu"], font(GU, 30), W//2-130)[:2]):
        d.text((75, y+62+j*36), ln, font=font(GU, 30), fill="#333")
    d.rounded_rectangle([W//2+25, y, W-50, y+130], 18, fill="#ffe9e9", outline="#d64545", width=4)
    d.text((W//2+50, y+15), "!  ધ્યાન રાખો", font=font(GUB, 36), fill="#b02a2a")
    for j, ln in enumerate(wrap(d, day["safety_gu"], font(GU, 30), W//2-130)[:2]):
        d.text((W//2+50, y+62+j*36), ln, font=font(GU, 30), fill="#333")
    return img

def main():
    data = json.load(open(os.path.join(ROOT, "data/days.json")))
    os.makedirs(os.path.join(ROOT, "pdf"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
    for day in data["days"]:
        img = sheet(day)
        png = os.path.join(ROOT, "img", f"day{day['day']}-nanny-sheet.png")
        pdf = os.path.join(ROOT, "pdf", f"day{day['day']}-nanny-gujarati.pdf")
        img.save(png, optimize=True)
        img.save(pdf, "PDF", resolution=150.0)
        print(pdf, os.path.getsize(pdf), png, os.path.getsize(png))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate detailed multi-page Gujarati nanny PDF + PNG sheet per day.

Each timed block is expanded example-by-example: a 5-minute activity has
five concrete one-minute items with icon, short action and exact Gujarati
phrase to say (see detailed_content.py). Page 1 is the overview/materials;
then one page per block. Site links finished files; no phone-side generation.
Also syncs detailed blocks into data/days.json (nanny_blocks) for the site.
"""
import base64, json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from detailed_content import DETAILED

GU = "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf"
GUB = "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf"
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H = 1240, 1754  # A4 @150dpi
GREEN, DARK, BG = "#1e6b3a", "#1c2a1e", "#f6f7f2"

def font(p, s): return ImageFont.truetype(p, s)

def emoji_img(ch):
    img = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    try:
        d.text((5, 5), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    except Exception:
        d.text((20, 30), ch, font=font(GU, 60), fill=DARK)
    return img

def paste_emoji(img, xy, ch, size=110):
    e = emoji_img(ch).resize((size, size))
    img.paste(e, xy, e)

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_block(d, xy, text, f, fill, maxw, lh, max_lines=4):
    x, y = xy
    for ln in wrap(d, text, f, maxw)[:max_lines]:
        d.text((x, y), ln, font=f, fill=fill); y += lh
    return y

def header(img, day, subtitle):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 200], fill=GREEN)
    paste_emoji(img, (45, 40), day["icon"], 115)
    d.text((185, 38), f"દિવસ {day['day']}: {day['title_gu']}", font=font(GUB, 50), fill="white")
    d.text((185, 118), subtitle, font=font(GU, 34), fill="#dff0e2")
    return d

def overview_page(day, blocks):
    img = Image.new("RGB", (W, H), BG)
    total = sum(b["min"] for b in blocks)
    d = header(img, day, f"{day['date']}  -  સવારે કરો  -  કુલ {total} મિનિટ  -  પાનું ૧")
    y = 235
    d.text((50, y), "પહેલાં આ વસ્તુઓ લો:", font=font(GUB, 42), fill=GREEN); y += 75
    x = 50
    for ic, name in day["materials"]:
        d.rounded_rectangle([x, y, x+265, y+185], 18, fill="white")
        paste_emoji(img, (x+78, y+8), ic, 105)
        for j, ln in enumerate(wrap(d, name, font(EN, 23), 250)[:2]):
            d.text((x+132, y+122+j*30), ln, font=font(EN, 23), fill="#333", anchor="ma")
        x += 285
        if x > W-300: x = 50; y += 205
    y += 225
    d.text((50, y), "આજનું કામ (દરેક મિનિટનું પગલું આગળના પાને):", font=font(GUB, 38), fill=GREEN); y += 70
    rh = 118 if len(blocks) <= 6 else 92  # compact rows so safety boxes stay on page
    for i, b in enumerate(blocks, 1):
        d.rounded_rectangle([50, y, W-50, y+rh], 18, fill="white")
        d.ellipse([72, y+rh//2-35, 142, y+rh//2+35], fill=GREEN)
        d.text((107, y+rh//2-23), str(i), font=font(GUB, 42), fill="white", anchor="ma")
        paste_emoji(img, (160, y+rh//2-47), b["icon"], 95)
        d.text((275, y+rh//2-29), b["title_gu"], font=font(GUB, 40), fill=DARK)
        d.text((W-300, y+rh//2-25), f"{b['min']} મિનિટ", font=font(GUB, 36), fill=GREEN)
        d.rectangle([W-150, y+rh//2-27, W-95, y+rh//2+28], outline=GREEN, width=5)
        y += rh + 18
    y += 10
    for (x0, title, body, fill, edge, tc) in [
        (50, "X  ન કરો", day["dont_gu"], "#fff3e0", "#ef8f00", "#b25f00"),
        (W//2+25, "!  ધ્યાન રાખો", day["safety_gu"], "#ffe9e9", "#d64545", "#b02a2a")]:
        d.rounded_rectangle([x0, y, x0+W//2-75, y+165], 18, fill=fill, outline=edge, width=4)
        d.text((x0+25, y+14), title, font=font(GUB, 36), fill=tc)
        text_block(d, (x0+25, y+66), body, font(GU, 30), "#333", W//2-125, 38, 2)
    return img

def block_page(day, block, idx, page_no, total_pages):
    img = Image.new("RGB", (W, H), BG)
    d = header(img, day, f"કામ {idx}: {block['title_gu']}  -  {block['min']} મિનિટ  -  પાનું {page_no}/{total_pages}")
    # 2-column grid of one-minute example cards
    cols, gap, x0, y0 = 2, 24, 50, 235
    cw = (W - 2*x0 - gap)//cols
    rows = (len(block["items"]) + cols - 1)//cols
    ch = min(330, (H - y0 - 150 - (rows-1)*gap)//rows)
    for n, it in enumerate(block["items"]):
        r, c = divmod(n, cols)
        x, y = x0 + c*(cw+gap), y0 + r*(ch+gap)
        d.rounded_rectangle([x, y, x+cw, y+ch], 20, fill="white")
        d.rounded_rectangle([x+18, y+16, x+150, y+68], 14, fill=GREEN)
        d.text((x+84, y+24), f"મિનિટ {n+1}", font=font(GUB, 28), fill="white", anchor="ma")
        d.rectangle([x+cw-72, y+16, x+cw-20, y+68], outline=GREEN, width=5)
        paste_emoji(img, (x+22, y+78), it["icon"], 105)
        text_block(d, (x+145, y+82), it["label_gu"], font(GUB, 37), DARK, cw-165, 44, 2)
        yy = text_block(d, (x+25, y+195), it["do_gu"], font(GU, 30), "#444", cw-50, 37, 2)
        sy = y + ch - 78
        d.rounded_rectangle([x+18, sy, x+cw-18, y+ch-14], 12, fill="#fff7dd")
        text_block(d, (x+34, sy+8), f"બોલો: “{it['say_gu']}”", font(GU, 29), "#5a4300", cw-68, 34, 2)
    y = y0 + rows*(ch+gap) + 6
    d.rounded_rectangle([50, y, W-50, y+92], 16, fill="#e4f0e6")
    d.text((75, y+24), f"પછી: {block['transition_gu']}", font=font(GUB, 36), fill=GREEN)
    return img

def main():
    data = json.load(open(os.path.join(ROOT, "data/days.json")))
    os.makedirs(os.path.join(ROOT, "pdf"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
    for day in data["days"]:
        blocks = DETAILED.get(day["day"])
        if not blocks:
            print("No detailed content for day", day["day"]); continue
        day["nanny_blocks"] = blocks  # sync site data with PDF content
        total_pages = 1 + len(blocks)
        pages = [overview_page(day, blocks)]
        for i, b in enumerate(blocks, 1):
            pages.append(block_page(day, b, i, i+1, total_pages))
        pdf = os.path.join(ROOT, "pdf", f"day{day['day']}-nanny-gujarati.pdf")
        pages[0].save(pdf, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])
        # Photo sheet: all pages stacked, scaled to phone-friendly width
        sw = 700; sh = int(H*sw/W)
        sheet = Image.new("RGB", (sw, sh*len(pages)), "white")
        for i, p in enumerate(pages):
            sheet.paste(p.resize((sw, sh)), (0, i*sh))
        png = os.path.join(ROOT, "img", f"day{day['day']}-nanny-sheet.png")
        sheet.save(png, optimize=True)
        for f in (pdf, png):
            with open(f, "rb") as fh, open(f + ".b64", "w") as out:
                out.write(base64.b64encode(fh.read()).decode())
        steps = sum(b["min"] for b in blocks)
        print(f"Day {day['day']}: {len(pages)} pages, {steps} one-minute steps, "
              f"PDF {os.path.getsize(pdf)}B, PNG {os.path.getsize(png)}B")
    json.dump(data, open(os.path.join(ROOT, "data/days.json"), "w"),
              ensure_ascii=False, indent=1)
    print("data/days.json synced with nanny_blocks")

if __name__ == "__main__":
    main()

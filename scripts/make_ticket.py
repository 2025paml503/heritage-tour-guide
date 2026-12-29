"""Draws a fake heritage-tour entry ticket containing invented PII.
Output: images/pii.jpg
All data (name, mobile, Aadhaar) is fabricated.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

OUT = r"c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\images\pii.jpg"
FONTS = r"C:\Windows\Fonts"


def load(names, size):
    for fn in names:
        p = os.path.join(FONTS, fn)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


f_title = load(["segoeuib.ttf", "arialbd.ttf"], 44)
f_sub   = load(["segoeui.ttf", "arial.ttf"], 24)
f_label = load(["segoeuib.ttf", "arialbd.ttf"], 25)
f_val   = load(["segoeui.ttf", "arial.ttf"], 32)
f_mono  = load(["consola.ttf", "cour.ttf", "segoeui.ttf"], 34)
f_small = load(["segoeui.ttf", "arial.ttf"], 18)

W, H = 1100, 560
img = Image.new("RGB", (W, H), (232, 234, 237))
d = ImageDraw.Draw(img)

# drop shadow + ticket body
d.rounded_rectangle([48, 52, 1068, 532], radius=26, fill=(199, 202, 207))
d.rounded_rectangle([40, 40, 1060, 520], radius=26, fill=(255, 255, 255), outline=(178, 182, 188), width=2)

# header band (rounded top corners only)
d.rounded_rectangle([40, 40, 1060, 150], radius=26, fill=(15, 76, 92))
d.rectangle([40, 120, 1060, 150], fill=(15, 76, 92))
d.text((550, 78), "HERITAGE TOUR GUIDE", font=f_title, fill=(255, 255, 255), anchor="mm")
d.text((550, 124), "OFFICIAL ENTRY TICKET", font=f_sub, fill=(196, 228, 233), anchor="mm")

# ticket no / date
d.text((80, 178), "TICKET NO:  HTG-2026-004217", font=f_label, fill=(70, 74, 80))
d.text((1020, 178), "DATE:  29 DEC 2026", font=f_label, fill=(70, 74, 80), anchor="ra")

# dashed separator
y = 228
x = 80
while x < 1020:
    d.line([x, y, x + 14, y], fill=(190, 193, 198), width=3)
    x += 26


def field(y, label, value, vf):
    d.text((92, y + 4), label, font=f_label, fill=(120, 124, 130))
    d.text((360, y - 4), value, font=vf, fill=(17, 19, 24))


field(262, "Visitor", "Rahul Verma", f_val)
field(330, "Mobile", "+91 99000000", f_mono)
field(398, "Aadhaar", "5555 4444 3333 2222", f_mono)

# barcode
random.seed(7)
bx, by, bh = 92, 452, 44
while bx < 660:
    bw = random.choice([2, 3, 5, 8])
    d.rectangle([bx, by, bx + bw, by + bh], fill=(20, 20, 20))
    bx += bw + random.choice([2, 4, 6])
d.text((700, 462), "Scan at entry gate", font=f_small, fill=(120, 124, 130))
d.text((1020, 462), "GATE 01", font=f_small, fill=(120, 124, 130), anchor="ra")

img.save(OUT, "JPEG", quality=92)
print("wrote", OUT, img.size)

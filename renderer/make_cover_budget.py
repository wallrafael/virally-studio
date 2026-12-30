"""R12 Cover v2: dicke, klare Schrift (Inter 800), auch als kleines Vorschaubild lesbar."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FOLDER = sys.argv[1] if len(sys.argv) > 1 else "."
import make_reel_budget as rb
from PIL import Image, ImageDraw
W, H = 1080, 1920
def img(n): return rb.cover_fit(Image.open(os.path.join(FOLDER, "Bilder", n)).convert("RGB"), W, H)

def pill(base, cx, cy, text, f, fg, bg, pad=(36, 22)):
    d = ImageDraw.Draw(base)
    tw = d.textlength(text, font=f, features=rb.LNUM); asc, desc = f.getmetrics()
    box = (cx - tw / 2 - pad[0], cy - asc / 2 - pad[1] - 4, cx + tw / 2 + pad[0], cy + asc / 2 + pad[1] + desc / 2)
    d.rounded_rectangle(box, 28, fill=bg)
    d.text((cx, cy), text, font=f, fill=fg, anchor="mm", features=rb.LNUM)

# A: 10k-Raum, große Frage oben (Profilraster schneidet auf 4:5 -> Text in der Mitte halten)
a = img("3_budget10000_v2.png")
a = rb.shade(a, 0, int(H * 0.78), 0.8)
a = rb.paste(a, rb.text_layer([
    (W/2, 560, rb.spaced("Same room"), rb.font(800, 60), "ms", rb.WHITE),
    (W/2, 760, "€500", rb.font(800, 210), "ms", rb.WHITE),
    (W/2, 1060, "€10,000", rb.font(800, 210), "ms", rb.WHITE)], 1.0)).convert("RGBA")
pill(a, W/2, 1080 - 60 + 0, "VS", rb.font(800, 1), rb.NAVY, rb.WHITE) if False else None
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pill(ov, W/2, 838, "vs", rb.font(800, 64), rb.NAVY + (255,), rb.CARD + (255,), (30, 10))
a.alpha_composite(ov)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pill(ov, W/2, 1200, "Which one would you pick?", rb.font(700, 56), rb.NAVY + (255,), rb.CARD + (255,))
a.alpha_composite(ov)
a.convert("RGB").save(os.path.join(FOLDER, "Export", "Cover_A_10k.jpg"), quality=93)

# B: drei Streifen mit großen Beträgen
b = Image.new("RGB", (W, H)); sw = W // 3
for k, n in enumerate(["1_budget500.png", "2_budget2000.png", "3_budget10000_v2.png"]):
    im = img(n); b.paste(im.crop((W//2 - sw//2 - 60, 0, W//2 - sw//2 - 60 + sw, H)), (k * sw, 0))
d = ImageDraw.Draw(b)
for k in (1, 2): d.line((k * sw, 0, k * sw, H), fill=(250, 246, 238), width=8)
b = rb.shade(b, 0, int(H * 0.5), 0.6).convert("RGBA")
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for k, t in enumerate(["€500", "€2,000", "€10,000"]):
    pill(ov, (k + .5) * sw, 700, t, rb.font(800, 62), rb.NAVY + (255,), rb.CARD + (255,), (18, 16))
b.alpha_composite(ov)
b = rb.paste(b.convert("RGB"), rb.text_layer([(W/2, 470, "Same room.", rb.font(800, 120), "ms", rb.WHITE),
                                              (W/2, 590, "Which one?", rb.font(800, 120), "ms", rb.WHITE)], 1.0))
b.save(os.path.join(FOLDER, "Export", "Cover_B_Streifen.jpg"), quality=93)

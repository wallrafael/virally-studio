import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FOLDER = sys.argv[1] if len(sys.argv) > 1 else "."
import make_reel_budget as rb
from PIL import Image, ImageDraw
W, H = 1080, 1920
def img(n, w=W, h=H): return rb.cover_fit(Image.open(os.path.join(FOLDER, "Bilder", n)).convert("RGB"), w, h)
def pill(base, cx, cy, text, f, pad=(34, 18)):
    d = ImageDraw.Draw(base); tw = d.textlength(text, font=f, features=rb.LNUM); asc, desc = f.getmetrics()
    d.rounded_rectangle((cx - tw/2 - pad[0], cy - asc/2 - pad[1] - 4, cx + tw/2 + pad[0], cy + asc/2 + pad[1] + desc/2), 26, fill=rb.CARD + (255,))
    d.text((cx, cy), text, font=f, fill=rb.NAVY + (255,), anchor="mm", features=rb.LNUM)
# A: Bild 1, Frage groß in der 4:5-Zone
a = rb.shade(img("1_dopamine.png"), 0, int(H * 0.66), 0.75)
a = rb.paste(a, rb.text_layer([(W/2, 560, rb.spaced("6 styles"), rb.font(800, 54), "ms", rb.WHITE),
                               (W/2, 720, "Which New Year's", rb.font(800, 104), "ms", rb.WHITE),
                               (W/2, 850, "Eve table", rb.font(800, 104), "ms", rb.WHITE),
                               (W/2, 980, "is yours?", rb.font(800, 104), "ms", rb.WHITE)], 1.0)).convert("RGBA")
a.convert("RGB").save(os.path.join(FOLDER, "Export", "Cover_A_Dopamine.jpg"), quality=93)
# B: Raster 2 x 3 mit Nummern
names = ["1_dopamine.png", "2_silver.png", "3_darkred.png", "4_beige.png", "5_chocolate.png", "6_golden.png"]
b = Image.new("RGB", (W, H), (250, 246, 238)); cw, ch = W // 2, H // 3
for k, n in enumerate(names):
    t = img(n, cw * 2, int(ch * 2 * 1.0))
    t = t.crop((cw // 2, int(ch * 0.55), cw // 2 + cw, int(ch * 0.55) + ch))
    b.paste(t, ((k % 2) * cw, (k // 2) * ch))
d = ImageDraw.Draw(b)
d.line((cw, 0, cw, H), fill=(250, 246, 238), width=8)
for r in (1, 2): d.line((0, r * ch, W, r * ch), fill=(250, 246, 238), width=8)
b = b.convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for k in range(6): pill(ov, (k % 2) * cw + 70, (k // 2) * ch + 70, str(k + 1), rb.font(800, 54), (22, 10))
b.alpha_composite(ov)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pill(ov, W/2, H/2, "Which NYE table is yours?", rb.font(800, 62))
b.alpha_composite(ov)
b.convert("RGB").save(os.path.join(FOLDER, "Export", "Cover_B_Raster.jpg"), quality=93)

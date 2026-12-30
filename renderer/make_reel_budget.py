"""virally.architecture – Reel-Renderer "Same room, 3 budgets" v2 (R12), 9:16, Loop.

v2: klare Schrift (Inter, SIL OFL) statt Schreibschrift; Preisschilder sitzen am Möbelstück:
    Punkt am Objekt -> Linie wächst -> Karte ploppt auf (nacheinander). Karten bleiben stehen,
    bis der nächste Raum einblendet. Durchgehender leichter Zoom, Pins folgen dem Zoom.
budget.json: images, segments (kind hook/before/budget/cta, dur, zoom [z0,z1], tags mit
    pin [u,v] im Bild (0..1) und card [x,y] im Frame (0..1)).
Aufruf: python make_reel_budget.py <Reel-Ordner>
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = (30, 44, 66)
GREY = (92, 102, 118)
BRASS = (196, 150, 96)
CARD = (252, 249, 243)
WHITE = (255, 255, 255)
LNUM = ["lnum", "tnum"]
_F = {}


def font(weight, size):
    k = (weight, size)
    if k not in _F:
        fd = os.path.join(HERE, "fonts") if os.path.isdir(os.path.join(HERE, "fonts")) else os.path.join(HERE, "..", "fonts")
        _F[k] = ImageFont.truetype(os.path.join(fd, f"inter-latin-{weight}-normal.woff"), size)
    return _F[k]


def ease(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)


def back(p):
    """Überschwingen für das Aufploppen."""
    p = max(0.0, min(1.0, p)); c = 1.9
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def cover_fit(img, tw, th):
    iw, ih = img.size; s = max(tw / iw, th / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x, y = (img.width - tw) // 2, (img.height - th) // 2
    return img.crop((x, y, x + tw, y + th))


def load(folder, name):
    return cover_fit(Image.open(os.path.join(folder, "Bilder", name)).convert("RGB"), 2 * W, 2 * H)


def zoom_at(zr, p):
    if zr[0] > zr[1]: p = ease(p)
    return zr[0] + (zr[1] - zr[0]) * p


def camera(img, z):
    iw, ih = img.size; cw, ch = iw / z, ih / z
    x0, y0 = (iw - cw) / 2, (ih - ch) / 2
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def to_frame(u, v, z):
    return W * (0.5 + (u - 0.5) * z), H * (0.5 + (v - 0.5) * z)


_GR = {}
def shade(frame, y0, y1, strength, top=True):
    """Weicher dunkler Verlauf oben oder unten für lesbare Schrift."""
    key = (y0, y1, top)
    if key not in _GR:
        y = np.arange(H, dtype=np.float32)
        if top: g = np.clip((y1 - y) / (y1 - y0), 0, 1)
        else: g = np.clip((y - y0) / (y1 - y0), 0, 1)
        _GR[key] = (g ** 1.4)
    a = (_GR[key] * strength * 255).astype(np.uint8)
    mask = Image.fromarray(np.repeat(a[:, None], W, 1))
    return Image.composite(Image.new("RGB", (W, H), (14, 16, 22)), frame, mask)


def text_layer(items, a):
    """items: (x, y, text, font, anchor, color). Mit weichem Schatten."""
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(tx)
    for x, y, t, f, anc, col in items:
        ds.text((x, y + 3), t, font=f, fill=(0, 0, 0, int(150 * a)), anchor=anc, features=LNUM)
        dt.text((x, y), t, font=f, fill=col + (int(255 * a),), anchor=anc, features=LNUM)
    sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(tx)
    return sh


def paste(frame, layer):
    out = frame.convert("RGBA"); out.alpha_composite(layer); return out.convert("RGB")


def spaced(t):
    return " ".join(t.upper())


def headline(frame, small, big, a):
    frame = shade(frame, 0, int(H * 0.26), 0.6 * a)
    x = 72 - (1 - a) * 24
    return paste(frame, text_layer([(x, 215, spaced(small), font(700, 34), "ls", WHITE),
                                    (x - 4, 355, big, font(800, 140), "ls", WHITE)], a))


def draw_tag(layer, pin, card, name, price, t):
    """t = Sekunden seit Start dieses Schildes."""
    d = ImageDraw.Draw(layer)
    px, py = pin; cx, cy = card
    a_pin = ease(t / 0.18)
    if a_pin <= 0: return
    # Punkt mit Ring (pulsiert einmal)
    r = max(3.0, 13 * back(t / 0.25))
    ring = 13 + 22 * ease(t / 0.6); ra = int(160 * (1 - ease(t / 0.6)))
    if ra > 0: d.ellipse((px - ring, py - ring, px + ring, py + ring), outline=WHITE + (ra,), width=4)
    d.ellipse((px - r - 4, py - r - 4, px + r + 4, py + r + 4), fill=WHITE + (int(255 * a_pin),))
    d.ellipse((px - r + 2, py - r + 2, px + r - 2, py + r - 2), fill=BRASS + (int(255 * a_pin),))
    # Linie wächst zur Karte
    pl = ease((t - 0.12) / 0.28)
    if pl > 0:
        ex, ey = px + (cx - px) * pl, py + (cy - py) * pl
        d.line((px, py, ex, ey), fill=WHITE + (235,), width=5)
    # Karte ploppt auf
    pc = (t - 0.35) / 0.3
    if pc <= 0: return
    s = max(0.0, back(pc)); al = ease(pc / 0.6)
    fn, fp = font(600, 36), font(800, 54)
    tw = max(d.textlength(name, font=fn, features=LNUM), d.textlength(price, font=fp, features=LNUM))
    bw, bh = tw + 64, 136
    card_img = Image.new("RGBA", (int(bw) + 30, bh + 30), (0, 0, 0, 0)); dc = ImageDraw.Draw(card_img)
    dc.rounded_rectangle((15, 19, 15 + bw, 19 + bh), 22, fill=(0, 0, 0, 70))
    card_img = card_img.filter(ImageFilter.GaussianBlur(7)); dc = ImageDraw.Draw(card_img)
    dc.rounded_rectangle((15, 15, 15 + bw, 15 + bh), 22, fill=CARD + (255,))
    dc.rounded_rectangle((15, 15, 23, 15 + bh), 4, fill=BRASS + (255,))
    dc.text((15 + 34, 15 + 46), name, font=fn, fill=GREY + (255,), anchor="ls", features=LNUM)
    dc.text((15 + 32, 15 + 112), price, font=fp, fill=NAVY + (255,), anchor="ls", features=LNUM)
    if s != 1:
        nw, nh = max(1, int(card_img.width * s)), max(1, int(card_img.height * s))
        card_img = card_img.resize((nw, nh), Image.BICUBIC)
    if al < 1:
        a_ch = card_img.getchannel("A").point(lambda v: int(v * al)); card_img.putalpha(a_ch)
    layer.alpha_composite(card_img, (int(cx - card_img.width / 2), int(cy - card_img.height / 2)))


def render(folder):
    cfg = json.load(open(os.path.join(folder, "budget.json"), encoding="utf-8"))
    imgs = {k: load(folder, v) for k, v in cfg["images"].items()}
    segs = cfg["segments"]
    T_XF = cfg.get("crossfade", 0.45)
    total = sum(s["dur"] for s in segs)
    starts, t = [], 0.0
    for s in segs: starts.append(t); t += s["dur"]

    def frame_at(i, tt):
        s = segs[i]; p = (tt - starts[i]) / s["dur"]; z = zoom_at(s["zoom"], p)
        return camera(imgs[s["img"]], z), z

    def overlay(i, fr, z, tt):
        s = segs[i]; tl = tt - starts[i]; a = ease(tl / 0.3)
        out_a = 1 - ease((tl - (s["dur"] - T_XF - 0.25)) / 0.25)  # Schilder vor dem Wechsel ausblenden
        k = s["kind"]
        if k == "hook":
            fr = shade(fr, 0, int(H * 0.42), 0.7)
            fr = paste(fr, text_layer([(W / 2, 250, spaced("Same room"), font(700, 44), "ms", WHITE),
                                       (W / 2, 420, "€500", font(800, 170), "ms", WHITE),
                                       (W / 2, 520, "vs", font(600, 64), "ms", WHITE),
                                       (W / 2, 690, "€10,000", font(800, 170), "ms", WHITE)], 1.0))
        elif k == "before":
            fr = headline(fr, "Typical rental", "€0", a)
        elif k == "budget":
            fr = headline(fr, s["small"], s["big"], a)
            if out_a > 0:
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                for n, tg in enumerate(s["tags"]):
                    t0 = s.get("tag_start", 0.7) + n * s.get("tag_gap", 0.85)
                    if tl < t0: continue
                    pin = to_frame(*tg["pin"], z)
                    card = (W * tg["card"][0], H * tg["card"][1])
                    draw_tag(layer, pin, card, tg["name"], tg["price"], tl - t0)
                if out_a < 1:
                    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * out_a)))
                fr = paste(fr, layer)
        elif k == "cta":
            fr = shade(fr, 0, int(H * 0.5), 0.72 * a)
            items = [(W / 2, 330, "Which budget", font(800, 104), "ms", WHITE),
                     (W / 2, 450, "would you pick?", font(800, 104), "ms", WHITE),
                     (W / 2, 580, spaced("Comment 1 · 2 · 3"), font(700, 44), "ms", WHITE)]
            if s.get("list", True):  # LIST-Aufruf nur für Instagram (ManyChat)
                items.append((W / 2, 670, "or LIST for the shopping list", font(500, 50), "ms", WHITE))
            fr = paste(fr, text_layer(items, a))
        return fr

    out = os.path.join(folder, "Export", cfg["filename"])
    vol = cfg.get("music_volume", 0.25)
    af = (f"[1:a]atrim=0:{total:.3f},asetpts=N/SR/TB,afade=t=in:d=0.3,"
          f"afade=t=out:st={total - 1.5:.3f}:d=1.5,volume={vol}[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", os.path.join(folder, cfg["music"]), "-filter_complex", af,
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}",
           "-movflags", "+faststart", out]
    only = cfg.get("_stills")  # nur Einzelbilder zum Prüfen
    proc = None if only else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = [int(x * FPS) for x in only] if only else range(int(round(total * FPS)))
    for n in frames:
        tt = n / FPS
        i = max(k for k in range(len(segs)) if starts[k] <= tt)
        fr, z = frame_at(i, tt)
        fr = overlay(i, fr, z, tt)
        nxt = i + 1
        if nxt < len(segs) and segs[nxt].get("xf", True) and tt > starts[nxt] - T_XF:
            b = ease((tt - (starts[nxt] - T_XF)) / T_XF)
            nf, nz = frame_at(nxt, starts[nxt])
            fr = Image.blend(fr, nf, b)
        if only: fr.save(os.path.join(folder, f"still_{tt:05.2f}.jpg"), quality=88)
        else: proc.stdin.write(fr.tobytes())
    if proc: proc.stdin.close(); proc.wait(); print(out, f"{total:.1f}s")


if __name__ == "__main__":
    render(sys.argv[1])

"""virally.architecture – Reel-Renderer "Pick one" v6 (9:16, nahtloser Loop, 4 bis 7 Bilder).

Neu in v6 (R11): eingebaute Musik ("music" in reel.json, mit sanftem Ein-/Ausblenden),
zweite CTA-Zeile ("cta2", z. B. "Send it to who you'd take") und frei wählbare Fragehöhe.

Aufbau:  Bild 1 mit Einstiegsfrage -> alle Bilder mit Nummer und Stilname (sanfte Kamerafahrt,
         kurze Überblendung) -> auf dem letzten Bild "Which one? Comment 1–N" -> harter Schnitt
         zurück auf Bild 1 (Loop).
Zeiten:  4 Bilder: 6 / 3,5 / 3,5 / 5,5 s = 18,5 s
         5 Bilder: 5 / 3 / 3 / 3 / 4,5 s
         6 Bilder: 4,5 / 2,5 / 2,5 / 2,5 / 2,5 / 4,0 s = 18,5 s
         7 Bilder: 4,0 / 2,2 x 5 / 3,5 s = 18,5 s
Schrift: Great Vibes + Cormorant Garamond (SIL OFL), Unterordner fonts/.

reel.json: {"id": "R11", "question": "...", "styles": [...], "moves": [...],
            "videos": {"1": "Videos/1_name.mp4"}, "music": "Musik/track.mp3", "music_volume": 0.9,
            "cta2": "Send it to who you'd take"}
Aufruf:    python make_reel.py "<Reel-Ordner>"
"""
import io, json, os, subprocess, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
T_HOOK = 2.5
T_CTA = 2.0
T_XF = 0.35
ZOOM = 0.07
TIMES = {4: [6.0, 3.5, 3.5, 5.5], 5: [5.0, 3.0, 3.0, 3.0, 4.5], 6: [4.5, 2.5, 2.5, 2.5, 2.5, 4.0],
         7: [4.0, 2.2, 2.2, 2.2, 2.2, 2.2, 3.5]}

CREAM = (255, 250, 240)
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = [os.path.join(HERE, "fonts"), HERE]
F_SCRIPT = ["GreatVibes-Regular.ttf", "great-vibes-latin-400-normal.woff"]
F_SERIF = ["CormorantGaramond-SemiBold.ttf", "cormorant-garamond-latin-600-normal.woff"]
F_SERIF_I = ["CormorantGaramond-Italic.ttf", "cormorant-garamond-latin-500-italic.woff",
             "cormorant-garamond-latin-400-italic.woff"]
_FC = {}


def find_font(names, size):
    key = (names[0], size)
    if key in _FC: return _FC[key]
    for d in FONT_DIRS:
        for n in names:
            for p in glob.glob(os.path.join(d, "**", n), recursive=True):
                _FC[key] = ImageFont.truetype(p, size); return _FC[key]
    sys.exit(f"Schrift fehlt: {names[0]}")


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def ease(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)


def spaced(text):
    return "   ".join(" ".join(w.upper()) for w in text.split())


def cover_fit(img, tw, th):
    iw, ih = img.size; s = max(tw / iw, th / ih)
    img = img.resize((round(iw * s), round(ih * s)), Image.LANCZOS)
    x, y = (img.width - tw) // 2, (img.height - th) // 2
    return img.crop((x, y, x + tw, y + th))


def load_image(folder, i):
    for ext in ("png", "jpg", "jpeg", "webp"):
        hits = sorted(glob.glob(os.path.join(folder, "Bilder", f"{i + 1}.{ext}")) +
                      glob.glob(os.path.join(folder, "Bilder", f"{i + 1}_*.{ext}")))
        if hits: return cover_fit(Image.open(hits[0]).convert("RGB"), 2 * W, 2 * H)
    sys.exit(f"Bild {i + 1} fehlt")


class VideoClip:
    """Liest einen Clip Bild für Bild (30 fps, 1080x1920), hält das letzte Bild, wenn der Clip endet."""
    def __init__(self, path):
        vf = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", vf, "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.n, self.last = -1, None
    def frame(self, k):
        while self.n < k:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            self.last = Image.frombytes("RGB", (W, H), buf); self.n += 1
        return self.last.copy()


def camera(img, move, p):
    p = ease(p) * 0.85 + p * 0.15
    iw, ih = img.size
    z = {"in": 1 + ZOOM * p, "out": 1 + ZOOM * (1 - p)}.get(move, 1 + ZOOM)
    cw, ch = iw / z, ih / z; fx, fy = 0.5, 0.5
    if move == "right": fx = 0.15 + 0.7 * p
    if move == "left":  fx = 0.85 - 0.7 * p
    if move == "up":    fy = 0.85 - 0.7 * p
    if move == "down":  fy = 0.15 + 0.7 * p
    x0 = (iw - cw) * fx; y0 = (ih - ch) * fy
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


_BANDS = {}
def soft_band(frame, cy, height, strength):
    if strength <= 0: return frame
    key = (int(cy), int(height))
    if key not in _BANDS:
        y = np.arange(H, dtype=np.float32)
        _BANDS[key] = np.clip(1 - np.abs(y - cy) / height, 0, 1) ** 1.5
    a = _BANDS[key] * strength
    mask = Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8))
    return Image.composite(Image.new("RGB", (W, H), (18, 13, 10)), frame, mask)


def draw_text(frame, items, a):
    if a <= 0: return frame
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(tx)
    for x, y, t, f in items:
        ds.text((x, y + 3), t, font=f, fill=(0, 0, 0, int(170 * a)), anchor="mm")
        dt.text((x, y), t, font=f, fill=CREAM + (int(255 * a),), anchor="mm")
    out = frame.convert("RGBA")
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9))); out.alpha_composite(tx)
    return out.convert("RGB")


def question(frame, text, a, qy=0.36):
    frame = soft_band(frame, H * qy, H * 0.24, 0.45 * a)
    f = find_font(F_SCRIPT, 150)
    lines = wrap(ImageDraw.Draw(frame), text, f, W - 120)
    lh = 150; y0 = H * qy - lh * (len(lines) - 1) / 2 + (1 - a) * 20
    return draw_text(frame, [(W / 2, y0 + k * lh, ln, f) for k, ln in enumerate(lines)], a)


def label(frame, n, style, tip, a):
    cy = H * 0.66
    frame = soft_band(frame, cy + 60, H * 0.14, 0.35 * a)
    d = ImageDraw.Draw(frame)
    def fit(text, names, size):
        while size > 30 and d.textlength(text, font=find_font(names, size)) > W - 140: size -= 2
        return find_font(names, size)
    items = [(W / 2, cy + (1 - a) * 14, str(n), find_font(F_SCRIPT, 170)),
             (W / 2, cy + 125, spaced(style), fit(spaced(style), F_SERIF, 50))]
    if tip: items.append((W / 2, cy + 195, tip, fit(tip, F_SERIF_I, 54)))
    return draw_text(frame, items, a)


def cta(frame, a, n, cta2=""):
    frame = soft_band(frame, H * 0.37, H * 0.22, 0.5 * a)
    items = [(W / 2, H * 0.33, "Which one?", find_font(F_SCRIPT, 160)),
             (W / 2, H * 0.33 + 135, spaced(f"Comment 1 – {n}"), find_font(F_SERIF, 50))]
    if cta2: items.append((W / 2, H * 0.33 + 215, cta2, find_font(F_SERIF_I, 56)))
    return draw_text(frame, items, a)


def render(folder):
    cfg = json.load(open(os.path.join(folder, "reel.json"), encoding="utf-8"))
    rid, q, styles = cfg["id"], cfg["question"], cfg["styles"]
    N = len(styles)
    moves = cfg.get("moves", ["in", "right", "out", "up", "left", "in", "out"][:N])
    tips = cfg.get("tips", [""] * N)
    qy = cfg.get("question_y", 0.36)
    cta2 = cfg.get("cta2", "")
    out_dir = os.path.join(folder, "Export"); os.makedirs(out_dir, exist_ok=True)
    imgs = [load_image(folder, i) for i in range(N)]
    clips = {int(k) - 1: VideoClip(os.path.join(folder, v)) for k, v in cfg.get("videos", {}).items()}
    def shot(i, t0, p):
        if i in clips: return clips[i].frame(int(round(t0 * FPS)))
        return camera(imgs[i], moves[i], p)
    segs, t = [], 0.0
    for d in TIMES[N]: segs.append((t, t + d)); t += d
    total = t

    video = os.path.join(out_dir, cfg.get("filename", f"{rid}.mp4"))
    music = cfg.get("music")
    if music:
        vol = cfg.get("music_volume", 0.9)
        audio_in = ["-i", os.path.join(folder, music)]
        afilter = ["-filter_complex", f"[1:a]atrim=0:{total:.3f},asetpts=N/SR/TB,afade=t=in:d=0.08,"
                   f"afade=t=out:st={total - 1.2:.3f}:d=1.2,volume={vol}[a]", "-map", "0:v", "-map", "[a]"]
    else:
        audio_in = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        afilter = ["-map", "0:v", "-map", "1:a"]
    cmd = (["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
            "-r", str(FPS), "-i", "-"] + audio_in + afilter +
           ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", video])
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = N - 1
    for n in range(int(round(total * FPS))):
        t = n / FPS
        i = max(k for k in range(N) if segs[k][0] <= t)
        a, b = segs[i]
        fr = shot(i, t - a, (t - a) / (b - a))
        if i > 0 and t - a < T_XF:
            prev = clips[i - 1].frame(clips[i - 1].n) if (i - 1) in clips else camera(imgs[i - 1], moves[i - 1], 1.0)
            fr = Image.blend(prev, fr, ease((t - a) / T_XF))
        if i == 0 and t < T_HOOK:
            fr = question(fr, q, min(1.0, (T_HOOK - t) / 0.35), qy)
        start = T_HOOK - 0.1 if i == 0 else a + 0.15
        end = total - T_CTA if i == last else b
        if start <= t:
            la = ease((t - start) / 0.35) * (1 - ease((t - end + 0.3) / 0.3) if i == last else 1)
            fr = label(fr, i + 1, styles[i], tips[i] if i < len(tips) else "", la)
        if i == last and t >= total - T_CTA:
            fr = cta(fr, ease((t - total + T_CTA) / 0.4), N, cta2)
        if n == 0: fr.save(os.path.join(out_dir, f"{rid}_frame0.jpg"), quality=92)
        proc.stdin.write(np.asarray(fr, dtype=np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    if proc.returncode: sys.exit("ffmpeg-Fehler")

    times = [0.3, T_HOOK + 1.0] + [segs[k][0] + 1.2 for k in range(1, N)] + [total - 0.6]
    sheet = Image.new("RGB", (280 * len(times) + 10, 500), (30, 30, 30))
    for k, tt in enumerate(times):
        png = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{tt:.2f}", "-i", video, "-frames:v", "1",
                              "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
        sheet.paste(Image.open(io.BytesIO(png)).convert("RGB").resize((270, 480)), (10 + k * 280, 10))
    sheet.save(os.path.join(out_dir, f"{rid}_kontakt.jpg"), quality=90)
    print(f"fertig: {video}  ({total:.1f} s)")


if __name__ == "__main__":
    render(sys.argv[1])

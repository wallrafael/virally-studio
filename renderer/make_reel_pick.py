"""virally.architecture – Pick-one-Renderer v7 (ab R13), 9:16, Loop.

Klare Schrift (Inter), Frage am Anfang, pro Bild Nummer + Stilname, Schlussfrage + 2. CTA-Zeile.
Bild 1 optional als Videoclip. Kurze Überblendung zwischen den Bildern (gleicher Raum = Verwandlung).
reel.json: filename, music, music_volume, question [Zeilen], cta, cta2, items [{img|clip, name, dur, zoom}]
Aufruf: python make_reel_pick.py <Reel-Ordner>
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_reel_budget as rb

W, H, FPS = rb.W, rb.H, rb.FPS
XF = 0.25


def clip_frames(path, n):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
           "-r", str(FPS), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [Image.fromarray(f) for f in fr]


def render(folder):
    cfg = json.load(open(os.path.join(folder, "reel.json"), encoding="utf-8"))
    items = cfg["items"]
    total = sum(it["dur"] for it in items)
    starts, t = [], 0.0
    for it in items: starts.append(t); t += it["dur"]
    imgs, clips = {}, {}
    for k, it in enumerate(items):
        if it.get("clip"): clips[k] = clip_frames(os.path.join(folder, it["clip"]), int(it["dur"] * FPS) + 2)
        else: imgs[k] = rb.load(folder, it["img"])

    def base(k, tt):
        it = items[k]; p = min(1.0, max(0.0, (tt - starts[k]) / it["dur"]))
        if k in clips:
            fl = clips[k]; return fl[min(len(fl) - 1, int(round((tt - starts[k]) * FPS)))]
        return rb.camera(imgs[k], rb.zoom_at(it.get("zoom", [1.0, 1.05]), p))

    def label(fr, k, tl, a):
        it = items[k]
        fr = rb.shade(fr, int(H * 0.55), int(H * 0.80), 0.55 * a, top=False)
        x = 72 - (1 - a) * 20
        return rb.paste(fr, rb.text_layer([(x, H * 0.70, f"{k + 1}", rb.font(800, 150), "ls", rb.WHITE),
                                           (x + 4, H * 0.70 + 62, rb.spaced(it["name"]), rb.font(700, 40), "ls", rb.WHITE)], a))

    def overlay(k, fr, tt):
        tl = tt - starts[k]; it = items[k]; last = k == len(items) - 1
        if k == 0 and tl < cfg.get("question_until", 2.6):
            qa = 1 - rb.ease((tl - cfg.get("question_until", 2.6) + 0.3) / 0.3)
            fr = rb.shade(fr, 0, int(H * 0.42), 0.72 * qa)
            lines = cfg["question"]
            size = 104  # automatisch verkleinern, bis jede Zeile mit Rand passt
            from PIL import ImageDraw
            d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
            while max(d.textlength(ln, font=rb.font(800, size)) for ln in lines) > W - 130: size -= 2
            fr = rb.paste(fr, rb.text_layer([(W / 2, 300 + n * int(size * 1.15), ln, rb.font(800, size), "ms", rb.WHITE)
                                             for n, ln in enumerate(lines)], qa))
            if tl > cfg.get("question_until", 2.6) - 0.3:
                fr = label(fr, k, tl, rb.ease((tl - cfg.get("question_until", 2.6) + 0.3) / 0.3))
            return fr
        cta_from = it["dur"] - cfg.get("cta_secs", 2.2) if last else None
        if last and tl >= cta_from:
            a = rb.ease((tl - cta_from) / 0.3)
            fr = rb.shade(fr, 0, int(H * 0.5), 0.75 * a)
            its = [(W / 2, 330, "Which one?", rb.font(800, 120), "ms", rb.WHITE),
                   (W / 2, 450, rb.spaced(cfg["cta"]), rb.font(700, 46), "ms", rb.WHITE)]
            if cfg.get("cta2"): its.append((W / 2, 545, cfg["cta2"], rb.font(500, 52), "ms", rb.WHITE))
            return rb.paste(fr, rb.text_layer(its, a))
        return label(fr, k, tl, rb.ease(tl / 0.25) if k else 1.0)

    out = os.path.join(folder, "Export", cfg["filename"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    vol = cfg.get("music_volume", 0.35)
    af = (f"[1:a]atrim=0:{total:.3f},asetpts=N/SR/TB,afade=t=in:d=0.2,"
          f"afade=t=out:st={total - 1.2:.3f}:d=1.2,volume={vol}[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", os.path.join(folder, cfg["music"]), "-filter_complex", af,
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}",
           "-movflags", "+faststart", out]
    only = cfg.get("_stills")
    proc = None if only else subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = [int(x * FPS) for x in only] if only else range(int(round(total * FPS)))
    for n in frames:
        tt = n / FPS
        k = max(i for i in range(len(items)) if starts[i] <= tt)
        fr = overlay(k, base(k, tt), tt)
        nk = k + 1
        if nk < len(items) and tt > starts[nk] - XF:
            b = rb.ease((tt - (starts[nk] - XF)) / XF)
            fr = Image.blend(fr, overlay(nk, base(nk, starts[nk]), starts[nk]), b)
        if only: fr.save(os.path.join(folder, f"still_{tt:05.2f}.jpg"), quality=88)
        else: proc.stdin.write(fr.tobytes())
    if proc: proc.stdin.close(); proc.wait(); print(out, f"{total:.1f}s")


if __name__ == "__main__":
    render(sys.argv[1])

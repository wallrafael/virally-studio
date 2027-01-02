"""virally.architecture – Hook-Renderer (ab R15), 9:16, 30 fps.

Neu gegenüber make_reel_tour.py (Hook-Regel 02.01.2027):
- Texte je Beat als "big" (groß, mittig) oder "label" (oben),
- schnelle Vorschau-Schnitte (items mit dur 0.2 s),
- Fortschrittsleiste (z. B. 4 Häuser), aktives Feld leuchtet,
- Stimme in Abschnitten an feste Zeiten gelegt, Soundeffekte an Schnitten, Atmo-Bett.
Config: hook.json (Beispiel examples/hook_R15A.json). Aufruf: python make_reel_hook.py <Ordner> <config.json>
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_reel_budget as rb
from make_reel_tour import clip_frames, cam

W, H, FPS = rb.W, rb.H, rb.FPS


def progress_layer(labels, colors, active, alpha):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = rb.font(700, 26); n = len(labels); gap = 14; y = 150; h = 52
    widths = [d.textlength(l, font=f) + 40 for l in labels]
    x = (W - sum(widths) - gap * (n - 1)) / 2
    for i, (l, c, w) in enumerate(zip(labels, colors, widths)):
        on = i == active
        a = int(255 * alpha * (1.0 if on else 0.45))
        fill = tuple(c) + (a if on else int(90 * alpha),)
        d.rounded_rectangle((x, y, x + w, y + h), radius=26, fill=fill,
                            outline=(255, 255, 255, int(160 * alpha)) if on else None, width=3)
        d.text((x + w / 2, y + h / 2 + 1), l, font=f, anchor="mm", fill=(255, 255, 255, a))
        x += w + gap
    return img


def render(folder, cfg_name):
    cfg = json.load(open(os.path.join(folder, cfg_name), encoding="utf-8"))
    items = cfg["items"]; total = round(sum(i["dur"] for i in items), 3)
    starts, t = [], 0.0
    for i in items: starts.append(t); t += i["dur"]
    cache, src = {}, {}
    for k, it in enumerate(items):
        if it.get("clip"):
            key = (it["clip"], it.get("clip_start", 0.0))
            if key not in cache:
                cache[key] = clip_frames(os.path.join(folder, it["clip"]), key[1], int(it["dur"] * FPS) + 3)
            src[k] = cache[key]
        else:
            key = it["img"]
            if key not in cache:
                cache[key] = rb.cover_fit(Image.open(os.path.join(folder, "Bilder", key)).convert("RGB"), int(W * 1.6), int(H * 1.6))
            src[k] = cache[key]
    prog = cfg.get("progress")

    def frame(k, tt):
        it = items[k]; p = (tt - starts[k]) / it["dur"]
        if it.get("clip"):
            fl = src[k]; return fl[min(len(fl) - 1, int(round((tt - starts[k]) * FPS)))]
        z0, z1 = it.get("zoom", [1.0, 1.06]); x0, x1 = it.get("pan", [0.5, 0.5])
        e = rb.ease(p) * 0.6 + p * 0.4
        return cam(src[k], z0 + (z1 - z0) * e, x0 + (x1 - x0) * e)

    def overlay(fr, k, tt):
        it = items[k]
        # Text eines Beats bleibt stehen, bis ein Beat neuen Text setzt ("hold")
        j = k
        while j > 0 and it.get("text") is None and items[j].get("text") is None: j -= 1
        src_it = items[j]; en = src_it.get("text") or ""; de = src_it.get("text_de", "")
        t0 = starts[j]; a = 1.0 if tt - t0 > 0.25 else rb.ease((tt - t0) / 0.25)
        if j == 0: a = 1.0  # Frame 1 sofort voll sichtbar
        if en:
            if src_it.get("style", "label") == "big":
                fr = rb.shade(fr, int(H * 0.30), int(H * 0.56), 0.50)
                fs = src_it.get("size", 88)
                while fs > 40 and rb.font(800, fs).getlength(en) > W * 0.86: fs -= 2
                txt = [(W / 2, int(H * 0.43), en, rb.font(800, fs), "ms", rb.WHITE)]
                if de: txt.append((W / 2, int(H * 0.43) + 70, de, rb.font(600, 40), "ms", rb.WHITE))
            else:
                fr = rb.shade(fr, 0, int(H * 0.30), 0.40)
                fs = 60
                while fs > 36 and rb.font(800, fs).getlength(en) > W * 0.88: fs -= 2
                txt = [(W / 2, 300, en, rb.font(800, fs), "ms", rb.WHITE)]
                if de: txt.append((W / 2, 360, de, rb.font(600, 34), "ms", rb.WHITE))
            fr = rb.paste(fr, rb.text_layer(txt, a))
        if prog and it.get("progress") is not None:
            pl = progress_layer(prog["labels"], prog["colors"], it["progress"], 1.0)
            fr = Image.alpha_composite(fr.convert("RGBA"), pl).convert("RGB")
        return fr

    # Tonspur: Stimme (Abschnitte), Effekte, Atmo
    tmp = os.path.join(folder, "Ton", "_mix_" + cfg["filename"].replace(".mp4", ".wav"))
    ins, fc, labels = [], [], []
    v = cfg["voice"]
    ins += ["-i", os.path.join(folder, v["file"])]
    for n, (a, b, at) in enumerate(v["segments"]):
        ms = int(at * 1000)
        fc.append(f"[0:a]atrim={a}:{b},asetpts=N/SR/TB,atempo={v.get('tempo', 1.0)},aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[v{n}]")
        labels.append(f"[v{n}]")
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad,atrim=0:{total}[voice]")
    fx = []
    for n, (f, at, lufs) in enumerate(cfg.get("sfx", [])):
        idx = len(ins) // 2; ins += ["-i", os.path.join(folder, f)]; ms = int(at * 1000)
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I={lufs},adelay={ms}|{ms}[f{n}]"); fx.append(f"[f{n}]")
    if cfg.get("ambience"):
        f, lufs = cfg["ambience"]; idx = len(ins) // 2; ins += ["-i", os.path.join(folder, f)]
        fc.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I={lufs},aloop=loop=-1:size=2e9,atrim=0:{total}[amb]"); fx.append("[amb]")
    fc.append("[voice]asplit[vk][vm]")
    if fx:
        fc.append("".join(fx) + f"amix=inputs={len(fx)}:normalize=0,apad,atrim=0:{total}[fxm]")
        fc.append("[fxm][vk]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=250[fxd]")
        fc.append(f"[vm][fxd]amix=inputs=2:normalize=0,alimiter=limit=0.89,afade=t=out:st={total - 0.4}:d=0.4[o]")
    else:
        fc.append(f"[vm]anull[o]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", tmp], check=True)

    out = os.path.join(folder, "Export", cfg["filename"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", tmp, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(total * FPS))):
        tt = n / FPS
        k = max(i for i in range(len(items)) if starts[i] <= tt + 1e-6)
        proc.stdin.write(overlay(frame(k, tt), k, tt).tobytes())
    proc.stdin.close(); proc.wait(); print(out, f"{total:.1f}s")


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])

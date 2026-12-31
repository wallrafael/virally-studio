"""virally.architecture – Traumhaus-Tour (Format F4), 9:16, Loop.

Aufbau nach Referenz-Analyse: stärkstes Außenbild/Clip zuerst, Räume im Takt (ca. 1,6 s),
zurück nach außen (Loop). Wenig, ruhiger Text: kleines gesperrtes Label + Schlussfrage, DE-Zeile klein.
tour.json: filename, music (optional), music_volume, label, label_de, question, question_de, question_secs,
           items [{clip|img, dur, zoom [z0,z1], pan [x0,x1] (optional), clip_start}]
Aufruf: python make_reel_tour.py <Reel-Ordner>
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_reel_budget as rb

W, H, FPS = rb.W, rb.H, rb.FPS


def clip_frames(path, start, n):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", path,
           "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}",
           "-r", str(FPS), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return [Image.fromarray(f) for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]


def cam(img, z, px):
    iw, ih = img.size; cw, ch = iw / z, ih / z
    x0 = (iw - cw) * px; y0 = (ih - ch) / 2
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))


def render(folder):
    cfg = json.load(open(os.path.join(folder, "tour.json"), encoding="utf-8"))
    items = cfg["items"]; total = sum(i["dur"] for i in items)
    starts, t = [], 0.0
    for i in items: starts.append(t); t += i["dur"]
    src = {}
    for k, it in enumerate(items):
        if it.get("clip"):
            src[k] = clip_frames(os.path.join(folder, it["clip"]), it.get("clip_start", 0.0), int(it["dur"] * FPS) + 2)
        else:
            src[k] = rb.cover_fit(Image.open(os.path.join(folder, "Bilder", it["img"])).convert("RGB"), int(W * 1.6), int(H * 1.6))

    def frame(k, tt):
        it = items[k]; p = (tt - starts[k]) / it["dur"]
        if it.get("clip"):
            fl = src[k]; return fl[min(len(fl) - 1, int(round((tt - starts[k]) * FPS)))]
        z0, z1 = it.get("zoom", [1.0, 1.06]); x0, x1 = it.get("pan", [0.5, 0.5])
        e = rb.ease(p) * 0.7 + p * 0.3
        return cam(src[k], z0 + (z1 - z0) * e, x0 + (x1 - x0) * e)

    qs = cfg.get("question_secs", 2.0)

    def overlay(fr, tt):
        items_txt = []
        if tt < total - qs:
            k = max(i for i in range(len(items)) if starts[i] <= tt)
            en = items[k].get("text", cfg.get("label", "")); de = items[k].get("text_de", cfg.get("label_de", ""))
            if not en: return fr
            a = rb.ease((tt - starts[k]) / 0.3) if k else rb.ease(tt / 0.4)
            fr = rb.shade(fr, 0, int(H * 0.26), items[k].get("shade", 0.30))
            items_txt = [(W / 2, 250, en, rb.font(700, 50), "ms", rb.WHITE),
                         (W / 2, 305, de, rb.font(500, 30), "ms", rb.WHITE)]
        else:
            a = rb.ease((tt - (total - qs)) / 0.35)
            fr = rb.shade(fr, 0, int(H * 0.40), 0.55 * a)
            items_txt = [(W / 2, 360, cfg["question"], rb.font(700, 84), "ms", rb.WHITE),
                         (W / 2, 430, cfg.get("question_de", ""), rb.font(500, 40), "ms", rb.WHITE)]
        return rb.paste(fr, rb.text_layer(items_txt, a))

    out = os.path.join(folder, "Export", cfg["filename"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    auds = []
    if cfg.get("voice"): auds.append((cfg["voice"], cfg.get("voice_volume", 1.0)))
    if cfg.get("music"): auds.append((cfg["music"], cfg.get("music_volume", 0.6)))
    if auds:
        fc = []
        for n, (f, v) in enumerate(auds):
            cmd += ["-i", os.path.join(folder, f)]
            fc.append(f"[{n+1}:a]apad,atrim=0:{total:.3f},asetpts=N/SR/TB,volume={v}[a{n}]")
        mix = "".join(f"[a{n}]" for n in range(len(auds)))
        fc.append(f"{mix}amix=inputs={len(auds)}:normalize=0,afade=t=out:st={total - 0.6:.3f}:d=0.6[a]")
        cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(total * FPS))):
        tt = n / FPS
        k = max(i for i in range(len(items)) if starts[i] <= tt)
        proc.stdin.write(overlay(frame(k, tt), tt).tobytes())
    proc.stdin.close(); proc.wait(); print(out, f"{total:.1f}s")


if __name__ == "__main__":
    render(sys.argv[1])

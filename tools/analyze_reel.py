"""Analyse eines Referenz-Reels: Länge, Szenenwechsel, Lautheit, Kontaktbogen.
Aufruf: python tools/analyze_reel.py video.mp4 [ausgabeordner]
Ergebnis: <name>.jpg (Kontaktbogen mit Zeitstempeln) und <name>.json (Kennzahlen).
Nur zur Analyse fremder Reels verwenden, nicht zum erneuten Veröffentlichen.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw


def probe(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def cuts(f, thr=0.30):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vf", f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", out)]


def loudness(f):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", out)
    return float(m[-1]) if m else None


def sheet(f, out, n):
    d = probe(f); w, h, cols = 180, 320, 6; rows = (n + cols - 1) // cols
    s = Image.new("RGB", (cols * w, rows * (h + 18)), (20, 20, 20)); dr = ImageDraw.Draw(s)
    for i in range(n):
        t = d * (i + 0.5) / n
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:{h}", "/tmp/_fr.png"])
        x, y = (i % cols) * w, (i // cols) * (h + 18)
        s.paste(Image.open("/tmp/_fr.png"), (x, y + 18)); dr.text((x + 4, y + 3), f"{t:.1f}s", fill=(255, 255, 0))
    s.save(out, quality=80)


if __name__ == "__main__":
    f = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(od, exist_ok=True); name = os.path.splitext(os.path.basename(f))[0]
    d = probe(f); c = cuts(f)
    res = {"datei": f, "laenge_s": round(d, 2), "schnitte": len(c), "schnitt_zeiten": [round(x, 2) for x in c],
           "mittlere_einstellung_s": round(d / (len(c) + 1), 2), "lautheit_lufs": loudness(f)}
    sheet(f, os.path.join(od, name + ".jpg"), 18 if d > 25 else 12)
    json.dump(res, open(os.path.join(od, name + ".json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))

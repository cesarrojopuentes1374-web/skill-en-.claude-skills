"""Subtítulos palabra a palabra + voz + música opcional -> MP4 1080x1920.
Uso: python3 montaje.py carpeta_fotogramas voz.wav tiempos.json final.mp4 [musica.wav]   (requiere Pillow y ffmpeg)"""
import sys, os, json, glob, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
car, voz, tj, sal = sys.argv[1:5]; musica = sys.argv[5] if len(sys.argv) > 5 else None
FUENTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fuentes", "Montserrat-ExtraBold.ttf")
FPS = 30; F = sorted(glob.glob(os.path.join(car, "[0-9]*.png"))); P = json.load(open(tj))
if not F: raise SystemExit("No hay fotogramas en " + car)
def cartel(t):
    f = ImageFont.truetype(FUENTE, 112); g = 15; x0, _, x1, _ = f.getbbox(t, stroke_width=g)
    im = Image.new("RGBA", (x1 - x0 + 60, 260)); s = Image.new("RGBA", im.size); o = (30 - x0, 40)
    ImageDraw.Draw(s).text((o[0] + 5, o[1] + 9), t, font=f, fill=(0, 0, 0, 170), stroke_width=g, stroke_fill=(0, 0, 0, 170))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(im).text(o, t, font=f, fill=(214, 255, 10, 255), stroke_width=g, stroke_fill=(8, 8, 8, 255))
    return im
S = []
for i, p in enumerate(P):
    a = round(p["inicio"] * FPS); b = round(P[i + 1]["inicio"] * FPS) if i + 1 < len(P) else len(F)
    if i + 1 < len(P) and b - p["fin"] * FPS > 11: b = round(p["fin"] * FPS) + 4
    if i + 1 == len(P): b = min(len(F), round(p["fin"] * FPS) + 10)   # la última palabra no se queda hasta el final
    S.append((cartel(p["palabra"].strip(".,:;")), a, b))
REB = [.55, .92, 1.10, 1.05, .985, 1.0]; ff = None
for n, ruta in enumerate(F):
    im = Image.open(ruta).convert("RGB"); e = im.width / 1080
    for s, a, b in S:
        if a <= n < b:
            z = REB[min(n - a, 5)] * e; k = s.resize((max(1, int(s.width * z)), max(1, int(s.height * z))), Image.LANCZOS)
            im = im.convert("RGBA"); im.alpha_composite(k, (int((im.width - k.width) / 2), int(1390 * e - k.height * .45))); im = im.convert("RGB"); break
    if ff is None:
        d = str(len(F) / FPS)
        mezcla = "[1:a]apad[v];[v]loudnorm=I=-14:TP=-1.5[a]"
        entradas = ["-i", voz]
        if musica:
            entradas += ["-stream_loop", "-1", "-i", musica]
            mezcla = "[1:a]apad[v];[2:a]volume=0.22[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{im.width}x{im.height}", "-r", str(FPS), "-i", "-"] + entradas +
            ["-filter_complex", mezcla, "-map", "0:v", "-map", "[a]", "-t", d, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", sal], stdin=subprocess.PIPE)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); r = ff.wait(); print("codificado" if r == 0 else "ERROR de ffmpeg", sal); raise SystemExit(r)

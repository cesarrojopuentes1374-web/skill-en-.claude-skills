"""Une los planos del pueblo y los del gigante, sin voz. Uso: python3 une_gigante.py carpeta_gigante salida.mp4 [ancho]"""
import sys, os, subprocess
g, sal = sys.argv[1:3]; ancho = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
def cerca(d, i):
    while not os.path.exists(f'{d}/{i:04d}.png'): i -= 1       # el borrador solo tiene 1 de cada 3
    return os.path.abspath(f'{d}/{i:04d}.png')
ORDEN = [('fotogramas', 0, 126), (g, 0, 102), ('fotogramas', 239, 363), ('fotogramas', 363, 666), (g, 102, 762)]
L = [cerca(d, i) for d, a, b in ORDEN for i in range(a, b)]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ancho}x{ancho * 16 // 9}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
from PIL import Image
u = None
for f in L:
    if f != u: d = Image.open(f).convert('RGB').resize((ancho, ancho * 16 // 9), Image.LANCZOS).tobytes(); u = f
    p.stdin.write(d)
p.stdin.close(); sys.exit(p.wait())

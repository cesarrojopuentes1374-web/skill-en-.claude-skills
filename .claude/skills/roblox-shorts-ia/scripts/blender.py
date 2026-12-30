"""Lanza un script dentro de Blender, en Mac, Windows o Linux, y de uno en uno. Uso: python3 blender.py guion.py [clave=valor ...]"""
import sys, os, shutil, subprocess, glob
def busca():
    c = [os.environ.get("BLENDER", ""), shutil.which("blender") or "", "/Applications/Blender.app/Contents/MacOS/Blender"]
    c += sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"), reverse=True)
    for p in c:
        if p and os.path.isfile(p): return p
    raise SystemExit("No encuentro Blender. Instálalo desde blender.org o define la variable BLENDER con su ruta.")
if __name__ == "__main__":
    guion = os.path.abspath(sys.argv[1])
    raise SystemExit(subprocess.call([busca(), "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "-P", guion, "--"] + sys.argv[2:]))

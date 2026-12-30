"""Comprobación de la instalación: tres personajes caminan sobre nieve y se renderizan 45 fotogramas.
Uso: python3 blender.py ejemplo.py salida=../prueba escala=0.5"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from personajes import personaje
A = args(dict(salida="prueba", escala=0.5))
sc = escena([(0, (.62, .78, .95)), (1, (.05, .25, .75))], (.45, .55, .80), .6, (-.6, -.7, .55), (1., .86, .66), 3.4)
suelo = Malla(); suelo.caja((0, 0, -.5), (60, 60, 1), "nieve", .05); objeto("suelo", suelo.datos(nombre="suelo"))
def muneco(v, x, fase):
    a = math.sin(fase) * 28; m = Malla()
    colores = personaje(m, v, pose=dict(pi=(a, 8), pd=(-a, 8), bi=(-a, 15), bd=(a, 15)), det=True)
    me = m.datos(nombre=f"p{v}"); pinta(me, colores); return me
def pinta(me, C):
    for nombre in ("c_piel", "c_ropa1", "c_ropa2", "c_pelo"):
        at = me.attributes.new(nombre, "FLOAT_COLOR", "POINT"); d = np.zeros((len(me.vertices), 4), "f"); d[:, 3] = 1
        for a, b, col in C: d[a:b, :3] = lin(col)
        at.data.foreach_set("color", d.ravel())
objs = []
cam = camara(50)
def actualiza(f):
    global objs
    for o in objs: bpy.data.objects.remove(o)
    objs = []
    for i, v in enumerate((0, 3, 5)):
        o = objeto(f"m{i}", muneco(v, 0, f / 30 * 6 + i * 2)); o.location = ((i - 1) * 1.5, -f / 30 * .9 + (i % 2) * .8, 0); objs.append(o)
    mira(cam, (0, -9 + f / 90, 2.1), -7)
ajustes(sc, A["escala"], 24, vista="Khronos PBR Neutral", aspecto="None")
renderiza(sc, actualiza, range(45), os.path.abspath(A["salida"]))

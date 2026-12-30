"""El pueblo nevado: planos, cámaras y acción. Uso: python3 blender.py pueblo.py salida=fotogramas escala=1"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from personajes import personaje
import json
A = args(dict(salida="fotogramas", escala=.25, paso=1, muestras=8, solo=""))
CORTES = [0, 4.2, 7.95, 12.1, 22.2]; TOTAL = 666
LLAMA = 13.9                      # "llama"
rnd = np.random.default_rng(7); rn2 = np.random.default_rng(21)
NIEBLA.update(color=(.70, .80, .93), ini=28., largo=260., tope=.72)
sc = escena([(0, (.62, .70, .80)), (1, (.3, .4, .6))], (.6, .65, .8), .8, (-.5, -.7, .6), (1, .95, .9), 3)

# ---------- materiales propios ----------
def nuevo(nombre, f):
    MATS.append(nombre); MI[nombre] = len(MATS) - 1; m = bpy.data.materials.new(nombre); m.use_nodes = True; f(Nodos(m.node_tree)); m.use_backface_culling = False
    import comun; comun._cache[nombre] = m; return m
def _emite(col, fza, niebla=False):
    def f(N): N.fin(N.n('Emission', None, Color=col, Strength=fza).outputs[0], niebla)
    return f
def _madera(a, b):
    def f(N):
        o = N.n('TexCoord').outputs['Object']; r = N.ruido(N.n('Mapping', None, Vector=o, Scale=(4., 1., 1.)).outputs[0], 3., 4.); N.sale(N.rampa(r, (.3, lin(a)), (.7, lin(b))), .75, N.bump(r, .4, .03), niebla=False)
    return f
def _vidrio(N):
    o = N.n('TexCoord').outputs['Object']; r = N.ruido(o, 2.2, 4.); f = N.rango(r, .42, .62); c = N.mix(f, lin('#16375F'), lin('#A9D8F2')); N.sale(c, .25, None, 0., lin('#5DA9E0'), N.rango(r, .3, .7, .08, .30), spec=.7)
def _pino(N):
    g = N.n('NewGeometry'); r = N.ruido(g.outputs['Position'], 3., 3.); N.sale(N.mix(r, lin('#12382F'), lin('#2F6E55')), .8, N.bump(r, .5, .08))
def _monte(N):
    g = N.n('NewGeometry'); p = g.outputs['Position']; r = N.ruido(p, .09, 4.); z = N.n('SeparateXYZ', None, Vector=p).outputs[2]
    k = N.rango(N.m('ADD', r, N.m('MULTIPLY', z, .011)), .66, .74); N.sale(N.mix(k, lin('#3F5F92'), (.80, .84, .90)), .85, N.bump(r, .6, .8))
def _brasa(N):
    r = N.ruido(N.n('TexCoord').outputs['Object'], 1.9, 4.); f = N.n('LayerWeight', None, Blend=.35).outputs[1]
    c = N.rampa(r, (.36, lin('#5A1206')), (.46, lin('#FF4A05')), (.56, lin('#FF9A1A')), (.68, lin('#FFE28A'))); N.fin(N.n('Emission', None, Color=N.mix(N.m('MULTIPLY', f, .6), c, lin('#C22A04')), Strength=.95).outputs[0], False)
def _halo(N):
    u = N.n('TexCoord').outputs['Object']; d = N.n('VectorMath', dict(operation='LENGTH'), i0=u).outputs['Value']; f = N.m('POWER', N.rango(d, 1., 0.), 2.4)
    e = N.n('Emission', None, Color=lin('#FF7A1E'), Strength=N.m('MULTIPLY', f, .55)); t = N.n('BsdfTransparent'); N.n('OutputMaterial', None, Surface=N.n('AddShader', None, i0=e.outputs[0], i1=t.outputs[0]).outputs[0])
nuevo('humo', lambda N: N.sale(N.mix(N.ruido(N.n('TexCoord').outputs['Object'], 1.5, 3.), lin('#8A8E9C'), lin('#C3C7D2')), .95))
nuevo('copo', _emite((.88, .92, 1.), .95)); nuevo('brasa', _brasa); nuevo('tela', lambda N: N.sale(N.atributo('acento'), .95, niebla=False)); nuevo('chispa', _emite(lin('#FFB03A'), 1.5))
nuevo('acero', lambda N: N.sale(lin('#8C98A8'), .35, None, .6)); nuevo('madera_int', _madera('#4A2A1A', '#8A5630')); nuevo('vidrio', _vidrio); nuevo('pino', _pino); nuevo('monte', _monte)
nuevo('pared_int', lambda N: N.sale(N.mix(N.ruido(N.n('TexCoord').outputs['Object'], 1.4, 4.), lin('#6E7FA0'), lin('#94A3BE')), .9, N.bump(N.ruido(N.n('TexCoord').outputs['Object'], 6., 3.), .25, .04), niebla=False))
nuevo('flama1', _emite(lin('#FF4A05'), .80)); nuevo('flama2', _emite(lin('#FF9A10'), .88)); nuevo('flama3', _emite(lin('#FFE27A'), .98))
h = nuevo('halo', _halo); h.surface_render_method = 'BLENDED'; h.use_transparent_shadow = False

for x in ('flama1', 'flama2'): material(x).use_backface_culling = True
def obj(nombre, m, color=None, M=None, tejado=None, acento=None):
    o = objeto(nombre, m.datos(nombre=nombre) if isinstance(m, Malla) else m, M=M)
    if color: o.color = (*lin(color), 1)
    if tejado: o['tejado'] = list(lin(tejado))
    if acento: o['acento'] = list(lin(acento))
    return o
def visible(objs, si):
    for o in objs: o.hide_render = not si

# ---------- casas ----------
def quad(m, P, y0, y1, mat):
    P = np.array(P, float); x, z = P[:, 0], P[:, 1]
    if (x * np.roll(z, -1) - np.roll(x, -1) * z).sum() < 0: P = P[::-1]
    m.prisma(P, y0, y1, mat)
def carambano(m, x, y, z, l): m.torno([(0, -l), (.05, 0)], 5, 'hielo', True, (x, y, z))
def techo(m, a, largo, h, t):
    """a: media anchura de la pared; vertientes a los lados de X, cumbrera a lo largo de Y"""
    m.prisma([(-a, h), (a, h), (0, h + t)], -largo / 2, largo / 2, 'muro'); L = largo / 2 + .42
    for s in (-1, 1):
        d = np.array([a, -t]) / math.hypot(a, t); n = np.array([t, a]) / math.hypot(a, t); p0 = np.array([0, h + t]); p1 = p0 + d * (math.hypot(a, t) + .55); g = np.array([s, 1])
        quad(m, [p0 * g, p1 * g, (p1 + n * .14) * g, (p0 + n * .14) * g], -L, L, 'tejado')
        q0 = p0 + n * .14; q1 = p0 + d * (math.hypot(a, t) + .36) + n * .14; quad(m, [q0 * g, q1 * g, (q1 + n * .13 - d * .05) * g, (q0 + n * .22) * g], -L + .1, L - .1, 'nieve')
        for i in range(9): carambano(m, s * p1[0] * .995, -L + .2 + i * (2 * L - .4) / 8 + .1 * math.sin(i * 5), p1[1] + .06, .16 + .2 * abs(math.sin(i * 2.7 + s)))
    m.caja((0, 0, h + t + .22), (.42, 2 * L - .25, .2), 'nieve', .09)
def ventana(m, x, y, z, w=.72, h=.86):
    m.caja((x, y, z), (w, .1, h), 'vidrio'); 
    for sx in (-1, 1): m.caja((x + sx * w / 2, y - .03, z), (.1, .16, h + .1), 'madera', .02); m.caja((x + sx * (w / 2 + .22), y - .02, z), (.3, .08, h), 'acento', .02)
    m.caja((x, y - .03, z), (.05, .13, h), 'madera'); m.caja((x, y - .03, z), (w, .13, .05), 'madera'); m.caja((x, y - .03, z + h / 2), (w + .1, .16, .1), 'madera', .02)
    m.caja((x, y - .1, z - h / 2), (w + .3, .3, .1), 'madera', .02); m.caja((x, y - .1, z - h / 2 + .09), (w + .24, .26, .12), 'nieve', .05)
def casa(w, d, h, t, frontal):
    m = Malla(); m.caja((0, 0, h / 2), (w, d, h), 'muro'); m.caja((0, 0, .22), (w + .16, d + .16, .44), 'piedra', .04); f = -d / 2
    for sx in (-1, 1):
        for sy in (-1, 1): m.caja((sx * w / 2, sy * d / 2, h / 2), (.2, .2, h), 'madera', .03)
    for z in ((h - .1,) if h < 3.6 else (h - .1, h * .5)):
        m.caja((0, f, z), (w, .16, .16), 'madera', .03)
        for s in (-1, 1): m.caja((s * w / 2, 0, z), (.16, d, .16), 'madera', .03)
    m.caja((0, f - .04, 1.12), (1.0, .14, 1.95), 'acento', .03); m.caja((.33, f - .13, 1.1), (.08, .08, .08), 'metal', .02)
    for s in (-1, 1): m.caja((s * .56, f - .05, 1.15), (.14, .2, 2.1), 'madera', .03)
    m.caja((0, f - .3, 2.28), (1.6, .75, .12), 'madera', .03); m.caja((0, f - .3, 2.42), (1.5, .7, .18), 'nieve', .08); m.caja((0, f - .35, .1), (1.3, .7, .2), 'piedra', .04)
    for s in (-1, 1): ventana(m, s * w * .33, f - .03, 1.55); 
    if h > 3.6:
        for s in (-1, 1): ventana(m, s * w * .27, f - .03, 3.15, .66, .74)
        for s in (-1, 1): m.barra((s * w * .48, f - .03, h * .52), (s * w * .40, f - .03, h - .12), .12)
    for s in (-1, 1):
        with m.push(T(s * w / 2, 0, 0), R('z', s * 90), T(0, 0, 0)): ventana(m, 0, -.03, 1.6)
    if frontal: techo(m, w / 2, d, h, t); ventana(m, 0, f - .03, h + t * .30, .55, .55)
    else:
        with m.push(R('z', 90)): techo(m, d / 2, w, h, t)
    cx, cy = (w * .24, .6) if frontal else (w * .28, .55); m.caja((cx, cy, h + t * .75), (.62, .62, 1.9), 'piedra', .04); m.caja((cx, cy, h + t * .75 + .95), (.78, .78, .14), 'piedra', .03); m.caja((cx, cy, h + t * .75 + 1.1), (.70, .70, .24), 'nieve', .1)
    return m.datos(nombre='casa')
CASAS = [casa(5, 4.6, 3.2, 2.1, False), casa(4.4, 4.6, 4.3, 2.3, True), casa(5.4, 5, 2.8, 2.2, False)]
MURO = ['#C9D3E3', '#8FA9C9', '#B7A6C9', '#7FA7AE', '#D8CFC6', '#93A2BE', '#A9BFC2']; TEJ = ['#34507E', '#4B3F74', '#2C6270', '#5A4A5E', '#3B4660']; ACE = ['#2E6E8E', '#5B4A92', '#3F7D74', '#7C4A6B', '#49618F']
def pon_casa(k, x, y, giro):
    c = lambda L: L[int(rn2.integers(len(L)))]
    obj('casa', CASAS[k], c(MURO), T(x, y) @ R('z', giro) @ S(1, 1, rn2.uniform(.95, 1.12)), c(TEJ), c(ACE))
for i, y in enumerate((-15, -8.5, -2, 4.5, 11, 17.5)):
    for s in (-1, 1):
        pon_casa((i + (s > 0)) % 3, s * (7.6 + rnd.uniform(-.2, .5)), y + rnd.uniform(-.4, .4), -s * 90)
        pon_casa((i + 1) % 3, s * (15 + rnd.uniform(-1, 1)), y + 2, -s * 90 + rnd.uniform(-15, 15))
for i in range(9): pon_casa(i % 3, -24 + i * 6 + rnd.uniform(-1, 1), 35 + rnd.uniform(-2, 3), rnd.uniform(-20, 20))
for i in range(12): pon_casa(i % 3, -36 + i * 6.5 + rn2.uniform(-1, 1), 46 + rn2.uniform(-3, 5), rn2.uniform(-25, 25))

# casa de los guardias, al fondo de la calle: cumbrera plana para andar
GY, GZ = 25.0, 6.6
m = Malla(); W, D, H = 6.4, 5., 4.2; m.caja((0, 0, H / 2), (W, D, H), 'muro'); m.caja((0, 0, .3), (W + .2, D + .2, .6), 'piedra', .05)
for x in (-W / 2, -1.1, 1.1, W / 2): m.caja((x, -D / 2, H / 2), (.2, .2, H), 'madera', .03)
for z in (2.5, H - .1): m.caja((0, -D / 2, z), (W, .18, .18), 'madera', .03)
m.caja((0, -D / 2 - .05, 1.2), (1.5, .14, 2.2), 'acento', .03)
for x in (-2.15, 2.15): ventana(m, x, -D / 2 - .03, 1.5); ventana(m, x, -D / 2 - .03, 3.3, .8, .8)
ventana(m, 0, -D / 2 - .03, 3.3, .9, .8)
with m.push(R('z', 90)): m.prisma([(-3, H - .15), (3, H - .15), (3, H + .02), (.45, GZ - .12), (-.45, GZ - .12), (-3, H + .02)], -W / 2 - .4, W / 2 + .4, 'tejado')
for i in range(15): carambano(m, -3.4 + i * .486, -3.0, H - .1, .2 + .22 * abs(math.sin(i * 2.3)))
obj('guardias', m, '#A9B7CF', T(0, GY), '#3A4E7C', '#33467A')
def alt_tejado(x, y):
    b = np.abs(y); z = np.where(b < .45, GZ, GZ - (b - .45) * (GZ - H - .12) / 2.55) + (fbm(x, y, .9, 3) - .5) * .16 * suave(.42, .9, b)
    for i in range(20):    # pisadas en la nieve del tejado
        px = -2.6 + (i * .618 % 1) * 5.2; py = -.75 - (i * .37 % 1) * 1.9; z = z - .075 * np.exp(-((x - px) / .11) ** 4 - ((y - py) / .17) ** 4)
    borde = np.maximum(suave(3.42, 3.6, np.abs(x)), suave(2.88, 3.0, b)); return z - .2 * borde
o = rejilla(np.linspace(-3.6, 3.6, 130), np.linspace(-3, 3, 120), alt_tejado, 'nieve_tejado', material('nieve')); o.location = (0, GY, 0)
m = Malla(); py = -2.0; pz = GZ - (2.0 - .45) * .89    # buhardilla
m.caja((-1.0, py + .2, pz + .25), (1.05, 1.1, 1.0), 'muro'); ventana(m, -1.0, py - .36, pz + .36, .5, .5)
with m.push(T(-1.0, py + .25, 0)): techo(m, .55, 1.0, pz + .72, .42)
m.barra((.95, -2.75, H + .45), (.95, -.5, GZ + .12), .08); m.barra((1.5, -2.75, H + .45), (1.5, -.5, GZ + .12), .08)
for i in range(7): k = (i + .5) / 7; m.barra((.95, -2.75 + 2.25 * k, H + .47 + (GZ - H - .33) * k), (1.5, -2.75 + 2.25 * k, H + .47 + (GZ - H - .33) * k), .06)
obj('buhardilla', m, '#8FA9C9', T(0, GY), '#3A4E7C', '#33467A')
m = Malla(); m.caja((0, 0, .5), (.85, .8, 1.5), 'piedra', .04); m.caja((0, 0, 1.27), (1.05, .98, .18), 'piedra', .04); obj('chimenea', m, None, T(0, GY, GZ))

# ---------- suelo con pisadas ----------
PIS = []
for i in range(15):
    x = rn2.uniform(-3.6, 3.6); y = rn2.uniform(-14, -6); g = rn2.uniform(-.12, .12)
    for j in range(int(rn2.integers(18, 44))): PIS.append((x + g * j * .42 + (.13 if j % 2 else -.13), y + j * .42, g))
def alt_suelo(x, y):
    b = np.abs(x); z = (fbm(x, y, 2.2, 5) - .5) * .10 * suave(1.2, 4, np.hypot(x, y)) + suave(4.2, 6.2, b) * (.10 + .55 * fbm(x, y, 2.6, 9)) + suave(6, 60, np.hypot(x, y) - 30) * 3 * fbm(x, y, 30, 2)
    for px, py, g in PIS:
        k = (np.abs(x - px) < .3) & (np.abs(y - py) < .4)
        if k.any(): z[k] -= .055 * np.exp(-((x[k] - px) / .115) ** 4 - ((y[k] - py) / .185) ** 4)
    return z - .01
def pisado(x, y): return np.clip(1 - suave(1.5, 4.2, np.abs(x)), 0, 1) * .55 + .4 * (1 - suave(.6, 1.5, np.hypot(x, y)))
rejilla(eje_denso(-5, 5, .065, -260, 260, 1.12), eje_denso(-13, 5, .065, -120, 300, 1.12), alt_suelo, 'suelo', mat_suelo('suelo'), pisado)
for i in range(30):
    a = math.radians(-30 + i * 8.2); r = 105 + rnd.uniform(-12, 30); h = rnd.uniform(16, 40); m = Malla(); n = 9; f = rnd.uniform(0, 6)
    m.torno([(h * 1.15, 0), (h * .78, h * .22), (h * .50, h * .48), (h * .22, h * .76), (0, h)], n, 'monte', False, fase=f); obj('monte', m, None, T(r * math.cos(a), r * math.sin(a) + 10, -1) @ R('z', i * 40) @ S(1, .8, 1))

# ---------- atrezo ----------
def pino(h, n):
    m = Malla(); m.cil((0, 0, 0), .16, h * .3, 'madera', 7)
    for i in range(n):
        z = h * (.16 + .62 * i / n); r = h * .30 * (1 - i / (n + .8)); e = h * .36
        m.torno([(0, z + .05), (r, z), (0, z + e)], 9, 'pino', False, fase=i); m.torno([(r * .70, z + e * .29), (r * .62, z + e * .46), (0, z + e * 1.06)], 9, 'nieve', True, fase=i)
    return m.datos(nombre='pino')
PINO = [pino(4.2, 4), pino(5.6, 5), pino(3.2, 3)]
for i in range(70):
    a = rn2.uniform(-.3, math.pi + .3); r = rn2.uniform(42, 82); obj('pino', PINO[i % 3], None, T(r * math.cos(a), 12 + r * math.sin(a), 0) @ R('z', i * 50) @ S(rn2.uniform(1.0, 1.7)))
for s, y, k in ((-1, -11.8, 0), (1, -5.2, 2), (1, 1.4, 0), (-1, 7.8, 1), (1, 14.3, 2), (-1, 14.4, 0), (-1, 1.3, 2), (1, -11.9, 1)): obj('pino', PINO[k], None, T(s * 5.35, y, .1) @ R('z', y * 30) @ S(.8))
def farol():
    m = Malla(); m.caja((0, 0, .2), (.4, .4, .4), 'piedra', .05); m.caja((0, 0, 1.4), (.13, .13, 2.4), 'madera', .02); m.caja((.25, 0, 2.55), (.7, .1, .1), 'madera', .02); m.caja((.5, 0, 2.2), (.3, .3, .42), 'hielo', .05); m.caja((.5, 0, 2.45), (.4, .4, .08), 'oscuro', .02); m.caja((.5, 0, 2.54), (.34, .34, .12), 'nieve', .05)
    return m.datos(nombre='farol')
FAR = farol()
for s, y in ((-1, -9.8), (1, -7.2), (-1, 3.6), (1, 5.6), (-1, 11), (1, 12)): obj('farol', FAR, None, T(s * 4.35, y) @ R('z', 0 if s < 0 else 180))
def barril():
    m = Malla(); m.torno([(0, 0), (.30, 0), (.38, .4), (.30, .82), (0, .82)], 12, 'madera'); [m.torno([(r, z), (r + .02, z), (r + .02, z + .07), (r, z + .07)], 12, 'oscuro') for r, z in ((.335, .12), (.345, .6))]; m.caja((0, 0, .88), (.5, .5, .16), 'nieve', .07); return m.datos(nombre='barril')
BAR = barril()
def cajon(): m = Malla(); m.caja((0, 0, .32), (.7, .7, .64), 'madera', .03); [m.caja((0, s * .35, .32), (.74, .06, .1), 'madera', .01) for s in (-1, 1)]; m.caja((0, 0, .70), (.62, .62, .16), 'nieve', .07); return m.datos(nombre='cajon')
CAJ = cajon()
for i, (x, y) in enumerate(((-4.7, -6.6), (-4.6, -5.9), (4.75, -9.6), (4.7, -3.4), (4.5, -2.7), (-4.8, .3), (4.6, 3), (-4.7, 5.5), (4.8, 8.5), (-4.6, 9.4), (-4.5, -12.8))): obj('trasto', (BAR, CAJ)[i % 2], None, T(x, y, .06) @ R('z', i * 37))
def cartel():    # señal: prohibido el fuego
    m = Malla(); m.caja((0, 0, 1.1), (.14, .14, 2.2), 'madera', .02); m.anillo(.0, .52, 0, 360, -.10, -.06, 'blanco', c=(0, 2.35)); m.anillo(.44, .60, 0, 360, -.13, -.05, 'rojo', c=(0, 2.35))
    m.prisma([(0, 2.02), (.17, 2.12), (.20, 2.32), (.10, 2.46), (.02, 2.68), (-.10, 2.48), (-.20, 2.34), (-.17, 2.12)], -.13, -.10, 'oscuro')
    with m.push(T(0, 0, 2.35), R('y', 45)): m.caja((0, -.15, 0), (1.0, .05, .11), 'rojo')
    m.caja((0, -.08, 2.99), (.6, .2, .14), 'nieve', .06); return m.datos(nombre='cartel')
CAR = cartel()
for x, y, g in ((3.9, -10.4, -12), (-2.9, 10.5, 14), (3.5, 19.6, 0)): obj('cartel', CAR, None, T(x, y) @ R('z', g))
m = Malla()                                                 # muñeco de nieve
for z, r in ((.42, .5), (1.08, .36), (1.58, .25)): m.torno([(r * math.sin(a), z - r * math.cos(a)) for a in np.linspace(0, math.pi, 9)], 14, 'nieve')
for s in (-1, 1): m.caja((s * .09, -.23, 1.64), (.05, .04, .05), 'oscuro', .01); m.barra((s * .3, 0, 1.15), (s * .8, -.1, 1.5), .05)
obj('monigote', m, None, T(-3.95, -8.2, 0) @ R('z', 35))

# ---------- interior de Nilo, lejos del pueblo ----------
IX = 300.; m = Malla()
for i in range(13): m.caja((-2.3 + i * .385, 0, -.05), (.375, 7, .1), 'madera_int', .012)
m.caja((0, 0, -.2), (6, 8, .16), 'oscuro'); m.caja((0, 2.6, 1.6), (6, .2, 3.4), 'pared_int'); m.caja((-2.3, 0, 1.6), (.2, 6, 3.4), 'pared_int'); m.caja((2.3, 0, 1.6), (.2, 6, 3.4), 'pared_int'); m.caja((0, 0, 3.35), (6, 6, .2), 'madera_int')
for y in (-.4, 1.0, 2.3): m.caja((0, y, 3.12), (5, .22, .28), 'madera_int', .03)
for x in (-1.75, .1, 1.95): m.caja((x, 2.47, 1.6), (.16, .1, 3.2), 'madera_int', .02)
m.caja((0, 2.46, .12), (5, .1, .24), 'madera_int', .02)
m.caja((-.85, 2.47, 1.95), (.95, .06, 1.05), 'vidrio')
for s in (-1, 1): m.caja((-.85 + s * .5, 2.42, 1.95), (.1, .16, 1.2), 'madera_int', .02); m.caja((-.85, 2.42, 1.95 + s * .55), (1.1, .16, .1), 'madera_int', .02)
m.caja((-.85, 2.42, 1.95), (.05, .1, 1.05), 'madera_int'); m.caja((-.85, 2.42, 1.95), (.95, .1, .05), 'madera_int'); m.caja((-.85, 2.36, 1.50), (1.0, .26, .14), 'nieve', .06)
m.caja((1.0, 2.36, 2.42), (1.5, .32, .07), 'madera_int', .02)      # estante
for i, (x, r, h) in enumerate(((.45, .09, .26), (.70, .12, .20), (1.0, .08, .32), (1.28, .11, .24), (1.55, .09, .2))): m.cil((x, 2.34, 2.46), r, h, ('hielo', 'acero', 'madera_int')[i % 3], 10)
m.caja((-1.22, 1.95, .52), (.75, .65, .8), 'oscuro', .04); m.caja((-1.22, 1.60, .5), (.46, .06, .42), 'acero', .02); m.cil((-1.45, 2.05, .9), .1, 2.3, 'oscuro', 10); m.caja((-1.22, 1.52, .22), (.9, .5, .3), 'nieve', .13); m.caja((-1.15, 1.9, .98), (.5, .5, .2), 'nieve', .09)
for sx in (-1, 1):
    for sy in (-1, 1): m.caja((-1.22 + sx * .3, 1.95 + sy * .25, .06), (.08, .08, .14), 'oscuro')
obj('cuarto', m, None, T(IX))
m = Malla()                                                 # mecedora y manta
m.caja((.95, 1.75, .42), (.95, .8, .12), 'madera_int', .03)
for x in (-.36, -.12, .12, .36): m.caja((.95 + x, 2.12, .98), (.14, .08, 1.2), 'madera_int', .02)
m.caja((.95, 2.12, 1.6), (1.05, .12, .16), 'madera_int', .04)
for sx in (-1, 1):
    m.caja((.95 + sx * .48, 1.75, .3), (.1, .8, .6), 'madera_int', .03); m.caja((.95 + sx * .5, 1.7, .78), (.12, .85, .08), 'madera_int', .03); m.caja((.95 + sx * .5, 1.35, .6), (.08, .08, .34), 'madera_int', .02)
    m.barra((.95 + sx * .48, 1.15, .1), (.95 + sx * .48, 1.75, .03), .08, 'madera_int'); m.barra((.95 + sx * .48, 1.75, .03), (.95 + sx * .48, 2.4, .12), .08, 'madera_int')
m.caja((.95, 1.24, .13), (.75, .42, .26), 'madera_int', .04); obj('mecedora', m, None, T(IX))
m = Malla(); m.torno([(0, 0), (1.5, 0), (1.5, .025), (0, .025)], 28, 'tela'); obj('alfombra', m, None, T(IX + .3, .5, .01) @ S(1, .8, 1), None, '#44508C')
m = Malla(); m.torno([(0, 0), (1.05, 0), (1.05, .035), (0, .035)], 28, 'tela'); obj('alfombra2', m, None, T(IX + .3, .5, .01) @ S(1, .8, 1), None, '#7E86B8')
# leña de la hoguera
m = Malla()
for i in range(7):
    a = i * 2 * math.pi / 7; m.barra((.56 * math.cos(a), .56 * math.sin(a), .06), (.08 * math.cos(a), .08 * math.sin(a), .38), .14, 'madera_int', .02)
for i in range(11):
    a = i * 2 * math.pi / 11 + .2; m.caja((.78 * math.cos(a), .78 * math.sin(a), .06), (.24, .2, .2), 'piedra', .06)
obj('lenos', m).visible_shadow = False

# ---------- piezas que se mueven ----------
def pala():
    m = Malla(); m.caja((0, 0, 0), (.07, .07, 1.3), 'madera_int', .015); m.caja((0, 0, -.8), (.36, .07, .42), 'acero', .03); m.caja((0, 0, .66), (.24, .08, .08), 'madera_int', .02); return m.datos(nombre='pala')
PALA = pala(); PALA.use_fake_user = True
def esfera(m, c, r, mat, n=14, an=8): m.torno([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, an)], n, mat, True, c)
def bola(mat, n=14, an=8): m = Malla(); esfera(m, (0, 0, 0), 1, mat, n, an); return m.datos(nombre='bola_' + mat)
def nube(mat, s=1):
    m = Malla(); esfera(m, (0, 0, 0), .8, mat, 12, 7)
    for i in range(6): a = i * 2.4 + s; esfera(m, (.5 * math.cos(a), .5 * math.sin(a), .38 * math.sin(i * 1.9 + s)), .42 + .12 * math.sin(i * 3 + s), mat, 10, 6)
    return m.datos(nombre='nube_' + mat)
NUB = [nube('humo', s) for s in range(4)]; humo = [obj(f'humo{i}', NUB[i % 4]) for i in range(16)]
GRU = nube('nieve', 5); grumo = [obj(f'grumo{i}', GRU) for i in range(12)]
tapon = obj('tapon', nube('nieve', 9)); brasa = obj('brasa', bola('brasa'))
CH = bola('chispa', 5, 4); chispas = [obj(f'chispa{i}', CH) for i in range(22)]
m = bpy.data.meshes.new('halo'); m.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); m.materials.append(material('halo')); halo = objeto('halo', m)
for o in chispas + [halo, brasa]: o.visible_shadow = False
def lengua(m, x, y, alto, r, t, f, mat):
    """lengua de fuego que ondea: anillos desplazados con el tiempo"""
    P = []; n = 9; an = 9; V = []; N = []; Q = []
    for i in range(n):
        u = i / (n - 1); rr = r * (math.sin(math.pi * min(1, .22 + u * .80)) ** .9) * (1 - u ** 3); rr = max(rr, 0)
        cx = x * (1 - .55 * u) + .16 * u * alto * math.sin(t * 9 - u * 5 + f); cy = y * (1 - .55 * u) + .12 * u * alto * math.cos(t * 8 - u * 4 + f * 1.7)
        for j in range(an): a = j * 2 * math.pi / an; V.append((cx + rr * math.cos(a), cy + rr * math.sin(a), alto * u)); N.append((math.cos(a), math.sin(a), .35))
    for i in range(n - 1):
        for j in range(an): k = (j + 1) % an; Q.append((i * an + j, i * an + k, (i + 1) * an + k, (i + 1) * an + j))
    m.add(V, N, [q[::-1] for q in Q] if mat != 'flama3' else Q, (), mat)   # caras interiores: deja ver las capas de dentro
copo = coleccion('copo', bola('copo', 10, 7))
NC = 1100; nevada = Multitud('nevada', copo, NC)
CP = rnd.uniform(0, 1, (NC, 3)); CE = rnd.uniform(.018, .045, NC)
def nieva(t, centro, caja=(16, 24, 14)):
    p = CP.copy(); p[:, 2] = (p[:, 2] - t * (.10 + CP[:, 0] * .05)) % 1; b = np.array(caja, float)
    q = (p - .5) * b + np.array(centro); q[:, 0] += .35 * np.sin(t * 1.3 + CP[:, 1] * 20)
    lejos = np.linalg.norm(q - np.array(cam.matrix_world.translation), axis=1) > 2.6   # sin copos pegados a la cámara
    nevada.pon(q, np.zeros((NC, 3)), CE * lejos, np.zeros(NC))

vivos = []
def pinta(me, C):
    for nombre in ('c_piel', 'c_ropa1', 'c_ropa2', 'c_pelo'):
        at = me.attributes.new(nombre, 'FLOAT_COLOR', 'POINT'); d = np.zeros((len(me.vertices), 4), 'f'); d[:, 3] = 1
        for a, b, col in C: d[a:b, :3] = lin(col)
        at.data.foreach_set('color', d.ravel())
LANA = ['#2F6F8F', '#4B5F9E', '#6A4C93', '#3E7C6B', '#7C5A78', '#5C6F86', '#8C4F74', '#3B6B5B', '#5A8FB0', '#7A6FB0']; BUF = ['#C9D6E8', '#8FC1D4', '#B9A5D6', '#5E86B8', '#A8C9BE']
def actor(v, p, giro, pose, tipo, esc=1., **k):
    if tipo == 'vecino': k = dict(ropa=LANA[(v * 7) % 10], pantalon=['#26334F', '#35304F', '#2B4048'][v % 3], bufanda=BUF[(v * 3) % 5], gorro=['pompon', 'orejeras', 'capucha', 'ushanka', 'pelo_largo', 'pelo', 'pompon'][v % 7], mochila=False)
    m = Malla(); C = personaje(m, v, pose=dict(pose, giro=giro), esc=esc, det=True, **k); me = m.datos(nombre='actor'); pinta(me, C)
    o = obj('actor', me, None, T(*p)); vivos.append(o); return o
def suelta(nombre, me, _, M): o = obj(nombre, me, None, M); vivos.append(o); return o
def hacia(dx, dy): return math.degrees(math.atan2(dx, -dy))   # giro para mirar hacia (dx, dy)
def paso(f, amp): a = math.sin(f) * amp; return dict(pi=(a, max(0, -math.cos(f)) * amp * .9), pd=(-a, max(0, math.cos(f)) * amp * .9), bi=(-a, 18), bd=(a, 18), dz=abs(math.cos(f)) * amp * .0012)
def mezcla(p, q, k): return {c: tuple(np.array(p.get(c, (0, 0))) * (1 - k) + np.array(q.get(c, (0, 0))) * k) if isinstance(q.get(c, p.get(c)), tuple) else p.get(c, 0) * (1 - k) + q.get(c, 0) * k for c in set(p) | set(q)}
def s01(a, b, t): return float(suave(a, b, t))
def apunta(cam, p, q):
    d = np.asarray(q, float) - np.asarray(p, float); mira(cam, p, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(-d[0], d[1])))
cam = camara(35)

# ---------- planos ----------
AC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'accion.json'))); V1 = AC['V1']; VEC = AC['VEC']   # recorridos aprobados en el bloqueo
def plano1(t):
    k = s01(-.6, 4.6, t); cam.data.lens = 30
    apunta(cam, (1.2 * (1 - k), -27 + 11.5 * k, 17 - 13.6 * k), (0, 2 + 2 * k, 1.5 - .2 * k)); nieva(t, (0, -8, 6))
    for i, (x, y, s, v, f) in enumerate(V1): actor(i, (x, y + s * v * (t - 2), 0), 180 if s > 0 else 0, dict(paso(f + t * v * 6.5, 26), incl=6), 'vecino')
def plano2(t):
    k = s01(0, 3.75, t); cam.data.lens = 39
    apunta(cam, (3.2 - 1.8 * k, GY - 8.8 + 1.2 * k, GZ + 3.0), (0, GY, GZ + .72)); nieva(t + 9, (0, GY - 2, GZ + 1))
    lleno = 0
    for i, (sx, fase) in enumerate(((-1, 0.), (1, .55))):
        c = (t + fase) / 1.1; u = c % 1; carga = s01(0, .4, u) - s01(.45, .62, u)     # recoge, lanza
        a = 25 + 60 * s01(.4, .6, u) * (1 - s01(.75, 1, u)); inc = 28 * carga; giro = sx * -65
        actor(3 + i * 2, (sx * 1.55, GY - .05, GZ), giro, dict(bi=(a, 25), bd=(a + 12, 25), cruza=18, incl=inc, pi=(14, 6), pd=(-14, 6)), 'guardia', gorro='casco', ropa='#26436E', pantalon='#1B2436', bufanda='#E8B23A')
        al = math.radians(a + 6); a2 = al + math.radians(25); ic = math.radians(inc); ff = .3 * (math.sin(al) + math.sin(a2)); uu = .52 - .3 * (math.cos(al) + math.cos(a2))    # posición real de las manos
        gr = math.radians(giro); fr = np.array([math.sin(gr), -math.cos(gr), 0]); mano = np.array([sx * 1.55, GY - .05, GZ + .65]) + fr * (ff * math.cos(ic) + uu * math.sin(ic)) + np.array([0, 0, uu * math.cos(ic) - ff * math.sin(ic)])
        be = math.radians(-52 + 82 * s01(.4, .6, u) * (1 - s01(.75, 1, u))); dp = fr * math.cos(be) + np.array([0, 0, math.sin(be)]); punta = mano + dp * .89
        suelta('pala', PALA, 'prop', orienta(mano + dp * .25, mano - dp) @ S(1, 1, .8))
        for j in range(4):
            g = grumo[i * 6 + j]; g.hide_render = not .5 < u < .85; w = min(1, max(0, (u - .5) / .35)); p0 = punta + np.array([0, 0, .1]); p1 = np.array([0, GY, GZ + 1.6])
            r = p0 * (1 - w) + p1 * w; r[2] += 1.1 * 4 * w * (1 - w) * .6; pon(g, T(*(r + .1 * np.array([math.sin(j * 9), math.cos(j * 5), math.sin(j * 4)]))) @ S(.13 + .03 * j))
        lleno += int(c - .85 + 1) if c >= .85 else 0
    tp = min(1, lleno / 6 + .02); tapon.hide_render = lleno == 0; pon(tapon, T(0, GY, GZ + 1.38) @ S(.35 + .32 * tp, .35 + .3 * tp, .12 + .4 * tp))
    for i, h in enumerate(humo):
        n = t * .55 + i / 16; u = n % 1; nace = t - u / .55; sale = nace < 2.7; h.hide_render = not sale
        pon(h, T(.5 * u * u + .12 * math.sin(i * 7), GY + .1 * math.cos(i * 5), GZ + 1.5 + 3.6 * u) @ S(.16 + .5 * u * (1 - .5 * tp)))
def manos(t, sopla): return dict(bi=(38, 52 + 8 * sopla), bd=(38, 52 + 8 * sopla), cruza=48, cab=6 + 10 * sopla)
NILO = dict(gorro='pompon', ropa='#F2A81D', pantalon='#5A3A25', bufanda='#1E9E8F', piel='#D99A6C', mochila=False)
ABU = dict(gorro='pelo', pelo='#C9CBD3', ropa='#7B45C4', pantalon='#3B2A55', bufanda='#7FB9C9', piel='#E3A880', falda=True, mochila=False)
def plano3(t):
    k = s01(-.2, 4.3, t); cam.data.lens = 40
    apunta(cam, (IX - .5 + .3 * k, -3.9 + 1.0 * k, 1.55), (IX + .12, .4, 1.0 - .02 * k)); nieva(0, (0, -200, 0))
    ab = s01(.7, 1.5, t); p = manos(t, .15); p['cruza'] = 58 - 14 * ab; p['cab'] = 14 - 9 * s01(2.1, 2.7, t); p['cabz'] = 30 * s01(2.1, 2.7, t) - 30 * s01(3.4, 3.9, t)
    actor(1, (IX - .3, -.3 + .01 * math.sin(t * 3), 0), 0, p, 'nilo', .78, **NILO)
    tb = .014 * math.sin(t * 55); actor(3, (IX + .95 + tb, 1.62, 0), -12, dict(bi=(42, 70), bd=(46, 72), cruza=52, incl=14, cab=12 + 2 * math.sin(t * 40), pi=(80, 80), pd=(80, 80), dz=.30), 'abuela', .92, **ABU)
    brasa.hide_render = ab < .1; pon(brasa, T(IX - .3, -.72, .90) @ S(.075 * ab * (1 + .12 * math.sin(t * 9)))); halo.hide_render = ab < .1; pon(halo, T(IX - .3, -.80, .92) @ S(.42 * ab * (1 + .06 * math.sin(t * 9)))); L_BRASA.location = (IX - .3, -.80, 1.02); L_BRASA.data.energy = 9 * ab * (1 + .12 * math.sin(t * 9))
def plano4(t):
    T4 = t + CORTES[3]; cam.data.lens = 38
    p = spline([0, 1.9, 4.6, 7.2, 10.1], [(.55, -3.3, 1.25), (.45, -3.7, 1.35), (.2, -9.4, 3.9), (-.3, -9.0, 3.6), (-.5, -6.7, 2.7)], t)
    q = spline([0, 1.9, 4.6, 7.2, 10.1], [(-.3, .4, .62), (-.25, .4, .68), (0, 1.0, .55), (0, .8, .5), (0, .6, .55)], t); apunta(cam, p, q); nieva(t + 20, (0, -1, 5))
    ll = T4 - LLAMA; sopla = s01(.35, .7, t) * (1 - s01(1.8, 2.2, t)); g = s01(0, .5, ll) * (1 + .35 * math.exp(-max(ll, 0) * 3) * (ll > 0))
    P = mezcla(dict(manos(t, sopla), incl=34, dz=0., pi=(62, 105), pd=(20, 95)), dict(bi=(62, 22), bd=(62, 22), cruza=10, incl=6, cab=0, dz=0., pi=(0, 0), pd=(0, 0)), s01(2.2, 2.9, t)); P['cabz'] = 32 * math.sin((t - 2.9) * 1.7) * s01(2.9, 3.2, t) * (1 - s01(5.4, 6, t))
    P['risa'] = float(t > 7.3); actor(1, (-.78, .5, 0), hacia(.78, -.62), P, 'nilo', .78, **NILO)
    brasa.hide_render = ll > .1; pon(brasa, T(-.12, .02, .45) @ S(.08 * (1 + .5 * sopla)))
    halo.hide_render = ll <= 0; visible(chispas, ll > 0); fl = 1 + .10 * math.sin(T4 * 13) + .06 * math.sin(T4 * 29 + 1); g1 = min(g, 1.); L_FUEGO.data.energy = 190 * g * fl + 14 * (1 + sopla) * (1 - g1) if ll > 0 else 14 * (1 + sopla)   # la brasa cede el paso a la llama sin apagón; L_ALTA.data.energy = 620 * g * fl if ll > 0 else 0
    L_FUEGO.location = (.05 * math.sin(T4 * 9), .05 * math.cos(T4 * 11), .62 + .83 * g1)
    if ll > 0:
        m = Malla()
        for i in range(7):
            a = i * 2 * math.pi / 6; r = 0 if i == 6 else .26; al = (.62 + .20 * math.sin(T4 * 7 + i * 2.1) + (.62 if i == 6 else 0)) * g
            for mat, e in (('flama1', 1.), ('flama2', .72), ('flama3', .44)):
                x, y = r * math.cos(a), r * math.sin(a); d = (1 - e) * .16; lengua(m, x + p[0] / 9 * d, y + p[1] / 5 * d, al * .88 * e, (.19 if i < 6 else .24) * e * min(1, g) + .001, T4, i * 1.3, mat)
        suelta('llamas', m.datos(nombre='llamas'), None, T(0, 0, .14)).visible_shadow = False
        for i, c in enumerate(chispas):
            u = (ll * (.35 + .02 * (i % 7)) + i * .618) % 1; c.hide_render = ll < .2 + u * 2; pon(c, T(.25 * math.sin(i * 7) + .35 * u * math.sin(T4 * 2 + i), .25 * math.cos(i * 5) + .3 * u * math.cos(T4 * 1.7 + i), .6 + 2.6 * u) @ S(.022 * (1 - u) + .003))
        pon(halo, T(0, -.05, .30 + .45 * g1) @ R('x', -8) @ S(2.0 * g * fl))
    ka = s01(3.6, 6.8, t)
    if ka > 0: actor(3, (1.05, 1.25 + 14 * (1 - ka), 0), hacia(-1.05, -1.25) * ka, mezcla(paso(t * 7, 22 * (0 < ka < 1)), dict(bi=(64, 18), bd=(64, 18), cruza=8, incl=8, risa=1.), s01(6.6, 7.2, t)), 'abuela', .92, **ABU)
    for w in VEC:
        fin = w['lle']; k = np.clip((t - fin + 2.5) / 2.5, 0, 1); k = 1 - (1 - k) ** 1.35; corre = 1 - s01(fin - .35, fin + .05, t); x = w['x0'] + (w['x'] - w['x0']) * float(suave(.35, 1, k)); y = w['y0'] + (w['y'] - w['y0']) * k
        if k <= 0: continue
        gf = hacia(-w['x'], -w['y']); gc = 0 if w['y0'] > w['y'] else 180; d = (gf - gc + 180) % 360 - 180; giro = gc + d * s01(fin - .7, fin, t)
        su = 6.2 + (w['v'] % 5) * .13; ca = s01(su + .35, su + 1.1, t); arr = dict(paso(w['f'] + t * 11, 38 * corre), incl=12 * corre)
        alza = dict(bi=(75, 50), bd=(75, 50), cruza=18, incl=2); arr = mezcla(arr, alza, .85 * (1 - s01(su, su + .3, t)))
        if corre > 0: arr['pi'], arr['pd'] = paso(w['f'] + t * 11, 38 * corre)['pi'], paso(w['f'] + t * 11, 38 * corre)['pd']
        cal = dict(bi=(68 + 5 * math.sin(t * 5 + w['f']), 14), bd=(68 + 5 * math.sin(t * 5 + w['f'] + 1), 14), cruza=6, incl=9, cab=4, risa=1.); arr = mezcla(arr, cal, ca)
        actor(w['v'], (x, y, 0), giro, arr, 'vecino')
        th = math.radians(giro); fr = np.array([math.sin(th), -math.cos(th), 0]); la = np.array([math.cos(th), math.sin(th), 0]); cae = s01(su, su + .45, t) ** 2
        base = np.array([x, y, 0]) + fr * (.62 - .1 * cae) + la * .3 * cae; ang = 60 * (1 - cae) + 88 * cae
        dirp = la * math.sin(math.radians(ang)) + np.array([0, 0, 1]) * math.cos(math.radians(ang)); c0 = base + np.array([0, 0, 1.42 * (1 - cae) + .08])
        suelta('pala', PALA, 'prop', orienta(c0, c0 - dirp))
def luz(tipo, color, energia, **k):
    l = bpy.data.lights.new('l_' + tipo, tipo); l.color = color; l.energy = energia
    for a, v in k.items(): setattr(l, a, v)
    return objeto('l_' + tipo, l)
L_FUEGO = luz('POINT', (1., .42, .12), 0, shadow_soft_size=.10); L_ALTA = luz('POINT', (1., .46, .16), 0, shadow_soft_size=.3, use_shadow=False); L_ALTA.location = (0, -.4, 3.4); L_BRASA = luz('POINT', (1., .38, .10), 0, shadow_soft_size=.08)
L_VENT = luz('AREA', (.60, .76, 1.), 0, size=1.3); L_VENT.location = (IX - .85, 2.2, 2.1); L_VENT.rotation_euler = (math.radians(-62), 0, 0)
L_REL = luz('AREA', (.58, .68, 1.), 0, size=2.5); L_REL.location = (IX - 1.6, -3.2, 2.9); L_REL.rotation_euler = (math.radians(48), 0, math.radians(-24))
SOL = bpy.data.objects['sol']
DIA = dict(cielo=[(0, (.70, .80, .93)), (.35, (.36, .58, .88)), (1, (.16, .36, .75))], amb=(.50, .64, .95), fa=.72, sol=((-.50, -.55, .72), (1., .84, .64), 3.0), nb=(.70, .80, .93))
LUZ = [DIA, DIA, dict(cielo=DIA['cielo'], amb=(.36, .48, .85), fa=.52, sol=((0, 0, 1), (1, 1, 1), 0), nb=(.1, .15, .3)),
       dict(cielo=[(0, (.72, .42, .50)), (.13, (.36, .30, .60)), (.5, (.06, .10, .32))], amb=(.20, .32, .80), fa=.55, sol=((-.6, .45, .6), (.50, .62, 1.), .55), nb=(.30, .28, .54))]
_luz = [None]
def pon_luz(n):
    if _luz[0] == n: return
    _luz[0] = n; L = LUZ[n]; N = Nodos(sc.world.node_tree); z = N.n('SeparateXYZ', None, Vector=N.n('TexCoord').outputs['Generated']).outputs[2]
    a = N.n('Background', None, Color=N.rampa(N.m('MAXIMUM', z, 0.), *L['cielo']), Strength=1.).outputs[0]; b = N.n('Background', None, Color=L['amb'], Strength=L['fa']).outputs[0]
    N.n('OutputWorld', None, Surface=N.n('MixShader', None, i0=N.n('LightPath').outputs['Is Camera Ray'], i1=b, i2=a).outputs[0])
    d, c, e = L['sol']; SOL.data.energy = e; SOL.data.color = c; SOL.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); SOL.hide_render = e == 0
    for m in bpy.data.materials:
        if m.node_tree and 'niebla' in m.node_tree.nodes: m.node_tree.nodes['niebla'].inputs[0].default_value = (*L['nb'], 1)
    L_VENT.data.energy = 130 if n == 2 else 0; L_REL.data.energy = 40 if n == 2 else 0; visible([L_VENT, L_REL, L_BRASA], n == 2); visible([L_FUEGO, L_ALTA], n == 3)
def actualiza(f):
    global vivos
    for o in vivos:
        me = o.data; bpy.data.objects.remove(o)
        if me.users == 0: bpy.data.meshes.remove(me)
    vivos = []; t = f / FPS; n = next(i for i in range(4) if t < CORTES[i + 1] - 1e-6)
    visible(humo + grumo + [tapon], n == 1); visible([brasa], n >= 2); visible(chispas + [halo], n >= 2); visible(chispas, n == 3); pon_luz(n)
    (plano1, plano2, plano3, plano4)[n](t - CORTES[n])

if __name__ == '__main__':
    ajustes(sc, A['escala'], A['muestras'], False, vista='Khronos PBR Neutral', aspecto='None')
    sc.eevee.use_fast_gi = False
    renderiza(sc, actualiza, lista(A['solo']) if A['solo'] else range(0, TOTAL, A['paso']), os.path.abspath(A['salida']))

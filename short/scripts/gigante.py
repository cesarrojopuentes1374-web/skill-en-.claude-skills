"""Los cinco planos del gigante. Reutiliza el pueblo de pueblo.py.
Uso: python3 blender.py gigante.py salida=fotogramas_g escala=1"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pueblo as P
from pueblo import *
from pueblo import _emite
from comun import *
CG = [0, 3.4, 8.4, 13.9, 20.4, 25.4]; TOTAL_G = 762      # dormido, despierta, hueco, susurro, final

# ---------- gigante: piezas rígidas de roca con nieve encima ----------
def _roca(N):
    g = N.n('NewGeometry'); o = N.n('TexCoord').outputs['Object']; nz = N.n('SeparateXYZ', None, Vector=g.outputs['Normal']).outputs[2]
    r = N.ruido(o, .9, 5.); v = N.ruido(o, 2.6, 4.); c = N.rampa(r, (.32, lin('#4A5C86')), (.52, lin('#6F83AD')), (.70, lin('#93A5C6')))
    c = N.mix(N.rango(v, .60, .66), c, lin('#3C4B70')); k = N.rango(N.m('ADD', nz, N.m('MULTIPLY', N.m('SUBTRACT', N.ruido(o, 1.3, 3.), .5), .6)), .66, .74)
    N.sale(N.mix(k, c, (.84, .82, .80)), .85, N.bump(N.m('ADD', r, N.m('MULTIPLY', v, .5)), .6, .12))
nuevo('roca', _roca); nuevo('ojo', _emite(lin('#FFC45A'), 1.1)); nuevo('negro', lambda N: N.sale(lin('#1B2136'), .8))
def piedras(m, L):
    for c, d, b in L: m.caja(c, d, 'roca', b)
def pieza(nombre, m): return obj('g_' + nombre, m)
G = {}
m = Malla(); piedras(m, [((0, 0, 1.45), (3.1, 2.1, 2.7), .5), ((0, -.35, .75), (2.7, 1.9, 1.5), .5), ((-1.45, .05, 2.55), (1.5, 1.7, 1.1), .38), ((1.45, .05, 2.5), (1.5, 1.7, 1.2), .38), ((0, .7, 2.2), (2.2, 1.4, 1.6), .45), ((.5, -.95, 1.9), (1.2, .4, .9), .16), ((-.7, -.93, 1.7), (1.0, .4, 1.1), .16)])
m.caja((-1.5, .1, 3.08), (1.35, 1.5, .34), 'nieve', .16); m.caja((1.5, .1, 3.08), (1.35, 1.5, .34), 'nieve', .16); G['torso'] = pieza('torso', m)
m = Malla(); piedras(m, [((0, 0, .95), (2.25, 1.9, 1.8), .36), ((0, -.98, .82), (.46, .42, .50), .13), ((0, -.18, .30), (1.9, 1.75, .7), .28), ((-1.14, .1, .9), (.3, .7, .7), .12), ((1.14, .1, .9), (.3, .7, .7), .12)])
for i, x in enumerate(np.linspace(-.78, .78, 7)):   # barba de nieve y carámbanos
    m.caja((x, -.92, .12 - .10 * (1 - abs(x))), (.31, .34, .42 + .30 * (1 - abs(x))), 'nieve', .12); m.torno([(0, -.42 - .25 * (1 - abs(x))), (.07, 0)], 6, 'hielo', True, (x, -.95, -.10 - .18 * (1 - abs(x))))
m.caja((0, .05, 1.90), (2.0, 1.7, .34), 'nieve', .16); m.caja((.2, .1, 2.08), (1.2, 1.1, .26), 'nieve', .12); G['cabeza'] = pieza('cabeza', m)
m = Malla(); m.caja((0, 0, 0), (.36, .12, .44), 'ojo', .05); m.caja((0, -.07, 0), (.17, .05, .25), 'negro', .02); m.caja((.05, -.10, .08), (.06, .03, .07), 'blanco', 0); OJO = m.datos(nombre='ojo'); G['ojo-1'] = obj('ojoi', OJO); G['ojo1'] = obj('ojod', OJO)
m = Malla(); m.caja((0, 0, 0), (.78, .34, .22), 'nieve', .09); CEJ = m.datos(nombre='ceja'); G['cej-1'] = obj('cejai', CEJ); G['cej1'] = obj('cejad', CEJ)
m = Malla(); m.caja((0, 0, 0), (.46, .06, .08), 'negro', .02); PAR = m.datos(nombre='parpado'); G['par-1'] = obj('pari', PAR); G['par1'] = obj('pard', PAR)
m = Malla(); m.caja((0, 0, 0), (.72, .08, .16), 'negro', .03); G['boca'] = pieza('boca', m)
m = Malla(); [m.caja((s * .42, 0, .07), (.16, .08, .16), 'negro', .03) for s in (-1, 1)]; G['risa'] = pieza('risa', m)
for s in (-1, 1):
    m = Malla(); piedras(m, [((0, 0, -.6), (1.05, 1.1, 1.6), .28), ((s * .2, 0, -.2), (.9, .95, .8), .25)]); G[f'bra{s}'] = pieza('brazo', m)
    m = Malla(); piedras(m, [((0, 0, -.55), (1.15, 1.15, 1.4), .3), ((0, -.02, -1.45), (1.15, .95, .7), .24), ((-s * .55, -.25, -1.40), (.36, .42, .6), .12)] + [((x, -.05, -1.92), (.30, .62, .5), .11) for x in (-.38, 0, .38)]); G[f'ant{s}'] = pieza('antebrazo', m)
    m = Malla(); piedras(m, [((0, 0, -.65), (1.25, 1.3, 1.7), .32)]); G[f'mus{s}'] = pieza('muslo', m)
    m = Malla(); piedras(m, [((0, 0, -.55), (1.15, 1.2, 1.3), .3), ((0, -.22, -1.25), (1.35, 1.75, .52), .18)]); G[f'pie{s}'] = pieza('pie', m)
PINITO = obj('pinito', PINO[2])
DEP = dict(cad=2.95, bi=(6, 10), bd=(6, 10), pi=(0, 0), pd=(0, 0), abre=10., cruza=0., sep=0., incl=0., cab=0., cabz=0., ojo=1., boca=0., risa=0., mira=(0., 0.), ceja=5.)
SENT = dict(DEP, cad=.95, pi=(112, 112), pd=(112, 112), sep=30., bi=(40, 30), bd=(40, 30), incl=10.)
def gigante(M, pose):
    p = dict(DEP); p.update(pose); H = M @ T(0, 0, p['cad']); To = H @ R('x', p['incl']); pon(G['torso'], To)
    C = To @ T(0, -.15, 2.95) @ R('x', p['cab']) @ R('z', p['cabz']); pon(G['cabeza'], C); pon(PINITO, C @ T(-.45, .25, 2.05) @ R('y', -8) @ S(.36))
    a = p['ojo']; mx, mz = p['mira']
    for s in (-1, 1):
        pon(G[f'cej{s}'], C @ T(s * .52, -.97, 1.47 + .05 * (p['ceja'] < 0)) @ R('y', -s * p['ceja']))
        G[f'ojo{s}'].hide_render = a < .12; G[f'par{s}'].hide_render = a >= .12
        pon(G[f'ojo{s}'], C @ T(s * .52 + mx, -.96, 1.10 + mz) @ S(1, 1, max(a, .05))); pon(G[f'par{s}'], C @ T(s * .52, -.965, 1.02))
        A = To @ T(s * 1.95, 0, 2.45) @ R('y', -s * p['abre']) @ R('z', -s * p['cruza']) @ R('x', -p['bi' if s < 0 else 'bd'][0]); pon(G[f'bra{s}'], A); pon(G[f'ant{s}'], A @ T(0, 0, -1.35) @ R('x', -p['bi' if s < 0 else 'bd'][1]))
        q = p['pi' if s < 0 else 'pd']; L = H @ T(s * .85, 0, 0) @ R('z', s * p['sep']) @ R('x', -q[0]); pon(G[f'mus{s}'], L); pon(G[f'pie{s}'], L @ T(0, 0, -1.45) @ R('x', q[1]))
    pon(G['boca'], C @ T(0, -1.075, .42) @ S(1, 1, .5 + 1.5 * p['boca'])); pon(G['risa'], C @ T(0, -1.075, .42)); G['risa'].hide_render = p['risa'] < .5
    return C
TODO_G = list(G.values()) + [PINITO]

# ---------- ladera donde duerme ----------
LX = 600.
def alt_l(x, y):
    x = x - LX; r = np.hypot(x / 1.25, y); z = 9 * suave(-34, 4, y) + 26 * suave(4, 60, y) * (.75 + .5 * fbm(x, y, 22, 4)) + (fbm(x, y, 9, 6) - .5) * 2.2 + (fbm(x, y, 2.4, 8) - .5) * .35
    return z + 3.4 * np.exp(-(r / 8.5) ** 4)      # nieve acumulada sobre las piernas
rejilla(eje_denso(LX - 22, LX + 22, .4, LX - 170, LX + 170, 1.12), eje_denso(-46, 14, .4, -80, 120, 1.12), alt_l, 'ladera', mat_suelo('nieve_ladera'))
za = lambda x, y: float(alt_l(np.array([x], float), np.array([y], float))[0])
rg = np.random.default_rng(31)
for i in range(90):
    x = LX + rg.uniform(-34, 34); y = rg.uniform(-26, 34)
    if abs(x - LX) < 10.5 and y > -20: x += 15 * np.sign(x - LX)
    obj('pino', PINO[i % 3], None, T(x, y, za(x, y) - .15) @ R('z', i * 50) @ S(rg.uniform(.7, 1.15)))
for i, (x, y, g) in enumerate(((-9.2, -27, 15), (-3.2, -29.5, -8), (3.6, -28, 10), (9.8, -26, -20), (-13, -20, 30), (13.5, -20, -25), (-6.2, -21.5, 5), (6.6, -21, -10), (.3, -23, 0))): obj('casa', CASAS[i % 3], MURO[i % 7], T(LX + x, y, za(LX + x, y) - .25) @ R('z', g) @ S(.8), TEJ[i % 5], ACE[i % 5])
for i in range(13):
    a = math.radians(20 + i * 11.5); r = 120 + rg.uniform(-10, 25); h = rg.uniform(34, 62); m = Malla(); m.torno([(h * 1.15, 0), (h * .78, h * .22), (h * .50, h * .48), (h * .22, h * .76), (0, h)], 9, 'monte', False, fase=i); obj('monte', m, None, T(LX + r * math.cos(a), r * math.sin(a), 6) @ S(1, .8, 1))
MONTON = [obj('monton', nube('nieve', 3 + i)) for i in range(5)]                    # nieve que lleva encima al dormir
TROZOS = [obj('trozo', GRU) for i in range(46)]
ZL = za(LX, 0) - 5.0; ML = T(LX, 0, ZL) @ S(2.3)
DUERME = dict(SENT, ceja=-4., incl=16., cab=20., cabz=-7., ojo=0., bi=(48, 62), bd=(48, 62), cruza=30.)
def ladera(k_abre, sacude, cae, t):
    """k_abre: ojos; sacude: temblor; cae: segundos desde que se suelta la nieve"""
    p = mezcla(DUERME, dict(DUERME, incl=3., cab=2., cabz=0., bi=(34, 40), bd=(34, 40)), s01(1.9, 3.6, cae + 1.0) if cae > -1 else 0); p['mira'] = (0., 0.); p['ojo'] = k_abre; p['ceja'] = -4 + 10 * k_abre
    r = .5 * math.sin(t * .9 * 2) * (cae <= 0); p['incl'] += r * 1.2
    M = ML @ T(.03 * sacude * math.sin(t * 47), 0, .02 * sacude * math.sin(t * 39)); C = gigante(M, p)
    for i, (x, y, z, e, l) in enumerate(((0, 0, 2.05, 1.15, .42), (-.7, -.15, 1.98, .7, .36), (.75, .1, 1.98, .75, .36))): 
        q = max(0., cae - .15 * i); pon(MONTON[i], C @ T(x + (x or .6) * q * 1.2, y - .8 * q, z - 3.2 * q * q) @ S(e, e * .85, l)); MONTON[i].hide_render = q > 1.6
    To = np.array(G['torso'].matrix_world)
    for i, s in enumerate((-1, 1)):
        q = max(0., cae - .1 - .2 * i); pon(MONTON[3 + i], To @ T(s * (1.5 + 1.1 * q), -.05 - .5 * q, 3.15 - 3. * q * q) @ S(1.0, .95, .45)); MONTON[3 + i].hide_render = q > 1.6
    for i, o in enumerate(TROZOS):
        q = cae - (i * .618 % 1) * 1.7; o.hide_render = not 0 < q < 1.7
        if q > 0:
            a = i * 2.4; x = LX + 6.5 * math.sin(a); pon(o, T(x + 1.6 * q * math.sin(a), -2.0 - 2.4 * q - 1.2 * (i % 3), ZL + 12.5 - 3 * abs(math.sin(a)) - 5.2 * q * q) @ R('x', q * 190 + i * 40) @ S(.16 + .10 * (i % 4)))
def g1(t):
    k = s01(-.4, 3.8, t); cam.data.lens = 47
    apunta(cam, (LX - 3 + 2.6 * k, -60 + 5 * k, 9.4 + .6 * k), (LX + .2, 0, ZL + 6.6 + .5 * k)); nieva(t + 40, (LX, -42, 11), (22, 26, 20)); ladera(0., 0., -9., t)
def g2(t):
    tem = s01(.1, .5, t) * (1 - s01(2.6, 3.4, t)); k = s01(.4, 4.8, t); cam.data.lens = 40
    sx, sz = .13 * tem * math.sin(t * 41), .11 * tem * math.sin(t * 53 + 1)
    apunta(cam, (LX - 2.2 + 2.2 * k + sx, -33 + 11.5 * k, ZL + 8.5 + sz), (LX + sx, 0, ZL + 9.0 + 1.6 * k + sz)); nieva(t + 60, (LX, -18, ZL + 9), (22, 24, 20))
    a = s01(2.75, 3.15, t) * (1 - .92 * (s01(3.55, 3.65, t) - s01(3.70, 3.82, t))); ladera(a, tem, t - .7, t)
    L_OJOS.location = (LX, -7.5, ZL + 11.5); L_OJOS.data.energy = 500 * a
L_OJOS = luz('POINT', (1., .66, .30), 0, shadow_soft_size=1., use_shadow=False)
L_CARA = luz('AREA', (.45, .58, 1.), 0, size=6.); L_CARA.location = (-6, -4, 9); L_CARA.rotation_euler = Vector((-6, -9, 5)).to_track_quat('Z', 'Y').to_euler()

# ---------- hoguera (igual que en plano4, ya encendida) ----------
def fuego(T4, p, fza=1.):
    g = fza; fl = 1 + .10 * math.sin(T4 * 13) + .06 * math.sin(T4 * 29 + 1); L_FUEGO.data.energy = 190 * g * fl; L_ALTA.data.energy = 620 * g * fl; L_FUEGO.location = (.05 * math.sin(T4 * 9), .05 * math.cos(T4 * 11), 1.45); m = Malla()
    for i in range(7):
        a = i * 2 * math.pi / 6; r = 0 if i == 6 else .26; al = (.62 + .20 * math.sin(T4 * 7 + i * 2.1) + (.62 if i == 6 else 0)) * g
        for mat, e in (('flama1', 1.), ('flama2', .72), ('flama3', .44)):
            x, y = r * math.cos(a), r * math.sin(a); d = (1 - e) * .16; lengua(m, x + p[0] / 9 * d, y + p[1] / 5 * d, al * .88 * e, (.19 if i < 6 else .24) * e + .001, T4, i * 1.3, mat)
    P.suelta('llamas', m.datos(nombre='llamas'), None, T(0, 0, .14)).visible_shadow = False
    for i, c in enumerate(chispas):
        u = (T4 * (.35 + .02 * (i % 7)) + i * .618) % 1; c.hide_render = False; pon(c, T(.25 * math.sin(i * 7) + .35 * u * math.sin(T4 * 2 + i), .25 * math.cos(i * 5) + .3 * u * math.cos(T4 * 1.7 + i), .6 + 2.6 * u) @ S(.022 * (1 - u) + .003))
    pon(halo, T(0, -.05, .75) @ R('x', -8) @ S(2.0 * g * fl))
def palas_suelo():
    for w in VEC:
        th = math.radians(hacia(-w['x'], -w['y'])); fr = np.array([math.sin(th), -math.cos(th), 0]); la = np.array([math.cos(th), math.sin(th), 0])
        c0 = np.array([w['x'], w['y'], .08]) + fr * .52 + la * .3; d = la * math.sin(math.radians(88)) + np.array([0, 0, 1]) * math.cos(math.radians(88)); P.suelta('pala', PALA, 'prop', orienta(c0, c0 - d))
CAL = lambda t, f: dict(bi=(68 + 5 * math.sin(t * 5 + f), 14), bd=(68 + 5 * math.sin(t * 5 + f + 1), 14), cruza=6, incl=9, cab=4, dz=0., pi=(0, 0), pd=(0, 0))
EG = 1.12; YS = 4.3        # tamaño del gigante en el pueblo y sitio donde se sienta
ESC = [(-3.5, 4.0), (3.5, 3.4), (3.65, 4.5), (-3.65, 5.3), (-3.9, 6.6), (3.9, 6.0)]     # escondites
def g3(t):
    """llega el gigante; todos se esconden; Nilo se aparta y le señala el sitio"""
    cam.data.lens = 27; golpe = sum(math.exp(-(t - q) * 6) * (t > q) for q in (.55, 1.35, 2.15)); sz = .07 * golpe * math.sin(t * 60)
    k = s01(1.8, 5.2, t); c = np.array([.2 - .5 * k, -7.6 + .5 * k, 1.7 + sz]); apunta(cam, c, (-.2, 3, 3.1 - .35 * k + sz)); nieva(t + 45, (0, -1, 5)); fuego(t + 24, c)
    y = 15.5 - 6.7 * s01(0, 2.2, t); f = t / .8 * math.pi; an = 24 * (1 - s01(1.9, 2.3, t)); a = math.sin(f) * an; j = s01(2.6, 4.2, t)
    pg = dict(pi=(a, max(0, -math.cos(f)) * an), pd=(-a, max(0, math.cos(f)) * an), bi=(-a * .8 + 6, 16), bd=(a * .8 + 6, 16), incl=5 + 9 * j, cab=6 + 16 * j, cabz=-7 * j, ceja=5 - 8 * j, mira=(0., -.05 * j)); pg['ojo'] = 1 - .95 * (s01(3.0, 3.08, t) - s01(3.14, 3.24, t))
    gigante(T(0, y, 0) @ S(EG), pg)
    for i, w in enumerate(VEC):
        d0 = .25 + (i * .37 % 1) * .4; ini = np.array([w['x'], w['y']])
        fin = np.array(ESC[i]) if i < len(ESC) else np.array([w['x'] * 1.2 + 4 * np.sign(w['x'] or 1), -11.]); L = np.linalg.norm(fin - ini); u = np.clip((t - d0) / (L / 5.4), 0, 1); q = ini + (fin - ini) * u; corre = float(0 < u < 1); g0 = hacia(-w['x'], -w['y']); gr = hacia(*(fin - ini)); gf = hacia(-fin[0] * .8, 6 - fin[1])
        if u >= 1 and i >= len(ESC): continue
        lleg = s01(d0 + L / 5.4, d0 + L / 5.4 + .35, t); tb = .012 * math.sin(t * 50 + i) * lleg
        susto = dict(CAL(t, w['f']), incl=-6, cab=-14, bi=(70, 90), bd=(70, 90)); po = mezcla(susto, dict(paso(w['f'] + t * 12, 40), incl=14), s01(d0 - .1, d0 + .1, t)); po = mezcla(po, dict(pi=(88, 128), pd=(70, 128), bi=(60, 105), bd=(60, 105), cruza=20, incl=20, cab=-22, dz=0.), lleg)
        ang = g0 + ((gr - g0 + 180) % 360 - 180) * s01(d0 - .1, d0 + .15, t); ang += ((gf - ang + 180) % 360 - 180) * lleg; actor(w['v'], (q[0] + tb, q[1], 0), ang, po, 'vecino')
    u = s01(.3, 1.7, t); q = np.array([1.05, 1.25]) * (1 - u) + np.array([2.5, -.9]) * u; actor(3, (*q, 0), hacia(*(np.array([0, 6]) - q)) if t > 1.2 else hacia(1.45, -2.15), dict(paso(t * 9, 20 * (0 < u < 1)), cab=-10 * u), 'abuela', .92, **ABU)
    m1 = s01(2.5, 3.5, t); q = np.array([-.78, .5]) * (1 - m1) + np.array([-1.85, .15]) * m1; inv = s01(3.5, 4.0, t); gi = hacia(.78, -.62) + ((hacia(.9, 6) - hacia(.78, -.62) + 180) % 360 - 180) * s01(.6, 1.1, t)
    pn = dict(paso(t * 9, 18 * (0 < m1 < 1)), cab=-24 * s01(.6, 1.1, t) + 8 * inv); pn = mezcla(pn, dict(bi=(10, 10), bd=(72 + 7 * math.sin(t * 7), 12), cab=-15, dz=0., pi=(0, 0), pd=(0, 0)), inv); pn['risa'] = float(t > 3.5); actor(1, (*q, 0), gi, pn, 'nilo', .78, **NILO)
    palas_suelo()
def sentado(t, extra=None):
    r = math.sin(t * 1.5); p = dict(SENT, incl=15 + .7 * r, cab=14., bi=(52 + 2 * r, 30), bd=(52 - 2 * r, 30), abre=4., cruza=14.); p.update(extra or {}); return p
def g4(t):
    """mira la llama y susurra"""
    k = s01(-.3, 6.6, t); cam.data.lens = 36; c = np.array([-1.2 + .4 * k, -6.9 + 1.1 * k, 1.5 + .2 * k]); apunta(cam, c, (-.05, 2.4, 2.75 + .2 * k)); nieva(t + 70, (0, -1, 5)); fuego(t + 31, c)
    habla = s01(2.3, 2.5, t) * (1 - s01(5.6, 5.8, t)); b = habla * (.5 + .5 * math.sin(t * 15) * math.sin(t * 6.3 + 1)); oj = 1 - .95 * sum(s01(q, q + .08, t) - s01(q + .13, q + .23, t) for q in (1.4, 4.1)); oj *= 1 - .28 * s01(5.7, 6.1, t)
    gigante(T(0, YS, 0) @ S(EG), sentado(t, dict(cab=8 + 12 * s01(.2, 1.1, t) - 4 * s01(5.6, 6.2, t), cabz=9 * s01(2.0, 2.7, t) * -1, ojo=oj, mira=(-.05 * s01(2.0, 2.6, t), -.07), boca=b, ceja=3 - 13 * s01(1.6, 2.6, t), risa=float(t > 5.8))))
    pn = dict(CAL(t, 0.), incl=4, cab=-16); pn['risa'] = 1.; actor(1, (-1.75, .5, 0), hacia(1.75, 2.0), pn, 'nilo', .78, **NILO); palas_suelo()
def g5(t):
    """todos juntos; la cámara se aleja"""
    k = s01(-.3, 5.2, t); cam.data.lens = 34; c = np.array([.6 - .6 * k, -8.0 - 6.5 * k, 2.6 + 4.2 * k]); apunta(cam, c, (0, 3.2, 2.5 + .3 * k)); nieva(t + 90, (0, -3, 6), (18, 28, 16)); fuego(t + 40, c)
    gigante(T(0, YS, 0) @ S(EG), sentado(t, dict(ceja=-9., cab=12., cabz=10 * math.sin(t * .9), risa=1., ojo=.62 * (1 - .9 * (s01(2.2, 2.3, t) - s01(2.35, 2.45, t))), mira=(0., -.05))))
    for i, w in enumerate(VEC):
        a = [200, 222, 246, 158, 340, 318, 294, 22, 180, 0, 212, 328, 170, 10][i % 14]; r = 2.45 + .55 * (i % 3); x, y = r * 1.25 * math.cos(math.radians(a)), r * math.sin(math.radians(a)) + .4
        if abs(x) < 1.6 and y < 0: x = 1.9 * (1 if x >= 0 else -1)
        lle = s01(-.4, .9, t - (i % 4) * .12); x *= 1 + .5 * (1 - lle); actor(w['v'], (x, y, 0), hacia(-x, .3 - y), dict(mezcla(paso(t * 10, 24 * (lle < 1)), CAL(t, w['f']), lle), risa=1.), 'vecino')
    actor(3, (1.75, .62, 0), hacia(-.3, 2.4), dict(CAL(t, 2.), cab=-20, bd=(95, 5), risa=1.), 'abuela', .92, **ABU)
    actor(1, (-1.75, .75, 0), hacia(1.75, -.6), dict(CAL(t, 0.), risa=1., cabz=0), 'nilo', .78, **NILO)
    for i, h in enumerate(humo):
        n = (t + 5) * .30 + (i // 2) / 8; u = n % 1; cx, cy, cz = ((-8.1, 5.9, 6.0), (8.2, 9.5, 5.7))[i % 2]; pon(h, T(cx + .9 * u * u, cy, cz + 3.4 * u) @ S(.22 + .45 * u))
LG = [dict(LUZ[0], sol=((-.62, -.50, .55), (1., .90, .80), 2.8)), dict(LUZ[3], amb=(.24, .36, .85), fa=.70, sol=((-.55, -.70, .55), (.55, .67, 1.), 1.25)), LUZ[3], LUZ[3], LUZ[3]]
def actualiza_g(f):
    for o in P.vivos:
        me = o.data; bpy.data.objects.remove(o)
        if me.users == 0: bpy.data.meshes.remove(me)
    P.vivos = []; t = f / FPS; n = next(i for i in range(5) if t < CG[i + 1] - 1e-6); lad = n < 2
    LUZ[0] = LG[n]; P._luz[0] = None; pon_luz(0)
    visible(grumo + [tapon, brasa], False); visible(humo, n == 4); visible(MONTON + TROZOS, lad); visible(chispas + [halo, L_FUEGO, L_ALTA], not lad); visible([L_OJOS], n == 1); visible([L_CARA], n in (2, 3, 4)); L_CARA.data.energy = 700 if n == 2 else 260
    (g1, g2, g3, g4, g5)[n](t - CG[n])
if __name__ == '__main__':
    ajustes(sc, A['escala'], A['muestras'], False, vista='Khronos PBR Neutral', aspecto='None'); sc.eevee.use_fast_gi = False
    renderiza(sc, actualiza_g, lista(A['solo']) if A['solo'] else range(0, TOTAL_G, A['paso']), os.path.abspath(A['salida']))

"""El pueblo nevado: planos, cámaras y acción. Uso: python3 blender.py pueblo.py salida=../bloqueo escala=0.25 paso=2"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *
from personajes import personaje
A = args(dict(salida="bloqueo", escala=.25, paso=2, solo=""))
CORTES = [0, 4.2, 7.95, 12.1, 22.2]; TOTAL = 666
LLAMA = 13.9                      # "llama"
rnd = np.random.default_rng(7)
sc = escena([(0, (.62, .70, .80)), (1, (.3, .4, .6))], (.6, .65, .8), .8, (-.5, -.7, .6), (1, .95, .9), 3)
GRIS = dict(suelo=.80, casa=.52, tejado=.72, mont=.66, vecino=.36, guardia=.16, nilo=.95, abuela=.60, prop=.28, nieve=1.)
def obj(nombre, m, gris, M=None):
    o = objeto(nombre, m.datos(nombre=nombre) if isinstance(m, Malla) else m, M=M)
    c = gris if isinstance(gris, tuple) else (GRIS[gris],) * 3; o.color = (*c, 1); return o
def visible(objs, si):
    for o in objs: o.hide_render = not si

# ---------- escenario ----------
def casa(w, d, h, t):
    c = Malla(); c.caja((0, 0, h / 2), (w, d, h), 'muro', .06)
    c.caja((0, -d / 2 - .05, .95), (.95, .15, 1.9), 'madera', .03)
    for s in (-1, 1): c.caja((s * w * .32, -d / 2 - .04, h * .55), (.7, .12, .8), 'madera', .03)
    r = Malla(); a = d / 2 + .5; g = .45    # cumbrera plana de 0,9 m a lo largo de X
    with r.push(R('z', 90)): r.prisma([(-a, h - .15), (a, h - .15), (a, h + .15), (g, h + t), (-g, h + t), (-a, h + .15)], -w / 2 - .4, w / 2 + .4, 'nieve')
    return c.datos(nombre='casa'), r.datos(nombre='tejado')
def pon_casa(k, x, y, giro, chim=True):
    M = T(x, y) @ R('z', giro); me = CASAS[k]; obj('casa', me[0], 'casa', M); obj('tejado', me[1], 'tejado', M)
    if chim: ch = Malla(); ch.caja((0, 0, 0), (.7, .7, 1.6), 'piedra', .04); obj('chim', ch, 'casa', M @ T(1.1, .5, me[2] + .4))
CASAS = []
for w, d, h, t in ((5, 4.6, 3.2, 2.1), (4.4, 4.6, 4.2, 2.4), (5.4, 5, 2.8, 2.3)): CASAS.append((*casa(w, d, h, t), h + t))
for i, y in enumerate((-15, -8.5, -2, 4.5, 11, 17.5)):
    for s in (-1, 1):
        pon_casa((i + (s > 0)) % 3, s * (7.6 + rnd.uniform(-.2, .5)), y + rnd.uniform(-.4, .4), s * 90)
        pon_casa((i + 1) % 3, s * (15 + rnd.uniform(-1, 1)), y + 2, s * 90 + rnd.uniform(-15, 15))
for i in range(9): pon_casa(i % 3, -24 + i * 6 + rnd.uniform(-1, 1), 35 + rnd.uniform(-2, 3), rnd.uniform(-20, 20))
# casa de los guardias, al fondo de la calle
GY, GZ = 25.0, 6.6
g = casa(6.4, 5, 4.2, 2.4); obj('casa', g[0], 'casa', T(0, GY)); obj('tejado', g[1], 'tejado', T(0, GY))
c = Malla(); c.caja((0, 0, .55), (.85, .8, 1.5), 'piedra', .04); c.caja((0, 0, 1.3), (1.05, .98, .18), 'piedra', .04); obj('chimenea', c, 'casa', T(0, GY, GZ))
s = Malla(); s.caja((0, 0, -.5), (400, 400, 1), 'nieve'); obj('suelo', s, 'suelo')
for i in range(26):
    a = math.radians(-20 + i * 9); r = 95 + rnd.uniform(-10, 25); h = rnd.uniform(18, 42); m = Malla()
    m.torno([(h * 1.0, 0), (h * .55, h * .42), (h * .2, h * .8), (0, h)], 7, 'nieve', False, fase=rnd.uniform(0, 6)); obj('monte', m, 'mont', T(r * math.cos(a), r * math.sin(a) + 10, -1))
# interior de Nilo, lejos del pueblo
IX = 300.
m = Malla()
m.caja((0, 0, -.1), (6, 7, .2), 'madera'); m.caja((0, 2.6, 1.6), (6, .2, 3.4), 'muro'); m.caja((-2.3, 0, 1.6), (.2, 6, 3.4), 'muro'); m.caja((2.3, 0, 1.6), (.2, 6, 3.4), 'muro'); m.caja((0, 0, 3.3), (6, 6, .2), 'madera')
obj('cuarto', m, 'casa', T(IX))
m = Malla(); m.caja((-1.0, 2.46, 1.9), (1.0, .1, 1.1), 'cristal', .03); obj('ventana', m, 'nieve', T(IX))
m = Malla(); m.caja((.95, 1.75, .42), (.95, .8, .12), 'madera', .03); m.caja((.95, 2.12, .95), (.95, .12, 1.3), 'madera', .03)
for sx in (-1, 1): m.caja((.95 + sx * .45, 1.75, .3), (.1, .8, .6), 'madera', .03)
m.caja((-1.5, 1.6, .4), (.9, .9, .8), 'madera', .04); obj('muebles', m, 'prop', T(IX))
# leña de la hoguera
m = Malla()
for i in range(7):
    a = i * 2 * math.pi / 7; m.barra((.56 * math.cos(a), .56 * math.sin(a), .06), (.08 * math.cos(a), .08 * math.sin(a), .38), .14, 'madera', .02)
obj('lenos', m, 'prop')

# ---------- piezas que se mueven ----------
def pala():
    m = Malla(); m.caja((0, 0, 0), (.07, .07, 1.3), 'madera', .015); m.caja((0, 0, -.8), (.36, .07, .42), 'metal', .03); m.caja((0, 0, .66), (.24, .08, .08), 'madera', .02); return m.datos(nombre='pala')
PALA = pala(); PALA.use_fake_user = True
def bola(n=8): m = Malla(); m.torno([(0, -1), (.6, -.8), (.95, -.3), (.95, .3), (.6, .8), (0, 1)], n, 'nieve'); return m.datos(nombre='bola')
BOLA = bola()
humo = [obj(f'humo{i}', BOLA, (.45, .45, .47)) for i in range(16)]
grumo = [obj(f'grumo{i}', BOLA, 'nieve') for i in range(12)]
tapon = obj('tapon', BOLA, 'nieve')
m = Malla(); m.torno([(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1)], 8, 'fuego'); brasa = obj('brasa', m, (1., .32, .02))
fuego = []
for i in range(5):
    m = Malla(); m.torno([(0, 0), (.30, .12), (.34, .35), (.16, .8), (0, 1.25)], 7, 'fuego', False); fuego.append(obj(f'fuego{i}', m, (1., .42 + .08 * i, .05)))
copo = coleccion('copo', BOLA); copo.objects[0].color = (1, 1, 1, 1)
NC = 1100; nevada = Multitud('nevada', copo, NC); nevada.o.color = (1, 1, 1, 1)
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
def actor(v, p, giro, pose, gris, esc=1., **k):
    m = Malla(); C = personaje(m, v, pose=dict(pose, giro=giro), esc=esc, det=True, **k); me = m.datos(nombre='actor'); pinta(me, C)
    o = obj('actor', me, gris, T(*p)); vivos.append(o); return o
def suelta(nombre, me, gris, M): o = obj(nombre, me, gris, M); vivos.append(o); return o
def hacia(dx, dy): return math.degrees(math.atan2(dx, -dy))   # giro para mirar hacia (dx, dy)
def paso(f, amp): a = math.sin(f) * amp; return dict(pi=(a, max(0, -math.cos(f)) * amp * .9), pd=(-a, max(0, math.cos(f)) * amp * .9), bi=(-a, 18), bd=(a, 18), dz=abs(math.cos(f)) * amp * .0012)
def mezcla(p, q, k): return {c: tuple(np.array(p.get(c, (0, 0))) * (1 - k) + np.array(q.get(c, (0, 0))) * k) if isinstance(q.get(c, p.get(c)), tuple) else p.get(c, 0) * (1 - k) + q.get(c, 0) * k for c in set(p) | set(q)}
def s01(a, b, t): return float(suave(a, b, t))
def apunta(cam, p, q):
    d = np.asarray(q, float) - np.asarray(p, float); mira(cam, p, math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), math.degrees(math.atan2(-d[0], d[1])))
cam = camara(35)

# ---------- planos ----------
V1 = [(rnd.uniform(-3.4, 3.4), -7 + i * 1.7, rnd.choice([-1, 1]), rnd.uniform(.7, 1.1), rnd.uniform(0, 6)) for i in range(13)]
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
        dirx = -sx * math.sin(math.radians(65)); L = math.radians(a + 20)
        q = np.array([sx * 1.55 + dirx * .62, GY - .35, GZ + 1.15 + .25 * math.sin(L) - inc * .012]); punta = q + np.array([dirx * .7, 0, -.75 + 1.1 * s01(.4, .6, u) * (1 - s01(.75, 1, u))])
        suelta('pala', PALA, 'prop', orienta(punta, q) @ T(0, 0, .75))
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
ABU = dict(gorro='pelo', pelo='#C9CBD3', ropa='#7B45C4', pantalon='#3B2A55', bufanda='#59B044', falda=True, mochila=False)
def plano3(t):
    k = s01(-.2, 4.3, t); cam.data.lens = 40
    apunta(cam, (IX - .5 + .3 * k, -3.9 + 1.0 * k, 1.55), (IX + .12, .4, 1.0 - .02 * k)); nieva(0, (0, -200, 0))
    ab = s01(.7, 1.5, t); p = manos(t, .15); p['cruza'] = 58 - 14 * ab; p['cab'] = 14 - 9 * s01(2.1, 2.7, t); p['cabz'] = 30 * s01(2.1, 2.7, t) - 30 * s01(3.4, 3.9, t)
    actor(1, (IX - .3, -.3 + .01 * math.sin(t * 3), 0), 0, p, 'nilo', .78, **NILO)
    tb = .014 * math.sin(t * 55); actor(3, (IX + .95 + tb, 1.62, 0), -12, dict(bi=(42, 70), bd=(46, 72), cruza=52, incl=14, cab=12 + 2 * math.sin(t * 40), pi=(80, 80), pd=(80, 80), dz=.30), 'abuela', .92, **ABU)
    brasa.hide_render = ab < .1; pon(brasa, T(IX - .3, -.72, .90) @ S(.075 * ab * (1 + .12 * math.sin(t * 9))))
VEC = []
for i in range(15):
    a = math.radians(-28 + i * 236 / 14); r = 2.75 + (i % 2) * .95; x, y = r * math.cos(a), r * math.sin(a) + .2
    norte = y > .4; lle = 4.4 + rnd.uniform(0, 1.3) + (0 if norte else .25); x0 = np.clip(x * .8 + rnd.uniform(-.5, .5), -3.6, 3.6)
    VEC.append(dict(x=x, y=y, x0=x0, y0=y + (16 if norte else -15), lle=lle, v=i, f=rnd.uniform(0, 6)))
def plano4(t):
    T4 = t + CORTES[3]; cam.data.lens = 38
    p = spline([0, 1.9, 4.6, 7.2, 10.1], [(.55, -3.3, 1.25), (.45, -3.7, 1.35), (.2, -9.4, 3.9), (-.3, -9.0, 3.6), (-.5, -6.7, 2.7)], t)
    q = spline([0, 1.9, 4.6, 7.2, 10.1], [(-.3, .4, .62), (-.25, .4, .68), (0, 1.0, .55), (0, .8, .5), (0, .6, .55)], t); apunta(cam, p, q); nieva(t + 20, (0, -1, 5))
    ll = T4 - LLAMA; sopla = s01(.35, .7, t) * (1 - s01(1.8, 2.2, t)); g = s01(0, .5, ll) * (1 + .35 * math.exp(-max(ll, 0) * 3) * (ll > 0))
    P = mezcla(dict(manos(t, sopla), incl=34, dz=0., pi=(62, 105), pd=(20, 95)), dict(bi=(62, 22), bd=(62, 22), cruza=10, incl=6, cab=0, dz=0., pi=(0, 0), pd=(0, 0)), s01(2.2, 2.9, t)); P['cabz'] = 32 * math.sin((t - 2.9) * 1.7) * s01(2.9, 3.2, t) * (1 - s01(5.4, 6, t))
    actor(1, (-.78, .5, 0), hacia(.78, -.62), P, 'nilo', .78, **NILO)
    brasa.hide_render = ll > .1; pon(brasa, T(-.12, .02, .45) @ S(.08 * (1 + .5 * sopla)))
    for i, o in enumerate(fuego):
        o.hide_render = ll <= 0; a = i * 2 * math.pi / 4; r = 0 if i == 4 else .2; fl = 1 + .16 * math.sin(T4 * 11 + i * 2.1) + .08 * math.sin(T4 * 23 + i)
        pon(o, T(r * math.cos(a), r * math.sin(a), .28) @ R('y', 7 * math.sin(T4 * 7 + i)) @ S(.85 * g + .001, .85 * g + .001, (.8 if i < 4 else 1.1) * g * fl + .001))
    ka = s01(3.6, 6.8, t)
    if ka > 0: actor(3, (1.05, 1.25 + 14 * (1 - ka), 0), hacia(-1.05, -1.25) * ka, mezcla(paso(t * 7, 22 * (0 < ka < 1)), dict(bi=(64, 18), bd=(64, 18), cruza=8, incl=8), s01(6.6, 7.2, t)), 'abuela', .92, **ABU)
    for w in VEC:
        fin = w['lle']; k = np.clip((t - fin + 2.5) / 2.5, 0, 1); k = 1 - (1 - k) ** 1.35; corre = 1 - s01(fin - .35, fin + .05, t); x = w['x0'] + (w['x'] - w['x0']) * float(suave(.35, 1, k)); y = w['y0'] + (w['y'] - w['y0']) * k
        if k <= 0: continue
        gf = hacia(-w['x'], -w['y']); gc = 0 if w['y0'] > w['y'] else 180; d = (gf - gc + 180) % 360 - 180; giro = gc + d * s01(fin - .7, fin, t)
        su = 6.2 + (w['v'] % 5) * .13; ca = s01(su + .35, su + 1.1, t); arr = dict(paso(w['f'] + t * 11, 38 * corre), incl=12 * corre)
        alza = dict(bi=(75, 50), bd=(75, 50), cruza=18, incl=2); arr = mezcla(arr, alza, .85 * (1 - s01(su, su + .3, t)))
        if corre > 0: arr['pi'], arr['pd'] = paso(w['f'] + t * 11, 38 * corre)['pi'], paso(w['f'] + t * 11, 38 * corre)['pd']
        cal = dict(bi=(68 + 5 * math.sin(t * 5 + w['f']), 14), bd=(68 + 5 * math.sin(t * 5 + w['f'] + 1), 14), cruza=6, incl=9, cab=4); arr = mezcla(arr, cal, ca)
        actor(w['v'], (x, y, 0), giro, arr, 'vecino')
        th = math.radians(giro); fr = np.array([math.sin(th), -math.cos(th), 0]); la = np.array([math.cos(th), math.sin(th), 0]); cae = s01(su, su + .45, t) ** 2
        base = np.array([x, y, 0]) + fr * (.62 - .1 * cae) + la * .3 * cae; ang = 60 * (1 - cae) + 88 * cae
        dirp = la * math.sin(math.radians(ang)) + np.array([0, 0, 1]) * math.cos(math.radians(ang)); c0 = base + np.array([0, 0, 1.42 * (1 - cae) + .08])
        suelta('pala', PALA, 'prop', orienta(c0, c0 - dirp))
def actualiza(f):
    global vivos
    for o in vivos:
        me = o.data; bpy.data.objects.remove(o)
        if me.users == 0: bpy.data.meshes.remove(me)
    vivos = []; t = f / FPS; n = next(i for i in range(4) if t < CORTES[i + 1] - 1e-6)
    visible(humo + grumo + [tapon], n == 1); visible([brasa], n >= 2); visible(fuego, n == 3)
    (plano1, plano2, plano3, plano4)[n](t - CORTES[n])

if __name__ == '__main__':
    ajustes(sc, A['escala'], 8, False, vista='Standard', aspecto='None')
    sc.render.engine = 'BLENDER_WORKBENCH'; h = sc.display.shading; h.light = 'STUDIO'; h.color_type = 'OBJECT'; h.show_shadows = False; h.show_cavity = True
    sc.display.light_direction = (-.5, .6, .62); sc.display.render_aa = '5'; sc.world.color = (.42, .50, .60)
    renderiza(sc, actualiza, lista(A['solo']) if A['solo'] else range(0, TOTAL, A['paso']), os.path.abspath(A['salida']))

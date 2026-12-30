"""Base común: constructor de mallas con normales exactas, ruido, materiales, luz, cámara y bucle de render."""
import bpy, numpy as np, math, os, sys, time
from mathutils import Matrix, Vector, Euler
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30

# ---------- matrices ----------
def T(x=0, y=0, z=0): m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x=1, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z; return np.diag([x, y, z, 1.0])
def R(eje, g):
    a = math.radians(g); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[eje]
    m[i, i] = c; m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m

# ---------- constructor ----------
MATS = ['muro', 'piedra', 'madera', 'cristal', 'tejado', 'nieve', 'acento', 'hielo', 'metal', 'oscuro',
        'piel', 'ropa1', 'ropa2', 'pelo', 'blanco', 'rojo', 'fuego', 'cuerda', 'lana', 'pared_clara', 'hielo_t']
MI = {n: i for i, n in enumerate(MATS)}

class Malla:
    def __init__(s):
        s.v = []; s.n = []; s.q = []; s.t = []; s.qm = []; s.tm = []; s.k = 0; s.M = [np.eye(4)]
    def push(s, *ms):
        m = s.M[-1]
        for a in ms: m = m @ a
        s.M.append(m); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.M.pop()
    def add(s, v, n, quads=(), tris=(), mat='muro'):
        M = s.M[-1]; v = np.asarray(v, float); n = np.asarray(n, float)
        A = M[:3, :3]; s.v.append(v @ A.T + M[:3, 3])
        N = n @ np.linalg.inv(A); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        s.n.append(N); mi = MI[mat] if isinstance(mat, str) else mat; flip = np.linalg.det(A) < 0
        if len(quads):
            q = np.asarray(quads, int) + s.k; q = q[:, ::-1] if flip else q; s.q.append(q); s.qm.append(np.full(len(q), mi))
        if len(tris):
            t = np.asarray(tris, int) + s.k; t = t[:, ::-1] if flip else t; s.t.append(t); s.tm.append(np.full(len(t), mi))
        s.k += len(v)
    def caja(s, c, d, mat='muro', b=0.0, punta=(1, 1)):
        """caja centrada en c, de tamaño d, bisel b (normales exactas) y escala superior 'punta'"""
        h = np.asarray(d, float) / 2; c = np.asarray(c, float); b = min(b, h.min() * .95)
        if b <= 0:
            V, N, Q = _CUBO; v = V * h
        else:
            V, N, D, Q, Tr = _BIS; v = V * h - D * b
        if punta != (1, 1):
            f = (v[:, 2:3] + h[2]) / (2 * h[2]); v = v.copy(); v[:, :2] *= 1 + f * (np.array(punta) - 1)
        s.add(v + c, N, Q, () if b <= 0 else Tr, mat)
    def torno(s, perfil, n=12, mat='tejado', liso=True, c=(0, 0, 0), fase=0.0, arco=360):
        """superficie de revolución: perfil [(r,z)...] de abajo a arriba"""
        P = np.asarray(perfil, float); cerr = arco == 360; a = np.radians(arco) * np.arange(n + 1) / n + fase
        ca, sa = np.cos(a), np.sin(a); v = []; no = []; q = []
        d = np.diff(P, axis=0); ns = np.stack([d[:, 1], -d[:, 0]], 1); ns /= np.linalg.norm(ns, axis=1, keepdims=True) + 1e-9
        k = 0
        for i in range(len(P) - 1):
            n0 = n1 = ns[i]
            if liso:
                if i > 0 and ns[i] @ ns[i - 1] > .6: n0 = ns[i] + ns[i - 1]
                if i < len(P) - 2 and ns[i] @ ns[i + 1] > .6: n1 = ns[i] + ns[i + 1]
            for j in range(n):
                am = (a[j] + a[j + 1]) / 2
                for (r, z), nn, jj in ((P[i], n0, j), (P[i], n0, j + 1), (P[i + 1], n1, j + 1), (P[i + 1], n1, j)):
                    v.append((r * ca[jj], r * sa[jj], z)); aa = a[jj] if liso else am
                    no.append((nn[0] * math.cos(aa), nn[0] * math.sin(aa), nn[1]))
                q.append((k, k + 1, k + 2, k + 3)); k += 4
        s.add(np.array(v) + np.asarray(c, float), no, q, (), mat)
    def cil(s, c, r, h, mat='piedra', n=10, r2=None, liso=True):
        r2 = r if r2 is None else r2; s.torno([(0, 0), (r, 0), (r2, h), (0, h)], n, mat, liso, c)
    def prisma(s, poli, y0, y1, mat='muro'):
        """polígono convexo o estrellado desde su centro en plano XZ (antihorario visto desde -Y), extruido en Y"""
        P = np.asarray(poli, float); n = len(P); c = P.mean(0)
        for y, ny in ((y0, -1), (y1, 1)):
            v = [(c[0], y, c[1])] + [(p[0], y, p[1]) for p in P]
            t = [(0, 1 + i, 1 + (i + 1) % n) if ny < 0 else (0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
            s.add(v, [(0, ny, 0)] * (n + 1), (), t, mat)
        v = []; N = []; q = []
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]; e = b - a; nn = (e[1], 0, -e[0])
            if e @ e < 1e-12: continue
            k = len(v); v += [(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])]; N += [nn] * 4; q.append((k, k + 1, k + 2, k + 3))
        s.add(v, N, q, (), mat)
    def anillo(s, r0, r1, a0, a1, y0, y1, mat='rojo', n=24, c=(0, 0)):
        """sector de corona en plano XZ, extruido en Y"""
        A = np.radians(np.linspace(a0, a1, n + 1)); v = []; N = []; q = []
        def f(p, nn): k = len(v); v.extend(p); N.extend(nn); q.append((k, k + 1, k + 2, k + 3))
        P = lambda r, a, y: (c[0] + r * math.cos(a), y, c[1] + r * math.sin(a))
        for a, b in zip(A[:-1], A[1:]):
            f([P(r0, a, y0), P(r1, a, y0), P(r1, b, y0), P(r0, b, y0)], [(0, -1, 0)] * 4)
            f([P(r0, b, y1), P(r1, b, y1), P(r1, a, y1), P(r0, a, y1)], [(0, 1, 0)] * 4)
            na, nb = (math.cos(a), 0, math.sin(a)), (math.cos(b), 0, math.sin(b))
            f([P(r1, a, y0), P(r1, a, y1), P(r1, b, y1), P(r1, b, y0)], [na, na, nb, nb])
            ia, ib = tuple(-x for x in na), tuple(-x for x in nb)
            f([P(r0, b, y0), P(r0, b, y1), P(r0, a, y1), P(r0, a, y0)], [ib, ib, ia, ia])
        if abs(a1 - a0) < 359:
            for a, sg in ((A[0], -1), (A[-1], 1)):
                nn = (-math.sin(a) * sg, 0, math.cos(a) * sg); p = [P(r0, a, y0), P(r0, a, y1), P(r1, a, y1), P(r1, a, y0)]
                f(p if sg < 0 else p[::-1], [nn] * 4)
        s.add(v, N, q, (), mat)
    def barra(s, p, q, g=.1, mat='madera', b=0.0):
        """viga cuadrada de p a q"""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; L = np.linalg.norm(d)
        if L < 1e-6: return
        with s.push(orienta(p, q)): s.caja((0, 0, L / 2), (g, g, L), mat, b)
    def une(s, o, M=None):
        """copia otra Malla transformada"""
        A = s.M[-1] @ (np.eye(4) if M is None else M)
        for v in o.v: s.v.append(v @ A[:3, :3].T + A[:3, 3])
        I = np.linalg.inv(A[:3, :3])
        for n in o.n: n = n @ I; s.n.append(n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9))
        s.q += [q + s.k for q in o.q]; s.t += [t + s.k for t in o.t]; s.qm += o.qm; s.tm += o.tm; s.k += o.k
    def datos(s, me=None, nombre='malla', mats=None):
        me = me or bpy.data.meshes.new(nombre); me.clear_geometry()
        v = np.concatenate(s.v); n = np.concatenate(s.n)
        q = np.concatenate(s.q) if s.q else np.zeros((0, 4), int); t = np.concatenate(s.t) if s.t else np.zeros((0, 3), int)
        m = np.concatenate(s.qm + s.tm); usados = np.unique(m)
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f').ravel())
        L = np.concatenate([q.ravel(), t.ravel()]); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L.astype('i'))
        np_ = len(q) + len(t); me.polygons.add(np_)
        me.polygons.foreach_set('loop_start', np.concatenate([np.arange(len(q)) * 4, len(q) * 4 + np.arange(len(t)) * 3]).astype('i'))
        if len(me.materials) == 0:
            for u in usados: me.materials.append(mats[MATS[u]] if mats else material(MATS[u]))
            me['usados'] = [int(u) for u in usados]
        else: usados = np.array(me['usados'])
        me.polygons.foreach_set('material_index', np.searchsorted(usados, m).astype('i'))
        me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(n.astype('f'))
        return me

def orienta(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float); z = q - p; z = z / (np.linalg.norm(z) + 1e-9)
    a = np.array([0, 0, 1.0]) if abs(z[2]) < .95 else np.array([1.0, 0, 0]); x = np.cross(a, z); x /= np.linalg.norm(x)
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = np.cross(z, x); m[:3, 2] = z; m[:3, 3] = p; return m

def _prep():
    V = []; N = []; Q = []
    for ax in range(3):
        for sg in (-1, 1):
            u, w = (ax + 1) % 3, (ax + 2) % 3; k = len(V)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = [0, 0, 0]; p[ax] = sg; p[u] = a; p[w] = b; V.append(p); n = [0, 0, 0]; n[ax] = sg; N.append(n)
            Q.append((k, k + 1, k + 2, k + 3) if sg > 0 else (k + 3, k + 2, k + 1, k))
    V = np.array(V, float); N = np.array(N, float)
    D = V - N * (V * N).sum(1, keepdims=True) * N  # retranqueo de bisel en los dos ejes del plano
    D = V * (1 - np.abs(N))
    idx = {(tuple(v), tuple(n)): i for i, (v, n) in enumerate(zip(V, N))}
    Q2 = list(Q); Tr = []
    def orden(ids, fuera):
        a, b, c = (V[i] - .3 * D[i] for i in ids[:3]); return ids if np.cross(b - a, c - a) @ fuera > 0 else ids[::-1]
    E = np.eye(3)
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for a in (-1, 1):
            for b in (-1, 1):
                p = a * E[u] + b * E[w]; g = lambda e, n: idx[(tuple(p + e * E[ax]), tuple(n))]
                Q2.append(tuple(orden([g(-1, a * E[u]), g(1, a * E[u]), g(1, b * E[w]), g(-1, b * E[w])], p)))
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1):
                p = np.array([x, y, z], float); Tr.append(tuple(orden([idx[(tuple(p), tuple(p[i] * E[i]))] for i in range(3)], p)))
    return (V, N, np.array(Q)), (V, N, D, np.array(Q2), np.array(Tr))
_CUBO, _BIS = _prep()

# ---------- ruido ----------
def _hash(i, j, s):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0
def ruido(x, y, esc=1.0, s=0):
    x = np.asarray(x, float) / esc; y = np.asarray(y, float) / esc; i = np.floor(x); j = np.floor(y); f = x - i; g = y - j
    f = f * f * f * (f * (f * 6 - 15) + 10); g = g * g * g * (g * (g * 6 - 15) + 10); i = i.astype(int); j = j.astype(int)
    a = _hash(i, j, s); b = _hash(i + 1, j, s); c = _hash(i, j + 1, s); d = _hash(i + 1, j + 1, s)
    return (a + (b - a) * f) * (1 - g) + (c + (d - c) * f) * g
def fbm(x, y, esc, s=0, oc=4):
    r = 0; a = .5; t = 0
    for o in range(oc): r = r + a * ruido(x, y, esc / 2 ** o, s + o * 17); t += a; a *= .5
    return r / t
def suave(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- materiales ----------
NIEBLA = dict(color=(.62, .74, .93), ini=150., largo=1500., tope=.93)
AMB = dict(noche=False)
_cache = {}
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

class Nodos:
    """atajos para escribir árboles de nodos"""
    def __init__(s, nt): s.nt = nt; nt.nodes.clear()
    def n(s, tipo, props=None, **ins):
        nd = s.nt.nodes.new('ShaderNode' + tipo)
        for k, v in (props or {}).items(): setattr(nd, k, v)
        for k, v in ins.items():
            i = int(k[1:]) if k[0] == 'i' and k[1:].isdigit() else k.replace('_', ' ')
            s.con(v, nd.inputs[i])
        return nd
    def con(s, v, ent):
        if hasattr(v, 'is_output') or hasattr(v, 'links'): s.nt.links.new(v, ent)
        elif isinstance(v, tuple) and len(v) == 3 and ent.type == 'RGBA': ent.default_value = (*v, 1)
        else: ent.default_value = v
    def m(s, op, a, b=0., c=0., clamp=False): return s.n('Math', dict(operation=op, use_clamp=clamp), i0=a, i1=b, i2=c).outputs[0]
    def mix(s, f, a, b, modo='MIX'):
        nd = s.nt.nodes.new('ShaderNodeMix'); nd.data_type = 'RGBA'; nd.blend_type = modo
        s.con(f, nd.inputs[0]); s.con(a, nd.inputs[6]); s.con(b, nd.inputs[7]); return nd.outputs[2]
    def rampa(s, f, *pts):
        nd = s.nt.nodes.new('ShaderNodeValToRGB'); s.con(f, nd.inputs[0]); e = nd.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for el, (p, c) in zip(e, pts): el.position = p; el.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        return nd.outputs[0]
    def rango(s, v, a, b, c=0., d=1.): return s.n('MapRange', None, i0=v, i1=a, i2=b, i3=c, i4=d).outputs[0]
    def atributo(s, nombre, tipo='INSTANCER', sal='Color'): return s.n('Attribute', dict(attribute_name=nombre, attribute_type=tipo)).outputs[sal]
    def ruido(s, vec, esc, det=3.): return s.n('TexNoise', None, Vector=vec, Scale=esc, Detail=det).outputs[0]
    def bump(s, h, f=.3, d=.05): return s.n('Bump', None, Strength=f, Distance=d, Height=h).outputs[0]
    def sale(s, color, rug=.7, normal=None, metal=0., emi=None, fe=0., alfa=None, niebla=True, spec=.35):
        k = dict(Base_Color=color, Roughness=rug, Metallic=metal); p = s.n('BsdfPrincipled', None, **k)
        p.inputs['Specular IOR Level'].default_value = spec
        if normal is not None: s.con(normal, p.inputs['Normal'])
        if emi is not None: s.con(emi, p.inputs['Emission Color']); s.con(fe, p.inputs['Emission Strength'])
        if alfa is not None: s.con(alfa, p.inputs['Alpha'])
        s.fin(p.outputs[0], niebla)
    def fin(s, sh, niebla=True):
        if niebla:
            d = s.n('CameraData').outputs['View Distance']; x = s.m('DIVIDE', s.m('MAXIMUM', s.m('SUBTRACT', d, NIEBLA['ini']), 0.), NIEBLA['largo'])
            f = s.m('MULTIPLY', s.m('SUBTRACT', 1., s.m('EXPONENT', s.m('MULTIPLY', x, -1.))), NIEBLA['tope'])
            f = s.m('MULTIPLY', f, s.n('LightPath').outputs['Is Camera Ray'])
            e = s.n('Emission', None, Color=NIEBLA['color'], Strength=1.); e.name = 'niebla'
            sh = s.n('MixShader', None, i0=f, i1=sh, i2=e.outputs[0]).outputs[0]
        s.n('OutputMaterial', None, Surface=sh)

def material(nombre):
    if nombre in _cache: return _cache[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); _cache[nombre] = m
    geo = N.n('NewGeometry'); pos = geo.outputs['Position']; obj = N.n('TexCoord').outputs['Object']
    nz = N.n('SeparateXYZ', None, Vector=geo.outputs['Normal']).outputs[2]
    nieve = (.84, .79, .72); noche = AMB['noche']
    def con_nieve(c, u=.62):  # nieve sobre lo que mira hacia arriba
        r = N.m('ADD', nz, N.m('MULTIPLY', N.m('SUBTRACT', N.ruido(pos, .9, 2.), .5), .5)); f = N.rango(r, u, u + .1)
        return N.mix(f, c, nieve)
    if nombre == 'muro' or nombre == 'pared_clara':
        base = N.atributo('color') if nombre == 'muro' else lin('#E9D9BE')
        r = N.ruido(obj, .35, 4.); c = N.mix(N.rango(r, .3, .7), N.mix(1., base, (.72, .70, .78), 'MULTIPLY'), base)
        d = N.ruido(obj, 1.1, 5.); desc = N.rango(d, .635, .65)      # desconchones
        c = N.mix(N.m('MULTIPLY', desc, .8), c, lin('#E5CFAF'))
        N.sale(con_nieve(c), .85, N.bump(N.m('SUBTRACT', N.ruido(obj, 5., 3.), desc), .35, .05))
    elif nombre == 'piedra':
        # sillares: coordenada horizontal según la cara
        s = N.n('SeparateXYZ', None, Vector=obj); u = N.m('ADD', s.outputs[0], s.outputs[1]); v = N.n('CombineXYZ', None, X=u, Y=s.outputs[2], Z=0.).outputs[0]
        b = N.n('TexBrick', None, Vector=v, Color1=lin('#E8CFA6'), Color2=lin('#D2AF80'), Mortar=lin('#96765A'), Scale=1., Mortar_Size=.018, Brick_Width=1.1, Row_Height=.48)
        c = N.mix(N.rango(N.ruido(obj, .8, 4.), .3, .7), N.mix(1., b.outputs[0], (.80, .78, .84), 'MULTIPLY'), b.outputs[0])
        N.sale(con_nieve(c), .85, N.bump(N.m('ADD', N.m('MULTIPLY', b.outputs[1], -1.), N.m('MULTIPLY', N.ruido(obj, 6., 3.), .4)), .4, .05))
    elif nombre == 'madera':
        s = N.n('Mapping', None, Vector=obj, Scale=(3., 3., .35)).outputs[0]; r = N.ruido(s, 3., 4.)
        N.sale(con_nieve(N.rampa(r, (.3, lin('#5B2F17')), (.7, lin('#9A5A2B'))), .75), .75, N.bump(r, .4, .03))
    elif nombre == 'cristal':
        luz = N.atributo('luz', sal='Fac'); s = N.n('SeparateXYZ', None, Vector=obj)
        cel = N.n('TexWhiteNoise', dict(noise_dimensions='3D'), Vector=N.n('VectorMath', dict(operation='FLOOR'), i0=N.n('VectorMath', dict(operation='SCALE'), i0=obj, Scale=.55).outputs[0]).outputs[0]).outputs[0]
        on = N.m('LESS_THAN', cel, luz)
        c = N.mix(on, N.mix(cel, lin('#0C1B33'), lin('#245A86')), lin('#FFB347'))
        N.sale(c, .12, None, 0., lin('#FF9226'), N.m('MULTIPLY', on, 5. if noche else .9), spec=.8)
    elif nombre == 'tejado':
        s = N.n('SeparateXYZ', None, Vector=obj); onda = N.m('FRACT', N.m('MULTIPLY', s.outputs[2], 1.6)); base = N.atributo('tejado')
        c = N.mix(N.rango(onda, 0., .22), N.mix(1., base, (.45, .45, .55), 'MULTIPLY'), base)
        c = N.mix(N.rango(N.ruido(obj, .7, 3.), .3, .7), N.mix(1., c, (.75, .75, .85), 'MULTIPLY'), c)
        N.sale(con_nieve(c, .80), .5, N.bump(onda, .5, .06))
    elif nombre == 'acento': N.sale(con_nieve(N.atributo('acento'), .8), .6)
    elif nombre == 'nieve':
        r = N.ruido(pos, 1.2, 4.); N.sale(N.mix(r, (.76, .73, .72), (.87, .82, .74)), .8, N.bump(r, .25, .1))
    elif nombre == 'hielo':
        z = N.n('SeparateXYZ', None, Vector=pos).outputs[2]; r = N.ruido(pos, .35, 5.)
        ban = N.m('SINE', N.m('ADD', N.m('MULTIPLY', z, 3.2), N.m('MULTIPLY', r, 9.)))
        c = N.mix(N.rango(ban, -1., 1.), lin('#1F8FC4'), lin('#6FD6EE')); f = N.n('LayerWeight', None, Blend=.35).outputs[1]
        c = N.mix(f, c, lin('#CFF6FF')); c = con_nieve(c, .72)
        N.sale(c, .16, N.bump(N.ruido(pos, 1.3, 3.), .35, .15), 0., lin('#1E9FD8'), .02 if noche else .10, spec=.7)
    elif nombre == 'hielo_t':
        r = N.ruido(pos, .3, 5.); f = N.n('LayerWeight', None, Blend=.3).outputs[1]; v = N.ruido(N.n('Mapping', None, Vector=pos, Scale=(1., 1., .25)).outputs[0], .9, 4.)
        c = N.mix(N.rango(r, .3, .7), lin('#1C8CC6'), lin('#62CBE8')); c = N.mix(N.rango(v, .56, .66), c, lin('#D2F5FF')); c = con_nieve(c, .8)
        al = N.m('ADD', N.m('MULTIPLY', f, .5), N.rango(nz, .75, .85, .58, 1.), clamp=True); al = N.m('MAXIMUM', al, N.rango(v, .56, .68, 0., .95))
        N.sale(c, .1, N.bump(r, .3, .2), 0., lin('#1E9FD8'), .08, al, spec=.8)
    elif nombre == 'metal': N.sale(lin('#E8A32B'), .28, None, .85)
    elif nombre == 'oscuro': N.sale(lin('#23242C'), .5)
    elif nombre in ('piel', 'ropa1', 'ropa2', 'pelo'): N.sale(N.atributo('c_' + nombre, 'GEOMETRY'), .65)
    elif nombre == 'blanco': N.sale((.88, .88, .90), .7)
    elif nombre == 'rojo': N.sale(lin('#E8110C'), .45, None, 0., lin('#E8110C'), .12)
    elif nombre == 'fuego':
        f = N.n('LayerWeight', None, Blend=.4).outputs[1]; e = N.n('Emission', None, Color=N.mix(N.rango(f, .1, .55), lin('#FFC52E'), lin('#FF4A05')), Strength=1.15); N.fin(e.outputs[0], False)
    elif nombre == 'cuerda': N.sale(lin('#C79A5B'), .9)
    elif nombre == 'lana':
        w = N.n('TexWave', None, Vector=obj, Scale=5., Distortion=.4).outputs[1]; N.sale(N.mix(w, (.62, .64, .72), (.92, .92, .95)), .95, N.bump(w, .5, .04))
    m.use_backface_culling = False
    if nombre == 'hielo_t': m.use_transparent_shadow = False
    return m

def mat_suelo(nombre, zona=None):
    """nieve en llano, hielo turquesa con vetas en pendiente"""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N = Nodos(m.node_tree); noche = AMB['noche']
    geo = N.n('NewGeometry'); p = geo.outputs['Position']; nz = N.n('SeparateXYZ', None, Vector=geo.outputs['Normal']).outputs[2]
    z = N.n('SeparateXYZ', None, Vector=p).outputs[2]; g = N.ruido(p, .045, 4.); f = N.ruido(p, .5, 4.)
    nv = N.mix(N.rango(g, .32, .68), lin('#D3CCC6') if not noche else lin('#B9C6DE'), lin('#EDDCC2') if not noche else lin('#DCE2EE'))
    nv = N.mix(N.rango(f, .35, .75), nv, N.mix(1., nv, (.86, .90, .97), 'MULTIPLY'))
    pis = N.atributo('pisado', 'GEOMETRY', 'Fac'); nv = N.mix(N.m('MULTIPLY', pis, N.rango(N.ruido(p, 1.1, 3.), .3, .6)), nv, lin('#8FB4D2'))
    v = N.ruido(N.n('Mapping', None, Vector=p, Scale=(.08, .08, .5)).outputs[0], 1., 5.)
    ban = N.m('SINE', N.m('ADD', N.m('MULTIPLY', z, 3.4), N.m('MULTIPLY', v, 6.)))
    hi = N.mix(N.rango(ban, -1., 1.), lin('#0E6BA6'), lin('#35A9D6')); hi = N.mix(N.rango(v, .55, .8), hi, lin('#A5E4F5'))
    s = N.m('ADD', nz, N.m('MULTIPLY', N.m('SUBTRACT', N.ruido(p, .3, 4.), .5), .22)); k = N.rango(s, .60, .70)
    c = N.mix(k, hi, nv); rug = N.rango(k, 0., 1., .22, .85)
    olas = N.n('TexWave', dict(wave_type='BANDS', bands_direction='Y'), Vector=p, Scale=.55, Distortion=6., Detail=2.).outputs[1]
    h = N.m('ADD', N.m('MULTIPLY', olas, .10), N.m('MULTIPLY', f, .5))
    N.sale(c, rug, N.bump(h, .55, .28), 0., lin('#1E9FD8'), N.m('MULTIPLY', N.m('SUBTRACT', 1., k), .015 if noche else .10))
    return m

# ---------- objetos ----------
def objeto(nombre, me, col=None, M=None):
    o = bpy.data.objects.new(nombre, me); (col or bpy.context.scene.collection).objects.link(o)
    if M is not None: o.matrix_world = Matrix(M.tolist() if hasattr(M, 'tolist') else M)
    return o
def coleccion(nombre, *mallas):
    c = bpy.data.collections.new(nombre)
    for i, m in enumerate(mallas): objeto(f'{nombre}_{i}', m.datos(nombre=nombre) if isinstance(m, Malla) else m, c)
    return c
def instancia(col, M, color=None, tejado=None, acento=None, luz=0., padre=None):
    o = bpy.data.objects.new('i_' + col.name, None); o.instance_type = 'COLLECTION'; o.instance_collection = col; o.empty_display_size = .1
    bpy.context.scene.collection.objects.link(o)
    if padre: o.parent = padre
    o.matrix_world = Matrix(M.tolist())
    if color: o.color = (*color, 1)
    if tejado: o['tejado'] = [float(x) for x in tejado]
    if acento: o['acento'] = [float(x) for x in acento]
    o['luz'] = float(luz); return o
def pon(o, M): o.matrix_world = Matrix(M.tolist())
def rejilla(xs, ys, alt, nombre, mat, pisado=None):
    X, Y = np.meshgrid(xs, ys); Z = alt(X.ravel(), Y.ravel()); v = np.stack([X.ravel(), Y.ravel(), Z], 1); nx, ny = len(xs), len(ys)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); q = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    me = bpy.data.meshes.new(nombre); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype('i').ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', (np.arange(len(q)) * 4).astype('i')); me.materials.append(mat)
    if pisado is not None: a = me.attributes.new('pisado', 'FLOAT', 'POINT'); a.data.foreach_set('value', pisado(X.ravel(), Y.ravel()).astype('f'))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); return objeto(nombre, me)
def eje_denso(a, b, paso, lim0, lim1, k=1.09):
    """coordenadas densas en [a,b] y cada vez más separadas hasta los límites"""
    c = list(np.arange(a, b + paso, paso)); p = paso
    while c[-1] < lim1: p *= k; c.append(c[-1] + p)
    p = paso; iz = [a]
    while iz[-1] > lim0: p *= k; iz.append(iz[-1] - p)
    return np.array(iz[::-1][:-1] + c)

# ---------- multitud: nube de puntos + nodos de geometría ----------
class Multitud:
    """instancia la malla número idx de una colección en cada punto; se actualiza por fotograma"""
    def __init__(s, nombre, col, n):
        s.n = n; me = bpy.data.meshes.new(nombre); me.vertices.add(n); s.me = me
        for a, t in (('idx', 'INT'), ('rot', 'FLOAT_VECTOR'), ('esc', 'FLOAT')): me.attributes.new(a, t, 'POINT')
        s.o = objeto(nombre, me); ng = bpy.data.node_groups.new('GN_' + nombre, 'GeometryNodeTree')
        ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        nn = ng.nodes; L = ng.links.new; e = nn.new('NodeGroupInput'); f = nn.new('NodeGroupOutput'); c = nn.new('GeometryNodeCollectionInfo')
        c.inputs['Collection'].default_value = col; c.inputs['Separate Children'].default_value = True; c.inputs['Reset Children'].default_value = True
        ip = nn.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
        def at(k, t):
            a = nn.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = k; return next(x for x in a.outputs if x.enabled)
        L(e.outputs[0], ip.inputs['Points']); L(c.outputs[0], ip.inputs['Instance']); L(at('idx', 'INT'), ip.inputs['Instance Index'])
        er = nn.new('FunctionNodeEulerToRotation'); L(at('rot', 'FLOAT_VECTOR'), er.inputs[0]); L(er.outputs[0], ip.inputs['Rotation']); L(at('esc', 'FLOAT'), ip.inputs['Scale'])
        L(ip.outputs[0], f.inputs[0]); s.o.modifiers.new('GN', 'NODES').node_group = ng
    def pon(s, pos, rot, esc, idx):
        s.me.vertices.foreach_set('co', np.asarray(pos, 'f').ravel()); A = s.me.attributes
        A['rot'].data.foreach_set('vector', np.asarray(rot, 'f').ravel()); A['esc'].data.foreach_set('value', np.asarray(esc, 'f')); A['idx'].data.foreach_set('value', np.asarray(idx, 'i')); s.me.update()

# ---------- escena, luz, cámara ----------
def escena(cielo, ambiente, fa, sol_dir, sol_col, sol_e, sol_ang=.6):
    """cielo: [(altura 0-1, color)] visible; ambiente: color que ilumina"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    ids = [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: sc.render.engine = e; break
        except TypeError: pass
    w = bpy.data.worlds.new('mundo'); sc.world = w; w.use_nodes = True; N = Nodos(w.node_tree)
    z = N.n('SeparateXYZ', None, Vector=N.n('TexCoord').outputs['Generated']).outputs[2]
    a = N.n('Background', None, Color=N.rampa(N.m('MAXIMUM', z, 0.), *cielo), Strength=1.).outputs[0]
    b = N.n('Background', None, Color=N.mix(N.rango(z, -.3, .9), tuple(x * .8 for x in ambiente), ambiente), Strength=fa).outputs[0]
    N.n('OutputWorld', None, Surface=N.n('MixShader', None, i0=N.n('LightPath').outputs['Is Camera Ray'], i1=b, i2=a).outputs[0])
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = sol_e; l.color = sol_col; l.angle = math.radians(sol_ang)
    o = objeto('sol', l); o.rotation_euler = Vector(sol_dir).to_track_quat('Z', 'Y').to_euler()
    for k, v in (('use_shadow_jitter', False), ('shadow_maximum_resolution', .004)):
        if hasattr(l, k): setattr(l, k, v)
    return sc
def camara(focal):
    c = bpy.data.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.sensor_width = 36; c.lens = focal; c.clip_start = .1; c.clip_end = 12000
    o = objeto('cam', c); bpy.context.scene.camera = o; return o
def spline(ts, vs, t):
    """cúbica natural (C2) vectorial"""
    ts = np.asarray(ts, float); v = np.asarray(vs, float).reshape(len(ts), -1); n = len(ts); h = np.diff(ts); A = np.eye(n); r = np.zeros_like(v)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((v[i + 1] - v[i]) / h[i] - (v[i] - v[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, r); i = min(max(np.searchsorted(ts, t) - 1, 0), n - 2); a, b = ts[i + 1] - t, t - ts[i]; H = h[i]
    return (M[i] * a ** 3 + M[i + 1] * b ** 3) / (6 * H) + (v[i] / H - M[i] * H / 6) * a + (v[i + 1] / H - M[i + 1] * H / 6) * b
def mira(cam, p, pitch, yaw=0., roll=0.):
    cam.matrix_world = Matrix.Translation(Vector(p)) @ Euler((math.radians(90 + pitch), 0, math.radians(yaw)), 'XYZ').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')

def ajustes(sc, esc=1.0, muestras=32, trazado=True, exposicion=0., aspecto='Medium High Contrast', vista='AgX'):
    r = sc.render; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = int(esc * 100); r.fps = FPS
    r.image_settings.file_format = 'PNG'; r.image_settings.compression = 15; r.film_transparent = False; r.use_compositing = False; r.use_sequencer = False
    e = sc.eevee; e.taa_render_samples = muestras
    def p(o, k, v):
        try: setattr(o, k, v)
        except Exception as x: print('AJUSTE NO DISPONIBLE', k, x)
    p(e, 'use_shadows', True); p(e, 'shadow_pool_size', '512'); p(e, 'shadow_ray_count', 1); p(e, 'shadow_step_count', 4); p(e, 'shadow_resolution_scale', 1.)
    p(e, 'use_raytracing', trazado); p(e, 'ray_tracing_method', 'SCREEN'); p(e, 'use_fast_gi', True); p(e, 'fast_gi_method', 'AMBIENT_OCCLUSION_ONLY'); p(e, 'fast_gi_distance', 4.); p(e, 'fast_gi_resolution', '2')
    p(e.ray_tracing_options, 'resolution_scale', '2')
    v = sc.view_settings; sc.display_settings.display_device = 'sRGB'; v.view_transform = vista; v.exposure = exposicion
    for a in (aspecto, vista + ' - ' + aspecto, 'None'):
        try: v.look = a; break
        except TypeError: pass

def args(defecto):
    d = dict(defecto)
    if '--' in sys.argv:
        for a in sys.argv[sys.argv.index('--') + 1:]:
            k, v = a.split('='); d[k] = type(defecto[k])(v)
    return d
def renderiza(sc, actualiza, fotogramas, salida):
    os.makedirs(salida, exist_ok=True); t0 = time.time(); ts = []
    for f in fotogramas:
        p = os.path.join(salida, f'{f:04d}.png')
        if os.path.exists(p): continue
        a = time.time(); actualiza(f); bpy.context.view_layer.update(); sc.render.filepath = p + '.tmp.png'; bpy.ops.render.render(write_still=True)
        os.rename(p + '.tmp.png', p); ts.append(time.time() - a); print(f'FOTOGRAMA {f} {ts[-1]:.2f}s', flush=True)
    if ts: print(f'MEDIA {np.mean(ts[1:] or ts):.2f}s de {len(ts)}; total {time.time() - t0:.0f}s', flush=True)
def lista(s):
    r = []
    for x in s.split(','):
        a = [int(k) for k in x.split('-')]; r += list(range(a[0], a[-1] + 1))
    return r

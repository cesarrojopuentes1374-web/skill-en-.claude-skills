"""Personajes de bloques tipo Roblox: cuerpo, ropa, cara, gorros, pico y pose. personaje(malla, variante, pose=...)"""
from comun import *

# ---------- personajes de bloques ----------
PIELES = ['#F2C29B', '#D99A6C', '#9A6240', '#6B4028', '#F7D7B8']
ROPAS = [('#E2352B', '#2B3A67'), ('#F2A81D', '#5A3A25'), ('#1E9E8F', '#30343F'), ('#7B45C4', '#3B2A55'), ('#2F7FE0', '#26365C'), ('#EC5C9A', '#4A2C4F'), ('#59B044', '#4E3B28'), ('#F06A28', '#2F4858')]
GORROS = ['pompon', 'orejeras', 'capucha', 'pelo', 'ushanka', 'casco', 'pelo_largo', 'pompon']
POSE0 = dict(incl=0., cab=0., cabz=0., bi=(8, 0), bd=(8, 0), pi=(0, 0), pd=(0, 0), dz=0., abre=3., abd=None, abi=None, giro=0., cruza=0., risa=0.)
def personaje(m, v=0, pose=None, herr=None, seg=0, falda=False, esc=1., mochila=True, det=False, gorro=None, ropa=None, piel=None, pantalon=None, pelo=None, bufanda=None):
    """altura ~1,8 m; mira a -Y; pose en grados (hombro, codo)/(cadera, rodilla); positivo = hacia delante. Suelo en z=0"""
    P = dict(POSE0); P.update(pose or {}); R1 = ropa or ROPAS[v % 8][0]; R2 = pantalon or ROPAS[v % 8][1]; pl = piel or PIELES[(v * 3) % 5]; g = gorro or GORROS[v % 8]; pe = pelo or ['#2B1B14', '#6B3A1E', '#C98A3A', '#1A1A22'][v % 4]; bu = bufanda or ROPAS[(v + 3) % 8][0]
    C = []; caja0 = m.caja
    def cj(c, d, col, b=.05, punta=(1, 1), mat='ropa1'):
        k = m.k; caja0(c, d, mat, b, punta); C.append((k, m.k, col))
    LEG, TOR, BR = .66, .62, .60
    # altura de cadera para que el pie más bajo toque el suelo
    def pie(a): h, r = map(math.radians, a); return LEG / 2 * (math.cos(h) + math.cos(h - r))
    cad = max(pie(P['pi']), pie(P['pd'])) + P['dz']
    with m.push(S(esc), T(0, 0, cad), R('z', P['giro'])):
        for s, a in ((-1, P['pi']), (1, P['pd'])):
            with m.push(T(s * .165, 0, 0), R('x', -a[0])):
                cj((0, 0, -LEG * .24), (.30, .32, LEG * .56), R2)
                with m.push(T(0, 0, -LEG / 2), R('x', a[1])):
                    cj((0, 0, -.06), (.29, .31, .2), R2); cj((0, -.02, -LEG * .5 + .13), (.33, .40, .26), '#4A2A1A', .06); cj((0, -.01, -LEG * .5 + .27), (.36, .40, .09), '#EFE6DA', .04)
        with m.push(R('x', P['incl'])):
            cj((0, 0, TOR / 2), (.68, .38, TOR), R1, .07); cj((0, 0, .03), (.73, .43, .12), '#EFE6DA', .05); cj((0, 0, .17), (.70, .40, .08), '#3A2418', .02); cj((0, -.205, .17), (.12, .03, .1), '#E8B23A', .01)
            if falda: cj((0, 0, -.13), (.92, .60, .42), R1, .07, (.76, .68)); cj((0, 0, -.34), (.96, .64, .1), '#EFE6DA', .05)
            cj((0, 0, TOR + .02), (.50, .46, .15), bu, .06)
            cj((.14, .24, TOR - .2), (.17, .07, .42), bu, .03) if det else cj((.16, -.21, TOR - .14), (.15, .07, .32), bu, .03)
            if det:
                cj((0, -.20, TOR * .55), (.05, .02, TOR * .8), '#EFE6DA', .01); [cj((s * .2, .2, .36), (.05, .03, .5), '#3A2418', .01) for s in (-1, 1)] if mochila else None
            if mochila: cj((0, .30, .33), (.46, .26, .44), R2, .06); cj((0, .30, .60), (.50, .2, .16), bu, .07)
            for s, a, ab in ((-1, P['bi'], P['abi']), (1, P['bd'], P['abd'])):
                with m.push(T(s * .47, 0, TOR - .1), R('y', -s * (P['abre'] if ab is None else ab)), R('z', -s * P['cruza']), R('x', -a[0])):
                    cj((0, 0, -.13), (.27, .31, .38), R1, .07)
                    with m.push(T(0, 0, -BR / 2), R('x', -a[1])):
                        cj((0, 0, -.06), (.26, .30, .26), R1, .06); cj((0, 0, -.17), (.30, .34, .08), '#EFE6DA', .035); cj((0, 0, -BR / 2 + .03), (.25, .28, .20), bu, .06)
                        if herr and s == 1:
                            with m.push(T(0, -.02, -BR / 2 + .02), R('x', herr[1])): pico(m, 1.15, C) if herr[0] == 'pico' else None
            with m.push(T(0, 0, TOR + .08), R('x', P['cab']), R('z', P['cabz'])):
                cj((0, 0, .26), (.50, .48, .48), pl, .11 if det else .08)
                if 1:   # cara
                    for s in (-1, 1):
                        cj((s * .11, -.243, .28), (.075, .02, .125), '#17130F', .008); cj((s * .095, -.254, .315), (.026, .01, .035), '#FFFFFF', 0); cj((s * .115, -.243, .385), (.12, .025, .032), pe, .005)
                    cj((0, -.243, .145), (.16, .02, .035), '#7A2A22', .005); [cj((q * .095, -.243, .168), (.04, .02, .05), '#7A2A22', .005) for q in (-1, 1) if P['risa'] > .5]; cj((0, -.25, .22), (.06, .05, .05), pl, .015)
                g0(cj, m, g, pe, bu, R1, det)
    return C
def pico(m, L, C, esc=1.):
    k = m.k; m.caja((0, 0, 0), (.06, .06, L), 'ropa1', .015); C.append((k, m.k, '#9A5A2B')); k = m.k
    with m.push(T(0, 0, L / 2)):
        m.caja((0, 0, 0), (.1, .16, .13), 'ropa1', .02)
        for s in (-1, 1):
            with m.push(R('x', s * 12)): m.caja((0, s * .24, -.02), (.07, .34, .085), 'ropa1', .015)
            with m.push(T(0, s * .39, -.05), R('x', -s * 90 + s * 24)): m.caja((0, 0, .08), (.065, .08, .2), 'ropa1', 0, (.2, .2))
    C.append((k, m.k, '#6E7C90'))
def g0(cj, m, g, pe, bu, r1, det):
    bl = '#EFE6DA'
    if g in ('pompon', 'orejeras'):
        cj((0, 0, .50), (.55, .53, .22), bu, .08); cj((0, 0, .42), (.58, .56, .12), bl, .05); cj((0, 0, .66), (.19, .19, .17), bl, .07); cj((0, .03, .30), (.53, .47, .2), pe, .05)
        if g == 'orejeras': [cj((s * .28, 0, .26), (.1, .24, .26), bl, .045) for s in (-1, 1)]
    elif g == 'capucha':
        cj((0, .05, .30), (.60, .48, .60), r1, .12); cj((0, -.2, .53), (.60, .12, .1), bl, .045); [cj((s * .29, -.2, .28), (.08, .12, .5), bl, .035) for s in (-1, 1)]
    elif g == 'ushanka':
        cj((0, 0, .53), (.52, .50, .2), '#7A4A2A', .06); cj((0, -.25, .50), (.52, .08, .2), bl, .035); [cj((s * .28, .03, .33), (.09, .32, .4), bl, .04) for s in (-1, 1)]; cj((0, .26, .36), (.5, .09, .36), bl, .04)
    elif g == 'casco':
        cj((0, 0, .50), (.56, .54, .24), '#F2C21D', .09); cj((0, -.05, .41), (.62, .68, .06), '#F2C21D', .025); cj((0, -.29, .53), (.14, .08, .12), '#FFFFFF', .03); cj((0, .04, .30), (.53, .45, .2), pe, .05)
    else:
        for x, y, z, a in ((0, .03, .50, .52), (-.13, -.12, .53, .24), (.13, -.1, .54, .26), (-.12, .14, .55, .26), (.14, .14, .53, .26), (0, 0, .58, .28)): cj((x, y, z), (a, a * .96, .2), pe, .07)
        cj((0, .15, .32), (.54, .24, .34), pe, .07)
        if g == 'pelo_largo':
            cj((0, .21, .12), (.52, .17, .62), pe, .07); [cj((s * .25, .06, .22), (.1, .3, .46), pe, .04) for s in (-1, 1)]; cj((0, .30, .22), (.56, .05, .07), bu, .02); cj((0, .0, .57), (.57, .16, .06), bu, .025)

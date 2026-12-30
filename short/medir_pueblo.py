"""Mide segundos por imagen a tamaño final con distintos ajustes de sombra."""
import os, sys; RUTA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, RUTA + '/scripts')
__file__ = RUTA + '/scripts/pueblo.py'; exec(open(__file__).read().split("if __name__ ==")[0])
ajustes(sc, 1., 8, False, vista='Khronos PBR Neutral', aspecto='None'); e = sc.eevee
def mide(n, f):
    t = time.time(); actualiza(f); bpy.context.view_layer.update(); a = time.time() - t; sc.render.filepath = f'{RUTA}/medidas/{n}_{f}.png'; bpy.ops.render.render(write_still=True); print(f'MEDIDA {n} f{f}: {time.time() - t:.1f}s (acción {a:.1f})', flush=True)
mide('calienta', 510); mide('base', 512)
e.shadow_resolution_scale = .5; e.shadow_step_count = 2; mide('sombra_ligera', 512)
e.use_fast_gi = False; mide('sin_gi', 512)
e.taa_render_samples = 5; mide('m5', 512)

import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts/ejemplo.py")).read().split("ajustes(sc")[0]
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts/ejemplo.py")
exec(src)
actualiza(10); bpy.context.view_layer.update()
for esc, mu, tr in ((.5, 8, False), (.5, 8, True), (1., 8, False)):
    ajustes(sc, esc, mu, tr, vista="Khronos PBR Neutral", aspecto="None")
    sc.render.filepath = os.path.dirname(os.path.dirname(__file__)) + f"/medidas/e{int(esc*100)}_m{mu}_t{int(tr)}.png"
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"MEDIDA esc={esc} muestras={mu} trazado={tr}: {time.time()-t:.1f}s", flush=True)

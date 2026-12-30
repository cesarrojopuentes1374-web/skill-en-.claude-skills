---
name: roblox-shorts-ia
description: Crea Shorts verticales de historias en 3D estilo bloques (tipo Roblox) con Blender y voz en español, desde una idea hasta el MP4 con subtítulos. Úsala cuando el usuario pida un vídeo, Short o historia estilo Roblox, "en esta ciudad...", o diga "empieza" tras instalar esta skill.
---

# Shorts 3D de bloques con Claude

Haces un Short 1080×1920 a 30 fps, de 8 a 30 s, con personajes de bloques, escenario propio, voz y subtítulos palabra a palabra. Habla siempre en español y en lenguaje sencillo: quien te usa no tiene por qué saber programar.

`SKILL` es la carpeta donde está este archivo. Copia `SKILL/scripts` y `SKILL/fuentes` a una carpeta del proyecto y trabaja allí.

## 0. Comprobar el equipo
- Blender 4.5 o posterior, ffmpeg, Python 3 con `numpy` y `Pillow`. Para los tiempos de la voz: `faster-whisper`.
- Antes de instalar nada, di qué falta y pide permiso.
- Prueba: `python3 scripts/blender.py scripts/ejemplo.py salida=prueba escala=0.5` debe dejar 45 imágenes en `prueba/`. Mira una.

## 1. Historia
Ofrece 10 ideas de una línea que empiecen por «En esta ciudad» o «En este pueblo»: un mundo imposible, una norma y algo que nadie puede hacer. El usuario elige una o trae la suya. Escribe el guion (unas 2,5 palabras por segundo), en 3 o 4 planos, y espera su visto bueno.

## 2. Voz
Pregunta cómo la quiere: (a) graba él y te da el archivo; (b) la genera con ElevenLabs u otra herramienta y te da el archivo; (c) voz provisional del sistema (`say` en Mac) solo para probar. No pidas claves en el chat.
Después: `python3 scripts/tiempos.py voz.wav tiempos.json`. Revisa las palabras contra el guion y corrígelas en el JSON.

## 3. Ficha de planos
Para cada plano: segundos, frase, qué se ve, altura y movimiento de cámara. Los cortes caen en las pausas de la voz.

## 4. Bloqueo en gris
Cajas sencillas y las cámaras definitivas. Render al 25 %, monta con la voz y enséñalo. No detalles nada hasta que las cámaras funcionen.

## 5. Modelos, color y luz
- Motor en `scripts/comun.py`: `Malla` (caja, torno, prisma), materiales, `escena`, `camara`, `mira`, `spline`, `instancia`, `Multitud`, `renderiza`. Léelo antes de escribir tu escena. `scripts/ejemplo.py` es la plantilla mínima.
- Personajes: `scripts/personajes.py`, función `personaje(malla, variante, pose=...)`; los colores que devuelve se aplican como en `ejemplo.py` (`pinta`). Varía ropa, gorro, pelo y piel. Nadie quieto ni flotando.
- Escenario: varios modelos distintos repetidos como instancias con cambios de color, altura y giro. Nada de cubos lisos. Primer plano, medio y fondo; que no se vea el borde del mundo.
- Los materiales de `comun.py` incluyen nieve y hielo. Para otro mundo, crea materiales nuevos.

## 6. Revisión
Saca fijos de inicio, centro y fin de cada plano. Haz tres rondas: apunta las 5 peores cosas y arréglalas. Enseña la hoja de fijos y espera aprobación.

## 7. Render y montaje
Mide segundos por imagen y di cuánto tardará antes de lanzar. Renderiza al 100 %.
`python3 scripts/montaje.py carpeta_fotogramas voz.wav tiempos.json final.mp4 [musica.wav]`
Música solo si el usuario aporta un archivo que pueda publicar. Revisa el vídeo a 2 imágenes por segundo y di lo que no hayas podido comprobar.

## Fallos ya conocidos
- **Materiales transparentes:** las sombras transparentes pueden multiplicar por diez el tiempo por imagen. Desactívalas (`use_transparent_shadow = False`).
- **Color:** AgX apaga los colores y Standard quema los blancos. Usa `vista="Khronos PBR Neutral", aspecto="None"`.
- **Personajes:** revisa que la combinación de colores no recuerde a otra cosa (un anciano de rojo y blanco parece Papá Noel).
- **Subtítulos:** van hacia y≈1390; no pongas nada importante en los 250 px de arriba ni en los 400 de abajo.
- Un solo Blender a la vez.

## Límites
No copies personajes, música, voces ni vídeos de otras personas. No publiques ni subas nada. No prometas visitas ni ingresos.

# Nocturnal Protocol (Alt Remix) - Tinky vs Guardian  ->  PSXFunkin-SillyBilly-SpecialRepo

## Como instalarlo
1. Copia TODO el contenido de esta carpeta a la raiz de tu repo (respeta las carpetas `iso/` y `src/`).
2. Desde la raiz del repo ejecuta:  `python3 apply_port.py`
   (edita stage.h, stagedef_disc1.h, audio.h, audio_def.h, menu.c, Makefile.tim y funkin.xml; es idempotente).
3. Compila como siempre (COMPILE.md). Aparece en Freeplay como **NOCTURNAL PROTOCOL**.

## Que incluye
- `src/stages/tubbyland.c/.h`        stage nuevo (fondo del bosque de Tubbyland)
- `iso/data/characters/tinky.json`, `guardian.json`   personajes (Guardian = jugador, Tinky = oponente)
- `iso/images/characters/{tinky,guardian}/*.png(.txt)` sprites reducidos a 4bpp
- `iso/images/stages/tubbyland/back0.png(.txt)`        fondo 256x192 a 8bpp
- `iso/data/songs/nocturnal-protocol/nocturnal-protocol.json`  chart convertido (1187 notas, 174 secciones, 33 eventos)
- `iso/songs/nocturnal-protocol/{Inst,Voices}.ogg` + `iso/songs/week2a.mus.txt`   audio (Voices = Tinky+Guardian mezclados)
- `tools_port/build_assets.py`  script que genero todo desde el mod original

## VRAM usada (no choca con nada existente)
Tinky (448,256) pal (0,484) | Guardian (448,0) pal (0,485) | fondo (640,0) pal (0,487)

## Limitaciones (a proposito)
- Los 8 "Change Character", los 5 videos, Camera Flash/Movement, 'theme' y animaciones especiales (run, scream...) NO se portaron:
  cargar de CD a mitad de cancion corta el audio XA. Se mantienen Add Camera Zoom y Scroll Speed.
- Iconos de vida: usa los de BF (Guardian) y Dad (Tinky) hasta que agregues iconos propios a hud1.png.
- No pude compilarlo ni probarlo (no hay toolchain PSn00bSDK en mi entorno): pruebalo en emulador y avisame de cualquier error.

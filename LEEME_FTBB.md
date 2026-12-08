# FTBB (BFBB vs Cocoro) -> PSXFunkin Potage Engine

Canciones: **Amarre**, **Palmas**, **Celoso** (aparecen en Freeplay). Jugador = BFBB, oponente = Cocoro.

## Como instalarlo
1. Copia TODO el contenido de esta carpeta a la raiz del repo (respeta `iso/` y `src/`).
2. **Agrega el audio** (el zip original no traia audio): para cada cancion pon
   `iso/songs/amarre/Inst.ogg` + `Voices.ogg`, y lo mismo en `palmas/` y `celoso/`.
3. Desde la raiz del repo ejecuta:  `python3 apply_port.py`
   (edita stage.h, stagedef_disc1.h, audio.h, audio_def.h, menu.c, Makefile.tim y funkin.xml; es idempotente
   y calcula `XA_LENGTH` desde tus .ogg. Si aun no estaban, usa 180 s provisionales: corrigelo en `src/psx/audio_def.h`).
4. Compila como siempre (COMPILE.md).

## Que incluye
- `src/stages/ftbb.c/.h`  stage nuevo (fondo FTBB 256x192)
- `iso/data/characters/{bfbb,cocoro}.json`
- `iso/images/characters/{bfbb,cocoro}/*.png(.txt)`  sprites 4bpp, 3 hojas de 256x256 cada uno
- `iso/images/stages/ftbb/back0.png(.txt)`  fondo 8bpp
- `iso/data/songs/{amarre,palmas,celoso}/*.json`  charts
- `iso/songs/week3{a,b,c}.mus.txt`  un .mus por cancion (el motor no guarda offsets dentro de un .mus)

## Verificacion hecha
Se compilaron las herramientas del repo (funkintimpak, funkinarcpak, funkinchrpak, funkinchtpak) y se regenero
todo desde los PNG/JSON: los .tim, .arc, .chr y .cht dieron **byte a byte lo mismo** que tus archivos ya convertidos.
`apply_port.py` se probo sobre una copia limpia del repo (idempotente, conserva CRLF, funkin.xml valido).

## VRAM (igual que Tinky/Guardian, nunca se cargan a la vez)
Cocoro (448,256) pal (0,484) | BFBB (448,0) pal (0,485) | fondo (640,0) pal (0,487)

## Notas
- `hud1.png` ya trae los iconos (BFBB = indice 0, Cocoro = corazon, indice 5; en Freeplay se usa la celda 10). No se modifica.
- Amarre tiene un evento "Change Scroll Speed": va soportado por el motor.
- No se pudo compilar el ejecutable (no hay toolchain PSn00bSDK aqui): prueba en emulador y avisame de cualquier error.

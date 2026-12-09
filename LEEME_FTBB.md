# FTBB (BFBB vs Cocoro) -> PSXFunkin Potage Engine

Canciones: **Amarre**, **Palmas**, **Celoso**.
Freeplay: las tres. Story Mode: semana 3 "FEAT BAD BUNNY" (Amarre -> Palmas -> Celoso).
Jugador = BFBB, oponente = Cocoro.

## Audio
No uses `Inst.ogg` ni `Voices.ogg`. Cada cancion es el OGG ya mezclado:

- `iso/songs/amarre/song.ogg`
- `iso/songs/palmas/song.ogg`
- `iso/songs/celoso/song.ogg`

`week3a/b/c.mus.txt` apuntan ese mismo `.xa` en los dos canales, para que el corte de voces del motor no deje la cancion en silencio.

## Como instalarlo
1. Copia el contenido de esta carpeta a la raiz del repo (respeta `iso/` y `src/`).
2. Desde la raiz: `python3 apply_port.py`
   (edita stage.h, stagedef_disc1.h, audio.h, audio_def.h, menu.c, Makefile.tim y funkin.xml; es idempotente
   y calcula `XA_LENGTH` desde `song.ogg`: Amarre 17006, Palmas 22407, Celoso 13507).
3. Compila como siempre (COMPILE.md).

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

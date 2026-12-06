# Nocturnal Protocol (Alt Remix) - Tinky vs Guardian  ->  PSXFunkin-SillyBilly-SpecialRepo

## Estado

El port ya fue integrado en la rama `nocturnal-protocol` por Grok.

## Como usarlo

1. Mergea la rama `nocturnal-protocol` a main (o haz PR).
2. GitHub Actions va a intentar compilar automáticamente.
3. Si falla, revisa el log de Actions y avísame el error exacto para arreglarlo.

## Que incluye
- `src/stages/tubbyland.c/.h`        stage nuevo (fondo del bosque de Tubbyland)
- `iso/data/characters/tinky.json`, `guardian.json`   personajes (Guardian = jugador, Tinky = oponente)
- `iso/images/characters/{tinky,guardian}/*.png(.txt)` sprites reducidos a 4bpp
- `iso/images/stages/tubbyland/back0.png(.txt)`        fondo 256x192 a 8bpp
- `iso/data/songs/nocturnal-protocol/nocturnal-protocol.json`  chart convertido
- `iso/songs/nocturnal-protocol/{Inst,Voices}.ogg` + `iso/songs/week2a.mus.txt`   audio
- `tools_port/build_assets.py`  script que genero todo desde el mod original

## VRAM usada (no choca con nada existente)
Tinky (448,256) pal (0,484) | Guardian (448,0) pal (0,485) | fondo (640,0) pal (0,487)

## Limitaciones (a proposito)
- Los 8 "Change Character", los 5 videos, Camera Flash/Movement, 'theme' y animaciones especiales (run, scream...) NO se portaron:
  cargar de CD a mitad de cancion corta el audio XA. Se mantienen Add Camera Zoom y Scroll Speed.
- Iconos de vida: usa los de BF (Guardian) y Dad (Tinky) hasta que agregues iconos propios a hud1.png.

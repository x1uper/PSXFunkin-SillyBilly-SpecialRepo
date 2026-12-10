# Ports a PSXFunkin: feat. Bad Bunny (FTBB) + El Chavo del 8 (Su Vecindad)

## Instalar
Descomprime este zip en la RAIZ del repo (donde estan Makefile.every y funkin.xml) y
acepta sobrescribir (o sube todo con Add file -> Upload files). Reemplaza:
  Makefile.tim, funkin.xml, src/psx/stage.h, audio.h, audio_def.h, stagedef_disc1.h,
  src/menu/menu.c, iso/images/hud1.png, iso/images/menu/hud1.png
y agrega el resto. Despues compila: make -f Makefile.every
(Este paquete incluye los dos ports: si ya subiste el de Bad Bunny, este lo reemplaza y lo extiende.)

## Story Mode (semanas nuevas)
- Semana 3 "BAD BUNNY": CELOSO -> PALMAS -> AMARRE
- Semana 4 "EL CHAVO": SU VECINDAD

## Freeplay
CELOSO, PALMAS, AMARRE (icono corazon) y SU VECINDAD (icono Chavo).

## Que se porto de El Chavo del 8
- Cancion Su Vecindad (1113 notas, BPM 172 -> 185 -> 174, 3 cambios de velocidad de notas).
- Chavo (oponente) y BF Luigi (jugador), con los desplazamientos de animacion del mod.
- Fondo de la vecindad (una sola imagen), iconos de vida.

## Lo que NO se porto
- Cambios de personaje a mitad de cancion (Chavo2, ChavoQ, ChavoToma, BF asustado, Quico/Mami),
  Quico como GF, el cambio de escenario POV, camara/zoom/flashes, barras cinematicas (script .lua).
- Animaciones de miss, muerte y "emote". Todas las dificultades usan el mismo chart ("hard").
- No se compilo ni se probo en emulador: se validaron con las herramientas del repo
  (funkinchtpak/chrpak/timpak/arcpak) y se reviso a mano el resto.

## Cambios de escenario y POV (Su Vecindad)
Se leen los mismos momentos del script original (`song_step` = step del chart):
- Step 640: flash blanco, fondo pasa a la vista POV (`back1.png`) y BF desaparece.
- Step 895: flash blanco, vuelve el patio (`back0.png`), BF reaparece y entran las barras de cine.
- Step 1439: flash blanco y las barras salen.
- Step 1954: la pantalla de juego se pone en negro (final).
Todo esta en `src/stages/vecindad.c`. Constantes al inicio del archivo: `VEC_HIDE_BF 0` desactiva
ocultar a BF, `VEC_BAR_H 0` quita las barras. Los dos fondos usan el mismo slot de VRAM (640,0):
el POV se vuelve a subir con `Gfx_LoadTex` al cambiar de escena.

### Pendiente
- Chavo2 (el Chavo grande del POV) no esta: en el POV se ve el Chavo normal. Cambiar de personaje a
  mitad de cancion necesita tocar `stage.c`/`character.c` de tu repo.
- Ocultar a BF mueve `stage.player->x` y compensa `focus_x`; asume que `Character` tiene esos campos.
- Sin compilar ni probar en emulador (solo revise la sintaxis con cabeceras de prueba).

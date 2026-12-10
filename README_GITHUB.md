# Port PSXFunkin: Bad Bunny (FTBB) + El Chavo del 8 (Su Vecindad)

Contenido listo para subir a GitHub (Add file -> Upload files) sobre la raiz de tu repo de PSXFunkin
(donde estan `Makefile.every` y `funkin.xml`). Acepta sobrescribir los archivos existentes.

- Audio: `iso/songs/*/Inst.ogg` y `Voices.ogg` (OGG Vorbis 44.1 kHz estereo). Para el CD hay que
  convertirlos a XA con las herramientas del repo (`.mus.txt` ya indican los nombres).
- Imagenes: PNG indexados (paleta, transparencia en indice 0), listos para `funkintimpak`. Incluye `stages/vecindad/back1.png` (fondo POV).
- Charts: `iso/data/songs/*/*.json` (se convierten a `.cht` con `funkinchtpak`).
- Personajes: `iso/data/characters/*.json` (se convierten a `.chr` con `funkinchrpak`).

Compilar: `make -f Makefile.every`. Ver `LEEME_PORTS.md` para lo portado y lo que no.

#!/usr/bin/env python3
"""Aplica el port FTBB (BFBB vs Cocoro: Amarre / Palmas / Celoso) sobre PSXFunkin.
Uso (desde la raiz del repo):  python3 apply_port.py
Es idempotente: si ya se aplico, no duplica nada. Respeta CRLF/LF de cada archivo."""
import re, sys, os, struct, shutil, subprocess

SONGS = [  # (id, nombre en pantalla, carpeta, week_song, archivo XA, icono freeplay, color)
    ('Amarre', 'AMARRE', 'amarre', 1, 'Week3A', 10, '0xFFD6200F'),
    ('Palmas', 'PALMAS', 'palmas', 2, 'Week3B', 10, '0xFFD6200F'),
    ('Celoso', 'CELOSO', 'celoso', 3, 'Week3C', 10, '0xFFD6200F'),
]
WEEK = 3
DEFAULT_CS = 18000  # centisegundos, solo si no se encuentra el .ogg

def rd(p): return open(p, encoding='utf-8', newline='').read()
def wr(p, s): open(p, 'w', encoding='utf-8', newline='').write(s)
def eol_of(s): return '\r\n' if '\r\n' in s else '\n'
def fx(text, eol): return text.replace('\r\n', '\n').replace('\n', eol)

def edit(path, fn, marker):
    if not os.path.exists(path):
        sys.exit('ERROR: no existe %s (ejecuta esto desde la raiz del repo)' % path)
    s = rd(path)
    if marker in s:
        print('ya aplicado:', path); return
    n = fn(s, eol_of(s))
    if n == s:
        sys.exit('ERROR: no encontre el ancla en ' + path)
    wr(path, n); print('editado:', path)

def ogg_centis(path):
    """Duracion de un .ogg en centisegundos (ffprobe si existe; si no, lee el ultimo granulepos)."""
    try:
        if shutil.which('ffprobe'):
            out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                           '-of', 'default=nw=1:nk=1', path]).decode().strip()
            return int(float(out) * 100)
        d = open(path, 'rb').read()
        i = d.find(b'\x01vorbis'); rate = struct.unpack('<I', d[i + 12:i + 16])[0]
        j = d.rfind(b'OggS'); gp = struct.unpack('<q', d[j + 6:j + 14])[0]
        return int(gp * 100 / rate)
    except Exception:
        return None

lengths = {}
for sid, name, folder, ws, xa, icon, col in SONGS:
    p = 'iso/songs/%s/song.ogg' % folder
    c = ogg_centis(p) if os.path.exists(p) else None
    if c is None:
        print('AVISO: falta %s -> uso duracion provisional (%d cs). Corrige XA_LENGTH en src/psx/audio_def.h.' % (p, DEFAULT_CS))
        c = DEFAULT_CS
    lengths[sid] = c
NEXT = {'Amarre': ('Palmas', '0'), 'Palmas': ('Celoso', '0'), 'Celoso': ('Celoso', '0')}

# 1) stage.h
def f(s, e):
    s = re.sub(r'(?m)^([ \t]*)StageId_Max\b',
               lambda m: fx(''.join('%sStageId_%s,\n' % (m.group(1), x[0]) for x in SONGS) + m.group(1) + 'StageId_Max', e), s, count=1)
    return s.rstrip('\r\n') + e + '#include "stages/ftbb.h"' + e
edit('src/psx/stage.h', f, 'StageId_Amarre')

# 2) stagedef_disc1.h
def f(s, e):
    out = ''
    for sid, name, folder, ws, xa, icon, col in SONGS:
        out += '''	{ //StageId_%(sid)s
		//Characters
		{"\\\\CHAR\\\\BFBB.CHR;1",   FIXED_DEC(75,1),   FIXED_DEC(100,1)},
		{"\\\\CHAR\\\\COCORO.CHR;1", FIXED_DEC(-105,1), FIXED_DEC(100,1)},
		{NULL,                      FIXED_DEC(0,1),    FIXED_DEC(-10,1)},
		
		//Stage background
		Back_Ftbb_New,
		
		//Song info
		%(w)d, %(ws)d,
		XA_%(sid)s, 0,
		
		StageId_%(nxt)s, %(flag)s
	},
''' % dict(sid=sid, w=WEEK, ws=ws, nxt=NEXT[sid][0], flag=NEXT[sid][1])
    return s.rstrip('\r\n') + e + fx(out, e)
edit('src/psx/stagedef_disc1.h', f, 'StageId_Amarre')

# 3) audio.h  (un .MUS por cancion: el motor no guarda offsets dentro del archivo)
def f(s, e):
    s = re.sub(r'([ \t]*)(XA_Week2A,[^\r\n]*\r?\n)',
               lambda m: m.group(0) + fx(''.join('%sXA_%s, //%s.XA\n' % (m.group(1), x[4], x[4].upper()) for x in SONGS), e), s, count=1)
    s = re.sub(r'([ \t]*)(XA_Nocturnal,[^\r\n]*\r?\n)',
               lambda m: m.group(0) + fx(''.join('%s//%s.XA\n%sXA_%s,\n' % (m.group(1), x[4].upper(), m.group(1), x[0]) for x in SONGS), e), s, count=1)
    return s
edit('src/psx/audio.h', f, 'XA_Amarre')

# 4) audio_def.h
def f(s, e):
    s = re.sub(r'([ \t]*)(\{XA_Week2A,[^\r\n]*XA_Nocturnal[^\r\n]*\r?\n)',
               lambda m: m.group(0) + fx(''.join('%s//%s.XA\n%s{XA_%s, XA_LENGTH(%d)}, //XA_%s\n' %
                         (m.group(1), x[4].upper(), m.group(1), x[4], lengths[x[0]], x[0]) for x in SONGS), e), s, count=1)
    s = re.sub(r'([ \t]*)("\\\\SONGS\\\\WEEK2A\.MUS;1",[^\r\n]*\r?\n)',
               lambda m: m.group(0) + fx(''.join('%s"\\\\SONGS\\\\%s.MUS;1", //XA_%s\n' % (m.group(1), x[4].upper(), x[4]) for x in SONGS), e), s, count=1)
    return s
edit('src/psx/audio_def.h', f, 'XA_Amarre')

# 5) menu.c (Freeplay)
def f(s, e):
    def add(m):
        ind = '\t\t\t\t'
        return m.group(0) + fx(''.join('%s{StageId_%s, %s, "%s", %d},\n' % (ind, x[0], x[6], x[1], x[5]) for x in SONGS), e)
    return re.sub(r'[ \t]*\{StageId_(?:Nocturnal|DadBattle),[^\r\n]*\r?\n', add, s, count=1) if 'StageId_Nocturnal' not in s else \
           re.sub(r'[ \t]*\{StageId_Nocturnal,[^\r\n]*\r?\n', add, s, count=1)
edit('src/menu/menu.c', f, 'StageId_Amarre')

# 5b) menu.c (Story Mode, semana 3)
def f(s, e):
    row = '\t\t\t\t{"3", StageId_Amarre, "FEAT BAD BUNNY", {"AMARRE", "PALMAS", "CELOSO"}},\n'
    return re.sub(r'([ \t]*\{"1", StageId_Bopeebo,[^\r\n]*\r?\n)',
                  lambda m: m.group(1) + fx(row, e), s, count=1)
edit('src/menu/menu.c', f, 'FEAT BAD BUNNY')

# 6) Makefile.tim
def f(s, e):
    s = re.sub(r'(\tiso/images/characters/guardian/main\.arc \\\r?\n|\tiso/images/stages/week1/back\.arc \\\r?\n)',
               lambda m: m.group(0) + fx('\tiso/images/stages/ftbb/back.arc \\\n\tiso/images/characters/bfbb/main.arc \\\n\tiso/images/characters/cocoro/main.arc \\\n', e), s, count=1)
    rules = ('# FTBB\n'
             'iso/images/stages/ftbb/back.arc: iso/images/stages/ftbb/back0.tim\n\n'
             '# BFBB\n'
             'iso/images/characters/bfbb/main.arc: iso/images/characters/bfbb/bfbb0.tim iso/images/characters/bfbb/bfbb1.tim iso/images/characters/bfbb/bfbb2.tim\n\n'
             '# Cocoro\n'
             'iso/images/characters/cocoro/main.arc: iso/images/characters/cocoro/cocoro0.tim iso/images/characters/cocoro/cocoro1.tim iso/images/characters/cocoro/cocoro2.tim\n\n')
    return re.sub(r'(\r?\n)(clean:)', lambda m: m.group(1) + fx(rules, e) + m.group(2), s, count=1)
edit('Makefile.tim', f, 'bfbb/main.arc')

# 7) funkin.xml
def f(s, e):
    week = '\t\t\t<!-- Week3 assets (FTBB) -->\n\t\t\t<dir name = "week3">\n\t\t\t\t<file name = "back.arc" type = "data" source = "iso/images/stages/ftbb/back.arc"/>\n'
    for sid, name, folder, ws, xa, icon, col in SONGS:
        week += '\t\t\t\t\n'
        for d in 'enh':
            week += '\t\t\t\t<file name = "%d.%d%s.cht" type = "data" source = "iso/data/songs/%s/%s.cht"/>\n' % (WEEK, ws, d, folder, folder)
    week += '\t\t\t</dir>\n\n'
    chars = ('\n\t\t\t\t<!-- BFBB assets -->\n'
             '\t\t\t\t<file name = "bfbb.chr" type = "data" source = "iso/data/characters/bfbb.chr"/>\n'
             '\t\t\t\t<file name = "bfbb.arc" type = "data" source = "iso/images/characters/bfbb/main.arc"/>\n\n'
             '\t\t\t\t<!-- Cocoro assets -->\n'
             '\t\t\t\t<file name = "cocoro.chr" type = "data" source = "iso/data/characters/cocoro.chr"/>\n'
             '\t\t\t\t<file name = "cocoro.arc" type = "data" source = "iso/images/characters/cocoro/main.arc"/>\n')
    mus = ''.join('\t\t\t\t<file name = "%s.mus" type = "xa" source = "iso/songs/%s.mus"/>\n' % (x[4].lower(), x[4].lower()) for x in SONGS)
    s = re.sub(r'([ \t]*<!-- Character assets -->)', lambda m: fx(week, e) + m.group(1), s, count=1)
    # insertar los personajes al final del bloque de personajes (antes de </dir> del dir "char")
    s = re.sub(r'(<dir name = "char">.*?)(\r?\n[ \t]*</dir>)', lambda m: m.group(1) + fx(chars.rstrip('\n'), e) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'([ \t]*<file name = "(?:week2a|week1a)\.mus"[^\r\n]*\r?\n)(?![ \t]*<file name = "week2a)',
               lambda m: m.group(1) + fx(mus, e), s, count=1) if 'week2a.mus' not in s else \
        re.sub(r'([ \t]*<file name = "week2a\.mus"[^\r\n]*\r?\n)', lambda m: m.group(1) + fx(mus, e), s, count=1)
    return s
edit('funkin.xml', f, 'week3a.mus')

print('\nListo. Canciones mezcladas en iso/songs/{amarre,palmas,celoso}/song.ogg')
print('Freeplay: AMARRE, PALMAS, CELOSO. Story: semana 3 FEAT BAD BUNNY.')
print('Compila: make (ver COMPILE.md)')

#!/usr/bin/env python3
"""Aplica el port de Nocturnal Protocol (Alt Remix) sobre PSXFunkin-SillyBilly-SpecialRepo.
Uso (desde la raiz del repo):  python3 apply_port.py
Es idempotente: si ya se aplico, no duplica nada."""
import re, sys, os

def rd(p): return open(p,encoding='utf-8',newline='').read()
def wr(p,s): open(p,'w',encoding='utf-8',newline='').write(s)
def edit(path, fn, marker):
    s=rd(path)
    if marker in s: print('ya aplicado:',path); return
    n=fn(s)
    if n==s: sys.exit('ERROR: no encontre el ancla en '+path)
    wr(path,n); print('editado:',path)

# 1) stage.h
def f(s):
    s=re.sub(r'(StageId_Tutorial,)(\s*)(StageId_Max)', r'\1\n\tStageId_Nocturnal,\2\3', s, count=1)
    return s.rstrip('\n')+'\n\n//Mod stage backgrounds\n#include "stages/tubbyland.h"\n'
edit('src/psx/stage.h', f, 'StageId_Nocturnal')

# 2) stagedef_disc1.h
entry='''
	{ //StageId_Nocturnal
		//Characters
		{"\\\\CHAR\\\\GUARDIAN.CHR;1", FIXED_DEC(75,1),   FIXED_DEC(100,1)},
		{"\\\\CHAR\\\\TINKY.CHR;1",    FIXED_DEC(-105,1), FIXED_DEC(100,1)},
		{NULL,                        FIXED_DEC(0,1),    FIXED_DEC(-10,1)},
		
		//Stage background
		Back_Tubbyland_New,
		
		//Song info
		2, 1,
		XA_Nocturnal, 0,
		
		StageId_Nocturnal, 0
	},
'''
edit('src/psx/stagedef_disc1.h', lambda s: s.rstrip('\n')+'\n'+entry, 'StageId_Nocturnal')

# 3) audio.h
def f(s):
    s=s.replace('XA_Week1B, //WEEK1B.XA','XA_Week2A, //WEEK2A.XA')
    s=re.sub(r'(XA_Tutorial,)', r'\1\n  //WEEK2A.XA\n  XA_Nocturnal,', s, count=1)
    return s
edit('src/psx/audio.h', f, 'XA_Nocturnal')

# 4) audio_def.h
def f(s):
    s=re.sub(r'(\{XA_Week1A, XA_LENGTH\(37400\)\},[^\n]*\n)',
      r'\1\t//Placeholders for the unused vanilla ids (keeps the table in sync with XA_Track)\n'
      r'\t{XA_Week1A, XA_LENGTH(37400)}, //XA_Fresh\n\t{XA_Week1A, XA_LENGTH(37400)}, //XA_Dadbattle\n\t{XA_Week1A, XA_LENGTH(37400)}, //XA_Tutorial\n'
      r'\t//WEEK2A.XA\n\t{XA_Week2A, XA_LENGTH(22230)}, //XA_Nocturnal\n', s, count=1)
    s=re.sub(r'(\t"\\\\SONGS\\\\WEEK1A\.MUS;1",[^\n]*\n)', lambda m: m.group(1)+'\t"\\\\SONGS\\\\WEEK2A.MUS;1", //XA_Week2A\n', s, count=1)
    return s
edit('src/psx/audio_def.h', f, 'XA_Nocturnal')

# 5) menu.c (Freeplay)
def f(s):
    return re.sub(r'(\{StageId_DadBattle, 0xFF9271FD, "DADBATTLE", 1\},\n)',
      r'\1\t\t\t\t{StageId_Nocturnal, 0xFF946ECB, "NOCTURNAL PROTOCOL", 1},\n', s, count=1)
edit('src/menu/menu.c', f, 'StageId_Nocturnal')

# 6) Makefile.tim
def f(s):
    s=s.replace('\tiso/images/stages/week1/back.arc \\\n',
      '\tiso/images/stages/week1/back.arc \\\n\tiso/images/stages/tubbyland/back.arc \\\n\tiso/images/characters/tinky/main.arc \\\n\tiso/images/characters/guardian/main.arc \\\n',1)
    s=s.replace('\nclean:',
      '\n# Tubbyland (Nocturnal Protocol)\niso/images/stages/tubbyland/back.arc: iso/images/stages/tubbyland/back0.tim\n\n'
      '# Tinky\niso/images/characters/tinky/main.arc: iso/images/characters/tinky/tinky0.tim iso/images/characters/tinky/tinky1.tim iso/images/characters/tinky/tinky2.tim\n\n'
      '# Guardian (nombres <= 12 chars: el arc de PSX trunca si no)\n'
      'iso/images/characters/guardian/main.arc: iso/images/characters/guardian/guard0.tim iso/images/characters/guardian/guard1.tim iso/images/characters/guardian/guard2.tim\n\n'
      'iso/images/characters/guardian/guard0.tim: iso/images/characters/guardian/guardian0.png\n'
      '\ttools/funkintimpak/funkintimpak $@ $<\n\n'
      'iso/images/characters/guardian/guard1.tim: iso/images/characters/guardian/guardian1.png\n'
      '\ttools/funkintimpak/funkintimpak $@ $<\n\n'
      'iso/images/characters/guardian/guard2.tim: iso/images/characters/guardian/guardian2.png\n'
      '\ttools/funkintimpak/funkintimpak $@ $<\n\nclean:',1)
    return s
edit('Makefile.tim', f, 'tubbyland')

# 7) funkin.xml
def f(s):
    week2='''			<!-- Week2 assets (Nocturnal Protocol) -->
			<dir name = "week2">
				<file name = "back.arc" type = "data" source = "iso/images/stages/tubbyland/back.arc"/>
				
				<file name = "2.1e.cht" type = "data" source = "iso/data/songs/nocturnal-protocol/nocturnal-protocol.cht"/>
				<file name = "2.1n.cht" type = "data" source = "iso/data/songs/nocturnal-protocol/nocturnal-protocol.cht"/>
				<file name = "2.1h.cht" type = "data" source = "iso/data/songs/nocturnal-protocol/nocturnal-protocol.cht"/>
			</dir>
'''
    chars='''
				<!-- Tinky assets -->
				<file name = "tinky.chr" type = "data" source = "iso/data/characters/tinky.chr"/>
				<file name = "tinky.arc" type = "data" source = "iso/images/characters/tinky/main.arc"/>

				<!-- Guardian assets -->
				<file name = "guardian.chr" type = "data" source = "iso/data/characters/guardian.chr"/>
				<file name = "guardian.arc" type = "data" source = "iso/images/characters/guardian/main.arc"/>
'''
    s=s.replace('\t\t\t<!-- Character assets -->', week2+'\t\t\t<!-- Character assets -->',1)
    s=s.replace('<file name = "speaker.tim" type = "data" source = "iso/images/characters/speaker.tim"/>\n',
                '<file name = "speaker.tim" type = "data" source = "iso/images/characters/speaker.tim"/>\n'+chars,1)
    s=s.replace('<file name = "week1a.mus" type = "xa" source = "iso/songs/week1a.mus"/>\n',
                '<file name = "week1a.mus" type = "xa" source = "iso/songs/week1a.mus"/>\n\t\t\t\t<file name = "week2a.mus" type = "xa" source = "iso/songs/week2a.mus"/>\n',1)
    return s
edit('funkin.xml', f, 'week2a.mus')
print('\nListo. Ahora compila: make (ver COMPILE.md).')

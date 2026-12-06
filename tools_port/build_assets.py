import json, re, os, math, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from sklearn.cluster import MiniBatchKMeans

SRC='/tmp/tinky'; OUT='/home/claude/out'
def mk(p): os.makedirs(os.path.dirname(p),exist_ok=True)

def quantize(im, ncol):
    """RGBA -> RGBA with <=ncol opaque colours snapped to RGB555, alpha 0/255"""
    a=np.array(im.convert('RGBA')); op=a[...,3]>=128
    rgb=a[...,:3].astype(np.float32)
    pix=rgb[op]
    out=np.zeros_like(a)
    if len(pix):
        k=min(ncol,len(np.unique(pix,axis=0)))
        km=MiniBatchKMeans(n_clusters=k,random_state=0,n_init=3,batch_size=4096).fit(pix[::max(1,len(pix)//60000)])
        lab=km.predict(pix)
        cen=np.clip(np.round(km.cluster_centers_/8)*8,0,248).astype(np.uint8)
        # make sure no colour collapses to pure transparent-looking black (0,0,0,opaque is fine)
        out[op,:3]=cen[lab]; out[op,3]=255
    return Image.fromarray(out,'RGBA')

def check(im,maxc):
    a=np.array(im); op=a[...,3]>=128
    n=len(np.unique((a[op][:,:3]//8),axis=0)); assert n<=maxc,(n,maxc); return n

def parse_atlas(name):
    t=ET.parse(f'{SRC}/images/characters/{name}.xml').getroot()
    d={}
    for s in t.findall('SubTexture'):
        m=re.match(r'(.*?)(\d+)$',s.get('name')); d.setdefault(m.group(1),[]).append((int(m.group(2)),{k:int(v) for k,v in s.attrib.items() if k!='name'}))
    for k in d: d[k].sort(key=lambda x:x[0])
    return d

def pick(lst,n):
    if len(lst)<=n: return lst
    idx=[round(i*(len(lst)-1)/(n-1)) for i in range(n)]
    return [lst[i] for i in idx]

def build_char(name, scale, counts, tex_x, tex_y, pal_x, pal_y, outdir, arcname, health_idx, color, cam, flags_player, charscale):
    atlas=Image.open(f'{SRC}/images/characters/{name}.png').convert('RGBA')
    d=parse_atlas(name)
    order=['idle','left','down','up','right']
    frames=[]  # (anim, crop image, pivot)
    for anim in order:
        for _,f in pick(d[anim],counts[anim]):
            c=atlas.crop((f['x'],f['y'],f['x']+f['width'],f['y']+f['height']))
            w=max(4,int(round(f['width']*scale)))//4*4 or 4
            h=max(1,int(round(f['height']*scale)))
            c=c.resize((w,h),Image.LANCZOS)
            px=(f['frameWidth']/2+f['frameX'])*scale
            py=(f['frameHeight']+f['frameY'])*scale
            frames.append((anim,c,(int(round(px)),int(round(py)))))
    # shelf packing into 256x256 sheets
    sheets=[]; placed=[]
    def newsheet(): sheets.append({'x':0,'y':0,'rowh':0}); return len(sheets)-1
    cur=newsheet()
    for anim,c,piv in frames:
        w,h=c.size; s=sheets[cur]
        if s['x']+w>256: s['x']=0; s['y']+=s['rowh']; s['rowh']=0
        if s['y']+h>256:
            cur=newsheet(); s=sheets[cur]
        placed.append((cur,s['x'],s['y'],w,h))
        s['x']+=w; s['rowh']=max(s['rowh'],h)
    ims=[Image.new('RGBA',(256,256),(0,0,0,0)) for _ in sheets]
    for (anim,c,piv),(si,x,y,w,h) in zip(frames,placed): ims[si].paste(c,(x,y))
    cp=f'{OUT}/iso/images/characters/{name}'
    for i,im in enumerate(ims):
        q=quantize(im,15); n=check(q,15)
        p=f'{cp}/{name}{i}.png'; mk(p); q.save(p)
        open(p+'.txt','w').write(f'{tex_x} {tex_y} {pal_x} {pal_y} 4')
    # json
    fr=[]; 
    for (anim,c,piv),(si,x,y,w,h) in zip(frames,placed):
        fr.append([si,[x,y,w,h],list(piv)])
    idx={}; i=0
    for anim in order:
        idx[anim]=list(range(i,i+counts[anim])) if len(d[anim])>=counts[anim] else list(range(i,i+len(d[anim]))); i+=len(idx[anim])
    A=lambda a,sp=2:[sp,idx[a]+["back",1]]
    chg=[0,["chgani",0]]
    anims=[A('idle'),
           A('left'),chg,A('down'),chg,A('up'),chg,A('right'),chg,
           chg,chg,chg,
           A('left',1),A('down',1),A('up',1),A('right',1)]
    # special slots must hold valid animations: give them idle-ish single frame
    anims[9]=[2,[idx['idle'][0],"back",1]]; anims[10]=[2,[idx['idle'][0],"back",1]]
    js={"frames":fr,"animations":anims,
        "flags":{"is_player":flags_player,"miss_animation":False,"gf_dance":False,"spooky_dance":False},
        "path":[f'{name}{i}.tim' for i in range(len(ims))],
        "archive_path":f"\\CHAR\\{arcname}.ARC;1",
        "health_index":health_idx,"healthbar_color":color,
        "camera_position":cam,"scale":charscale}
    p=f'{OUT}/iso/data/characters/{name}.json'; mk(p)
    s=json.dumps(js,indent=1)
    open(p,'w').write(s)
    print(name,'sheets',len(ims),'frames',len(fr),[ (f[1][2],f[1][3]) for f in fr][:3])

build_char('tinky',1.0,{'idle':5,'left':3,'down':3,'up':3,'right':3},448,256,0,484,None,'TINKY',1,"0x946ECB",{"x":70,"y":-95,"zoom":1.0},False,1.0)
build_char('guardian',0.23,{'idle':5,'left':3,'down':3,'up':3,'right':3},448,0,0,485,None,'GUARDIAN',0,"0xBBBBBB",{"x":-55,"y":-110,"zoom":1.0},True,1.45)

# ---- stage background
bg=Image.open(f'{SRC}/images/stages/tubbyland/bg.png').convert('RGBA').resize((256,192),Image.LANCZOS)
q=quantize(bg,255); check(q,256)
p=f'{OUT}/iso/images/stages/tubbyland/back0.png'; mk(p); q.save(p); open(p+'.txt','w').write('640 0 0 487 8')

# ---- chart
c=json.load(open(f'{SRC}/songs/nocturnalprotocolaltremix/charts/normal.json'))
ev=json.load(open(f'{SRC}/songs/nocturnalprotocolaltremix/events.json'))['events']
bpm=193.82; step=60000/bpm/4; sec=step*16
tinky,guard=c['strumLines'][0]['notes'],c['strumLines'][1]['notes']
last=max(n['time'] for n in tinky+guard)
nsec=int(last//sec)+2
cams=sorted([(e['time'],e['params'][0]) for e in ev if e['name']=='Camera Movement'])
sections=[]
for i in range(nsec):
    t0=i*sec; t1=t0+sec
    tg=None
    for t,tr in cams:
        if t<=t0+step: tg=tr
    nt=[n for n in tinky if t0<=n['time']<t1]; ng=[n for n in guard if t0<=n['time']<t1]
    must= (tg==1) if tg is not None else (len(ng)>=len(nt))
    sn=[]
    for n in ng: sn.append([round(n['time'],2), n['id']+(0 if must else 4), round(n['sLen'],2)])
    for n in nt: sn.append([round(n['time'],2), n['id']+(4 if must else 0), round(n['sLen'],2)])
    sn.sort(key=lambda x:x[0])
    sections.append({"sectionNotes":sn,"lengthInSteps":16,"mustHitSection":must,"changeBPM":False,"bpm":bpm,"altAnim":False})
events=[]
base=c['scrollSpeed']
for e in ev:
    if e['name']=='Add Camera Zoom': events.append([round(e['time'],2),[["Add Camera Zoom",str(e['params'][0]),str(e['params'][0]*2)]]])
    if e['name']=='Scroll Speed Change': events.append([round(e['time'],2),[["Change Scroll Speed",str(round(e['params'][1]/base,3)),str(e['params'][2])]]])
events.sort(key=lambda x:x[0])
js={"song":{"song":"Nocturnal Protocol","bpm":bpm,"speed":base,"needsVoices":True,"player1":"guardian","player2":"tinky","notes":sections,"events":events}}
p=f'{OUT}/iso/data/songs/nocturnal-protocol/nocturnal-protocol.json'; mk(p); json.dump(js,open(p,'w'),separators=(',',':'))
print('sections',nsec,'notes',sum(len(s['sectionNotes']) for s in sections),'events',len(events))

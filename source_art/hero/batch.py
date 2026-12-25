import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/hero',ROOT+'/town']
import sys,time,os;0
from stage import *
import warrior
OUT=ROOT+'/hero/out/';os.makedirs(OUT,exist_ok=True);T0=time.time();what=sys.argv[1]
reset();M=stage();h=stand(MALE);k=Knight(M,h);k.armour();Gm=Matrix.Translation(grip(h,'r'));sc=bpy.context.scene;sc.render.use_persistent_data=True;sc.render.image_settings.file_format='PNG'
wo={}
for i,n in enumerate(('longsword','axe','hammer')):
    a=set(bpy.data.objects);k.weapon(n,Gm@Matrix.Rotation(math.radians(0 if i==0 else -9),4,'Y'));wo[n]=[o for o in bpy.data.objects if o not in a]
hd=[]
for st in range(3):
    a=set(bpy.data.objects);k.head(st);n=[o for o in bpy.data.objects if o not in a];hd.append((k.headobj,n))
def show(L,on):
    for o in L:o.hide_render=not on
def sel(w,st):
    for n in wo:show(wo[n],n==w)
    for i in range(3):show(hd[i][1],i==st)
CL=[('moss',(.03,.105,.07)),('navy',(.028,.055,.15)),('wine',(.16,.022,.04)),('ochre',(.33,.17,.03))];SK=['light','tan','brown','deep'];HR=['chestnut','black','silver','crimson']
def border(b):
    r=sc.render;r.use_border=r.use_crop_to_border=b is not None
    if b:x0,x1,y0,y1=b;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1280,x1/1280,1-y1/720,1-y0/720
def cloth(n,c):
    m=hmats({},c,tag=n)['cloth']
    for o in bpy.data.objects:
        for q in o.material_slots:
            if q.material and q.material.name.startswith('cloth') and not q.material.name.startswith('cloth_'):q.material=m
if what=='full':
    sel('longsword',0);border(None);full(OUT+'full-longsword.png',64)
if what=='rest':
    border((130,350,60,720))
    for n in('axe','hammer'):sel(n,0);full(OUT+f'fullc-{n}.png',64);print(n,time.time()-T0,flush=True)
    sel('longsword',0);border(None);port(OUT+'body-moss.png',80);print('body',time.time()-T0,flush=True)
    for n,c in CL[1:]:
        cloth(n,c);border((222,368,510,720));port(OUT+f'tab-{n}.png',80);border((455,510,225,290));port(OUT+f'med-{n}.png',80);print(n,time.time()-T0,flush=True)
    what='heads'
if what=='heads':
    sk={s:hmats({},skin=s,tag='S'+s)['sk'] for s in SK};hr={c:hmats({},hair=c,tag='H'+c)['hr'] for c in HR};x0,x1,y0,y1=186,434,40,330
    for st in range(3):
        sel('longsword',st)
        for s in SK:
            hd[st][0].material_slots[0].material=sk[s]
            for c in HR:
                for o in hd[st][1]:
                    if o.type=='CURVES' and not o.name.startswith('lash'):o.data.materials[0]=hr[c]
                r=sc.render;r.use_border=True;r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1280,x1/1280,1-y1/720,1-y0/720
                p=OUT+f'h-{st}-{s}-{c}.png'
                if not os.path.exists(p):port(p,64)
        print(st,time.time()-T0,flush=True)

if what=='look':
    for st,s,c in((0,'tan','chestnut'),(1,'light','crimson'),(0,'deep','silver')):
        sel('longsword',st);hd[st][0].material_slots[0].material=hmats({},skin=s,tag='S'+s)['sk'];m=hmats({},hair=c,tag='H'+c)['hr']
        for o in hd[st][1]:
            if o.type=='CURVES' and not o.name.startswith('lash'):o.data.materials[0]=m
        border((186,434,40,330));port(OUT+f'../k{st}{s}.png',40,1.8)

if what=='icons':
    for o in bpy.data.objects:o.hide_render=o.type!='LIGHT'
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=1.2;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
    border(None)
    for i,n in enumerate(('longsword','axe','hammer')):
        a=set(bpy.data.objects);w=k.weapon(n,Matrix.Translation((0,0,0)))
        new=[o for o in bpy.data.objects if o not in a]
        zc,hh=(-.48,1.45) if i==0 else (-.32,1.95);warrior.FS=0
        light((1.2,-2,1),(0,0,zc),60,1);light((-1.4,-1.5,.2),(0,0,zc),30,1,(.7,.85,1))
        cam((.35,-4,zc+.2),(0,0,zc),36*4/hh*.98,300,500,OUT+f'icon-{n}.png',48)
        for o in new:o.hide_render=True

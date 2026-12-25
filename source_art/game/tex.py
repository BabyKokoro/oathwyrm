import os,sys
ROOT=os.environ.get('OATHWYRM_ART',os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[ROOT+'/game',ROOT+'/hero',ROOT+'/town']
import sys;sys.path.insert(0,(ROOT+'/game'))
from char import *
from PIL import Image,ImageDraw,ImageFilter
T=OUT;g=np.random.default_rng(4)
def region(n,q=1):
    d=np.linalg.norm(tgt(n),axis=1);return np.clip(d/(np.quantile(d[d>0],.85)+1e-9),0,1)**q
def skin(gender):
    reset();h=Human(MALE if gender=='m' else FEMALE);v=h.rest[:NB];ec=h.rest[grp('helper-l-eye')].mean(0);ek=ec[2];M={}
    M['lip']=np.clip(region('mouth/mouth-lowerlip-volume-incr')+region('mouth/mouth-upperlip-volume-incr'),0,1)[:NB]**1.3
    fl=np.clip(.8*(region('cheek/l-cheek-volume-incr')+region('cheek/r-cheek-volume-incr'))+.7*region('nose/nose-point-up'),0,1)[:NB];fl[(np.abs(v[:,0])>.074*K_)&(np.abs(v[:,2]-ek)<.045)]=.6;M['fl']=fl
    bm=mkmesh(v,FB,FU,RW);L=[bm.verts.layers.float.new(k) for k in M];bm.verts.ensure_lookup_table();ids=np.unique(FB)
    for k,l in zip(M,L):
        for x,i in zip(bm.verts,ids):x[l]=float(M[k][i])
    o=toobj(bm,'b');s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o2=link(bpy.data.objects.new('b2',me));bpy.data.objects.remove(o);n=len(me.vertices);P=np.zeros(n*3);me.vertices.foreach_get('co',P);P=P.reshape(-1,3);Nn=np.zeros(n*3);me.vertices.foreach_get('normal',Nn);Nn=Nn.reshape(-1,3)
    A={k:np.array([d.value for d in me.attributes[k].data]) for k in M};X=np.abs(P[:,0]);Z=P[:,2]-ek;Y=P[:,1]/K_;fr=np.clip(-Nn[:,1]*2,0,1)*(Y<-.05)
    u=(X-ec[0]*.36)/(ec[0]*1.22);bz=.0118*K_+.0085*np.sin(np.minimum(1,np.maximum(u,0)*1.22)*np.pi*.5)-.0035*np.maximum(0,u-.8)/.2;bw=.0052*(1-.55*np.clip(u,0,1))*(.8 if gender=='f' else 1);brow=np.clip(1.5-np.abs(Z-bz)/bw*1.1,0,1)*np.clip((u+.06)/.12,0,1)*np.clip((1.06-u)/.12,0,1)*fr
    hl=np.interp(Y,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.068,.058,.046,.012,.004,-.03,-.05,-.055])*K_+.004;ear=(X>.071*K_)&(Y>-.05)&(Y<.03)&(Z<.034);scalp=np.clip((Z-hl)/.010,0,1)*(~ear)*(Z>-.075)*(Y>-.14)
    stub=np.clip((-.042-Z)/.012,0,1)*np.clip((Z+.125)/.02,0,1)*np.clip(-Y/.03,0,1)*(1-A['lip'])*(1 if gender=='m' else 0)
    lid=np.exp(-((np.hypot((X-ec[0])*.75,Z*1.25)-.0105*K_)/.0032)**2)*fr*(Z>-.002)
    c=np.ones((n,3));mix=lambda k,col:c*(1-k[:,None])+c*np.array(col)*k[:,None]
    c=mix(A['fl']*.6,(1.0,.74,.70));c=mix(A['lip']*.85,(.86,.52,.52));c=mix(stub*.30,(.62,.62,.66));c=mix(np.maximum(scalp*.75,0),(.32,.27,.25));c=mix(lid*.45,(.45,.36,.34));c=mix(brow*.9,(.22,.17,.14))
    q=.5+.5*np.array([noise.noise((p[0]*42,p[1]*42,p[2]*42)) for p in P]);c*=(.94+.10*q)[:,None]
    at=me.color_attributes.new('col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([c,np.ones((n,1))],1).astype(np.float32).ravel())
    m=N('x');m.t.nodes.remove(m.b);e=m.a('ShaderNodeEmission');m.l(m.attr('col').outputs[0],e.inputs[0]);m.l(e.outputs[0],m.o.inputs[0]);im=bpy.data.images.new('i',1024,1024,float_buffer=True);im.colorspace_settings.name='Non-Color';tn=m.a('ShaderNodeTexImage');tn.image=im;m.t.nodes.active=tn;me.materials.clear();me.materials.append(m.m)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;bpy.context.view_layer.objects.active=o2;o2.select_set(True);bpy.ops.object.bake(type='EMIT',margin=12)
    a=np.array(im.pixels[:]).reshape(1024,1024,4)[::-1,:,:3];a[a.sum(2)==0]=1;Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1024,1024)).save(T+f'skin_{gender}.jpg',quality=88)
for q in 'mf':skin(q)
# eye front view
S=256;y,x=np.mgrid[0:S,0:S];r=np.hypot(x-S/2,y-S/2)/(S/2)*math.sin(1.25);im=np.zeros((S,S,3));im[:]=(.80,.77,.74);k=np.clip((r-.55)/.4,0,1)[...,None];im=im*(1-k)+np.array((.62,.45,.42))*k;an=np.arctan2(y-S/2,x-S/2);st=.75+.25*np.sin(an*23+np.sin(an*7)*2);ir=r<.40;im[ir]=(np.array((.30,.42,.34))*(st*(.75+.6*np.clip(r/.4,0,1)))[...,None])[ir];im[(r>.355)&(r<.42)]*=.45;im[r<.165]=.02;d=np.hypot(x-S*.44,y-S*.42);im[d<S*.030]=1;Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(T+'eye.png')
# hair: left half opaque strands, right half four cards with alpha
S=512;im=np.zeros((S,S,4));col=np.zeros((S,S))
base=np.repeat(np.convolve(g.random(S+8),np.ones(3)/3,'same')[None,:S],S,0);fine=np.array(Image.fromarray((g.random((S//16,S))*255).astype(np.uint8)).resize((S,S),Image.BICUBIC))/255;col=.62+.38*(.6*base+.4*fine)/.62;im[...,:3]=col[...,None];im[:,:S//2,3]=1
yy=np.linspace(0,1,S)
for c in range(4):
    x0=S//2+c*S//8
    for i in range(S//8):
        e=1-abs((i+.5)/(S/8)*2-1);ln=.55+.45*min(1,e*2.6)*g.uniform(.72,1.0);im[:,x0+i,3]=np.clip((ln-yy)*9,0,1)*(1 if e>.16 else g.random()>.5)
Image.fromarray((im.clip(0,1)*255).astype(np.uint8)).save(T+'hair.png')
# cloth weave
S=128;y,x=np.mgrid[0:S,0:S];a=.80+.10*np.sin(x*2*np.pi/4)*np.sign(np.sin(y*2*np.pi/8))+.08*np.sin(y*2*np.pi/4);a+=g.normal(0,.03,(S,S));Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(T+'weave.png')
print('tex ok')

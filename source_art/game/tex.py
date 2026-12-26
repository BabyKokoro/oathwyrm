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
    u=(X-ec[0]*.36)/(ec[0]*1.22);bz=.0150*K_+.0085*np.sin(np.minimum(1,np.maximum(u,0)*1.22)*np.pi*.5)-.0035*np.maximum(0,u-.8)/.2;bw=.0042*(1-.55*np.clip(u,0,1))*(.8 if gender=='f' else 1);brow=np.clip(1.5-np.abs(Z-bz)/bw*1.1,0,1)*np.clip((u+.06)/.12,0,1)*np.clip((1.06-u)/.12,0,1)*fr
    hl=np.interp(Y,[-.13,-.108,-.075,-.045,-.012,.015,.05,.09],[.052,.044,.030,-.006,.002,-.03,-.05,-.055])*K_+.004;ear=(X>.071*K_)&(Y>-.05)&(Y<.03)&(Z<.034);scalp=np.clip((Z-hl)/.010,0,1)*(~ear)*(Z>-.075)*(Y>-.14)
    stub=np.clip((-.042-Z)/.012,0,1)*np.clip((Z+.125)/.02,0,1)*np.clip(-Y/.03,0,1)*(1-A['lip'])*(1 if gender=='m' else 0)
    er=np.ptp(h.rest[grp('helper-l-eye')][:,0])*.5;lid=np.exp(-((np.hypot((X-ec[0])*.72,Z*1.2)-er*.80)/.0021)**2)*fr*np.clip(Z/.003+.6,0,1)
    c=np.ones((n,3));mix=lambda k,col:c*(1-k[:,None])+c*np.array(col)*k[:,None]
    c=mix(ear*.35,(1.0,.72,.67));c=mix(np.maximum(scalp*.86,0),(.24,.20,.19))
    q=.5+.5*np.array([noise.noise((p[0]*42,p[1]*42,p[2]*42)) for p in P]);c*=(.94+.10*q)[:,None]
    at=me.color_attributes.new('col','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.concatenate([c,np.ones((n,1))],1).astype(np.float32).ravel())
    m=N('x');m.t.nodes.remove(m.b);e=m.a('ShaderNodeEmission');m.l(m.attr('col').outputs[0],e.inputs[0]);m.l(e.outputs[0],m.o.inputs[0]);im=bpy.data.images.new('i',1024,1024,float_buffer=True);im.colorspace_settings.name='Non-Color';tn=m.a('ShaderNodeTexImage');tn.image=im;m.t.nodes.active=tn;me.materials.clear();me.materials.append(m.m)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=1;bpy.context.view_layer.objects.active=o2;o2.select_set(True);bpy.ops.object.bake(type='EMIT',margin=12)
    a=np.array(im.pixels[:]).reshape(1024,1024,4)[::-1,:,:3];a[a.sum(2)==0]=1;Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1024,1024)).save(T+f'skin_{gender}.jpg',quality=88)
for q in 'mf':skin(q)
# eye front view: grey iris that the game tints, dark rim, lid shadow and two small lights
S=512;y,x=np.mgrid[0:S,0:S];X_=(x-S/2)/(S/2);Y_=(y-S/2)/(S/2);r=np.hypot(X_,Y_)*math.sin(1.25);an=np.arctan2(Y_,X_);IR=.515;im=np.zeros((S,S,3));im[:]=(.80,.775,.755);k=np.clip((r-.56)/.36,0,1)[...,None];im=im*(1-k)+np.array((.66,.44,.41))*k
fib=.5+.5*np.sin(an*61+3*np.sin(an*9)+r*9);fib2=.5+.5*np.sin(an*27+2*np.sin(an*5+1));q=np.clip(r/IR,0,1);v=.44+.50*np.clip(Y_*math.sin(1.25)/IR*.75+.42,0,1);v=v*(.78+.26*fib*fib2)*(1-.72*np.clip((q-.80)/.2,0,1)**1.4)*(1-.45*np.clip((.52-q)/.2,0,1));a=np.clip((IR-r)/.022,0,1)[...,None];im=im*(1-a)+v[...,None]*a
p=np.clip((.225-r)/.022,0,1)[...,None];im=im*(1-p)+.012*p;im*=(1-.62*np.clip((-Y_-.06)/.44,0,1)**1.1)[...,None]
for cx,cy,rad,al in((-.15,-.18,.075,.95),(.15,.17,.045,.30)):
    d=np.hypot(X_-cx,Y_-cy);g_=np.clip((rad-d)/.02,0,1)[...,None]*al;im=im*(1-g_)+g_
Image.fromarray((np.clip(im,0,1)**(1/2.2)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)).transpose(Image.FLIP_TOP_BOTTOM).save(T+'eye.png')
# hair: left half opaque strands, right half four locks that split into finer points
S=1024;im=np.zeros((S,S,4));yy=np.linspace(0,1,S)
def strands(w,k):
    b=np.convolve(g.random(w+40),np.ones(k)/k,'same')[20:20+w];return (b-b.min())/(b.max()-b.min()+1e-9)
base=.45*strands(S,3)+.55*strands(S,11);fine=np.array(Image.fromarray((g.random((S//40,S))*255).astype(np.uint8)).resize((S,S),Image.BICUBIC))/255;col=.44+.56*base[None]**1.25+.12*(fine-.5);im[...,:3]=np.clip(col,0,1)[...,None];im[:,:S//2,3]=1
for c in range(4):
    w=S//8;x0=S//2+c*w;u=(np.arange(w)+.5)/w;tips=np.zeros(w);cen=np.sort(g.uniform(.10,.90,5+c%2))
    for q in cen:tips=np.maximum(tips,g.uniform(.80,1.0)*np.clip(1-(np.abs(u-q)/g.uniform(.13,.2))**1.5*.42,0,1))
    ed=np.clip(np.minimum(u,1-u)/.10,0,1)**.7;ln=(tips-.05*g.random(w))*(.35+.65*ed);im[:,x0:x0+w,3]=np.clip((ln[None]-yy[:,None])*28+.5,0,1)
    rt=np.convolve(np.pad(g.random(w),2,'wrap'),np.ones(5)/5,'valid')[:w];rt=(rt-rt.min())/np.ptp(rt)*.0-.02;im[:,x0:x0+w,3]*=np.clip((yy[:,None]-rt[None])*60+.5,0,1) # fine roots instead of a square edge
    im[:,x0:x0+w,:3]*=(.86+.14*np.clip(np.minimum(u,1-u)/.2,0,1))[None,:,None]
Image.fromarray((im.clip(0,1)*255).astype(np.uint8)).save(T+'hair.png')
# cloth weave
S=128;y,x=np.mgrid[0:S,0:S];a=.80+.10*np.sin(x*2*np.pi/4)*np.sign(np.sin(y*2*np.pi/8))+.08*np.sin(y*2*np.pi/4);a+=g.normal(0,.03,(S,S));Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(T+'weave.png')
print('tex ok')
# leather for the weapon strap: grain, darker worn edges, two rows of stitches
def strap():
    from PIL import Image,ImageFilter;W,H=512,128;g=np.random.default_rng(7);n=lambda s,k:np.array(Image.fromarray((g.random((H//k+2,W//k+2))*255).astype('uint8')).resize((W,H),3).filter(ImageFilter.GaussianBlur(s)),float)/255-.5
    b=.80+.16*n(.6,2)+.22*n(3,12)+.16*n(8,40);y=np.abs(np.linspace(-1,1,H))[:,None];b=b*(1-.38*np.clip((y-.80)/.2,0,1)**1.5);b+=.10*np.exp(-((y-.90)/.03)**2);im=np.stack([b,b*.97,b*.93],2)
    for row in(-1,1):
        cy=H/2+row*H*.33;yy,xx=np.mgrid[0:H,0:W];im*=(1-.45*np.exp(-((yy-cy)/4.2)**2))[:,:,None];d=(xx%32)-16;on=np.clip((10-np.abs(d)),0,1)*np.exp(-((yy-cy-d*.10)/2.4)**4);im=im*(1-on[:,:,None])+on[:,:,None]*np.array([1.95,1.55,1.05])*(.9+.2*np.cos(d/16*3))[:,:,None]
        hole=np.exp(-(((np.abs(d)-13)/2.0)**2+((yy-cy)/2.4)**2));im*=(1-.6*hole)[:,:,None]
    im=np.concatenate([im],0);Image.fromarray((np.clip(im/1.95,0,1)**.4545*255).astype('uint8')).save(OUT+'strap.png')
strap()

